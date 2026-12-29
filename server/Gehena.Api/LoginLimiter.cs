using System;
using System.Collections.Generic;
using System.Linq;

namespace Gehena.Api;

/// <summary>
/// Freia quem tenta adivinhar senhas. Conta os erros por conta e endereço (limite baixo) e por conta,
/// somando todos os endereços (limite alto, para ninguém trancar a conta de outra pessoa com facilidade).
/// Fica na memória: há uma API só, e reiniciar apenas zera a contagem.
/// </summary>
public sealed class LoginLimiter(TimeProvider clock)
{
    public const int PerAddress = 5, PerAccount = 100;
    public static readonly TimeSpan Window = TimeSpan.FromMinutes(15);

    private sealed class Counter { public int Count; public DateTimeOffset Ends; }
    private readonly Dictionary<string, Counter> _counters = new();

    /// <summary>
    /// Reserva uma tentativa antes de conferir a senha: muitas ao mesmo tempo não furam o limite.
    /// </summary>
    public bool TryStart(string email, string address)
    {
        lock (_counters)
        {
            var now = clock.GetUtcNow();
            if (_counters.Count > 20_000) foreach (string k in _counters.Where(p => p.Value.Ends <= now).Select(p => p.Key).ToList()) _counters.Remove(k);
            Counter here = Get(email + " " + address, now), all = Get(email, now);
            if (here.Count >= PerAddress || all.Count >= PerAccount) return false;
            here.Count++; all.Count++;
            return true;
        }
    }

    /// <summary>Senha certa: esquece os erros deste endereço e devolve a tentativa.</summary>
    public void Succeeded(string email, string address)
    {
        lock (_counters)
        {
            _counters.Remove(email + " " + address);
            if (_counters.TryGetValue(email, out var all) && all.Count > 0) all.Count--;
        }
    }

    private Counter Get(string key, DateTimeOffset now)
    {
        if (_counters.TryGetValue(key, out var c) && c.Ends > now) return c;
        return _counters[key] = new Counter { Ends = now + Window };
    }
}
