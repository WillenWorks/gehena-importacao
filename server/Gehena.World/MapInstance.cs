using System;
using System.Buffers;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.Threading;
using Gehena.Content;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Attribute = Gehena.Rules.Attribute;

namespace Gehena.World;

/// <summary>
/// Um mapa e a sua thread. As conexões só colocam pedidos na caixa de entrada;
/// tudo que muda o mundo acontece dentro de <see cref="Tick"/>.
/// </summary>
public sealed partial class MapInstance
{
    private const int SaveEveryTicks = 30 * WorldRules.TicksPerSecond;
    private const int LoadLimitTicks = 60 * WorldRules.TicksPerSecond;
    /// <summary>A aparência de quem ensina no pátio: pele morena e cabelo branco comprido.</summary>
    private static readonly int Teacher = new Look(false, 5, 2, 3, 8).Pack();

    private enum Kind : byte { Join, Ready, Move, Attack, Sit, Rise, UseSkill, RaiseAttribute, RaiseSkill, ChooseClass, Invite, Answer, LeaveGroup, RemoveMember, ConfigureGroup, HandLead, Say, Mute, Leave, Equip, Arrows }
    private readonly record struct Request(Kind Kind, Player Player, Vec2 Target, string? Text, int Seq = 0, HashSet<Guid>? Muted = null, string? To = null);

    private readonly MapGrid _map;
    private readonly GameContent _content;
    private readonly float _xpRate;
    private readonly PathFinder _finder;
    private readonly SaveQueue _saves;
    private readonly ConcurrentQueue<Request> _inbox = new();
    private readonly List<Player> _players = new();
    private readonly Dictionary<Guid, Player> _byAccount = new();

    // Memória reaproveitada a cada ciclo, para não gerar lixo.
    private readonly List<(float Distance, Actor Actor)> _near = new();
    private readonly HashSet<int> _visible = new();
    private readonly List<int> _gone = new();
    private readonly Snapshot _snapshot = new();
    private readonly ArrayBufferWriter<byte> _writer = new(8 * 1024);

    private Thread? _thread;
    private volatile bool _stop;
    private long _tick;

    public TickStats Stats { get; } = new();
    public string MapId => _map.Id;
    public int PlayerCount => Volatile.Read(ref _count);
    private int _count;

    /// <param name="seed">Para os testes repetirem a mesma luta.</param>
    public MapInstance(MapGrid map, GameContent content, SaveQueue saves, int? seed = null, float xpRate = 1)
    {
        _map = map; _content = content; _xpRate = xpRate; _finder = new PathFinder(map); _saves = saves;
        _random = seed is { } s ? new Random(s) : new Random();
        Populate(content);
    }

