using System.Collections.Generic;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>Personagem na tela. Mostra o passado recente, para andar liso entre os estados que chegam.</summary>
    public sealed class EntityView : MonoBehaviour
    {
        private struct Sample { public double Time; public Vector3 Position; public float Yaw; }

        private readonly List<Sample> _samples = new List<Sample>();
        private Transform _body;

        private PersonBody _person;
        private Vector3 _last;
        private float _lunge, _flinch, _fall, _speed, _tall;

        public EntityInfo Info { get; private set; }
        public string Label => Info.Name;
        /// <summary>De 0 a 100.</summary>
        public int Health { get; set; } = 100;
        public bool Alive => Health > 0;
        /// <summary>O que o servidor diz: em paz, em guarda ou sentada.</summary>
        public Stance Stance { get; set; }
        public bool Seated => _person != null && _person.Seated;
        public bool Armed => _person != null && _person.Armed;
        public float Height { get; private set; } = 1.9f;
        public Vector3 Center => transform.position + Vector3.up * Height * 0.5f;
        /// <summary>Metade da largura do corpo, a mesma que o servidor soma no alcance.</summary>
        public float Radius => Mathf.Max(0.3f, Info.Radius);

        /// <summary>
        /// Se o raio do cursor toca o corpo: um cilindro em pé, igual visto de qualquer lado, para girar a câmera não mudar o clique.
        /// </summary>
        /// <param name="slack">Folga em volta do corpo, em metros.</param>
        /// <param name="distance">Distância até tocar.</param>
        /// <param name="off">Quão longe do meio passou, de 0 a 1.</param>
        public bool Touches(Ray ray, float slack, out float distance, out float off)
        {
            distance = off = 0;
            float r = Radius + slack, ox = ray.origin.x - transform.position.x, oz = ray.origin.z - transform.position.z, dx = ray.direction.x, dz = ray.direction.z;
            float a = dx * dx + dz * dz, b = ox * dx + oz * dz, c = ox * ox + oz * oz - r * r, inside = b * b - a * c;
            if (a < 1e-6f || inside < 0 || ray.direction.y >= 0) return false;
            float root = Mathf.Sqrt(inside), enter = (-b - root) / a, leave = (-b + root) / a;
            enter = Mathf.Max(enter, (Height + 0.1f - ray.origin.y) / ray.direction.y); leave = Mathf.Min(leave, -ray.origin.y / ray.direction.y);
            if (enter > leave || leave < 0) return false;
            distance = enter;
            float near = Mathf.Clamp(-b / a, enter, leave);
            off = new Vector2(ox + dx * near, oz + dz * near).magnitude / r;
            return true;
        }

        private GreyboxPalette _palette;
        private bool _isOwn;

        public static EntityView Create(EntityInfo info, bool own, GreyboxPalette p, Transform parent)
        {
            var go = new GameObject($"{info.Kind} {info.Name}");
            go.transform.SetParent(parent, false);
            var view = go.AddComponent<EntityView>();
            view.Info = info; view._palette = p; view._isOwn = own;
            view._body = new GameObject("Corpo").transform;
            view._body.SetParent(go.transform, false);
            view.Build();
            return view;
        }

        /// <summary>Nível, classe, arma ou aparência mudou.</summary>
        public void Change(EntityInfo info)
        {
            Look was = Look.Unpack(Info.Look), look = Look.Unpack(info.Look); bool other = info.Kind != Info.Kind || was.Female != look.Female;
            Info = info;
            if (!other && !was.Equals(look)) _person?.Dress(look);
            if (!other) { _person?.Wear(info.Weapon, info.Arm, info.Empty); return; }
            foreach (Transform part in _body) Destroy(part.gameObject);
            _person = null;
            Build();
        }

        // Os monstros ainda são blocos para testar, não a arte do jogo.
        private void Build()
        {
            var p = _palette;
            if (Info.Monster) { Height = Beast(Info, p, _body); return; }
            var look = Look.Unpack(Info.Look); var art = look.Female ? p.Woman : p.Man; _tall = Height = art.Tall + 0.1f;
            _person = new PersonBody(art, Info.Kind, look, p, _body);
            _person.Wear(Info.Weapon, Info.Arm, Info.Empty);
            if (_isOwn) OwnRing();
        }

        /// <summary>Aro dourado aos pés: acha o próprio personagem no meio da multidão.</summary>
        private void OwnRing()
        {
            Ring(_palette.Marker, _body, 0.5f).transform.localPosition = Vector3.up * 0.03f;
        }

        /// <summary>Aro fino deitado no chão.</summary>
        public static GameObject Ring(Material paint, Transform parent, float radius)
        {
            var ring = new GameObject("Aro").AddComponent<LineRenderer>();
            ring.transform.SetParent(parent, false);
            ring.sharedMaterial = paint; ring.loop = true; ring.useWorldSpace = false; ring.widthMultiplier = 0.05f; ring.alignment = LineAlignment.TransformZ;
            ring.transform.localRotation = Quaternion.Euler(90, 0, 0);
            ring.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; ring.positionCount = 40;
            for (int i = 0; i < 40; i++) ring.SetPosition(i, new Vector3(Mathf.Sin(i * Mathf.PI / 20), Mathf.Cos(i * Mathf.PI / 20), 0) * radius);
            return ring.gameObject;
        }

        private static float Beast(EntityInfo info, GreyboxPalette p, Transform body)
        {
            var (fur, k, ears, wide) = info.Kind switch
            {
                "coelho" => (p.FurLight, 0.5f, 0.5f, 1f),
                "raposa" => (p.FurRed, 0.75f, 0.28f, 0.9f),
                "lobo" => (p.FurGrey, 1f, 0.28f, 0.9f),
                "javali" => (p.FurDark, 0.95f, 0.12f, 1.25f),
                "urso" => (p.FurDark, 1.5f, 0.14f, 1.3f),
                "carneiro_de_pedra" => (p.Pillar, 1.05f, 0.3f, 1.2f),
                _ => (p.Elements[info.Element], 0.95f, 0.05f, 1.2f)
            };
            var parts = new GameObject("Partes").transform;
            // O focinho passa só um palmo da área do corpo, a mesma que vale para o clique e para a luta.
            parts.SetParent(body, false); parts.localScale = new Vector3(k, k, Mathf.Min(k, (info.Radius + 0.22f) / 0.86f));
            void Add(PrimitiveType shape, float x, float y, float z, float w, float h, float d, Material m) => MapView.Part(shape, new Vector3(x, y, z), new Vector3(w, h, d), m, parts);
            Add(PrimitiveType.Sphere, 0, 0.55f, -0.1f, 0.55f * wide, 0.55f, 1.15f, fur);
            Add(PrimitiveType.Sphere, 0, 0.8f, 0.52f, 0.42f, 0.4f, 0.46f, fur);
            Add(PrimitiveType.Cube, 0, 0.72f, 0.78f, 0.16f, 0.14f, 0.16f, p.Trunk);
            Add(PrimitiveType.Sphere, 0, 0.62f, -0.72f, 0.16f, 0.16f, 0.3f, fur);
            foreach (int side in new[] { -1, 1 })
            {
                Add(PrimitiveType.Cube, 0.12f * side, 0.98f + ears / 2, 0.45f, 0.1f, ears, 0.07f, fur);
                foreach (float z in new[] { -0.45f, 0.28f }) Add(PrimitiveType.Cube, 0.2f * side * wide, 0.18f, z, 0.12f, 0.4f, 0.12f, fur);
            }
            return (1f + ears) * k;
        }

        /// <summary>Adianta o gesto de quem está parado há muito tempo.</summary>
        public void NextFace() => _person?.NextFace();
        public Face? Posed => _person?.Posed;

        public void PassTime() => _person?.PassTime();
        public bool PassingTime => _person != null && _person.Passing;
        public string Weapon => _person?.Weapon;
        /// <summary>A ponta da arma que lança, e para onde ela aponta. Falso se a arma não lança nada.</summary>
        public bool Tip(out Vector3 at, out Vector3 way) { at = way = Vector3.zero; return _person != null && _person.Tip(out at, out way); }
        /// <summary>Segundos até o golpe que está em curso encostar.</summary>
        public float UntilContact => _person?.UntilContact ?? 0;
        /// <summary>Tamanho da seta de luz que a arma dela solta.</summary>
        public float Dart => _person?.Dart ?? 1;
        /// <summary>Se o golpe em curso é o da própria arma, sem seta.</summary>
        public bool Cutting => _person != null && _person.Cutting;
        /// <summary>O arco com flechas nas mãos dela, ou nulo.</summary>
        public Bow Bow => _person?.Bow;
        public bool Shoots => _person != null && _person.Shoots;
        public int TimedBlows => _person?.Timed ?? 0;
        /// <summary>Avanço curto do corpo ao bater.</summary>
        /// <param name="at">Em quem bateu.</param>
        public void Lunge(EntityView at = null) { _lunge = 1; _person?.Strike(); _foe = at; if (at != null) _reach = Away(at) + 0.6f; }
        private EntityView _foe;
        private float _reach;
        private float Away(EntityView who) => Vector3.Distance(transform.position, who.transform.position);
        /// <summary>Parou de atacar por vontade própria.</summary>
        public void Rest() => _foe = null;
        /// <summary>Encolhida ao apanhar.</summary>
        public void Flinch() { _flinch = 1; _person?.Flinch(); }
        /// <summary>Começou uma habilidade; zero segundos se ela foi interrompida.</summary>
        public void Casting(float seconds) => _person?.Casting(seconds);
        /// <summary>A habilidade saiu.</summary>
        /// <param name="at">Em quem foi usada.</param>
        public void Release(EntityView at = null) => _person?.Strike(true, at != null && at.Info.Monster);

        private void LateUpdate()
        {
            if (_person != null)
            {
                // A velocidade vem do que se vê na tela. Um salto grande é ter sido levado a outro lugar, não uma corrida.
                float moved = (transform.position - _last).magnitude; _last = transform.position;
                if (Time.deltaTime > 0) _speed = moved > 1.5f ? 0 : Mathf.Lerp(_speed, moved / Time.deltaTime, 1 - Mathf.Exp(-18 * Time.deltaTime));
                if (_foe != null && Alive && _speed < 0.4f && _foe.Alive && Away(_foe) < _reach) _person.Raise();
                _person.Show(_speed, Alive, Stance);
                Height = Mathf.MoveTowards(Height, _person.Sitting ? _tall * 0.71f : _tall, Time.deltaTime);
                return;
            }
            _lunge = Mathf.MoveTowards(_lunge, 0, Time.deltaTime / 0.22f);
            _flinch = Mathf.MoveTowards(_flinch, 0, Time.deltaTime / 0.16f);
            _fall = Mathf.MoveTowards(_fall, Alive ? 0 : 1, Time.deltaTime / 0.35f);
            // Tomba sem mexer em para onde o corpo está virado. O giro é nos pés: sem subir, quem vira de costas some no chão.
            var tip = Quaternion.Euler(0, 0, _fall * _fall * (Info.Monster ? 160 : 86));
            transform.localRotation = tip;
            _body.localPosition = _body.localRotation * Vector3.forward * (Mathf.Sin(_lunge * Mathf.PI) * 0.4f)
                + Quaternion.Inverse(tip) * Vector3.up * (_fall * (Info.Monster ? Height * 0.95f : 0.25f));
            _body.localScale = new Vector3(1 + _flinch * 0.18f, 1 - _flinch * 0.2f, 1 + _flinch * 0.18f);
        }

        public void Add(double time, in EntityState s)
        {
            _samples.Add(new Sample
            {
                Time = time, Position = new Vector3(Quantize.FromCm(s.Xcm), 0, Quantize.FromCm(s.Zcm)),
                Yaw = Quantize.Heading(s.Heading) * Mathf.Rad2Deg
            });
            if (_samples.Count > 20) _samples.RemoveAt(0);
        }

        public void ShowAt(double time)
        {
            if (_samples.Count == 0) return;
            int i = _samples.Count - 1;
            while (i > 0 && _samples[i].Time > time) i--;
            var a = _samples[i];
            var b = _samples[Mathf.Min(i + 1, _samples.Count - 1)];
            float t = b.Time > a.Time ? Mathf.Clamp01((float)((time - a.Time) / (b.Time - a.Time))) : 1f;
            transform.position = Vector3.Lerp(a.Position, b.Position, t);
            Turn(Mathf.LerpAngle(a.Yaw, b.Yaw, t));
        }

        /// <summary>O próprio personagem: posição calculada aqui mesmo, sem atraso.</summary>
        public void ShowPredicted(Vector3 position, float heading)
        {
            transform.position = position;
            Turn(heading * Mathf.Rad2Deg);
        }

        /// <summary>Já virada para um lado, sem girar até lá.</summary>
        public void Face(float yaw) => _body.localRotation = Quaternion.Euler(0, yaw, 0);

        private void Turn(float yaw)
        {
            _body.localRotation = Quaternion.Slerp(_body.localRotation, Quaternion.Euler(0, yaw, 0), 1f - Mathf.Exp(-14f * Time.deltaTime));
        }
    }
}
