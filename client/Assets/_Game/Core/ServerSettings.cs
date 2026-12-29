using System;
using System.IO;
using UnityEngine;

namespace Gehena.Client.Core
{
    /// <summary>
    /// Endereço da API de contas; o do mundo vem com o bilhete. O arquivo é gerado por "gehena.ps1 preparar-client".
    /// </summary>
    [Serializable]
    public sealed class ServerSettings
    {
        public string api = "https://127.0.0.1:" + Protocol.ApiInfo.DefaultPort;
        public string fingerprint = "";

        public static ServerSettings Load()
        {
            string file = Path.Combine(Application.streamingAssetsPath, "servidor.json");
            return File.Exists(file) ? JsonUtility.FromJson<ServerSettings>(File.ReadAllText(file)) : new ServerSettings();
        }
    }
}
