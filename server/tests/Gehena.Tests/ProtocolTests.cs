using System;
using System.Buffers;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
using Gehena.Protocol;

namespace Gehena.Tests;

public class ProtocolTests
{
    private static async Task<Frame> RoundTrip(byte[] data, int max = Wire.MaxFromServer) =>
        (await Wire.ReadFrameAsync(new MemoryStream(data), new byte[max], max, CancellationToken.None))!.Value;

    [Fact]
    public async Task Estado_do_mundo_vai_e_volta()
    {
        var s = new Snapshot { Tick = 9 };
        s.Entered.Add(new EntityInfo { Id = 1, Name = "Míriam", Kind = "aprendiz" });
        s.Left.Add(4);
        s.States.Add(new EntityState { Id = 1, Xcm = 1234, Zcm = -5, Heading = 200, Moving = true });
        var f = await RoundTrip(Wire.Pack(MessageType.Snapshot, s));
        Assert.Equal(MessageType.Snapshot, f.Type);
        var r = Wire.Read<Snapshot>(f.Body);
        Assert.Equal((9, "Míriam", 4, 1234, -5, (byte)200, true), (r.Tick, r.Entered[0].Name, r.Left[0], r.States[0].Xcm, r.States[0].Zcm, r.States[0].Heading, r.States[0].Moving));
    }

    [Fact]
    public async Task Varios_quadros_no_mesmo_buffer()
    {
        var w = new ArrayBufferWriter<byte>();
        Wire.Write(w, MessageType.Ping, new Ping { ClientTime = 1 });
        Wire.Write(w, MessageType.Say, new Say { Text = "paz" });
        var stream = new MemoryStream(w.WrittenSpan.ToArray());
        var buffer = new byte[Wire.MaxFromClient];
        Assert.Equal(MessageType.Ping, (await Wire.ReadFrameAsync(stream, buffer, buffer.Length, default))!.Value.Type);
        Assert.Equal("paz", Wire.Read<Say>((await Wire.ReadFrameAsync(stream, buffer, buffer.Length, default))!.Value.Body).Text);
        Assert.Null(await Wire.ReadFrameAsync(stream, buffer, buffer.Length, default));
    }

    [Theory]
    [InlineData(new byte[] { 0, 0 })]
    [InlineData(new byte[] { 255, 255, 1 })]
    [InlineData(new byte[] { 5, 0, 1, 2 })]
    [InlineData(new byte[] { 5 })]
    public async Task Quadro_invalido_e_recusado(byte[] data) =>
        await Assert.ThrowsAsync<ProtocolException>(() => RoundTrip(data, Wire.MaxFromClient));

    [Fact]
    public void Lixo_aleatorio_so_produz_erro_de_protocolo()
    {
        var random = new Random(3);
        for (int i = 0; i < 100_000; i++)
        {
            var junk = new byte[random.Next(0, 40)];
            random.NextBytes(junk);
            try { Wire.Read<Hello>(junk); } catch (ProtocolException) { }
            try { Wire.Read<MoveTo>(junk); } catch (ProtocolException) { }
            try { Wire.Read<Say>(junk); } catch (ProtocolException) { }
            try { Wire.Read<Mute>(junk); } catch (ProtocolException) { }
            try { Wire.Read<Equip>(junk); } catch (ProtocolException) { }
        }
    }

    [Fact]
    public void Direcao_perde_no_maximo_um_passo()
    {
        for (float r = -7; r < 7; r += 0.01f)
        {
            float d = Quantize.Heading(Quantize.Heading(r)) - r;
            Assert.True(MathF.Cos(d) > 0.9998f, $"{r}");
        }
    }
}
