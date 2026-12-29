using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Gehena.Client.World
{
    /// <summary>Uma forma feita só de luz, com cor e força próprias. Todas dividem o mesmo material.</summary>
    public sealed class Glow
    {
        public enum Shape { Dart, Star, Ring, Ball }

        private static readonly Mesh[] Meshes = new Mesh[4];
        private static readonly int Color = Shader.PropertyToID("_Color"), Soft = Shader.PropertyToID("_Soft");
        private readonly MeshRenderer _renderer;
        private readonly MaterialPropertyBlock _block = new MaterialPropertyBlock();

        public Transform At { get; }

        public Glow(Shape shape, Material light, Transform parent)
        {
            var go = new GameObject("Luz"); At = go.transform; At.SetParent(parent, false);
            go.AddComponent<MeshFilter>().sharedMesh = Meshes[(int)shape] != null ? Meshes[(int)shape] : Meshes[(int)shape] = Build(shape);
            _renderer = go.AddComponent<MeshRenderer>(); _renderer.sharedMaterial = light; _renderer.enabled = false;
            _renderer.shadowCastingMode = ShadowCastingMode.Off; _renderer.receiveShadows = false;
            _renderer.lightProbeUsage = LightProbeUsage.Off; _renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
            _block.SetFloat(Soft, shape == Shape.Ball ? 1 : 0);
        }

        public void Show(Color color, float force)
        {
            _renderer.enabled = force > 0.01f;
            if (!_renderer.enabled) return;
            color = color.linear; color.a = force; _block.SetColor(Color, color); _renderer.SetPropertyBlock(_block);
        }

        public void Hide() => _renderer.enabled = false;

        // As mesmas formas de armas/filme_cajado.py, com a ponta em +Z.
        private static Mesh Build(Shape shape)
        {
            var points = new List<Vector3>(); var faces = new List<int>();
            void Face(params Vector3[] p) { int n = points.Count; points.AddRange(p); for (int i = 2; i < p.Length; i++) { faces.Add(n); faces.Add(n + i - 1); faces.Add(n + i); } }
            switch (shape)
            {
                case Shape.Dart:
                    // Duas lâminas cruzadas, para se ler de qualquer lado: ponta com farpas e um risco atrás.
                    for (int turn = 0; turn < 2; turn++)
                    {
                        float q = turn == 0 ? 1 : 0.55f; Vector3 A(float a, float z) => turn == 0 ? new Vector3(a, 0, z) : new Vector3(0, a, z);
                        Vector3 tip = A(0, 0.13f), back = A(0, -0.01f);
                        Face(tip, A(-0.05f * q, -0.045f), back); Face(tip, back, A(0.05f * q, -0.045f)); Face(A(-0.008f, -0.02f), A(0, -0.34f), A(0.008f, -0.02f));
                    }
                    break;
                case Shape.Star:
                    for (int i = 0; i < 8; i++)
                    {
                        float a = i * Mathf.PI / 4; Vector3 u = new Vector3(Mathf.Cos(a), Mathf.Sin(a)), v = new Vector3(-u.y, u.x);
                        Face(u * 0.35f + v * 0.05f, u * (i % 2 == 0 ? 0.7f : 1), u * 0.35f - v * 0.05f);
                    }
                    break;
                case Shape.Ring:
                    for (int i = 0; i < 48; i++)
                    {
                        Vector3 P(int k, float r) { float a = k * Mathf.PI / 24; return new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r); }
                        Face(P(i, 0.9f), P(i + 1, 0.9f), P(i + 1, 1), P(i, 1));
                    }
                    break;
                default:
                    const int Around = 32, Rows = 16;
                    Vector3 S(int i, int j) { float a = i * 2 * Mathf.PI / Around, b = j * Mathf.PI / Rows; return new Vector3(Mathf.Sin(b) * Mathf.Cos(a), Mathf.Cos(b), Mathf.Sin(b) * Mathf.Sin(a)); }
                    for (int j = 0; j < Rows; j++) for (int i = 0; i < Around; i++) Face(S(i, j), S(i + 1, j), S(i + 1, j + 1), S(i, j + 1));
                    break;
            }
            var mesh = new Mesh { name = "Luz " + shape }; mesh.SetVertices(points); mesh.SetTriangles(faces, 0);
            mesh.SetNormals(shape == Shape.Ball ? points : points.ConvertAll(_ => Vector3.up)); mesh.RecalculateBounds(); mesh.UploadMeshData(true);
            return mesh;
        }
    }
}
