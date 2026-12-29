using System.Collections.Generic;
using Gehena.Client.Core;
using Gehena.Client.World;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.UIElements;

namespace Gehena.Client.UI
{
    /// <summary>Vida própria, alvo, barras e números sobre as cabeças, e a tela de quem caiu.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class CombatHud : MonoBehaviour
    {
        private const float FloatSeconds = 0.9f;

        [SerializeField] private Game _game;
        private VisualElement _root, _layer, _ownFill, _target, _targetFill, _fallen, _mpFill, _xpFill, _class, _classFill;
        private Label _ownName, _ownHealth, _targetName, _mp, _xp, _classXp;
        private Button _rise;
        private readonly List<Floating> _floating = new List<Floating>();
        private readonly List<Bar> _bars = new List<Bar>();
        private readonly List<(Bar Bar, Label Name)> _casting = new List<(Bar, Label)>();
        /// <summary>Quantas barras de conjuração de outras pessoas estão na tela.</summary>
        public int CastsShown { get; private set; }

        private sealed class Floating { public Label Label; public Vector3 At; public float Born, Drift; public int To; }
        private sealed class Bar { public VisualElement Root, Fill; }

        private void OnEnable()
        {
            var root = GetComponent<UIDocument>().rootVisualElement;
            _root = root.Q("combate"); _layer = root.Q("flutuantes");
            _ownName = root.Q<Label>("proprio-nome"); _ownHealth = root.Q<Label>("proprio-vida"); _ownFill = root.Q("proprio-barra");
            _mp = root.Q<Label>("proprio-mp"); _mpFill = root.Q("proprio-mp-barra"); _xp = root.Q<Label>("proprio-xp"); _xpFill = root.Q("proprio-xp-barra");
            _class = root.Q("proprio-classe"); _classXp = root.Q<Label>("proprio-classe-xp"); _classFill = root.Q("proprio-classe-barra");
            _target = root.Q("alvo"); _targetName = root.Q<Label>("alvo-nome"); _targetFill = root.Q("alvo-barra");
            // Aparece quando o cursor passa num monstro, às vezes bem embaixo dele: não pode tapar o clique.
            _target.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            _fallen = root.Q("caido"); _rise = root.Q<Button>("levantar");
            _rise.clicked += _game.Rise;
            _game.Struck += OnHit; _game.Acted += OnAct;
        }

        private void OnDisable() { _game.Struck -= OnHit; _game.Acted -= OnAct; _rise.clicked -= _game.Rise; }

        private void LateUpdate()
        {
            bool inside = _game.Own != null && _game.MaxHealth > 0;
            Show(_root, inside);
            if (!inside)
            {
                foreach (var f in _floating) f.Label.RemoveFromHierarchy();
                _floating.Clear();
                return;
            }
            if (_game.Sheet is { } sheet)
            {
                _ownName.text = $"{_game.OwnName}  ·  {sheet.ClassName}";
                _mp.text = $"{sheet.ResourceName}  {_game.Resource} / {_game.MaxResource}"; Fill(_mpFill, _game.Resource / (float)Mathf.Max(1, _game.MaxResource));
                Level(_xp, _xpFill, "nível", sheet.Level, _game.Xp, sheet.XpToNext);
                Show(_class, sheet.MaxClassLevel > 1);
                Level(_classXp, _classFill, "classe", sheet.ClassLevel, _game.ClassXp, sheet.ClassXpToNext);
            }
            _ownHealth.text = $"{_game.Health} / {_game.MaxHealth}";
            Fill(_ownFill, _game.Health / (float)_game.MaxHealth);

            var shown = _game.Target != null ? _game.Target : _game.Hovered;
            Show(_target, shown != null);
            if (shown != null) { _targetName.text = Describe(shown.Info) + (shown.Info.Monster ? $"  ·  {Vector3.Distance(shown.transform.position, _game.Own.transform.position):0} m" + (_game.Sees(shown) ? "" : ", fora de vista") : ""); Fill(_targetFill, shown.Health / 100f); }

            Show(_fallen, _game.Fallen);
            if (_game.Fallen)
            {
                float left = Combat.RiseSeconds - (Time.unscaledTime - _game.FellAt);
                _rise.SetEnabled(_game.CanRise);
                _rise.text = _game.CanRise ? "Levantar" : $"Levantar em {Mathf.CeilToInt(Mathf.Max(0.1f, left))}";
            }
            DrawBars();
            DrawCasts();
            MoveNumbers();
        }

        private static string Describe(EntityInfo e) => e.Type == EntityType.Npc ? e.Name
            : $"{e.Name}  ·  nível {e.Level}" + (e.Element != 0 ? "  ·  " + Elements.Name((Element)e.Element) : "");

        private static void Level(Label text, VisualElement fill, string what, int level, int xp, int next)
        {
            // Arredonda para baixo: 100% só quando sobe de verdade.
            text.text = next > 0 ? $"{what} {level}  ·  {Mathf.FloorToInt(100f * xp / next)}%" : $"{what} {level}  ·  máximo";
            Fill(fill, next > 0 ? xp / (float)next : 1);
        }

        private void DrawBars()
        {
            int n = 0;
            foreach (var e in _game.Entities.Values)
            {
                if (e == _game.Own || !e.Alive || (e.Health >= 100 && e != _game.Target)) continue;
                if (!ToPanel(e.transform.position + Vector3.up * (e.Height + 0.25f), out Vector2 p)) continue;
                if (n == _bars.Count)
                {
                    var bar = new Bar { Root = new VisualElement { pickingMode = PickingMode.Ignore }, Fill = new VisualElement { pickingMode = PickingMode.Ignore } };
                    bar.Root.AddToClassList("barra-cabeca"); bar.Fill.AddToClassList("cheio");
                    bar.Root.Add(bar.Fill); _layer.Insert(0, bar.Root); _bars.Add(bar);
                }
                var b = _bars[n++];
                Show(b.Root, true); Fill(b.Fill, e.Health / 100f);
                b.Root.style.translate = new Translate(p.x - 25, p.y);
            }
            for (; n < _bars.Count; n++) Show(_bars[n].Root, false);
        }

        /// <summary>A conjuração dos outros, sobre a cabeça: dá para ver o que vem e quanto falta.</summary>
        private void DrawCasts()
        {
            int n = 0;
            foreach (var pair in _game.Casts)
            {
                var c = pair.Value; float part = (Time.unscaledTime - c.Start) / c.Seconds;
                if (pair.Key == _game.OwnId || part > 1.2f || !_game.Entities.TryGetValue(pair.Key, out var who) || !who.Alive) continue;
                if (!ToPanel(who.transform.position + Vector3.up * (who.Height + 0.25f), out Vector2 p)) continue;
                if (n == _casting.Count)
                {
                    var bar = new Bar { Root = new VisualElement { pickingMode = PickingMode.Ignore }, Fill = new VisualElement { pickingMode = PickingMode.Ignore } };
                    var name = new Label { pickingMode = PickingMode.Ignore, enableRichText = false };
                    bar.Root.AddToClassList("conjura-cabeca"); bar.Fill.AddToClassList("cheio"); bar.Fill.AddToClassList("mp"); name.AddToClassList("barra-texto");
                    bar.Root.Add(bar.Fill); bar.Root.Add(name); _layer.Insert(0, bar.Root); _casting.Add((bar, name));
                }
                var (b, label) = _casting[n++];
                label.text = c.Name; Show(b.Root, true); Fill(b.Fill, part);
                b.Root.style.translate = new Translate(p.x - 60, p.y - 34);
            }
            CastsShown = n;
            for (; n < _casting.Count; n++) Show(_casting[n].Bar.Root, false);
        }

        private void OnHit(Hit hit)
        {
            if (!_game.Entities.TryGetValue(hit.To, out EntityView to) || _floating.Count > 60) return;
            bool mine = hit.From == _game.OwnId, atMe = hit.To == _game.OwnId;
            var label = new Label(hit.Heal ? "+" + hit.Damage : hit.Damage == 0 ? "Esquivou" : hit.Damage + (hit.Advantage > 0 ? " forte" : hit.Advantage < 0 ? " fraco" : "")) { pickingMode = PickingMode.Ignore };
            label.AddToClassList("numero");
            label.AddToClassList(hit.Heal ? "curado" : hit.Damage == 0 ? "erro" : atMe ? "sofrido" : hit.Grace ? "graca" : mine ? "causado" : "alheio");
            _layer.Add(label);
            // Golpes quase juntos no mesmo alvo saem em leque, para dar para ler todos.
            int together = _floating.FindAll(f => f.To == hit.To && Time.unscaledTime - f.Born < 0.35f).Count;
            float drift = together == 0 ? 0 : (together % 2 == 1 ? 1 : -1) * 38f * ((together + 1) / 2);
            _floating.Add(new Floating { Label = label, At = to.transform.position + Vector3.up * (to.Height + 0.1f), Born = Time.unscaledTime, Drift = drift, To = hit.To });
        }

        /// <summary>O nome da habilidade sobe de quem usou, para os outros entenderem o que houve.</summary>
        private void OnAct(Act act)
        {
            if (act.Phase != ActPhase.Done || act.From == _game.OwnId || !_game.Entities.TryGetValue(act.From, out EntityView who)) return;
            var label = new Label(act.Name) { pickingMode = PickingMode.Ignore };
            label.AddToClassList("numero"); label.AddToClassList("alheio");
            _layer.Add(label);
            _floating.Add(new Floating { Label = label, At = who.transform.position + Vector3.up * (who.Height + 0.3f), Born = Time.unscaledTime, To = -act.From });
        }

        private void MoveNumbers()
        {
            for (int i = _floating.Count - 1; i >= 0; i--)
            {
                var f = _floating[i];
                float t = (Time.unscaledTime - f.Born) / FloatSeconds;
                if (t >= 1) { f.Label.RemoveFromHierarchy(); _floating.RemoveAt(i); continue; }
                bool visible = ToPanel(f.At, out Vector2 p);
                Show(f.Label, visible);
                if (!visible) continue;
                float rise = 1 - (1 - t) * (1 - t);
                f.Label.style.translate = new Translate(p.x - 50 + f.Drift * (0.6f + 0.4f * rise), p.y - 24 - 46 * rise);
                f.Label.style.opacity = t < 0.6f ? 1 : (1 - t) / 0.4f;
            }
        }

        private bool ToPanel(Vector3 world, out Vector2 at)
        {
            var camera = Camera.main;
            at = default;
            if (camera.WorldToViewportPoint(world).z <= 0) return false;
            at = RuntimePanelUtils.CameraTransformWorldToPanel(_layer.panel, world, camera);
            return true;
        }

        private static void Fill(VisualElement bar, float part) => bar.style.width = Length.Percent(Mathf.Clamp01(part) * 100);
        private static void Show(VisualElement e, bool on) => e.style.display = on ? DisplayStyle.Flex : DisplayStyle.None;
    }
}
