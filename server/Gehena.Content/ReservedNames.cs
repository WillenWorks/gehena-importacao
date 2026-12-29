using System;
using System.Collections.Generic;
using System.Linq;
using Gehena.Rules;

namespace Gehena.Content;

/// <summary>Lista de content/nomes_reservados.txt.</summary>
public sealed class ReservedNames
{
    private readonly HashSet<string> _exact = new();
    private readonly List<string> _starts = new(), _ends = new(), _contains = new();

    public ReservedNames(IEnumerable<string> lines)
    {
        foreach (string raw in lines)
        {
            string line = raw.Trim();
            if (line.Length == 0 || line[0] == '#') continue;
            bool open = line[0] == '*', close = line[^1] == '*';
            string key = CharacterNames.Key(line.Trim('*'));
            if (key.Length < 2 || !key.All(c => c is >= 'a' and <= 'z')) throw new FormatException($"'{line}' não é um nome válido.");
            if (open && close) _contains.Add(key); else if (close) _starts.Add(key); else if (open) _ends.Add(key); else _exact.Add(key);
        }
    }

    public bool Blocks(string name)
    {
        string key = CharacterNames.Key(name);
        return _exact.Contains(key) || _starts.Any(s => key.StartsWith(s, StringComparison.Ordinal))
            || _ends.Any(s => key.EndsWith(s, StringComparison.Ordinal)) || _contains.Any(s => key.Contains(s, StringComparison.Ordinal));
    }
}
