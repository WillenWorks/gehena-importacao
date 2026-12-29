using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Bots;
using Gehena.Protocol;
using Gehena.Rules;

Console.OutputEncoding = new System.Text.UTF8Encoding(false);
string Option(string name, string fallback) { int i = Array.IndexOf(args, name); return i >= 0 && i + 1 < args.Length ? args[i + 1] : fallback; }
if (args.Contains("--ajuda"))
{
    Console.WriteLine("Gehena.Bots [--quantos 100] [--segundos 30] [--servidor 127.0.0.1] [--porta 7777] [--impressao ARQUIVO]");
    return 0;
}
int count = int.Parse(Option("--quantos", "100")), seconds = int.Parse(Option("--segundos", "30"));
int port = int.Parse(Option("--porta", ProtocolInfo.DefaultPort.ToString()));
string host = Option("--servidor", "127.0.0.1"), print = Option("--impressao", Path.Combine(".local", "dev.sha256"));
string? fingerprint = File.Exists(print) ? File.ReadAllText(print) : null;

using var stop = new CancellationTokenSource();
var bots = new BotClient?[count];
int dropped = 0, failed = 0, hits = 0, skills = 0;
var started = Stopwatch.StartNew();
var running = Enumerable.Range(0, count).Select(async i =>
{
    var random = new Random(i);
    // Entram aos poucos, como numa abertura de servidor.
    await Task.Delay(i * 10);
    BotClient bot;
    try
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(15));
        bot = bots[i] = await BotClient.ConnectAsync(host, port, fingerprint, limit.Token);
        if (!await bot.EnterAsync($"dev:Robo{i:000}", limit.Token)) { Interlocked.Increment(ref failed); return; }
    }
    catch (Exception e) { Interlocked.Increment(ref failed); Console.WriteLine($"robô {i}: {e.Message}"); return; }

    // Escolhidos por quem lê a rede; quem envia só consulta.
    int prey = 0; bool fallen = false; EntityState preyAt = default;
    var walk = Task.Run(async () =>
    {
        try
        {
            for (int n = 0; ; n++)
            {
                if (Volatile.Read(ref fallen)) await bot.SendAsync(MessageType.Rise, new Rise(), stop.Token);
                // De oito em oito formam um grupo: o primeiro convida, os outros aceitam.
                if (i % 8 == 0 && n > 2 && (bot.Group?.Members.Count ?? 0) < 8) await bot.SendAsync(MessageType.Invite, new Invite { Name = $"Robo{i + 1 + n % 7:000}" }, stop.Token);
                if (bot.Invited != null && (bot.Group?.Members.Count ?? 0) == 0) await bot.SendAsync(MessageType.AnswerInvite, new AnswerInvite { Accepted = true }, stop.Token);
                int target = Volatile.Read(ref prey);
                if (bot.Sheet is { } sheet)
                {
                    if (sheet.Points > 0) await bot.SendAsync(MessageType.RaiseAttribute, new RaiseAttribute { Attribute = (byte)random.Next(6), Times = 1 }, stop.Token);
                    if (sheet.Choices.Count > 0)
                    {
                        // No nível 10, vai até o mestre e pede uma classe até ser atendido.
                        await bot.SendAsync(MessageType.MoveTo, new MoveTo { X = 31.5f, Z = 22.5f }, stop.Token);
                        await bot.SendAsync(MessageType.ChooseClass, new ChooseClass { Class = sheet.Choices[i % sheet.Choices.Count].Id }, stop.Token);
                        await Task.Delay(1000, stop.Token);
                        continue;
                    }
                    var skill = sheet.Skills[random.Next(sheet.Skills.Count)];
                    int at = (SkillTarget)skill.Target == SkillTarget.Enemy ? target : bot.Welcome!.YourId;
                    if (at != 0) await bot.SendAsync(MessageType.UseSkill, new UseSkill { Skill = skill.Id, Target = at }, stop.Token);
                }
                if (n % 3 != 0 && target != 0)
                {
                    await bot.SendAsync(MessageType.MoveTo, new MoveTo { X = Quantize.FromCm(preyAt.Xcm) + 0.8f, Z = Quantize.FromCm(preyAt.Zcm) }, stop.Token);
                    await bot.SendAsync(MessageType.Attack, new Attack { Target = target }, stop.Token);
                }
                else await bot.SendAsync(MessageType.MoveTo, new MoveTo { X = random.NextSingle() * 60, Z = random.NextSingle() * 44 }, stop.Token);
                await bot.SendAsync(MessageType.Ping, new Ping { ClientTime = Stopwatch.GetTimestamp() }, stop.Token);
                if (n % 10 == 5) await bot.SendAsync(MessageType.Say, new Say { Text = "A lâmpada ainda arde." }, stop.Token);
                await Task.Delay(random.Next(500, 2500), stop.Token);
            }
        }
        catch (Exception e) when (e is OperationCanceledException or IOException or ObjectDisposedException) { }
    });
    try
    {
        while (await bot.ReadOneAsync(stop.Token))
        {
            if (bot.Last is not { } last || last.Tick % 10 != 0) continue;
            Volatile.Write(ref fallen, last.Health == 0);
            foreach (var h in last.Hits) if (h.From == bot.Welcome!.YourId) Interlocked.Increment(ref hits);
            foreach (var a in last.Acts) if (a.From == bot.Welcome!.YourId && a.Phase == ActPhase.Done) Interlocked.Increment(ref skills);
            if (!bot.States.TryGetValue(bot.Welcome!.YourId, out var me)) continue;
            long Far(EntityState s) { long dx = s.Xcm - me.Xcm, dz = s.Zcm - me.Zcm; return dx * dx + dz * dz; }
            var near = bot.States.Values.Where(s => s.Health > 0 && bot.Known[s.Id].Monster).OrderBy(Far).FirstOrDefault();
            preyAt = near; Volatile.Write(ref prey, near.Id);
        }
        if (!stop.IsCancellationRequested) Interlocked.Increment(ref dropped);
    }
    catch (OperationCanceledException) { }
    await walk;
}).ToArray();

