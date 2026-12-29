using System;
using System.IO;

namespace Gehena.Hosting;

/// <summary>O que a API e o mundo fazem igual ao começar.</summary>
public static class Setup
{
    public static string? Option(string[] args, string name)
    {
        int i = Array.IndexOf(args, name);
        return i >= 0 && i + 1 < args.Length ? args[i + 1] : null;
    }

    public static string? Optional(string name) => Environment.GetEnvironmentVariable(name) is { Length: > 0 } v ? v : null;

    public static string Required(string name) =>
        Optional(name) ?? throw new InvalidOperationException($"Falta a variável {name}.");

    public static string ContentFolder(string[] args)
    {
        if (Option(args, "--conteudo") is { } chosen) return chosen;
        for (var d = new DirectoryInfo(Directory.GetCurrentDirectory()); d != null; d = d.Parent)
            if (Directory.Exists(Path.Combine(d.FullName, "content"))) return Path.Combine(d.FullName, "content");
        throw new DirectoryNotFoundException("Não achei a pasta content/. Use --conteudo.");
    }

    /// <summary>Pasta .local, ao lado de content/: certificado de desenvolvimento, fora do Git.</summary>
    public static string LocalFolder(string contentFolder) => Path.Combine(Path.GetDirectoryName(Path.GetFullPath(contentFolder))!, ".local");
}
