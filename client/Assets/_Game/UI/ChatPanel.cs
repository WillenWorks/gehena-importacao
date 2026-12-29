using System.Collections.Generic;
using System.Linq;
using Gehena.Client.Core;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Gehena.Client.UI
{
    /// <summary>Conversa. Enter abre e envia, Esc desiste, Tab troca o canal (/g, /p Nome, /r e /l fazem o mesmo). Clicar num nome, ou em alguém com o botão direito, abre o que dá para fazer com a pessoa.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class ChatPanel : MonoBehaviour
    {
        private const int MaxLines = 8;

        [SerializeField] private Game _game;
        private readonly List<Said> _said = new List<Said>();
        private VisualElement _world, _lines, _person;
        private Button _inviteButton, _removeButton, _leadButton;
        private TextField _field;
        private string _chosen;
        private Label _channelName;
        private Channel _channel;
        // Com quem é a conversa privada, e quem escreveu por último.
        private string _to = "", _lastFrom = "";
        private bool _open;
        // A tecla que fecha a caixa ainda conta como apertada no resto do quadro: sem esta espera,
        // o mesmo Enter reabriria a caixa e o mesmo Esc abriria o menu.
        private int _closedAt = -10, _openedAt;

        /// <summary>O que está escrito na tela, para a prova automática.</summary>
        public IEnumerable<string> Lines => _said.Select(l => l.Name == null ? l.Text : Title(l) + ": " + l.Text);

        private void OnEnable()
        {
            var root = GetComponent<UIDocument>().rootVisualElement;
            _world = root.Q("mundo"); _lines = root.Q("linhas"); _person = root.Q("pessoa");
            _field = root.Q<TextField>("conversa"); _channelName = root.Q<Label>("canal");
            _field.maxLength = WorldRules.MaxSpeechLength;
            // Enter e Esc são lidos em Update; aqui só não deixam o campo reagir e perder o foco antes disso.
            _field.RegisterCallback<KeyDownEvent>(e => { if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter or KeyCode.Escape) e.StopPropagation(); if (e.keyCode == KeyCode.Tab || e.character == '\t') { e.StopPropagation(); _field.focusController.IgnoreEvent(e); } }, TrickleDown.TrickleDown);
            _field.RegisterCallback<NavigationMoveEvent>(e => { e.StopPropagation(); _field.focusController.IgnoreEvent(e); }, TrickleDown.TrickleDown);
            _field.RegisterValueChangedCallback(e => { if (_open && e.newValue.StartsWith("/") && e.newValue.EndsWith(" ") && Command(e.newValue, out string rest)) _field.SetValueWithoutNotify(rest); });
            _field.RegisterCallback<NavigationSubmitEvent>(e => e.StopPropagation(), TrickleDown.TrickleDown);
            _field.RegisterCallback<NavigationCancelEvent>(e => e.StopPropagation(), TrickleDown.TrickleDown);
            _field.RegisterCallback<FocusOutEvent>(_ => { if (_open) Close(); });
            root.Q<Button>("mensagem-privada").clicked += () => { _channel = Channel.Private; _to = _chosen; HidePerson(); Open(); };
            root.Q<Button>("silenciar").clicked += () => { _game.SetMuted(_chosen, true); HidePerson(); };
            _inviteButton = root.Q<Button>("convidar"); _removeButton = root.Q<Button>("retirar");
            _inviteButton.clicked += () => { _game.AskInvite(_chosen); HidePerson(); };
            _removeButton.clicked += () => { if (_game.Mate(_chosen) is { } m) _game.AskRemoveMember(m.Key); HidePerson(); };
            _leadButton = root.Q<Button>("passar-lideranca");
            _leadButton.clicked += () => { if (_game.Mate(_chosen) is { } m) _game.AskPassLead(m.Key); HidePerson(); };
            foreach (var b in _person.Query<Button>().ToList()) b.focusable = false;
            root.Q<Button>("pessoa-fechar").clicked += HidePerson;
            _game.Heard += Add;
            _game.PersonPicked += OnPicked;
            _game.MutesChanged += OnMutes;
            _game.IsPointerOverUi = at => root.panel.Pick(RuntimePanelUtils.ScreenToPanel(root.panel, new Vector2(at.x, UnityEngine.Screen.height - at.y))) != null;
            _field.style.display = _channelName.style.display = DisplayStyle.None;
            HidePerson();
        }

        private void OnDisable() { _game.Heard -= Add; _game.PersonPicked -= OnPicked; _game.MutesChanged -= OnMutes; }

        private void Update()
        {
            bool inside = _game.Map != null;
            _world.style.display = inside ? DisplayStyle.Flex : DisplayStyle.None;
            _game.Typing = _open || Time.frameCount - _closedAt <= 2;
            if (!inside)
            {
                if (_open) Close();
                if (_said.Count > 0) { _said.Clear(); Draw(); _channel = Channel.Near; _to = _lastFrom = ""; }
                HidePerson();
                return;
            }
            var keys = Keyboard.current;
            if (keys == null) return;
            bool enter = keys.enterKey.wasPressedThisFrame || keys.numpadEnterKey.wasPressedThisFrame;
            if (_open)
            {
                if (keys.tabKey.wasPressedThisFrame) NextChannel();
                if (Time.frameCount == _openedAt || !(enter || keys.escapeKey.wasPressedThisFrame)) return;
                string text = _field.value.Trim();
                if (enter && text.StartsWith("/")) { if (Command(text + " ", out string rest)) text = rest.Trim(); else { text = ""; Tell("Use /g para o grupo, /p Nome para uma pessoa, /r para responder e /l para quem está perto."); } }
                if (enter && text.Length > 0) _game.Say(text, _channel, _channel == Channel.Private ? _to : "");
                Close();
            }
            else if (enter && !_game.Typing && !_game.MenuOpen) Open();
        }

        private void Open()
        {
            _open = _game.Typing = true; _openedAt = Time.frameCount;
            if (_channel == Channel.Group && _game.Group == null) _channel = Channel.Near;
            _field.value = ""; _field.style.display = _channelName.style.display = DisplayStyle.Flex;
            ShowChannel();
            _field.schedule.Execute(() => _field.Focus());
        }

        private void Close() { _open = false; _closedAt = Time.frameCount; _field.style.display = _channelName.style.display = DisplayStyle.None; }

        /// <summary>Perto, grupo (se houver) e a última pessoa com quem se falou em particular.</summary>
        private void NextChannel()
        {
            if (_to == "") _to = _lastFrom;
            if (_channel == Channel.Near && _game.Group != null) _channel = Channel.Group;
            else if (_channel != Channel.Private && _to != "") _channel = Channel.Private;
            else _channel = Channel.Near;
            ShowChannel();
        }

        private void ShowChannel()
        {
            _channelName.text = _channel == Channel.Group ? "Grupo" : _channel == Channel.Private ? "Para " + _to : "Perto";
            _channelName.EnableInClassList("do-grupo", _channel == Channel.Group); _channelName.EnableInClassList("privada", _channel == Channel.Private);
        }

        /// <summary>Lê /g, /l, /r e /p Nome no começo do texto e troca o canal.</summary>
        /// <returns>Falso se ainda falta algo ou se o comando não existe: o texto fica como está.</returns>
        private bool Command(string text, out string rest)
        {
            rest = text;
            int space = text.IndexOf(' ');
            string what = text.Substring(0, space).ToLowerInvariant(), after = text.Substring(space + 1);
            switch (what)
            {
                case "/g": _channel = Channel.Group; break;
                case "/l": _channel = Channel.Near; break;
                case "/r": if (_lastFrom == "") return false; _channel = Channel.Private; _to = _lastFrom; break;
                case "/p":
                    after = after.TrimStart(); int end = after.IndexOf(' ');
                    if (end <= 0) return false;
                    _channel = Channel.Private; _to = after.Substring(0, end); after = after.Substring(end + 1); break;
                default: return false;
            }
            rest = after; ShowChannel();
            return true;
        }

        private static string Title(Said s) => s.Channel == Channel.Group ? "[Grupo] " + s.Name : s.Channel != Channel.Private ? s.Name : s.To != "" ? "Para " + s.To : "De " + s.Name;

        private void Tell(string text) => Add(new Said { Name = null, Text = text });

        private void Add(Said said)
        {
            if (said.Channel == Channel.Private && said.To == "") _lastFrom = said.Name;
            _said.Add(said);
            if (_said.Count > MaxLines) _said.RemoveAt(0);
            Draw();
        }

        private void Draw()
        {
            _lines.Clear();
            foreach (var said in _said)
            {
                string name = said.Name;
                var row = new VisualElement { pickingMode = PickingMode.Ignore };
                row.AddToClassList("fala");
                row.EnableInClassList("do-grupo", said.Channel == Channel.Group); row.EnableInClassList("privada", said.Channel == Channel.Private);
                if (name != null)
                {
                    if (said.Channel == Channel.Private && said.To != "") name = said.To;
                    bool own = name == _game.OwnName;
                    var who = new Label(Title(said) + ":") { enableRichText = false, pickingMode = own ? PickingMode.Ignore : PickingMode.Position };
                    who.AddToClassList("quem");
                    who.EnableInClassList("outra-pessoa", !own);
                    if (!own) who.RegisterCallback<ClickEvent>(e => ShowPerson(name, e.position));
                    row.Add(who);
                }
                // O texto vem de outra máquina: nunca pode ser lido como marcação.
                var words = new Label(said.Text) { enableRichText = false, pickingMode = PickingMode.Ignore };
                words.AddToClassList(name == null ? "aviso-mundo" : "texto");
                row.Add(words);
                _lines.Add(row);
            }
        }

        private void OnPicked(string name, Vector2 screen) =>
            ShowPerson(name, RuntimePanelUtils.ScreenToPanel(_world.panel, new Vector2(screen.x, UnityEngine.Screen.height - screen.y)));

        private void ShowPerson(string name, Vector2 at)
        {
            _chosen = name;
            _person.Q<Label>("pessoa-nome").text = name;
            bool mate = _game.Mate(name) != null;
            _inviteButton.style.display = !mate && (_game.Group == null || _game.Leads) ? DisplayStyle.Flex : DisplayStyle.None;
            _removeButton.style.display = mate && _game.Leads ? DisplayStyle.Flex : DisplayStyle.None;
            _leadButton.style.display = mate && _game.Leads && _game.Mate(name)?.Id != 0 ? DisplayStyle.Flex : DisplayStyle.None;
            // Abre para cima, como pede a conversa no pé da tela; perto do topo, para baixo.
            _person.style.left = Mathf.Min(at.x, _world.worldBound.width - 200);
            _person.style.bottom = at.y > 230 ? _world.worldBound.height - at.y + 8 : StyleKeyword.Auto;
            _person.style.top = at.y > 230 ? StyleKeyword.Auto : at.y + 8;
            _person.style.display = DisplayStyle.Flex;
        }

        private void HidePerson() => _person.style.display = DisplayStyle.None;

        private void OnMutes(MuteReply r)
        {
            string name = _game.LastMuteRequest;
            switch (r.Outcome)
            {
                case MuteOutcome.Muted:
                    _said.RemoveAll(l => l.Name == name);
                    Tell($"Você não vai mais ouvir {name}. Para desfazer: Esc, Pessoas silenciadas.");
                    break;
                case MuteOutcome.Unmuted: Tell($"Você voltou a ouvir {name}."); break;
                case MuteOutcome.NotFound: Tell($"Não há ninguém com o nome {name}."); break;
                case MuteOutcome.Yourself: Tell("Não dá para silenciar a si mesmo."); break;
                case MuteOutcome.Full: Tell("Sua lista de pessoas silenciadas está cheia."); break;
                case MuteOutcome.Failed: Tell("Não foi possível agora. Tente de novo."); break;
            }
        }
    }
}
