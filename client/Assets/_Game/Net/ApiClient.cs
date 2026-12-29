using System;
using System.Security.Cryptography;
using System.Text;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.Networking;

namespace Gehena.Client.Net
{
    /// <summary>A API recusou ou não respondeu. A mensagem já vem pronta para o jogador.</summary>
    public sealed class ApiException : Exception
    {
        public string Code { get; }
        public ApiException(string code, string message) : base(message) => Code = code;
    }

    /// <summary>
    /// Fala com a API de contas por HTTPS. O código da sessão fica só na memória: fechar o jogo sai da conta.
    /// </summary>
    public sealed class ApiClient
    {
        private readonly string _address, _fingerprint;
        private string _token;

        public bool SignedIn => _token != null;

        /// <param name="fingerprint">SHA-256 do certificado de desenvolvimento. Vazio usa a conferência normal do sistema.</param>
        public ApiClient(string address, string fingerprint)
        {
            if (!address.StartsWith("https://", StringComparison.Ordinal)) throw new ArgumentException("A API só pode ser usada por HTTPS.");
            _address = address.TrimEnd('/') + "/v1"; _fingerprint = fingerprint;
        }

        public async Awaitable<ApiStatus> StatusAsync() => await SendAsync<ApiStatus>("GET", "/status");

        public async Awaitable RegisterAsync(string email, string password, string birthDate, string invite) =>
            _token = (await SendAsync<SessionResponse>("POST", "/accounts", new RegisterRequest { email = email, password = password, birthDate = birthDate, invite = invite })).token;

        public async Awaitable SignInAsync(string email, string password) =>
            _token = (await SendAsync<SessionResponse>("POST", "/sessions", new LoginRequest { email = email, password = password })).token;

        public async Awaitable SignOutAsync()
        {
            try { await SendAsync<ApiStatus>("DELETE", "/sessions"); }
            catch (ApiException) { /* sem rede, a sessão vence sozinha */ }
            finally { _token = null; }
        }

        public async Awaitable<CharacterSummary[]> CharactersAsync() => (await SendAsync<CharacterList>("GET", "/characters")).characters;
        public async Awaitable CreateCharacterAsync(string name, Look look) => await SendAsync<ApiStatus>("POST", "/characters",
            new NewCharacterRequest { name = name, female = look.Female, skin = look.Skin, eyes = look.Eyes, hair = look.Hair, hairColor = look.HairColor });
        public async Awaitable DeleteCharacterAsync(string id, string name) => await SendAsync<ApiStatus>("POST", $"/characters/{id}/delete", new NameRequest { name = name });
        public async Awaitable<TicketResponse> TicketAsync(string id) => await SendAsync<TicketResponse>("POST", $"/characters/{id}/ticket");

        private async Awaitable<T> SendAsync<T>(string method, string path, object body = null) where T : new()
        {
            using (var request = new UnityWebRequest(_address + path, method))
            {
                request.downloadHandler = new DownloadHandlerBuffer();
                request.timeout = 15; request.redirectLimit = 0;
                if (body != null) request.uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(JsonUtility.ToJson(body))) { contentType = "application/json" };
                if (!string.IsNullOrEmpty(_fingerprint)) request.certificateHandler = new Pinned(_fingerprint);
                if (_token != null) request.SetRequestHeader("Authorization", "Bearer " + _token);
                await request.SendWebRequest();

                string text = request.downloadHandler.text;
                if (request.responseCode >= 200 && request.responseCode < 300) return text.Length == 0 ? new T() : JsonUtility.FromJson<T>(text);
                if (request.responseCode == 0) throw new ApiException("rede", "Não foi possível alcançar o servidor.");
                ApiError error = null;
                try { error = JsonUtility.FromJson<ApiError>(text); } catch (ArgumentException) { /* resposta de um intermediário */ }
                if (error == null || string.IsNullOrEmpty(error.message)) error = new ApiError { code = "erro", message = "O servidor está indisponível. Tente de novo em instantes." };
                if (error.code == "sessao") _token = null;
                throw new ApiException(error.code, error.message);
            }
        }

        private sealed class Pinned : CertificateHandler
        {
            private readonly string _expected;
            public Pinned(string expected) => _expected = expected.Trim();

            protected override bool ValidateCertificate(byte[] certificate)
            {
                using (var sha = SHA256.Create())
                    return BitConverter.ToString(sha.ComputeHash(certificate)).Replace("-", "").Equals(_expected, StringComparison.OrdinalIgnoreCase);
            }
        }
    }
}
