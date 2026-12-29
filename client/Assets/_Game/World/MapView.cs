using Gehena.Rules;
using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>Cenário provisório montado a partir da mesma grade que o servidor usa para decidir.</summary>
    public static class MapView
    {
        private const float WallHeight = 1.8f;

        public static GameObject Build(MapGrid map, GreyboxPalette palette)
        {
            var root = new GameObject("Mapa " + map.Id);
            var canopies = root.AddComponent<Canopies>();
            MeshBuilder floor = new MeshBuilder(), alt = new MeshBuilder(), wall = new MeshBuilder(), salt = new MeshBuilder();
            float c = map.CellSize;
            for (int z = 0; z < map.Height; z++)
                for (int x = 0; x < map.Width; x++)
                {
                    var min = new Vector3(x * c, 0, z * c);
                    char tile = map.TileAt(x, z);
                    if (tile == '#') { wall.Box(min, min + new Vector3(c, WallHeight, c)); continue; }
                    if (tile == '~') { salt.Quad(min + Vector3.down * 0.15f, Vector3.forward * c, Vector3.right * c, Vector3.up); continue; }
                    ((x / 2 + z / 2) % 2 == 0 ? floor : alt).Quad(min, Vector3.forward * c, Vector3.right * c, Vector3.up);
                    var center = min + new Vector3(c / 2, 0, c / 2);
                    if (tile == 'L') Lamp(center, palette, root.transform);
                    if (tile == 'O') Olive(center, (x * 7 + z * 13) % 5, palette, root.transform, canopies);
                }
            floor.Build("Chão", palette.Floor, root.transform);
            alt.Build("Chão claro", palette.FloorAlt, root.transform);
            wall.Build("Paredes", palette.Wall, root.transform);
            salt.Build("Sal", palette.Salt, root.transform);
            return root;
        }

        /// <summary>Distância do olho até a primeira parede no caminho do cursor, ou infinito.</summary>
        public static float WallAhead(MapGrid map, Ray ray)
        {
            // Só interessa o trecho do raio entre o chão e o topo das paredes. Com a câmera baixa, ele já começa ali dentro.
            float down = ray.direction.y, start = 0, end = 120;
            if (down < -1e-4f) { start = Mathf.Max(0, (WallHeight - ray.origin.y) / down); end = Mathf.Min(end, -ray.origin.y / down); }
            else if (ray.origin.y >= WallHeight) return float.PositiveInfinity;
            else if (down > 1e-4f) end = Mathf.Min(end, (WallHeight - ray.origin.y) / down);
            for (float t = start; t < end; t += 0.05f)
            {
                Vector3 p = ray.GetPoint(t);
                if (map.Contains(new Vec2(p.x, p.z)) && map.TileAt((int)(p.x / map.CellSize), (int)(p.z / map.CellSize)) == '#') return t;
            }
            return float.PositiveInfinity;
        }

        /// <summary>O chão sob o cursor. Clicar numa parede leva ao pé dela, do lado de quem olha, e não ao que está escondido atrás.</summary>
        public static Vector3 GroundAt(MapGrid map, Ray ray)
        {
            float wall = WallAhead(map, ray), ground = -ray.origin.y / ray.direction.y;
            Vector3 p = ray.GetPoint(Mathf.Min(wall, ground)), back = new Vector3(-ray.direction.x, 0, -ray.direction.z).normalized * 0.1f;
            p.y = 0;
            for (int i = 0; i < 30 && wall < ground; i++) { if (map.IsWalkable(new Vec2(p.x, p.z))) return p + back * 3; p += back; }
            return p;
        }

        private static void Lamp(Vector3 at, GreyboxPalette p, Transform parent)
        {
            Part(PrimitiveType.Cylinder, at + Vector3.up * 0.7f, new Vector3(0.35f, 0.7f, 0.35f), p.Pillar, parent);
            Part(PrimitiveType.Sphere, at + Vector3.up * 1.6f, Vector3.one * 0.38f, p.Flame, parent);
            var light = new GameObject("Luz", typeof(Light)).GetComponent<Light>();
            light.transform.SetParent(parent, false);
            light.transform.position = at + Vector3.up * 2.2f;
            light.type = LightType.Point; light.range = 9; light.intensity = 14; light.color = new Color(1f, 0.72f, 0.35f);
        }

        private static void Olive(Vector3 at, int variation, GreyboxPalette p, Transform parent, Canopies canopies)
        {
            float s = 1f + variation * 0.08f;
            Part(PrimitiveType.Cylinder, at + Vector3.up * 0.6f, new Vector3(0.28f, 0.6f, 0.28f), p.Trunk, parent);
            canopies.Add(Part(PrimitiveType.Sphere, at + new Vector3(0.1f, 1.7f * s, 0), new Vector3(1.7f, 1.2f, 1.6f) * s, p.Leaves, parent).GetComponent<Renderer>());
        }

        internal static GameObject Part(PrimitiveType shape, Vector3 at, Vector3 scale, Material material, Transform parent)
        {
            var go = GameObject.CreatePrimitive(shape);
            Object.Destroy(go.GetComponent<Collider>());
            go.transform.SetParent(parent, false);
            go.transform.localPosition = at; go.transform.localScale = scale;
            go.GetComponent<Renderer>().sharedMaterial = material;
            return go;
        }
    }
}
