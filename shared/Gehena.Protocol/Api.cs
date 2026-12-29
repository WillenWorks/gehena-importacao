using System;

namespace Gehena.Protocol;

// Conversa em JSON entre o client e a API de contas. São campos, e não propriedades,
// porque o leitor de JSON da Unity só enxerga campos.

public static class ApiInfo
{
    public const int DefaultPort = 7780;
}

[Serializable] public sealed class ApiError { public string code = ""; public string message = ""; }
[Serializable] public sealed class ApiStatus { public int protocolVersion; public bool inviteRequired; }

/// <summary>birthDate no formato AAAA-MM-DD.</summary>
[Serializable] public sealed class RegisterRequest { public string email = ""; public string password = ""; public string birthDate = ""; public string invite = ""; }
[Serializable] public sealed class LoginRequest { public string email = ""; public string password = ""; }
[Serializable] public sealed class SessionResponse { public string token = ""; }

/// <summary>look é a aparência em Gehena.Rules.Look, num número só; kind é o id da classe.</summary>
[Serializable] public sealed class CharacterSummary { public string id = ""; public string name = ""; public string className = ""; public string mapName = ""; public int level; public int slot; public int look; public string kind = ""; }
[Serializable] public sealed class CharacterList { public CharacterSummary[] characters = Array.Empty<CharacterSummary>(); }
/// <summary>As cores e o penteado são posições nas listas de Gehena.Rules.Look.</summary>
[Serializable] public sealed class NewCharacterRequest { public string name = ""; public bool female; public int skin, eyes, hair, hairColor; }
[Serializable] public sealed class NameRequest { public string name = ""; }

/// <summary>
/// O bilhete e onde usá-lo. O endereço e o certificado do mundo vêm da API, que já foi conferida por HTTPS:
/// os dois podem mudar sem distribuir um jogo novo.
/// </summary>
[Serializable] public sealed class TicketResponse { public string ticket = ""; public string worldHost = ""; public int worldPort; public string worldFingerprint = ""; }