await Task.Delay(TimeSpan.FromSeconds(seconds) + TimeSpan.FromMilliseconds(count * 10));
stop.Cancel();
await Task.WhenAll(running);
double elapsed = started.Elapsed.TotalSeconds;
var ok = bots.Where(b => b is { Welcome: not null }).Select(b => b!).ToList();
var rtt = ok.SelectMany(b => b.RoundTrips).Order().ToList();
foreach (var b in ok) await b.DisposeAsync();
if (rtt.Count == 0) { Console.WriteLine($"Nenhum robô entrou. Falhas: {failed}."); return 1; }

double average = ok.Average(b => b.Snapshots) / (elapsed - count * 0.005);
Console.WriteLine($"{ok.Count} de {count} entraram; {dropped} caíram; {failed} falharam ao entrar.");
Console.WriteLine($"Resposta: típica {rtt[rtt.Count / 2]:0.0} ms, 1% piores {rtt[(int)(rtt.Count * 0.99)]:0.0} ms, pior {rtt[^1]:0.0} ms.");
Console.WriteLine($"Golpes vistos por quem bateu (amostra): {hits}. Habilidades: {skills}. Classes: {string.Join(", ", ok.Where(b => b.Sheet != null).GroupBy(b => b.Sheet!.ClassName).Select(g => $"{g.Key} {g.Count()}"))}. Em grupo: {ok.Count(b => b.Group is { Members.Count: > 1 })}.");
Console.WriteLine($"Estados por segundo: {average:0.0}. Rede por jogador: {ok.Average(b => b.BytesIn) / 1024 / elapsed:0.0} KB/s.");
return dropped + failed == 0 ? 0 : 1;
