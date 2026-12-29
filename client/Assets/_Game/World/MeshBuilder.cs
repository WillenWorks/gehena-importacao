using System.Collections.Generic;
using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>Junta muitas caixas num só objeto: um mapa inteiro vira poucas chamadas de desenho.</summary>
    internal sealed class MeshBuilder
    {
        private readonly List<Vector3> _vertices = new List<Vector3>();
        private readonly List<Vector3> _normals = new List<Vector3>();
        private readonly List<int> _triangles = new List<int>();

        public void Box(Vector3 min, Vector3 max)
        {
            Vector3 size = max - min;
            Vector3 x = new Vector3(size.x, 0, 0), y = new Vector3(0, size.y, 0), z = new Vector3(0, 0, size.z);
            Quad(min + y, z, x, Vector3.up);
            Quad(min, y, x, Vector3.back);
            Quad(min + z, x, y, Vector3.forward);
            Quad(min, z, y, Vector3.left);
            Quad(min + x, y, z, Vector3.right);
        }

        public void Quad(Vector3 origin, Vector3 a, Vector3 b, Vector3 normal)
        {
            int i = _vertices.Count;
            _vertices.Add(origin); _vertices.Add(origin + a); _vertices.Add(origin + a + b); _vertices.Add(origin + b);
            for (int n = 0; n < 4; n++) _normals.Add(normal);
            _triangles.Add(i); _triangles.Add(i + 1); _triangles.Add(i + 2);
            _triangles.Add(i); _triangles.Add(i + 2); _triangles.Add(i + 3);
        }

        public void Build(string name, Material material, Transform parent)
        {
            if (_vertices.Count == 0) return;
            var mesh = new Mesh { name = name, indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.SetVertices(_vertices); mesh.SetNormals(_normals); mesh.SetTriangles(_triangles, 0);
            var go = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer));
            go.transform.SetParent(parent, false);
            go.GetComponent<MeshFilter>().sharedMesh = mesh;
            go.GetComponent<MeshRenderer>().sharedMaterial = material;
        }
    }
}
