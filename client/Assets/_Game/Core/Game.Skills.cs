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
    /// Habilidades: a tecla arma a mira, o clique escolhe o alvo, e o personagem chega perto antes de pedir ao servidor.
    /// Custo e recarga conferidos aqui servem só para avisar na hora; quem decide é o servidor.
    /// </summary>
    public sealed partial class Game
    {
        private readonly Dictionary<string, (float Ready, float Seconds)> _cooldowns = new Dictionary<string, (float, float)>();
        private SkillInfo _wanted;
        private EntityView _wantedTarget, _talkTo;
        private float _holdUntil;
        private string _asked;
        private (float From, float Until) _pause;
        private static readonly Color PaleLight = new Color(0.80f, 0.90f, 1);
        private Bolt _bolts;
        /// <summary>Setas de luz que já saíram da ponta de uma arma.</summary>
        public int Darts => _bolts == null ? 0 : _bolts.Loosed;
        /// <summary>Flechas que já saíram da corda.</summary>
        public int ArrowsLoosed => _bolts == null ? 0 : _bolts.Shot;
        private LineRenderer _reach;

        public Sheet Sheet { get; private set; }
        public int Resource { get; private set; }
        public int MaxResource { get; private set; }
        public int Xp { get; private set; }
        public int ClassXp { get; private set; }
        /// <summary>Habilidade esperando o clique no alvo, ou null.</summary>
        public SkillInfo Aiming { get; private set; }
        /// <summary>Quem está conjurando à vista, inclusive a própria pessoa.</summary>
        public Dictionary<int, (string Name, float Start, float Seconds)> Casts { get; } = new Dictionary<int, (string, float, float)>();
        public (string Name, float Start, float Seconds)? OwnCast => Casts.TryGetValue(_ownId, out var c) && Time.unscaledTime < c.Start + c.Seconds + 1 ? c : ((string, float, float)?)null;
        /// <summary>Habilidade pedida que ainda não saiu: chegando perto ou esperando o golpe anterior acabar.</summary>
        public string Asked => _wanted != null ? _wanted.Id : Time.unscaledTime < _holdUntil ? _asked : null;
        /// <summary>Quanto falta, de 0 a 1, da pausa depois de usar uma habilidade. Vale para todas.</summary>
        public float Pause => Time.unscaledTime >= _pause.Until ? 0 : (_pause.Until - Time.unscaledTime) / (_pause.Until - _pause.From);

        public event Action<Act> Acted;
        /// <summary>Recado curto no meio da tela.</summary>
        public event Action<string> Warned;
        /// <summary>Chegou perto de alguém com quem se conversa.</summary>
        public event Action<EntityView> Talked;
        /// <summary>Fecha a janela de cima. Devolve falso se não havia nada aberto.</summary>
        public Func<bool> CloseTop { get; set; }

        /// <summary>Quanto falta da recarga, de 0 a 1, e em segundos.</summary>
        public (float Part, float Seconds) Cooldown(string skill)
        {
            if (!_cooldowns.TryGetValue(skill, out var c) || Time.unscaledTime >= c.Ready) return (0, 0);
            float left = c.Ready - Time.unscaledTime;
            return (left / c.Seconds, left);
        }

        public void PressSkill(int index)
        {
            if (Sheet == null || Fallen || index >= Sheet.Skills.Count) return;
            var skill = Sheet.Skills[index];
            if ((SkillTarget)skill.Target == SkillTarget.Self) { Aiming = null; Want(skill, Own); }
            else Aiming = Aiming == skill ? null : skill;
        }

        public bool CancelAim() { bool any = Aiming != null; Aiming = null; return any; }

        private void Want(SkillInfo skill, EntityView target)
        {
            if (Sheet.ClassId == "arqueiro" && (SkillTarget)skill.Target == SkillTarget.Enemy && !Own.Shoots) { Warned?.Invoke($"{skill.Name} pede arco e flechas"); return; }
            if (Resource < skill.Cost) { Warned?.Invoke($"{Sheet.ResourceName} insuficiente"); return; }
            if (Cooldown(skill.Id).Seconds > 1.4f) { Warned?.Invoke($"{skill.Name} ainda está recarregando"); return; }
            // Magia não mira no que não se vê. Golpe e flecha aceitam o alvo, e o personagem anda até ver.
            if (skill.Magic && target != Own && !Sees(target)) { Warned?.Invoke($"{target.Label} está fora de vista"); return; }
            _wanted = skill; _wantedTarget = target; _talkTo = null;
            if (target.Info.Monster) SetTarget(target);
        }

        /// <returns>Verdadeiro enquanto o personagem está ocupado com isto, e não deve perseguir para o golpe básico.</returns>
        private bool FollowSkill(bool stay)
        {
            if (_wanted == null) return OwnCast != null || Time.unscaledTime < _holdUntil;
            if (Fallen || _wantedTarget == null || !_wantedTarget.Alive) { _wanted = null; return false; }
            if (_wantedTarget != Own && !Approach(_wantedTarget, _wanted.Range + _wantedTarget.Radius, stay)) return true;
            if (_own.IsMoving) { Halt(); return true; }
            _connection.Send(MessageType.UseSkill, new UseSkill { Skill = _wanted.Id, Target = _wantedTarget.Info.Id });
            _asked = _wanted.Id; _wanted = null;
            // Até o servidor responder, andar cancelaria a conjuração que está para começar. Ele insiste por 1,5 s.
            _holdUntil = Time.unscaledTime + 1.8f;
            return true;
        }

        private void FollowTalk()
        {
            if (_talkTo == null || !Approach(_talkTo, 2.8f, false)) return;
            var who = _talkTo; _talkTo = null;
            Talked?.Invoke(who);
        }

        private void ForgetWants() { _wanted = null; _talkTo = null; Aiming = null; _holdUntil = 0; _asked = null; }

        public void RaiseAttribute(int attribute, int times) => _connection?.Send(MessageType.RaiseAttribute, new RaiseAttribute { Attribute = (byte)attribute, Times = (byte)times });
        public void RaiseSkill(string id) => _connection?.Send(MessageType.RaiseSkill, new RaiseSkill { Skill = id });
        public void ChooseClass(string id) => _connection?.Send(MessageType.ChooseClass, new ChooseClass { Class = id });

        private void ApplySheet(Sheet s)
        {
            if (Sheet != null && Sheet.ClassId == s.ClassId && s.Level > Sheet.Level) Warned?.Invoke($"Nível {s.Level}");
            else if (Sheet != null && Sheet.ClassId == s.ClassId && s.ClassLevel > Sheet.ClassLevel) Warned?.Invoke($"Nível de classe {s.ClassLevel}");
            if (Sheet != null && Sheet.ClassId != s.ClassId) { _cooldowns.Clear(); ForgetWants(); Warned?.Invoke($"Agora você é {s.ClassName}"); }
            // A mira guarda a habilidade da ficha antiga: troca pela nova.
            if (Aiming != null) Aiming = s.Skills.Find(k => k.Id == Aiming.Id);
            Sheet = s; _attackRange = s.AttackRange; _own.Speed = s.WalkSpeed;
        }

        private void ApplyActs(Snapshot s)
        {
            Resource = s.Resource; MaxResource = s.MaxResource; Xp = s.Xp; ClassXp = s.ClassXp;
            foreach (var act in s.Acts)
            {
                if (act.Phase == ActPhase.Casting) Casts[act.From] = (act.Name, Time.unscaledTime, act.Seconds); else Casts.Remove(act.From);
                if (_entities.TryGetValue(act.From, out var actor)) { if (act.Phase == ActPhase.Done) actor.Release(_entities.TryGetValue(act.To, out var aimed) ? aimed : null); else actor.Casting(act.Phase == ActPhase.Casting ? act.Seconds : 0); }
                if (act.From == _ownId)
                {
                    _holdUntil = 0; _asked = null;
                    _castAt = act.To != _ownId && _entities.TryGetValue(act.To, out var at) ? at : null;
                    if (act.Phase != ActPhase.Cancelled && _castAt != null && !_own.IsMoving) FaceTo(_castAt);
                    if (act.Phase == ActPhase.Done && act.Seconds > 0) _cooldowns[act.Skill] = (Time.unscaledTime + act.Seconds, act.Seconds);
                    if (act.Phase == ActPhase.Done) _pause = (Time.unscaledTime, Time.unscaledTime + act.Pause);
                    if (act.Phase == ActPhase.Cancelled && Explain(act.Why) is { } why) Warned?.Invoke($"{act.Name}: {why}");
                }
                Acted?.Invoke(act);
            }
        }

        private string Explain(Stopped why)
        {
            switch (why)
            {
                case Stopped.Moved: return "interrompida, você andou";
                case Stopped.TargetGone: return "o alvo se foi";
                case Stopped.OutOfReach: return "fora de alcance ou com uma parede no caminho";
                case Stopped.NoResource: return $"{Sheet?.ResourceName} insuficiente";
                case Stopped.NoArrows: return "faltam arco ou flechas";
                default: return null;
            }
        }

        /// <summary>Com a mira armada, um círculo no chão mostra até onde a habilidade chega.</summary>
        private void ShowReach()
        {
            if (_reach == null)
            {
                _reach = new GameObject("Alcance").AddComponent<LineRenderer>();
                _reach.transform.SetParent(transform, false);
                _reach.sharedMaterial = _palette.Marker; _reach.loop = true; _reach.useWorldSpace = false; _reach.widthMultiplier = 0.07f;
                _reach.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; _reach.positionCount = 64;
                for (int i = 0; i < 64; i++) _reach.SetPosition(i, new Vector3(Mathf.Sin(i * Mathf.PI / 32), 0, Mathf.Cos(i * Mathf.PI / 32)));
            }
            _reach.gameObject.SetActive(Aiming != null);
            if (Aiming == null) return;
            _reach.transform.position = Own.transform.position + Vector3.up * 0.05f;
            _reach.transform.localScale = new Vector3(Aiming.Range, 1, Aiming.Range);
        }

        private void ReadSkillKeys(Keyboard keys)
        {
            for (int i = 0; i < 8; i++) if (keys[Key.Digit1 + i].wasPressedThisFrame) PressSkill(i);
        }

        /// <returns>Verdadeiro se o clique foi usado pela mira.</returns>
        private bool ClickAim(Mouse mouse)
        {
            if (Aiming == null || !mouse.leftButton.wasPressedThisFrame) return false;
            var skill = Aiming; Aiming = null; _pressOnTarget = true;
            if (Hovered != null) Want(skill, Hovered);
            return true;
        }

        /// <summary>Quem o cursor pode escolher agora.</summary>
        private bool Selectable(EntityView e)
        {
            if (!e.Alive) return false;
            if (Aiming != null) return (SkillTarget)Aiming.Target == SkillTarget.Enemy ? e.Info.Monster : e.Info.Type == EntityType.Player;
            return e.Info.Type != EntityType.Player;
        }

        private void ShowBolt(Hit hit)
        {
            if (hit.Heal || !_entities.TryGetValue(hit.From, out var from) || !_entities.TryGetValue(hit.To, out var to)) return;
            if (_bolts == null) { _bolts = gameObject.AddComponent<Bolt>(); _bolts.Light = _palette.Light; }
            if (from.Cutting) return;
            if (from.Shoots) { _bolts.Shoot(from, to, hit.Damage > 0); return; }
            // A arma de quem lança magia solta a seta também de perto, só que curta. A do golpe comum é branca; a da magia leva a cor do elemento e é maior.
            if (from.Tip(out _, out _)) { _bolts.Loose(from, to, hit.Element == 0 ? PaleLight : _palette.Elements[hit.Element].GetColor("_BaseColor"), from.Dart * (hit.Element == 0 ? 1 : 1.5f)); return; }
            if ((from.transform.position - to.transform.position).magnitude < 3f) return;
            _bolts.Fly(from.transform.position + Vector3.up * 1.1f, to, hit.Element == 0 ? _palette.Trunk : _palette.Elements[hit.Element], hit.Element != 0);
        }
    }
}