    public void Join(Player p) => _inbox.Enqueue(new(Kind.Join, p, default, null));
    public void Ready(Player p) => _inbox.Enqueue(new(Kind.Ready, p, default, null));
    public void Move(Player p, Vec2 target, int seq) => _inbox.Enqueue(new(Kind.Move, p, target, null, seq));
    /// <param name="target">Id do monstro, ou 0 para desistir.</param>
    public void Attack(Player p, int target) => _inbox.Enqueue(new(Kind.Attack, p, default, null, target));
    public void Sit(Player p, bool down) => _inbox.Enqueue(new(Kind.Sit, p, default, null, down ? 1 : 0));
    /// <param name="item">De <see cref="ItemInfo.Key"/>.</param>
    public void AskEquip(Player p, int item, bool on) => _inbox.Enqueue(new(Kind.Equip, p, new Vec2(on ? 1 : 0, 0), null, item));
    public void AskArrows(Player p) => _inbox.Enqueue(new(Kind.Arrows, p, default, null));
    public void Rise(Player p) => _inbox.Enqueue(new(Kind.Rise, p, default, null));
    /// <param name="target">Id do monstro, de outra pessoa ou o próprio.</param>
    public void UseSkill(Player p, string skill, int target) => _inbox.Enqueue(new(Kind.UseSkill, p, default, skill, target));
    /// <param name="attribute">Posição em <see cref="Attribute"/>.</param>
    public void RaiseAttribute(Player p, int attribute, int times) => _inbox.Enqueue(new(Kind.RaiseAttribute, p, new Vec2(times, 0), null, attribute));
    public void RaiseSkill(Player p, string skill) => _inbox.Enqueue(new(Kind.RaiseSkill, p, default, skill));
    public void ChooseClass(Player p, string id) => _inbox.Enqueue(new(Kind.ChooseClass, p, default, id));
    public void AskInvite(Player p, string name) => _inbox.Enqueue(new(Kind.Invite, p, default, name));
    public void AnswerInvite(Player p, bool accepted) => _inbox.Enqueue(new(Kind.Answer, p, default, null, accepted ? 1 : 0));
    public void AskLeaveGroup(Player p) => _inbox.Enqueue(new(Kind.LeaveGroup, p, default, null));
    /// <param name="key">Posição fixa da pessoa no grupo, de <see cref="GroupMember.Key"/>.</param>
    public void AskRemoveMember(Player p, int key) => _inbox.Enqueue(new(Kind.RemoveMember, p, default, null, key));
    public void ConfigureGroup(Player p, bool share) => _inbox.Enqueue(new(Kind.ConfigureGroup, p, default, null, share ? 1 : 0));
    public void AskPassLead(Player p, int key) => _inbox.Enqueue(new(Kind.HandLead, p, default, null, key));
    /// <param name="muted">Contas que este jogador não quer ouvir. O mapa fica com o conjunto: não alterar depois.</param>
    public void Mute(Player p, HashSet<Guid> muted) => _inbox.Enqueue(new(Kind.Mute, p, default, null, 0, muted));
    /// <param name="to">Nome de quem recebe, na mensagem privada.</param>
    public void Say(Player p, string text, Channel channel = Channel.Near, string? to = null) => _inbox.Enqueue(new(Kind.Say, p, default, text, (int)channel, null, to));
    public void Leave(Player p) => _inbox.Enqueue(new(Kind.Leave, p, default, null));

    public void Start()
    {
        _thread = new Thread(Run) { Name = $"mapa {_map.Id}", IsBackground = true };
        _thread.Start();
    }

    /// <summary>Para o mapa, avisa quem está nele e entrega todos para salvar.</summary>
    public void Stop()
    {
        _stop = true;
        _thread?.Join();
        while (_inbox.TryDequeue(out var r)) if (r.Kind == Kind.Join) Refuse(r.Player, RefusalReason.ShuttingDown);
        foreach (var p in _players) { Save(p); Refuse(p, RefusalReason.ShuttingDown); }
        _players.Clear(); _byAccount.Clear(); _count = 0;
    }

    private void Run()
    {
        long period = Stopwatch.Frequency / WorldRules.TicksPerSecond;
        long next = Stopwatch.GetTimestamp();
        while (!_stop)
        {
            long start = Stopwatch.GetTimestamp();
            long bytes = GC.GetAllocatedBytesForCurrentThread();
            try { Tick(); }
            catch (Exception e) { Log.Error($"no ciclo do mapa {_map.Id}", e); }
            Stats.Add(Stopwatch.GetElapsedTime(start).TotalMilliseconds, GC.GetAllocatedBytesForCurrentThread() - bytes);

            next += period;
            long now = Stopwatch.GetTimestamp();
            if (now - next > period * 5) { Log.Info($"mapa {_map.Id} atrasou {(now - next) * 1000 / Stopwatch.Frequency} ms"); next = now; }
            int wait = (int)((next - now) * 1000 / Stopwatch.Frequency);
            if (wait > 0) Thread.Sleep(wait);
        }
    }

