using System.Collections.Generic;
using MessagePack;

namespace Gehena.Protocol;

public static class ProtocolInfo
{
    /// <summary>Subir a cada mudança incompatível. O servidor recusa client de outra versão.</summary>
    public const int Version = 10;
    public const int DefaultPort = 7777;
}

public enum MessageType : byte
{
    // client para servidor
    Hello = 1,
    Ready = 2,
    MoveTo = 3,
    Say = 4,
    Ping = 5,
    Mute = 6,
    Attack = 7,
    Rise = 8,
    UseSkill = 9,
    RaiseAttribute = 10,
    RaiseSkill = 11,
    ChooseClass = 12,
    Invite = 13,
    AnswerInvite = 14,
    LeaveGroup = 15,
    RemoveMember = 16,
    ConfigureGroup = 17,
    PassLead = 18,
    Sit = 19,
    Equip = 20,
    AskArrows = 21,

    // servidor para client
    Welcome = 101,
    Refused = 102,
    Snapshot = 103,
    Said = 104,
    Pong = 105,
    MuteReply = 106,
    Sheet = 107,
    Invited = 108,
    GroupState = 109,
    GroupVitals = 110,
    Notice = 111,
    Bag = 112,
}

public enum RefusalReason : byte { Version = 1, Ticket = 2, Full = 3, Replaced = 4, ShuttingDown = 5 }

/// <summary>Primeira mensagem. O bilhete vem da API, vale uma vez e expira em 30 segundos.</summary>
[MessagePackObject]
public sealed class Hello
{
    [Key(0)] public int Version { get; set; }
    [Key(1)] public string Ticket { get; set; } = "";
}

/// <summary>Client terminou de carregar o mapa. Só depois disso o personagem existe no mundo.</summary>
[MessagePackObject]
public sealed class Ready { }

[MessagePackObject]
public sealed class MoveTo
{
    [Key(0)] public float X { get; set; }
    [Key(1)] public float Z { get; set; }
    /// <summary>Número do pedido, crescente. Volta em <see cref="Snapshot.Ack"/>.</summary>
    [Key(2)] public int Seq { get; set; }
}

/// <summary>
/// Atacar até o alvo cair ou vir outro pedido; 0 desiste. O client anda até perto, e o servidor só bate
/// quando o personagem está parado, ao alcance e sem parede no meio.
/// </summary>
[MessagePackObject]
public sealed class Attack
{
    [Key(0)] public int Target { get; set; }
}

/// <summary>Caiu e quer se levantar junto da lâmpada mais próxima.</summary>
[MessagePackObject]
public sealed class Rise { }

/// <summary>Sentar para descansar, ou levantar. Só senta quem está parado e em paz; andar, agir ou apanhar levanta.</summary>
[MessagePackObject]
public sealed class Sit
{
    [Key(0)] public bool Down { get; set; }
}

/// <summary>Vestir um item da bolsa, ou tirar o do braço esquerdo. A arma só se troca por outra.</summary>
[MessagePackObject]
public sealed class Equip
{
    [Key(0)] public int Item { get; set; }
    [Key(1)] public bool On { get; set; }
}

/// <summary>Pedir flechas a quem ensina, até existirem lojas.</summary>
[MessagePackObject]
public sealed class AskArrows { }

/// <summary>Usar uma habilidade da própria classe. Em si, o alvo é o próprio id.</summary>
[MessagePackObject]
public sealed class UseSkill
{
    [Key(0)] public string Skill { get; set; } = "";
    [Key(1)] public int Target { get; set; }
}

[MessagePackObject]
public sealed class RaiseAttribute
{
    /// <summary>Posição em Gehena.Rules.Attribute.</summary>
    [Key(0)] public byte Attribute { get; set; }
    [Key(1)] public byte Times { get; set; } = 1;
}

[MessagePackObject]
public sealed class RaiseSkill
{
    [Key(0)] public string Skill { get; set; } = "";
}

