using System;
using System.IO;
using System.Net;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;

namespace Gehena.Hosting;

/// <summary>
/// Certificado próprio, criado na primeira vez e guardado fora do Git. Quem se conecta não confia numa autoridade,
/// e sim na impressão (SHA-256) exata: em desenvolvimento ela vai no client; no servidor, a API a entrega com o bilhete.
/// </summary>
public static class OwnCertificate
{
    public static X509Certificate2 LoadOrCreate(string folder, string name = "dev")
    {
        Directory.CreateDirectory(folder);
        // A API e o mundo começam juntos: só um cria, o outro espera e lê.
        using var turn = WaitTurn(Path.Combine(folder, name + ".trava"));
        string pfx = Path.Combine(folder, name + ".pfx");
        if (File.Exists(pfx))
        {
            var old = X509CertificateLoader.LoadPkcs12FromFile(pfx, null);
            if (old.NotAfter > DateTime.Now.AddDays(7)) { WriteFingerprint(old); return old; }
            old.Dispose();
        }
        var cert = Create();
        File.WriteAllBytes(pfx, cert.Export(X509ContentType.Pfx));
        if (!OperatingSystem.IsWindows()) File.SetUnixFileMode(pfx, UnixFileMode.UserRead | UnixFileMode.UserWrite);
        WriteFingerprint(cert);
        return cert;

        void WriteFingerprint(X509Certificate2 c) => File.WriteAllText(Path.Combine(folder, name + ".sha256"), Fingerprint(c));
    }

    private static FileStream WaitTurn(string file)
    {
        for (int i = 0; ; i++)
            try { return new FileStream(file, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None); }
            catch (IOException) when (i < 100) { System.Threading.Thread.Sleep(50); }
    }

    public static X509Certificate2 Create()
    {
        using var key = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var request = new CertificateRequest("CN=localhost", key, HashAlgorithmName.SHA256);
        var names = new SubjectAlternativeNameBuilder();
        names.AddDnsName("localhost");
        names.AddIpAddress(IPAddress.Loopback);
        request.CertificateExtensions.Add(names.Build());
        request.CertificateExtensions.Add(new X509BasicConstraintsExtension(false, false, 0, true));
        using var made = request.CreateSelfSigned(DateTimeOffset.UtcNow.AddDays(-1), DateTimeOffset.UtcNow.AddYears(1));
        // No Windows, a chave só serve para TLS depois de passar pelo formato PFX.
        return X509CertificateLoader.LoadPkcs12(made.Export(X509ContentType.Pfx), null, X509KeyStorageFlags.Exportable);
    }

    public static string Fingerprint(X509Certificate2 cert) => Convert.ToHexString(SHA256.HashData(cert.RawData));
}