    /// <summary>Um ciclo da simulação. Público para os testes avançarem o tempo sem relógio.</summary>
    public void Tick()
    {
        _tick++;
        while (_inbox.TryDequeue(out var r)) Handle(r);

        for (int i = _players.Count - 1; i >= 0; i--)
        {
            var p = _players[i];
            if (!p.InWorld)
            {
                if (_tick - p.JoinedTick > LoadLimitTicks) { Remove(p); p.Connection.Close("demorou a carregar"); }
                continue;
            }
            // No máximo uma busca de caminho por jogador por ciclo, por mais que ele clique.
            if (p.WantedTarget is { } target)
            {
                p.WantedTarget = null; p.Ack = p.WantedSeq; p.AckTick = _tick;
                // A velocidade vale por pedido de andar: é assim que o client consegue prever o caminho.
                p.Walker.Speed = p.Stats.WalkSpeed;
                if (p.Alive) p.Walker.WalkTo(target, _finder);
            }
            p.Walker.Advance(WorldRules.TickSeconds);
            Fight(p);
            if (p.RevealTick != 0 && _tick >= p.RevealTick) Reveal(p);
        }
        foreach (var m in _monsters) Think(m);
        foreach (var p in _players) if (p.InWorld) { if (p.BagChanged) SendBag(p); if (p.SheetChanged) SendSheet(p); }
        RunGroups();

        // Metade dos jogadores recebe em cada ciclo, para espalhar o custo.
        for (int i = 0; i < _players.Count; i++)
            if (_players[i].InWorld && (i + _tick) % WorldRules.TicksPerSnapshot == 0) SendSnapshot(_players[i]);

        _hits.RemoveAll(h => _tick - h.Tick > 4 * WorldRules.TicksPerSnapshot);
        _acts.RemoveAll(a => _tick - a.Tick > 4 * WorldRules.TicksPerSnapshot);

        if (_tick % SaveEveryTicks == 0) foreach (var p in _players) Save(p);
    }

    private void Handle(in Request r)
    {
        var p = r.Player;
        if (r.Kind == Kind.Join) { Enter(p); return; }
        // Pedido de quem já saiu ou foi substituído por outra conexão.
        if (!_byAccount.TryGetValue(p.Record.AccountId, out var current) || current != p) return;
        switch (r.Kind)
        {
            case Kind.Ready when !p.InWorld: p.InWorld = true; if (p.Group != null) p.Group.Changed = true; p.SafeUntilTick = _tick + Ticks(Combat.SafeSeconds); p.HitsSeenTick = _tick; break;
            case Kind.Move when p.InWorld && _map.Contains(r.Target): p.WantedTarget = r.Target; p.WantedSeq = r.Seq; p.SatTick = 0; break;
            case Kind.Attack when p.InWorld && p.Alive: p.TargetId = r.Seq; if (r.Seq != 0) p.SatTick = 0; break;
            case Kind.Sit when p.InWorld: SitDown(p, r.Seq == 1); break;
            case Kind.UseSkill when p.InWorld: p.SatTick = 0; Order(p, r.Text!, r.Seq); break;
            case Kind.RaiseAttribute when p.InWorld: Raise(p, (Attribute)r.Seq, (int)r.Target.X); break;
            case Kind.RaiseSkill when p.InWorld: Train(p, r.Text!); break;
            case Kind.ChooseClass when p.InWorld: TurnInto(p, r.Text!); break;
            case Kind.Invite when p.InWorld: Invite(p, r.Text!); break;
            case Kind.Answer when p.InWorld: Answer(p, r.Seq == 1); break;
            case Kind.LeaveGroup when p.InWorld: LeaveGroup(p); break;
            case Kind.RemoveMember when p.InWorld: RemoveMember(p, r.Seq); break;
            case Kind.ConfigureGroup when p.InWorld: Configure(p, r.Seq == 1); break;
            case Kind.HandLead when p.InWorld: HandLead(p, r.Seq); break;
            case Kind.Equip when p.InWorld: Equip(p, r.Seq, r.Target.X > 0); break;
            case Kind.Arrows when p.InWorld: GiveArrows(p); break;
            case Kind.Rise when p.InWorld: StandUp(p); break;
            case Kind.Mute: p.Muted = r.Muted!; break;
            case Kind.Say when p.InWorld: Speak(p, r.Text!, (Channel)r.Seq, r.To); break;
            case Kind.Leave: Save(p); Remove(p); break;
        }
    }

