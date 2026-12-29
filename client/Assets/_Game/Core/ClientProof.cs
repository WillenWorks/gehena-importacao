using System;
using System.Collections;
using System.IO;
using System.Linq;
using Gehena.Client.UI;
using Gehena.Client.World;
using Gehena.Protocol;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UIElements;
using MouseButton = UnityEngine.InputSystem.LowLevel.MouseButton;

namespace Gehena.Client.Core
{
    /// <summary>
    /// Prova automática do client gerado: Gehena.exe -prova PASTA. Cria conta e personagem pela tela,
    /// anda com mouse e teclado simulados, sai, volta e confere o lugar. Escreve resultado.txt e
    /// sai com código 0 (certo) ou 1 (falhou).
    /// Com -espera, entra e fica falando sozinho até surgir o arquivo fim.txt: abra este primeiro.
    /// Com -par, silencia e volta a ouvir a pessoa que está esperando.
    /// Com -mecanica, gira a câmera e confere em cada ângulo as teclas de andar, as paredes e a área de clique.
    /// Com -luta, em vez de conversar, vence um monstro, cai para um bando e se levanta.
    /// Com -classe ID, sobe até o nível 10, troca de classe com o mestre e usa as habilidades (servidor com --experiencia alta).
    /// Com -grupo lidera e, em outra janela, -grupo entra: um Clérigo convida e só cura; um Espadachim aceita e luta. O banco
    /// da prova tem de criar os personagens já com classe.
    /// O Arqueiro esvazia a aljava: o mundo dele precisa de um conteúdo com 60 flechas ou menos.
    /// Com -convite CODIGO, usa o convite ao criar a conta.
    /// Com -aparencia, fotografa todos os cabelos e cores e enche a conta; com -homem, o personagem da prova é um homem.
    /// Com -digitar, espera alguém escrever "abc" no e-mail e apertar Enter com o teclado do sistema.
    /// </summary>
    public sealed class ClientProof : MonoBehaviour
    {
        private string _folder;
        private Game _game;
        private EntryScreen _entry;
        private ChatPanel _chat;
        private IsoCamera _view;
        private CombatHud _hud;
        private string _failure;
        private bool _sharesScreen;

        private IEnumerator Start()
        {
            string[] args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-prova");
            if (i < 0 || i + 1 >= args.Length) yield break;
            _folder = args[i + 1];
            Directory.CreateDirectory(_folder);
            Application.logMessageReceived += (text, _, type) => { if (type == LogType.Exception) _failure ??= text; };
            // A janela da prova pode estar atrás de outra: aceita a entrada simulada mesmo assim.
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            // Teclado e mouse só da prova: quem estiver usando o computador não atrapalha.
            foreach (var real in new System.Collections.Generic.List<InputDevice>(InputSystem.devices)) if (real is Keyboard || real is Mouse) InputSystem.DisableDevice(real);
            InputSystem.AddDevice<Keyboard>().MakeCurrent(); InputSystem.AddDevice<Mouse>().MakeCurrent();
            _game = GetComponent<Game>(); _entry = FindAnyObjectByType<EntryScreen>(); _chat = FindAnyObjectByType<ChatPanel>();
            _game.IgnoreFocus = true; _view = FindAnyObjectByType<IsoCamera>(); _view.IgnoreFocus = true; _hud = FindAnyObjectByType<CombatHud>();
            yield return Steps(args.Contains("-espera"), args.Contains("-digitar"), args.Contains("-par"));
            if (_failure != null) { yield return new WaitForEndOfFrame(); Save("falha"); }
            Finish();
        }

        private IEnumerator Steps(bool wait, bool type, bool pair)
        {
            var random = new System.Random();
            string Letters(int n) => new string(Enumerable.Range(0, n).Select(k => (k % 2 == 0 ? "bdglmnrstv" : "aeiou")[random.Next(k % 2 == 0 ? 10 : 5)]).ToArray());
            string email = Letters(12) + "@exemplo.test", password = "oliveiras no sal", name = Letters(8);

            yield return new WaitForSeconds(1);
            yield return Shot("0_abertura");
            yield return Press(Key.Space);
            yield return Until(() => _entry.Screen == "tela-entrar", "qualquer tecla passar da abertura");
            yield return new WaitForSeconds(0.3f);
            yield return Shot("1_entrar");
            if (type)
            {
                File.WriteAllText(Path.Combine(_folder, "digite.txt"), "");
                yield return Until(() => _entry.Root.Q<TextField>("entrar-email").value == "abc", "digitação no e-mail");
                yield return Until(() => _entry.Notice.Contains("Confira o e-mail"), "Enter enviar a tela");
            }
            Fill("entrar-email", email); Fill("entrar-senha", "senha errada qualquer");
            yield return Click("entrar");
            yield return Until(() => !_entry.Busy, "resposta da senha errada");
            if (!_entry.Notice.Contains("não conferem")) Fail("senha errada deu: " + _entry.Notice);

            yield return Click("ir-conta");
            yield return Until(() => _entry.Screen == "tela-conta" && !_entry.Busy, "tela de criar conta");
            string[] args = Environment.GetCommandLineArgs();
            int code = Array.IndexOf(args, "-convite");
            if (code > 0) Fill("conta-convite", args[code + 1]);
            Fill("conta-email", email); Fill("conta-senha", password); Fill("conta-repetir", password); Fill("conta-nascimento", "01/05/1990");
            yield return Shot("2_conta");
            yield return Click("criar-conta");
            yield return Until(() => _entry.Screen == "tela-personagens" && !_entry.Busy, "lista de personagens");
            yield return Click("novo");
            yield return Appearance(args.Contains("-aparencia"));
            var look = _entry.Creating;
            Fill("nome", name);
            yield return Shot("3_novo_personagem");
            yield return Click("criar");
            yield return Until(() => _entry.Screen == "tela-personagens" && !_entry.Busy, "personagem criado");
            yield return new WaitForSeconds(0.6f);
            yield return Shot("4_personagens");
            if (args.Contains("-aparencia")) yield return Four(Letters);
            yield return Click("jogar");
            yield return Until(() => _game.Own != null, "entrada no mundo");
            if (_failure != null) yield break;
            if (!args.Contains("-aparencia") && _game.Own.Info.Look != look.Pack()) Fail("entrou no mundo com outra aparência");
            yield return new WaitForSeconds(1.5f);
            yield return Shot("5_mundo");

            // Teclado: W por meio segundo tem de tirar do lugar.
            Vector3 before = _game.Own.transform.position;
            double pressed = Time.realtimeSinceStartupAsDouble; int frames = 0;
            Keys(Key.W);
            while ((_game.Own.transform.position - before).magnitude < 0.005f && frames < 300) { frames++; yield return null; }
            double reaction = (Time.realtimeSinceStartupAsDouble - pressed) * 1000;
            yield return new WaitForSeconds(0.7f); Keys(); yield return new WaitForSeconds(0.6f);
            float walked = (_game.Own.transform.position - before).magnitude;
            if (walked < 1) Fail($"WASD andou só {walked:0.00} m");

            // Mouse: clica no chão e confere se chegou onde clicou.
            var camera = Camera.main;
            Vector3 screen = camera.WorldToScreenPoint(_game.Own.transform.position + Quaternion.Euler(0, 45, 0) * new Vector3(3, 0, -2));
            var ray = camera.ScreenPointToRay(screen); new Plane(Vector3.up, Vector3.zero).Raycast(ray, out float d);
            Vector3 target = ray.GetPoint(d);
            yield return MouseClick(screen);
            yield return Until(() => (_game.Own.transform.position - target).magnitude < 0.15f, "chegar onde o mouse clicou");

            if (args.Contains("-mecanica")) { yield return Mechanics(); yield break; }
            if (Environment.GetCommandLineArgs().Contains("-luta")) { yield return Fight(); yield break; }
            if (args.Contains("-classe")) { yield return Career(args[Array.IndexOf(args, "-classe") + 1]); yield break; }
            if (args.Contains("-grupo")) { yield return Party(args[Array.IndexOf(args, "-grupo") + 1] == "lidera"); yield break; }
            if (wait)
            {
                File.WriteAllText(Path.Combine(_folder, "dentro.txt"), "");
                bool heard = false, answered = false;
                for (int n = 1; n < 80 && !File.Exists(Path.Combine(_folder, "fim.txt")); n++)
                {
                    _game.Say($"Estou aqui, {n}.");
                    heard |= _chat.Lines.Any(l => l.Contains("arde"));
                    yield return new WaitForSeconds(1.2f);
                    if (answered || !_chat.Lines.Any(l => l.StartsWith("De ") && l.Contains("segredo"))) continue;
                    answered = true;
                    yield return TypeAndSend("/r recebi");
                    yield return new WaitForSeconds(1.2f);
                }
                if (!heard) Fail("não ouviu a outra pessoa");
                if (!answered) Fail("não recebeu a mensagem privada");
                _details = $"ouviu a outra pessoa; reação à tecla: {reaction:0} ms";
                yield break;
            }

            // Conversa: Enter abre, Esc fecha sem sair do mundo.
            yield return Press(Key.Enter);
            yield return new WaitForSeconds(0.3f);
            if (!_game.Typing) Fail("Enter não abriu a conversa");
            Fill("conversa", "A lâmpada ainda arde.");
            yield return Shot("6_conversa");
            yield return Press(Key.Enter);
            yield return Until(() => !_game.Typing && _chat.Lines.Any(l => l.Contains("arde")), "fala voltar do servidor");
            yield return new WaitForSeconds(0.3f);

            if (pair) yield return MuteAndBack();
            if (_failure != null) yield break;
            Vector3 left = _game.Own.transform.position;
            string details = $"TLS: {_game.TlsVersion}\nresposta: {_game.PingMs:0.0} ms\nWASD andou: {walked:0.0} m\nreação à tecla: {reaction:0} ms, {frames} quadros\ncorreções do servidor: {_game.Predictor.Corrections}, maior {_game.Predictor.LargestError * 100:0} cm\nà vista: {_game.Entities.Count}";
            yield return Press(Key.Escape);
            yield return Shot("9_menu");
            yield return Click("trocar");
            yield return Until(() => _entry.Screen == "tela-personagens" && !_entry.Busy, "voltar à lista pelo menu");
            yield return Click("jogar");
            yield return Until(() => _game.Own != null, "segunda entrada");
            if (_failure != null) yield break;
            yield return new WaitForSeconds(1);
            float moved = (_game.Own.transform.position - left).magnitude;
            if (moved > 0.05f) Fail($"voltou a {moved:0.00} m de onde saiu");
            yield return Shot("10_de_volta");
            _details = details + $"\nvoltou a {moved * 100:0} cm de onde saiu\nmotor: {Application.unityVersion}, {(IsIl2Cpp ? "IL2CPP" : "Mono")}";
        }

