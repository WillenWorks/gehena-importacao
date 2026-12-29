using System;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Security;
using System.Net.Sockets;
using System.Security.Authentication;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Content;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.World;

const string Help = """
    Gehena.World: servidor do mundo

      validar                confere os arquivos de content/ e termina
      migrar                 cria ou atualiza o banco (GEHENA_DB, como dono) e termina. Com GEHENA_API_SENHA e
                             GEHENA_MUNDO_SENHA, cria também os usuários gehena_api_login e gehena_world_login
      convidar N [--nota T]  cria N convites (GEHENA_DB, como dono) e os mostra uma única vez
      saude                  confere se o servidor desta máquina responde
      rodar --dev            servidor neste computador, sem banco, com bilhete "dev:Nome"
      rodar --dev --banco    servidor neste computador, com contas de verdade (GEHENA_DB)
      rodar                  servidor completo; exige as variáveis abaixo

      --porta N              padrão 7777
      --experiencia N        multiplica a experiência; só com --dev
      --conteudo PASTA       padrão: procura content/ a partir daqui
      --segundos N           encerra sozinho (testes)

      GEHENA_DB              conexão do Postgres
      GEHENA_CERT_PASTA      onde fica o certificado do mundo, criado na primeira vez. Só o mundo pode ler
      GEHENA_IMPRESSAO       arquivo onde escrever a impressão do certificado, para a API
    """;

Console.OutputEncoding = new System.Text.UTF8Encoding(false);

string? Option(string name) => Setup.Option(args, name);

try
{
    switch (args.FirstOrDefault())
    {
        case "validar":
        {
            var c = GameContent.Load(Setup.ContentFolder(args));
            Console.WriteLine($"Conteúdo certo: {c.Maps.Count} mapa(s), {c.Classes.Count} classes, {c.Classes.Values.Sum(k => k.Skills.Count)} habilidades, {c.Monsters.Count} monstro(s).");
            return 0;
        }
        case "migrar":
        {
            var applied = await Migrator.RunAsync(Setup.Required("GEHENA_DB"));
            Console.WriteLine(applied.Count == 0 ? "Banco já estava em dia." : "Aplicadas: " + string.Join(", ", applied));
            foreach (var (role, variable) in new[] { ("gehena_api", "GEHENA_API_SENHA"), ("gehena_world", "GEHENA_MUNDO_SENHA") })
                if (Setup.Optional(variable) is { } password) await Maintenance.EnsureLoginAsync(Setup.Required("GEHENA_DB"), role, password);
            return 0;
        }
        case "convidar":
        {
            if (args.Length < 2 || !int.TryParse(args[1], out int count) || count is < 1 or > 100) { Console.Error.WriteLine("Diga quantos convites, de 1 a 100."); return 2; }
            foreach (string code in await Maintenance.CreateInvitesAsync(Setup.Required("GEHENA_DB"), count, Option("--nota") ?? "")) Console.WriteLine(code);
            return 0;
        }
        case "saude":
        {
            using var tcp = new TcpClient();
            using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(4));
            await tcp.ConnectAsync(IPAddress.Loopback, int.Parse(Option("--porta") ?? ProtocolInfo.DefaultPort.ToString()), limit.Token);
            // Só quer saber se responde; não manda nada que precise de confiança.
            await using var tls = new SslStream(tcp.GetStream());
            await tls.AuthenticateAsClientAsync(new SslClientAuthenticationOptions { TargetHost = "localhost", RemoteCertificateValidationCallback = (_, _, _, _) => true }, limit.Token);
            return 0;
        }
        case "rodar": break;
        default: Console.WriteLine(Help); return args.Length == 0 ? 0 : 2;
    }

    string folder = Setup.ContentFolder(args);
    var content = GameContent.Load(folder);
    bool dev = args.Contains("--dev");
    int port = int.Parse(Option("--porta") ?? ProtocolInfo.DefaultPort.ToString());

    WorldOptions options;
    IWorldStore store;
    if (dev)
    {
        // Certificado sem autoridade e, sem banco, bilhete sem senha: então só este computador alcança.
        var cert = OwnCertificate.LoadOrCreate(Setup.LocalFolder(folder));
        options = new WorldOptions(new IPEndPoint(IPAddress.Loopback, port), cert) { MaxPerAddress = 400, XpRate = float.Parse(Option("--experiencia") ?? "1", System.Globalization.CultureInfo.InvariantCulture) };
        store = args.Contains("--banco") ? new PostgresWorldStore(Setup.Required("GEHENA_DB")) : new DevStore();
    }
    else
    {
        var cert = OwnCertificate.LoadOrCreate(Setup.Required("GEHENA_CERT_PASTA"), "mundo");
        await File.WriteAllTextAsync(Setup.Required("GEHENA_IMPRESSAO"), OwnCertificate.Fingerprint(cert));
        options = new WorldOptions(new IPEndPoint(IPAddress.Any, port), cert);
        store = new PostgresWorldStore(Setup.Required("GEHENA_DB"));
    }

    await using var server = new WorldServer(options, store, content);
    using var stop = new CancellationTokenSource();
    if (Option("--segundos") is { } s) stop.CancelAfter(TimeSpan.FromSeconds(int.Parse(s)));
    Console.CancelKeyPress += (_, e) => { e.Cancel = true; stop.Cancel(); };
    // É o sinal que o Docker manda ao parar o contêiner.
    using var term = PosixSignalRegistration.Create(PosixSignal.SIGTERM, c => { c.Cancel = true; stop.Cancel(); });

    server.Start();
    Console.WriteLine($"Mundo aberto em {server.Address}{(dev ? " (desenvolvimento)" : "")}. Ctrl+C encerra.");
    try
    {
        while (true)
        {
            await Task.Delay(TimeSpan.FromSeconds(10), stop.Token);
            foreach (var m in server.Maps.Values) Console.WriteLine($"{m.MapId}: {m.PlayerCount} jogadores, {m.MonstersAlive} monstros; {m.Stats}");
        }
    }
    catch (OperationCanceledException) { }
    foreach (var m in server.Maps.Values) Console.WriteLine($"FINAL {m.MapId}: {m.Stats}");
    bool saved = await server.StopAsync();
    if (store is IAsyncDisposable d) await d.DisposeAsync();
    Console.WriteLine(saved ? "Mundo encerrado, todos salvos." : "Mundo encerrado, mas houve falha ao salvar. Veja o erro acima.");
    return saved ? 0 : 1;
}
catch (Npgsql.NpgsqlException e)
{
    Console.Error.WriteLine($"Não consegui usar o banco: {(e as Npgsql.PostgresException)?.MessageText ?? e.Message}");
    return 1;
}
catch (Exception e) when (e is SocketException or AuthenticationException or OperationCanceledException or ContentException or InvalidOperationException or DirectoryNotFoundException or FileNotFoundException)
{
    Console.Error.WriteLine(e.Message);
    return 1;
}
