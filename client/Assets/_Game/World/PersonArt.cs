using System.Collections.Generic;
using System.Linq;
using Gehena.Rules;
using UnityEngine;

namespace Gehena.Client.World
{
    public static class FaceNames
    {
        private static readonly string[] Names = { "neutro", "esforço", "dor", "alegria", "caído", "olhos fechados", "bravo", "triste", "surpreso", "desconfiado", "sono", "bocejo", "grito" };
        public static string Label(this Face face) => Names[(int)face];
    }

    public enum Face { Neutral, Effort, Pain, Joy, Fallen, Blink, Angry, Sad, Surprised, Wary, Sleepy, Yawn, Shout }

    /// <summary>
    /// O modelo das pessoas de um dos sexos: um esqueleto e muitas peças (corpo, cabelos, roupas). As peças vestidas são juntadas
    /// numa malha só, uma vez por penteado, para uma multidão custar pouco. As cores entram no material.
    /// </summary>
    [CreateAssetMenu(menuName = "Gehena/Pessoa")]
    public sealed class PersonArt : ScriptableObject
    {
        public GameObject Model;
        public RuntimeAnimatorController Motions;
        /// <summary>Pele, cabelo e roupa; e o que vai pintado por cima, sem sombra: olhos, boca, sobrancelhas e a raiz do cabelo na nuca.</summary>
        public Material Body, Face;
        public Material Weapons;
        /// <summary>A expressão ao longo de cada movimento: uma linha por instante, com movimento, segundo e pesos.</summary>
        public TextAsset Expressions;
        /// <summary>Lugar da mão, a partir do osso que carrega a arma guardada, no instante de cada saque em que ela pega o cabo.</summary>
        public Grip[] Grips;
        [System.Serializable] public struct Grip { public string Motion; public Vector3 Position; public Quaternion Rotation; }

        /// <summary>Do chão ao alto da cabeça, sem o cabelo, e a velocidade em que os pés não escorregam em cada passada.</summary>
        public float Tall, WalkPace, RunPace;
        /// <summary>Onde ficam o escudo, a espada de duas mãos, o cajado e o arco nas costas deste corpo, na pose de repouso.</summary>
        public Vector3 ShieldBack, LongBack, StaffBack, BowBack;
        /// <summary>As pontas dos ossos do cabelo comprido, da raiz para baixo, e as bolas do corpo em que ele encosta. Tudo na pose de repouso.</summary>
        public Lock[] Locks;
        public Ball[] Balls;
        [System.Serializable] public struct Lock { public string Bone; public Vector3 End; }
        [System.Serializable] public struct Ball { public string Bone; public Vector3 At; public float Radius; }

        /// <summary>As expressões, como movimentos do rosto, na ordem de <see cref="Face"/>. O neutro é o rosto em repouso.</summary>
        public static readonly string[] Moods = { "", "esforco", "dor", "alegria", "caido", "piscando", "bravo", "triste", "surpreso", "desconfiado", "sono", "bocejo", "grito" };

        /// <summary>A forma do tronco cheio de ar, na pele e na roupa. Cheia, é a de um bocejo.</summary>
        public const string Air = "ar";

        /// <summary>O corpo base, de regata e short, até as roupas e os cabelos ficarem prontos.</summary>
        private static readonly string[] Base = { "Pele", "Rosto", "Olhos", "Nuca", "Regata", "Short" }, Overlay = { "Olhos", "Nuca" };
        private static readonly int SkinColor = Shader.PropertyToID("_Skin"), HairColor = Shader.PropertyToID("_Hair"), EyeColor = Shader.PropertyToID("_Eyes");

        private readonly Dictionary<int, Material[]> _paints = new Dictionary<int, Material[]>();

        private readonly Dictionary<string, Mesh> _dressed = new Dictionary<string, Mesh>(), _weapons = new Dictionary<string, Mesh>();
        private GameObject _skeleton;
        private Dictionary<int, float> _seconds;
        private Dictionary<int, List<(float At, float[] Moods)>> _faces;

        /// <summary>Duração de um movimento, pelo código do nome.</summary>
        public float Seconds(int motion)
        {
            if (_seconds == null) { _seconds = new Dictionary<int, float>(); foreach (var c in Motions.animationClips) _seconds[Animator.StringToHash(c.name)] = c.length; }
            return _seconds.TryGetValue(motion, out float s) ? s : 0;
        }

        /// <summary>Expressões do rosto num instante do movimento. Falso, com tudo em zero, se ele não tem nenhuma.</summary>
        public bool MoodsAt(int motion, float at, float[] into)
        {
            if (_faces == null) ReadFaces();
            System.Array.Clear(into, 0, into.Length);
            if (!_faces.TryGetValue(motion, out var keys)) return false;
            int i = 0;
            while (i < keys.Count - 1 && keys[i + 1].At <= at) i++;
            var a = keys[i]; var b = keys[Mathf.Min(i + 1, keys.Count - 1)];
            float t = b.At > a.At ? Mathf.SmoothStep(0, 1, (at - a.At) / (b.At - a.At)) : 0;
            for (int m = 1; m < into.Length; m++) into[m] = Mathf.Lerp(a.Moods[m], b.Moods[m], t);
            return true;
        }

