using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using System.Threading;
using System.Threading.RateLimiting;
using System.Threading.Tasks;
using Gehena.Content;
using Gehena.Hosting;
using Gehena.Persistence;
using Gehena.Protocol;
using Gehena.Rules;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.HttpOverrides;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.AspNetCore.Routing;
using Microsoft.AspNetCore.Server.Kestrel.Core;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;
using Npgsql;
using IPNetwork = System.Net.IPNetwork;
using BadHttpRequestException = Microsoft.AspNetCore.Http.BadHttpRequestException;

namespace Gehena.Api;

/// <param name="FingerprintFile">Onde o mundo escreve a impressão do certificado dele. Lido a cada bilhete.</param>
public sealed record WorldAddress(string Host, int Port, string FingerprintFile);

public sealed record ApiOptions(IPEndPoint Listen, WorldAddress World)
{
    /// <summary>Só cria conta quem tem convite.</summary>
    public bool InviteOnly { get; init; }
    /// <summary>Com certificado, a própria API fala HTTPS. Sem ele, só responde a um proxy da lista abaixo.</summary>
    public X509Certificate2? Certificate { get; init; }
    public IReadOnlyList<IPNetwork> TrustedProxies { get; init; } = Array.Empty<IPNetwork>();
    /// <summary>Pedidos por minuto de cada endereço.</summary>
    public int RequestsPerMinute { get; init; } = 120;
    public int LoginsPerMinute { get; init; } = 20;
    public int NewAccountsPerHour { get; init; } = 10;
    public TimeProvider Clock { get; init; } = TimeProvider.System;
}

/// <summary>Contas, personagens e bilhetes de entrada. Não sabe nada do que acontece dentro do mundo.</summary>
public static class ApiServer
{
    private static readonly TimeSpan SessionLife = TimeSpan.FromHours(12), TicketLife = TimeSpan.FromSeconds(30);
    private const string AccountKey = "account", LoginPolicy = "entrar", RegisterPolicy = "criar-conta";

    public static WebApplication Build(ApiOptions options, PostgresAccountStore store, GameContent content)
    {
        if (options.Certificate is null && options.TrustedProxies.Count == 0)
            throw new InvalidOperationException("Sem certificado e sem proxy, as senhas passariam abertas pela rede.");

        var builder = WebApplication.CreateSlimBuilder();
        builder.Logging.SetMinimumLevel(LogLevel.Warning);
        builder.WebHost.ConfigureKestrel(k =>
        {
            k.AddServerHeader = false;
            k.Limits.MaxRequestBodySize = 8 * 1024;
            k.Limits.MaxConcurrentConnections = 500;
            k.Limits.RequestHeadersTimeout = TimeSpan.FromSeconds(10);
            k.Listen(options.Listen, l => { if (options.Certificate != null) l.UseHttps(options.Certificate); });
        });
        builder.Services.ConfigureHttpJsonOptions(j => j.SerializerOptions.IncludeFields = true);
        builder.Services.Configure<RouteHandlerOptions>(r => r.ThrowOnBadRequest = true);
        builder.Services.AddRateLimiter(r =>
        {
            r.GlobalLimiter = PartitionedRateLimiter.Create<HttpContext, string>(c => PerAddress(c, options.RequestsPerMinute, 1));
            r.AddPolicy(LoginPolicy, c => PerAddress(c, options.LoginsPerMinute, 1));
            r.AddPolicy(RegisterPolicy, c => PerAddress(c, options.NewAccountsPerHour, 60));
            r.OnRejected = async (c, _) => await TooMany().ExecuteAsync(c.HttpContext);
        });

        var app = builder.Build();
        if (options.TrustedProxies.Count > 0)
        {
            // Só acredita no endereço informado por quem está na lista; de outro modo, qualquer um inventaria o seu.
            var forwarded = new ForwardedHeadersOptions { ForwardedHeaders = ForwardedHeaders.XForwardedFor, ForwardLimit = 1 };
            forwarded.KnownProxies.Clear(); forwarded.KnownIPNetworks.Clear();
            foreach (var n in options.TrustedProxies) forwarded.KnownIPNetworks.Add(n);
            if (options.Certificate is null)
                app.Use(async (c, next) =>
                {
                    if (options.TrustedProxies.Any(n => Contains(n, c.Connection.RemoteIpAddress))) await next();
                    else await Fail(403, "proxy", "Acesso direto não permitido.").ExecuteAsync(c);
                });
            app.UseForwardedHeaders(forwarded);
        }
        app.Use(HandleErrors);
        app.UseRouting();
        app.UseRateLimiter();
        Map(app, options, store, content, new PasswordHasher(), new LoginLimiter(options.Clock));
        return app;
    }