        /// <summary>Escolhe uma aparência pela tela. Com tudo, passa por todos os cabelos e cores dos dois sexos e guarda uma foto de cada.</summary>
        private IEnumerator Appearance(bool all)
        {
            yield return new WaitForSeconds(0.4f);
            yield return Click("feminino"); yield return Click("pele-4"); yield return Click("olhos-1"); yield return Click("cor-cabelo-2");
            if (_entry.Creating is var l && (!l.Female || l.Skin != 4 || l.Eyes != 1 || l.HairColor != 2)) Fail("a tela não guardou o que foi escolhido");
            int before = l.Hair; yield return Click("cabelo-depois");
            if (_entry.Creating.Hair != (before + 1) % Rules.Look.Hairs) Fail("a seta não trocou o cabelo");
            if (Environment.GetCommandLineArgs().Contains("-homem")) yield return Click("masculino");
            if (!all) { yield return new WaitForSeconds(0.6f); yield break; }
            double slowest = 0;
            foreach (string sex in new[] { "masculino", "feminino" })
            {
                yield return Click(sex);
                while (_entry.Creating.Hair != 0 && _failure == null) yield return Click("cabelo-depois");
                for (int hair = 0; hair < Rules.Look.Hairs && _failure == null; hair++)
                {
                    yield return Click($"cor-cabelo-{hair}"); yield return Click($"pele-{hair}"); yield return Click($"olhos-{hair % Rules.Look.EyeColors.Length}");
                    yield return new WaitForSeconds(0.5f);
                    yield return Shot($"c_{sex}_{hair}");
                    foreach (string side in new[] { "lado", "costas" }) { yield return Click("girar-direita"); yield return Click("girar-direita"); yield return new WaitForSeconds(0.7f); yield return Shot($"c_{sex}_{hair}_{side}"); }
                    for (int n = 0; n < 4; n++) yield return Click("girar-direita");
                    double began = Time.realtimeSinceStartupAsDouble; yield return Click("cabelo-depois"); yield return null; slowest = Math.Max(slowest, Time.realtimeSinceStartupAsDouble - began);
                }
            }
            for (int c = 8; c < 10; c++) { yield return Click("cor-cabelo-" + c); yield return new WaitForSeconds(0.3f); yield return Shot("c_cor_" + c); }
            File.WriteAllText(Path.Combine(_folder, "troca.txt"), $"{slowest * 1000:0} ms na troca de cabelo mais lenta");
        }

        /// <summary>Enche a conta: quatro personagens, e nenhuma vaga para o quinto.</summary>
        private IEnumerator Four(Func<int, string> letters)
        {
            for (int n = 2; n <= Rules.AccountRules.CharactersPerAccount && _failure == null; n++)
            {
                yield return new WaitForSeconds(0.8f);      // a câmera ainda desliza para o lugar
                yield return Click("novo"); yield return new WaitForSeconds(0.3f);
                Fill("nome", letters(7)); yield return Click("criar");
                yield return Until(() => _entry.Screen == "tela-personagens" && !_entry.Busy, "personagem " + n);
            }
            yield return new WaitForSeconds(1);
            yield return Shot("4_quatro_personagens");
            if (_entry.Root.Q("novo") != null) Fail("ainda há vaga depois do quarto personagem");
        }

        private EntityView Nearest(string kind) => _game.Entities.Values.Where(e => e.Info.Kind == kind && e.Alive)
            .OrderBy(e => (e.transform.position - _game.Own.transform.position).sqrMagnitude).FirstOrDefault();

        private IEnumerator Fight()
        {
            int dealt = 0, taken = 0, start = _game.MaxHealth;
            int dodges = 0, told = 0, mine = 0;
            _game.Struck += h => { if (h.From == _game.OwnId) mine++; };
            _game.Struck += h => { if (h.From == _game.OwnId) dealt += h.Damage; if (h.To == _game.OwnId) taken += h.Damage; if (h.Damage == 0 && !h.Heal && _game.Entities.ContainsKey(h.To)) { dodges++; if (_entry.Root.Q("flutuantes").Children().OfType<Label>().Any(l => l.text == "Esquivou")) told++; } };
            yield return Until(() => Nearest("coelho") != null, "ver um monstro");
            if (_failure != null) yield break;
            yield return Walk(new Vector3(17.5f, 0, 14.5f), "chegar perto dos monstros");
            if (_failure != null) yield break;

            // Entra de propósito no corpo do bicho: ao atacar, tem de sair dele antes do golpe.
            var prey = Nearest("coelho"); float Gap(EntityView e) => (e.transform.position - _game.Own.transform.position).magnitude - e.Radius;
            for (int n = 0; n < 30 && Gap(prey) > 0; n++) { _game.WalkTo(prey.transform.position, false); yield return new WaitForSeconds(0.15f); }
            float inside = Gap(prey), closest = 9;
            _game.Struck += h => { if (h.From == _game.OwnId && prey != null && h.To == prey.Info.Id) closest = Mathf.Min(closest, Gap(prey)); };
            // Clique de verdade em cima do monstro; daí em diante o jogo persegue e bate sozinho.
            for (int n = 0; n < 10 && _game.Target == null; n++) yield return MouseClick(Camera.main.WorldToScreenPoint(prey.Center));
            if (_game.Target == null) { Fail("o clique não escolheu o monstro"); yield break; }
            prey = _game.Target;
            float began = Time.realtimeSinceStartup;
            yield return Until(() => dealt > 0, "primeiro golpe");
            yield return new WaitForSeconds(0.25f);
            yield return Shot("6_luta");
            if (_failure == null && !_game.Own.Armed) Fail("bateu com a arma guardada");
            yield return Until(() => prey == null || !prey.Alive, "vencer o monstro", 25);
            yield return new WaitForSeconds(0.4f);
            yield return Shot("7_venceu");
            float took = Time.realtimeSinceStartup - began; int blows = mine, timed = _game.Own.TimedBlows;
            if (closest < 0.6f) Fail($"bateu dentro do bicho: a {closest:0.00} m da beirada do corpo dele");
            if (blows > 3 && timed < blows / 2) Fail($"só {timed} de {blows} golpes já vinham armados quando o dano chegou");
            if (_game.Target != null) Fail("o alvo caído continuou escolhido");
            yield return RestAndRise();
            if (_failure != null) yield break;
            yield return Press(Key.Tab);
            yield return null;
            if (_failure == null && _game.Target == null) Fail("Tab não escolheu ninguém");
            int corrections = _game.Predictor.Corrections; float error = _game.Predictor.LargestError;

            // O bando de lobos é forte demais para um novato: tem de derrubar.
            yield return Press(Key.Tab);
            _game.SetTarget(null);
            _game.WalkTo(new Vector3(52.5f, 0, 33.5f), false);
            yield return Until(() => taken > 0 && _game.Health < _game.MaxHealth / 2, "o bando atacar", 30);
            yield return Shot("8_bando");
            yield return Until(() => _game.Fallen, "cair", 30);
            yield return new WaitForSeconds(0.6f);
            if (told < dodges - 1) Fail($"{dodges} golpes sem acerto, e só {told} avisos de esquiva");
            yield return Shot("9_caiu");
            Vector3 fell = _game.Own.transform.position;
            Keys(Key.W); yield return new WaitForSeconds(0.5f); Keys();
            if ((_game.Own.transform.position - fell).magnitude > 0.05f) Fail("andou caído");
            yield return Until(() => _game.CanRise, "poder se levantar");
            yield return new WaitForSeconds(0.1f);
            yield return Click("levantar");
            yield return Until(() => !_game.Fallen && _game.Health == start, "levantar com a vida cheia");
            yield return new WaitForSeconds(0.6f);
            yield return Shot("10_levantou");
            _details = _rested + $"primeira luta: {took:0.0} s, {timed} de {blows} golpes armados a tempo\ncomeçou a {inside:0.00} m da beirada do bicho e bateu a {closest:0.00} m ou mais\ncausou {dealt}, sofreu {taken}, esquivas {dodges} com {told} avisos\nlevantou com {_game.Health} de {_game.MaxHealth}\ncorreções até vencer: {corrections}, maior {error * 100:0} cm; no fim: {_game.Predictor.Corrections}";
        }