        private void ReadFaces()
        {
            _faces = new Dictionary<int, List<(float, float[])>>();
            foreach (string line in Expressions.text.Split('\n'))
            {
                var part = line.Trim().Split(' ');
                if (part.Length < 2) continue;
                var moods = new float[Moods.Length];
                foreach (string pair in part.Length > 2 ? part[2].Split(',') : new string[0])
                {
                    var p = pair.Split('='); int mood = System.Array.IndexOf(Moods, p[0]);
                    if (mood < 1) Debug.LogError("Expressão desconhecida: " + line); else moods[mood] = float.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture);
                }
                int motion = Animator.StringToHash(part[0]);
                if (!_faces.TryGetValue(motion, out var keys)) _faces[motion] = keys = new List<(float, float[])>();
                keys.Add((float.Parse(part[1], System.Globalization.CultureInfo.InvariantCulture), moods));
            }
        }

        /// <summary>Uma pessoa nova, na pose de repouso, ainda sem malha: falta <see cref="Wear"/>.</summary>
        public (Animator Animator, SkinnedMeshRenderer Skin) Make(Transform parent)
        {
            if (_skeleton == null) MakeSkeleton();
            var go = Instantiate(_skeleton, parent, false);
            go.name = "Pessoa";
            var skin = new GameObject("Malha").AddComponent<SkinnedMeshRenderer>();
            skin.transform.SetParent(go.transform, false);
            skin.bones = go.GetComponentsInChildren<Transform>(true).Where(t => t != skin.transform).ToArray(); skin.rootBone = go.transform;
            skin.localBounds = new Bounds(new Vector3(0, 0.9f, 0), new Vector3(2.4f, 2.4f, 2.4f));
            skin.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; skin.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            go.SetActive(true);
            return (go.GetComponent<Animator>(), skin);
        }

        /// <summary>As malhas de um penteado, com o corpo e a roupa.</summary>
        /// <returns>Far é a mesma pessoa com menos triângulos, para a distância normal do jogo; usa os mesmos ossos e expressões.</returns>
        public (Mesh Near, Mesh Far) Wear(int hair)
        {
            if (_skeleton == null) MakeSkeleton();
            var pieces = Base.Append("Cabelo" + hair).ToArray();
            return (Dress(pieces), Dress(System.Array.ConvertAll(pieces, Lighter)));
        }

        /// <summary>Os dois materiais nas cores de uma pessoa. Quem tem as mesmas cores divide os mesmos.</summary>
        public Material[] Paint(Look look)
        {
            int key = new Look(false, look.Skin, look.Eyes, 0, look.HairColor).Pack();
            if (_paints.TryGetValue(key, out var pair) && pair[0] != null) return pair;
            pair = new[] { new Material(Body), new Material(Face) };
            foreach (var m in pair)
            {
                m.hideFlags = HideFlags.HideAndDontSave;
                m.SetVector(SkinColor, Rgb(Look.Skins[look.Skin])); m.SetVector(HairColor, Rgb(Look.HairColors[look.HairColor])); m.SetVector(EyeColor, Rgb(Look.EyeColors[look.Eyes]));
            }
            return _paints[key] = pair;
        }

        /// <summary>Como está escrita, sem passar para o espaço linear: o sombreador mistura as cores como numa pintura.</summary>
        private static Vector4 Rgb(Shade s) => new Vector4((s.Rgb >> 16 & 255) / 255f, (s.Rgb >> 8 & 255) / 255f, (s.Rgb & 255) / 255f, 1);

        /// <summary>A versão leve de uma peça, se ela tiver uma.</summary>
        private string Lighter(string piece) => Model.GetComponentsInChildren<SkinnedMeshRenderer>(true).Any(p => p.name == piece + "Longe") ? piece + "Longe" : piece;

        private void MakeSkeleton()
        {
            _dressed.Clear(); _weapons.Clear(); _paints.Clear();
            _skeleton = Instantiate(Model);
            _skeleton.name = "Esqueleto de pessoa"; _skeleton.SetActive(false); _skeleton.hideFlags = HideFlags.HideAndDontSave;
            foreach (var piece in _skeleton.GetComponentsInChildren<SkinnedMeshRenderer>(true)) DestroyImmediate(piece.gameObject);
            var animator = _skeleton.GetComponent<Animator>();
            if (animator == null) animator = _skeleton.AddComponent<Animator>();
            animator.runtimeAnimatorController = Motions; animator.applyRootMotion = false; animator.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
        }

