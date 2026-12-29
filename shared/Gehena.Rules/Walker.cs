using System;
using System.Collections.Generic;

namespace Gehena.Rules;

/// <summary>Alguém que segue um caminho em velocidade constante.</summary>
public sealed class Walker
{
    private readonly List<Vec2> _path = new List<Vec2>();
    private int _next;

    public Vec2 Position { get; private set; }
    /// <summary>Direção em radianos; 0 aponta para o norte e cresce para o leste.</summary>
    public float Heading { get; private set; }
    public float Speed { get; set; }
    public bool IsMoving => _next < _path.Count;
    public IReadOnlyList<Vec2> Path => _path;

    public Walker(Vec2 position, float speed) { Position = position; Speed = speed; }

    public bool WalkTo(Vec2 target, PathFinder finder)
    {
        _next = 0;
        return finder.Find(Position, target, _path);
    }

    public void Face(Vec2 point)
    {
        Vec2 delta = point - Position;
        if (delta.LengthSquared > 1e-6f) Heading = MathF.Atan2(delta.X, delta.Z);
    }

    public void Stop() { _path.Clear(); _next = 0; }

    public void Advance(float seconds)
    {
        float left = Speed * seconds;
        while (left > 0 && _next < _path.Count)
        {
            Vec2 delta = _path[_next] - Position;
            float distance = delta.Length;
            if (distance > 1e-4f) Heading = MathF.Atan2(delta.X, delta.Z);
            if (distance <= left) { Position = _path[_next++]; left -= distance; }
            else { Position += delta * (left / distance); left = 0; }
        }
    }
}