/// <summary>Só vale para Aprendiz no nível 10, perto de quem ensina. Os pontos de atributo voltam.</summary>
[MessagePackObject]
public sealed class ChooseClass
{
    [Key(0)] public string Class { get; set; } = "";
}

/// <summary>Convidar alguém do mesmo mapa para o grupo. Cria o grupo se ainda não há um.</summary>
[MessagePackObject]
public sealed class Invite
{
    [Key(0)] public string Name { get; set; } = "";
}

[MessagePackObject]
public sealed class AnswerInvite
{
    [Key(0)] public bool Accepted { get; set; }
}

[MessagePackObject]
public sealed class LeaveGroup { }

/// <summary>Só quem lidera pode retirar alguém.</summary>
[MessagePackObject]
public sealed class RemoveMember
{
    [Key(0)] public int Key { get; set; }
}

/// <summary>Escolhas de quem lidera.</summary>
[MessagePackObject]
public sealed class ConfigureGroup
{
    /// <summary>Dividir a experiência por igual, ou cada um ganhar pelo próprio dano.</summary>
    [Key(0)] public bool Share { get; set; }
}

[MessagePackObject]
public sealed class PassLead
{
    [Key(0)] public int Key { get; set; }
}

/// <summary>Deixar de ouvir alguém, ou voltar a ouvir.</summary>
[MessagePackObject]
public sealed class Mute
{
    [Key(0)] public string Name { get; set; } = "";
    [Key(1)] public bool On { get; set; }
}

public enum MuteOutcome : byte { List = 0, Muted = 1, Unmuted = 2, NotFound = 3, Yourself = 4, Full = 5, Failed = 6 }

/// <summary>Resultado de um pedido de silenciar e a lista atual. Também chega ao entrar no mundo.</summary>
[MessagePackObject]
public sealed class MuteReply
{
    [Key(0)] public MuteOutcome Outcome { get; set; }
    [Key(1)] public List<string> Names { get; set; } = new List<string>();
}

/// <summary>Quem escuta uma fala.</summary>
public enum Channel : byte { Near = 0, Group = 1, Private = 2 }

[MessagePackObject]
public sealed class Say
{
    [Key(0)] public string Text { get; set; } = "";
    [Key(1)] public Channel Channel { get; set; }
    /// <summary>Nome de quem recebe, só na mensagem privada.</summary>
    [Key(2)] public string To { get; set; } = "";
}

[MessagePackObject]
public sealed class Ping
{
    [Key(0)] public long ClientTime { get; set; }
}

[MessagePackObject]
public sealed class Welcome
{
    [Key(0)] public int YourId { get; set; }
    [Key(1)] public string Name { get; set; } = "";
    [Key(2)] public string MapId { get; set; } = "";
    [Key(3)] public float X { get; set; }
    [Key(4)] public float Z { get; set; }
}

[MessagePackObject]
public sealed class Refused
{
    [Key(0)] public RefusalReason Reason { get; set; }
}

public enum EntityType : byte { Player = 0, Monster = 1, Npc = 2 }

/// <summary>Chega quando alguém aparece, e de novo se o nível ou a classe mudar.</summary>
[MessagePackObject]
public struct EntityInfo
{
    [Key(0)] public int Id { get; set; }
    [Key(1)] public string Name { get; set; }
    [Key(2)] public string Kind { get; set; }
    [Key(3)] public int Level { get; set; }
    [Key(4)] public EntityType Type { get; set; }
    /// <summary>Elemento de quem apanha, em Gehena.Rules.Element.</summary>
    [Key(5)] public byte Element { get; set; }
    /// <summary>Fala de quem conversa; vazio nos outros.</summary>
    [Key(6)] public string? Text { get; set; }
    /// <summary>Metade da largura do corpo, em metros: soma no alcance e na área de clique.</summary>
    [Key(7)] public float Radius { get; set; }
    /// <summary>Id da arma e do que vai no braço esquerdo; vazio em quem não veste nada.</summary>
    [Key(8)] public string? Weapon { get; set; }
    [Key(9)] public string? Arm { get; set; }
    /// <summary>Está com o arco e sem flechas.</summary>
    [Key(10)] public bool Empty { get; set; }
    /// <summary>Aparência das pessoas, em Gehena.Rules.Look; zero nos outros.</summary>
    [Key(11)] public int Look { get; set; }
    [IgnoreMember] public readonly bool Monster => Type == EntityType.Monster;
}