        private Mesh Dress(string[] pieces)
        {
            string key = string.Join(",", pieces);
            if (_dressed.TryGetValue(key, out var mesh) && mesh != null) return mesh;

            var bones = _skeleton.GetComponentsInChildren<Transform>(true);
            var index = new Dictionary<string, int>();
            for (int i = 0; i < bones.Length; i++) index[bones[i].name] = i;
            var positions = new List<Vector3>(); var normals = new List<Vector3>(); var uvs = new List<Vector2>(); var weights = new List<BoneWeight>(); var ink = new List<Color32>(); var lines = new List<Vector4>();
            var faces = new List<(SkinnedMeshRenderer Piece, int Start)>(); var air = new List<Vector3>();
            var triangles = new[] { new List<int>(), new List<int>() };
            foreach (var piece in Model.GetComponentsInChildren<SkinnedMeshRenderer>(true).Where(p => pieces.Contains(p.name)))
            {
                var from = piece.sharedMesh; int start = positions.Count, over = System.Array.Exists(Overlay, o => piece.name.StartsWith(o)) ? 1 : 0;
                var points = from.vertices; var sides = from.normals;
                var toModel = Model.transform.worldToLocalMatrix * piece.transform.localToWorldMatrix;
                foreach (var p in points) positions.Add(toModel.MultiplyPoint3x4(p));
                foreach (var n in sides) normals.Add(toModel.MultiplyVector(n).normalized);
                foreach (var n in Outward(points, from.triangles)) { var d = toModel.MultiplyVector(n).normalized; lines.Add(new Vector4(d.x, d.y, d.z, 1)); }
                int lungs = from.GetBlendShapeIndex(Air); var fill = new Vector3[points.Length];
                if (lungs >= 0) from.GetBlendShapeFrameVertices(lungs, 0, fill, null, null);
                foreach (var f in fill) air.Add(toModel.MultiplyVector(f));
                uvs.AddRange(from.uv);
                if (from.GetBlendShapeIndex(Moods[1]) >= 0) faces.Add((piece, start));
                ink.AddRange(from.colors32.Length == points.Length ? from.colors32 : Enumerable.Repeat(new Color32(255, 255, 255, 255), points.Length));
                for (int i = 0; i < piece.bones.Length; i++)
                    if ((piece.bones[i].localToWorldMatrix * from.bindposes[i]).MultiplyPoint3x4(points[0]) is var at && (at - piece.transform.TransformPoint(points[0])).magnitude > 0.002f)
                    { Debug.LogError($"{piece.name}: o esqueleto não está na pose de repouso, no osso {piece.bones[i].name}"); break; }
                var map = piece.bones.Select(b => index[b.name]).ToArray();
                foreach (var w in from.boneWeights)
                    weights.Add(new BoneWeight
                    {
                        boneIndex0 = map[w.boneIndex0], weight0 = w.weight0, boneIndex1 = map[w.boneIndex1], weight1 = w.weight1,
                        boneIndex2 = map[w.boneIndex2], weight2 = w.weight2, boneIndex3 = map[w.boneIndex3], weight3 = w.weight3
                    });
                foreach (int t in from.triangles) triangles[over].Add(start + t);
            }
            mesh = new Mesh { name = key, subMeshCount = 2 };
            mesh.SetVertices(positions); mesh.SetNormals(normals); mesh.SetTangents(lines); mesh.SetUVs(0, uvs); mesh.SetUVs(1, positions); mesh.SetColors(ink);
            mesh.SetTriangles(triangles[0], 0); mesh.SetTriangles(triangles[1], 1);
            mesh.boneWeights = weights.ToArray();
            mesh.bindposes = bones.Select(b => b.worldToLocalMatrix * _skeleton.transform.localToWorldMatrix).ToArray();
            Express(mesh, faces, positions.Count);
            mesh.AddBlendShapeFrame(Air, 100, air.ToArray(), null, null);      // sempre a última forma
            mesh.UploadMeshData(true);
            return _dressed[key] = mesh;
        }

