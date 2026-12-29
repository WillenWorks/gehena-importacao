// Desenho de ilustração antiga: três tons de tinta com beirada de pincel, sombra de contato e linha fina na cor escura do lugar.
// Cor de cada ponto da malha: R = grossura da linha, G = sombra de contato (1 = aberto), B = o que o lugar é, A = claridade própria.
// O que o lugar é diz qual cor da pessoa entra: 0 nenhuma, 0,25 pele, 0,5 cabelo, 0,75 íris, 1 rosto. As contas estão em Tinta.hlsl.
// O contorno é a mesma malha, virada do avesso e um pouco maior. A tangente guarda para onde ele cresce.
Shader "Gehena/Pessoa"
{
    Properties
    {
        [MainTexture] _BaseMap ("Pintura", 2D) = "white" {}
        [NoScaleOffset] _Brush ("Pincel: manchas, traços, manchas grandes", 2D) = "gray" {}
        _Skin ("Pele", Vector) = (0.922, 0.765, 0.635, 1)
        _Hair ("Cabelo e sobrancelhas", Vector) = (0.404, 0.282, 0.212, 1)
        _Eyes ("Olhos", Vector) = (0.502, 0.322, 0.180, 1)
        _Edge ("Beirada irregular da sombra", Range(0, 0.5)) = 0.05
        _Limit ("Onde a sombra começa", Range(-1, 1)) = 0
        _Width ("Contorno mínimo, em metros", Float) = 0.0047
        _Pixels ("Contorno, em pixels da tela", Float) = 1.05
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_Brush); SAMPLER(sampler_Brush);
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4 _Skin, _Hair, _Eyes;
            float _Limit, _Edge, _Width, _Pixels;
        CBUFFER_END

        struct Vertex { float4 position : POSITION; float3 normal : NORMAL; float4 outward : TANGENT; float2 uv : TEXCOORD0; float3 rest : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };

        #include "Tinta.hlsl"
        ENDHLSL

        Pass
        {
            Name "Pintura"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog

            struct Pixel { float4 position : SV_POSITION; float2 uv : TEXCOORD0; float3 world : TEXCOORD1; half3 normal : TEXCOORD2; half fog : TEXCOORD3; float2 brush : TEXCOORD4; half4 mark : TEXCOORD5; };

            Pixel Vert(Vertex v)
            {
                Pixel o;
                o.world = TransformObjectToWorld(v.position.xyz);
                o.position = TransformWorldToHClip(o.world);
                o.normal = TransformObjectToWorldNormal(v.normal);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.fog = ComputeFogFactor(o.position.z);
                // O pincel fica preso à pessoa em repouso: não escorrega quando ela se mexe.
                o.brush = float2(v.rest.x + v.rest.z * 0.5, v.rest.y + v.rest.z * 0.3) * 2.6;
                o.mark = half4(v.color.g, v.color.b, v.color.a * 1.25, 0);
                return o;
            }

            half4 Frag(Pixel i) : SV_Target
            {
                half3 n = normalize(i.normal);
                half3 paint = Dye(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb, i.mark.y);
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.world));
                half3 brush = SAMPLE_TEXTURE2D(_Brush, sampler_Brush, i.brush).rgb;
                half limit = _Limit - (i.mark.y > 0.875 ? 0.16 : i.mark.y > 0.375 && i.mark.y < 0.625 ? 0.05 : 0);      // o rosto fica mais limpo de sombra
                half open = smoothstep(0.35, 0.65, sun.shadowAttenuation);
                half side = dot(n, sun.direction) + (brush.r - 0.5) * _Edge - (1 - i.mark.x) * 0.75;
                half lit = smoothstep(limit + 0.16, limit + 0.30, side) * open, mid = smoothstep(limit - 0.10, limit - 0.02, side) * lerp(0.45, 1, open);
                half3 tone = lerp(lerp(half3(0.47, 0.345, 0.33), half3(0.80, 0.655, 0.575), mid), half3(1, 1, 1), lit);
                half dry = 1 - (0.5 - brush.g) * (1 - lit) * 0.22;             // traços de pena só na sombra
                paint *= (i.mark.z + (brush.b - 0.5) * 0.16) * dry * (0.65 + 0.35 * i.mark.x);
                half3 light = Soft(SampleSH(half3(0, 1, 0)) * 1.25 + sun.color * 0.50) * tone;
                #if defined(_ADDITIONAL_LIGHTS)
                uint count = GetAdditionalLightsCount();
                for (uint k = 0u; k < count; k++)
                {
                    Light lamp = GetAdditionalLight(k, i.world);
                    light += lamp.color * min(lamp.distanceAttenuation, 0.05) * smoothstep(-0.05, 0.05, dot(n, lamp.direction)) * 0.5;
                }
                #endif
                return half4(MixFog(paint * light, i.fog), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "Contorno"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            Cull Front
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog

            struct Pixel { float4 position : SV_POSITION; float2 uv : TEXCOORD0; half2 fog : TEXCOORD1; };

            Pixel Vert(Vertex v)
            {
                Pixel o;
                float3 world = TransformObjectToWorld(v.position.xyz);
                // De longe a linha engrossa até valer pelo menos um pixel: sem isso ela pisca.
                float away = dot(world - GetCameraPositionWS(), -UNITY_MATRIX_V[2].xyz);
                float pixel = 2 * away / (abs(UNITY_MATRIX_P[1][1]) * _ScreenParams.y);
                float wide = clamp(_Pixels * pixel, _Width, _Width * 2.6);
                // O cabelo tem muitas mechas: de longe a linha não pode engrossar, senão elas viram um borrão.
                if (v.color.b > 0.375 && v.color.b < 0.625) wide = min(wide, _Width * 1.2) * 0.7;
                world += TransformObjectToWorldDir(v.outward.xyz) * wide * v.color.r;
                o.position = TransformWorldToHClip(world);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.fog = half2(ComputeFogFactor(o.position.z), v.color.b);
                return o;
            }

            half4 Frag(Pixel i) : SV_Target
            {
                half3 paint = Dye(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb, i.fog.y);
                return half4(MixFog(lerp(paint * half3(0.20, 0.15, 0.14), half3(0.030, 0.013, 0.011), 0.5) * 0.7, i.fog.x), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "Sombra"
            Tags { "LightMode" = "ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;

            float4 Vert(Vertex v) : SV_POSITION
            {
                float4 p = TransformWorldToHClip(ApplyShadowBias(TransformObjectToWorld(v.position.xyz), TransformObjectToWorldNormal(v.normal), _LightDirection));
                return ApplyShadowClamping(p);
            }
            half4 Frag() : SV_Target { return 0; }
            ENDHLSL
        }

        Pass
        {
            Name "Profundidade"
            Tags { "LightMode" = "DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            float4 Vert(Vertex v) : SV_POSITION { return TransformObjectToHClip(v.position.xyz); }
            half4 Frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
