using System;
using System.Collections.Generic;

namespace Gehena.Rules;

/// <summary>
/// Faz o próprio personagem andar na hora, sem esperar o servidor, usando as mesmas regras que ele.
/// Cada pedido de andar abre um trecho numerado. O servidor devolve o número do último trecho que atendeu
/// e há quantos ciclos: isso permite comparar os dois lados no mesmo ponto do caminho, e não no mesmo instante.
/// Quem manda continua sendo o servidor: se houver diferença, o caminho é refeito a partir da posição dele.
/// </summary>
public sealed class MovePredictor
{
    // O servidor só atende no começo de um ciclo. Quem inverte a direção se afasta por até um ciclo, cada lado
    // indo para um lado: por isso o dobro. A diferença some na chegada, porque o destino é o mesmo.
    private const float MovingTolerance = 2f * WorldRules.WalkSpeed * WorldRules.TickSeconds * 1.15f, RestTolerance = 0.03f;
    private const float SnapDistance = 5f, BlendPerSecond = 12f;
    /// <summary>Uma correção nunca desliza mais rápido que isto, em metros por segundo.</summary>
    public const float MaxBlendSpeed = 8f;

    private sealed class Leg
    {
        public int Seq;
        public double Start;       // no relógio do client
        public float Began;        // segundos de simulação do servidor em que From vale
        public Vec2 From;
        public Vec2? Target;
        public float Speed;
        public readonly List<Vec2> Path = new List<Vec2>();
    }

    private readonly PathFinder _finder;
    /// <summary>Velocidade dos próximos pedidos. O servidor confirma a que usou em cada um.</summary>
    public float Speed { get; set; }
    private readonly List<Leg> _legs = new List<Leg>();
    private Vec2 _offset;
    private double _lastShown;

    /// <summary>Onde o personagem está pelas regras. É daqui que partem os próximos pedidos.</summary>
    public Vec2 Position { get; private set; }
    /// <summary>Onde desenhar: igual a <see cref="Position"/>, mais o resto de uma correção sendo desfeita aos poucos.</summary>
    public Vec2 Shown => Position + _offset;
    public float Heading { get; private set; }
    public bool IsMoving { get; private set; }
    /// <summary>Quantas vezes o servidor discordou, e a maior diferença, em metros.</summary>
    public int Corrections { get; private set; }
    public float LargestError { get; private set; }

    public MovePredictor(PathFinder finder, Vec2 position, float speed)
    {
        _finder = finder; Speed = speed; Position = position;
        _legs.Add(new Leg { From = position, Speed = speed });
    }

    /// <returns>O número que vai na mensagem para o servidor.</returns>
    public int WalkTo(Vec2 target, double now)
    {
        Advance(now);
        var leg = new Leg { Seq = _legs[_legs.Count - 1].Seq + 1, Start = now, From = Position, Target = target, Speed = Speed };
        _finder.Find(leg.From, target, leg.Path);
        _legs.Add(leg);
        // Sem resposta há muito tempo: a conexão está para cair, e a lista não pode crescer sem fim.
        if (_legs.Count > 200) _legs.RemoveAt(0);
        return leg.Seq;
    }

    /// <summary>
    /// Para onde está neste instante. Pedir para andar até <see cref="Position"/> não serve: ela é a do quadro passado,
    /// e parar viraria voltar um pouco, a cada quadro, sem nunca parar.
    /// </summary>
    /// <returns>O número e o destino que vão na mensagem para o servidor.</returns>
    public (int Seq, Vec2 At) Stop(double now)
    {
        Advance(now);
        Vec2 at = Position;
        int seq = WalkTo(at, now);
        Advance(now);
        return (seq, at);
    }

    /// <summary>Chamar uma vez por quadro.</summary>
    public void Advance(double now)
    {
        float passed = (float)Math.Max(0, now - _lastShown);
        _lastShown = now;
        float size = _offset.Length;
        if (size > 0) _offset *= MathF.Max(MathF.Exp(-BlendPerSecond * passed), 1f - MaxBlendSpeed * passed / size);
        if (_offset.LengthSquared < 1e-6f) _offset = default;

        var leg = _legs[_legs.Count - 1];
        Position = At(leg, (float)(now - leg.Start), out bool moving, out float heading);
        IsMoving = moving;
        if (!float.IsNaN(heading)) Heading = heading;
    }

    /// <summary>O servidor informou onde o personagem estava, tantos ciclos depois de atender ao pedido <paramref name="seq"/>.</summary>
    public void Correct(int seq, int ticks, Vec2 server, bool serverMoving, double now, float speed = WorldRules.WalkSpeed)
    {
        int i = _legs.FindIndex(l => l.Seq == seq);
        if (i < 0) return;
        _legs.RemoveRange(0, i);
        var leg = _legs[0];
        // O reforço chegou ou acabou entre o pedido e o servidor: os pedidos no caminho também saíram com a velocidade errada.
        bool otherSpeed = MathF.Abs(leg.Speed - speed) > 0.001f;
        if (otherSpeed) { float old = leg.Speed; foreach (var l in _legs) if (l.Speed == old) l.Speed = speed; }
        float simulated = ticks * WorldRules.TickSeconds, elapsed = simulated - leg.Began;
        if (elapsed < 0) return;
        Vec2 expected = At(leg, elapsed, out bool moving, out _);
        float error = (server - expected).Length;
        bool agrees = error <= (moving || serverMoving ? MovingTolerance : RestTolerance);
        if (agrees && !otherSpeed) return;

        Vec2 shown = Shown;
        if (!agrees) { Corrections++; LargestError = MathF.Max(LargestError, error); }
        if (!otherSpeed) { Advance(now); shown = Shown; }
        leg.Start += elapsed; leg.Began = simulated; leg.From = server;
        if (!serverMoving) leg.Target = null; // parou antes do destino: insistir nele seria brigar com o servidor
        Reroute(leg);
        for (int n = 1; n < _legs.Count; n++)
        {
            var before = _legs[n - 1];
            _legs[n].From = At(before, (float)(_legs[n].Start - before.Start), out _, out _);
            Reroute(_legs[n]);
        }
        Advance(now);
        _offset = shown - Position;
        if (_offset.Length > SnapDistance) _offset = default;
    }

    private void Reroute(Leg leg)
    {
        leg.Path.Clear();
        if (leg.Target is { } target) _finder.Find(leg.From, target, leg.Path);
    }

    private Vec2 At(Leg leg, float seconds, out bool moving, out float heading)
    {
        float left = leg.Speed * MathF.Max(0, seconds);
        Vec2 at = leg.From;
        heading = float.NaN; moving = false;
        foreach (Vec2 next in leg.Path)
        {
            Vec2 delta = next - at;
            float distance = delta.Length;
            if (distance > 1e-4f) heading = MathF.Atan2(delta.X, delta.Z);
            if (distance > left) { moving = true; return at + delta * (left / distance); }
            at = next; left -= distance;
        }
        return at;
    }
}