        private string _rested = "";
        private int _behind;

        /// <summary>Em paz a arma volta para a bainha; X senta e levanta; andar também levanta, e só depois sai do lugar.</summary>
        private IEnumerator RestAndRise()
        {
            var own = _game.Own; float began = Time.realtimeSinceStartup;
            yield return Until(() => !own.Armed, "guardar a arma depois da luta", 9);
            float calm = Time.realtimeSinceStartup - began;
            yield return new WaitForSeconds(0.6f);
            yield return Shot("7_guardou");
            began = Time.realtimeSinceStartup;
            yield return Press(Key.X);
            yield return Until(() => own.Seated, "sentar com o X", 4);
            float sat = Time.realtimeSinceStartup - began;
            yield return new WaitForSeconds(0.3f);
            yield return Shot("7_sentou");
            yield return Press(Key.X);
            yield return Until(() => own.Stance == Stance.Calm, "levantar com o X", 2);
            yield return new WaitForSeconds(1.2f);
            yield return Press(Key.X);
            yield return Until(() => own.Seated, "sentar de novo", 4);
            Vector3 seat = own.transform.position; began = Time.realtimeSinceStartup;
            Keys(Key.W);
            yield return Until(() => (own.transform.position - seat).magnitude > 0.5f, "andar levantar quem está sentado", 3);
            float left = Time.realtimeSinceStartup - began; Keys();
            if (own.Stance == Stance.Sitting) Fail("andou sentado");
            yield return new WaitForSeconds(0.5f);
            _rested = $"guardou a arma {calm:0.0} s depois de vencer; sentou em {sat:0.0} s; levantou e andou meio metro em {left:0.0} s\n";
        }

        private EntityView Friend => _game.Entities.Values.FirstOrDefault(e => e.Info.Type == EntityType.Player && e != _game.Own);
        private bool Reads(string words) => _chat.Lines.Any(l => l.Contains(words));

        private IEnumerator Party(bool leads)
        {
            _sharesScreen = true;
            int dealt = 0, healed = 0; bool cured = false;
            _game.Struck += h => { if (h.From == _game.OwnId) { if (h.Heal) healed += h.Damage; else dealt += h.Damage; } else if (h.Heal && h.To == _game.OwnId) cured = true; };
            yield return Until(() => _game.Sheet != null, "ficha");
            if (_failure == null && _game.Sheet.ClassId != (leads ? "clerigo" : "espadachim")) Fail("nasceu " + _game.Sheet.ClassId);
            File.WriteAllText(Path.Combine(_folder, "dentro.txt"), "");
            yield return Until(() => Friend != null, "ver a outra pessoa", 40);
            // A outra janela acabou de abrir e tomou o foco: deixa assentar.
            yield return new WaitForSeconds(4);
            if (_failure == null && Friend == null) Fail("a outra pessoa sumiu");
            if (_failure != null) yield break;
            string other = Friend.Info.Name;
            if (leads)
            {
                yield return MouseClick(Camera.main.WorldToScreenPoint(Friend.Center), MouseButton.Right);
                yield return Until(() => _entry.Root.Q("pessoa").resolvedStyle.display == DisplayStyle.Flex, "botão direito abrir a pessoa", 3);
                yield return Shot("6_pessoa");
                yield return Click("convidar");
            }
            else
            {
                yield return Until(() => _game.Invitation != null, "convite", 20);
                yield return Shot("6_convite");
                yield return Click("convite-aceitar");
            }
            yield return Until(() => _game.Group != null && _game.Group.Members.Count == 2 && _game.Leads == leads, "grupo de duas pessoas", 20);
            if (_failure != null) yield break;
            _game.RaiseAttribute(leads ? 5 : 0, 10); _game.RaiseAttribute(3, 10);

            Vector3 field = new Vector3(leads ? 17.5f : 13.5f, 0, 21.5f); // os javalis só revidam
            if (leads)
            {
                yield return Until(() => Friend != null && Friend.transform.position.x < 15, "a outra pessoa ir na frente", 20);
                yield return Walk(field, "chegar ao campo");
                // Reforço clicando na pessoa; cura clicando no painel do grupo.
                var skills = _game.Sheet.Skills;
                int boost = skills.FindIndex(s => (Rules.SkillTarget)s.Target == Rules.SkillTarget.Ally && s.Id != "cura"), heal = skills.FindIndex(s => s.Id == "cura");
                var done = new System.Collections.Generic.List<(string, int)>();
                _game.Acted += a => { if (a.From == _game.OwnId && a.Phase == ActPhase.Done) done.Add((a.Skill, a.To)); };
                Vector3 seen = Vector3.zero;
                yield return Until(() => { bool still = Friend != null && (Friend.transform.position - seen).sqrMagnitude < 1e-6f; seen = Friend != null ? Friend.transform.position : seen; return still; }, "a outra pessoa parar");
                yield return Aim(Key.Digit1 + boost, () => Friend);
                yield return Until(() => done.Contains((skills[boost].Id, Friend.Info.Id)), "fortalecer a outra pessoa");
                yield return Until(() => Friend != null && Friend.Health < 90, "a outra pessoa se ferir", 30);
                yield return Press(Key.Digit1 + heal);
                yield return ClickOn(() => _entry.Root.Q("grupo-pessoas").Children().First(), "linha do grupo", () => _game.Aiming == null);
                yield return Until(() => healed > 0 && done.Contains(("cura", Friend.Info.Id)), "curar pelo painel do grupo");
                yield return new WaitForSeconds(0.25f);
                if (_failure != null) yield break;
                Vector3 toward = Friend.transform.position - _game.Own.transform.position;
                float turned = Mathf.Abs(Mathf.DeltaAngle(_game.Own.transform.GetChild(0).eulerAngles.y, Mathf.Atan2(toward.x, toward.z) * Mathf.Rad2Deg));
                if (turned > 15) Fail($"curou virado {turned:0} graus para outro lado");
                yield return Shot("7_curou");
                yield return Until(() => Reads("[Grupo] " + other + ": chega por hoje"), "a luta terminar", 60);
                if (_failure != null) yield break;
            }
            else
            {
                yield return Walk(field, "chegar ao campo");
                yield return Until(() => _game.Sheet.Boosts.Count > 0, "receber o reforço", 30);
                yield return Shot("7_reforco");
                float began = Time.realtimeSinceStartup;
                while (_failure == null && (!cured || _game.Target != null))
                {
                    if (Time.realtimeSinceStartup - began > 60) Fail("ninguém curou a tempo");
                    if (_game.Fallen) Fail("caiu mesmo com cura");
                    if (_game.Target == null && Nearest("javali") != null) _game.SetTarget(Nearest("javali"));
                    yield return null;
                }
                if (_game.Fallen) Fail("caiu mesmo com cura");
                if (_failure != null) yield break;
                yield return new WaitForSeconds(0.5f);
                _game.Say("chega por hoje", Channel.Group);
            }
            yield return new WaitForSeconds(1.5f);
            int xp = _game.Xp, classXp = _game.ClassXp;
            if (xp == 0) Fail("não ganhou experiência");
            if (leads && dealt > 0) Fail("o Clérigo bateu em alguém");

            if (leads)
            {
                // Opções de quem lidera: a escolha vai ao servidor e volta.
                yield return Click("grupo-opcoes");
                yield return Click("dividir-dano");
                yield return Until(() => !_game.Group.WantsShare && Reads("próprio dano"), "desligar a divisão");
                yield return new WaitForSeconds(1.2f);
                yield return Click("dividir-igual");
                yield return Until(() => _game.Group.WantsShare, "religar a divisão");
                yield return new WaitForSeconds(0.4f);
                yield return Shot("7b_opcoes");
                yield return Press(Key.Escape);
                yield return new WaitForSeconds(0.2f);
                if (_game.MenuOpen || _entry.Root.Q("opcoes-grupo").resolvedStyle.display != DisplayStyle.None) Fail("Esc não fechou as opções do grupo");
                // Só para ver se oito pessoas cabem na tela: este estado não vem do servidor.
                var full = _game.Group; var eight = new GroupState { Shares = true, WantsShare = true, LevelGap = full.LevelGap, MaxMembers = full.MaxMembers, Bonus = full.Bonus, ShareDistance = full.ShareDistance };
                var lives = new GroupVitals();
                for (int i = 0; i < 8; i++)
                {
                    eight.Members.Add(i == 0 ? full.Members[0] : new GroupMember { Key = 100 + i, Id = i == 5 ? 0 : 100000 + i, Name = "Nome Comprido " + i, ClassName = "Espadachim", Level = 10 + i });
                    if (i != 5) lives.Members.Add(new MemberVitals { Key = i == 0 ? full.Members[0].Key : 100 + i, Health = (byte)(i == 3 ? 0 : 100 - i * 9), Resource = 60, Xcm = i == 6 ? 100 : 2950, Zcm = i == 6 ? 100 : 2700 });
                }
                _game.ApplyGroup(eight); _game.ApplyVitals(lives); yield return null; _game.ApplyVitals(lives);
                yield return Shot("7c_oito");
                // Em cada texto do rodapé: dividindo, ninguém por perto, níveis distantes e divisão desligada.
                for (int i = 0; i < 4 && _failure == null; i++)
                {
                    eight.Shares = i < 2; eight.WantsShare = i < 3;
                    var none = new GroupVitals();
                    // O servidor manda a vida de verdade no meio: reaplica até a tela assentar.
                    for (int n = 0; n < 6; n++) { _game.ApplyGroup(eight); _game.ApplyVitals(i == 1 ? none : lives); yield return null; }
                    float bottom = _entry.Root.Q("grupo").worldBound.yMax;
                    if (bottom >= 470) Fail($"o grupo de oito cobre a conversa cheia: vai até {bottom:0} com \"{_entry.Root.Q<Label>("grupo-divisao").text}\"");
                }

                // A conjuração de outra pessoa, também só para ver na tela.
                if (Friend != null) _game.Casts[Friend.Info.Id] = ("Fogo", Time.unscaledTime, 1.7f);
                yield return new WaitForSeconds(0.8f);
                if (_hud.CastsShown != 1) Fail($"{_hud.CastsShown} barras de conjuração na tela");
                yield return Shot("7d_conjuracao");

                // Sai do mundo e volta: continua no grupo.
                yield return Press(Key.Escape);
                yield return Click("trocar");
                yield return Until(() => _entry.Screen == "tela-personagens" && !_entry.Busy, "voltar à lista");
                yield return new WaitForSeconds(2);
                yield return Click("jogar");
                yield return Until(() => _game.Own != null && _game.Group != null && _game.Leads && _game.Vitals(_game.Group.Members[1].Key) != null, "voltar ao grupo");
                yield return new WaitForSeconds(1);
                yield return Shot("8_voltou");
                yield return Until(() => _game.Group == null && Reads("se desfez"), "o grupo se desfazer", 30);
            }
            else
            {
                yield return Until(() => _game.Group != null && _game.Group.Members[0].Id == 0, "ver que a outra pessoa saiu do jogo", 20);
                yield return Shot("8_ausente");
                yield return Until(() => _game.Group != null && _game.Group.Members[0].Id != 0, "ver a outra pessoa voltar", 20);
                yield return new WaitForSeconds(4);
                yield return Click("grupo-sair");
                yield return Until(() => _game.Group == null, "sair do grupo");
            }
            _details = $"{_game.Sheet.ClassName} com {other}\nexperiência {xp} e {classXp}\ncausou {dealt}, curou {healed}\ncorreções {_game.Predictor.Corrections}, maior {_game.Predictor.LargestError * 100:0} cm";
        }

