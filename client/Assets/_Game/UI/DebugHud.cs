using Gehena.Client.Core;
using Gehena.Client.World;
using UnityEngine;

namespace Gehena.Client.UI
{
    /// <summary>
    /// Textos provisórios de dentro do mundo: nomes e números. Só desenha, não recebe entrada.
    /// Vida, alvo e dano ficam em <see cref="CombatHud"/>.
    /// </summary>
    public sealed class DebugHud : MonoBehaviour
    {
        private GUIStyle _label, _name, _mate;

        public Game Game { get; set; }
        public string Title { get; set; } = "";

        private void OnGUI()
        {
            if (Game.Map == null || Event.current.type != EventType.Repaint) return;
            float k = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(k, k, 1));
            if (_label == null)
            {
                _label = new GUIStyle(GUI.skin.label) { fontSize = 14, richText = false, normal = { textColor = new Color(0.93f, 0.87f, 0.74f) } };
                _name = new GUIStyle(_label) { alignment = TextAnchor.MiddleCenter, fontSize = 13 };
                _mate = new GUIStyle(_name) { normal = { textColor = new Color(0.62f, 0.86f, 0.62f) } };
            }
            GUI.Label(new Rect(14, 10, 700, 22), $"{Title}   |   {Game.PingMs:0} ms   |   {1f / Mathf.Max(0.0001f, Time.smoothDeltaTime):0} qps   |   {Game.Entities.Count} à vista{(Game.Own != null && Game.Own.Posed is { } face ? "   |   expressão: " + face.Label() : "")}", _label);
            var camera = Camera.main;
            foreach (var e in Game.Entities.Values)
            {
                // Nome de monstro só no alvo ou sob o cursor: um bando com nomes vira uma parede de letras.
                if (e.Info.Monster && (!e.Alive || (e != Game.Target && e != Game.Hovered))) continue;
                Vector3 p = camera.WorldToScreenPoint(e.transform.position + Vector3.up * (e.Height + (e.Info.Monster ? 0.5f : 0.25f)));
                if (p.z > 0 && !Covered(p, k)) GUI.Label(new Rect(p.x / k - 80, (Screen.height - p.y) / k - 11, 160, 22), e.Label, Game.IsMate(e.Info.Id) ? _mate : _name);
            }
            if (!Game.Typing) GUI.Label(new Rect(14, 720 - 38, 1262, 22), "Clique: ir ou atacar   WASD: andar   Tab: alvo   1-3: usar   C: ficha   K: habilidades   B: bolsa   Botão direito: girar   Roda: zoom (Ctrl: rosto)   E: rosto   G: arma   X: sentar   Enter: falar   Esc: menu", _label);
        }

        /// <summary>Estes textos são desenhados por cima de tudo: o nome não aparece se tocar numa caixa da interface.</summary>
        private bool Covered(Vector2 p, float k)
        {
            if (Game.IsPointerOverUi == null) return false;
            float half = 45 * k;
            return Game.IsPointerOverUi(p) || Game.IsPointerOverUi(p + Vector2.left * half) || Game.IsPointerOverUi(p + Vector2.right * half);
        }
    }
}