/// <summary>Como a pessoa está. Em guarda, a arma está na mão; em paz ou sentada, guardada.</summary>
public enum Stance : byte { Calm = 0, Ready = 1, Sitting = 2 }

[MessagePackObject]
public struct EntityState
{
    [Key(0)] public int Id { get; set; }
    /// <summary>Posição em centímetros: ocupa menos na rede do que um float.</summary>
    [Key(1)] public int Xcm { get; set; }
    [Key(2)] public int Zcm { get; set; }
    /// <summary>Direção em 256 passos de volta completa.</summary>
    [Key(3)] public byte Heading { get; set; }
    [Key(4)] public bool Moving { get; set; }
    /// <summary>Vida de 0 a 100. Zero só para quem caiu.</summary>
    [Key(5)] public byte Health { get; set; }
    [Key(6)] public Stance Stance { get; set; }
}

/// <summary>Um golpe ou uma cura. Dano 0 é erro.</summary>
[MessagePackObject]
public struct Hit
{
    [Key(0)] public int From { get; set; }
    [Key(1)] public int To { get; set; }
    [Key(2)] public int Damage { get; set; }
    [Key(3)] public bool Grace { get; set; }
    [Key(4)] public bool Heal { get; set; }
    /// <summary>1 é vantagem de elemento, -1 é desvantagem.</summary>
    [Key(5)] public sbyte Advantage { get; set; }
    [Key(6)] public byte Element { get; set; }
}

/// <summary>Por que uma habilidade pedida não saiu.</summary>
public enum Stopped : byte { None = 0, Moved = 1, TargetGone = 2, OutOfReach = 3, NoResource = 4, NoArrows = 5 }

public enum ActPhase : byte { Casting = 0, Done = 1, Cancelled = 2 }

/// <summary>Alguém começou, terminou ou perdeu uma habilidade.</summary>
[MessagePackObject]
public struct Act
{
    [Key(0)] public int From { get; set; }
    [Key(1)] public int To { get; set; }
    [Key(2)] public string Skill { get; set; }
    [Key(3)] public ActPhase Phase { get; set; }
    /// <summary>Duração da conjuração; ao terminar, a recarga.</summary>
    [Key(4)] public float Seconds { get; set; }
    /// <summary>Segundos até a próxima ação, seja qual for.</summary>
    [Key(5)] public float Pause { get; set; }
    [Key(6)] public Stopped Why { get; set; }
    /// <summary>Nome para mostrar.</summary>
    [Key(7)] public string Name { get; set; }
}

[MessagePackObject]
public sealed class SkillInfo
{
    [Key(0)] public string Id { get; set; } = "";
    [Key(1)] public string Name { get; set; } = "";
    [Key(2)] public int Level { get; set; }
    [Key(3)] public int MaxLevel { get; set; }
    /// <summary>Em Gehena.Rules.SkillTarget.</summary>
    [Key(4)] public byte Target { get; set; }
    [Key(5)] public float Range { get; set; }
    [Key(6)] public int Cost { get; set; }
    [Key(7)] public string Text { get; set; } = "";
    /// <summary>Vazio no último nível.</summary>
    [Key(8)] public string NextText { get; set; } = "";
    [Key(9)] public byte Element { get; set; }
    /// <summary>Segundos conjurando, já com os atributos; 0 sai na hora.</summary>
    [Key(10)] public float Cast { get; set; }
    [Key(11)] public float Cooldown { get; set; }
    /// <summary>Magia: só mira em quem está à vista. Golpe obriga a chegar perto.</summary>
    [Key(12)] public bool Magic { get; set; }
}