        private IEnumerator Career(string id)
        {
            int heals = 0, dealt = 0; _healed = 0; var used = new System.Collections.Generic.HashSet<string>();
            _game.Struck += h => { if (h.From == _game.OwnId) { if (h.Heal) { heals++; _healed += h.Damage; } else dealt += h.Damage; } };
            var cast = new System.Collections.Generic.HashSet<string>();
            _game.Acted += a => { if (a.From == _game.OwnId && a.Phase == ActPhase.Done) used.Add(a.Skill); if (a.From == _game.OwnId && a.Phase == ActPhase.Casting) cast.Add(a.Skill); };
            yield return Until(() => _game.Sheet != null && Nearest("coelho") != null, "ficha e um coelho");
            yield return Walk(new Vector3(17.5f, 0, 14.5f), "chegar perto dos coelhos");
            for (int n = 0; n < 10 && _game.Target == null; n++) { var hare = Nearest("coelho"); if (hare != null) yield return MouseClick(Camera.main.WorldToScreenPoint(hare.Center)); else yield return null; }
            // Golpe Forte pela tecla e pelo mouse; o resto até o nível 10 é no golpe básico.
            yield return Until(() => _game.Target != null, "escolher o coelho");
            yield return Aim(Key.Digit1, () => _game.Target);
            yield return Until(() => used.Contains("golpe_forte"), "Golpe Forte");
            yield return Shot("6_golpe_forte");
            float began = Time.realtimeSinceStartup;
            while (_failure == null && _game.Sheet.Level < 10)
            {
                if (Time.realtimeSinceStartup - began > 60) Fail("não chegou ao nível 10: " + _game.Sheet.Level);
                if (_game.Fallen) { if (_game.CanRise) _game.Rise(); }
                else if (_game.Target == null && Nearest("coelho") != null) _game.SetTarget(Nearest("coelho"));
                yield return null;
            }
            _game.SetTarget(null);
            yield return Press(Key.Digit2);
            yield return Until(() => used.Contains("primeiros_socorros"), "Primeiros Socorros");
            int attribute = id == "mago" ? 4 : id == "arqueiro" ? 2 : 0;
            yield return Press(Key.C);
            yield return Click("mais-" + attribute);
            yield return Until(() => _game.Sheet.Attributes[attribute] == 6, "subir o atributo");
            yield return Shot("7_ficha");
            yield return Press(Key.Escape);
            yield return new WaitForSeconds(0.2f);
            if (_game.MenuOpen) Fail("Esc abriu o menu em vez de fechar a ficha");

            yield return Walk(new Vector3(31.5f, 0, 20.5f), "chegar ao mestre");
            yield return MouseClick(Camera.main.WorldToScreenPoint(Nearest("mestre_do_patio").Center));
            yield return Until(() => _entry.Root.Q("mestre").style.display == DisplayStyle.Flex, "conversa com o mestre");
            yield return Shot("8_mestre");
            yield return Click("classe-" + id);
            yield return Until(() => _game.Sheet.ClassId == id && _game.Own.Info.Kind == id, "trocar de classe");
            if (_game.Sheet.Points != 27) Fail($"voltaram {_game.Sheet.Points} pontos, e não 27");
            _game.RaiseAttribute(attribute, 10); _game.RaiseAttribute(attribute, 5); _game.RaiseAttribute(3, 10);
            yield return Until(() => _game.Sheet.Points == 2, "distribuir os pontos");

            // G passa pelas armas da bolsa, na mesma ordem, e volta à primeira com o que ela levava no braço esquerdo.
            string expected = id switch { "espadachim" => "Gladio+Escudo, Punhal, Machado, Montante", "mago" => "Cajado, Varinha, Adaga", "clerigo" => "Cetro, Martelo", _ => "Arco, Mateira" };
            yield return Until(() => _game.Own.Weapon == expected.Split(',')[0], "receber as armas do mestre: " + expected);
            var kits = new System.Collections.Generic.List<string> { _game.Own.Weapon };
            for (int i = 0; _failure == null && i < 6; i++) { yield return Swap(); if (_game.Own.Weapon.Split('+')[0] == kits[0].Split('+')[0]) break; kits.Add(_game.Own.Weapon); }
            yield return Until(() => _game.Own.Weapon == kits[0], "voltar a " + kits[0]);
            if (string.Join(", ", kits) != expected) Fail("armas: " + string.Join(", ", kits));
            // Os javalis são com a primeira arma, mais alguns com a de perto, e o salão, com outro conjunto.
            if (id == "espadachim") { yield return Wield("Machado+Escudo"); yield return Wield("Montante"); }

            // Primeiro os javalis, que só revidam, usando tudo pela barra; depois o salão, já com alguns níveis e os pontos gastos.
            yield return Fight(id, used, "javali", new Vector3(13.5f, 0, 21.5f), 2 + _game.Sheet.Skills.Count, "9_habilidade");
            yield return Press(Key.K);
            yield return Until(() => _game.Sheet.SkillPoints > 0, "pontos de classe", 3);
            string first = _game.Sheet.Skills[0].Id; int points = _game.Sheet.SkillPoints;
            yield return Click("treinar-" + first);
            yield return Until(() => _game.Sheet.Skills[0].Level == 2 && _game.Sheet.SkillPoints == points - 1, "treinar a habilidade");
            yield return Shot("10_habilidades");
            yield return Press(Key.K);
            for (int i = 0; i < 6; i++) { _game.RaiseAttribute(attribute, 10); _game.RaiseAttribute(3, 5); }
            // Andando não se recupera: descansa sentado antes do salão, como quem joga faria.
            float hurt = (float)_game.Health / _game.MaxHealth, rest = Time.realtimeSinceStartup;
            if (hurt < 0.9f)
            {
                yield return Until(() => _game.Own.Stance == Stance.Calm, "ficar em paz", 9);
                yield return Press(Key.X);
                yield return Until(() => _game.Own.Seated, "sentar", 5);
                yield return Shot("10c_sentou");
                yield return Until(() => _game.Health >= _game.MaxHealth * 0.9f, "recuperar a vida sentado", 25);
            }
            rest = Time.realtimeSinceStartup - rest;
            int darts = _game.Darts;
            if (id == "mago")
            {
                if (darts < 3) Fail($"só {darts} setas saíram da pedra do cajado");
                yield return Wield("Adaga+Vembrassa"); yield return Beside("adaga");
                yield return Wield("Varinha+Vembrassa"); darts = _game.Darts;
            }
            if (id == "clerigo")
            {
                if (cast.Count != 3) Fail("o Clérigo só conjurou " + string.Join(", ", cast));
                if (darts < 3) Fail($"só {darts} setas saíram do cetro");
                yield return Wield("Martelo+Vembrassa"); yield return Beside("martelo");
                yield return Wield("Martelo+Escudo"); darts = _game.Darts;
            }
            if (id == "arqueiro")
            {
                if (_game.ArrowsLoosed < 3) Fail($"só {_game.ArrowsLoosed} flechas saíram do arco");
                yield return Archery();
                yield return Wield("Mateira+Vembrassa"); yield return Beside("faca de mateiro");
                yield return Wield("Arco"); yield return EmptyQuiver();
            }
            // Quem se cura luta mais devagar e chega aqui com menos nível: treina um pouco mais antes de entrar sozinho no salão.
            float training = Time.realtimeSinceStartup; EntityView boar = null;
            while (_failure == null && id == "clerigo" && _game.Sheet.Level < 14)
            {
                if (Time.realtimeSinceStartup - training > 40) Fail("não chegou ao nível 14: " + _game.Sheet.Level);
                if (boar == null || !boar.Alive) { boar = Nearest("javali"); if (boar != null) _game.SetTarget(boar); }
                yield return null;
            }
            for (int i = 0; i < 4; i++) { _game.RaiseAttribute(attribute, 5); _game.RaiseAttribute(3, 5); }
            int arrows = _game.ArrowsLoosed;
            yield return BeyondTheWall(_game.Sheet.Magic, () => dealt);
            yield return Fight(id, used, id == "mago" ? "sapo_do_brejo" : "carneiro_de_pedra", new Vector3(29.5f, 0, 29.5f), 0, "11_salao");
            if (id == "mago" && _game.Darts - darts < 3) Fail($"só {_game.Darts - darts} setas saíram da varinha");
            if (id == "arqueiro" && _game.ArrowsLoosed - arrows < 3) Fail($"só {_game.ArrowsLoosed - arrows} flechas saíram no salão");
            if (id == "clerigo" && _game.Darts != darts) Fail($"{_game.Darts - darts} setas saíram do martelo com escudo");
            _details = $"{_game.Sheet.ClassName} nível {_game.Sheet.Level}\nusou {string.Join(", ", used)}\ncausou {dealt}, curou {heals} vezes\ndescansou de {hurt * 100:0}% da vida em {rest:0} s\ncorreções {_game.Predictor.Corrections}, maior {_game.Predictor.LargestError * 100:0} cm{_dagger}";
        }

