using System.IO;
using System.Linq;
using Gehena.Client.Core;
using Gehena.Client.UI;
using Gehena.Client.World;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;

namespace Gehena.Client.Editor
{
    /// <summary>Recria do zero os ajustes, a paleta e a cena provisória, e gera o jogo.</summary>
    public static class ProjectSetup
    {
        private const string Art = "Assets/_Game/Art/Greybox", Settings = "Assets/_Game/Settings", ScenePath = "Assets/_Game/Jogo.unity";

        [MenuItem("Gehena/Recriar cena provisória")]
        public static void Create()
        {
            Directory.CreateDirectory(Art); Directory.CreateDirectory(Settings);
            AssetDatabase.Refresh();

            var renderer = Asset<UniversalRendererData>(Settings + "/Renderer.asset");
            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(Settings + "/URP.asset");
            if (pipeline == null) { pipeline = UniversalRenderPipelineAsset.Create(renderer); AssetDatabase.CreateAsset(pipeline, Settings + "/URP.asset"); }
            pipeline.shadowDistance = 60; pipeline.msaaSampleCount = 4; pipeline.supportsHDR = true;
            EditorUtility.SetDirty(pipeline);
            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;

            PlayerSettings.companyName = "WillenWorks"; PlayerSettings.productName = "Gehena";
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.meshDeformation = MeshDeformation.GPUBatched;     // na CPU, uma multidão de pessoas custa o dobro
            // Ligadas, a Unity 6000.6.3f1 cai às vezes quando a primeira pessoa aparece (ShaderVariantMonitor); desligadas, a velocidade é a mesma.
            PlayerSettings.graphicsJobs = false;
            PlayerSettings.defaultScreenWidth = 1280; PlayerSettings.defaultScreenHeight = 720;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed; PlayerSettings.resizableWindow = true;
            PlayerSettings.runInBackground = true;
            // 1 = Input System. Sem isto, teclado e mouse não chegam ao jogo. Vale depois de reabrir a Unity.
            var player = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]);
            player.FindProperty("activeInputHandler").intValue = 1;
            player.ApplyModifiedPropertiesWithoutUndo();

            var p = Asset<GreyboxPalette>(Art + "/Paleta.asset");
            p.Floor = Paint("Chao", 0x6E614A); p.FloorAlt = Paint("ChaoClaro", 0x776A51); p.Wall = Paint("Parede", 0x3A3230);
            p.Salt = Paint("Sal", 0xB9C6CC); p.Trunk = Paint("Tronco", 0x33261E); p.Leaves = Paint("Folhas", 0x55603C);
            p.Pillar = Paint("Pilar", 0x54483C); p.Cloth = Paint("Tecido", 0x2F4C7A); p.OwnCloth = Paint("TecidoProprio", 0x8E2434);
            p.Skin = Paint("Pele", 0xC79A74); p.Flame = Paint("Chama", 0xF2B54A, 3.2f); p.Marker = Paint("Marca", 0xD9A441, 0.8f);
            p.Target = Paint("Alvo", 0x8E2434, 1.2f);
            p.FurLight = Paint("PeloClaro", 0xB7A486); p.FurRed = Paint("PeloRuivo", 0xA5532A); p.FurGrey = Paint("PeloCinza", 0x7C7F86); p.FurDark = Paint("PeloEscuro", 0x4A372B);
            p.White = Paint("Linho", 0xD9D2BF); p.Metal = Paint("Metal", 0xA9AFB8);
            p.Elements = new[]
            {
                Paint("ElementoNeutro", 0xC9C2D6, 1f), Paint("ElementoFogo", 0xE2561E, 1.6f), Paint("ElementoAgua", 0x2F78C9, 1f), Paint("ElementoGelo", 0x9BD6E8, 1f), Paint("ElementoRaio", 0xF1E05A, 2.4f),
                Paint("ElementoTerra", 0x8A6A3C), Paint("ElementoNatureza", 0x4E9A45, 0.6f), Paint("ElementoLuz", 0xFFF3C4, 2.4f), Paint("ElementoTrevas", 0x3A2450, 0.4f), Paint("ElementoPsiquico", 0xC65AB8, 1f)
            };
            p.Light = Shine();
            (p.Man, p.Woman) = (PersonSetup.Create("m"), PersonSetup.Create("f"));
            EditorUtility.SetDirty(p);

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = Rgb(0x4A5468); RenderSettings.ambientEquatorColor = Rgb(0x3B3540); RenderSettings.ambientGroundColor = Rgb(0x1E1A1C);
            RenderSettings.fog = true; RenderSettings.fogMode = FogMode.Linear; RenderSettings.fogColor = Rgb(0x15121A);
            RenderSettings.fogStartDistance = 30; RenderSettings.fogEndDistance = 75;

