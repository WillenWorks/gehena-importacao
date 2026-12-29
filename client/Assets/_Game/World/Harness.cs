using System.Collections.Generic;
using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>
    /// O que a pessoa carrega: na mão durante a luta; fora dela, a arma de uma mão na cintura, e espada de duas mãos, escudo, arco e cajado nas costas.
    /// Só troca de lugar: quem escolhe o movimento é <see cref="PersonBody"/>.
    /// </summary>
    public sealed class Harness
    {
        private const float Slide = 0.09f, LongSlide = 0.2f;
        /// <summary>Em que segundo a arma sai do lugar guardado e em qual volta para ele. Os mesmos de instantes.py, com que os movimentos foram feitos.</summary>
        private static readonly (float Take, float Drop) AtWaist = (0.17f, 0.90f), LongOnBack = (0.30f, 0.95f), StaffOnBack = (0.20f, 0.92f);
        /// <summary>Espada de duas mãos nas costas: para onde a ponta aponta. O mesmo de armas.py; o lugar depende do corpo.</summary>
        private static readonly Vector3 LongWay = new Vector3(-0.46f, -0.887f, -0.02f).normalized;
        private const float LongGuard = 0.008f;
        /// <summary>Cajado nas costas, com a pedra atrás do ombro esquerdo: para onde a pedra aponta. A base e a pedra, em metros, a partir desse ponto.</summary>
        private static readonly Vector3 StaffWay = new Vector3(-0.46f, 0.887f, -0.03f).normalized;
        private const float StaffButt = 0.80f, StaffStone = 0.853f, WandTip = 0.408f, ScepterTip = 0.533f, HammerTip = 0.384f;

        /// <summary>Uma peça e os dois lugares dela.</summary>
        private sealed class Piece { public Transform Item, Hand, Rest; public Vector3 HandAt, RestAt, FromAt; public Quaternion HandTurn, RestTurn, FromTurn; public float Since = -1, Slide; }

        private readonly PersonArt _art;
        private readonly System.Func<string, Transform> _bone;
        private readonly Transform _body, _waist, _palm;
        private readonly List<Piece> _pieces = new List<Piece>();
        private Quaternion _waistTurn;
        private readonly Vector3 _blade;
        private readonly Bow _bow;
        private readonly List<GameObject> _spare = new List<GameObject>();
        private bool _bowed;
        private float _take, _drop;
        private GameObject _sheath, _belt, _bracer;
        private float _length, _switchAt = -1, _tip;
        private bool _switchTo, _staff, _down;
        private Vector3 _shieldAt, _longAt, _staffAt;
        private Quaternion _shieldTurn, _longTurn, _staffTurn;

        public int Drawing { get; private set; }
        public int Sheathing { get; private set; }
        /// <summary>Se há o que guardar e sacar.</summary>
        public bool Carries { get; }
        public bool InHand { get; private set; } = true;
        public bool Stowed => Carries && !InHand && _switchAt < 0;

        /// <summary>Criado na pose de repouso, como as armas.</summary>
        public Harness(PersonArt art, string kind, System.Func<string, Transform> bone, Transform body)
        {
            _art = art; _bone = bone; _body = body;
            Carries = kind == "aprendiz" || kind == "espadachim" || kind == "mago" || kind == "clerigo" || kind == "arqueiro" || kind == "mestre_do_patio";
            Drawing = Animator.StringToHash("sacar"); Sheathing = Animator.StringToHash("guardar"); (_take, _drop) = AtWaist;
            _waist = new GameObject("Cintura").transform; _waist.SetParent(bone("hips"), false); Hang(art.Grips[0]); _palm = bone("handslot.l");
            _blade = bone("handslot.r").InverseTransformDirection(body.forward);
            if (kind != "aprendiz" && kind != "arqueiro") Measure();
            if (kind == "arqueiro") _bow = new Bow(art, bone, body) { ChestAt = body.InverseTransformPoint(bone("chest").position) };
        }

        /// <summary>Lugar da arma curta guardada: onde a mão está quando fecha no cabo.</summary>
        private void Hang(PersonArt.Grip grip) { _waist.localPosition = grip.Position; _waist.localRotation = _waistTurn = grip.Rotation; }

        /// <summary>Troca a arma, com a bainha dela, sem mudar se está na mão ou guardada.</summary>
        /// <param name="left">O que vai no braço esquerdo: o escudo, que guardado passa para as costas, ou a vembrassa, que nunca sai dele.</param>
        public GameObject Take(string weapon, string left = null)
        {
            foreach (var old in _pieces) Object.Destroy(old.Item.gameObject);
            foreach (var old in _spare) Object.Destroy(old);
            _spare.Clear(); _pieces.Clear(); if (_sheath != null) Object.Destroy(_sheath); if (_bracer != null) Object.Destroy(_bracer);
            _bowed = weapon == "Arco" || weapon == "ArcoSemFlechas";
            if (_bow != null) _bow.Use(_bowed, weapon == "Arco", InHand);
            if (_bowed) return TakeBow(weapon);
            bool large = weapon == "Montante"; _staff = weapon == "Cajado"; _down = weapon == "Adaga"; string with = _down ? "adaga_" : large ? "montante_" : _staff ? "cajado_" : left == "Escudo" ? "escudo_" : "";
            Drawing = Animator.StringToHash(with + "sacar"); Sheathing = Animator.StringToHash(with + "guardar"); (_take, _drop) = _staff ? StaffOnBack : large ? LongOnBack : AtWaist;
            _tip = _staff ? StaffStone : weapon == "Varinha" ? WandTip : weapon == "Cetro" ? ScepterTip : weapon == "Martelo" ? HammerTip : 0; Strikes = _down || weapon == "Martelo" || weapon == "Mateira";
            Hang(_art.Grips[_down ? 1 : 0]);
            if (_belt == null && !_staff) _belt = _art.Hold("Cinto", _bone);
            if (_belt != null) _belt.SetActive(!_staff);
            if (_staff) { _length = 0; Sling(_art.Hold(weapon, _bone).transform, _staffAt, _staffTurn); }
            else if (large) { _sheath = _art.Hold(weapon + "Bainha", _bone); _length = 0; Sling(_art.Hold(weapon, _bone).transform, _longAt, _longTurn); }
            else
            {
                _sheath = _art.Hold(weapon + "Bainha", _bone); _sheath.transform.SetParent(_waist, true);
                var item = _art.Hold(weapon, _bone); _length = Long(item);
                _pieces.Add(new Piece { Item = item.transform, Hand = item.transform.parent, HandTurn = Quaternion.identity, Rest = _waist, RestTurn = Quaternion.identity, Slide = Slide });
            }
            var held = _pieces[0].Item.gameObject;
            if (left == "Escudo") Shield(_art.Hold(left, _bone).transform); else _bracer = left != null ? _art.Hold(left, _bone) : null;
            if (!InHand) Move(false, true);
            return held;
        }

        /// <summary>O arco nas mãos: a faca de mateiro fica na bainha.</summary>
        private GameObject TakeBow(string weapon)
        {
            Drawing = Animator.StringToHash("sacar_arco"); Sheathing = Animator.StringToHash("guardar_arco"); _take = Bow.Leaves; _drop = Bow.Returns;
            _tip = 0; _staff = _down = false; Strikes = weapon != "Arco"; Hang(_art.Grips[0]);
            if (_belt == null) _belt = _art.Hold("Cinto", _bone);
            _belt.SetActive(true); _bracer = null;
            _sheath = _art.Hold("MateiraBainha", _bone); _sheath.transform.SetParent(_waist, true);
            var knife = _art.Hold("Mateira", _bone); _length = Long(knife); knife.transform.SetParent(_waist, false); _spare.Add(knife);
            return _bow.Item;
        }

        /// <summary>Do cabo até a ponta, com a folga da bainha.</summary>
        private float Long(GameObject item)
        {
            var bounds = item.GetComponent<MeshFilter>().sharedMesh.bounds;
            return Vector3.Dot(bounds.center, Point) + Mathf.Abs(bounds.extents.x * _blade.x) + Mathf.Abs(bounds.extents.y * _blade.y) + Mathf.Abs(bounds.extents.z * _blade.z) + 0.02f;
        }

        /// <summary>Arma grande, que vai da mão para as costas: a espada de duas mãos e o cajado.</summary>
        private void Sling(Transform item, Vector3 at, Quaternion turn)
        {
            // Os lugares são os da pose de repouso, mesmo que a troca aconteça no meio de um movimento.
            _pieces.Add(new Piece { Item = item, Hand = item.parent, HandTurn = Quaternion.identity, Rest = _bone("chest"), RestAt = at, RestTurn = turn, Slide = Slide });
        }

        /// <summary>O escudo sai do antebraço e deita nas costas, com a face para trás.</summary>
        private void Shield(Transform item)
        {
            _pieces.Add(new Piece { Item = item, Hand = item.parent, HandTurn = Quaternion.identity, Rest = _bone("chest"), RestAt = _shieldAt, RestTurn = _shieldTurn, Slide = LongSlide });
        }

        /// <summary>Mede, na pose de repouso, onde o escudo, a espada de duas mãos e o cajado ficam nas costas.</summary>
        private void Measure()
        {
            var chest = _bone("chest"); var arm = _art.Hold("Escudo", _bone); var item = arm.transform; var bounds = arm.GetComponent<MeshFilter>().sharedMesh.bounds;
            // No repouso a face do escudo olha para cima.
            item.rotation = Quaternion.LookRotation(-_body.forward, -_body.up) * Quaternion.Inverse(Quaternion.LookRotation(_body.up, _body.forward)) * item.rotation;
            item.position += _body.TransformPoint(_art.ShieldBack) - item.TransformPoint(bounds.center);
            _shieldAt = chest.InverseTransformPoint(item.position); _shieldTurn = Quaternion.Inverse(chest.rotation) * item.rotation; Object.Destroy(arm);
            // E a espada aponta para a frente, com a chapa para cima.
            (Vector3, Quaternion) Across(Vector3 at, Vector3 to)
            {
                var way = _body.TransformDirection(to); var turn = Quaternion.LookRotation(way, -_body.forward) * Quaternion.Inverse(Quaternion.LookRotation(_body.forward, -_body.up));
                return (chest.InverseTransformPoint(_body.TransformPoint(at) - way * LongGuard), Quaternion.Inverse(chest.rotation) * turn * _bone("handslot.r").rotation);
            }
            (_longAt, _longTurn) = Across(_art.LongBack, LongWay); (_staffAt, _staffTurn) = Across(_art.StaffBack, StaffWay);
        }

        public void Draw(float now) { if (InHand) return; _switchAt = now + _take; _switchTo = true; }
        public void Sheathe(float now) { if (!InHand) return; _switchAt = now + _drop; _switchTo = false; }
        /// <summary>A arma vai para a mão agora, sem esperar o saque terminar.</summary>
        public void Seize() { _switchAt = -1; if (!InHand) Move(true, false, true); if (_bowed) _bow.Ready = true; }
        public void Stow(bool atOnce) { _switchAt = -1; if (InHand) Move(false, atOnce); }

        /// <summary>Só a luz do cajado é grande.</summary>
        public bool Small => _down || _tip > 0 && !_staff;
        /// <summary>A adaga do Mago, com a ponta para baixo: a magia sai da palma esquerda.</summary>
        public bool Down => _down;
        /// <summary>O arco com flechas nas mãos, ou nulo.</summary>
        public Bow Shoots => _bowed && _bow.Armed ? _bow : null;
        /// <summary>Arma que só fere de perto, na mão de quem também alcança longe: a adaga, o martelo, a faca de mateiro e o arco sem flechas.</summary>
        public bool Strikes { get; private set; }
        /// <summary>Para onde a ponta olha, no espaço da mão.</summary>
        private Vector3 Point => _down ? -_blade : _blade;

        private void Move(bool toHand, bool atOnce, bool snatched = false)
        {
            if (!Carries) return;
            InHand = toHand; if (_bowed) _bow.Move(toHand, atOnce, snatched);
            foreach (var p in _pieces)
            {
                p.Item.SetParent(toHand ? p.Hand : p.Rest, true); p.FromAt = p.Item.localPosition; p.FromTurn = p.Item.localRotation; p.Since = Time.time;
                if (atOnce) Place(p, 1);
            }
        }

        private void Place(Piece p, float k)
        {
            p.Item.localPosition = Vector3.Lerp(p.FromAt, InHand ? p.HandAt : p.RestAt, k); p.Item.localRotation = Quaternion.Slerp(p.FromTurn, InHand ? p.HandTurn : p.RestTurn, k);
            if (k >= 1) p.Since = -1;
        }

        /// <param name="arms">O que os braços estão fazendo, e em que segundo desse movimento.</param>
        public void Follow(float now, bool seen, int arms, float at)
        {
            if (_switchAt >= 0 && now >= _switchAt) { _switchAt = -1; if (_switchTo != InHand) Move(_switchTo, false); }
            foreach (var p in _pieces) if (p.Since >= 0) Place(p, Mathf.SmoothStep(0, 1, (now - p.Since) / p.Slide));
            _bow?.Follow(arms, at, Time.deltaTime);
            if (seen && _length > 0) Lift();
            if (seen && _staff && !InHand && _pieces[0].Since < 0) LiftStaff(_pieces[0]);
        }

        /// <summary>De onde a luz sai e para onde vai: a ponta da arma, ou a palma esquerda de quem segura a adaga.</summary>
        public bool Tip(out Vector3 at, out Vector3 way)
        {
            at = way = Vector3.zero;
            if (_bowed) return false;
            if (_down) { way = _body.forward; at = _palm.position + way * 0.095f + Vector3.up * 0.01f; return true; }
            if (_tip == 0) return false;
            var item = _pieces[0].Item; way = item.TransformDirection(_blade).normalized; at = item.position + way * _tip; return true;
        }

        /// <summary>Sentada, a base do cajado encosta no chão e ele deita um pouco mais nas costas, em vez de atravessar.</summary>
        private void LiftStaff(Piece p)
        {
            p.Item.localPosition = p.RestAt; p.Item.localRotation = p.RestTurn;
            Vector3 down = -p.Item.TransformDirection(_blade).normalized; float high = p.Item.position.y - _body.position.y, lowest = Mathf.Clamp((0.02f - high) / StaffButt, -1, 1);
            if (down.y >= lowest) return;
            var axis = Vector3.Cross(down, Vector3.up);
            if (axis.sqrMagnitude > 1e-4f) p.Item.rotation = Quaternion.AngleAxis((Mathf.Asin(lowest) - Mathf.Asin(Mathf.Max(-1, down.y))) * Mathf.Rad2Deg, axis.normalized) * p.Item.rotation;
        }

        /// <summary>Sentada ou caída, a ponta da bainha encosta no chão e gira para cima, em vez de atravessar.</summary>
        private void Lift()
        {
            _waist.localRotation = _waistTurn;
            float high = _waist.position.y - _body.position.y;
            if (high > _length) return;
            Vector3 way = _waist.TransformDirection(Point);
            float lowest = Mathf.Clamp((0.02f - high) / _length, -1, 1);
            if (way.y >= lowest) return;
            var axis = Vector3.Cross(way, Vector3.up);
            if (axis.sqrMagnitude < 1e-4f) return;
            _waist.rotation = Quaternion.AngleAxis((Mathf.Asin(lowest) - Mathf.Asin(way.y)) * Mathf.Rad2Deg, axis.normalized) * _waist.rotation;
        }
    }
}
