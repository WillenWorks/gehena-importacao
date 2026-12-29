using System;
using System.Collections.Generic;
using Gehena.Client.World;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Gehena.Client.Core
{
    /// <summary>Lado do client no grupo: mostra o que o servidor diz e pede mudanças.</summary>
    public sealed partial class Game
    {
        private readonly Dictionary<int, MemberVitals> _vitals = new Dictionary<int, MemberVitals>();
        private readonly HashSet<int> _mates = new HashSet<int>();
        private Vector2 _rightAt;
        private float _rightSince;

        /// <summary>null sem grupo. O primeiro da lista lidera.</summary>
        public GroupState Group { get; private set; }
        /// <summary>Convite esperando resposta, e até quando vale.</summary>
        public (Invited From, float Until)? Invitation { get; private set; }
        /// <summary>Escolheu uma pessoa, na tela ou num painel: nome e lugar na tela, em pixels.</summary>
        public event Action<string, Vector2> PersonPicked;

        public bool Leads => Group != null && Group.Members[0].Id == _ownId;
        public bool IsMate(int id) => id != _ownId && _mates.Contains(id);
        public GroupMember? Mate(string name) { if (Group != null) foreach (var m in Group.Members) if (m.Name == name) return m; return null; }
        public MemberVitals? Vitals(int key) => _vitals.TryGetValue(key, out var v) ? v : (MemberVitals?)null;

        /// <summary>Metros até alguém do grupo, mesmo fora da vista, ou infinito se está fora do jogo.</summary>
        public float DistanceTo(GroupMember m)
        {
            if (m.Id == 0 || _own == null || !(Vitals(m.Key) is { } v)) return float.PositiveInfinity;
            return (new Vec2(Quantize.FromCm(v.Xcm), Quantize.FromCm(v.Zcm)) - _own.Position).Length;
        }

        public void AskInvite(string name) => _connection?.Send(MessageType.Invite, new Invite { Name = name });
        public void AskLeaveGroup() => _connection?.Send(MessageType.LeaveGroup, new LeaveGroup());
        public void AskRemoveMember(int key) => _connection?.Send(MessageType.RemoveMember, new RemoveMember { Key = key });

        public void ConfigureGroup(bool share) => _connection?.Send(MessageType.ConfigureGroup, new ConfigureGroup { Share = share });
        public void AskPassLead(int key) => _connection?.Send(MessageType.PassLead, new PassLead { Key = key });

        public void AnswerInvite(bool accepted)
        {
            if (Invitation == null) return;
            Invitation = null;
            _connection?.Send(MessageType.AnswerInvite, new AnswerInvite { Accepted = accepted });
        }

        /// <summary>Clique em alguém no painel do grupo: com a mira armada usa a habilidade, senão escolhe a pessoa.</summary>
        public void PickMember(GroupMember m, Vector2 screen)
        {
            if (Aiming == null) { PersonPicked?.Invoke(m.Name, screen); return; }
            if ((SkillTarget)Aiming.Target != SkillTarget.Ally) return;
            var skill = Aiming; Aiming = null;
            if (_entities.TryGetValue(m.Id, out var view) && view.Alive) Want(skill, view);
            else Warned?.Invoke(m.Id == 0 ? $"{m.Name} está fora do jogo" : view != null ? $"{m.Name} está no chão" : $"{m.Name} está longe demais");
        }

        // Internos por causa da prova automática, que confere na tela um grupo cheio.
        internal void ApplyGroup(GroupState g)
        {
            Group = g.Members.Count > 0 ? g : null;
            _mates.Clear();
            foreach (var m in g.Members) if (m.Id != 0) _mates.Add(m.Id);
            if (Group == null) _vitals.Clear(); else Invitation = null;
        }

        internal void ApplyVitals(GroupVitals v)
        {
            _vitals.Clear();
            foreach (var m in v.Members) _vitals[m.Key] = m;
        }

        /// <summary>Botão direito parado em cima de alguém. Arrastando, ele gira a câmera.</summary>
        private void ReadPersonClick()
        {
            if (Invitation is { } i && Time.unscaledTime > i.Until) Invitation = null;
            var mouse = Mouse.current;
            if (mouse == null || MenuOpen || !(Application.isFocused || IgnoreFocus)) return;
            Vector2 at = mouse.position.ReadValue();
            if (mouse.rightButton.wasPressedThisFrame) { _rightAt = at; _rightSince = Time.unscaledTime; }
            if (!mouse.rightButton.wasReleasedThisFrame || (at - _rightAt).magnitude > 8f || Time.unscaledTime - _rightSince > 0.5f) return;
            if (IsPointerOverUi != null && IsPointerOverUi(at)) return;
            var ray = _camera.GetComponent<Camera>().ScreenPointToRay(at);
            var best = Under(ray, e => e.Info.Type == EntityType.Player && e != Own);
            if (best != null) PersonPicked?.Invoke(best.Info.Name, at);
        }

        private void ForgetGroup() { Group = null; Invitation = null; _vitals.Clear(); _mates.Clear(); }
    }
}