[MessagePackObject]
public struct BoostInfo
{
    [Key(0)] public string Skill { get; set; }
    [Key(1)] public string Name { get; set; }
    [Key(2)] public float Seconds { get; set; }
}

[MessagePackObject]
public struct ClassChoice
{
    [Key(0)] public string Id { get; set; }
    [Key(1)] public string Name { get; set; }
    [Key(2)] public string Text { get; set; }
}

/// <summary>A ficha de quem recebe. Vem inteira a cada mudança; vida, MP e experiência vêm no estado.</summary>
[MessagePackObject]
public sealed class Sheet
{
    [Key(0)] public string ClassId { get; set; } = "";
    [Key(1)] public string ClassName { get; set; } = "";
    [Key(2)] public string ResourceName { get; set; } = "";
    [Key(3)] public int Level { get; set; }
    /// <summary>0 quando não há mais nível a ganhar nesta classe.</summary>
    [Key(4)] public int XpToNext { get; set; }
    /// <summary>Na ordem de Gehena.Rules.Attribute.</summary>
    [Key(5)] public int[] Attributes { get; set; } = System.Array.Empty<int>();
    [Key(6)] public int Points { get; set; }
    [Key(7)] public int SkillPoints { get; set; }
    [Key(8)] public float Damage { get; set; }
    [Key(9)] public float Defense { get; set; }
    [Key(10)] public float AttackInterval { get; set; }
    [Key(11)] public float Accuracy { get; set; }
    [Key(12)] public float Dodge { get; set; }
    [Key(13)] public float Grace { get; set; }
    [Key(14)] public float Healing { get; set; }
    [Key(15)] public float WalkSpeed { get; set; }
    [Key(16)] public float AttackRange { get; set; }
    [Key(17)] public List<SkillInfo> Skills { get; set; } = new List<SkillInfo>();
    [Key(18)] public List<BoostInfo> Boosts { get; set; } = new List<BoostInfo>();
    /// <summary>Só vem preenchido para quem já pode escolher a classe.</summary>
    [Key(19)] public List<ClassChoice> Choices { get; set; } = new List<ClassChoice>();
    /// <summary>Nível da classe. MaxClassLevel é 1 quando a classe não tem nível próprio.</summary>
    [Key(20)] public int ClassLevel { get; set; }
    [Key(21)] public int MaxClassLevel { get; set; }
    [Key(22)] public int ClassXpToNext { get; set; }
    /// <summary>O golpe básico é magia.</summary>
    [Key(23)] public bool Magic { get; set; }
}

/// <summary>O que um jogador enxerga agora: quem entrou, quem saiu e onde cada um está.</summary>
[MessagePackObject]
public sealed class Snapshot
{
    [Key(0)] public int Tick { get; set; }
    [Key(1)] public List<EntityInfo> Entered { get; set; } = new List<EntityInfo>();
    [Key(2)] public List<int> Left { get; set; } = new List<int>();
    [Key(3)] public List<EntityState> States { get; set; } = new List<EntityState>();
    /// <summary>Último pedido de andar que o servidor atendeu para quem recebe, e quantos ciclos já andou desde então.</summary>
    [Key(4)] public int Ack { get; set; }
    [Key(5)] public int AckTicks { get; set; }
    /// <summary>Vida exata de quem recebe.</summary>
    [Key(6)] public int Health { get; set; }
    [Key(7)] public int MaxHealth { get; set; }
    [Key(8)] public List<Hit> Hits { get; set; } = new List<Hit>();
    [Key(9)] public int Resource { get; set; }
    [Key(10)] public int MaxResource { get; set; }
    [Key(11)] public int Xp { get; set; }
    /// <summary>Velocidade usada no pedido de andar atendido: um reforço só vale a partir do pedido seguinte.</summary>
    [Key(12)] public float AckSpeed { get; set; }
    [Key(13)] public List<Act> Acts { get; set; } = new List<Act>();
    [Key(14)] public int ClassXp { get; set; }
    /// <summary>Flechas de quem recebe.</summary>
    [Key(15)] public int Arrows { get; set; }
}