    private void Enter(Player p)
    {
        var position = new Vec2(p.Record.X, p.Record.Z);
        if (_byAccount.TryGetValue(p.Record.AccountId, out var old))
        {
            // Mesma conta entrou de novo: vale a conexão nova. Uma conta joga com um personagem por vez.
            Save(old);
            Remove(old, replaced: true);
            Refuse(old, RefusalReason.Replaced);
        }
        // Se o personagem acabou de sair, o que está aqui é mais novo que a do banco.
        if (_saves.Latest(p.Record.CharacterId) is { } save)
        {
            if (save.MapId == _map.Id) position = new Vec2(save.X, save.Z);
            p.Load(_content, save.Progress, save.Health);
        }
        if (!_map.IsWalkable(position)) position = _map.Spawns[p.Id % _map.Spawns.Count];

        position = _map.KeepClear(position);
        p.Walker = new Walker(position, WorldRules.WalkSpeed);
        p.JoinedTick = _tick;
        _players.Add(p);
        _byAccount[p.Record.AccountId] = p;
        Reunite(p);
        _count = _players.Count;
        Send(p, MessageType.Welcome, new Welcome { YourId = p.Id, Name = p.Record.Name, MapId = _map.Id, X = position.X, Z = position.Z });
        Send(p, MessageType.MuteReply, new MuteReply { Names = p.Record.Muted.Select(m => m.Name).Distinct().ToList() });
    }

    private void Remove(Player p, bool replaced = false)
    {
        p.InWorld = false;
        StepAway(p, replaced);
        _players.Remove(p);
        _byAccount.Remove(p.Record.AccountId);
        _count = _players.Count;
    }

    private void Save(Player p) =>
        _saves.Enqueue(new PlayerSave(p.Record.CharacterId, _map.Id, p.Walker.Position.X, p.Walker.Position.Z, (int)MathF.Ceiling(p.Health), p.Progress()));

    private void Speak(Player p, string raw, Channel channel, string? to)
    {
        string text = CleanSpeech(raw);
        if (text.Length == 0) return;
        if (_tick < p.NextSpeechTick) { Tell(p, "Devagar: a última mensagem não foi enviada."); return; }
        p.NextSpeechTick = _tick + WorldRules.TicksPerSecond;
        var said = new Said { Id = p.Id, Name = p.Name, Text = text, Channel = channel };
        switch (channel)
        {
            case Channel.Group:
                if (p.Group is not { } g) { Tell(p, "Você não está em um grupo."); break; }
                foreach (var m in g.Members) if (m.Player is { InWorld: true } o) Hear(o);
                break;
            case Channel.Private:
                var other = PlayerNamed(to!);
                if (other == p) break;
                if (other is null) { Tell(p, $"{to} não está no jogo."); break; }
                // Quem foi silenciado não fica sabendo: para ele, a mensagem foi.
                Hear(other);
                said.To = other.Name;
                Send(p, MessageType.Said, said);
                break;
            default:
                foreach (var o in _players)
                    if (o.InWorld && (o.Walker.Position - p.Walker.Position).Length <= WorldRules.SpeechDistance) Hear(o);
                break;
        }

        void Hear(Player o) { if (!o.Muted.Contains(p.Record.AccountId)) Send(o, MessageType.Said, said); }
    }

    /// <summary>Sem diferença de acento nem de maiúscula, como na criação do personagem.</summary>
    private Player? PlayerNamed(string name) { string key = CharacterNames.Key(name); return _players.Find(o => o.InWorld && o.NameKey == key); }

    internal static string CleanSpeech(string raw)
    {
        var kept = new System.Text.StringBuilder(Math.Min(raw.Length, WorldRules.MaxSpeechLength));
        foreach (var rune in raw.EnumerateRunes())
        {
            // Fora: controles e formatação invisível, usados para falsificar mensagens.
            var category = System.Text.Rune.GetUnicodeCategory(rune);
            if (category is System.Globalization.UnicodeCategory.Control or System.Globalization.UnicodeCategory.Format
                or System.Globalization.UnicodeCategory.LineSeparator or System.Globalization.UnicodeCategory.ParagraphSeparator
                or System.Globalization.UnicodeCategory.PrivateUse) continue;
            if (kept.Length + rune.Utf16SequenceLength > WorldRules.MaxSpeechLength) break;
            kept.Append(rune.ToString());
        }
        return kept.ToString().Trim();
    }