        /// <summary>Clica num monstro que a câmera mostra por cima da parede: a magia recusa, o golpe manda andar até ver.</summary>
        private IEnumerator BeyondTheWall(bool magic, Func<int> dealt)
        {
            _game.SetTarget(null); yield return null;      // com alguém marcado, a perseguição cancelaria este passo
            yield return Walk(new Vector3(24.5f, 0, 29.5f), "chegar atrás da parede do salão");
            string said = null; void Listen(string text) => said = text;
            _game.Warned += Listen; EntityView picked = null; Vector3 from = _game.Own.transform.position;
            for (float began = Time.realtimeSinceStartup; _failure == null && picked == null;)
            {
                if (Time.realtimeSinceStartup - began > 12) Fail($"nenhum monstro para clicar por cima da parede, em {_game.Own.transform.position}");
                foreach (var e in _game.Entities.Values.Where(x => x.Info.Monster && x.Alive && !_game.Sees(x)).ToList())
                {
                    if (e == null) continue;      // caiu ou sumiu entre um quadro e outro
                    Vector3 at = Camera.main.WorldToScreenPoint(e.Center);
                    if (at.x < 300 || at.x > UnityEngine.Screen.width - 60 || at.y < 170 || at.y > UnityEngine.Screen.height - 110) continue;
                    InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = at }); yield return null; yield return null;
                    if (e == null || _game.Hovered != e) continue;
                    yield return Shot("10b_fora_de_vista");
                    yield return MouseClick(Camera.main.WorldToScreenPoint(e.Center));
                    if (_game.Target == e || said != null) { picked = e; break; }
                }
                yield return null;
            }
            _game.Warned -= Listen;
            if (_failure != null) yield break;
            if (magic)
            {
                yield return new WaitForSeconds(0.3f);
                if (_game.Target != null || said == null || !said.Contains("fora de vista")) Fail("a magia aceitou um alvo fora de vista. Aviso: " + said);
                if ((_game.Own.transform.position - from).magnitude > 0.05f) Fail("andou atrás de um alvo recusado");
                yield break;
            }
            int before = dealt();
            yield return Until(() => dealt() > before || _game.Fallen, "andar até ver e acertar", 15);
            if (_failure == null && !_game.Fallen && (_game.Own.transform.position - from).magnitude < 1) Fail("acertou sem sair de trás da parede");
        }

        /// <summary>Vence um monstro usando a barra de habilidades com teclado e mouse.</summary>
        private IEnumerator Fight(string id, System.Collections.Generic.HashSet<string> used, string kind, Vector3 from, int enough, string picture)
        {
            yield return Walk(from, "chegar a " + kind);
            yield return Until(() => Nearest(kind) != null, "encontrar " + kind);
            var foe = Nearest(kind);
            if (foe == null) yield break;
            _game.SetTarget(foe);
            string all = string.Join(",", _game.Sheet.Skills.Select(s => s.Id)); bool shot = false; int before = used.Count, healed = _healed; float began = Time.realtimeSinceStartup;
            while (_failure == null && (used.Count < enough || foe != null && foe.Alive))
            {
                if (_game.Fallen && id == "clerigo" && kind == "carneiro_de_pedra")
                {
                    // Sozinho contra um bando, ele pode cair: levanta e mostra o mesmo conjunto contra um bicho só.
                    _dagger += $"\ncaiu no salão depois de curar {_healed - healed}, com {_game.Entities.Values.Count(e => e.Info.Monster && e.Alive && (e.transform.position - _game.Own.transform.position).magnitude < 3)} bichos em volta";
                    yield return Until(() => _game.CanRise, "poder se levantar"); _game.Rise(); yield return Until(() => !_game.Fallen, "levantar");
                    kind = "javali"; foe = null; began = Time.realtimeSinceStartup;
                    yield return Walk(new Vector3(13.5f, 0, 21.5f), "chegar aos javalis");
                }
                if (_game.Fallen) Fail($"caiu contra {kind}, nível {_game.Sheet.Level}, em {Time.realtimeSinceStartup - began:0} s, com {_game.Entities.Values.Count(e => e.Info.Monster && e.Alive && (e.transform.position - _game.Own.transform.position).magnitude < 3)} bichos em volta, depois de curar {_healed - healed} nesta luta. Usou " + string.Join(",", used));
                if (Time.realtimeSinceStartup - began > 45) Fail("não usou tudo ou não venceu. Usou " + string.Join(",", used) + " de " + all);
                if (foe == null || !foe.Alive) { foe = Nearest(kind); if (foe != null) _game.SetTarget(foe); }
                for (int i = 0; _failure == null && i < _game.Sheet.Skills.Count; i++)
                {
                    var s = _game.Sheet.Skills[i];
                    if (_game.OwnCast != null || _game.Cooldown(s.Id).Seconds > 0 || _game.Resource < s.Cost || _game.Sheet.Boosts.Any(b => b.Skill == s.Id)) continue;
                    // Primeiro o que falta usar: as duas primeiras magias já derrubam o bicho, e a terceira nunca sairia.
                    if (used.Count < enough && used.Contains(s.Id)) continue;
                    if (s.Id == "cura" && _game.Health > _game.MaxHealth * 0.8f && used.Contains("cura")) continue;
                    yield return Aim(Key.Digit1 + i, () => (Rules.SkillTarget)s.Target == Rules.SkillTarget.Enemy ? foe : _game.Own);
                    if (!shot) for (int n = 0; n < 120 && !used.Contains(s.Id); n++) { if (_game.OwnCast != null) { yield return new WaitForSeconds(0.3f); break; } yield return null; }
                    if (!shot && (used.Count >= before + 1 || enough == 0)) { shot = true; yield return Shot(picture); }
                    yield return new WaitForSeconds(0.5f);
                    if (foe == null || !foe.Alive) break;
                }
                yield return null;
            }
        }

        /// <summary>
        /// Atira com a corda sempre nos dedos; sai andando sem largar o alvo e volta a atirar ao parar, sem novo clique; Esc larga o alvo.
        /// </summary>
        private IEnumerator Archery()
        {
            EntityView foe = null; float slack = 0, drawn = 0, began = Time.realtimeSinceStartup; int start = _game.ArrowsLoosed, frames = 0;
            while (_failure == null && _game.ArrowsLoosed < start + 4)
            {
                if (Time.realtimeSinceStartup - began > 30) Fail($"só {_game.ArrowsLoosed - start} flechas em 30 s");
                if (foe == null || !foe.Alive) { foe = Nearest("javali"); if (foe != null) _game.SetTarget(foe); }
                yield return new WaitForEndOfFrame();
                if (_game.Own.Bow is { Drawn: > 0.1f } bow) { frames++; slack = Mathf.Max(slack, bow.Slack); drawn = Mathf.Max(drawn, bow.Drawn); }
            }
            // Os ombros dela são mais estreitos: a puxada inteira é mais curta.
            if (_failure == null && (drawn < (Rules.Look.Unpack(_game.Own.Info.Look).Female ? 0.80f : 0.85f) || slack > 0.03f)) Fail($"corda puxada até {drawn * 100:0}% e a {slack * 100:0.0} cm dos dedos");
            yield return Shot("10e_tiro");
            bool walked = false; int shots = 0, stops = 0; began = Time.realtimeSinceStartup;
            while (_failure == null && !walked)
            {
                if (Time.realtimeSinceStartup - began > 40) Fail($"não voltou a atirar depois de andar: {stops} paradas, {shots} flechas");
                foe = Nearest("javali"); if (foe == null) { yield return null; continue; }
                _game.SetTarget(foe); int one = _game.ArrowsLoosed; yield return Until(() => _game.ArrowsLoosed > one || foe == null || !foe.Alive, "primeira flecha", 12);
                if (foe == null || !foe.Alive) continue;
                Vector3 at = _game.Own.transform.position, away = at - foe.transform.position; away.y = 0; Vector3 to = Vector3.zero;
                foreach (float turn in new[] { 90f, -90f, 0f, 60f, -60f, 140f, -140f })
                {
                    Vector3 spot = at + Quaternion.Euler(0, turn, 0) * away.normalized * 2.5f; Vector2 a = new Vector2(at.x, at.z);
                    if (_game.Map.HasClearLine(new Rules.Vec2(a.x, a.y), new Rules.Vec2(spot.x, spot.z)) && _game.Entities.Values.All(e => (e.transform.position - spot).magnitude > e.Radius + 1.2f)) { to = spot; break; }
                }
                if (to == Vector3.zero) { yield return null; continue; }
                yield return MouseClick(Camera.main.WorldToScreenPoint(to)); yield return new WaitForSeconds(0.15f);
                if (_game.Target != foe || !_game.Holding) { if (foe != null && foe.Alive) Fail("perdeu o alvo ao andar"); continue; }
                yield return Until(() => !_game.Predictor.IsMoving, "parar", 5); stops++;
                if ((_game.Own.transform.position - at).magnitude < 1) Fail("não saiu do lugar");
                int before = _game.ArrowsLoosed; float still = Time.realtimeSinceStartup;
                while (foe != null && foe.Alive && _game.ArrowsLoosed == before && Time.realtimeSinceStartup - still < 3.5f) yield return null;
                shots += _game.ArrowsLoosed - before; walked = _game.ArrowsLoosed > before && _game.Holding && _game.Target == foe;
            }
            if (_failure == null)
            {
                yield return Press(Key.Escape); yield return new WaitForSeconds(0.2f);
                if (_game.Target != null || _game.MenuOpen) Fail("Esc não largou o alvo, ou abriu o menu");
            }
            _dagger += $"\ntiro: corda até {drawn * 100:0}%, a {slack * 100:0.0} cm dos dedos em {frames} quadros; andou e voltou a atirar";
        }

        private IEnumerator Wield(string weapon)
        {
            string[] want = weapon.ToLowerInvariant().Split('+'); string arm = want.Length > 1 ? want[1] : null;
            ItemInfo Worn(Rules.ItemPlace place) => _game.Bag.Items.FirstOrDefault(i => i.Worn && i.Place == (byte)place);
            _game.SetTarget(null);
            yield return Press(Key.B);
            yield return Until(() => _entry.Root.Q("bolsa").style.display == DisplayStyle.Flex, "abrir a bolsa", 3);
            if (Worn(Rules.ItemPlace.Weapon).Id != want[0]) { yield return Click("usar-" + want[0]); yield return Until(() => Worn(Rules.ItemPlace.Weapon).Id == want[0], "vestir " + want[0], 4); }
            yield return new WaitForSeconds(0.2f);
            if (arm != null && Worn(Rules.ItemPlace.Arm).Id != arm) yield return Click("usar-" + arm);
            else if (arm == null && Worn(Rules.ItemPlace.Arm).Id != null) yield return Click("tirar-" + Worn(Rules.ItemPlace.Arm).Id);
            yield return Until(() => _game.Own.Weapon == weapon, "mostrar " + weapon + "; ficou em " + _game.Own.Weapon, 4);
            yield return Shot("10f_bolsa_" + weapon.Replace('+', '_'));
            yield return Press(Key.Escape); yield return null;
            if (_entry.Root.Q("bolsa").style.display != DisplayStyle.None || _game.MenuOpen) Fail("Esc não fechou só a bolsa");
        }

        /// <summary>G: a próxima arma, depois que o servidor confirma.</summary>
        private IEnumerator Swap()
        {
            string held = _game.Own.Weapon;
            yield return Press(Key.G);
            yield return Until(() => _game.Own.Weapon != held, "G trocar a arma; ficou em " + held, 4);
        }

        /// <summary>Atira até a última flecha: o arco vira porrete, a habilidade recusa, e o mestre completa a aljava. Pede um mundo de poucas flechas.</summary>
        private IEnumerator EmptyQuiver()
        {
            int full = _game.Bag.Items.Where(i => i.Place == (byte)Rules.ItemPlace.Arrow).Select(i => i.Quantity).Sum(), left = _game.Quiver, start = _game.ArrowsLoosed; float began = Time.realtimeSinceStartup; EntityView foe = null;
            if (full > 60) { Fail($"há {full} flechas: a prova pede um mundo com poucas"); yield break; }
            yield return Shot("10g_poucas_flechas");
            while (_failure == null && _game.Quiver > 0)
            {
                if (Time.realtimeSinceStartup - began > 60) Fail($"ainda há {_game.Quiver} flechas depois de 60 s");
                if (foe == null || !foe.Alive) { foe = Nearest("javali"); if (foe != null) _game.SetTarget(foe); }
                yield return null;
            }
            yield return Until(() => _game.Own.Weapon == "ArcoSemFlechas" && _game.Sheet.AttackRange < 2, "o arco sem flechas", 4);
            if (_failure == null && Mathf.Abs(_game.ArrowsLoosed - start - left) > 1) Fail($"gastou {left} flechas e mostrou {_game.ArrowsLoosed - start}");
            yield return Beside("arco sem flechas");
            string said = null; void Listen(string text) => said = text;
            foe = Nearest("javali"); _game.Warned += Listen; yield return Aim(Key.Digit1, () => foe); yield return new WaitForSeconds(0.2f); _game.Warned -= Listen;
            if (_failure == null && (said == null || !said.Contains("flechas"))) Fail("a habilidade não disse que faltam flechas: " + said);
            _game.SetTarget(null);
            yield return Walk(new Vector3(31.5f, 0, 20.5f), "voltar ao mestre");
            yield return MouseClick(Camera.main.WorldToScreenPoint(Nearest("mestre_do_patio").Center));
            yield return Until(() => _entry.Root.Q("mestre").style.display == DisplayStyle.Flex, "conversa com o mestre");
            yield return Shot("10h_pedir_flechas");
            yield return Click("pedir-flechas");
            yield return Until(() => _game.Quiver > 0 && _game.Own.Weapon == "Arco" && _game.Sheet.AttackRange > 7, "receber flechas", 4);
            _dagger += $"\nflechas: gastou as {left}, bateu com o arco e recebeu {_game.Quiver}";
        }

        /// <summary>Com a adaga ou o martelo, a pessoa corre até encostar e o golpe não solta seta. A magia do Mago sai da palma.</summary>
        private IEnumerator Beside(string weapon)
        {
            int blows = 0, loosed = _game.Darts, shot = _game.ArrowsLoosed; float farthest = 0; EntityView foe = null;
            Action<Hit> seen = h => { if (h.From == _game.OwnId && !h.Heal && foe != null && h.To == foe.Info.Id) { blows++; farthest = Mathf.Max(farthest, (foe.transform.position - _game.Own.transform.position).magnitude - foe.Radius); } };
            _game.Struck += seen; float began = Time.realtimeSinceStartup;
            while (_failure == null && blows < 4)
            {
                if (Time.realtimeSinceStartup - began > 30) Fail($"só {blows} golpes de {weapon} em 30 s");
                if (foe == null || !foe.Alive) { foe = Nearest("javali"); if (foe != null) _game.SetTarget(foe); }
                yield return null;
            }
            yield return Shot("10d_" + weapon.Replace(' ', '_'));
            _game.Struck -= seen;
            if (_failure == null && farthest > 1.7f) Fail($"bateu com {weapon} a {farthest:0.00} m da beirada do bicho");
            if (_failure == null && _game.Darts != loosed) Fail($"{_game.Darts - loosed} setas saíram do golpe de {weapon}");
            if (_failure == null && _game.ArrowsLoosed != shot) Fail($"{_game.ArrowsLoosed - shot} flechas saíram do golpe de {weapon}");
            began = Time.realtimeSinceStartup;
            while (_failure == null && weapon == "adaga" && _game.Darts == loosed)
            {
                if (Time.realtimeSinceStartup - began > 20) Fail("a magia não saiu da palma");
                if (foe == null || !foe.Alive) { foe = Nearest("javali"); if (foe != null) _game.SetTarget(foe); yield return null; continue; }
                int i = _game.Sheet.Skills.FindIndex(s => (Rules.SkillTarget)s.Target == Rules.SkillTarget.Enemy && s.Cast > 0 && _game.Cooldown(s.Id).Seconds <= 0 && _game.Resource >= s.Cost);
                if (i >= 0 && _game.OwnCast == null) yield return Aim(Key.Digit1 + i, () => foe);
                yield return new WaitForSeconds(0.2f);
            }
            _dagger += $"\n{weapon}: {blows} golpes, o mais longe a {farthest:0.00} m da beirada";
        }
        private string _dagger = "";
        private int _healed;

        /// <summary>Aperta a tecla e, se a habilidade pedir, clica no alvo.</summary>
        private IEnumerator Aim(Key key, Func<EntityView> target)
        {
            yield return Press(key);
            for (int n = 0; n < 5 && _game.Aiming != null && target() != null; n++) yield return MouseClick(Camera.main.WorldToScreenPoint(target().Center));
        }

        /// <summary>Anda e espera chegar. O pedido só vira movimento no quadro seguinte.</summary>
        private IEnumerator Walk(Vector3 to, string what)
        {
            _game.WalkTo(to, false);
            yield return null; yield return null;
            yield return Until(() => !_game.Predictor.IsMoving, what);
        }

        private IEnumerator TypeAndSend(string text)
        {
            yield return Press(Key.Enter);
            yield return new WaitForSeconds(0.2f);
            Fill("conversa", text);
            yield return null;
            yield return Press(Key.Enter);
        }

        /// <summary>Gira arrastando com o botão direito, como uma pessoa faria.</summary>
        private IEnumerator TurnTo(float yaw)
        {
            var mouse = Mouse.current; Vector2 at = new Vector2(UnityEngine.Screen.width / 2f, UnityEngine.Screen.height * 0.6f);
            for (int n = 0; n < 200 && Mathf.Abs(Mathf.DeltaAngle(_view.Yaw, yaw)) > 0.5f; n++)
            {
                float step = Mathf.Clamp(Mathf.DeltaAngle(_view.Yaw, yaw) * 1.2f, -80, 80); // o giro aparece um quadro depois at.x += Mathf.Sign(step);
                InputSystem.QueueStateEvent(mouse, new MouseState { position = at, delta = new Vector2(step, 0) }.WithButton(MouseButton.Right));
                yield return null;
            }
            InputSystem.QueueStateEvent(mouse, new MouseState { position = at }); yield return null; yield return null;
            if (Mathf.Abs(Mathf.DeltaAngle(_view.Yaw, yaw)) > 1) Fail($"a câmera parou em {_view.Yaw:0}, e não em {yaw:0}");
        }

        private IEnumerator Mechanics()
        {
            int aimed = 0, hidden = 0, disturbed = 0; float worst = 0; var kinds = new System.Collections.Generic.HashSet<string>();
            // Rosto e paredes primeiro: perto dos bichos ele apanha, e a dor toma o lugar da expressão.
            yield return LookClose("7_rosto");

            yield return Wield("Faca+Vembrassa"); yield return Wield("Espada+Vembrassa");

            // Parede do prédio a oeste: de frente, para; na diagonal, desliza; nunca entra nem dá a volta.
            yield return Walk(new Vector3(16.5f, 0, 24.5f), "chegar à parede");
            yield return TurnTo(270);
            Keys(Key.W); yield return new WaitForSeconds(1.3f); Keys(); yield return new WaitForSeconds(0.3f);
            Vector3 stop = _game.Own.transform.position;
            if (Mathf.Abs(stop.x - 15.3f) > 0.1f || Mathf.Abs(stop.z - 24.5f) > 0.15f) Fail($"de frente para a parede, parou em {stop}");
            yield return Shot("7_parede");
            yield return TurnTo(230);
            Keys(Key.W); yield return new WaitForSeconds(0.7f); Keys(); yield return new WaitForSeconds(0.3f);
            Vector3 slid = _game.Own.transform.position;
            if (stop.z - slid.z < 0.8f) Fail($"na diagonal não deslizou: de {stop} a {slid}");
            // Com uma parede às costas da câmera, ela tem de parar antes.
            yield return LookClose("8_rosto_parede");

            foreach (float yaw in new[] { 45f, 135f, 225f, 315f })
            {
                yield return Walk(new Vector3(21.5f, 0, 22.5f), "chegar ao campo aberto");
                yield return TurnTo(yaw);
                foreach (var (key, side) in new[] { (Key.W, 0f), (Key.D, 90f), (Key.S, 180f), (Key.A, 270f) })
                {
                    Vector3 from = _game.Own.transform.position;
                    Keys(key); yield return new WaitForSeconds(0.45f);
                    // O corpo tem de estar virado para onde anda.
                    float facing = _game.Own.transform.GetChild(0).eulerAngles.y;
                    Keys(); yield return new WaitForSeconds(0.25f);
                    Vector3 went = _game.Own.transform.position - from;
                    float off = Mathf.Max(Mathf.Abs(Mathf.DeltaAngle(Mathf.Atan2(went.x, went.z) * Mathf.Rad2Deg, yaw + side)), Mathf.Abs(Mathf.DeltaAngle(facing, yaw + side)));
                    worst = Mathf.Max(worst, off);
                    if (went.magnitude < 1 || off > 8) Fail($"câmera em {yaw:0}, tecla {key}: andou {went.magnitude:0.0} m, {off:0} graus fora");
                }
                // Cursor no meio de cada bicho à vista: tem de escolher aquele, ou um que esteja na frente dele.
                foreach (var spot in new[] { new Vector3(17.5f, 0, 21.5f), new Vector3(36.5f, 0, 22.5f) })
                {
                    if (_failure != null) yield break;
                    yield return Walk(spot, "chegar perto dos bichos");
                    yield return new WaitForSeconds(0.3f);
                    foreach (var e in _game.Entities.Values.Where(x => x.Info.Monster && x.Alive && (x.transform.position - _game.Own.transform.position).magnitude < 18).ToList())
                    {
                        if (e == null) continue;
                        Vector3 at = Camera.main.WorldToScreenPoint(e.Center);
                        if (at.x < 20 || at.x > UnityEngine.Screen.width - 20 || at.y < 50 || at.y > UnityEngine.Screen.height - 20 || _game.IsPointerOverUi(at)) continue;
                        InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = at }); yield return null; yield return null;
                        if (e == null) continue;
                        // O mouse de verdade, mexido por alguém, tira o cursor do lugar: esse caso não prova nada.
                        if (((Vector2)at - Mouse.current.position.ReadValue()).magnitude > 1) { disturbed++; continue; }
                        var ray = Camera.main.ScreenPointToRay(Mouse.current.position.ReadValue());
                        e.Touches(ray, 0, out float depth, out _);
                        if (MapView.WallAhead(_game.Map, ray) < depth) { hidden++; if (_game.Hovered == e) Fail("escolheu um bicho escondido pela parede"); continue; }
                        if (_game.Hovered != e && (_game.Hovered == null || !_game.Hovered.Touches(ray, 0, out float front, out _) || front > depth)) Fail($"câmera em {yaw:0}: o cursor em {e.Label} achou {(_game.Hovered == null ? "ninguém" : _game.Hovered.Label)}, na tela em {at}, sobre a interface: {_game.IsPointerOverUi(at)}, menu: {_game.MenuOpen}, vida: {_game.Health}");
                        if (_failure != null) yield break;
                        aimed++; kinds.Add(e.Info.Kind);
                    }
                }
                yield return Shot($"6_camera_{yaw:0}");
            }
            if (aimed < 12) Fail($"só {aimed} bichos conferidos");
            _details = $"direção: pior desvio {worst:0.0} graus em 16 combinações\nclique: {aimed} bichos certos ({string.Join(", ", kinds)}), {hidden} atrás de parede{(disturbed > 0 ? $", {disturbed} perdidos porque alguém mexeu no mouse" : "")}\nparede: parou em {stop}, deslizou até {slid}\ncorreções {_game.Predictor.Corrections}, maior {_game.Predictor.LargestError * 100:0} cm";
        }

        /// <summary>Ctrl + roda desce até o rosto; andar devolve a altura normal.</summary>
        private IEnumerator LookClose(string shot)
        {
            float usual = _view.Pitch;
            yield return TurnTo(_game.Own.transform.GetChild(0).eulerAngles.y + 205);
            Vector2 at = new Vector2(UnityEngine.Screen.width / 2f, UnityEngine.Screen.height * 0.6f);
            Keys(Key.LeftCtrl); yield return null;
            for (int i = 0; i < 4; i++) { InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = at, scroll = new Vector2(0, 120) }); yield return null; InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = at }); yield return null; }
            Keys(); yield return new WaitForSeconds(1);
            if (_view.Pitch > 12) Fail($"Ctrl + roda deixou a câmera em {_view.Pitch:0} graus");
            yield return Shot(shot);
            for (int i = 1; shot == "7_rosto" && i < PersonArt.Moods.Length; i++)
            {
                yield return Press(Key.E); yield return null;
                if (_game.Own.Posed != (Face)i) Fail($"E mostrou a expressão {_game.Own.Posed}, e não {(Face)i}; vida {_game.Health}, caído: {_game.Fallen}");
                yield return new WaitForSeconds(0.25f);
                yield return Shot($"{shot}_{i:00}");
            }
            if (shot == "7_rosto") { yield return Press(Key.E); yield return null; if (_game.Own.Posed != null) Fail("a volta das expressões não terminou no neutro"); yield return Press(Key.E); }
            string held = _game.Own.Weapon;
            if (held != null) { yield return Swap(); yield return Shot(shot + "_arma"); }
            // Bocejo de quem está parado há muito tempo; andar o interrompe na hora.
            _game.Own.PassTime();
            yield return Until(() => _game.Own.PassingTime, "um gesto de quem está parado há muito tempo, depois de soltar o ar", 5);
            yield return new WaitForSeconds(1.3f);
            yield return Shot(shot + "_gesto");
            Keys(Key.W); yield return new WaitForSeconds(0.35f);
            if (_game.Own.Posed != null) Fail("andou sem largar a expressão escolhida");
            if (_game.Own.PassingTime) Fail("andou sem largar o gesto de quem está parado");
            yield return Shot(shot + "_voltando"); yield return new WaitForSeconds(0.45f); Keys(); yield return new WaitForSeconds(0.3f);
            if (Mathf.Abs(_view.Pitch - usual) > 1) Fail($"depois de andar, a câmera ficou em {_view.Pitch:0} graus, e não em {usual:0}");
        }

        private bool Hears => _chat.Lines.Any(l => l.Contains("Estou aqui"));

        private IEnumerator MuteAndBack()
        {
            yield return Until(() => Hears, "ouvir quem espera");
            if (_failure != null) yield break;
            string other = _chat.Lines.Last(l => l.Contains("Estou aqui")).Split(':')[0];
            Vector3 still = _game.Own.transform.position;
            // Mensagem privada escrita com o comando, e a resposta. Tab passa pelos canais.
            yield return new WaitForSeconds(1);
            yield return Press(Key.Enter);
            yield return new WaitForSeconds(0.2f);
            Fill("conversa", $"/p {other} ");
            yield return null;
            var channel = _entry.Root.Q<Label>("canal");
            if (channel.text != "Para " + other) Fail("o canal ficou " + channel.text);
            yield return Press(Key.Tab);
            if (channel.text != "Perto" || !_game.Typing) Fail("Tab levou o canal a " + channel.text);
            yield return Press(Key.Tab);
            Fill("conversa", "segredo");
            yield return Shot("7_privada");
            yield return Press(Key.Enter);
            yield return Until(() => _chat.Lines.Contains($"Para {other}: segredo") && _chat.Lines.Contains($"De {other}: recebi"), "a mensagem privada ir e voltar");
            yield return Shot("7_resposta");
            yield return ClickOn(() => _entry.Root.Query<Label>(className: "outra-pessoa").Last(), "nome na conversa", () => _entry.Root.Q("pessoa").resolvedStyle.display == DisplayStyle.Flex);
            yield return Shot("7_pessoa");
            yield return Click("silenciar");
            yield return Until(() => _game.Muted.Contains(other), "silenciar");
            yield return new WaitForSeconds(4);
            if (Hears) Fail("ainda ouve quem silenciou");
            if ((_game.Own.transform.position - still).magnitude > 0.05f) Fail("clicar na interface fez o personagem andar");
            yield return Press(Key.Escape);
            yield return Click("ver-silenciados");
            yield return Shot("8_silenciados");
            yield return Click("ouvir-" + other);
            yield return Until(() => _game.Muted.Count == 0 && Hears, "voltar a ouvir");
            yield return Press(Key.Escape);
            yield return new WaitForSeconds(0.2f);
        }

        private string _details = "";

        private static bool IsIl2Cpp =>
