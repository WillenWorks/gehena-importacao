using System;
using System.Collections.Generic;
using Gehena.Client.World;
using Gehena.Protocol;
using Gehena.Rules;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Gehena.Client.Core
{
    /// <summary>
    /// Lado do client no combate: escolher o alvo e chegar perto. Acerto, dano e morte vêm sempre do servidor.
    /// </summary>
    public sealed partial class Game
    {
        private float _attackRange;
        private Vec2 _chasedTo;
        private bool _backing, _asking;
        private float _nextBack;
        private bool _pressOnTarget;
        private GameObject _targetRing;
        private float? _facing;
        private EntityView _castAt;

        public event Action<Hit> Struck;
        public int OwnId => _ownId;
        public int Health { get; private set; }
        public int MaxHealth { get; private set; }
        /// <summary>Hora em que caiu, ou -1 de pé.</summary>
        public float FellAt { get; private set; } = -1;
        public bool Fallen => FellAt >= 0;
        public bool CanRise => Fallen && Time.unscaledTime - FellAt > Combat.RiseSeconds + 0.2f;
        public EntityView Target { get; private set; }
        public EntityView Hovered { get; private set; }

        public void Rise() { if (CanRise) _connection?.Send(MessageType.Rise, new Rise()); }

        /// <summary>Andou por conta própria com o arco na mão: o alvo continua marcado, e ele atira de onde parar, sem correr atrás.</summary>
        public bool Holding { get; private set; }
        private float _outSince;
        private const float ForgetSeconds = 3;

        /// <summary>Quem sai andando larga o alvo; o Arqueiro com flechas só abaixa o arco.</summary>
        private void LeaveTarget()
        {
            if (Target != null && Target.Alive && Own.Shoots) { Holding = true; _outSince = 0; } else SetTarget(null);
        }

        /// <summary>Larga o alvo que ficou marcado. Falso se não havia nenhum.</summary>
        public bool DropTarget() { if (Target == null || !Own.Shoots) return false; SetTarget(null); return true; }

        public void SetTarget(EntityView view)
        {
            Holding = false;
            if (view == Target) return;
            Target = view; _chasedTo = new Vec2(float.MaxValue, 0); _backing = false; _nextBack = 0;
            if (Own != null) Own.Rest();
            _asking = view != null;
            if (view == null) _connection?.Send(MessageType.Attack, new Attack());
        }

        /// <summary>
        /// Pede o ataque depois do passo deste quadro. Na ordem contrária, o servidor bateria antes de a pessoa sair de dentro do corpo do bicho.
        /// </summary>
        private void AskAttack()
        {
            if (!_asking || Target == null) return;
            if (!_backing && Time.unscaledTime < _nextMove && _attackRange < 2 && Crowded(Target)) return;      // o passo ainda não pôde sair
            _asking = false; _connection?.Send(MessageType.Attack, new Attack { Target = Target.Info.Id });
        }

        private bool Crowded(EntityView target)
        {
            var at = new Vec2(target.transform.position.x, target.transform.position.z);
            return (at - _own.Position).Length < target.Radius + 0.7f || Inside(_own.Position, target);
        }

        private void ApplyCombat(Snapshot s)
        {
            ApplyActs(s); ApplyArrows(s.Arrows);
            Health = s.Health; MaxHealth = s.MaxHealth;
            if (Health > 0) FellAt = -1;
            else if (!Fallen) { FellAt = Time.unscaledTime; SetTarget(null); ForgetWants(); Casts.Remove(_ownId); }
            foreach (var hit in s.Hits)
            {
                _entities.TryGetValue(hit.To, out var to);
                if (_entities.TryGetValue(hit.From, out var from)) from.Lunge(hit.Heal ? null : to);
                if (hit.Damage > 0 && !hit.Heal && to != null) to.Flinch();
                ShowBolt(hit);
                Struck?.Invoke(hit);
            }
        }

        /// <returns>Verdadeiro se o clique foi em alguém, e não no chão.</returns>
        private bool ClickTarget(Mouse mouse)
        {
            if (ClickAim(mouse)) return true;
            if (mouse.leftButton.wasPressedThisFrame)
            {
                _pressOnTarget = Hovered != null;
                if (_pressOnTarget) { ForgetWants(); if (Hovered.Info.Monster) { if (Sheet != null && Sheet.Magic && !Sees(Hovered)) Warned?.Invoke($"{Hovered.Label} está fora de vista"); else SetTarget(Hovered); } else { SetTarget(null); _talkTo = Hovered; } }
            }
            return _pressOnTarget;
        }

        private void FindHovered()
        {
            Hovered = null;
            var mouse = Mouse.current;
            if (mouse == null || MenuOpen || Fallen) return;
            Vector2 at = mouse.position.ReadValue();
            if (IsPointerOverUi != null && IsPointerOverUi(at)) return;
            var ray = _camera.GetComponent<Camera>().ScreenPointToRay(at);
            Hovered = Under(ray, Selectable);
        }

        /// <summary>
        /// Quem está sob o cursor. No corpo, vale quem está na frente; na folga em volta, quem está mais no centro.
        /// O que uma parede esconde não se escolhe.
        /// </summary>
        private EntityView Under(Ray ray, Func<EntityView, bool> fits)
        {
            const float slack = 0.35f;
            float wall = MapView.WallAhead(_map, ray), closest = float.MaxValue, center = float.MaxValue;
            EntityView body = null, around = null;
            foreach (var e in _entities.Values)
            {
                if (!fits(e)) continue;
                if (e.Touches(ray, 0, out float d, out _))
                {
                    if (d >= wall) continue; // o corpo está atrás da parede: a folga em volta também não vale
                    if (d < closest) { closest = d; body = e; }
                }
                if (e.Touches(ray, slack, out d, out float off) && d < wall && off < center) { center = off; around = e; }
            }
            return body != null ? body : around;
        }

        /// <summary>Se a própria pessoa vê esse alguém: até 16 m, sem parede no meio.</summary>
        public bool Sees(EntityView e) => _own != null && _map.Sees(_own.Position, new Vec2(e.transform.position.x, e.transform.position.z));

        /// <summary>O próximo mais longe que o atual, entre os que não estão atrás de uma parede; depois do último, volta ao mais perto.</summary>
        private void NextTarget()
        {
            var near = new List<(float Distance, EntityView View)>();
            foreach (var e in _entities.Values)
            {
                float d = (e.transform.position - Own.transform.position).magnitude;
                if (e.Info.Monster && e.Alive && Sees(e)) near.Add((d, e));
            }
            if (near.Count == 0) return;
            near.Sort((a, b) => a.Distance.CompareTo(b.Distance));
            int now = near.FindIndex(n => n.View == Target);
            SetTarget(near[(now + 1) % near.Count].View);
        }

        private void Chase(bool stay)
        {
            if (Target != null && !Target.Alive) SetTarget(null);
            if (Target == null || Fallen) return;
            if (Holding)
            {
                if (!Own.Shoots) { SetTarget(null); return; }
                var to = new Vec2(Target.transform.position.x, Target.transform.position.z);
                if (_own.IsMoving || (to - _own.Position).Length <= _attackRange + Target.Radius + 0.3f && _map.HasClearSight(_own.Position, to)) { _outSince = 0; return; }
                // Parado e sem alcançar: espera um pouco, que o bicho costuma vir, e desiste.
                if (_outSince == 0) _outSince = Time.unscaledTime; else if (Time.unscaledTime - _outSince > ForgetSeconds) SetTarget(null);
                return;
            }
            Approach(Target, _attackRange + Target.Radius, stay);
        }

        /// <returns>Verdadeiro se já está ao alcance, com a vista livre.</returns>
        private bool Approach(EntityView target, float range, bool stay)
        {
            Vec2 to = new Vec2(target.transform.position.x, target.transform.position.z), from = _own.Position;
            float gap = (to - from).Length;
            bool clear = _map.HasClearSight(from, to);
            if (target.Info.Monster && range - target.Radius < 2) return CloseIn(target, range, gap, clear, stay);
            if (clear && gap <= range)
            {
                // Parar logo que alcança: andando não se bate.
                if (_own.IsMoving && gap <= range * 0.85f) Halt();
                return true;
            }
            if (stay || Time.unscaledTime < _nextMove) return false;
            Vec2 goal = clear ? to + (from - to) * (range * 0.8f / gap) : to;
            if (_own.IsMoving && (goal - _chasedTo).Length < 0.3f) return false;
            _chasedTo = goal;
            WalkTo(ToWorld(goal), false);
            return false;
        }

        /// <summary>
        /// Corpo a corpo: para assim que alcança, na beirada do bicho, porque o golpe ainda dá um passo de até 0,8 m.
        /// Se já está dentro do corpo de algum, dá um passo para fora antes de bater.
        /// </summary>
        private bool CloseIn(EntityView target, float range, float gap, bool clear, bool stay)
        {
            Vec2 from = _own.Position;
            if (_backing && _own.IsMoving) return false;
            if (_backing) { _backing = false; _nextBack = Time.unscaledTime + 1; }
            float stop = range + 0.1f;      // o servidor aceita até 0,35 além do alcance
            if (clear && gap <= (_own.IsMoving ? stop : stop + 0.12f))
            {
                if (!stay && Time.unscaledTime >= _nextBack && Time.unscaledTime >= _nextMove && Crowded(target))
                {
                    _nextBack = Time.unscaledTime + 1;
                    if (FreeSpot(target, range - 0.05f) is Vec2 spot) { _backing = true; _chasedTo = spot; WalkTo(ToWorld(spot), false); return false; }
                }
                if (_own.IsMoving) Halt();
                return true;
            }
            if (stay || Time.unscaledTime < _nextMove) return false;
            Vec2 goal = (clear ? FreeSpot(target, range) : null) ?? new Vec2(target.transform.position.x, target.transform.position.z);
            if (_own.IsMoving && (goal - _chasedTo).Length < 0.3f) return false;
            _chasedTo = goal;
            WalkTo(ToWorld(goal), false);
            return false;
        }

        /// <summary>Se o ponto fica dentro do corpo de outro bicho.</summary>
        private bool Inside(Vec2 at, EntityView except)
        {
            foreach (var e in _entities.Values)
                if (e != except && e.Info.Monster && e.Alive && (new Vec2(e.transform.position.x, e.transform.position.z) - at).Length < e.Radius + 0.35f) return true;
            return false;
        }

        /// <summary>Ponto livre em volta do alvo, o mais perto possível do lado em que a pessoa já está.</summary>
        private Vec2? FreeSpot(EntityView target, float away)
        {
            Vec2 to = new Vec2(target.transform.position.x, target.transform.position.z), side = _own.Position - to;
            float angle = side.Length > 0.05f ? Mathf.Atan2(side.X, side.Z) : target.transform.GetChild(0).eulerAngles.y * Mathf.Deg2Rad;
            foreach (float turn in new[] { 0, 0.45f, -0.45f, 0.9f, -0.9f, 1.4f, -1.4f, 2, -2 })
            {
                var spot = to + new Vec2(Mathf.Sin(angle + turn), Mathf.Cos(angle + turn)) * away;
                if (_map.HasClearLine(_own.Position, spot) && _map.HasClearSight(spot, to) && !Inside(spot, target)) return spot;
            }
            return null;
        }

        private float OwnHeading()
        {
            if (_own.IsMoving && !_backing) { _facing = null; return _own.Heading; }
            // Parado, olha para quem ataca, cura ou fortalece, e continua assim até andar: é o que os outros também veem.
            var at = OwnCast != null && _castAt != null ? _castAt : Target;
            if (at != null) FaceTo(at);
            return _facing ?? _own.Heading;
        }

        private void FaceTo(EntityView who)
        {
            Vector3 d = who.transform.position - Own.transform.position;
            if (d.sqrMagnitude > 0.01f) _facing = Mathf.Atan2(d.x, d.z);
        }

        private void ShowTargetRing()
        {
            if (_targetRing == null) _targetRing = MapView.Part(PrimitiveType.Cylinder, Vector3.zero, new Vector3(1.5f, 0.015f, 1.5f), _palette.Target, transform);
            _targetRing.SetActive(Target != null);
            if (Target != null)
            {
                float wide = Target.Radius * 2 + 0.6f;
                _targetRing.transform.position = Target.transform.position + Vector3.up * 0.02f;
                _targetRing.transform.localScale = new Vector3(wide, 0.015f, wide);
            }
            ShowReach();
        }

        private void ForgetCombat()
        {
            Target = Hovered = null; FellAt = -1; Health = MaxHealth = 0;
            ForgetWants(); Sheet = null; Casts.Clear(); _cooldowns.Clear(); _facing = null; _castAt = null; _pause = default;
            if (_targetRing != null) Destroy(_targetRing);
            _targetRing = null;
            if (_reach != null) Destroy(_reach.gameObject);
            _reach = null;
        }
    }
}
