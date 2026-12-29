// Olhos, boca, sobrancelhas e a raiz do cabelo na nuca: pintados por cima do corpo, sem sombra nem linha, na ordem em que estão na malha.
Shader "Gehena/Olhos"
{
    Properties
    {
        [MainTexture] _BaseMap ("Pintura", 2D) = "white" {}
        _Skin ("Pele", Vector) = (0.922, 0.765, 0.635, 1)
        _Hair ("Cabelo e sobrancelhas", Vector) = (0.404, 0.282, 0.212, 1)
        _Eyes ("Olhos", Vector) = (0.502, 0.322, 0.180, 1)
    }
    SubShader
    {
        // Ainda entre os opacos, mas depois do corpo.
        Tags { "RenderType" = "TransparentCutout" "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest+10" }

        Pass
        {
            Name "Pintura"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _Skin, _Hair, _Eyes;
            CBUFFER_END
            #include "Tinta.hlsl"

            struct Vertex { float4 position : POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; };
            struct Pixel { float4 position : SV_POSITION; float2 uv : TEXCOORD0; float3 world : TEXCOORD1; half2 fog : TEXCOORD2; };

            Pixel Vert(Vertex v)
            {
                Pixel o;
                o.world = TransformObjectToWorld(v.position.xyz);
                o.position = TransformWorldToHClip(o.world);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.fog = half2(ComputeFogFactor(o.position.z), v.color.b);
                return o;
            }

            half4 Frag(Pixel i) : SV_Target
            {
                half4 paint = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                clip(paint.a - 0.02);
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.world));
                half3 light = Soft(SampleSH(half3(0, 1, 0)) * 1.25 + sun.color * 0.50) * lerp(half3(0.80, 0.70, 0.66), 1, smoothstep(0.35, 0.65, sun.shadowAttenuation));
                return half4(MixFog(Dye(paint.rgb, i.fog.y) * light, i.fog.x), paint.a);
            }
            ENDHLSL
        }
    }
}
