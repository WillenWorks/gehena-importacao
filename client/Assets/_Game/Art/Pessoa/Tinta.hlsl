// As cores escolhidas na criação entram aqui, para o corpo e para os olhos. Precisa de _Skin, _Hair e _Eyes, com as cores como se escrevem (sRGB).
#ifndef GEHENA_TINTA
#define GEHENA_TINTA

// A pele foi pintada na cor (236, 194, 164). Cabelo, nuca e sobrancelhas são cinza, com 0,75 no tom médio. A íris guarda a cor em R e o brilho em G. As mesmas contas de atlas.py.
half3 Dye(half3 paint, half what)
{
    if (what < 0.125) return paint;
    half3 p = LinearToSRGB(paint), made;
    if (what < 0.375 || what > 0.875) made = p * _Skin.rgb / half3(0.9255, 0.7608, 0.6431);
    else if (what < 0.625) made = p.r / 0.75 * _Hair.rgb;
    else made = p.r * 1.05 * _Eyes.rgb + p.g;
    return SRGBToLinear(saturate(made));
}

// Claridade do lugar, com a cor do sol suavizada para a pintura não virar toda laranja.
half3 Soft(half3 light) { half grey = dot(light, half3(0.3, 0.55, 0.15)); return lerp(grey.xxx, light, 0.28); }
#endif
