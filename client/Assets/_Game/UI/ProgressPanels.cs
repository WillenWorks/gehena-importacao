using System.Collections.Generic;
using Gehena.Client.Core;
using Gehena.Client.World;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Gehena.Client.UI
{
    /// <summary>Barra de habilidades, ficha (C), habilidades (K), bolsa (B) e a conversa que troca a classe.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class ProgressPanels : MonoBehaviour
    {
        private static readonly string[] Names = { "Força", "Agilidade", "Destreza", "Vitalidade", "Intelecto", "Fé" };
        private static readonly string[] Uses =
        {
            "dano corpo a corpo", "velocidade de ataque e esquiva", "dano à distância, precisão e conjuração",
            "vida e defesa", "dano mágico e tamanho do MP", "cura, volta do MP e golpe crítico"
        };

        [SerializeField] private Game _game;
        private VisualElement _bar, _sheet, _skills, _master, _options, _boosts, _cast, _castFill, _bag;
        private Label _tip, _notice, _hint, _castName, _arrows;
        private Sheet _drawn;
        private Bag _drawnBag;
        private float _noticeUntil, _drawnAt;
        private readonly List<(VisualElement Shade, Label Left, string Id, string Name, VisualElement Slot)> _slots = new List<(VisualElement, Label, string, string, VisualElement)>();
        private readonly List<(Label Label, string Name, float End)> _boostLabels = new List<(Label, string, float)>();

        private void OnEnable()
        {
            var root = GetComponent<UIDocument>().rootVisualElement;
            _bar = root.Q("acoes"); _sheet = root.Q("ficha"); _skills = root.Q("habilidades"); _master = root.Q("mestre"); _boosts = root.Q("reforcos"); _options = root.Q("opcoes-grupo"); _bag = root.Q("bolsa"); _arrows = root.Q<Label>("flechas");
            _cast = root.Q("conjuracao"); _castFill = root.Q("conjuracao-barra"); _castName = root.Q<Label>("conjuracao-nome");
            _tip = root.Q<Label>("dica"); _notice = root.Q<Label>("recado"); _hint = root.Q<Label>("lembrete");
            _game.Warned += Warn; _game.Talked += Talk;
            _game.CloseTop = CloseTop;
            foreach (var p in new[] { _sheet, _skills, _master, _bag }) Show(p, false);
            Show(_tip, false); Show(_arrows, false);
        }

        private void OnDisable() { _game.Warned -= Warn; _game.Talked -= Talk; }

        private void Update()
        {
            var sheet = _game.Sheet;
            if (sheet == null) { if (_drawn != null) { _drawn = null; foreach (var p in new[] { _sheet, _skills, _master, _bag }) Show(p, false); } return; }
            if (sheet != _drawn) Draw(sheet);
            if (_game.Bag != null && _game.Bag != _drawnBag) Draw(_game.Bag);
            Show(_arrows, _game.UsesArrows);
            if (_game.UsesArrows) { _arrows.text = _game.Quiver == 1 ? "1 flecha" : $"{_game.Quiver} flechas"; _arrows.EnableInClassList("poucas", _game.Quiver <= Game.FewArrows); }
            var keys = Keyboard.current;
            if (keys != null && !_game.Typing && !_game.MenuOpen)
            {
                if (keys.cKey.wasPressedThisFrame) Toggle(_sheet);
                if (keys.kKey.wasPressedThisFrame) Toggle(_skills);
                if (keys.bKey.wasPressedThisFrame) Toggle(_bag);
            }
            foreach (var s in _slots)
            {
                var (part, seconds) = _game.Cooldown(s.Id);
                // A pausa depois de cada habilidade escurece a barra toda; o número é só da recarga de cada uma.
                s.Shade.style.height = Length.Percent(Mathf.Max(part, _game.Pause) * 100);
                s.Left.text = seconds > 0 ? (seconds < 1 ? seconds.ToString("0.0").Replace('.', ',') : Mathf.CeilToInt(seconds).ToString()) : "";
                s.Slot.EnableInClassList("recarregando", seconds > 0);
                s.Slot.EnableInClassList("pedida", _game.Asked == s.Id || _game.OwnCast is { } now && now.Name == s.Name);
                s.Slot.EnableInClassList("mirando", _game.Aiming != null && _game.Aiming.Id == s.Id);
                var info = sheet.Skills.Find(k => k.Id == s.Id);
                s.Slot.EnableInClassList("sem-mp", info != null && _game.Resource < info.Cost);
            }
            foreach (var b in _boostLabels) b.Label.text = $"{b.Name}  {Clock(b.End - Time.unscaledTime)}";

            Show(_cast, _game.OwnCast != null);
            if (_game.OwnCast is { } cast) { _castName.text = cast.Name; _castFill.style.width = Length.Percent(Mathf.Clamp01((Time.unscaledTime - cast.Start) / cast.Seconds) * 100); }

            bool aiming = _game.Aiming != null;
            if (aiming) _notice.text = $"{_game.Aiming.Name}: clique {((SkillTarget)_game.Aiming.Target == SkillTarget.Enemy ? "no inimigo" : "em você, em um aliado ou no painel do grupo")}";
            Show(_notice, aiming || Time.unscaledTime < _noticeUntil);
        }

        private static string Clock(float seconds) => seconds >= 60 ? $"{Mathf.CeilToInt(seconds / 60)} min" : $"{Mathf.CeilToInt(Mathf.Max(0, seconds))} s";

        private void Warn(string text) { _notice.text = text; _noticeUntil = Time.unscaledTime + 2f; }

        private bool CloseTop()
        {
            if (_game.CancelAim()) return true;
            foreach (var p in new[] { _master, _options, _bag, _skills, _sheet }) if (Visible(p)) { Show(p, false); return true; }
            return false;
        }

        /// <summary>Ficha, habilidades e bolsa abrem no mesmo canto: uma de cada vez.</summary>
        private void Toggle(VisualElement panel) { bool open = !Visible(panel); foreach (var p in new[] { _sheet, _skills, _bag }) Show(p, open && p == panel); }

        private void Talk(EntityView who)
        {
            _master.Clear();
            Add(_master, who.Label, "subtitulo"); Add(_master, who.Info.Text ?? "", "nota");
            var sheet = _game.Sheet;
            if (sheet.Choices.Count == 0) Add(_master, sheet.ClassId == "aprendiz" ? $"Volte no nível {Progression.ClassChangeLevel}. Você está no {sheet.Level}." : $"Você já é {sheet.ClassName}.", "texto-janela");
            else
            {
                Add(_master, "A escolha é definitiva. Seus pontos de atributo voltam para você distribuir de novo.", "texto-janela");
                foreach (var c in sheet.Choices)
                {
                    string id = c.Id;
                    _master.Add(new Button(() => { _game.ChooseClass(id); Show(_master, false); }) { text = c.Name, name = "classe-" + id });
                    Add(_master, c.Text, "nota");
                }
            }
            if (_game.UsesArrows || sheet.ClassId == "arqueiro")
            {
                var ask = new Button(() => { _game.AskArrows(); Show(_master, false); }) { text = "Pedir flechas", name = "pedir-flechas" };
                _master.Add(ask);
            }
            var close = new Button(() => Show(_master, false)) { text = "Até logo", name = "mestre-fechar" }; close.AddToClassList("discreto"); _master.Add(close);
            Show(_master, true);
        }

        private void Draw(Bag bag)
        {
            _drawnBag = bag;
            _bag.Clear();
            Add(_bag, "Bolsa", "subtitulo");
            foreach (var i in bag.Items)
            {
                var item = i;
                var row = new VisualElement(); row.AddToClassList("item"); row.EnableInClassList("vestido", item.Worn); _bag.Add(row);
                var words = new VisualElement(); words.AddToClassList("item-texto"); row.Add(words);
                Add(words, item.Quantity > 1 ? $"{item.Name}  ×  {item.Quantity}" : item.Name, "item-nome"); Add(words, item.Text, "item-uso");
                var place = (ItemPlace)item.Place;
                if (place == ItemPlace.Arrow) Add(row, "", "item-estado");
                else if (item.Worn && place == ItemPlace.Weapon) Add(row, "na mão", "item-estado");
                else
                {
                    var button = new Button(() => _game.Equip(item, !item.Worn)) { text = item.Worn ? "Tirar" : "Usar", name = (item.Worn ? "tirar-" : "usar-") + item.Id };
                    button.SetEnabled(item.Worn || item.Fits); row.Add(button);
                }
            }
            Add(_bag, "G troca de arma. B fecha.", "nota");
        }

        private void Draw(Sheet s)
        {
            _drawn = s;
            _bar.Clear(); _slots.Clear();
            for (int i = 0; i < s.Skills.Count; i++)
            {
                var skill = s.Skills[i]; int index = i;
                var slot = new VisualElement { name = "acao-" + skill.Id }; slot.AddToClassList("acao"); slot.AddToClassList("elemento-" + skill.Element);
                Add(slot, Short(skill.Name), "acao-nome"); Add(slot, (i + 1).ToString(), "acao-tecla"); Add(slot, skill.Cost.ToString(), "acao-custo");
                var shade = new VisualElement(); shade.AddToClassList("acao-sombra"); slot.Add(shade);
                var left = Add(slot, "", "acao-recarga");
                foreach (var child in slot.Children()) child.pickingMode = PickingMode.Ignore;
                slot.RegisterCallback<PointerDownEvent>(e => { if (e.button == 0) _game.PressSkill(index); });
                slot.RegisterCallback<PointerEnterEvent>(_ => { _tip.text = $"{skill.Name}  ·  {skill.Cost} de {s.ResourceName}\n{skill.Text}\n{Timing(skill)}"; Show(_tip, true); });
                slot.RegisterCallback<PointerLeaveEvent>(_ => Show(_tip, false));
                _bar.Add(slot); _slots.Add((shade, left, skill.Id, skill.Name, slot));
            }

            _sheet.Clear();
            Add(_sheet, $"{s.ClassName}  ·  nível {s.Level}" + (s.MaxClassLevel > 1 ? $"  ·  classe {s.ClassLevel}" : ""), "subtitulo");
            Add(_sheet, s.Points > 0 ? Count(s.Points, "ponto", "para distribuir") : "Sem pontos para distribuir", "texto-janela");
            for (int i = 0; i < Attributes.Count; i++)
            {
                int which = i, cost = Attributes.CostToRaise(s.Attributes[i]);
                var row = Row(_sheet);
                Add(row, Names[i], "atributo-nome"); Add(row, s.Attributes[i].ToString(), "atributo-valor"); Add(row, Uses[i], "atributo-uso");
                var plus = new Button(() => _game.RaiseAttribute(which, Keyboard.current != null && Keyboard.current.shiftKey.isPressed ? 5 : 1)) { text = cost == 1 ? "+" : $"+ ({cost})", name = "mais-" + i };
                plus.AddToClassList("mais"); plus.SetEnabled(s.Points >= cost && s.Attributes[i] < Attributes.Maximum); row.Add(plus);
            }
            string N(float v, string f = "0.0") => v.ToString(f, System.Globalization.CultureInfo.GetCultureInfo("pt-BR"));
            Add(_sheet, $"Dano {N(s.Damage, "0")} · Defesa {N(s.Defense, "0")} · Ataque a cada {N(s.AttackInterval, "0.00")} s\nPrecisão {N(s.Accuracy * 100)}% · Esquiva {N(s.Dodge * 100)}% · Crítico {N(s.Grace * 100)}%\nCura {N(s.Healing, "0")} · Velocidade {N(s.WalkSpeed)} m/s", "resumo");
            Add(_sheet, "Shift sobe de 5 em 5. C fecha.", "nota");

            _skills.Clear();
            Add(_skills, s.MaxClassLevel > 1 ? $"{s.ClassName}  ·  classe {s.ClassLevel}" : "Habilidades", "subtitulo");
            Add(_skills, s.MaxClassLevel == 1 ? "Aprendiz não tem nível de classe." : s.SkillPoints > 0 ? Count(s.SkillPoints, "ponto", "de classe") : "Sem pontos de classe", "texto-janela");
            foreach (var skill in s.Skills)
            {
                string id = skill.Id;
                var row = Row(_skills);
                Add(row, skill.Name, "habilidade-nome"); Add(row, skill.MaxLevel > 1 ? $"nível {skill.Level} de {skill.MaxLevel}" : "", "atributo-uso");
                var plus = new Button(() => _game.RaiseSkill(id)) { text = "+", name = "treinar-" + id }; plus.AddToClassList("mais");
                plus.SetEnabled(s.SkillPoints > 0 && skill.Level < skill.MaxLevel);
                if (skill.MaxLevel > 1) row.Add(plus);
                Add(_skills, skill.Text + (skill.NextText.Length > 0 ? "\nPróximo: " + skill.NextText : ""), "nota");
            }
            Add(_skills, "K fecha.", "nota");

            _boosts.Clear(); _boostLabels.Clear();
            foreach (var b in s.Boosts) _boostLabels.Add((Add(_boosts, "", "reforco"), b.Name, Time.unscaledTime + b.Seconds));

            // Pontos guardados para habilidades futuras não ficam pedindo atenção na tela.
            bool canTrain = s.SkillPoints > 0 && s.Skills.Exists(k => k.Level < k.MaxLevel);
            _hint.text = s.Choices.Count > 0 ? "Nível 10: fale com o Mestre do Pátio para escolher sua classe" : s.Points > 0 ? "C: " + Count(s.Points, "ponto", "de atributo") + (canTrain ? $" · K: {s.SkillPoints} de classe" : "") : canTrain ? "K: " + Count(s.SkillPoints, "ponto", "de classe") : "";
            Show(_hint, _hint.text.Length > 0);
        }

        private static string Timing(SkillInfo k)
        {
            string N(float v) => v.ToString("0.#", System.Globalization.CultureInfo.GetCultureInfo("pt-BR"));
            return (k.Cast > 0 ? $"Conjura em {N(k.Cast)} s" : "Sai na hora") + $"  ·  recarga {N(k.Cooldown)} s" + ((SkillTarget)k.Target == SkillTarget.Self ? "" : $"  ·  alcance {N(k.Range)} m");
        }

        private static string Count(int n, string what, string rest) => $"{n} {what}{(n == 1 ? "" : "s")} {rest}";

        private static string Short(string name) { int space = name.IndexOf(' '); return space < 0 ? name : name.Substring(0, space) + "\n" + name.Substring(space + 1); }

        private static Label Add(VisualElement to, string text, string style) { var l = new Label(text) { enableRichText = false }; l.AddToClassList(style); to.Add(l); return l; }
        private static VisualElement Row(VisualElement to) { var r = new VisualElement(); r.AddToClassList("linha"); r.AddToClassList("linha-ficha"); to.Add(r); return r; }
        private static bool Visible(VisualElement e) => e.style.display == DisplayStyle.Flex;
        private static void Show(VisualElement e, bool on) => e.style.display = on ? DisplayStyle.Flex : DisplayStyle.None;
    }
}