[MessagePackObject]
public struct ItemInfo
{
    /// <summary>Número do item enquanto a pessoa está no mundo.</summary>
    [Key(0)] public int Key { get; set; }
    [Key(1)] public string Id { get; set; }
    [Key(2)] public string Name { get; set; }
    [Key(3)] public string Text { get; set; }
    /// <summary>Em Gehena.Rules.ItemPlace.</summary>
    [Key(4)] public byte Place { get; set; }
    [Key(5)] public int Quantity { get; set; }
    [Key(6)] public bool Worn { get; set; }
    /// <summary>Dá para vestir agora: a classe usa, e a arma da mão combina.</summary>
    [Key(7)] public bool Fits { get; set; }
}

/// <summary>Tudo o que a pessoa carrega. Vem inteira a cada mudança; a conta das flechas vem no estado.</summary>
[MessagePackObject]
public sealed class Bag
{
    [Key(0)] public List<ItemInfo> Items { get; set; } = new List<ItemInfo>();
}

[MessagePackObject]
public sealed class Said
{
    [Key(0)] public int Id { get; set; }
    [Key(1)] public string Name { get; set; } = "";
    [Key(2)] public string Text { get; set; } = "";
    [Key(3)] public Channel Channel { get; set; }
    /// <summary>Para quem foi, na cópia que volta a quem mandou uma mensagem privada.</summary>
    [Key(4)] public string To { get; set; } = "";
}

[MessagePackObject]
public sealed class Invited
{
    [Key(0)] public string Name { get; set; } = "";
    [Key(1)] public string ClassName { get; set; } = "";
    [Key(2)] public int Level { get; set; }
    [Key(3)] public float Seconds { get; set; }
}

[MessagePackObject]
public struct GroupMember
{
    /// <summary>Identifica a pessoa dentro do grupo, mesmo fora do jogo.</summary>
    [Key(0)] public int Key { get; set; }
    /// <summary>Id no mapa; 0 se está fora do jogo.</summary>
    [Key(1)] public int Id { get; set; }
    [Key(2)] public string Name { get; set; }
    [Key(3)] public string ClassName { get; set; }
    [Key(4)] public int Level { get; set; }
}

/// <summary>Chega a cada mudança. O primeiro da lista lidera; lista vazia é estar sem grupo.</summary>
[MessagePackObject]
public sealed class GroupState
{
    [Key(0)] public List<GroupMember> Members { get; set; } = new List<GroupMember>();
    /// <summary>A experiência está se dividindo por igual: quem lidera quer e os níveis estão próximos.</summary>
    [Key(1)] public bool Shares { get; set; }
    [Key(2)] public int LevelGap { get; set; }
    [Key(3)] public int MaxMembers { get; set; }
    /// <summary>Experiência a mais por quantas pessoas estão perto, começando em uma.</summary>
    [Key(4)] public float[] Bonus { get; set; } = System.Array.Empty<float>();
    [Key(5)] public float ShareDistance { get; set; }
    /// <summary>O que quem lidera escolheu.</summary>
    [Key(6)] public bool WantsShare { get; set; }
}

[MessagePackObject]
public struct MemberVitals
{
    [Key(0)] public int Key { get; set; }
    [Key(1)] public byte Health { get; set; }
    [Key(2)] public byte Resource { get; set; }
    [Key(3)] public int Xcm { get; set; }
    [Key(4)] public int Zcm { get; set; }
}

/// <summary>Vida, MP e lugar de cada um do grupo, duas vezes por segundo, mesmo fora da vista.</summary>
[MessagePackObject]
public sealed class GroupVitals
{
    [Key(0)] public List<MemberVitals> Members { get; set; } = new List<MemberVitals>();
}

/// <summary>Recado do servidor, mostrado na conversa.</summary>
[MessagePackObject]
public sealed class Notice
{
    [Key(0)] public string Text { get; set; } = "";
}

[MessagePackObject]
public sealed class Pong
{
    [Key(0)] public long ClientTime { get; set; }
}
