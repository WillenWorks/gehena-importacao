using System;
using System.Collections.Generic;
using System.IO;
using Gehena.Client.Net;
using Gehena.Client.UI;
using Gehena.Client.World;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Gehena.Client.Core
{
    /// <summary>
    /// Liga rede, mapa, personagens e entrada. O próprio personagem anda na hora, por previsão;
    /// quem decide continua sendo o servidor.
    /// </summary>
    public sealed partial class Game : MonoBehaviour
    {
        // Atraso de exibição: cobre um estado perdido ou atrasado sem o personagem travar.
        private const double ShowDelay = 0.15;

        [SerializeField] private GreyboxPalette _palette;
        [SerializeField] private IsoCamera _camera;

        private readonly Dictionary<int, EntityView> _entities = new Dictionary<int, EntityView>();
        private GameConnection _connection;
        private MapGrid _map;
        private GameObject _mapView, _marker;
        private int _ownId;
        private double _clock = double.NegativeInfinity;
        private float _nextMove, _nextPing;
        private bool _walkingByKeys, _pressOnUi;
        private MovePredictor _own;

        /// <summary>Saiu do mundo ou não conseguiu entrar: motivo para o jogador, e se foi por erro.</summary>
        public event Action<string, bool> Left;
        /// <summary>Pediu para entrar e o mundo ainda não respondeu.</summary>
        public bool Connecting => _connection != null && _map == null;

        /// <summary>A caixa de conversa está aberta: as teclas são texto, não movimento.</summary>
        public bool Typing { get; set; }
        /// <summary>Só para a prova automática, que roda atrás de outras janelas.</summary>
        public bool IgnoreFocus { get; set; }
        public bool MenuOpen { get; set; }
        /// <summary>Diz se há algo da interface num ponto da tela; clicar ali não é pedido de andar.</summary>
        public Func<Vector2, bool> IsPointerOverUi { get; set; }

        /// <summary>Fala de alguém. Nome null é aviso do jogo.</summary>
        public event Action<Said> Heard;
        public event Action<MuteReply> MutesChanged;
        public IReadOnlyList<string> Muted { get; private set; } = Array.Empty<string>();
        public string LastMuteRequest { get; private set; }
        public string OwnName { get; private set; }
        public MovePredictor Predictor => _own;
        public DebugHud Hud { get; private set; }
        public IReadOnlyDictionary<int, EntityView> Entities => _entities;
        public EntityView Own => _entities.TryGetValue(_ownId, out var own) ? own : null;
        public MapGrid Map => _map;
        public string TlsVersion => _connection?.TlsVersion;
        public double PingMs { get; private set; }

        private void Awake()
        {
            Application.runInBackground = true;
            Hud = gameObject.AddComponent<DebugHud>();
            Hud.Game = this;
            ShowBackdrop();
        }

        /// <param name="ticket">Bilhete de uso único, vindo da API.</param>
        public void Enter(TicketResponse t)
        {
            Disconnect();
            _connection = new GameConnection();
            _connection.Start(t.worldHost, t.worldPort, t.worldFingerprint, t.ticket);
        }

        public void Leave(string reason = "", bool error = false)
        {
            bool wasInside = _map != null;
            Disconnect();
            if (wasInside) ShowBackdrop();
            Left?.Invoke(reason, error);
        }

        private void Disconnect()
        {
            _connection?.Dispose(); _connection = null;
            foreach (var e in _entities.Values) Destroy(e.gameObject);
            _entities.Clear();
            ForgetCombat(); ForgetGroup(); ForgetItems();
            if (_marker != null) Destroy(_marker);
            _marker = null; _map = null; _own = null; _clock = double.NegativeInfinity;
        }

        /// <summary>O pátio girando devagar atrás da tela de entrada.</summary>
        /// <summary>O que aparece atrás das telas de entrada.</summary>
        public Stage Stage => _stage != null ? _stage : _stage = Stage.Create(_palette, _camera, transform);
        private Stage _stage;
        /// <summary>Chão livre do pátio, com árvores ao fundo.</summary>
        private const float StageX = 21.5f, StageZ = 13.5f;

        private void ShowBackdrop()
        {
            string file = Path.Combine(Application.streamingAssetsPath, "mapas", "patio_dos_aprendizes.txt");
            if (!File.Exists(file)) { Debug.LogError("Falta o mapa. Rode ./gehena.ps1 preparar-client."); return; }
            var map = MapGrid.Parse(File.ReadAllText(file));
            ShowMap(map);
            Stage.Place(new Vector3(map.WorldWidth / 2, 0, map.WorldHeight / 2), new Vector3(StageX, 0, StageZ));
        }

        private void ShowMap(MapGrid map)
        {
            if (_mapView != null) Destroy(_mapView);
            _mapView = MapView.Build(map, _palette);
        }

        private void OnDestroy() => _connection?.Dispose();

        private void Update()
        {
            while (_connection != null && _connection.TryReceive(out object message)) Receive(message);
            if (_map == null) return;

            double show = Time.realtimeSinceStartupAsDouble + _clock - ShowDelay;
            foreach (var pair in _entities) if (pair.Key != _ownId) pair.Value.ShowAt(show);
            if (Own == null) return;
            // Primeiro a entrada, depois o passo: o personagem já sai do lugar no mesmo quadro ou no seguinte.
            FindHovered();
            ReadPersonClick();
            if (!Typing && !MenuOpen && !Fallen) ReadInput();
            bool stay = !Typing && Keyboard.current != null && Keyboard.current.shiftKey.isPressed;
            if (!FollowSkill(stay)) Chase(stay);
            AskAttack();
            FollowTalk();
            FollowRest();
            _own.Advance(Time.realtimeSinceStartupAsDouble);
            Own.ShowPredicted(ToWorld(_own.Shown), OwnHeading());
            ShowTargetRing();
            _camera.Follow(Own.transform, _map);
            _mapView.GetComponent<Canopies>().Reveal(_camera.transform.position, Own.transform.position + Vector3.up, Target != null ? Target.transform.position + Vector3.up * 0.5f : (Vector3?)null);
            if (Time.unscaledTime >= _nextPing)
            {
                _nextPing = Time.unscaledTime + 2f;
                _connection.Send(MessageType.Ping, new Protocol.Ping { ClientTime = System.Diagnostics.Stopwatch.GetTimestamp() });
            }
        }

        private void Receive(object message)
        {
            switch (message)
            {
                case Welcome w:
                    _ownId = w.YourId; OwnName = w.Name;
                    // O id vem da rede: usar só o nome do arquivo impede ler fora da pasta de mapas.
                    _map = MapGrid.Parse(File.ReadAllText(Path.Combine(Application.streamingAssetsPath, "mapas", Path.GetFileName(w.MapId) + ".txt")));
                    Stage.Close(); ShowMap(_map);
                    _own = new MovePredictor(new PathFinder(_map), new Vec2(w.X, w.Z), WorldRules.WalkSpeed);
                    Hud.Title = _map.Name;
                    _connection.Send(MessageType.Ready, new Ready());
                    break;
                case Snapshot s: Apply(s); break;
                case Sheet sheet: ApplySheet(sheet); break;
                case Bag bag: ApplyBag(bag); break;
                case GroupState g: ApplyGroup(g); break;
                case GroupVitals v: ApplyVitals(v); break;
                case Invited i: Invitation = (i, Time.unscaledTime + i.Seconds); break;
                case Notice n: Heard?.Invoke(new Said { Name = null, Text = n.Text }); break;
                case Said said: Heard?.Invoke(said); break;
                case MuteReply m:
                    if (m.Outcome != MuteOutcome.Failed) Muted = m.Names;
                    MutesChanged?.Invoke(m);
                    break;
                case Pong p: PingMs = (System.Diagnostics.Stopwatch.GetTimestamp() - p.ClientTime) * 1000.0 / System.Diagnostics.Stopwatch.Frequency; break;
                case Refused r: Leave(Explain(r.Reason), true); break;
                case GameConnection.Ended e: Leave(e.Reason, true); break;
            }
        }

        private static string Explain(RefusalReason reason)
        {
            switch (reason)
            {
                case RefusalReason.Version: return "Seu jogo está desatualizado.";
                case RefusalReason.Ticket: return "O bilhete de entrada venceu. Tente de novo.";
                case RefusalReason.Replaced: return "Sua conta entrou no mundo em outro lugar.";
                case RefusalReason.ShuttingDown: return "O servidor está reiniciando.";
                case RefusalReason.Full: return "O servidor está cheio.";
                default: return "Entrada recusada.";
            }
        }

        private void Apply(Snapshot s)
        {
            double time = s.Tick * (double)WorldRules.TickSeconds;
            double offset = time - Time.realtimeSinceStartupAsDouble;
            // Segue o estado que chegou mais cedo; a folga de 1% acompanha relógios que se afastam.
            _clock = double.IsNegativeInfinity(_clock) ? offset : Math.Max(offset, _clock - 0.001);
            foreach (int id in s.Left)
                if (_entities.TryGetValue(id, out var gone)) { if (gone == Target) SetTarget(null); Destroy(gone.gameObject); _entities.Remove(id); }
            foreach (var info in s.Entered)
                if (_entities.TryGetValue(info.Id, out var known)) known.Change(info);
                else _entities[info.Id] = EntityView.Create(info, info.Id == _ownId, _palette, transform);
            foreach (var state in s.States)
            {
                if (_entities.TryGetValue(state.Id, out var any)) { any.Health = state.Health; any.Stance = state.Stance; }
                if (state.Id == _ownId)
                    _own.Correct(s.Ack, s.AckTicks, new Vec2(Quantize.FromCm(state.Xcm), Quantize.FromCm(state.Zcm)), state.Moving, Time.realtimeSinceStartupAsDouble, s.AckSpeed);
                else if (any != null) any.Add(time, state);
            }
            ApplyCombat(s);
        }

        private void ReadInput()
        {
            var keys = Keyboard.current; var mouse = Mouse.current;
            if (keys == null || mouse == null || !(Application.isFocused || IgnoreFocus)) return;

            if (keys.tabKey.wasPressedThisFrame) NextTarget();
            if (keys.eKey.wasPressedThisFrame && Own != null) Own.NextFace();
            if (keys.gKey.wasPressedThisFrame) NextWeapon();
            if (keys.xKey.wasPressedThisFrame) SitOrStand();
            ReadSkillKeys(keys);
            float x = (keys.dKey.isPressed ? 1 : 0) - (keys.aKey.isPressed ? 1 : 0), z = (keys.wKey.isPressed ? 1 : 0) - (keys.sKey.isPressed ? 1 : 0);
            if (x != 0 || z != 0)
            {
                _walkingByKeys = true; LeaveTarget(); ForgetWants();
                if (Time.unscaledTime < _nextMove) return;
                // "Para cima" é para o fundo da tela, em qualquer giro da câmera.
                Vector3 direction = Quaternion.Euler(0, _camera.Yaw, 0) * new Vector3(x, 0, z).normalized;
                Vec2 to = _map.Step(_own.Position, new Vec2(direction.x, direction.z), 1.6f);
                if (_own.IsMoving || (to - _own.Position).Length > 0.02f) WalkTo(ToWorld(to), false);
                else if (!_own.IsMoving) _facing = Mathf.Atan2(direction.x, direction.z);
                return;
            }
            if (_walkingByKeys) { _walkingByKeys = false; Halt(); return; }

            if (mouse.leftButton.wasPressedThisFrame) _pressOnUi = IsPointerOverUi != null && IsPointerOverUi(mouse.position.ReadValue());
            if (!mouse.leftButton.isPressed || _pressOnUi || ClickTarget(mouse)) return;
            if (!mouse.leftButton.wasPressedThisFrame && Time.unscaledTime < _nextMove) return;
            var ray = _camera.GetComponent<Camera>().ScreenPointToRay(mouse.position.ReadValue());
            if (ray.direction.y < 0) { LeaveTarget(); ForgetWants(); WalkTo(MapView.GroundAt(_map, ray), true); }
        }

        public void WalkTo(Vector3 point, bool mark)
        {
            _nextMove = Time.unscaledTime + 0.12f; _sitUntil = 0;
            if (StandFirst(point, mark)) return;
            point.x = Mathf.Clamp(point.x, 0.01f, _map.WorldWidth - 0.01f);
            point.z = Mathf.Clamp(point.z, 0.01f, _map.WorldHeight - 0.01f);
            int seq = _own.WalkTo(new Vec2(point.x, point.z), Time.realtimeSinceStartupAsDouble);
            _connection.Send(MessageType.MoveTo, new MoveTo { X = point.x, Z = point.z, Seq = seq });
            if (!mark) return;
            if (_marker == null) _marker = MapView.Part(PrimitiveType.Cylinder, point, new Vector3(0.5f, 0.02f, 0.5f), _palette.Marker, transform);
            _marker.transform.position = new Vector3(point.x, 0.03f, point.z);
        }

        private void Halt()
        {
            _walkAfter = null;
            _nextMove = Time.unscaledTime + 0.12f;
            var (seq, at) = _own.Stop(Time.realtimeSinceStartupAsDouble);
            _connection.Send(MessageType.MoveTo, new MoveTo { X = at.X, Z = at.Z, Seq = seq });
        }

        // ---------------------------------------------------------------- sentar
        private const float StandSeconds = 0.4f;
        private float _sitUntil, _nextSit, _standAt;
        private (Vector3 Point, bool Mark)? _walkAfter;

        public void SitOrStand()
        {
            if (Own == null || Fallen) return;
            if (Own.Stance == Stance.Sitting) { _connection.Send(MessageType.Sit, new Sit { Down = false }); return; }
            if (Own.Stance == Stance.Ready) { Warned?.Invoke("Em combate não dá para sentar"); return; }
            SetTarget(null); ForgetWants();
            if (_own.IsMoving) Halt();
            _sitUntil = Time.unscaledTime + 1.5f; _nextSit = 0;
        }

        private void FollowRest()
        {
            // O servidor só senta quem já parou: insiste um pouco, até a parada chegar lá.
            if (_sitUntil > Time.unscaledTime && Time.unscaledTime >= _nextSit)
            {
                if (Own.Stance == Stance.Calm) { if (!_own.IsMoving) { _connection.Send(MessageType.Sit, new Sit { Down = true }); _nextSit = Time.unscaledTime + 0.25f; } }
                else _sitUntil = 0;
            }
            if (Fallen) _walkAfter = null;
            if (_walkAfter is { } walk && Time.unscaledTime >= _standAt) { _walkAfter = null; WalkTo(walk.Point, walk.Mark); }
        }

        /// <summary>Quem está sentado levanta antes de sair andando.</summary>
        private bool StandFirst(Vector3 point, bool mark)
        {
            if (_walkAfter == null)
            {
                if (Own == null || Own.Stance != Stance.Sitting || Time.unscaledTime < _standAt + 1f) return false;
                _connection.Send(MessageType.Sit, new Sit { Down = false }); _standAt = Time.unscaledTime + StandSeconds;
            }
            else if (Time.unscaledTime >= _standAt) return false;
            _walkAfter = (point, mark);
            return true;
        }

        private static Vector3 ToWorld(Vec2 p) => new Vector3(p.X, 0, p.Z);

        public void SetMuted(string name, bool on)
        {
            LastMuteRequest = name;
            _connection?.Send(MessageType.Mute, new Mute { Name = name, On = on });
        }

        /// <param name="to">Nome de quem recebe, na mensagem privada.</param>
        public void Say(string text, Channel channel = Channel.Near, string to = "") => _connection?.Send(MessageType.Say, new Say { Text = text, Channel = channel, To = to });
    }
}
