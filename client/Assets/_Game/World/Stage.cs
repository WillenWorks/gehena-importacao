using System;
using System.Collections.Generic;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;

namespace Gehena.Client.World
{
    /// <summary>
    /// O que se vê atrás das telas de entrada: o pátio girando, os personagens da conta lado a lado, ou o que está sendo criado.
    /// </summary>
    public sealed class Stage : MonoBehaviour
    {
        private enum Scene { Orbit, Line, One }

        /// <summary>Para onde a câmera olha: o sol fica atrás dela e as pessoas aparecem de frente e claras.</summary>
        private const float Yaw = -100f, Gap = 1.62f;

        private readonly List<EntityView> _people = new List<EntityView>();
        private readonly List<float> _yaws = new List<float>();
        private GreyboxPalette _palette;
        private IsoCamera _camera;
        private Vector3 _center, _spot;
        private Scene _scene;
        private GameObject _ring;

        public static Stage Create(GreyboxPalette palette, IsoCamera camera, Transform parent)
        {
            var s = new GameObject("Palco").AddComponent<Stage>();
            s.transform.SetParent(parent, false); s._palette = palette; s._camera = camera;
            return s;
        }

        /// <param name="center">Meio do mapa, em volta do qual a câmera gira.</param>
        /// <param name="spot">Chão livre onde as pessoas ficam.</param>
        public void Place(Vector3 center, Vector3 spot) { _center = center; _spot = spot; gameObject.SetActive(true); Frame(); }

        /// <summary>Alguém entrou no mundo: o palco sai da frente.</summary>
        public void Close() { Clear(); gameObject.SetActive(false); }

        public void Orbit() { Clear(); _scene = Scene.Orbit; Frame(); }

        /// <param name="people">Classe e aparência de cada um, da esquerda para a direita.</param>
        public void Line(IReadOnlyList<(string Kind, int Look)> people)
        {
            Clear(); _scene = Scene.Line;
            for (int i = 0; i < people.Count; i++) Add(people[i].Kind, people[i].Look, Spot(i));
            Frame();
        }

        /// <summary>O personagem que está sendo criado. Trocar cor ou cabelo não interrompe o que ele está fazendo.</summary>
        public void One(Look look)
        {
            if (_scene != Scene.One || _people.Count != 1) { Clear(); _scene = Scene.One; Add(Beginner, look.Pack(), _spot); Frame(); }
            else _people[0].Change(new EntityInfo { Kind = Beginner, Look = look.Pack() });
        }
        private const string Beginner = "aprendiz";

        /// <summary>Gira o personagem que está sendo criado, em graus.</summary>
        public void Turn(float degrees) { if (_scene == Scene.One && _yaws.Count == 1) _yaws[0] += degrees; }

        /// <summary>Marca no chão o escolhido; negativo não marca ninguém.</summary>
        public void Mark(int i)
        {
            if (_ring != null) Destroy(_ring);
            if (i < 0 || i >= _people.Count) return;
            _ring = EntityView.Ring(_palette.Marker, transform, 0.52f);
            _ring.transform.position = Spot(i) + Vector3.up * 0.03f;
        }

        /// <summary>Onde fica cada vaga, da esquerda para a direita.</summary>
        public Vector3 Spot(int i) => _spot + Quaternion.Euler(0, Yaw, 0) * Vector3.right * ((i - (AccountRules.CharactersPerAccount - 1) * 0.5f) * Gap);

        private void Add(string kind, int look, Vector3 at)
        {
            var view = EntityView.Create(new EntityInfo { Kind = kind, Look = look, Name = "" }, false, _palette, transform);
            view.ShowPredicted(at, 0); _people.Add(view); _yaws.Add(Yaw + 180); view.Face(Yaw + 180);
        }

        private void Clear()
        {
            foreach (var p in _people) if (p != null) Destroy(p.gameObject);
            _people.Clear(); _yaws.Clear(); if (_ring != null) Destroy(_ring);
        }

        private void Frame()
        {
            if (_scene == Scene.Orbit) { _camera.StartOrbit(_center); return; }
            var lens = _camera.GetComponent<Camera>(); float high = Mathf.Tan(lens.fieldOfView * 0.5f * Mathf.Deg2Rad), wide = high * lens.aspect;
            // Na escolha cabem as quatro vagas; na criação a pessoa fica à direita do painel.
            bool one = _scene == Scene.One; float far = one ? Mathf.Max(4.1f, 1.9f / wide) : Mathf.Max(7.4f, 3.75f / wide);
            var turn = Quaternion.Euler(one ? 4 : 6, Yaw, 0);
            Vector3 aim = _spot + Vector3.up * (one ? 0.88f : 0.62f) - turn * Vector3.right * (one ? far * wide * 0.27f : 0);
            _camera.Stare(aim - turn * Vector3.forward * far, turn);
        }

        private void LateUpdate()
        {
            for (int i = 0; i < _people.Count; i++) _people[i].ShowPredicted(_scene == Scene.One ? _spot : Spot(i), _yaws[i] * Mathf.Deg2Rad);
            if (_scene != Scene.Orbit) Frame();      // a janela pode mudar de tamanho
        }
    }
}