        /// <summary>Uma arma do modelo, já no lugar certo em relação ao osso da mão que a segura.</summary>
        public GameObject Hold(string weapon, System.Func<string, Transform> bone)
        {
            var piece = Model.GetComponentsInChildren<SkinnedMeshRenderer>(true).First(p => p.name == weapon);
            var from = piece.sharedMesh; int at = from.boneWeights[0].boneIndex0;
            if (!_weapons.TryGetValue(weapon, out var mesh) || mesh == null)
            {
                var toHand = from.bindposes[at]; var toModel = Model.transform.worldToLocalMatrix * piece.transform.localToWorldMatrix;
                var points = from.vertices; var lines = new List<Vector4>();
                foreach (var n in Outward(points, from.triangles)) { var d = toHand.MultiplyVector(n).normalized; lines.Add(new Vector4(d.x, d.y, d.z, 1)); }
                mesh = new Mesh { name = weapon };
                mesh.SetVertices(points.Select(p => toHand.MultiplyPoint3x4(p)).ToList()); mesh.SetNormals(from.normals.Select(n => toHand.MultiplyVector(n).normalized).ToList());
                mesh.SetTangents(lines); mesh.SetUVs(0, from.uv.ToList()); mesh.SetUVs(1, points.Select(p => toModel.MultiplyPoint3x4(p)).ToList()); mesh.SetColors(from.colors32);
                mesh.SetTriangles(from.triangles, 0); mesh.RecalculateBounds();
                for (int i = 0; i < from.blendShapeCount; i++)
                {
                    var moved = new Vector3[points.Length]; from.GetBlendShapeFrameVertices(i, 0, moved, null, null);
                    mesh.AddBlendShapeFrame(from.GetBlendShapeName(i), 100, moved.Select(m => toHand.MultiplyVector(m)).ToArray(), null, null);
                }
                // Quem muda de forma é desenhado como pele, e pele sem osso não aparece: o osso é a própria peça.
                if (from.blendShapeCount > 0) { mesh.boneWeights = Enumerable.Repeat(new BoneWeight { weight0 = 1 }, points.Length).ToArray(); mesh.bindposes = new[] { Matrix4x4.identity }; }
                mesh.UploadMeshData(true);
                _weapons[weapon] = mesh;
            }
            var go = new GameObject(weapon);
            go.transform.SetParent(bone(piece.bones[at].name), false);
            Renderer r;
            // O arco muda de forma quando a corda é puxada; o resto é rígido.
            if (mesh.blendShapeCount > 0) { var soft = go.AddComponent<SkinnedMeshRenderer>(); soft.sharedMesh = mesh; soft.bones = new[] { go.transform }; soft.rootBone = go.transform; soft.localBounds = new Bounds(mesh.bounds.center, mesh.bounds.size + Vector3.one * 1.1f); r = soft; }
            else { go.AddComponent<MeshFilter>().sharedMesh = mesh; r = go.AddComponent<MeshRenderer>(); }
            r.sharedMaterial = Weapons;
            r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            return go;
        }

        /// <summary>
        /// Para onde o contorno cresce: a direção verdadeira da superfície, igual em pontos que dividem o mesmo lugar, senão a linha rasga.
        /// A normal comum não serve, porque a do rosto é arredondada de propósito. Vai no lugar da tangente, que acompanha os ossos.
        /// </summary>
        private static Vector3[] Outward(Vector3[] points, int[] triangles)
        {
            var place = new Dictionary<Vector3Int, int>(); var of = new int[points.Length]; var sum = new List<Vector3>();
            for (int i = 0; i < points.Length; i++)
            {
                var key = Vector3Int.RoundToInt(points[i] * 1e5f);
                if (!place.TryGetValue(key, out of[i])) { place[key] = of[i] = sum.Count; sum.Add(Vector3.zero); }
            }
            for (int t = 0; t < triangles.Length; t += 3)
            {
                Vector3 a = points[triangles[t]], b = points[triangles[t + 1]], c = points[triangles[t + 2]], n = Vector3.Cross((b - a) * 100, (c - a) * 100).normalized;
                sum[of[triangles[t]]] += n * Vector3.Angle(b - a, c - a); sum[of[triangles[t + 1]]] += n * Vector3.Angle(c - b, a - b); sum[of[triangles[t + 2]]] += n * Vector3.Angle(a - c, b - c);
            }
            return of.Select(i => sum[i]).ToArray();
        }

        /// <summary>
        /// Leva as expressões para a malha juntada, na ordem de <see cref="Face"/> sem o neutro. As normais não mudam:
        /// a sombra de anime continua limpa com a boca aberta.
        /// </summary>
        private void Express(Mesh mesh, List<(SkinnedMeshRenderer Piece, int Start)> faces, int count)
        {
            var all = new Vector3[count];
            foreach (string mood in Moods.Skip(1))
            {
                foreach (var (face, start) in faces)
                {
                    var from = face.sharedMesh; var toModel = Model.transform.worldToLocalMatrix * face.transform.localToWorldMatrix; var moved = new Vector3[from.vertexCount];
                    int shape = from.GetBlendShapeIndex(mood);
                    if (shape < 0) { Debug.LogError($"Falta a expressão {mood} em {face.name}"); continue; }
                    from.GetBlendShapeFrameVertices(shape, 0, moved, null, null);
                    for (int i = 0; i < moved.Length; i++) all[start + i] = toModel.MultiplyVector(moved[i]);
                }
                mesh.AddBlendShapeFrame(mood, 100, all, null, null);
            }
        }
    }
}