    private static void Map(WebApplication app, ApiOptions options, PostgresAccountStore store, GameContent content, PasswordHasher passwords, LoginLimiter limiter)
    {
        TimeProvider clock = options.Clock;
        var v1 = app.MapGroup("/v1");

        v1.MapGet("/status", async (CancellationToken cancel) =>
        {
            await store.PingAsync(cancel);
            return Results.Ok(new ApiStatus { protocolVersion = ProtocolInfo.Version, inviteRequired = options.InviteOnly });
        });

        v1.MapPost("/accounts", async (RegisterRequest q, CancellationToken cancel) =>
        {
            string email = AccountRules.NormalizeEmail(q.email);
            if ((AccountRules.EmailProblem(email) ?? AccountRules.PasswordProblem(q.password, email)) is { } problem) return Fail(400, "dados", problem);
            DateTime today = clock.GetUtcNow().UtcDateTime;
            if (!DateTime.TryParseExact(q.birthDate, "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out var birth)
                || birth > today || birth.Year < 1900) return Fail(400, "dados", "Confira a data de nascimento.");
            int age = AccountRules.AgeOn(birth, today);
            if (age < AccountRules.MinimumAge) return Fail(403, "idade", $"Por enquanto, os testes são só para maiores de {AccountRules.MinimumAge} anos.");

            string? invite = options.InviteOnly ? q.invite ?? "" : null;
            var refused = Fail(403, "convite", "Este convite não vale. Confira o código com quem convidou você.");
            // Antes da senha, que custa caro ao processador, e antes do e-mail, para não revelar a estranhos quem tem conta.
            if (invite != null && (invite.Length > 40 || !await store.IsInviteOpenAsync(invite, cancel))) return refused;
            string hash = await passwords.HashAsync(q.password, cancel);
            var (result, id) = await store.CreateAccountAsync(email, hash, AccountRules.AgeBand(age), invite, cancel);
            if (result == CreateAccountResult.InvalidInvite) return refused;
            if (result == CreateAccountResult.EmailTaken)
                return Fail(409, "email", "Não foi possível criar a conta com este e-mail. Se ele já é seu, use Entrar.");
            return Results.Json(new SessionResponse { token = await store.OpenSessionAsync(id, SessionLife, cancel) }, statusCode: 201);
        }).RequireRateLimiting(RegisterPolicy);

        v1.MapPost("/sessions", async (LoginRequest q, HttpContext http, CancellationToken cancel) =>
        {
            string email = AccountRules.NormalizeEmail(q.email), address = AddressKey(http.Connection.RemoteIpAddress);
            // Uma resposta só para e-mail ou senha errados: não revela quais contas existem.
            var wrong = Fail(401, "entrada", "E-mail ou senha não conferem.");
            if (AccountRules.EmailProblem(email) != null || q.password is not { Length: > 0 and <= AccountRules.MaxPassword }) return wrong;
            if (!limiter.TryStart(email, address)) return TooMany();
            var account = await store.FindAccountAsync(email, cancel);
            if (!await passwords.VerifyAsync(q.password, account?.PasswordHash, cancel)) return wrong;
            limiter.Succeeded(email, address);
            // Só depois da senha certa, para não contar a estranhos que a conta está bloqueada.
            if (account!.Status != "active") return Fail(403, "bloqueada", "Esta conta está bloqueada.");
            if (PasswordHasher.NeedsUpgrade(account.PasswordHash))
                await store.UpdatePasswordHashAsync(account.Id, await passwords.HashAsync(q.password, cancel), cancel);
            return Results.Ok(new SessionResponse { token = await store.OpenSessionAsync(account.Id, SessionLife, cancel) });
        }).RequireRateLimiting(LoginPolicy);

        var mine = v1.MapGroup("").AddEndpointFilter(async (c, next) =>
        {
            if (Token(c.HttpContext) is not { } token || await store.FindSessionAsync(token, c.HttpContext.RequestAborted) is not { } id)
                return Fail(401, "sessao", "Sua sessão terminou. Entre de novo.");
            c.HttpContext.Items[AccountKey] = id;
            return await next(c);
        });

        mine.MapDelete("/sessions", async (HttpContext http, CancellationToken cancel) =>
        {
            await store.CloseSessionAsync(Token(http)!, cancel);
            return Results.NoContent();
        });

        mine.MapGet("/characters", async (HttpContext http, CancellationToken cancel) => Results.Ok(new CharacterList
        {
            characters = (await store.ListCharactersAsync(Account(http), cancel)).Select(c => new CharacterSummary
            {
                id = c.Id.ToString(), name = c.Name, level = c.Level, slot = c.Slot, look = c.Look.Pack(), kind = c.ClassId,
                className = content.Classes.TryGetValue(c.ClassId, out var k) ? k.Name : c.ClassId,
                mapName = content.Maps.TryGetValue(c.MapId, out var m) ? m.Name : c.MapId
            }).ToArray()
        }));

        mine.MapPost("/characters", async (NewCharacterRequest q, HttpContext http, CancellationToken cancel) =>
        {
            if (CharacterNames.Problem(q.name) is { } problem) return Fail(400, "nome", problem);
            var look = new Look(q.female, q.skin, q.eyes, q.hair, q.hairColor);
            if (!look.Valid) return Fail(400, "aparencia", "Essa aparência não existe. Seu jogo pode estar desatualizado.");
            string name = CharacterNames.Format(q.name);
            if (content.ReservedNames.Blocks(name)) return Fail(409, "nome", "Esse nome não está disponível.");
            var first = content.Classes[GameContent.FirstClass];
            var map = content.Maps[GameContent.FirstMap];
            var at = map.Spawns[RandomNumberGenerator.GetInt32(map.Spawns.Count)];
            var fit = Combat.Compute(first, 1, Attributes.Start, Gear.Bare);
            var made = new NewCharacter(name, CharacterNames.Key(name), first.Id, (int)MathF.Round(fit.MaxHealth), (int)MathF.Round(fit.MaxResource), map.Id, at.X, at.Z, look);
            return await store.CreateCharacterAsync(Account(http), made, AccountRules.CharactersPerAccount, cancel) switch
            {
                CreateCharacterResult.Created => Results.StatusCode(201),
                CreateCharacterResult.NameTaken => Fail(409, "nome", "Esse nome não está disponível."),
                _ => Fail(409, "limite", $"Cada conta tem até {AccountRules.CharactersPerAccount} personagens.")
            };
        });

        mine.MapPost("/characters/{id:guid}/delete", async (Guid id, NameRequest q, HttpContext http, CancellationToken cancel) =>
            await store.DeleteCharacterAsync(Account(http), id, CharacterNames.Key(q.name ?? ""), cancel)
                ? Results.NoContent() : Fail(409, "nome", "O nome digitado não é o deste personagem."));

        mine.MapPost("/characters/{id:guid}/ticket", async (Guid id, HttpContext http, CancellationToken cancel) =>
        {
            var world = options.World;
            if (!File.Exists(world.FingerprintFile)) return Fail(503, "mundo", "O mundo está fechado. Tente de novo em instantes.");
            string print = (await File.ReadAllTextAsync(world.FingerprintFile, cancel)).Trim();
            return await store.CreateTicketAsync(Account(http), id, TicketLife, cancel) is { } ticket
                ? Results.Ok(new TicketResponse { ticket = ticket, worldHost = world.Host, worldPort = world.Port, worldFingerprint = print })
                : Fail(404, "personagem", "Personagem não encontrado.");
        });

        app.MapFallback(() => Fail(404, "caminho", "Não existe."));
    }

    private static async Task HandleErrors(HttpContext http, RequestDelegate next)
    {
        // Respostas trazem códigos de sessão e bilhetes: nada disso pode ficar guardado no caminho.
        http.Response.Headers.CacheControl = "no-store";
        IResult answer;
        try { await next(http); return; }
        catch (BadHttpRequestException e) { answer = Fail(e.StatusCode, "pedido", "Pedido inválido."); }
        catch (OperationCanceledException) when (http.RequestAborted.IsCancellationRequested) { return; }
        catch (BusyException) { answer = Fail(503, "ocupado", "Muita gente entrando agora. Tente de novo em instantes."); }
        catch (Exception e) when (e is NpgsqlException or TimeoutException) { Log.Error("no banco", e); answer = Fail(503, "banco", "O servidor está indisponível. Tente de novo em instantes."); }
        catch (Exception e) { Log.Error($"em {http.Request.Method} {http.Request.Path}", e); answer = Fail(500, "erro", "Algo deu errado no servidor."); }
        if (!http.Response.HasStarted) await answer.ExecuteAsync(http);
    }

    private static IResult Fail(int status, string code, string message) => Results.Json(new ApiError { code = code, message = message }, statusCode: status);
    private static IResult TooMany() => Fail(429, "limite", "Tentativas demais. Espere alguns minutos.");

    private static Guid Account(HttpContext http) => (Guid)http.Items[AccountKey]!;

    private static string? Token(HttpContext http)
    {
        const string prefix = "Bearer ";
        string value = http.Request.Headers.Authorization.ToString();
        return value.StartsWith(prefix, StringComparison.Ordinal) && value.Length is > 7 and <= 200 ? value[prefix.Length..] : null;
    }

    private static RateLimitPartition<string> PerAddress(HttpContext http, int permits, int minutes) =>
        RateLimitPartition.GetFixedWindowLimiter(AddressKey(http.Connection.RemoteIpAddress),
            _ => new FixedWindowRateLimiterOptions { PermitLimit = permits, Window = TimeSpan.FromMinutes(minutes) });

    /// <summary>Em IPv6, uma casa recebe uma faixa inteira: conta a faixa (/64), e não cada endereço dela.</summary>
    internal static string AddressKey(IPAddress? address)
    {
        if (address is null) return "?";
        if (address.IsIPv4MappedToIPv6) address = address.MapToIPv4();
        return address.AddressFamily == AddressFamily.InterNetworkV6 ? Convert.ToHexString(address.GetAddressBytes(), 0, 8) : address.ToString();
    }

    private static bool Contains(IPNetwork network, IPAddress? address) =>
        address != null && network.Contains(address.IsIPv4MappedToIPv6 ? address.MapToIPv4() : address);
}
