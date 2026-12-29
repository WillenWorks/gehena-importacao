using Gehena.Client.Core;
using Gehena.Protocol;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Gehena.Client.UI
{
    /// <summary>Menu do Esc e lista de pessoas silenciadas.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class WorldMenu : MonoBehaviour
    {
        [SerializeField] private Game _game;
        private VisualElement _menu, _muted, _list;
        private bool _open;
        private int _closedAt = -10;

        private void OnEnable()
        {
            var root = GetComponent<UIDocument>().rootVisualElement;
            _menu = root.Q("menu"); _muted = root.Q("silenciados"); _list = root.Q("lista-silenciados");
            root.Q<Button>("continuar").clicked += Close;
            root.Q<Button>("ver-silenciados").clicked += () => { DrawMuted(); Show(_muted); };
            root.Q<Button>("silenciados-voltar").clicked += () => Show(_menu);
            root.Q<Button>("trocar").clicked += () => { Close(); _game.Leave(); };
            root.Q<Button>("sair-jogo").clicked += Application.Quit;
            _game.MutesChanged += OnMutes;
            Close();
        }

        private void OnDisable() => _game.MutesChanged -= OnMutes;

        private void Update()
        {
            _game.MenuOpen = _open || Time.frameCount - _closedAt <= 2;
            if (_game.Map == null) { if (_open) Close(); return; }
            var keys = Keyboard.current;
            if (keys == null || !keys.escapeKey.wasPressedThisFrame || _game.Typing) return;
            if (_open) Close();
            else if (_game.CloseTop != null && _game.CloseTop() || _game.DropTarget()) return;
            else { _open = _game.MenuOpen = true; Show(_menu); }
        }

        private void Show(VisualElement panel)
        {
            _menu.style.display = panel == _menu ? DisplayStyle.Flex : DisplayStyle.None;
            _muted.style.display = panel == _muted ? DisplayStyle.Flex : DisplayStyle.None;
        }

        private void Close() { _open = false; _closedAt = Time.frameCount; Show(null); }

        private void OnMutes(MuteReply _) => DrawMuted();

        private void DrawMuted()
        {
            _list.Clear();
            if (_game.Muted.Count == 0) _list.Add(new Label("Ninguém. Para silenciar, clique no nome da pessoa na conversa, ou nela com o botão direito.") { name = "ninguem" });
            foreach (string name in _game.Muted)
            {
                var row = new VisualElement(); row.AddToClassList("linha");
                row.Add(new Label(name) { enableRichText = false });
                row.Add(new Button(() => _game.SetMuted(name, false)) { text = "Voltar a ouvir", name = "ouvir-" + name });
                _list.Add(row);
            }
        }
    }
}