    private void SendSnapshot(Player viewer)
    {
        Vec2 eye = viewer.Walker.Position;
        _near.Clear();
        foreach (var other in _players) Consider(other);
        foreach (var m in _monsters) Consider(m);
        foreach (var n in _npcs) Consider(n);
        if (_near.Count > WorldRules.MaxVisible)
        {
            _near.Sort(static (a, b) => a.Distance != b.Distance ? a.Distance.CompareTo(b.Distance) : a.Actor.Id.CompareTo(b.Actor.Id));
            _near.RemoveRange(WorldRules.MaxVisible, _near.Count - WorldRules.MaxVisible);
        }

        _snapshot.Tick = (int)_tick;
        // O ciclo que atendeu ao pedido já andou: por isso o + 1.
        _snapshot.Ack = viewer.Ack; _snapshot.AckTicks = (int)(_tick - viewer.AckTick) + 1;
        _snapshot.Health = (int)MathF.Ceiling(viewer.Health); _snapshot.MaxHealth = (int)viewer.MaxHealth;
        _snapshot.Resource = (int)viewer.Resource; _snapshot.MaxResource = (int)viewer.Stats.MaxResource; _snapshot.Xp = (int)viewer.Xp; _snapshot.ClassXp = (int)viewer.ClassXp;
        _snapshot.AckSpeed = viewer.Walker.Speed; _snapshot.Arrows = viewer.Arrows;
        _snapshot.Acts.Clear(); _snapshot.Hits.Clear(); _snapshot.Entered.Clear(); _snapshot.Left.Clear(); _snapshot.States.Clear();
        _visible.Clear(); _gone.Clear();
        foreach (var (_, p) in _near)
        {
            _visible.Add(p.Id);
            if (viewer.Known.Add(p.Id))
            {
                var o = p as Player;
                _snapshot.Entered.Add(new EntityInfo
                {
                    Id = p.Id, Name = p.Name, Kind = p.Kind, Level = p.Level, Type = p.Type, Element = (byte)p.Element, Radius = p.Radius, Text = (p as Npc)?.Definition.Fala,
                    Weapon = o?.Weapon?.Id, Arm = o?.Arm?.Id, Empty = o?.Weapon is { UsesArrows: true } && o.Arrows == 0 && o.RevealTick == 0,
                    Look = o?.Record.Look.Pack() ?? (p is Npc ? Teacher : 0)
                });
            }
            _snapshot.States.Add(new EntityState
            {
                Id = p.Id, Xcm = Quantize.ToCm(p.Walker.Position.X), Zcm = Quantize.ToCm(p.Walker.Position.Z),
                Heading = Quantize.Heading(p.Walker.Heading), Moving = p.Walker.IsMoving,
                Health = (byte)MathF.Ceiling(100f * p.Health / p.MaxHealth), Stance = p is Player who ? StanceOf(who) : Stance.Calm
            });
        }
        foreach (int id in viewer.Known) if (!_visible.Contains(id)) _gone.Add(id);
        foreach (int id in _gone) { viewer.Known.Remove(id); _snapshot.Left.Add(id); }
        foreach (var h in _hits)
            if (h.Tick > viewer.HitsSeenTick && _visible.Contains(h.Hit.To)) _snapshot.Hits.Add(h.Hit);
        foreach (var a in _acts)
            if (a.Tick > viewer.HitsSeenTick && _visible.Contains(a.Act.From)) _snapshot.Acts.Add(a.Act);
        viewer.HitsSeenTick = _tick;
        Send(viewer, MessageType.Snapshot, _snapshot);

        void Consider(Actor a)
        {
            if (!a.InWorld) return;
            float d = (a.Walker.Position - eye).LengthSquared;
            if (d <= WorldRules.ViewDistance * WorldRules.ViewDistance) _near.Add((a == viewer ? -1f : d, a));
        }
    }

    private void Send<T>(Player p, MessageType type, T message)
    {
        _writer.ResetWrittenCount();
        Wire.Write(_writer, type, message);
        byte[] copy = ArrayPool<byte>.Shared.Rent(_writer.WrittenCount);
        _writer.WrittenSpan.CopyTo(copy);
        p.Connection.Send(copy, _writer.WrittenCount);
    }

    private void Refuse(Player p, RefusalReason reason)
    {
        Send(p, MessageType.Refused, new Refused { Reason = reason });
        p.Connection.Close(reason.ToString());
    }
}
