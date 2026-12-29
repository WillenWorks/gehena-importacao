using System.Collections.Generic;
using Gehena.Client.Core;
using Gehena.Protocol;
using UnityEngine;
using UnityEngine.UIElements;

namespace Gehena.Client.UI
{
    /// <summary>O grupo à esquerda, com a vida de cada um, e a janela de convite.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class GroupPanel : MonoBehaviour
    {
        [SerializeField] private Game _game;
        private VisualElement _panel, _rows, _invite, _options;
        private Button _configure, _equal, _own;
        private Label _title, _share, _inviteText;
        private GroupState _drawn;
        private readonly List<Row> _members = new List<Row>();

        private sealed class Row { public GroupMember Member; public VisualElement Root, Health, Resource; public Label State; }

        private void OnEnable()
        {
            var root = GetComponent<UIDocument>().rootVisualElement;
            _panel = root.Q("grupo"); _rows = root.Q("grupo-pessoas"); _title = root.Q<Label>("grupo-titulo"); _share = root.Q<Label>("grupo-divisao");
            _invite = root.Q("convite"); _inviteText = root.Q<Label>("convite-texto");
            _options = root.Q("opcoes-grupo"); _configure = root.Q<Button>("grupo-opcoes"); _equal = root.Q<Button>("dividir-igual"); _own = root.Q<Button>("dividir-dano");
            _configure.clicked += () => Show(_options, _options.style.display == DisplayStyle.None);
            _equal.clicked += () => _game.ConfigureGroup(true);
            _own.clicked += () => _game.ConfigureGroup(false);
            root.Q<Button>("opcoes-fechar").clicked += () => Show(_options, false);
            Show(_options, false);
            root.Q<Button>("grupo-sair").clicked += _game.AskLeaveGroup;
            root.Q<Button>("convite-aceitar").clicked += () => _game.AnswerInvite(true);
            root.Q<Button>("convite-recusar").clicked += () => _game.AnswerInvite(false);
            // Enter abre a conversa: não pode também apertar um destes botões.
            foreach (string b in new[] { "grupo-opcoes", "dividir-igual", "dividir-dano", "opcoes-fechar", "grupo-sair", "convite-aceitar", "convite-recusar" }) root.Q<Button>(b).focusable = false;
        }

        private void Update()
        {
            Show(_invite, _game.Invitation != null);
            if (_game.Invitation is { } i) _inviteText.text = $"{i.From.Name}, {i.From.ClassName} nível {i.From.Level}, convida você para um grupo. Vale por {Mathf.CeilToInt(Mathf.Max(0, i.Until - Time.unscaledTime))} s.";

            var g = _game.Group;
            Show(_panel, g != null);
            if (g == null || !_game.Leads) Show(_options, false);
            if (g == null) { _drawn = null; return; }
            if (g != _drawn) Draw(g);
            int near = 1;
            foreach (var r in _members)
            {
                var v = _game.Vitals(r.Member.Key);
                float distance = _game.DistanceTo(r.Member);
                bool here = r.Member.Id != 0, down = here && v is { Health: 0 }, far = here && distance > g.ShareDistance;
                r.Health.style.width = Length.Percent(v?.Health ?? 0); r.Resource.style.width = Length.Percent(v?.Resource ?? 0);
                r.State.text = !here ? "fora" : v == null ? "chegando" : down ? "caiu" : far ? "longe" : "";
                r.Root.EnableInClassList("ausente", !here || far);
                if (here && !down && !far) near++;
            }
            int more = Mathf.RoundToInt(100 * g.Bonus[Mathf.Min(near, g.Bonus.Length) - 1]);
            _share.text = !g.WantsShare ? "Cada um pelo próprio dano, sem bônus"
                : !g.Shares ? $"Mais de {g.LevelGap} níveis: cada um pelo próprio dano"
                : near == 1 ? "Ninguém por perto para dividir" : $"{near} perto: +{more}% de experiência, por igual";
            _share.EnableInClassList("alerta", g.WantsShare && !g.Shares);
        }

        private void Draw(GroupState g)
        {
            _drawn = g; _rows.Clear(); _members.Clear();
            Show(_configure, _game.Leads); _equal.EnableInClassList("escolhida", g.WantsShare); _own.EnableInClassList("escolhida", !g.WantsShare);
            // Grupo grande: sem a barra de MP, para caber acima da conversa.
            _panel.EnableInClassList("compacto", g.Members.Count > 5);
            _title.text = _game.Leads ? $"Grupo {g.Members.Count}/{g.MaxMembers}  ·  líder" : $"Grupo {g.Members.Count}/{g.MaxMembers}";
            for (int i = 0; i < g.Members.Count; i++)
            {
                var m = g.Members[i];
                if (m.Id == _game.OwnId) continue;
                var row = new VisualElement { name = "membro-" + m.Key }; row.AddToClassList("membro");
                var top = Part(row, "linha", "membro-topo");
                top.Add(new Label($"{m.Name}  ·  {m.ClassName} {m.Level}{(i == 0 ? "  ·  líder" : "")}") { enableRichText = false, pickingMode = PickingMode.Ignore });
                var state = new Label { pickingMode = PickingMode.Ignore }; state.AddToClassList("membro-estado"); top.Add(state);
                var health = Part(Part(row, "barra", "fina"), "cheio"); var resource = Part(Part(row, "barra", "fina", "membro-mp"), "cheio", "mp");
                row.RegisterCallback<ClickEvent>(e =>
                {
                    float k = Screen.height / row.panel.visualTree.worldBound.height;
                    _game.PickMember(m, new Vector2(e.position.x * k, Screen.height - e.position.y * k));
                });
                _rows.Add(row);
                _members.Add(new Row { Member = m, Root = row, Health = health, Resource = resource, State = state });
            }
        }

        private static VisualElement Part(VisualElement parent, params string[] classes)
        {
            var e = new VisualElement { pickingMode = PickingMode.Ignore };
            foreach (string c in classes) e.AddToClassList(c);
            parent.Add(e);
            return e;
        }

        private static void Show(VisualElement e, bool on) => e.style.display = on ? DisplayStyle.Flex : DisplayStyle.None;
    }
}