            var sun = new GameObject("Entardecer", typeof(Light)).GetComponent<Light>();
            sun.type = LightType.Directional; sun.color = Rgb(0xFFC58A); sun.intensity = 1.5f; sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(38, -65, 0);

            var camera = new GameObject("Câmera", typeof(Camera), typeof(AudioListener), typeof(IsoCamera));
            camera.tag = "MainCamera";
            var lens = camera.GetComponent<Camera>();
            lens.fieldOfView = 32; lens.clearFlags = CameraClearFlags.SolidColor; lens.backgroundColor = Rgb(0x15121A); lens.farClipPlane = 120;

            var game = new GameObject("Jogo", typeof(Game), typeof(ClientProof));
            var data = new SerializedObject(game.GetComponent<Game>());
            data.FindProperty("_palette").objectReferenceValue = p;
            data.FindProperty("_camera").objectReferenceValue = camera.GetComponent<IsoCamera>();
            data.ApplyModifiedPropertiesWithoutUndo();

            var panel = Asset<PanelSettings>(Settings + "/Painel.asset");
            panel.themeStyleSheet = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>("Assets/_Game/UI/Tema.tss");
            panel.scaleMode = PanelScaleMode.ScaleWithScreenSize; panel.referenceResolution = new Vector2Int(1280, 720);
            panel.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight; panel.match = 1;
            EditorUtility.SetDirty(panel);
            var ui = new GameObject("Entrada", typeof(UIDocument));
            var document = ui.GetComponent<UIDocument>();
            document.panelSettings = panel;
            document.visualTreeAsset = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>("Assets/_Game/UI/Entrada.uxml");
            var entry = new SerializedObject(ui.AddComponent<EntryScreen>());
            entry.FindProperty("_game").objectReferenceValue = game.GetComponent<Game>();
            entry.ApplyModifiedPropertiesWithoutUndo();
            foreach (var part in new Component[] { ui.AddComponent<ChatPanel>(), ui.AddComponent<WorldMenu>(), ui.AddComponent<CombatHud>(), ui.AddComponent<ProgressPanels>(), ui.AddComponent<GroupPanel>() })
            {
                var link = new SerializedObject(part);
                link.FindProperty("_game").objectReferenceValue = game.GetComponent<Game>();
                link.ApplyModifiedPropertiesWithoutUndo();
            }

            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
            Debug.Log("GEHENA: cena recriada");
        }

        [MenuItem("Gehena/Gerar jogo para Windows")]
        public static void Build()
        {
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
                locationPathName = "Build/Windows/Gehena.exe",
                target = BuildTarget.StandaloneWindows64
            });
            Debug.Log($"GEHENA: {report.summary.result}, {report.summary.totalSize / 1048576} MB, {report.summary.totalTime.TotalSeconds:0} s");
            if (Application.isBatchMode) EditorApplication.Exit(report.summary.result == BuildResult.Succeeded ? 0 : 1);
        }

        private static T Asset<T>(string path) where T : ScriptableObject
        {
            var a = AssetDatabase.LoadAssetAtPath<T>(path);
            if (a != null) return a;
            a = ScriptableObject.CreateInstance<T>();
            AssetDatabase.CreateAsset(a, path);
            return a;
        }

        private static Material Shine()
        {
            const string path = "Assets/_Game/Art/Efeitos/Luz.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null) { m = new Material(Shader.Find("Gehena/Luz")); AssetDatabase.CreateAsset(m, path); }
            return m;
        }

        private static Material Paint(string name, int rgb, float glow = 0)
        {
            string path = $"{Art}/{name}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null) { m = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m, path); }
            m.SetColor("_BaseColor", Rgb(rgb)); m.SetFloat("_Smoothness", 0.08f);
            if (glow > 0)
            {
                m.EnableKeyword("_EMISSION"); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
                m.SetColor("_EmissionColor", Rgb(rgb).linear * glow);
            }
            EditorUtility.SetDirty(m);
            return m;
        }

        private static Color Rgb(int v) => new Color32((byte)(v >> 16), (byte)(v >> 8), (byte)v, 255);
    }
}
