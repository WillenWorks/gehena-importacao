using System;

namespace Gehena.Rules;

/// <summary>
/// Ritmo de evolução. São dois níveis: o do personagem dá pontos de atributo, e o da classe dá pontos de habilidade.
/// Metas do personagem: nível 10 em 1 hora, 20 em 6, 30 em 15. A classe começa no 1 na troca e anda sempre mais devagar:
/// cerca de 6 níveis de classe para cada 10 de personagem. Chega ao 13 (as três primeiras habilidades completas) perto do 31 e ao 30 no 60.
/// </summary>
public static class Progression
{
    /// <summary>Nível de personagem em que o Aprendiz para e escolhe a classe.</summary>
    public const int ClassChangeLevel = 10;

    /// <summary>Vale igual para o personagem e para a classe.</summary>
    public static int FromMonster(int monsterLevel, int playerLevel)
    {
        // Monstro bem mais fraco quase não ensina; bem mais forte ensina só um pouco mais.
        float fit = Math.Clamp(1f + 0.1f * (monsterLevel - playerLevel), 0.1f, 1.3f);
        return Math.Max(1, (int)MathF.Round((10f + 3f * monsterLevel) * fit));
    }

    /// <summary>Níveis de classe por nível de personagem.</summary>
    public const float ClassPace = 0.58f;

    /// <summary>Experiência para passar deste nível para o seguinte: minutos previstos, a 4,5 abates por minuto.</summary>
    public static int ToNext(int level) => (int)MathF.Round(Needed(level));

    /// <summary>
    /// Experiência para passar deste nível de classe para o seguinte: a do personagem no nível em que a pessoa costuma estar,
    /// dividida pelo ritmo. Por isso a classe é mais lenta em qualquer altura do jogo.
    /// </summary>
    public static int ToNextClass(int classLevel) => (int)MathF.Round(Needed(ClassChangeLevel + (classLevel - 1) / ClassPace) / ClassPace);

    private static float Needed(float level) => (0.5f + 0.5f * MathF.Pow(level, 1.5f)) * 4.5f * (10f + 3f * level);

    public static int SkillPointsEarned(int classLevel) => Math.Max(0, classLevel - 1);
}
