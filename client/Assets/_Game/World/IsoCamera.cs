using Gehena.Rules;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Gehena.Client.World
{
    /// <summary>Câmera isométrica: botão direito gira, roda aproxima, Ctrl + roda desce até o rosto. Quando o personagem anda, ela volta à altura normal.</summary>
    [RequireComponent(typeof(Camera))]
    public sealed class IsoCamera : MonoBehaviour
    {
        [SerializeField] private float _pitch = 47f;
        [SerializeField] private float _yaw = 45f;
        [SerializeField] private float _distance = 24f;

        private Transform _target;
        private Vector3 _orbit;
        private const float StartYaw = 45f;
        private const float ClosePitch = 7f, CloseDistance = 4.2f, CloseHeight = 1.2f, CloseStep = 0.25f;
        private float _close, _wantClose; // 0 é a altura normal, 1 é de frente para o rosto
        private Vector3 _lastAt;
        private MapGrid _map;

        public float Yaw => _yaw;
        /// <summary>Inclinação atual, em graus.</summary>
        public float Pitch => transform.eulerAngles.x;
        /// <summary>Só para a prova automática, que roda atrás de outras janelas.</summary>
        public bool IgnoreFocus { get; set; }

        public void Follow(Transform target, MapGrid map)
        {
            if (_target == null) { _yaw = StartYaw; _distance = 24f; _close = _wantClose = 0; _lastAt = target.position; }
            _target = target; _map = map; _staring = false;
        }

        /// <summary>Gira sozinha em volta de um ponto, sem ouvir o mouse.</summary>
        public void StartOrbit(Vector3 center) { _target = null; _staring = false; _orbit = center; _distance = 34f; }

        /// <summary>Fica parada num lugar. De perto ela desliza até lá; de longe, já aparece.</summary>
        public void Stare(Vector3 eye, Quaternion turn)
        {
            if (!_staring || _target != null || (transform.position - eye).sqrMagnitude > 200) transform.SetPositionAndRotation(eye, turn);
            _target = null; _staring = true; _eye = eye; _look = turn;
        }
        private bool _staring; private Vector3 _eye; private Quaternion _look;

        private void LateUpdate()
        {
            if (_target == null)
            {
                if (_staring)
                {
                    float k = 1 - Mathf.Exp(-9f * Time.unscaledDeltaTime);
                    transform.SetPositionAndRotation(Vector3.Lerp(transform.position, _eye, k), Quaternion.Slerp(transform.rotation, _look, k));
                    return;
                }
                _yaw += 2.5f * Time.unscaledDeltaTime;
                Place(_orbit);
                return;
            }
            var mouse = Mouse.current;
            if (mouse != null && (Application.isFocused || IgnoreFocus))
            {
                if (mouse.rightButton.isPressed) _yaw += mouse.delta.ReadValue().x * 0.25f;
                float wheel = mouse.scroll.ReadValue().y;
                bool ctrl = Keyboard.current != null && Keyboard.current.ctrlKey.isPressed;
                // Depois que a câmera desceu, a roda sozinha também a leva de volta.
                if (wheel != 0 && (ctrl || _wantClose > 0)) _wantClose = Mathf.Clamp01(_wantClose + Mathf.Sign(wheel) * CloseStep);
                else if (wheel != 0) _distance = Mathf.Clamp(_distance - Mathf.Sign(wheel) * 1.5f, 12f, 34f);
            }
            float dt = Time.unscaledDeltaTime;
            if ((_target.position - _lastAt).magnitude > 0.5f * dt) _wantClose = 0;
            _lastAt = _target.position;
            _close = Mathf.Lerp(_close, _wantClose, 1 - Mathf.Exp(-7f * dt));
            if (_wantClose == 0 && _close < 0.002f) _close = 0;
            Place(_target.position + Vector3.up * Mathf.Lerp(1f, CloseHeight, _close));
        }

        private void Place(Vector3 center)
        {
            bool low = _target != null && _close > 0;
            var rotation = Quaternion.Euler(low ? Mathf.Lerp(_pitch, ClosePitch, _close) : _pitch, _yaw, 0);
            Vector3 back = rotation * Vector3.back;
            float distance = low ? Mathf.Lerp(_distance, CloseDistance, _close) : _distance;
            // Lá embaixo uma parede pode ficar no meio: a câmera para antes dela.
            if (low) distance = Mathf.Lerp(distance, Mathf.Clamp(MapView.WallAhead(_map, new Ray(center, back)) - 0.35f, 1.2f, distance), _close * 2);
            transform.SetPositionAndRotation(center + back * distance, rotation);
        }
    }
}
