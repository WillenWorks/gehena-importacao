using System;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Threading;
using Gehena.Api;
using Gehena.Content;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.Protocol;
using Microsoft.AspNetCore.Builder;
using Microsoft.Extensions.Hosting;

const string Help = """
    Gehena.Api: contas, personagens e bilhetes de entrada

      rodar --dev            HTTPS só neste computador, com o certificado de desenvolvimento
      rodar                  atrás de um proxy com HTTPS; exige as variáveis abaixo
      saude                  confere se a API desta máquina responde e alcança o banco

      --porta N              padrão 7780
      --conteudo PASTA       padrão: procura content/ a partir daqui
      --segundos N           encerra sozinho (testes)

      GEHENA_DB              conexão do Postgres
      GEHENA_PROXY           faixa de endereços do proxy, por exemplo 172.20.0.0/16. Mais de uma: separe por vírgula
      GEHENA_MUNDO           endereço público do mundo, por exemplo 203.0.113.5:7777. Em --dev, padrão 127.0.0.1:7777
      GEHENA_IMPRESSAO       arquivo com a impressão do certificado do mundo
      GEHENA_CONVITE         "nao" deixa qualquer pessoa criar conta. Em --dev, o padrão é não pedir
    """;

Console.OutputEncoding = new System.Text.UTF8Encoding(false);
if (args.FirstOrDefault() == "saude")
{
    using var http = new HttpClient { Timeout = TimeSpan.FromSeconds(4) };
    try { return (await http.GetAsync($"http://127.0.0.1:{Setup.Option(args, "--porta") ?? ApiInfo.DefaultPort.ToString()}/v1/status")).IsSuccessStatusCode ? 0 : 1; }
    catch (Exception e) when (e is HttpRequestException or OperationCanceledException) { Console.Error.WriteLine(e.Message); return 1; }
}
if (args.FirstOrDefault() != "rodar") { Console.WriteLine(Help); return args.Length == 0 ? 0 : 2; }

try
{
    string folder = Setup.ContentFolder(args);
    var content = GameContent.Load(folder);
    int port = int.Parse(Setup.Option(args, "--porta") ?? ApiInfo.DefaultPort.ToString());
    bool dev = args.Contains("--dev");
    string local = Setup.LocalFolder(folder);
    if (!TryHostAndPort(dev ? Setup.Optional("GEHENA_MUNDO") ?? $"127.0.0.1:{ProtocolInfo.DefaultPort}" : Setup.Required("GEHENA_MUNDO"), out string worldHost, out int worldPort))
        throw new FormatException("GEHENA_MUNDO deve ser endereço:porta.");
    var world = new WorldAddress(worldHost, worldPort, dev ? Path.Combine(local, "dev.sha256") : Setup.Required("GEHENA_IMPRESSAO"));
    var options = dev
        ? new ApiOptions(new IPEndPoint(IPAddress.Loopback, port), world) { Certificate = OwnCertificate.LoadOrCreate(local), InviteOnly = Setup.Optional("GEHENA_CONVITE") == "sim" }
        : new ApiOptions(new IPEndPoint(IPAddress.Any, port), world) { InviteOnly = Setup.Optional("GEHENA_CONVITE") != "nao", TrustedProxies = Setup.Required("GEHENA_PROXY").Split(',').Select(n => IPNetwork.Parse(n.Trim())).ToArray() };

    await using var store = new PostgresAccountStore(Setup.Required("GEHENA_DB"));
    await using var app = ApiServer.Build(options, store, content);
    using var stop = new CancellationTokenSource();
    if (Setup.Option(args, "--segundos") is { } s) stop.CancelAfter(TimeSpan.FromSeconds(int.Parse(s)));
    await app.StartAsync();
    Console.WriteLine($"Contas em {app.Urls.First()}{(dev ? " (desenvolvimento)" : "")}. Ctrl+C encerra.");
    await app.WaitForShutdownAsync(stop.Token);
    Console.WriteLine("API encerrada.");
    return 0;
}
catch (Exception e) when (e is ContentException or InvalidOperationException or IOException or FormatException)
{
    Console.Error.WriteLine(e.Message);
    return 1;
}

static bool TryHostAndPort(string text, out string host, out int port)
{
    int colon = text.LastIndexOf(':');
    host = colon > 0 ? text[..colon] : ""; port = 0;
    return colon > 0 && int.TryParse(text[(colon + 1)..], out port) && port is > 0 and < 65536;
}
