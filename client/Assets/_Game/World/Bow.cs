using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>
    /// O arco do Arqueiro e o que vai com ele: a corda que segue os dedos, a flecha na mão e a aljava.
    /// As medidas são as de formas.py e armas_arqueiro.py. Os lugares são contados a partir da pose de repouso.
    /// </summary>
    public sealed class Bow
    {
        /// <summary>Da mão até a corda em repouso, quanto ela ainda puxa, e a altura do encaixe da flecha, em metros.</summary>
        private const float Brace = 0.154f, Pull = 0.54f, Nock = 0.054f;
        /// <summary>Quando a flecha sai no tiro, quando a mão pega outra na aljava e quando ela encaixa na corda.</summary>
        public const float Loosed = 0.50f, Taken = 0.74f, Nocked = 1.11f, Reach = 0.62f;
        /// <summary>Quando o arco sai das costas e quando começa a voltar, e quanto dura cada caminho.</summary>
        public const float Leaves = 0.20f, Returns = 0.10f;
        private const float Coming = 0.34f, Going = 0.56f, Snatch = 0.12f, Swap = 0.15f;
        private static readonly Vector3 BackUp = new Vector3(-0.24f, 0.97f, -0.02f).normalized;
        /// <summary>Meio do caminho entre as costas e a mão, achado por busca para o arco não cortar a cabeça: dois giros e um desvio, a partir do peito.</summary>
        private static readonly (Quaternion A, Quaternion B, Vector3 Push) Out = (Turn(0.0460f, 0.0867f, -0.9952f, 0.0041f), Turn(-0.2148f, -0.1752f, -0.8249f, 0.4926f), Way(0.0604f, -0.0300f, 0.0058f)),
            Home = (Turn(0.0427f, -0.0263f, -0.9927f, -0.1095f), Turn(-0.5953f, -0.3020f, -0.7446f, -0.0097f), Way(0.0820f, -0.0300f, 0));

        private readonly Transform _body, _chest, _left, _right, _item, _arrow;
        private readonly SkinnedMeshRenderer _string;
        private readonly GameObject _full, _empty;
        private readonly Quaternion _chestRest, _leftRest, _rightRest, _onBack, _swapped;
        private readonly Vector3 _ahead, _point, _behind;
        private readonly int _shot, _run;
        private readonly int[] _aiming;
        private float _carry, _pace = Snatch, _side, _loosedAt = -9;
        private bool _drawing, _used, _tied;

        public GameObject Item => _item.gameObject;
        /// <summary>Com flechas, ele atira; sem, bate com o próprio arco, na mão direita.</summary>
        public bool Armed { get; private set; }
        /// <summary>Se já há uma flecha na mão depois de sacar o arco.</summary>
        public bool Ready { get; set; }
        /// <summary>Maior distância entre os dedos e a corda enquanto ela está presa neles, em metros.</summary>
        public float Slack { get; private set; }
        /// <summary>O quanto a corda está puxada, de 0 a 1.</summary>
        public float Drawn { get; private set; }

        // Do Blender (x para a esquerda da pessoa, z para cima) para a Unity.
        private static Vector3 Way(float x, float y, float z) => new Vector3(-x, z, -y);
        private static Quaternion Turn(float w, float x, float y, float z) => new Quaternion(x, -z, y, w);

        /// <summary>Criado na pose de repouso.</summary>
        public Bow(PersonArt art, System.Func<string, Transform> bone, Transform body)
        {
            _body = body; _behind = art.BowBack; _chest = bone("chest"); _left = bone("handslot.l"); _right = bone("handslot.r");
            _item = art.Hold("Arco", bone).transform; _string = _item.GetComponent<SkinnedMeshRenderer>();
            _arrow = art.Hold("Flecha", bone).transform; _full = art.Hold("Aljava", bone); _empty = art.Hold("AljavaVazia", bone); art.Hold("Correia", bone);
            _chestRest = Local(_chest); _leftRest = Local(_left); _rightRest = Local(_right);
            // No repouso, o arco aponta para fora do braço e o alto dele, para a frente. Nas costas, a corda fica para o lado esquerdo.
            Quaternion held = Quaternion.Inverse(Quaternion.LookRotation(Vector3.left, Vector3.forward));
            Vector3 across = Vector3.Cross(Vector3.back, BackUp).normalized; if (across.x < 0) across = -across;
            _onBack = Quaternion.LookRotation(across, BackUp) * held; _swapped = Quaternion.LookRotation(Vector3.right, Vector3.forward) * held;
            _ahead = Quaternion.Inverse(_leftRest) * Vector3.left; _point = Quaternion.Inverse(_rightRest) * Vector3.forward;
            _shot = Animator.StringToHash("arco_atirar"); _run = Animator.StringToHash("arco_correr");
            _aiming = System.Array.ConvertAll(new[] { "arco_guarda", "arco_andar", "arco_aparar", "arco_aparar_alto" }, Animator.StringToHash);
        }

        private Quaternion Local(Transform t) => Quaternion.Inverse(_body.rotation) * t.rotation;

        /// <param name="used">Se é a arma da vez; senão, fica nas costas.</param>
        public void Use(bool used, bool arrows, bool inHand)
        {
            _used = used; Armed = used && arrows; Ready = true; _full.SetActive(!used || arrows); _empty.SetActive(used && !arrows); _pace = Coming;
            _item.name = used && !arrows ? "ArcoSemFlechas" : "Arco"; _drawing = used && inHand;
        }

        /// <summary>Sai das costas para a mão, ou volta.</summary>
        public void Move(bool toHand, bool atOnce, bool snatched)
        {
            _drawing = toHand && _used; _pace = snatched ? Snatch : _drawing ? Coming : Going; Ready = snatched || !toHand;
            if (atOnce) { _carry = _drawing ? 1 : 0; _side = 0; }
        }

        /// <summary>Depois dos movimentos do quadro.</summary>
        /// <param name="arms">O que os braços estão fazendo, e em que segundo desse movimento.</param>
        public void Follow(int arms, float at, float passed)
        {
            // Sem flechas, o arco passa da mão esquerda para a direita, e só volta às costas pela esquerda.
            _side = Mathf.MoveTowards(_side, _drawing && _used && !Armed && _carry >= 1 ? 1 : 0, passed / Swap);
            if (_drawing || _side == 0) _carry = Mathf.MoveTowards(_carry, _drawing ? 1 : 0, passed / _pace);
            Place();
            bool shooting = arms == _shot, aims = System.Array.IndexOf(_aiming, arms) >= 0, held = Armed && _drawing && _carry >= 1;
            bool arrow = held && (shooting ? at < Loosed || at >= Taken : Ready && (aims || arms == _run));
            if (shooting && at >= Taken) Ready = true;
            if (_arrow.gameObject.activeSelf != arrow) _arrow.gameObject.SetActive(arrow);
            Tie(held && (shooting ? at < Loosed || at >= Nocked : aims && Ready), shooting && at >= Loosed && at < Taken, passed);
        }

        private void Place()
        {
            Quaternion body = _body.rotation, chest = Local(_chest) * Quaternion.Inverse(_chestRest), hand = Local(_left) * Quaternion.Inverse(_leftRest), turn;
            Vector3 grip = _left.position;
            if (_carry >= 1) turn = hand;
            else
            {
                var path = _drawing ? Out : Home;
                Quaternion a = chest * _onBack, b = Near(chest * path.A, a), c = Near(chest * path.B, b), d = Near(hand, c);
                float k = _carry * 3; int i = Mathf.Min((int)k, 2); float f = k - i;
                turn = i == 0 ? Curve(a, a, b, c, f) : i == 1 ? Curve(a, b, c, d, f) : Curve(b, c, d, d, f);
                // O cabo chega à mão bem antes de o arco acabar de girar.
                Vector3 back = _chest.position + body * chest * (_behind - ChestAt), way = body * chest * path.Push * Mathf.Sin(Mathf.PI * _carry);
                grip = Vector3.Lerp(back, grip, Mathf.SmoothStep(0, 1, Mathf.Clamp01(_carry * 3.2f))) + way;
            }
            if (_side > 0)
            {
                float k = Mathf.SmoothStep(0, 1, _side); var other = Local(_right) * Quaternion.Inverse(_rightRest) * _swapped;
                turn = Quaternion.Slerp(turn, other, k); grip = Vector3.Lerp(grip, _right.position, k);
            }
            _item.SetPositionAndRotation(grip, body * turn * _leftRest);
        }

        /// <summary>Onde o peito fica no repouso.</summary>
        public Vector3 ChestAt { private get; set; }

        private static Quaternion Near(Quaternion q, Quaternion to) => Quaternion.Dot(q, to) >= 0 ? q : new Quaternion(-q.x, -q.y, -q.z, -q.w);

        private static Quaternion Curve(Quaternion a, Quaternion b, Quaternion c, Quaternion d, float f)
        {
            float P(float p, float q, float r, float s) => 0.5f * (2 * q + (r - p) * f + (2 * p - 5 * q + 4 * r - s) * f * f + (3 * q - p - 3 * r + s) * f * f * f);
            return new Quaternion(P(a.x, b.x, c.x, d.x), P(a.y, b.y, c.y, d.y), P(a.z, b.z, c.z, d.z), P(a.w, b.w, c.w, d.w)).normalized;
        }

        /// <summary>A corda vai até os dedos. Solta, volta de uma vez e vibra um instante.</summary>
        private void Tie(bool fingers, bool loose, float passed)
        {
            Vector3 ahead = _item.rotation * _ahead, up = _item.rotation * (Quaternion.Inverse(_leftRest) * Vector3.forward), to = _right.position - _item.position;
            float behind = -Vector3.Dot(to, ahead), off = (to + ahead * behind - up * Nock).magnitude;
            // Na passagem de um movimento para outro a mão pode estar longe: a corda só vai se os dedos estiverem mesmo nela.
            bool tied = fingers && off < 0.02f && behind > Brace - 0.02f;
            if (loose && _tied) _loosedAt = Time.time;
            _tied = tied;
            float want = tied ? Mathf.Clamp01((behind - Brace) / Pull) : 0, since = Time.time - _loosedAt;
            if (!tied && since < 0.18f) want = 0.05f * Mathf.Exp(-since * 26) * Mathf.Abs(Mathf.Sin(since * 150));
            Drawn = tied || since < 0.18f ? want : Mathf.MoveTowards(Drawn, 0, passed / 0.08f);
            if (tied) Slack = Mathf.Max(off, Mathf.Abs(behind - Brace - Pull * want));
            _string.SetBlendShapeWeight(0, 100 * Drawn);
        }

        /// <summary>De onde a flecha sai e para onde aponta.</summary>
        public void Aim(out Vector3 at, out Vector3 way) { at = _right.position; way = _right.TransformDirection(_point).normalized; }

        /// <summary>Uma flecha solta, com o encaixe na origem e a ponta para a frente.</summary>
        public Transform Shaft(Transform parent)
        {
            var shaft = new GameObject("Flecha solta").transform; shaft.SetParent(parent, false);
            var copy = Object.Instantiate(_arrow.gameObject, shaft, false).transform;
            copy.localPosition = Vector3.zero; copy.localRotation = Quaternion.Inverse(Quaternion.LookRotation(_point, Quaternion.Inverse(_rightRest) * Vector3.up)); copy.localScale = Vector3.one; copy.gameObject.SetActive(true);
            return shaft;
        }
    }
}
