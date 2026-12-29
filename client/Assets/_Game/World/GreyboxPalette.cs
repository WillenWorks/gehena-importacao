using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>
    /// Materiais provisórios nas cores da "iluminura sombria": tinta, pergaminho, vinho, ouro velho e azul.
    /// O ouro fica só para o que importa: as lâmpadas e o próprio jogador.
    /// </summary>
    [CreateAssetMenu(menuName = "Gehena/Paleta provisória")]
    public sealed class GreyboxPalette : ScriptableObject
    {
        public Material Floor, FloorAlt, Wall, Salt, Trunk, Leaves, Pillar, Flame, Cloth, OwnCloth, Skin, Marker, Target;
        /// <summary>Na ordem de Gehena.Rules.Element.</summary>
        public Material[] Elements;
        /// <summary>Os modelos das pessoas, já com arte. O resto ainda é bloco.</summary>
        public PersonArt Man, Woman;
        public Material FurLight, FurRed, FurGrey, FurDark, White, Metal;
        /// <summary>Setas, clarões e brilhos.</summary>
        public Material Light;
    }
}
