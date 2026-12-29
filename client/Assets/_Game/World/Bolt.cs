using System.Collections.Generic;
using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>O que voa até o alvo: a seta de luz, a flecha do Arqueiro e, ainda em blocos, outras magias. Só enfeite: o golpe já foi decidido quando isto aparece.</summary>
    public sealed class Bolt : MonoBehaviour
    {
        private const float Seconds = 0.16f, DartSpeed = 22f, BurstSeconds = 0.13f;
        private readonly List<(GameObject Go, Vector3 From, EntityView To, float Born)> _flying = new List<(GameObject, Vector3, EntityView, float)>();
        private readonly List<Dart> _darts = new List<Dart>();
        private readonly Stack<Dart> _spare = new Stack<Dart>();
        private const float ArrowSpeed = 30f, ArrowLong = 0.72f, StuckSeconds = 0.8f, Deep = 0.14f;
        private sealed class Shaft { public Transform At; public EntityView From, To; public float Born, Flight, Side; public bool Away, Stuck, Hits; public Vector3 Start, End; }
        private readonly List<Shaft> _shafts = new List<Shaft>();
        private readonly Stack<Transform> _quiver = new Stack<Transform>();
        /// <summary>Flechas que já saíram da corda.</summary>
        public int Shot { get; private set; }

        public Material Light { private get; set; }
        /// <summary>Setas de luz já lançadas, e quantas delas nasceram na ponta da arma.</summary>
        public int Loosed { get; private set; }

        public void Fly(Vector3 from, EntityView to, Material material, bool spell)
        {
            var go = MapView.Part(spell ? PrimitiveType.Sphere : PrimitiveType.Cube, from, spell ? Vector3.one * 0.45f : new Vector3(0.07f, 0.07f, 0.8f), material, transform);
            _flying.Add((go, from, to, Time.time));
        }

        /// <summary>Seta que sai da ponta da arma na hora do contato e persegue o alvo onde ele estiver.</summary>
        public void Loose(EntityView from, EntityView to, Color color, float size)
        {
            var d = _spare.Count > 0 ? _spare.Pop() : new Dart(Light, transform);
            d.From = from; d.To = to; d.Color = color; d.Size = size; d.Born = Time.time + from.UntilContact; d.Away = false; _darts.Add(d);
        }

        /// <summary>A flecha sai da corda na hora em que os dedos soltam e fica um instante cravada. A que erra passa ao lado e cai no chão.</summary>
        public void Shoot(EntityView from, EntityView to, bool hits)
        {
            float born = Time.time + from.UntilContact, side = 0;
            // Duas do mesmo tiro: a segunda logo atrás da primeira, um pouco para o lado.
            foreach (var s in _shafts) if (s.From == from && !s.Stuck && Mathf.Abs(s.Born - born) < 0.06f) { born += 0.07f; side = 0.09f; }
            var at = _quiver.Count > 0 ? _quiver.Pop() : from.Bow.Shaft(transform);
            at.gameObject.SetActive(false); _shafts.Add(new Shaft { At = at, From = from, To = to, Born = born, Hits = hits, Side = side });
        }

        /// <returns>Falso quando acabou.</returns>
        private bool Fly(Shaft s)
        {
            float t = Time.time - s.Born;
            if (t < 0) return s.From != null;
            if (!s.Away)
            {
                if (s.From == null || s.To == null || s.From.Bow == null) return false;
                s.Away = true; Shot++; s.From.Bow.Aim(out s.Start, out _); s.At.gameObject.SetActive(true);
            }
            if (s.Stuck) return t < StuckSeconds;
            if (s.To != null)
            {
                Vector3 toward = s.To.transform.position - s.Start; toward.y = 0; float far = toward.magnitude; toward /= Mathf.Max(far, 0.01f); var across = Vector3.Cross(Vector3.up, toward);
                // Crava na beirada do corpo, do lado de quem atirou; errada, passa rente e vai até o chão, 3 m adiante.
                s.End = s.Hits ? s.To.transform.position + Vector3.up * s.To.Height * 0.5f - toward * (s.To.Radius * 0.75f - Deep) + across * s.Side
                    : s.To.transform.position + toward * 3 + across * (s.To.Radius + 0.3f) * 1.4f + Vector3.up * 0.03f;
            }
            Vector3 way = s.End - s.Start; float path = way.magnitude; way /= Mathf.Max(path, 0.01f);
            float go = t * ArrowSpeed, need = Mathf.Max(0, path - ArrowLong);
            s.At.SetPositionAndRotation(s.Start + way * Mathf.Min(go, need), Quaternion.LookRotation(way));
            if (go < need) return true;
            s.Stuck = true; s.Born = Time.time; if (s.Hits && s.To != null) s.At.SetParent(s.To.transform, true);
            return true;
        }

        private void LateUpdate()
        {
            for (int i = _shafts.Count - 1; i >= 0; i--)
            {
                var s = _shafts[i];
                if (s.At == null) { _shafts.RemoveAt(i); continue; }      // foi embora com o alvo
                if (Fly(s)) continue;
                s.At.SetParent(transform, false); s.At.gameObject.SetActive(false); _quiver.Push(s.At); _shafts.RemoveAt(i);
            }
            for (int i = _flying.Count - 1; i >= 0; i--)
            {
                var f = _flying[i]; float t = (Time.time - f.Born) / Seconds;
                if (t >= 1 || f.To == null) { Destroy(f.Go); _flying.RemoveAt(i); continue; }
                Vector3 end = f.To.transform.position + Vector3.up * f.To.Height * 0.5f;
                f.Go.transform.position = Vector3.Lerp(f.From, end, t);
                f.Go.transform.LookAt(end);
            }
            for (int i = _darts.Count - 1; i >= 0; i--)
            {
                var d = _darts[i]; float t = Time.time - d.Born;
                if (t < 0) continue;
                if (!d.Away && d.To != null && d.From != null && d.From.Tip(out d.Start, out d.Way)) { d.Away = true; Loosed++; }
                if (d.Away && d.Follow(t)) continue;
                d.Hide(); _darts.RemoveAt(i); _spare.Push(d);
            }
        }

        private sealed class Dart
        {
            public EntityView From, To; public Vector3 Start, Way; public Color Color; public float Size, Born; public bool Away;
            private readonly Glow _tip, _halo, _burst; private readonly Glow[] _trail; private Vector3 _end; private float _flight;

            public Dart(Material light, Transform parent)
            {
                Glow Make(Glow.Shape shape) => new Glow(shape, light, parent);
                _tip = Make(Glow.Shape.Dart); _halo = Make(Glow.Shape.Dart); _burst = Make(Glow.Shape.Star); _trail = new[] { Make(Glow.Shape.Dart), Make(Glow.Shape.Dart), Make(Glow.Shape.Dart) };
            }

            public void Hide() { _tip.Hide(); _halo.Hide(); _burst.Hide(); foreach (var g in _trail) g.Hide(); }

            /// <returns>Falso quando acabou.</returns>
            public bool Follow(float t)
            {
                if (To != null)
                {
                    // Encosta na beirada do corpo do alvo, do lado de quem atirou.
                    Vector3 middle = To.transform.position + Vector3.up * To.Height * 0.5f, back = From != null ? From.transform.position - To.transform.position : -Way; back.y = 0;
                    _end = middle + back.normalized * Mathf.Min(To.Radius * 0.8f, back.magnitude);
                }
                float far = Vector3.Distance(Start, _end);
                if (_flight == 0)
                {
                    // Com o alvo colado, a ponta da arma já chegou nele, ou passou: só o clarão aparece.
                    Vector3 ahead = _end - Start, toward = From != null ? To != null ? To.transform.position - From.transform.position : Way : Way; ahead.y = toward.y = 0;
                    _flight = Vector3.Dot(ahead, toward.normalized) < 0.3f ? 0.001f : Mathf.Clamp(far / DartSpeed, 0.05f, 0.24f);
                }
                float u = t / _flight;
                if (u < 1)
                {
                    // Sai para onde a arma aponta e vai virando para o alvo.
                    var push = (Way + (_end - Start).normalized) * (0.55f * Mathf.Min(far * 0.55f, 1)); float grow = Size * Mathf.Min(1, 0.35f + u * 3), ease = Mathf.Pow(u, 1.25f);
                    Vector3 Curve(float k) => Start * (1 - k) * (1 - k) + (Start + push) * (2 * k * (1 - k)) + _end * (k * k);
                    void Place(Glow g, float k, float size, float force)
                    {
                        if (k <= 0) { g.Hide(); return; }
                        var way = Curve(k + 0.02f) - Curve(k - 0.02f); g.At.SetPositionAndRotation(Curve(k), way.sqrMagnitude > 1e-8f ? Quaternion.LookRotation(way) : Quaternion.identity); g.At.localScale = Vector3.one * size; g.Show(Color, force);
                    }
                    Place(_tip, Mathf.Max(ease, 0.001f), grow, 1); _tip.Show(Color.Lerp(Color, UnityEngine.Color.white, 0.6f), 1);
                    Place(_halo, Mathf.Max(ease, 0.001f), grow * 1.55f, 0.35f);
                    for (int i = 0; i < _trail.Length; i++) Place(_trail[i], ease - (i + 1) * 0.09f, grow * (0.8f - 0.18f * i), 0.30f);
                    return true;
                }
                _tip.Hide(); _halo.Hide(); foreach (var g in _trail) g.Hide();
                float b = (t - _flight) / BurstSeconds;
                if (b >= 1) { _flight = 0; return false; }
                var camera = Camera.main;
                // Um pouco para o lado da câmera, para não sumir dentro do corpo do alvo.
                if (camera != null) _burst.At.SetPositionAndRotation(_end + (camera.transform.position - _end).normalized * 0.6f, camera.transform.rotation * Quaternion.Euler(0, 0, 23 + b * 29));
                _burst.At.localScale = Vector3.one * (Size * (0.12f + 0.28f * (1 - (1 - b) * (1 - b)))); _burst.Show(Color.Lerp(Color, UnityEngine.Color.white, 0.5f), 1 - b * b);
                return true;
            }
        }
    }
}
