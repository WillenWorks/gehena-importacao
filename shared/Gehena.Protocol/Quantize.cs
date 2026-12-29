using System;

namespace Gehena.Protocol;

public static class Quantize
{
    private const float FullTurn = 2f * MathF.PI;

    public static int ToCm(float meters) => (int)MathF.Round(meters * 100f);
    public static float FromCm(int cm) => cm / 100f;

    public static byte Heading(float radians)
    {
        float turns = radians / FullTurn;
        turns -= MathF.Floor(turns);
        return (byte)((int)MathF.Round(turns * 256f) & 255);
    }

    public static float Heading(byte value) => value / 256f * FullTurn;
}
