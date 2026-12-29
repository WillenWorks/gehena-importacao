using System;

namespace Gehena.Rules;

/// <summary>Posição no plano do chão, em metros. X é leste, Z é norte.</summary>
public readonly struct Vec2 : IEquatable<Vec2>
{
    public readonly float X;
    public readonly float Z;

    public Vec2(float x, float z) { X = x; Z = z; }

    public float Length => MathF.Sqrt(X * X + Z * Z);
    public float LengthSquared => X * X + Z * Z;
    public bool IsFinite => float.IsFinite(X) && float.IsFinite(Z);

    public static Vec2 operator +(Vec2 a, Vec2 b) => new Vec2(a.X + b.X, a.Z + b.Z);
    public static Vec2 operator -(Vec2 a, Vec2 b) => new Vec2(a.X - b.X, a.Z - b.Z);
    public static Vec2 operator *(Vec2 a, float k) => new Vec2(a.X * k, a.Z * k);

    public bool Equals(Vec2 other) => X == other.X && Z == other.Z;
    public override bool Equals(object? obj) => obj is Vec2 v && Equals(v);
    public override int GetHashCode() => HashCode.Combine(X, Z);
    public override string ToString() => $"({X:0.00}; {Z:0.00})";
}
