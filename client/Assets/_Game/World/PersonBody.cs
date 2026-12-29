using System.Collections.Generic;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>O corpo animado de uma pessoa: escolhe o movimento e a expressão pelo que está acontecendo com ela.</summary>
    public sealed class PersonBody
    {
        private const float Blend = 0.12f, BattleSeconds = 5f, BreathSeconds = 4.2f, DeepBreath = 2.2f;
        private const int Whole = 0, Upper = 1;

        /// <summary>Movimento de ataque e o instante dele em que o golpe encosta.</summary>
        private readonly struct Swing { public readonly int Motion; public readonly float Contact; public Swing(string name, float contact) { Motion = Animator.StringToHash(name); Contact = contact; } }

        private static readonly int Calm = Animator.StringToHash("parado"), Yawning = Animator.StringToHash("bocejar"), ArmedWalk = Animator.StringToHash("andar_armado"), ArmedRun = Animator.StringToHash("correr_armado"), Ready = Animator.StringToHash("parado_armado"), Walk = Animator.StringToHash("andar"), Run = Animator.StringToHash("correr"),
            Fall = Animator.StringToHash("cair"), Nothing = Animator.StringToHash("nada"), Pace = Animator.StringToHash("Passo");
        /// <summary>Os golpes do Aprendiz, os mesmos com faca ou espada curta: sem técnica e com o corpo inteiro.</summary>
        private static readonly Swing[] Clumsy = { new Swing("aprendiz_talho", 0.38f), new Swing("aprendiz_estocada", 0.35f), new Swing("aprendiz_pancada", 0.42f) };
        /// <summary>Uma arma na mão, o que vai no braço esquerdo e o jeito de lutar com esse conjunto. O último golpe é o mais forte.</summary>
        private sealed class Kit
        {
            /// <summary>Conjuração e o jeito de soltar próprios desta arma; vazios, valem os gestos de mão livre.</summary>
            public int[] Casts = PersonBody.Casts; public Swing[] Spells = PersonBody.Spells;
            public string Name => Weapon + (Left != null ? "+" + Left : "");
            public readonly string Weapon, Left; public readonly Swing[] Swings; public readonly int Ready, Walk = ArmedWalk, Run = ArmedRun; public readonly int[] Hurts = PersonBody.Hurts;
            public Kit(string weapon, string left, string ready, string moves, params Swing[] swings)
            {
                Weapon = weapon; Left = left; Swings = swings; Ready = Animator.StringToHash(ready);
                if (moves != null) { Walk = Animator.StringToHash(moves + "_andar"); Run = Animator.StringToHash(moves + "_correr"); Hurts = Named(moves + "_aparar", moves + "_aparar_alto"); }
            }
        }
        private static readonly Swing[] Blows = { new Swing("golpe", 0.36f), new Swing("golpe_volta", 0.33f), new Swing("estocada", 0.34f), new Swing("golpe_forte", 0.40f) },
            Spells = { new Swing("lancar", 0.24f), new Swing("lancar_alto", 0.28f), new Swing("lancar_baixo", 0.30f) };
        /// <summary>Conjurações, cada uma na mesma ordem do seu jeito de soltar em <see cref="Spells"/>.</summary>
        private static readonly int[] Casts = { Animator.StringToHash("conjurar"), Animator.StringToHash("conjurar_alto"), Animator.StringToHash("conjurar_baixo") };
        private static readonly int[] Hurts = { Animator.StringToHash("apanhar"), Animator.StringToHash("apanhar_lado"), Animator.StringToHash("apanhar_baixo") };

        private static readonly Kit[] Beginner =
        {
            new Kit("Faca", null, "aprendiz_guarda", null, Clumsy), new Kit("Faca", "Vembrassa", "aprendiz_guarda", null, Clumsy),
            new Kit("Espada", null, "aprendiz_guarda", null, Clumsy), new Kit("Espada", "Vembrassa", "aprendiz_guarda", null, Clumsy),
        };

        private static readonly Swing[] Blade = { new Swing("lamina_talho", 0.35f), new Swing("lamina_reves", 0.37f), new Swing("lamina_fundo", 0.32f) },
            Dagger = { new Swing("faca_estocada", 0.27f), new Swing("faca_corte", 0.29f), new Swing("faca_abre", 0.40f) };
        /// <summary>O que o Espadachim sabe usar.</summary>
        private static readonly Kit[] Swordsman =
        {
            // A ponta sai de trás do escudo, o talho passa por cima dele, e a investida bate com ele antes do corte.
            new Kit("Gladio", "Escudo", "escudo_guarda", "escudo", new Swing("escudo_estocada", 0.32f), new Swing("escudo_talho", 0.38f), new Swing("escudo_investida", 0.47f)),
            new Kit("Gladio", null, "lamina_guarda", null, Blade),
            new Kit("Punhal", null, "faca_guarda", null, Dagger),
            new Kit("Machado", null, "machado_guarda", null, new Swing("machado_ceifa", 0.46f), new Swing("machado_gancho", 0.46f), new Swing("machado_fenda", 0.44f)),
            // Com o machado, o escudo empurra e a cabeça cai por cima dele; ponta não há.
            new Kit("Machado", "Escudo", "escudo_guarda", "escudo", new Swing("escudo_talho", 0.38f), new Swing("escudo_investida", 0.47f), new Swing("escudo_fenda", 0.44f)),
            new Kit("Montante", null, "montante_guarda", "montante", new Swing("montante_estocada", 0.42f), new Swing("montante_varre", 0.50f), new Swing("montante_talho", 0.50f)),
            new Kit("Gladio", "Vembrassa", "lamina_guarda", null, Blade),
            new Kit("Punhal", "Vembrassa", "faca_guarda", null, Dagger),
        };

        private static readonly Swing[] Wand = { new Swing("varinha_estalo", 0.37f), new Swing("varinha_risco", 0.39f), new Swing("varinha_fundo", 0.42f) }, Pointing = { new Swing("varinha_disparar", 0.30f) };
        private static readonly int[] Raised = Named("varinha_conjurar"), Open = Named("adaga_conjurar");
        private static readonly Swing[] Rite = { new Swing("adaga_descida", 0.34f), new Swing("adaga_diagonal", 0.34f), new Swing("adaga_peito", 0.34f) }, Pushing = { new Swing("adaga_disparar", 0.24f) };
        /// <summary>O que o Mago sabe usar. Com o cajado de duas mãos ele solta a magia cravando a base no chão; com a varinha, apontando com força; com a adaga, empurrando com a palma esquerda.</summary>
        private static readonly Kit[] Mage =
        {
            new Kit("Cajado", null, "cajado_guarda", "cajado", new Swing("cajado_varrida", 0.49f), new Swing("cajado_estocada", 0.46f), new Swing("cajado_pancada", 0.53f)) { Casts = Named("cajado_conjurar"), Spells = new[] { new Swing("cajado_cravar", 0.36f) } },
            new Kit("Varinha", null, "varinha_guarda", "varinha", Wand) { Casts = Raised, Spells = Pointing },
            new Kit("Varinha", "Vembrassa", "varinha_guarda", "varinha", Wand) { Casts = Raised, Spells = Pointing },
            new Kit("Adaga", null, "adaga_guarda", "adaga", Rite) { Casts = Open, Spells = Pushing },
            new Kit("Adaga", "Vembrassa", "adaga_guarda", "adaga", Rite) { Casts = Open, Spells = Pushing },
        };

        private static readonly Swing[] Scepter = { new Swing("cetro_desce", 0.46f), new Swing("cetro_abre", 0.46f), new Swing("cetro_ergue", 0.46f) };
        private static readonly Swing[] Hammer = { new Swing("martelo_marreta", 0.51f), new Swing("martelo_roda", 0.50f), new Swing("martelo_sobe", 0.48f) };
        /// <summary>O que o Clérigo sabe usar. O cetro solta a seta; o martelo só bate, mas é ele que o Clérigo ergue para a magia.</summary>
        private static readonly Kit[] Cleric =
        {
            Blessed("Cetro", null, "cetro", "cetro", Scepter), Blessed("Cetro", "Vembrassa", "cetro", "cetro", Scepter),
            Blessed("Martelo", null, "martelo", "martelo", Hammer), Blessed("Martelo", "Vembrassa", "martelo", "martelo", Hammer),
            Blessed("Martelo", "Escudo", "escudo_martelo", "escudo", new Swing("escudo_martelo_marreta", 0.51f), new Swing("escudo_martelo_roda", 0.50f), new Swing("escudo_martelo_sobe", 0.48f)),
        };
        private static Kit Blessed(string weapon, string left, string way, string moves, params Swing[] swings) =>
            new Kit(weapon, left, way + "_guarda", moves, swings) { Casts = Named(way + "_conjurar"), Spells = new[] { new Swing(way + "_disparar", 0.30f) } };

        private static readonly Swing Shot = new Swing("arco_atirar", Bow.Loosed);
        private static readonly Swing[] Knife = { new Swing("mateira_talho", 0.30f), new Swing("mateira_lasca", 0.30f), new Swing("mateira_bote", 0.32f) };
        /// <summary>O que o Arqueiro sabe usar. Há um jeito só de atirar; sem flechas, ele bate com o próprio arco.</summary>
        private static readonly Kit[] Archer =
        {
            new Kit("Arco", null, "arco_guarda", "arco", Shot),
            new Kit("ArcoSemFlechas", null, "arcada_guarda", "arcada", new Swing("arcada_desce", 0.38f), new Swing("arcada_volta", 0.38f), new Swing("arcada_ponta", 0.36f)),
            new Kit("Mateira", null, "mateira_guarda", "mateira", Knife),
            new Kit("Mateira", "Vembrassa", "mateira_guarda", "mateira", Knife),
        };

        /// <summary>Todos os conjuntos, pelo nome dos modelos. Quem decide qual cada pessoa veste é o servidor.</summary>
        private static readonly Dictionary<string, Kit> Kits = Named(Beginner, Swordsman, Mage, Cleric, Archer);
        private static Dictionary<string, Kit> Named(params Kit[][] all)
        {
            var kits = new Dictionary<string, Kit>();
            foreach (var some in all) foreach (var kit in some) kits.Add(kit.Name, kit);
            return kits;
        }

        /// <summary>Gestos de quem está parado há muito tempo.</summary>
        private static readonly int[] Gestures = Named("bocejar", "olhar");
        private static int[] Named(params string[] names) => System.Array.ConvertAll(names, Animator.StringToHash);
        private const float FirstPastime = 12f;

        private readonly PersonArt _art;
        private readonly Animator _animator;
        private readonly SkinnedMeshRenderer _skin;
        private Mesh _near, _far;
        private bool _close;
        private Swing[] _swings;
        private int _ready, _walk = ArmedWalk, _run = ArmedRun;
        private int[] _hurts = Hurts;
        private readonly int _sit, _seated, _stand;
        private readonly Harness _harness;
        private Kit _kit;
        private readonly bool _mage, _caster;
        private int[] _casts = Casts;
        private Swing[] _spells = Spells;
        private readonly TipLight _light;
        private bool _sitting;
        /// <summary>Relógio da respiração, em segundos; o mesmo de pé, sentada ou andando. O que está na malha, de 0 a 100.</summary>
        private float _breath, _air = -1;
        private float _rhythm = 1.2f, _raised = -1;
        private int _now, _turn, _spell, _hurt, _act;
        /// <summary>Quando a magia deve sair, e se o gesto de soltar já começou.</summary>
        private float _castEnds;
        private bool _loosing;
        /// <summary>Quanto o movimento em curso toca mais rápido que o normal. Só o tiro muda, para caber inteiro entre um disparo e outro.</summary>
        private float _rate = 1;
        private float _busyUntil, _upperUntil, _battleUntil, _castUntil, _castSince, _contactAt, _actSince, _struck = -1, _nextBlink, _upper;
        private readonly float[] _moods = new float[PersonArt.Moods.Length], _wanted = new float[PersonArt.Moods.Length];
        private readonly LongHair _hair;
        private float _restSince = -1, _nextPastime, _pastimeSince;
        private int _pastime = -1, _pastimes;

        public PersonBody(PersonArt art, string kind, Look look, GreyboxPalette palette, Transform parent)
        {
            _art = art;
            (_animator, _skin) = art.Make(parent); Dress(look);
            _swings = Blows; _ready = Ready;
            _mage = kind == "mago"; _caster = _mage || kind == "clerigo";
            string seat = kind == "espadachim" || kind == "mago" || kind == "clerigo" || kind == "arqueiro" ? kind : "aprendiz";
            _sit = Animator.StringToHash("sentar_" + seat); _seated = Animator.StringToHash("sentado_" + seat); _stand = Animator.StringToHash("erguer_" + seat);
            _harness = new Harness(art, kind, Bone, _animator.transform);
            _hair = new LongHair(art, Bone, _animator.transform);
            if (_caster) _light = new TipLight(palette.Light, _animator.transform);
            _turn = Random.Range(0, _swings.Length); _spell = Random.Range(0, _spells.Length); _hurt = Random.Range(0, _hurts.Length);
            if (kind == "mestre_do_patio") _harness.Take("Cajado");
            _harness.Stow(true);
            _now = Calm; _breath = Random.Range(0f, BreathSeconds * 3); _animator.Play(Calm, Whole, _breath / _art.Seconds(Calm)); _nextBlink = Time.time + Random.Range(1f, 5f);
        }

        /// <summary>Penteado e cores, do mesmo sexo, sem mudar o que ela está fazendo.</summary>
        public void Dress(Look look)
        {
            (_near, _far) = _art.Wear(look.Hair); _skin.sharedMaterials = _art.Paint(look); _skin.sharedMesh = _close ? _near : _far; _air = -1;
        }

        /// <summary>Se está no meio de um gesto de quem espera.</summary>
        public bool Passing => _pastime >= 0;

        /// <summary>Expressão escolhida por quem joga; vale até a pessoa andar, lutar ou cair.</summary>
        public Face? Posed { get; private set; }
        public void NextFace() { int next = ((int)(Posed ?? Face.Neutral) + 1) % PersonArt.Moods.Length; Posed = next == 0 ? null : (Face?)next; }

        /// <summary>Faz agora o próximo gesto de quem está parado há muito tempo.</summary>
        public void PassTime() { if (_restSince >= 0) _nextPastime = 0; }

        /// <summary>O movimento de quem está em paz: o respirar de sempre e, de vez em quando, um gesto.</summary>
        private int Rest(float now)
        {
            if (_restSince < 0) { _restSince = now; _nextPastime = now + FirstPastime + Random.Range(0f, 5f); }
            if (_pastime >= 0 && now > _pastimeSince + _art.Seconds(Gestures[_pastime]) - Blend * 2) { if (Gestures[_pastime] == Yawning) _breath = 0; _pastime = -1; _nextPastime = now + Random.Range(11f, 24f); }
            // Ninguém boceja no meio de uma respiração: espera soltar o ar.
            if (_pastime < 0 && now >= _nextPastime && _breath % BreathSeconds > BreathSeconds * 0.88f) { _pastime = _pastimes++ % Gestures.Length; _pastimeSince = now; _breath = 0; }
            return _pastime < 0 ? Calm : Gestures[_pastime];
        }

        /// <summary>O conjunto que ela mostra, pelo nome dos modelos.</summary>
        public string Weapon => _kit?.Name;
        /// <summary>Golpes que já estavam armados quando o dano chegou.</summary>
        public int Timed { get; private set; }
        /// <summary>Veste a arma e o que vai no braço esquerdo, sem mudar o que o corpo está fazendo.</summary>
        /// <param name="empty">O arco está sem flechas.</param>
        public void Wear(string weapon, string arm, bool empty)
        {
            if (string.IsNullOrEmpty(weapon)) return;
            string model = Model(weapon) + (empty ? "SemFlechas" : "");
            if (!Kits.TryGetValue(string.IsNullOrEmpty(arm) ? model : model + "+" + Model(arm), out var kit) && !Kits.TryGetValue(model, out kit)) { Debug.LogError($"Sem movimentos para {weapon} e {arm}."); return; }
            if (kit == _kit) return;
            _kit = kit; _casts = kit.Casts; _spells = kit.Spells; _spell = 0; _swings = kit.Swings; _ready = kit.Ready; _walk = kit.Walk; _run = kit.Run; _hurts = kit.Hurts; _raised = -1;
            _harness.Take(kit.Weapon, kit.Left);
        }
        private static string Model(string id) => char.ToUpperInvariant(id[0]) + id.Substring(1);

        /// <summary>
        /// Quem está trocando golpes já arma o próximo no ritmo dos anteriores, para o movimento inteiro aparecer e encostar na hora do dano.
        /// Se o golpe não vier, ele só bate no ar.
        /// </summary>
        public void Raise()
        {
            float now = Time.time;
            if (_struck < 0 || _raised > _struck || now < _castUntil || !_harness.InHand) return;
            var s = _swings[_turn % _swings.Length]; float left = _struck + _rhythm - now, rate = Rate(s.Motion);
            if (left * rate > s.Contact || left < 0.12f) return;
            float from = s.Contact - left * rate;
            _animator.CrossFadeInFixedTime(s.Motion, Mathf.Min(0.12f, left * 0.5f), Whole, from); _animator.CrossFadeInFixedTime(s.Motion, 0.06f, Upper, from);
            _raised = now; _battleUntil = now + BattleSeconds; Begin(s.Motion, from); _contactAt = now + left;
        }

        /// <summary>Um golpe acabou de acertar: se já estava armado, só continua; senão, o movimento entra perto do instante em que encosta.</summary>
        /// <param name="strong">Habilidade de arma, sem conjurar: usa o golpe mais forte.</param>
        public void Strike(bool spell = false, bool strong = false)
        {
            float now = Time.time;
            if (now < _struck + 0.05f) return;     // a magia que acabou de sair já é este golpe
            _harness.Seize(); _sitting = false;      // o primeiro golpe nunca espera o saque
            strong &= _castUntil <= 0 && !_mage; if (strong) spell = false;
            if (spell && _loosing)
            {
                bool near = Mathf.Abs(now - _contactAt) < 0.15f; _loosing = false;
                if (near) { _struck = now; _castUntil = 0; _battleUntil = now + BattleSeconds; _upperUntil = _busyUntil + 0.2f; return; }
            }
            float gap = now - _struck; if (_struck >= 0 && !spell && !strong && Mathf.Abs(gap - _rhythm) < 0.35f) _rhythm = gap;
            if (!spell && !strong && _raised > _struck && now - _raised < 0.7f)
            {
                float off = (_swings[_turn % _swings.Length].Contact - Acted(now)) / _rate;
                if (Mathf.Abs(off) < 0.12f) { _turn++; _struck = now; Timed++; _battleUntil = now + BattleSeconds; _upperUntil = _busyUntil + 0.2f; return; }
                // longe demais do contato: entra de novo, no lugar certo
            }
            var s = spell ? _spells[_castUntil > 0 ? _spell : _spell = (_spell + 1) % _spells.Length] : strong ? _swings[_swings.Length - 1] : _swings[_turn++ % _swings.Length];
            // O tiro que ninguém esperava ainda mostra o fim da puxada: a flecha sai um instante depois.
            bool shot = s.Motion == Shot.Motion; float from = Mathf.Max(0, s.Contact - (shot ? 0.22f : 0.1f)), blend = shot ? 0.12f : 0.06f;
            _animator.CrossFadeInFixedTime(s.Motion, blend, Upper, from); _animator.CrossFadeInFixedTime(s.Motion, blend, Whole, from);
            _struck = now; _castUntil = 0; _battleUntil = now + BattleSeconds; Begin(s.Motion, from); _upperUntil = _busyUntil + 0.2f; _contactAt = now + (s.Contact - from) / _rate;
        }

        /// <summary>Segundos até o golpe que está em curso encostar.</summary>
        public float UntilContact => Mathf.Clamp(_contactAt - Time.time, 0, 0.6f);
        /// <summary>A ponta da arma e para onde ela aponta. Falso para quem não tem arma que lança.</summary>
        public bool Tip(out Vector3 at, out Vector3 way) => _harness.Tip(out at, out way);

        /// <summary>Tamanho da seta que esta arma solta: só a do cajado é grande.</summary>
        public float Dart => _harness.Small ? 0.66f : 1;
        /// <summary>Se o golpe em curso é o da própria arma, e não uma magia.</summary>
        public bool Cutting => _harness.Strikes && Swinging;
        private bool Swinging => System.Array.Exists(_swings, s => s.Motion == _act);

        public void Flinch()
        {
            float now = Time.time; _battleUntil = now + BattleSeconds;
            if (_sitting || !_harness.InHand && _harness.Carries) return;      // primeiro levanta e saca
            if (now < _busyUntil || now < _castUntil || now < _upperUntil) return;
            int hurt = _hurts[_hurt = (_hurt + Random.Range(1, _hurts.Length)) % _hurts.Length];     // nunca o mesmo duas vezes seguidas
            _animator.CrossFadeInFixedTime(hurt, 0.04f, Whole); Begin(hurt, 0);
        }

        /// <summary>Movimento curto, que toca até quase o fim e leva junto as suas expressões.</summary>
        private void Begin(int motion, float from) { _now = _act = motion; Tempo(Rate(motion), from); }

        /// <summary>O tiro inteiro, da puxada à flecha seguinte na corda, cabe no intervalo entre dois disparos.</summary>
        private float Rate(int motion) => motion == Shot.Motion ? Mathf.Clamp((_art.Seconds(motion) - Blend * 0.5f) / _rhythm, 1, 1.6f) : 1;
        /// <summary>Em que segundo está o movimento em curso.</summary>
        private float Acted(float now) => (now - _actSince) * _rate;
        private void Tempo(float rate, float at) { _rate = rate; _actSince = Time.time - at / rate; _busyUntil = _actSince + (_art.Seconds(_act) - Blend) / rate; }

        /// <summary>Se atira flechas com o que tem nas mãos.</summary>
        public bool Shoots => _harness.Shoots != null;
        public Bow Bow => _harness.Shoots;

        /// <param name="seconds">Quanto dura a conjuração; zero se ela parou.</param>
        public void Casting(float seconds)
        {
            if (seconds > 0 && Time.time >= _castUntil) { _spell = (_spell + 1) % _spells.Length; _castSince = Time.time; }
            _castUntil = seconds > 0 ? Time.time + seconds + 0.3f : 0; _castEnds = Time.time + seconds;
            if (_loosing) { _loosing = false; _busyUntil = 0; }      // interrompida no meio do gesto: volta à guarda
        }

        /// <summary>O gesto de soltar começa antes de a magia sair, para o erguer aparecer inteiro e o contato cair na hora certa.</summary>
        private void Loosen(float now)
        {
            if (!_caster || _loosing || now >= _castUntil || now < _castEnds - _spells[_spell].Contact) return;
            var s = _spells[_spell]; float left = Mathf.Max(0, _castEnds - now), from = Mathf.Max(0, s.Contact - left);
            _harness.Seize(); _animator.CrossFadeInFixedTime(s.Motion, 0.08f, Whole, from); _animator.CrossFadeInFixedTime(s.Motion, 0.06f, Upper, from);
            Begin(s.Motion, from); _contactAt = now + left; _loosing = true;
        }

        /// <summary>Sentada, já no chão.</summary>
        public bool Seated => _sitting && Time.time >= _busyUntil;
        public bool Sitting => _sitting;
        public bool Armed => _harness.InHand;

        /// <summary>Guardar, sacar, sentar e levantar: movimentos que tocam uma vez, quando a postura muda.</summary>
        private void Follow(Stance stance, bool moving, bool alive, float now)
        {
            if (!alive) { _sitting = false; return; }
            bool sit = stance == Stance.Sitting && !moving, fight = stance == Stance.Ready || now < _castUntil;
            if (!sit && _sitting) { _sitting = false; if (!moving) Once(_stand, 0.14f, now); else _busyUntil = 0; }
            if (now < _busyUntil || now < _castUntil) { if (fight && now < _castUntil) _harness.Seize(); return; }
            // Com o arco já na mão, falta a flecha: a mão direita vai buscar uma na aljava.
            if (fight && _harness.InHand && _harness.Shoots is { Ready: false } bow) { bow.Ready = true; Once(Shot.Motion, 0.12f, now, Bow.Reach); _upperUntil = _busyUntil + 0.2f; }
            else if (fight && _harness.Stowed) { _harness.Draw(now); Once(_harness.Drawing, 0.08f, now); _upperUntil = _busyUntil + 0.2f; }
            else if (!fight && _harness.InHand && _harness.Carries)
            {
                _harness.Sheathe(now); Once(_harness.Sheathing, 0.16f, now); _upperUntil = _busyUntil + 0.2f;
            }
            else if (sit && !_sitting) { _sitting = true; Once(_sit, 0.2f, now); }
        }

        private void Once(int motion, float blend, float now, float from = 0)
        {
            _animator.CrossFadeInFixedTime(motion, blend, Whole, from); if (motion != _sit && motion != _stand) _animator.CrossFadeInFixedTime(motion, blend, Upper, from);
            Begin(motion, from);
        }

        public void Show(float speed, bool alive, Stance stance = Stance.Calm)
        {
            float now = Time.time; bool moving = speed > 0.4f;
            Follow(stance, moving, alive, now);
            if (alive && !moving) Loosen(now); if (now >= _castUntil || !alive) _loosing = false;
            bool slow = speed < 2.4f, hand = _harness.InHand && _harness.Carries;
            int want = !alive ? Fall : moving ? (hand ? slow ? _walk : _run : slow ? Walk : Run) : now < _castUntil && !_loosing ? _casts[_spell] : now < _busyUntil ? _act : _sitting ? _seated : hand ? _ready : Rest(now);
            if (want != Calm && (_pastime < 0 || want != Gestures[_pastime]))
            {
                _restSince = -1; _pastime = -1;
                // Quem só muda de postura continua com a expressão escolhida.
                if (want != _ready && want != _seated && want != _sit && want != _stand && want != _harness.Drawing && want != _harness.Sheathing) Posed = null;
            }
            if (want == Fall && _now != Fall) { _act = Fall; _actSince = now; _rate = 1; }
            // Quem sai andando no meio do tiro volta ao ritmo normal, para a passada não acelerar junto.
            if (_rate != 1 && moving && now < _upperUntil) { Tempo(1, Acted(now)); _upperUntil = _busyUntil + 0.2f; }
            float play = !moving && now < _busyUntil ? _rate : 1; if (_animator.speed != play) _animator.speed = play;
            _breath += Time.deltaTime;
            if (want != _now)
            {
                // Parada e sentada, o movimento começa no ponto certo da respiração, para o tronco e a pele andarem juntos.
                bool rests = want == Calm || want == _seated;
                // Quem parou de andar no meio de um golpe continua dele, e não do começo.
                float from = rests ? _breath % _art.Seconds(want) : want == _act && now < _busyUntil ? Acted(now) : 0;
                _animator.CrossFadeInFixedTime(want, want == Fall ? 0.08f : rests || _pastime >= 0 ? Blend * 2 : Blend, Whole, from); _now = want;
            }
            if (moving) _animator.SetFloat(Pace, Mathf.Clamp(speed / (slow ? _art.WalkPace : _art.RunPace), 0.6f, 2f));

            // Da cintura para cima o golpe continua mesmo se a pessoa sair andando.
            float upper = Mathf.MoveTowards(_upper, alive && moving && now < _upperUntil - 0.15f ? 1 : 0, Time.deltaTime / 0.12f);
            if (upper != _upper) { _upper = upper; _animator.SetLayerWeight(Upper, upper); if (upper == 0) _animator.Play(Nothing, Upper); }

            if (now > _nextBlink + 0.13f) _nextBlink = now + Random.Range(2f, 5.5f);
            bool seen = _skin.isVisible;
            if (seen) { Express(want, now); if (Detail() > 0.1f) Breathe(want == Fall ? 0 : now); }
            _hair.Follow(seen, Time.deltaTime);
            bool acting = alive && now < (moving ? _upperUntil - 0.15f : _busyUntil);
            _harness.Follow(now, seen, acting ? _act : want, Acted(now));
            if (_light != null && seen && Tip(out var stone, out var way)) 
                _light.Follow(stone, way, alive && now < _castUntil && !_loosing ? now - _castSince : -1, _spells[0].Motion == _act ? now - _contactAt : 9, _harness.Small, Swinging && !_harness.Strikes ? now - _contactAt : 9);
        }

        /// <summary>De perto, o corpo completo; na distância normal do jogo, o leve. A folga evita ficar trocando.</summary>
        /// <returns>Quanto da altura da tela a pessoa ocupa.</returns>
        private float Detail()
        {
            var camera = Camera.main;
            if (camera == null) return 0;
            float away = Vector3.Dot(_animator.transform.position - camera.transform.position, camera.transform.forward), part = 0.88f * camera.projectionMatrix.m11 / Mathf.Max(0.1f, away);     // quanto da altura da tela a pessoa ocupa
            bool close = part > (_close ? 0.27f : 0.30f);
            if (close != _close) { _close = close; _skin.sharedMesh = close ? _near : _far; _air = -1; }
            return part;
        }

        /// <summary>
        /// Respiração calma, 14 por minuto: o ar entra em 1,6 s, sai um pouco mais devagar e o peito descansa vazio. A mesma curva de respiracao.py.
        /// O bocejo puxa o dobro do ar, segura e solta de uma vez.
        /// </summary>
        /// <param name="now">Zero para quem está caída, que solta o ar.</param>
        private void Breathe(float now)
        {
            float t = _breath % BreathSeconds / BreathSeconds, s = now - _pastimeSince;
            float full = now == 0 ? 0 : _pastime >= 0 && Gestures[_pastime] == Yawning
                ? DeepBreath * (Mathf.SmoothStep(0, 1, (s - 0.15f) / 1.2f) - Mathf.SmoothStep(0, 1, (s - 1.9f) / 0.75f))
                : t < 0.38f ? Mathf.SmoothStep(0, 1, t / 0.38f) : 1 - Mathf.SmoothStep(0, 1, (t - 0.40f) / 0.46f);
            float want = 100 * full / DeepBreath, next = _air < 0 ? want : Mathf.MoveTowards(_air, want, Time.deltaTime * 160);
            if (Mathf.Abs(next - _air) < 0.2f) return;
            _air = next; _skin.SetBlendShapeWeight(PersonArt.Moods.Length - 1, next);
        }

        /// <summary>O rosto segue as expressões do movimento: rápido no golpe e na dor, macio no resto. Piscar vale por cima de tudo.</summary>
        private void Express(int motion, float now)
        {
            bool acting = motion == Fall || now < _busyUntil || now < _upperUntil;
            if (Posed is Face posed) { System.Array.Clear(_wanted, 0, _wanted.Length); _wanted[(int)posed] = 1; }
            else if (acting) _art.MoodsAt(_act, Acted(now), _wanted);
            else if (now < _castUntil) _art.MoodsAt(_casts[_spell], (now - _castSince) % _art.Seconds(_casts[_spell]), _wanted);
            else _art.MoodsAt(motion, _pastime < 0 ? 0 : now - _pastimeSince, _wanted);
            float shut = now > _nextBlink && !acting && Posed == null ? 1 : 0, quick = Time.deltaTime / 0.06f, soft = Time.deltaTime / (acting ? 0.07f : 0.18f);
            for (int i = 1; i < _moods.Length; i++)
            {
                bool lids = i == (int)Face.Blink; float want = lids ? Mathf.Max(shut, _wanted[i]) : _wanted[i] * (1 - shut);
                if (_moods[i] == want) continue;
                _moods[i] = Mathf.MoveTowards(_moods[i], want, lids || shut > 0 ? quick : soft);
                _skin.SetBlendShapeWeight(i - 1, 100 * _moods[i]);
            }
        }

        /// <summary>A pedra acende enquanto ele conjura e estoura quando a magia sai. Com o cajado, um círculo corre pelo chão onde a base bateu; com a varinha e o cetro, a ponta pisca também no golpe comum.</summary>
        private sealed class TipLight
        {
            private static readonly Color Pale = new Color(0.90f, 0.96f, 1);
            private readonly Glow _ball, _ring; private readonly Transform _body;
            public TipLight(Material light, Transform body) { _body = body; _ball = new Glow(Glow.Shape.Ball, light, body); _ring = new Glow(Glow.Shape.Ring, light, body); }

            /// <param name="casting">Há quantos segundos conjura; negativo se não está conjurando.</param>
            /// <param name="since">Segundos desde que a magia saiu; negativo enquanto ainda vai sair.</param>
            /// <param name="blow">O mesmo, para o golpe comum.</param>
            public void Follow(Vector3 stone, Vector3 way, float casting, float since, bool small, float blow)
            {
                float k = Mathf.Clamp01(casting / 0.9f), size = 0, force = 0;
                if (small)
                {
                    if (since < 0) { size = 0.11f + 0.03f * Mathf.Max(0, 1 + since / 0.3f); force = 0.75f; }
                    else if (since < 0.18f) { size = 0.13f + 1.0f * since; force = 0.95f * (1 - since / 0.18f); }
                    else if (casting >= 0) { size = 0.08f + 0.035f * k + 0.006f * Mathf.Sin(casting * 9); force = 0.3f + 0.4f * k; }
                    else if (blow >= 0 && blow < 0.16f) { size = 0.06f + 0.5f * blow; force = 0.7f * (1 - blow / 0.16f); }
                }
                else if (since < 0) { size = 0.25f + 0.05f * Mathf.Max(0, 1 + since / 0.3f); force = 0.7f; }
                else if (since < 0.30f) { size = 0.32f + 0.7f * since; force = 0.9f * (1 - since / 0.30f); }
                else if (casting >= 0) { size = 0.17f + 0.07f * k + 0.012f * Mathf.Sin(casting * 9); force = 0.2f + 0.45f * k; }
                _ball.Show(Pale, force);
                if (force > 0) { _ball.At.position = stone; _ball.At.localScale = Vector3.one * size; }
                float wave = since >= 0 && !small ? since / 0.35f : 1;
                _ring.Show(Pale, wave < 1 ? 0.6f * (1 - wave) : 0);
                if (wave >= 1) return;
                var foot = stone - way * 1.645f; foot.y = _body.position.y + 0.03f;
                _ring.At.SetPositionAndRotation(foot, Quaternion.identity); _ring.At.localScale = Vector3.one * (0.08f + 0.75f * (1 - (1 - wave) * (1 - wave)));
            }
        }

        /// <summary>
        /// O cabelo comprido pesa, encosta no corpo e chega um pouco depois da cabeça: três cachos de três ossos. A mesma conta de fisica.py,
        /// onde o movimento foi aprovado. O cabelo curto não está preso a estes ossos.
        /// </summary>
        private sealed class LongHair
        {
            private const float Firm = 1.5f, Drag = 0.42f, Weight = 0.55f, Thick = 0.022f, Carry = 0.70f, Step = 1 / 120f;
            private static readonly float[] Bend = { 38, 26, 26 };

            private sealed class Bone { public Transform At; public Quaternion Rest; public Vector3 From, Way, Tip, Old; public float Length; }
            private readonly Bone[] _bones; private readonly Transform _head;
            private readonly (Transform On, Vector3 At, float Radius)[] _balls; private readonly Vector3[] _was, _is;
            private Vector3 _headWas; private Quaternion _headTurn; private float _step = Step; private bool _lost = true;

            /// <summary>Criado na pose de repouso, de pé.</summary>
            public LongHair(PersonArt art, System.Func<string, Transform> bone, Transform body)
            {
                _head = bone("head");
                _bones = System.Array.ConvertAll(art.Locks, l =>
                {
                    var b = bone(l.Bone); Vector3 end = b.InverseTransformPoint(body.TransformPoint(l.End));
                    return new Bone { At = b, Rest = b.localRotation, From = b.localPosition, Way = end.normalized, Length = end.magnitude };
                });
                _balls = System.Array.ConvertAll(art.Balls, b => (bone(b.Bone), bone(b.Bone).InverseTransformPoint(body.TransformPoint(b.At)), b.Radius));
                _was = new Vector3[_balls.Length]; _is = new Vector3[_balls.Length];
            }

            public void Follow(bool seen, float passed)
            {
                if (!seen) { _lost = true; return; }
                Vector3 head = _head.position; Quaternion turn = _head.rotation;
                for (int i = 0; i < _balls.Length; i++) _is[i] = _balls[i].On.TransformPoint(_balls[i].At);
                bool fresh = _lost || (head - _headWas).sqrMagnitude > 1;
                if (fresh) { _headWas = head; _headTurn = turn; System.Array.Copy(_is, _was, _is.Length); }
                int steps = Mathf.Clamp(Mathf.RoundToInt(passed / Step), 1, 12); float step = Mathf.Clamp(passed / steps, 0.001f, 2 * Step), last = 0;
                for (int s = 1; s <= steps; s++)
                {
                    float u = s / (float)steps; Vector3 go = (head - _headWas) * ((u - last) * Carry); last = u;
                    Vector3 at = Vector3.Lerp(_headWas, head, u); Quaternion of = Quaternion.Slerp(_headTurn, turn, u);
                    for (int i = 0; i < _bones.Length; i++)
                    {
                        // Cada cacho recomeça na cabeça; os outros ossos dele nascem do anterior.
                        if (i % 3 == 0) { _from = at; _turn = of; }
                        Move(_bones[i], Bend[i % 3], go, u, step, fresh && s == 1);
                    }
                    _step = step;
                }
                _headWas = head; _headTurn = turn; System.Array.Copy(_is, _was, _is.Length); _lost = false;
            }

            private Vector3 _from; private Quaternion _turn;

            private void Move(Bone b, float bend, Vector3 go, float u, float step, bool fresh)
            {
                Vector3 at = _from + _turn * b.From; Quaternion rest = _turn * b.Rest; Vector3 way = rest * b.Way; float pull = step * b.Length * 2;
                if (fresh) b.Tip = b.Old = at + way * b.Length;
                Vector3 now = b.Tip + go, tip = now + (b.Tip - b.Old) * (Mathf.Pow(1 - Drag, step * 60) * step / _step) + way * (Firm * pull) + Vector3.down * (Weight * pull);
                tip = at + (tip - at).normalized * b.Length;
                for (int n = 0; n < 2; n++)
                    for (int i = 0; i < _balls.Length; i++)
                    {
                        Vector3 center = Vector3.Lerp(_was[i], _is[i], u), away = tip - center; float room = _balls[i].Radius + Thick;
                        if (away.sqrMagnitude < room * room) tip = at + (center + away.normalized * room - at).normalized * b.Length;
                    }
                Vector3 to = (tip - at).normalized; float angle = Vector3.Angle(way, to);
                // Perto do limite ele cede cada vez menos, em vez de parar de uma vez.
                if (angle > bend * 0.6f)
                {
                    float soft = bend * (0.6f + 0.4f * (float)System.Math.Tanh((angle / bend - 0.6f) / 0.4f));
                    to = Quaternion.AngleAxis(soft, Vector3.Cross(way, to).normalized) * way; tip = at + to * b.Length;
                }
                b.Old = now; b.Tip = tip;
                _turn = Quaternion.FromToRotation(way, to) * rest; _from = at; b.At.rotation = _turn;
            }
        }

        private Transform Bone(string name)
        {
            foreach (var t in _skin.bones) if (t.name == name) return t;
            return null;
        }

    }
}
