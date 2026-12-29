using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Gehena.Client.World
{
    /// <summary>Esconde a copa que fica entre a câmera e a luta. A sombra continua, para a árvore não sumir do lugar.</summary>
    public sealed class Canopies : MonoBehaviour
    {
        private readonly List<Renderer> _leaves = new List<Renderer>();

        public void Add(Renderer leaves) => _leaves.Add(leaves);

        /// <param name="target">Segundo ponto a manter à vista, ou null.</param>
        public void Reveal(Vector3 camera, Vector3 own, Vector3? target)
        {
            foreach (var r in _leaves)
            {
                bool hides = Hides(r, camera, own) || (target is { } t && Hides(r, camera, t));
                r.shadowCastingMode = hides ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On;
            }
        }

        private static bool Hides(Renderer leaves, Vector3 camera, Vector3 point)
        {
            Vector3 line = point - camera, to = leaves.bounds.center - camera;
            float along = Mathf.Clamp01(Vector3.Dot(to, line) / line.sqrMagnitude);
            return (camera + line * along - leaves.bounds.center).magnitude < leaves.bounds.extents.x + 0.5f;
        }
    }
}
