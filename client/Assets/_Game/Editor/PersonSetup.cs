using System.Collections.Generic;
using System.IO;
using System.Linq;
using Gehena.Client.World;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace Gehena.Client.Editor
{
    /// <summary>Ajustes de importação do modelo das pessoas. As fontes ficam fora do repositório; ver docs/ASSETS.md.</summary>
    public sealed class PersonImport : AssetPostprocessor
    {
        private static readonly string[] Loops = { "parado", "parado_armado", "andar", "correr", "conjurar", "conjurar_alto", "conjurar_baixo", "defender", "aprendiz_guarda",
            "parado_cajado", "andar_armado", "correr_armado", "sentado_aprendiz", "sentado_espadachim", "sentado_mago", "sentado_clerigo", "sentado_arqueiro",
            "escudo_guarda", "escudo_andar", "escudo_correr", "lamina_guarda", "faca_guarda", "machado_guarda", "montante_guarda", "montante_andar", "montante_correr",
            "cajado_guarda", "cajado_andar", "cajado_correr", "cajado_conjurar", "varinha_guarda", "varinha_andar", "varinha_correr", "varinha_conjurar", "adaga_guarda", "adaga_andar", "adaga_correr", "adaga_conjurar",
            "cetro_guarda", "cetro_andar", "cetro_correr", "cetro_conjurar", "martelo_guarda", "martelo_andar", "martelo_correr", "martelo_conjurar", "escudo_martelo_guarda", "escudo_martelo_conjurar",
            "arco_guarda", "arco_andar", "arco_correr", "arcada_guarda", "arcada_andar", "arcada_correr", "mateira_guarda", "mateira_andar", "mateira_correr" };
        private bool Mine => assetPath.StartsWith(PersonSetup.Folder);

        public override uint GetVersion() => 19;

        private void OnPreprocessModel()
        {
            if (!Mine) return;
            var m = (ModelImporter)assetImporter;
            m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
            m.materialImportMode = ModelImporterMaterialImportMode.None; m.isReadable = true; m.optimizeBones = false;
            m.importTangents = ModelImporterTangents.None; m.importBlendShapes = true; m.importBlendShapeNormals = ModelImporterNormals.None; m.importCameras = m.importLights = false;
            m.animationCompression = ModelImporterAnimationCompression.Optimal; m.animationRotationError = 0.2f; m.animationPositionError = 0.2f;
        }

        private void OnPreprocessAnimation()
        {
            if (!Mine) return;
            var m = (ModelImporter)assetImporter; var clips = m.defaultClipAnimations;
            foreach (var c in clips) { c.name = c.takeName.Split('|').Last(); c.loopTime = Loops.Contains(c.name); }
            m.clipAnimations = clips;
        }

        /// <summary>A Unity deixa o esqueleto no primeiro quadro de uma animação. O repouso verdadeiro está nas malhas.</summary>
        private void OnPostprocessModel(GameObject model)
        {
            if (!Mine) return;
            var rest = new Dictionary<Transform, Matrix4x4>();
            foreach (var piece in model.GetComponentsInChildren<SkinnedMeshRenderer>(true))
                for (int i = 0; i < piece.bones.Length; i++) rest[piece.bones[i]] = piece.transform.localToWorldMatrix * piece.sharedMesh.bindposes[i].inverse;
            foreach (var bone in model.GetComponentsInChildren<Transform>(true))
                if (rest.TryGetValue(bone, out var at)) bone.SetPositionAndRotation(at.GetColumn(3), at.rotation);
        }

        private void OnPreprocessTexture()
        {
            if (!Mine) return;
            var t = (TextureImporter)assetImporter;
            t.sRGBTexture = !assetPath.EndsWith("pincel.png");
            t.mipmapEnabled = true; t.alphaSource = TextureImporterAlphaSource.FromInput; t.alphaIsTransparency = false; t.streamingMipmaps = false; t.anisoLevel = 4; t.textureCompression = TextureImporterCompression.CompressedHQ; t.maxTextureSize = 4096;
        }
    }

    public static class PersonSetup
    {
        public const string Folder = "Assets/_Game/Art/Pessoa";

        /// <param name="who">"m" ou "f": qual dos dois corpos.</param>
        public static PersonArt Create(string who)
        {
            var clips = AssetDatabase.LoadAllAssetsAtPath(Model(who)).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToDictionary(c => c.name);
            string path = $"{Folder}/Pessoa_{who}.asset";
            var art = AssetDatabase.LoadAssetAtPath<PersonArt>(path);
            if (art == null) { art = ScriptableObject.CreateInstance<PersonArt>(); AssetDatabase.CreateAsset(art, path); }
            art.Model = AssetDatabase.LoadAssetAtPath<GameObject>(Model(who));
            art.Motions = Motions(who, clips);
            art.Body = Paint("Corpo_" + who, "pessoa_" + who, "Gehena/Pessoa");
            art.Face = Paint("Olhos_" + who, "pessoa_" + who, "Gehena/Olhos");
            art.Weapons = Paint("Armas", "pessoa_armas", "Gehena/Pessoa");
            art.Expressions = AssetDatabase.LoadAssetAtPath<TextAsset>(Folder + "/pessoa_expressoes.txt");
            art.Grips = new[] { Grip(who, "sacar", 0.17f, "hips", "handslot.r", clips), Grip(who, "adaga_sacar", 0.17f, "hips", "handslot.r", clips) };
            Measures(art, File.ReadAllLines($"{Folder}/pessoa_{who}_medidas.txt"));
            EditorUtility.SetDirty(art);
            return art;
        }

        /// <summary>Onde a mão está quando fecha no cabo da arma guardada: é ali que a arma fica.</summary>
        private static PersonArt.Grip Grip(string who, string motion, float at, string on, string hand, Dictionary<string, AnimationClip> clips)
        {
            var body = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Model(who)));
            clips[motion].SampleAnimation(body, at);
            var bones = body.GetComponentsInChildren<Transform>(true);
            Transform holder = bones.First(b => b.name == on), slot = bones.First(b => b.name == hand);
            var grip = new PersonArt.Grip { Motion = motion, Position = holder.InverseTransformPoint(slot.position), Rotation = Quaternion.Inverse(holder.rotation) * slot.rotation };
            Object.DestroyImmediate(body);
            return grip;
        }

        private static string Model(string who) => $"{Folder}/pessoa_{who}.fbx";

        /// <summary>O que muda de um corpo para o outro, medido no Blender por exporta.py.</summary>
        private static void Measures(PersonArt art, string[] lines)
        {
            var locks = new List<PersonArt.Lock>(); var balls = new List<PersonArt.Ball>();
            foreach (var part in lines.Select(l => l.Trim().Split(' ')).Where(p => p.Length > 1))
            {
                float N(int i) => float.Parse(part[i], System.Globalization.CultureInfo.InvariantCulture);
                Vector3 At(int i) => new Vector3(N(i), N(i + 1), N(i + 2));
                switch (part[0])
                {
                    case "altura": art.Tall = N(1); break;
                    case "andar": art.WalkPace = N(1); break;
                    case "correr": art.RunPace = N(1); break;
                    case "escudo_costas": art.ShieldBack = At(1); break;
                    case "montante_costas": art.LongBack = At(1); break;
                    case "cajado_costas": art.StaffBack = At(1); break;
                    case "arco_costas": art.BowBack = At(1); break;
                    case "mecha": locks.Add(new PersonArt.Lock { Bone = part[1], End = At(2) }); break;
                    case "esfera": balls.Add(new PersonArt.Ball { Bone = part[1], At = At(2), Radius = N(5) }); break;
                    default: throw new InvalidDataException("Medida desconhecida: " + part[0]);
                }
            }
            art.Locks = locks.ToArray(); art.Balls = balls.ToArray();
        }

        private static Material Paint(string name, string texture, string shader)
        {
            string path = $"{Folder}/{name}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null) { m = new Material(Shader.Find(shader)); AssetDatabase.CreateAsset(m, path); }
            m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Folder}/{texture}.png"));
            m.SetTexture("_Brush", AssetDatabase.LoadAssetAtPath<Texture2D>(Folder + "/pessoa_pincel.png"));
            var pattern = m.shader;
            foreach (string p in new[] { "_Limit", "_Edge", "_Width", "_Pixels" }) if (pattern.FindPropertyIndex(p) is var i && i >= 0) m.SetFloat(p, pattern.GetPropertyDefaultFloatValue(i));
            if (name == "Armas") { m.SetFloat("_Limit", -0.16f); m.SetFloat("_Edge", 0.07f); }      // metal fica mais limpo de sombra
            EditorUtility.SetDirty(m);
            return m;
        }

        /// <summary>Duas camadas: o corpo todo, e só da cintura para cima, para golpear andando. O código escolhe o movimento pelo nome.</summary>
        private static AnimatorController Motions(string who, Dictionary<string, AnimationClip> clips)
        {
            string path = $"{Folder}/Movimentos_{who}.controller";
            if (File.Exists(path)) AssetDatabase.DeleteAsset(path);
            var c = AnimatorController.CreateAnimatorControllerAtPath(path);
            c.AddParameter("Passo", AnimatorControllerParameterType.Float);
            Fill(c.layers[0].stateMachine, clips, "parado");

            var model = AssetDatabase.LoadAssetAtPath<GameObject>(Model(who));
            var mask = new AvatarMask { name = "Cintura para cima" };
            mask.AddTransformPath(model.transform);
            for (int i = 0; i < mask.transformCount; i++) mask.SetTransformActive(i, mask.GetTransformPath(i).Split('/').Contains("spine"));
            var machine = new AnimatorStateMachine { name = "Cima", hideFlags = HideFlags.HideInHierarchy };
            AssetDatabase.AddObjectToAsset(mask, c); AssetDatabase.AddObjectToAsset(machine, c);
            c.AddLayer(new AnimatorControllerLayer { name = "Cima", avatarMask = mask, defaultWeight = 0, stateMachine = machine });
            machine.defaultState = machine.AddState("nada");
            Fill(machine, clips, null);
            return c;
        }

        private static void Fill(AnimatorStateMachine machine, Dictionary<string, AnimationClip> clips, string first)
        {
            foreach (var clip in clips.Values.OrderBy(x => x.name))
            {
                var s = machine.AddState(clip.name); s.motion = clip;
                if (clip.name.StartsWith("andar") || clip.name.StartsWith("correr") || clip.name.EndsWith("_andar") || clip.name.EndsWith("_correr")) { s.speedParameterActive = true; s.speedParameter = "Passo"; }
                if (clip.name == first) machine.defaultState = s;
            }
        }
    }
}