#if ENABLE_IL2CPP
            true;
#else
            false;
#endif

        private void Fail(string why) => _failure ??= why;

        private IEnumerator Until(Func<bool> done, string what, float seconds = 12)
        {
            float limit = Time.realtimeSinceStartup + seconds;
            while (_failure == null && !done())
            {
                if (Time.realtimeSinceStartup > limit) Fail($"esperou demais: {what}. Tela: {_entry.Screen}. Aviso: {_entry.Notice}");
                yield return null;
            }
        }

        private void Fill(string field, string text) => _entry.Root.Q<TextField>(field).value = text;

        /// <summary>Clique de mouse no meio do botão, pelo mesmo caminho do mouse de verdade.</summary>
        private IEnumerator Click(string button)
        {
            if (_failure != null) yield break;
            bool hit = false;
            void Seen() => hit = true;
            var target = _entry.Root.Q<Button>(button);
            if (target == null) { Fail("não existe o botão " + button); yield break; }
            target.clicked += Seen;
            if (_sharesScreen || Application.isFocused) yield return ClickOn(() => target, "botão " + button, () => hit);
            else
            {
                // A interface não recebe o mouse numa janela que está atrás de outra, e a prova não deve tomar a frente de quem usa o computador.
                yield return null; yield return null;
                if (target.worldBound.width < 1 || !target.enabledInHierarchy) Fail("fora da tela: botão " + button);
                using (var e = NavigationSubmitEvent.GetPooled()) { e.target = target; target.SendEvent(e); }
                for (int n = 0; n < 20 && !hit; n++) yield return null;
                if (!hit) Fail("o botão não respondeu: " + button);
                _behind++;
            }
            target.clicked -= Seen;
        }

        private IEnumerator ClickOn(Func<VisualElement> find, string what, Func<bool> worked)
        {
            if (_failure != null) yield break;
            // Com dois jogos abertos, a interface só recebe cliques na janela da frente: o roteiro da prova troca a janela.
            if (_sharesScreen && !Application.isFocused)
            {
                File.WriteAllText(Path.Combine(_folder, "foco.txt"), System.Diagnostics.Process.GetCurrentProcess().Id.ToString());
                yield return Until(() => Application.isFocused, "a janela vir para a frente");
            }
            yield return null; yield return null; // espera a tela se arrumar
            var e = find();
            if (e == null || float.IsNaN(e.worldBound.width) || e.worldBound.width < 1) { Fail("fora da tela: " + what); yield break; }
            float k = UnityEngine.Screen.height / _entry.Root.panel.visualTree.worldBound.height;
            Vector2 p = e.worldBound.center * k;
            bool front = Application.isFocused;
            yield return MouseClick(new Vector2(p.x, UnityEngine.Screen.height - p.y));
            for (int n = 0; n < 20 && !worked(); n++) yield return null;
            if (!worked()) Fail($"o clique do mouse não chegou: {what} (janela na frente: {(front ? "sim" : "não")} antes, {(Application.isFocused ? "sim" : "não")} depois)");
        }

        private static IEnumerator MouseClick(Vector2 at, MouseButton button = MouseButton.Left)
        {
            var mouse = Mouse.current ?? InputSystem.AddDevice<Mouse>();
            InputSystem.QueueStateEvent(mouse, new MouseState { position = at }); yield return null; yield return null;
            InputSystem.QueueStateEvent(mouse, new MouseState { position = at }.WithButton(button)); yield return null; yield return null;
            InputSystem.QueueStateEvent(mouse, new MouseState { position = at }); yield return null;
        }

        private static void Keys(params Key[] down) => InputSystem.QueueStateEvent(Keyboard.current ?? InputSystem.AddDevice<Keyboard>(), new KeyboardState(down));
        private static IEnumerator Press(Key key) { Keys(key); yield return null; yield return null; Keys(); yield return null; }

        private IEnumerator Shot(string name)
        {
            if (_failure != null) yield break;
            yield return null; yield return null;
            yield return new WaitForEndOfFrame();
            Save(name);
        }

        private void Save(string name)
        {
            var image = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(_folder, name + ".png"), image.EncodeToPNG());
            Destroy(image);
        }

        private void Finish()
        {
            File.WriteAllText(Path.Combine(_folder, "resultado.txt"), _failure == null ? $"CERTO\n{_details}\n" + (_behind > 0 ? $"janela atrás de outra: {_behind} botões acionados sem o mouse\n" : "") : $"FALHOU\n{_failure}\n");
            Application.Quit(_failure == null ? 0 : 1);
        }
    }
}
