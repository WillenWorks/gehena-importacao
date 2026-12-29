namespace Gehena.Rules;

/// <summary>Constantes do mundo que client e servidor precisam conhecer.</summary>
public static class WorldRules
{
    public const int TicksPerSecond = 20;
    /// <summary>O estado sai a cada dois ciclos: dez vezes por segundo.</summary>
    public const int TicksPerSnapshot = 2;
    public const float TickSeconds = 1f / TicksPerSecond;
    public const float ViewDistance = 30f;
    public const int MaxVisible = 80;
    public const float WalkSpeed = 4.5f;
    /// <summary>Metade da largura de uma pessoa, em metros. Ninguém anda mais perto do que isto de uma parede.</summary>
    public const float BodyRadius = 0.3f;
    /// <summary>Até onde uma pessoa enxerga um alvo, se não houver parede no meio. Além disto, magia não mira e golpe obriga a chegar perto.</summary>
    public const float TargetDistance = 16f;
    /// <summary>Alcance de quem luta de perto, do centro de quem bate até a borda do corpo de quem apanha.</summary>
    public const float MeleeReach = 1f;
    public const float SpeechDistance = 20f;
    public const int MaxSpeechLength = 200;
}
