using System;
using System.Collections.Generic;
using System.Globalization;
using Gehena.Client.Core;
using Gehena.Client.Net;
using Gehena.Client.World;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Gehena.Client.UI
{
    /// <summary>
    /// Abertura, entrar, criar conta, escolher, criar e apagar personagem. Confere os dados antes de enviar só para
    /// avisar mais rápido: quem decide é a API.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class EntryScreen : MonoBehaviour
    {
        private const string OpeningScreen = "tela-abertura", SignInScreen = "tela-entrar", AccountScreen = "tela-conta", CharactersScreen = "tela-personagens", CreateScreen = "tela-criar", DeleteScreen = "tela-apagar";
        private static readonly string[] Screens = { OpeningScreen, SignInScreen, AccountScreen, CharactersScreen, CreateScreen, DeleteScreen };

        [SerializeField] private Game _game;

        private readonly Dictionary<string, Action> _submit = new Dictionary<string, Action>();
        private readonly Dictionary<string, string> _back = new Dictionary<string, string>();
        private readonly Dictionary<string, string> _firstField = new Dictionary<string, string>
        {
            { SignInScreen, "entrar-email" }, { AccountScreen, "conta-email" }, { CreateScreen, "nome" }, { DeleteScreen, "apagar-nome" }
        };
        private VisualElement _root, _panel, _list;
        private Label _notice, _choiceNotice;
        private Look _look = Look.Default;
        private double _nextBlink;
        private ApiClient _api;
        private CharacterSummary[] _characters = Array.Empty<CharacterSummary>();
        private CharacterSummary _chosen;

        public string Screen { get; private set; }
        public bool Busy { get; private set; }
        public string Notice => _notice.text;
        public VisualElement Root => _root;

        private void OnEnable()
        {
            _root = GetComponent<UIDocument>().rootVisualElement;
            _panel = _root.Q("fundo"); _list = _root.Q("lista"); _notice = _root.Q<Label>("aviso"); _choiceNotice = _root.Q<Label>("aviso-escolha");

            Action(SignInScreen, "entrar", SignIn);
            Action(AccountScreen, "criar-conta", Register);
            Action(CharactersScreen, "jogar", Play);
            Action(CreateScreen, "criar", Create);
            Action(DeleteScreen, "apagar", Delete);
            _root.Q<Button>("ir-conta").clicked += () => Run(OpenAccount);
            Link("voltar-entrar", SignInScreen);
            Link("voltar-criar", CharactersScreen); Link("voltar-apagar", CharactersScreen); Link("ir-apagar", DeleteScreen);
            _back[AccountScreen] = SignInScreen; _back[CreateScreen] = CharactersScreen; _back[DeleteScreen] = CharactersScreen;
            _root.Q<Button>("sair").clicked += () => Run(async () => { await _api.SignOutAsync(); Show(SignInScreen); });
            _root.Q<Button>("fechar").clicked += Application.Quit;
            PrepareCreation();
            Field("nome").RegisterValueChangedCallback(_ => DescribeName());
            _root.RegisterCallback<KeyDownEvent>(OnKey, TrickleDown.TrickleDown);

            _game.Left += OnLeft;
            var s = ServerSettings.Load();
            _api = new ApiClient(s.api, s.fingerprint);
            Show(OpeningScreen);
        }

        private void OnDisable() => _game.Left -= OnLeft;

        private TextField Field(string name) => _root.Q<TextField>(name);
        private void Link(string button, string screen) => _root.Q<Button>(button).clicked += () => Show(screen);

        private void Action(string screen, string button, Func<Awaitable> work)
        {
            _submit[screen] = () => Run(work);
            _root.Q<Button>(button).clicked += _submit[screen];
        }

        private void OnKey(KeyDownEvent e)
        {
            if (Busy || Screen == null) return;
            // Enter num botão já o aciona; num campo de texto, envia a tela.
            if ((e.keyCode == KeyCode.Return || e.keyCode == KeyCode.KeypadEnter) && !(e.target is Button)) { e.StopPropagation(); if (_submit.TryGetValue(Screen, out var submit)) submit(); }
            else if (Screen == CharactersScreen && (e.keyCode == KeyCode.LeftArrow || e.keyCode == KeyCode.RightArrow)) { e.StopPropagation(); Choose(Array.IndexOf(_characters, _chosen) + (e.keyCode == KeyCode.LeftArrow ? -1 : 1)); }
            else if (e.keyCode == KeyCode.Escape && _back.TryGetValue(Screen, out string back)) { e.StopPropagation(); Show(back); }
        }

        private void Show(string screen, string notice = "", bool error = false)
        {
            if (screen == DeleteScreen)
            {
                if (_chosen == null) return;
                _root.Q<Label>("apagar-titulo").text = $"Apagar {_chosen.name}?";
            }
            Screen = screen;
            _root.Q("fundo").style.display = DisplayStyle.Flex;
            Display("painel", screen != OpeningScreen && screen != CharactersScreen); Display("marca", screen != CreateScreen); Display("giro", screen == CreateScreen);
            foreach (string s in Screens)
                _root.Q(s).style.display = s == screen ? DisplayStyle.Flex : DisplayStyle.None;
            // Senha não fica esperando na tela depois de usada.
            foreach (string f in new[] { "entrar-senha", "conta-senha", "conta-repetir", "nome", "apagar-nome" }) Field(f).value = "";
            DescribeName();
            Say(notice, error);
            if (screen == CreateScreen) { _look = AnyLook(); Dress(); }
            else if (screen == CharactersScreen || screen == DeleteScreen) DrawList(); else _game.Stage.Orbit();
            if (_firstField.TryGetValue(screen, out string first)) Field(first).schedule.Execute(() => Field(first).Focus());
        }

        private void Hide() { Screen = null; _root.Q("fundo").style.display = DisplayStyle.None; }

        private void Say(string text, bool error) { foreach (var l in new[] { _notice, _choiceNotice }) { l.text = text; l.EnableInClassList("erro", error); } }

        /// <summary>Uma ação por vez: enquanto espera a resposta, o painel fica travado.</summary>
        private async void Run(Func<Awaitable> work)
        {
            if (Busy) return;
            Busy = true; _panel.SetEnabled(false); Say("Um instante...", false);
            try { await work(); if (_notice.text == "Um instante...") Say("", false); }
            catch (ApiException e) { if (e.Code == "sessao") Show(SignInScreen, e.Message, true); else Say(e.Message, true); }
            catch (Exception e) { Debug.LogException(e); Say("Algo deu errado. Tente de novo.", true); }
            finally { Busy = false; if (_panel != null) _panel.SetEnabled(true); }
        }

        private static void Require(string problem) { if (problem != null) throw new ApiException("dados", problem); }

        private async Awaitable SignIn()
        {
            string email = Field("entrar-email").value, password = Field("entrar-senha").value;
            Require(AccountRules.EmailProblem(email));
            Require(password.Length == 0 ? "Digite a senha." : null);
            await _api.SignInAsync(email, password);
            await OpenCharacters();
        }

        private async Awaitable OpenAccount()
        {
            bool invite = (await _api.StatusAsync()).inviteRequired;
            Field("conta-convite").style.display = invite ? DisplayStyle.Flex : DisplayStyle.None;
            Show(AccountScreen);
        }

        private async Awaitable Register()
        {
            string email = Field("conta-email").value, password = Field("conta-senha").value;
            Require(AccountRules.EmailProblem(email));
            Require(AccountRules.PasswordProblem(password, email));
            Require(password != Field("conta-repetir").value ? "As duas senhas estão diferentes." : null);
            bool ok = DateTime.TryParseExact(Field("conta-nascimento").value.Trim(), new[] { "d/M/yyyy", "ddMMyyyy", "d-M-yyyy" },
                CultureInfo.InvariantCulture, DateTimeStyles.None, out var birth);
            Require(ok ? null : "Confira a data de nascimento. Exemplo: 25/03/1990.");
            var invite = Field("conta-convite");
            Require(invite.style.display == DisplayStyle.Flex && invite.value.Trim().Length == 0 ? "Digite o código do convite." : null);
            await _api.RegisterAsync(email, password, birth.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture), invite.value);
            Field("entrar-email").value = email;
            await OpenCharacters();
        }

        private async Awaitable OpenCharacters(string notice = "", bool error = false)
        {
            _characters = await _api.CharactersAsync();
            _chosen = _chosen == null ? null : Array.Find(_characters, c => c.id == _chosen.id);
            if (_chosen == null && _characters.Length > 0) _chosen = _characters[0];
            Show(CharactersScreen, notice, error);
        }

        private void DrawList()
        {
            _list.Clear();
            for (int i = 0; i < AccountRules.CharactersPerAccount; i++)
            {
                int which = i; bool used = i < _characters.Length;
                var slot = new Button(() => { if (used) Choose(which); else Show(CreateScreen); }) { name = i == _characters.Length ? "novo" : "vaga-" + (i + 1), userData = i };
                slot.AddToClassList("vaga");
                var card = new VisualElement { pickingMode = PickingMode.Ignore }; card.AddToClassList("ficha-vaga"); slot.Add(card);
                if (used)
                {
                    var c = _characters[i];
                    card.Add(Text(c.name, "nome")); card.Add(Text($"{c.className}, nível {c.level}", "detalhe")); card.Add(Text(c.mapName, "detalhe"));
                    slot.RegisterCallback<ClickEvent>(e => { if (e.clickCount == 2) _submit[CharactersScreen](); });
                }
                else { card.Add(Text("+", "mais-um")); card.Add(Text("Criar personagem", "detalhe")); }
                _list.Add(slot);
            }
            _game.Stage.Line(Array.ConvertAll(_characters, c => (c.kind, c.look)));
            Choose(Array.IndexOf(_characters, _chosen));
        }

        private void Choose(int which)
        {
            if (_characters.Length == 0) _chosen = null;
            else if (which >= 0 && which < _characters.Length) _chosen = _characters[which];
            which = Array.IndexOf(_characters, _chosen);
            for (int i = 0; i < _list.childCount; i++) _list[i].EnableInClassList("escolhida", i == which);
            _game.Stage.Mark(which);
            _root.Q("jogar").SetEnabled(_chosen != null); _root.Q("ir-apagar").SetEnabled(_chosen != null);
        }

        private static Label Text(string text, string style)
        {
            // Nome vem de outra máquina: nunca pode ser lido como marcação.
            var l = new Label(text) { enableRichText = false, pickingMode = PickingMode.Ignore };
            l.AddToClassList(style);
            return l;
        }

        private void DescribeName()
        {
            string typed = Field("nome").value, problem = CharacterNames.Problem(typed);
            _root.Q<Label>("nome-aviso").text = typed.Length == 0 ? $"De {CharacterNames.MinLength} a {CharacterNames.MaxLength} letras. Acentos podem."
                : problem ?? $"Vai aparecer como {CharacterNames.Format(typed)}.";
        }

        private void Display(string part, bool shown) => _root.Q(part).style.display = shown ? DisplayStyle.Flex : DisplayStyle.None;

        /// <summary>Um botão por cor, e o arrastar que gira o personagem.</summary>
        private void PrepareCreation()
        {
            void Colors(string row, Shade[] shades, Func<int, Look> with)
            {
                for (int i = 0; i < shades.Length; i++)
                {
                    int which = i; int rgb = shades[i].Rgb;
                    var b = new Button(() => { _look = with(which); Dress(); }) { name = $"{row}-{i}", tooltip = shades[i].Name };
                    b.AddToClassList("cor"); b.style.backgroundColor = (Color)new Color32((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb, 255);
                    _root.Q(row).Add(b);
                }
            }
            Colors("pele", Look.Skins, i => new Look(_look.Female, i, _look.Eyes, _look.Hair, _look.HairColor));
            Colors("olhos", Look.EyeColors, i => new Look(_look.Female, _look.Skin, i, _look.Hair, _look.HairColor));
            Colors("cor-cabelo", Look.HairColors, i => new Look(_look.Female, _look.Skin, _look.Eyes, _look.Hair, i));
            void Sex(string button, bool female) => _root.Q<Button>(button).clicked += () => { _look = new Look(female, _look.Skin, _look.Eyes, _look.Hair, _look.HairColor); Dress(); };
            Sex("masculino", false); Sex("feminino", true);
            void Hair(string button, int step) => _root.Q<Button>(button).clicked += () => { _look = new Look(_look.Female, _look.Skin, _look.Eyes, (_look.Hair + step + Look.Hairs) % Look.Hairs, _look.HairColor); Dress(); };
            Hair("cabelo-antes", -1); Hair("cabelo-depois", 1);
            _root.Q<Button>("girar-esquerda").clicked += () => _game.Stage.Turn(45); _root.Q<Button>("girar-direita").clicked += () => _game.Stage.Turn(-45);
            var drag = _root.Q("giro");
            drag.RegisterCallback<PointerDownEvent>(e => { if (e.target == drag) drag.CapturePointer(e.pointerId); });
            drag.RegisterCallback<PointerMoveEvent>(e => { if (drag.HasPointerCapture(e.pointerId)) _game.Stage.Turn(-0.6f * e.deltaPosition.x); });
            drag.RegisterCallback<PointerUpEvent>(e => drag.ReleasePointer(e.pointerId));
        }

        /// <summary>A criação abre com uma aparência qualquer: dá uma ideia do que existe, e ninguém começa igual ao outro.</summary>
        private static Look AnyLook()
        {
            int Any(int count) => UnityEngine.Random.Range(0, count);
            return new Look(Any(2) == 1, Any(Look.Skins.Length), Any(Look.EyeColors.Length), Any(Look.Hairs), Any(Look.HairColors.Length));
        }

        /// <summary>O que está sendo criado agora.</summary>
        public Look Creating => _look;

        private void Dress()
        {
            _game.Stage.One(_look);
            _root.Q("masculino").EnableInClassList("escolhida", !_look.Female); _root.Q("feminino").EnableInClassList("escolhida", _look.Female);
            void Row(string row, string label, Shade[] shades, int chosen)
            {
                _root.Q<Label>(row + "-nome").text = $"{label}: {shades[chosen].Name.ToLowerInvariant()}";
                for (int i = 0; i < shades.Length; i++) _root.Q($"{row}-{i}").EnableInClassList("escolhida", i == chosen);
            }
            Row("pele", "Pele", Look.Skins, _look.Skin); Row("olhos", "Olhos", Look.EyeColors, _look.Eyes); Row("cor-cabelo", "Cor do cabelo", Look.HairColors, _look.HairColor);
            _root.Q<Label>("cabelo-qual").text = $"{_look.Hair + 1} de {Look.Hairs}";
        }

        private void Update()
        {
            if (Screen == OpeningScreen)
            {
                if (Time.realtimeSinceStartupAsDouble > _nextBlink) { _nextBlink = Time.realtimeSinceStartupAsDouble + 1; _root.Q("convida").ToggleInClassList("apagado"); }
                if (Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame || Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame) Show(SignInScreen);
            }
        }

        /// <summary>Cada vaga fica em cima do seu personagem, em qualquer tamanho de janela.</summary>
        private void LateUpdate()
        {
            if (Screen != CharactersScreen || _root.panel == null) return;
            foreach (var slot in _list.Children()) slot.style.left = RuntimePanelUtils.CameraTransformWorldToPanel(_root.panel, _game.Stage.Spot((int)slot.userData), Camera.main).x;
        }

        private async Awaitable Create()
        {
            string name = Field("nome").value;
            Require(CharacterNames.Problem(name));
            await _api.CreateCharacterAsync(name, _look);
            await OpenCharacters();
            Choose(Array.FindIndex(_characters, c => c.name == CharacterNames.Format(name)));
        }

        private async Awaitable Delete()
        {
            await _api.DeleteCharacterAsync(_chosen.id, Field("apagar-nome").value);
            await OpenCharacters($"{_chosen.name} foi apagado.");
        }

        private async Awaitable Play()
        {
            Require(_chosen == null ? "Crie um personagem primeiro." : null);
            _game.Enter(await _api.TicketAsync(_chosen.id));
            Say("Abrindo os portões...", false);
            // O painel continua travado até o mundo responder.
            while (_game.Connecting) await Awaitable.NextFrameAsync();
            if (_game.Map != null) Hide();
        }

        private void OnLeft(string reason, bool error)
        {
            if (Screen != null) { Say(reason, error); return; } // nem chegou a entrar: continua na mesma tela
            Run(() => OpenCharacters(reason, error));
        }
    }
}
