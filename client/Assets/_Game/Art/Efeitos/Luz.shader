// Luz sem sombra: setas, clarões e o brilho da pedra do cajado. Clareia o que está atrás em vez de tapar.
Shader "Gehena/Luz"
{
    Properties
    {
        _Color ("Cor", Color) = (1, 1, 1, 1)
        _Soft ("Some para a beirada (bola de luz)", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _Soft;
            CBUFFER_END
            struct Pixel { float4 position : SV_POSITION; float3 world : TEXCOORD0; half3 normal : TEXCOORD1; };
            Pixel Vert(float4 position : POSITION, float3 normal : NORMAL)
            {
                Pixel o; o.world = TransformObjectToWorld(position.xyz); o.position = TransformWorldToHClip(o.world); o.normal = TransformObjectToWorldNormal(normal); return o;
            }
            half4 Frag(Pixel i, bool front : SV_IsFrontFace) : SV_Target
            {
                // A bola de luz é desenhada uma vez só: a metade de trás dobraria a força.
                if (_Soft > 0 && !front) discard;
                half facing = abs(dot(normalize(i.normal), GetWorldSpaceNormalizeViewDir(i.world)));
                half a = _Color.a * lerp(1, pow(facing, 2.4), _Soft);
                return half4(_Color.rgb * a, a * 0.55);
            }
            ENDHLSL
        }
    }
}
