using System;
using System.Diagnostics;
using System.Linq;
using System.Net;
using System.Threading.Tasks;
using Gehena.Api;
using Gehena.Content;
using Gehena.Rules;

namespace Gehena.Tests;

public class AccountTests
{
    [Theory]
    [InlineData("mIRIAM", "Miriam", "miriam")]
    [InlineData(" João ", "João", "joao")]
    [InlineData("ÉLCIO", "Élcio", "elcio")]
    public void Nome_valido_ganha_forma_unica(string typed, string name, string key)
    {
        Assert.Null(CharacterNames.Problem(typed));
        Assert.Equal(name, CharacterNames.Format(typed));
        Assert.Equal(key, CharacterNames.Key(typed));
    }

    [Theory]
    [InlineData(null)] [InlineData("")] [InlineData("Li")] [InlineData("Abcdefghijklmnopq")] [InlineData("Ana Bia")] [InlineData("Ana1")]
    [InlineData("Аna")] // "А" cirílico, igual ao nosso na tela
    [InlineData("Ana\u200B")] [InlineData("<b>Ana")] [InlineData("Aaana")] [InlineData("Ana\u0301")]
    public void Nome_ruim_e_recusado(string? typed) => Assert.NotNull(CharacterNames.Problem(typed));

    [Fact]
    public void Nomes_reservados_valem_com_acento_maiuscula_e_no_meio()
    {
        var r = new ReservedNames(new[] { "# nota", "", "deus", "*admin*", "gm*", "*bot" });
        foreach (string no in new[] { "Deus", "DÊUS", "Oadmina", "Gmana", "Umbot" }) Assert.True(r.Blocks(no), no);
        foreach (string yes in new[] { "Deusa", "Magma", "Botina" }) Assert.False(r.Blocks(yes), yes);
        Assert.Throws<FormatException>(() => new ReservedNames(new[] { "a b" }));
        Assert.True(RulesTests.Content().ReservedNames.Blocks("Moderadora"));
    }

    [Theory]
    [InlineData("a@b.co", true)] [InlineData(" Ana.Lima+jogo@Exemplo.com.br ", true)]
    [InlineData("", false)] [InlineData("a@b", false)] [InlineData("a@@b.co", false)] [InlineData("a b@c.co", false)]
    [InlineData("@b.co", false)] [InlineData("a@.co", false)] [InlineData("a@b..co", false)] [InlineData("a@b.co\nx", false)]
    public void Email(string typed, bool ok) => Assert.Equal(ok, AccountRules.EmailProblem(typed) == null);

    [Theory]
    [InlineData("oliveiras no sal", true)] [InlineData("Lâmpada#7acesa", true)]
    [InlineData("curta", false)] [InlineData("1234567890", false)] [InlineData("SENHA123456", false)] [InlineData("aaaaaaaaaaaa", false)]
    [InlineData("xx-analima-99", false)] [InlineData(null, false)]
    public void Senha(string? typed, bool ok) => Assert.Equal(ok, AccountRules.PasswordProblem(typed, "analima@exemplo.com") == null);

    [Fact]
    public void Idade_muda_no_dia_do_aniversario()
    {
        var today = new DateTime(2026, 12, 24);
        Assert.Equal(18, AccountRules.AgeOn(new DateTime(2008, 12, 24), today));
        Assert.Equal(17, AccountRules.AgeOn(new DateTime(2008, 12, 25), today));
        Assert.Equal(18, AccountRules.AgeOn(new DateTime(2008, 2, 29), today));
        Assert.Equal(("under_16", "16_17", "adult"), (AccountRules.AgeBand(15), AccountRules.AgeBand(17), AccountRules.AgeBand(18)));
    }

    [Fact]
    public async Task Senha_guardada_confere_so_com_ela_mesma()
    {
        var h = new PasswordHasher();
        string a = await h.HashAsync("oliveiras no sal", default), b = await h.HashAsync("oliveiras no sal", default);
        Assert.NotEqual(a, b);
        Assert.StartsWith("$argon2id$v=19$m=32768,t=3,p=1$", a);
        Assert.False(PasswordHasher.NeedsUpgrade(a));
        Assert.True(await h.VerifyAsync("oliveiras no sal", a, default));
        Assert.False(await h.VerifyAsync("Oliveiras no sal", a, default));
        Assert.False(await h.VerifyAsync("qualquer", null, default));
        // Gerado por outro programa (argon2-cffi, em Python), com custo menor: o formato é o padrão, e a troca de custo é notada.
        const string other = "$argon2id$v=19$m=19456,t=2,p=1$c2FsIGRlIFRvZmV0ZSAxNg$wEV6cVzpbNm35HNReViSzFBOJ6za4mHfrootjK9uZnI";
        Assert.True(await h.VerifyAsync("Lâmpada acesa", other, default));
        Assert.True(PasswordHasher.NeedsUpgrade(other));
        var clock = Stopwatch.StartNew();
        await h.VerifyAsync("x", null, default);
        Assert.InRange(clock.Elapsed.TotalMilliseconds, 5, 2000);
    }

    private sealed class Clock : TimeProvider { public DateTimeOffset Now = new(2026, 12, 24, 12, 0, 0, TimeSpan.Zero); public override DateTimeOffset GetUtcNow() => Now; }

    [Fact]
    public void Freio_de_senhas()
    {
        var clock = new Clock();
        var l = new LoginLimiter(clock);
        for (int i = 0; i < LoginLimiter.PerAddress; i++) Assert.True(l.TryStart("a", "casa"));
        Assert.False(l.TryStart("a", "casa"));
        Assert.True(l.TryStart("a", "outra")); // quem está em outro lugar ainda entra
        Assert.True(l.TryStart("b", "casa"));
        clock.Now += LoginLimiter.Window;
        Assert.True(l.TryStart("a", "casa"));
        l.Succeeded("a", "casa");
        for (int i = 0; i < 1000; i++) { Assert.True(l.TryStart("a", "casa")); l.Succeeded("a", "casa"); }
        // Muitos endereços contra uma conta só
        Assert.Equal(LoginLimiter.PerAccount, Enumerable.Range(0, 500).Count(i => l.TryStart("c", "ip" + i)));
    }

    [Fact]
    public void Endereco_ipv6_conta_por_faixa()
    {
        string Key(string s) => ApiServer.AddressKey(IPAddress.Parse(s));
        Assert.Equal(Key("2001:db8:1:2::1"), Key("2001:db8:1:2:ffff::9"));
        Assert.NotEqual(Key("2001:db8:1:2::1"), Key("2001:db8:1:3::1"));
        Assert.Equal(Key("10.0.0.1"), Key("::ffff:10.0.0.1"));
    }
}
