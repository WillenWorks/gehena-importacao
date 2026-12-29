using System;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Persistence;
using Npgsql;

namespace Gehena.Tests;

/// <summary>
/// Precisa de um PostgreSQL 18 em GEHENA_TEST_DB (usuário administrador). Cada teste cria e apaga
/// o próprio banco. Sem a variável, os testes aparecem como pulados, nunca como aprovados.
/// </summary>
internal sealed class TestDb : IAsyncDisposable
{
    private const string Password = "somente-teste";
    // Papéis valem para o servidor inteiro: dois bancos novos ao mesmo tempo disputariam a criação deles.
    // A trava fica no banco do administrador porque os testes podem rodar em vários processos.
    private const long Turn = 7_301_994;
    private readonly string _admin;
    public readonly string Name = "gehena_teste_" + Guid.NewGuid().ToString("N")[..12];
    public string Owner { get; }
    public Guid Account, Character;

    private TestDb(string admin) { _admin = admin; Owner = new NpgsqlConnectionStringBuilder(admin) { Database = Name, Pooling = false }.ToString(); }

    public string As(string role) => new NpgsqlConnectionStringBuilder(Owner) { Username = $"{Name}_{role}", Password = Password }.ToString();

    /// <param name="player">Cria também uma conta com a personagem Miriam.</param>
    public static async Task<TestDb> Create(bool player = true)
    {
        string? admin = Environment.GetEnvironmentVariable("GEHENA_TEST_DB");
        Assert.SkipWhen(string.IsNullOrEmpty(admin), "GEHENA_TEST_DB não definida");
        var db = new TestDb(admin!);
        await Run(admin!, $"CREATE DATABASE {db.Name}");
        await using (var turn = new NpgsqlConnection(new NpgsqlConnectionStringBuilder(admin!) { Pooling = false }.ToString()))
        {
            await turn.OpenAsync();
            await using var wait = new NpgsqlCommand($"SELECT pg_advisory_lock({Turn})", turn);
            await wait.ExecuteNonQueryAsync();      // fechar a conexão solta a trava
            await Migrator.RunAsync(db.Owner);
        }
        foreach (string r in new[] { "api", "world" })
            await Run(db.Owner, $"CREATE ROLE {db.Name}_{r} LOGIN PASSWORD '{Password}' IN ROLE gehena_{r}");
        if (!player) return db;
        db.Account = (Guid)(await One(db.Owner, "INSERT INTO auth.account(email, password_hash, age_band) VALUES ('a@exemplo.test', '$argon2id$x', 'adult') RETURNING id"))!;
        db.Character = (Guid)(await One(db.Owner, $"INSERT INTO game.character(account_id, slot, name, name_key, class_id, hp, resource, gold, map_id, pos_x, pos_z) VALUES ('{db.Account}', 1, 'Miriam', 'miriam', 'aprendiz', 100, 50, 100, 'patio_dos_aprendizes', 28.5, 19.5) RETURNING id"))!;
        return db;
    }

    public Task Ticket(string ticket, string life = "30 seconds") => Run(As("api"),
        $"INSERT INTO auth.game_ticket(ticket_hash, account_id, character_id, expires_at) VALUES ('\\x{Convert.ToHexString(Secrets.Hash(ticket))}', '{Account}', '{Character}', now() + interval '{life}')");

    public static async Task Run(string connection, string sql) => await One(connection, sql);

    public static async Task<object?> One(string connection, string sql)
    {
        await using var c = new NpgsqlConnection(new NpgsqlConnectionStringBuilder(connection) { Pooling = false }.ToString());
        await c.OpenAsync();
        await using var cmd = new NpgsqlCommand(sql, c);
        return await cmd.ExecuteScalarAsync();
    }

    public async ValueTask DisposeAsync()
    {
        await Run(_admin, $"DROP DATABASE {Name} WITH (FORCE)");
        foreach (string r in new[] { "api", "world" }) await Run(_admin, $"DROP ROLE IF EXISTS {Name}_{r}");
    }
}
