using System.Collections.Generic;
using System.Linq;
using Gehena.Protocol;
using Gehena.Rules;

namespace Gehena.Client.Core
{
    /// <summary>Bolsa, armas e flechas. O que cada um veste é o servidor que diz; aqui só se pede a troca.</summary>
    public sealed partial class Game
    {
        /// <summary>Daqui para baixo a contagem das flechas fica vermelha.</summary>
        public const int FewArrows = 30;

        /// <summary>O que ia no braço esquerdo com cada arma, para voltar junto com ela.</summary>
        private readonly Dictionary<string, string> _armWith = new Dictionary<string, string>();

        public Bag Bag { get; private set; }
        /// <summary>Flechas na bolsa.</summary>
        public int Quiver { get; private set; }
        /// <summary>Está com o arco, mesmo sem flechas.</summary>
        public bool UsesArrows => Own != null && Own.Info.Weapon == "arco";

        private void ApplyBag(Bag bag) => Bag = bag;

        private void ApplyArrows(int now)
        {
            if (now <= FewArrows && Quiver > FewArrows) Warned?.Invoke($"Restam {now} flechas");
            Quiver = now;
        }

        private void ForgetItems() { Bag = null; Quiver = 0; _armWith.Clear(); }

        /// <summary>A próxima arma da bolsa, sempre na mesma ordem.</summary>
        private void NextWeapon()
        {
            if (Bag == null) return;
            var weapons = Bag.Items.Where(i => i.Place == (byte)ItemPlace.Weapon && (i.Fits || i.Worn)).OrderBy(i => i.Key).ToList();
            int now = weapons.FindIndex(i => i.Worn);
            if (weapons.Count > 1) Equip(weapons[(now + 1) % weapons.Count], true);
            else Warned?.Invoke("Você só tem uma arma");
        }

        public void Equip(ItemInfo item, bool on)
        {
            if (Bag == null || Fallen) return;
            if (OwnCast != null) { Warned?.Invoke("Espere a habilidade sair para trocar"); return; }
            _connection?.Send(MessageType.Equip, new Equip { Item = item.Key, On = on });
            if (!on || item.Place != (byte)ItemPlace.Weapon) return;
            string Worn(ItemPlace place) => Bag.Items.Where(i => i.Worn && i.Place == (byte)place).Select(i => i.Id).FirstOrDefault();
            string arm = Worn(ItemPlace.Arm);
            if (Worn(ItemPlace.Weapon) is { } weapon) _armWith[weapon] = arm;
            if (_armWith.TryGetValue(item.Id, out string back) && back != null && back != arm)
                _connection?.Send(MessageType.Equip, new Equip { Item = Bag.Items.Where(i => i.Id == back).Select(i => i.Key).FirstOrDefault(), On = true });
        }

        /// <summary>Pede flechas a quem ensina.</summary>
        public void AskArrows() => _connection?.Send(MessageType.AskArrows, new AskArrows());
    }
}
