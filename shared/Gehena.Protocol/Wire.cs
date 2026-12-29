using System;
using System.Buffers;
using System.Buffers.Binary;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
using MessagePack;
using MessagePack.Resolvers;

namespace Gehena.Protocol;

/// <summary>
/// Quadro na rede: 2 bytes com o tamanho (tipo + corpo), 1 byte com o tipo e o corpo em MessagePack.
/// </summary>
public static class Wire
{
    public const int HeaderSize = 3;
    public const int MaxFromClient = 2 * 1024;
    public const int MaxFromServer = 60 * 1024;

    // Resolvedor fechado: só os tipos deste projeto, com código gerado na compilação.
    // Assim nada é criado em tempo de execução, o que também atende o IL2CPP.
    private static readonly MessagePackSerializerOptions Options = MessagePackSerializerOptions.Standard
        .WithResolver(CompositeResolver.Create(BuiltinResolver.Instance, GeneratedMessagePackResolver.Instance))
        .WithSecurity(MessagePackSecurity.UntrustedData);

    public static void Write<T>(ArrayBufferWriter<byte> output, MessageType type, T message)
    {
        int start = output.WrittenCount;
        output.GetSpan(HeaderSize);
        output.Advance(HeaderSize);
        MessagePackSerializer.Serialize(output, message, Options);
        int size = output.WrittenCount - start - 2;
        if (size > MaxFromServer) throw new InvalidOperationException($"Mensagem {type} grande demais: {size} bytes.");
        Span<byte> header = System.Runtime.InteropServices.MemoryMarshal.AsMemory(output.WrittenMemory).Span.Slice(start);
        BinaryPrimitives.WriteUInt16LittleEndian(header, (ushort)size);
        header[2] = (byte)type;
    }

    public static byte[] Pack<T>(MessageType type, T message)
    {
        var w = new ArrayBufferWriter<byte>(128);
        Write(w, type, message);
        return w.WrittenSpan.ToArray();
    }

    /// <exception cref="ProtocolException">O corpo não é uma mensagem válida desse tipo.</exception>
    public static T Read<T>(ReadOnlyMemory<byte> body)
    {
        try
        {
            var reader = new MessagePackReader(body);
            T value = MessagePackSerializer.Deserialize<T>(ref reader, Options);
            if (value is null || !reader.End) throw new ProtocolException("Corpo vazio ou com sobra.");
            return value;
        }
        catch (Exception e) when (!(e is ProtocolException))
        {
            throw new ProtocolException($"{typeof(T).Name} malformada.", e);
        }
    }

    /// <summary>Lê o próximo quadro. Devolve null quando o outro lado encerrou entre dois quadros.</summary>
    public static async ValueTask<Frame?> ReadFrameAsync(Stream stream, byte[] buffer, int max, CancellationToken cancel)
    {
        if (!await FillAsync(stream, buffer, 0, 2, true, cancel).ConfigureAwait(false)) return null;
        int size = BinaryPrimitives.ReadUInt16LittleEndian(buffer);
        if (size < 1 || size > max) throw new ProtocolException($"Tamanho de quadro inválido: {size}.");
        await FillAsync(stream, buffer, 0, size, false, cancel).ConfigureAwait(false);
        return new Frame((MessageType)buffer[0], new ReadOnlyMemory<byte>(buffer, 1, size - 1));
    }

    private static async ValueTask<bool> FillAsync(Stream s, byte[] b, int at, int count, bool mayEnd, CancellationToken cancel)
    {
        int read = 0;
        while (read < count)
        {
            int n = await s.ReadAsync(b.AsMemory(at + read, count - read), cancel).ConfigureAwait(false);
            if (n == 0)
            {
                if (mayEnd && read == 0) return false;
                throw new ProtocolException("Conexão encerrada no meio de um quadro.");
            }
            read += n;
        }
        return true;
    }
}

/// <summary>Um quadro lido. O corpo aponta para o buffer de leitura: usar antes da próxima leitura.</summary>
public readonly struct Frame
{
    public readonly MessageType Type;
    public readonly ReadOnlyMemory<byte> Body;
    public Frame(MessageType type, ReadOnlyMemory<byte> body) { Type = type; Body = body; }
}

public sealed class ProtocolException : Exception
{
    public ProtocolException(string message, Exception? inner = null) : base(message, inner) { }
}
