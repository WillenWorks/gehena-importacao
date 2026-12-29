// Gerado por motor/gerar.py. Nao edite: mude tools/simulador e gere de novo.
#pragma once
#include <initializer_list>
namespace gehena {
struct Weapon { const char* id; double factor, interval; int main, support; double range; bool magic; };
struct Value { const char* key; double first, last; };
struct Skill { const char* id; const char* name; const char* kind; const char* element; bool magic; const Value* values; int count; };
struct Class { const char* id; int stage; const char* base; double health; const int* bonus; int bonus_count; };

inline constexpr Weapon WEAPONS[] = {
	{ "faca", 1.0, 1.2, 0, 2, 1.0, false },
	{ "adaga", 1.05, 1.05, 0, 1, 1.0, false },
	{ "espada_1m", 1.15, 1.2, 0, 1, 1.0, false },
	{ "espada_2m", 1.45, 1.5, 0, 1, 1.0, false },
	{ "machado_1m", 1.17, 1.35, 0, 3, 1.0, false },
	{ "machado_2m", 1.75, 1.75, 0, 3, 1.0, false },
	{ "martelo_1m", 1.15, 1.35, 0, 5, 1.0, false },
	{ "martelo_2m", 1.7, 1.7, 0, 5, 1.0, false },
	{ "lanca_1m", 1.12, 1.25, 0, 3, 2.0, false },
	{ "lanca_2m", 1.65, 1.75, 0, 3, 2.5, false },
	{ "soqueiras", 1.0, 0.95, 0, 1, 1.0, false },
	{ "cajado_2m", 1.65, 1.6, 4, 5, 9.0, true },
	{ "cajado_1m", 1.4, 1.4, 4, 5, 9.0, true },
	{ "varinha", 1.15, 1.2, 4, 1, 9.0, true },
	{ "cetro", 1.3, 1.4, 5, 4, 8.0, true },
	{ "arco", 1.15, 1.3, 2, 1, 10.0, false },
};

inline constexpr Value V_golpe_pesado[] = { { "energia", 8.0, 12.0 }, { "recarga", 5.0, 5.0 }, { "poder", 1.9, 2.8 } };
inline constexpr Value V_investida[] = { { "energia", 8.0, 10.0 }, { "recarga", 12.0, 12.0 }, { "poder", 1.2, 1.6 }, { "atordoa", 0.5, 1.0 } };
inline constexpr Value V_corte_amplo[] = { { "energia", 10.0, 14.0 }, { "recarga", 5.0, 5.0 }, { "poder", 1.2, 1.8 }, { "alvos", 5.0, 5.0 } };
inline constexpr Value V_provocar[] = { { "energia", 5.0, 5.0 }, { "recarga", 8.0, 8.0 }, { "alvos", 3.0, 3.0 }, { "duracao", 5.0, 8.0 } };
inline constexpr Value V_firmeza[] = { { "energia", 12.0, 12.0 }, { "recarga", 25.0, 25.0 }, { "duracao", 8.0, 8.0 }, { "dano_sofrido", -0.15, -0.35 } };
inline constexpr Value V_pericia_com_armas[] = { { "energia", 0.0, 0.0 }, { "reforca_dano", 0.03, 0.15 } };
inline constexpr Value V_folego_de_batalha[] = { { "energia", 0.0, 0.0 }, { "vida_por_morte", 0.03, 0.07 } };
inline constexpr Value V_chama[] = { { "energia", 12.0, 17.0 }, { "recarga", 1.0, 1.0 }, { "conjuracao", 1.8, 1.8 }, { "poder", 2.0, 3.0 } };
inline constexpr Value V_jato_de_agua[] = { { "energia", 8.0, 12.0 }, { "recarga", 1.0, 1.0 }, { "conjuracao", 1.4, 1.4 }, { "poder", 1.5, 2.1 }, { "lentidao", 0.2, 0.4 }, { "lentidao_dura", 4.0, 4.0 } };
inline constexpr Value V_estaca_de_pedra[] = { { "energia", 12.0, 16.0 }, { "recarga", 7.0, 7.0 }, { "conjuracao", 1.5, 1.5 }, { "poder", 1.7, 2.4 }, { "atordoa", 0.6, 1.2 } };
inline constexpr Value V_sopro[] = { { "energia", 11.0, 15.0 }, { "recarga", 3.0, 3.0 }, { "conjuracao", 1.1, 1.1 }, { "poder", 1.2, 1.8 }, { "alvos", 4.0, 4.0 } };
inline constexpr Value V_muro_de_terra[] = { { "energia", 14.0, 18.0 }, { "recarga", 20.0, 20.0 }, { "absorve", 0.8, 2.0 }, { "duracao", 10.0, 10.0 } };
inline constexpr Value V_estudo_dos_elementos[] = { { "energia", 0.0, 0.0 }, { "reforca_dano", 0.02, 0.1 } };
inline constexpr Value V_mente_calma[] = { { "energia", 0.0, 0.0 }, { "energia_por_segundo", 0.1, 0.5 } };
inline constexpr Value V_cura[] = { { "energia", 12.0, 18.0 }, { "recarga", 3.0, 3.0 }, { "conjuracao", 1.0, 1.0 }, { "cura", 1.6, 2.8 } };
inline constexpr Value V_luz_ferina[] = { { "energia", 9.0, 13.0 }, { "recarga", 1.5, 1.5 }, { "conjuracao", 1.3, 1.3 }, { "poder", 1.6, 2.4 } };
inline constexpr Value V_bencao[] = { { "energia", 20.0, 20.0 }, { "recarga", 2.0, 2.0 }, { "duracao", 300.0, 300.0 }, { "reforca_dano", 0.04, 0.1 } };
inline constexpr Value V_passo_ligeiro[] = { { "energia", 16.0, 16.0 }, { "recarga", 2.0, 2.0 }, { "duracao", 180.0, 180.0 }, { "velocidade", 0.03, 0.08 } };
inline constexpr Value V_escudo_de_fe[] = { { "energia", 14.0, 20.0 }, { "recarga", 12.0, 12.0 }, { "absorve", 1.2, 2.4 }, { "duracao", 12.0, 12.0 } };
inline constexpr Value V_pericia_com_martelo[] = { { "energia", 0.0, 0.0 }, { "reforca_dano", 0.03, 0.15 } };
inline constexpr Value V_devocao[] = { { "energia", 0.0, 0.0 }, { "reforca_cura", 0.04, 0.2 }, { "energia_por_segundo", 0.05, 0.25 } };
inline constexpr Value V_tiro_focado[] = { { "energia", 7.0, 10.0 }, { "recarga", 5.0, 5.0 }, { "poder", 1.7, 2.3 } };
inline constexpr Value V_tiro_duplo[] = { { "energia", 6.0, 9.0 }, { "recarga", 4.0, 4.0 }, { "poder", 1.4, 1.8 } };
inline constexpr Value V_chuva_de_flechas[] = { { "energia", 14.0, 18.0 }, { "recarga", 9.0, 9.0 }, { "poder", 1.0, 1.6 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_concentracao[] = { { "energia", 12.0, 12.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "reforca_dano", 0.04, 0.12 } };
inline constexpr Value V_recuo[] = { { "energia", 8.0, 8.0 }, { "recarga", 12.0, 8.0 } };
inline constexpr Value V_olho_treinado[] = { { "energia", 0.0, 0.0 }, { "critico", 0.01, 0.05 }, { "reforca_dano", 0.02, 0.08 } };
inline constexpr Value V_impeto[] = { { "energia", 0.0, 0.0 }, { "dano_por_impeto", 0.01, 0.03 } };
inline constexpr Value V_ordem_de_ataque[] = { { "energia", 16.0, 16.0 }, { "recarga", 40.0, 40.0 }, { "duracao", 15.0, 15.0 }, { "reforca_dano", 0.05, 0.15 } };
inline constexpr Value V_mestre_de_armas[] = { { "energia", 0.0, 0.0 }, { "reforca_dano", 0.01, 0.05 } };
inline constexpr Value V_contragolpe[] = { { "energia", 8.0, 11.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.9, 2.8 } };
inline constexpr Value V_meia_lua[] = { { "energia", 12.0, 16.0 }, { "recarga", 6.0, 6.0 }, { "poder", 1.4, 2.2 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_cadencia[] = { { "energia", 14.0, 14.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "velocidade", 0.1, 0.3 } };
inline constexpr Value V_redemoinho[] = { { "energia", 14.0, 18.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.5, 2.3 }, { "alvos", 8.0, 8.0 } };
inline constexpr Value V_golpe_final[] = { { "energia", 14.0, 20.0 }, { "recarga", 11.0, 11.0 }, { "poder", 2.6, 3.8 }, { "ganho_alvo_ferido", 0.5, 0.5 } };
inline constexpr Value V_muralha_de_lancas[] = { { "energia", 12.0, 16.0 }, { "recarga", 9.0, 9.0 }, { "poder", 1.3, 1.9 }, { "alvos", 5.0, 5.0 } };
inline constexpr Value V_fileira[] = { { "energia", 12.0, 16.0 }, { "recarga", 7.0, 7.0 }, { "poder", 1.4, 2.1 }, { "alvos", 4.0, 4.0 } };
inline constexpr Value V_justa[] = { { "energia", 14.0, 18.0 }, { "recarga", 9.0, 9.0 }, { "poder", 2.5, 3.8 } };
inline constexpr Value V_atropelar[] = { { "energia", 14.0, 18.0 }, { "recarga", 10.0, 10.0 }, { "poder", 1.3, 2.0 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_luz_da_lampada[] = { { "energia", 12.0, 12.0 }, { "recarga", 10.0, 10.0 }, { "alvos", 8.0, 8.0 }, { "duracao", 6.0, 10.0 } };
inline constexpr Value V_vigilia[] = { { "energia", 20.0, 20.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 10.0, 10.0 }, { "dano_sofrido", -0.05, -0.15 } };
inline constexpr Value V_mao_que_levanta[] = { { "energia", 14.0, 18.0 }, { "recarga", 10.0, 10.0 }, { "cura", 1.0, 1.8 } };
inline constexpr Value V_arma_consagrada[] = { { "energia", 14.0, 14.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "reforca_dano", 0.04, 0.12 } };
inline constexpr Value V_postura_de_escudo[] = { { "energia", 0.0, 0.0 }, { "dano_sofrido", -0.08, -0.3 } };
inline constexpr Value V_pancada_de_escudo[] = { { "energia", 8.0, 10.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.0, 1.5 }, { "atordoa", 1.0, 2.0 } };
inline constexpr Value V_lancar_escudo[] = { { "energia", 12.0, 15.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.3, 2.0 }, { "alvos", 3.0, 3.0 } };
inline constexpr Value V_quebra_elmo[] = { { "energia", 12.0, 15.0 }, { "recarga", 9.0, 9.0 }, { "poder", 1.6, 2.4 }, { "exposto", 0.05, 0.15 }, { "exposto_dura", 8.0, 8.0 } };
inline constexpr Value V_martelo_da_promessa[] = { { "energia", 14.0, 18.0 }, { "recarga", 10.0, 10.0 }, { "poder", 2.4, 3.6 } };
inline constexpr Value V_roda_de_ferro[] = { { "energia", 12.0, 16.0 }, { "recarga", 6.0, 6.0 }, { "poder", 1.3, 2.0 }, { "alvos", 8.0, 8.0 } };
inline constexpr Value V_contrato[] = { { "energia", 0.0, 0.0 }, { "velocidade_por_acerto_seguido", 0.01, 0.025 } };
inline constexpr Value V_duas_armas[] = { { "energia", 0.0, 0.0 }, { "segunda_arma", 0.15, 0.4 } };
inline constexpr Value V_sangue_frio[] = { { "energia", 14.0, 14.0 }, { "recarga", 40.0, 40.0 }, { "duracao", 20.0, 20.0 }, { "reforca_dano", 0.05, 0.15 } };
inline constexpr Value V_lamina_envenenada[] = { { "energia", 10.0, 13.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.0, 1.4 }, { "corrosao", 0.12, 0.24 }, { "corrosao_dura", 8.0, 8.0 } };
inline constexpr Value V_faca_de_arremesso[] = { { "energia", 8.0, 10.0 }, { "recarga", 6.0, 6.0 }, { "poder", 1.3, 1.9 } };
inline constexpr Value V_poeira_nos_olhos[] = { { "energia", 8.0, 8.0 }, { "recarga", 14.0, 14.0 }, { "poder", 0.5, 0.8 }, { "enfraquece", 0.1, 0.25 }, { "enfraquece_dura", 6.0, 6.0 } };
inline constexpr Value V_passo_de_lado[] = { { "energia", 10.0, 10.0 }, { "recarga", 20.0, 20.0 }, { "duracao", 6.0, 6.0 }, { "esquiva", 0.1, 0.3 } };
inline constexpr Value V_cem_cortes[] = { { "energia", 13.0, 17.0 }, { "recarga", 9.0, 9.0 }, { "poder", 2.8, 4.2 } };
inline constexpr Value V_cruzada[] = { { "energia", 11.0, 14.0 }, { "recarga", 7.0, 7.0 }, { "poder", 1.3, 2.0 }, { "alvos", 3.0, 3.0 } };
inline constexpr Value V_ponto_cego[] = { { "energia", 12.0, 16.0 }, { "recarga", 10.0, 10.0 }, { "poder", 2.2, 3.4 } };
inline constexpr Value V_punhado_de_facas[] = { { "energia", 12.0, 16.0 }, { "recarga", 9.0, 9.0 }, { "poder", 1.2, 1.8 }, { "alvos", 4.0, 4.0 } };
inline constexpr Value V_tempera[] = { { "energia", 0.0, 0.0 }, { "reforca_dano", 0.03, 0.08 } };
inline constexpr Value V_bigorna_de_campo[] = { { "energia", 20.0, 20.0 }, { "recarga", 60.0, 60.0 }, { "conjuracao", 1.5, 1.5 }, { "duracao", 60.0, 60.0 }, { "reforca_dano", 0.03, 0.08 } };
inline constexpr Value V_amassar_armadura[] = { { "energia", 12.0, 15.0 }, { "recarga", 9.0, 9.0 }, { "poder", 1.4, 2.1 }, { "exposto", 0.05, 0.15 }, { "exposto_dura", 8.0, 8.0 } };
inline constexpr Value V_couraca_remendada[] = { { "energia", 14.0, 18.0 }, { "recarga", 16.0, 16.0 }, { "absorve", 1.0, 2.0 }, { "duracao", 12.0, 12.0 } };
inline constexpr Value V_brasa_viva[] = { { "energia", 12.0, 15.0 }, { "recarga", 10.0, 10.0 }, { "poder", 0.6, 0.9 }, { "alvos", 4.0, 4.0 }, { "corrosao", 0.08, 0.16 }, { "corrosao_dura", 6.0, 6.0 } };
inline constexpr Value V_rachar[] = { { "energia", 14.0, 19.0 }, { "recarga", 10.0, 10.0 }, { "poder", 2.4, 3.6 } };
inline constexpr Value V_derrubada[] = { { "energia", 13.0, 17.0 }, { "recarga", 7.0, 7.0 }, { "poder", 1.3, 1.9 }, { "alvos", 5.0, 5.0 } };
inline constexpr Value V_malhar[] = { { "energia", 13.0, 17.0 }, { "recarga", 8.0, 8.0 }, { "poder", 2.3, 3.4 }, { "lentidao", 0.15, 0.35 }, { "lentidao_dura", 5.0, 5.0 } };
inline constexpr Value V_tremor[] = { { "energia", 14.0, 18.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.2, 1.9 }, { "alvos", 8.0, 8.0 }, { "lentidao", 0.2, 0.4 }, { "lentidao_dura", 5.0, 5.0 } };
inline constexpr Value V_carga[] = { { "energia", 0.0, 0.0 }, { "dano_por_carga", 0.05, 0.09 } };
inline constexpr Value V_diluvio[] = { { "energia", 12.0, 14.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 0.8, 0.8 }, { "poder", 0.6, 1.0 }, { "alvos", 8.0, 8.0 }, { "exposto", 0.05, 0.15 }, { "exposto_dura", 10.0, 10.0 } };
inline constexpr Value V_tempestade[] = { { "energia", 24.0, 32.0 }, { "recarga", 9.0, 9.0 }, { "conjuracao", 3.0, 3.0 }, { "poder", 1.7, 2.6 }, { "alvos", 8.0, 8.0 } };
inline constexpr Value V_nevasca[] = { { "energia", 26.0, 34.0 }, { "recarga", 14.0, 14.0 }, { "conjuracao", 3.2, 3.2 }, { "poder", 1.5, 2.3 }, { "alvos", 8.0, 8.0 }, { "lentidao", 0.3, 0.5 }, { "lentidao_dura", 6.0, 6.0 } };
inline constexpr Value V_chao_em_brasas[] = { { "energia", 18.0, 24.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 1.8, 1.8 }, { "poder", 0.35, 0.55 }, { "alvos", 8.0, 8.0 }, { "duracao", 6.0, 6.0 } };
inline constexpr Value V_anel_de_gelo[] = { { "energia", 14.0, 18.0 }, { "recarga", 20.0, 20.0 }, { "conjuracao", 0.3, 0.3 }, { "poder", 0.8, 1.2 }, { "alvos", 8.0, 8.0 }, { "prende", 1.5, 3.0 } };
inline constexpr Value V_queda_do_ceu[] = { { "energia", 40.0, 52.0 }, { "recarga", 35.0, 35.0 }, { "conjuracao", 4.5, 4.5 }, { "poder", 3.2, 4.8 }, { "alvos", 8.0, 8.0 }, { "atordoa", 1.0, 2.0 } };
inline constexpr Value V_espirito_do_lobo[] = { { "energia", 18.0, 18.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "reforca_dano", 0.05, 0.12 } };
inline constexpr Value V_espirito_do_urso[] = { { "energia", 18.0, 18.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "dano_sofrido", -0.04, -0.12 } };
inline constexpr Value V_espirito_do_falcao[] = { { "energia", 18.0, 18.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "velocidade", 0.04, 0.1 } };
inline constexpr Value V_espirito_do_rio[] = { { "energia", 24.0, 32.0 }, { "recarga", 16.0, 16.0 }, { "conjuracao", 1.5, 1.5 }, { "cura", 0.3, 0.55 }, { "duracao", 10.0, 10.0 } };
inline constexpr Value V_toque_fantasma[] = { { "energia", 12.0, 16.0 }, { "recarga", 1.0, 1.0 }, { "conjuracao", 1.5, 1.5 }, { "poder", 1.8, 2.7 } };
inline constexpr Value V_voz_dos_antigos[] = { { "energia", 18.0, 24.0 }, { "recarga", 9.0, 9.0 }, { "conjuracao", 1.8, 1.8 }, { "poder", 1.3, 2.0 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_corte_da_alma[] = { { "energia", 11.0, 15.0 }, { "recarga", 6.0, 6.0 }, { "poder", 2.0, 3.1 } };
inline constexpr Value V_afinidade[] = { { "energia", 0.0, 0.0 }, { "dano_por_acerto_seguido", 0.006, 0.014 } };
inline constexpr Value V_labareda[] = { { "energia", 14.0, 18.0 }, { "recarga", 6.0, 6.0 }, { "conjuracao", 1.4, 1.4 }, { "poder", 1.6, 2.3 }, { "corrosao", 0.1, 0.18 }, { "corrosao_dura", 6.0, 6.0 } };
inline constexpr Value V_espinho_de_pedra[] = { { "energia", 12.0, 15.0 }, { "recarga", 10.0, 10.0 }, { "conjuracao", 1.0, 1.0 }, { "poder", 1.2, 1.8 }, { "exposto", 0.05, 0.15 }, { "exposto_dura", 10.0, 10.0 } };
inline constexpr Value V_lamina_de_ar[] = { { "energia", 12.0, 15.0 }, { "recarga", 6.0, 6.0 }, { "poder", 1.6, 2.4 } };
inline constexpr Value V_afogar[] = { { "energia", 12.0, 15.0 }, { "recarga", 8.0, 8.0 }, { "conjuracao", 1.2, 1.2 }, { "poder", 1.6, 2.3 }, { "lentidao", 0.25, 0.45 }, { "lentidao_dura", 5.0, 5.0 } };
inline constexpr Value V_confluencia[] = { { "energia", 26.0, 34.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 2.6, 2.6 }, { "poder", 3.6, 5.4 } };
inline constexpr Value V_foco_absoluto[] = { { "energia", 20.0, 20.0 }, { "recarga", 45.0, 45.0 }, { "duracao", 15.0, 15.0 }, { "reforca_dano", 0.06, 0.15 } };
inline constexpr Value V_vela_dos_mortos[] = { { "energia", 0.0, 0.0 }, { "dano_por_mal", 0.01, 0.03 } };
inline constexpr Value V_praga[] = { { "energia", 14.0, 18.0 }, { "recarga", 8.0, 8.0 }, { "conjuracao", 1.0, 1.0 }, { "poder", 0.5, 0.8 }, { "alvos", 4.0, 4.0 }, { "corrosao", 0.12, 0.2 }, { "corrosao_dura", 10.0, 10.0 } };
inline constexpr Value V_definhar[] = { { "energia", 12.0, 14.0 }, { "recarga", 10.0, 10.0 }, { "conjuracao", 0.8, 0.8 }, { "poder", 0.6, 0.9 }, { "alvos", 3.0, 3.0 }, { "enfraquece", 0.06, 0.18 }, { "enfraquece_dura", 10.0, 10.0 } };
inline constexpr Value V_maldicao[] = { { "energia", 12.0, 14.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 0.8, 0.8 }, { "poder", 0.6, 1.0 }, { "alvos", 3.0, 3.0 }, { "exposto", 0.05, 0.15 }, { "exposto_dura", 10.0, 10.0 } };
inline constexpr Value V_mao_da_cova[] = { { "energia", 14.0, 18.0 }, { "recarga", 18.0, 18.0 }, { "conjuracao", 1.2, 1.2 }, { "poder", 0.8, 1.2 }, { "alvos", 4.0, 4.0 }, { "prende", 1.5, 3.0 } };
inline constexpr Value V_chamar_espirito[] = { { "energia", 18.0, 24.0 }, { "recarga", 14.0, 14.0 }, { "conjuracao", 1.2, 1.2 }, { "poder", 0.25, 0.45 }, { "alvos", 1.0, 1.0 }, { "duracao", 12.0, 12.0 }, { "intervalo", 1.0, 1.0 } };
inline constexpr Value V_fogo_fatuo[] = { { "energia", 14.0, 18.0 }, { "recarga", 1.5, 1.5 }, { "conjuracao", 1.6, 1.6 }, { "poder", 2.4, 3.6 } };
inline constexpr Value V_colheita[] = { { "energia", 16.0, 22.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 1.4, 1.4 }, { "poder", 1.8, 2.7 }, { "devolve_vida", 0.15, 0.35 } };
inline constexpr Value V_pacto_sombrio[] = { { "energia", 8.0, 8.0 }, { "recarga", 40.0, 40.0 }, { "duracao", 20.0, 20.0 }, { "reforca_dano", 0.06, 0.15 } };
inline constexpr Value V_uncao[] = { { "energia", 0.0, 0.0 }, { "cura_que_passa", 0.1, 0.3 } };
inline constexpr Value V_cura_em_grupo[] = { { "energia", 24.0, 32.0 }, { "recarga", 10.0, 10.0 }, { "conjuracao", 1.8, 1.8 }, { "cura", 1.2, 1.9 } };
inline constexpr Value V_socorro[] = { { "energia", 20.0, 28.0 }, { "recarga", 18.0, 18.0 }, { "cura", 2.4, 3.8 } };
inline constexpr Value V_santuario[] = { { "energia", 28.0, 36.0 }, { "recarga", 20.0, 20.0 }, { "conjuracao", 1.8, 1.8 }, { "cura", 0.35, 0.6 }, { "duracao", 8.0, 8.0 } };
inline constexpr Value V_ressuscitar[] = { { "energia", 40.0, 40.0 }, { "recarga", 60.0, 30.0 }, { "conjuracao", 4.0, 2.0 }, { "parte_da_vida", 0.2, 0.6 } };
inline constexpr Value V_cantico[] = { { "energia", 24.0, 24.0 }, { "recarga", 60.0, 60.0 }, { "duracao", 30.0, 30.0 }, { "energia_por_segundo", 0.2, 0.6 } };
inline constexpr Value V_intercessao[] = { { "energia", 30.0, 30.0 }, { "recarga", 90.0, 60.0 }, { "duracao", 4.0, 8.0 } };
inline constexpr Value V_exorcismo[] = { { "energia", 18.0, 24.0 }, { "recarga", 9.0, 9.0 }, { "conjuracao", 1.2, 1.2 }, { "poder", 1.5, 2.2 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_martelo_de_luz[] = { { "energia", 12.0, 16.0 }, { "recarga", 6.0, 6.0 }, { "poder", 2.0, 3.0 } };
inline constexpr Value V_semente[] = { { "energia", 0.0, 0.0 }, { "reforca_cura", 0.03, 0.15 } };
inline constexpr Value V_bosque[] = { { "energia", 26.0, 34.0 }, { "recarga", 20.0, 20.0 }, { "conjuracao", 1.8, 1.8 }, { "cura", 0.3, 0.5 }, { "duracao", 10.0, 10.0 } };
inline constexpr Value V_pele_de_casca[] = { { "energia", 18.0, 18.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 15.0, 15.0 }, { "dano_sofrido", -0.04, -0.1 } };
inline constexpr Value V_raizes[] = { { "energia", 14.0, 18.0 }, { "recarga", 16.0, 16.0 }, { "conjuracao", 0.8, 0.8 }, { "poder", 0.6, 0.9 }, { "alvos", 5.0, 5.0 }, { "prende", 1.5, 3.0 } };
inline constexpr Value V_enxame[] = { { "energia", 16.0, 20.0 }, { "recarga", 10.0, 10.0 }, { "conjuracao", 1.0, 1.0 }, { "poder", 0.5, 0.8 }, { "alvos", 5.0, 5.0 }, { "corrosao", 0.1, 0.18 }, { "corrosao_dura", 8.0, 8.0 } };
inline constexpr Value V_passo_do_cervo[] = { { "energia", 16.0, 16.0 }, { "recarga", 40.0, 40.0 }, { "duracao", 20.0, 20.0 }, { "velocidade", 0.04, 0.1 } };
inline constexpr Value V_tronco[] = { { "energia", 13.0, 17.0 }, { "recarga", 8.0, 8.0 }, { "poder", 2.6, 3.9 }, { "atordoa", 0.5, 1.0 } };
inline constexpr Value V_abalar_a_terra[] = { { "energia", 14.0, 18.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.4, 2.1 }, { "alvos", 6.0, 6.0 }, { "lentidao", 0.2, 0.4 }, { "lentidao_dura", 5.0, 5.0 } };
inline constexpr Value V_resolucao[] = { { "energia", 0.0, 0.0 }, { "dano_por_acerto_seguido", 0.01, 0.022 } };
inline constexpr Value V_punho_aceso[] = { { "energia", 14.0, 14.0 }, { "recarga", 35.0, 35.0 }, { "duracao", 20.0, 20.0 }, { "reforca_dano", 0.06, 0.16 } };
inline constexpr Value V_corpo_de_rocha[] = { { "energia", 12.0, 12.0 }, { "recarga", 25.0, 25.0 }, { "duracao", 8.0, 8.0 }, { "dano_sofrido", -0.15, -0.35 } };
inline constexpr Value V_palma_aberta[] = { { "energia", 14.0, 18.0 }, { "recarga", 20.0, 20.0 }, { "parte_da_vida", 0.12, 0.25 } };
inline constexpr Value V_mil_passos[] = { { "energia", 9.0, 11.0 }, { "recarga", 10.0, 10.0 }, { "poder", 1.2, 1.7 } };
inline constexpr Value V_toque_do_silencio[] = { { "energia", 9.0, 11.0 }, { "recarga", 12.0, 12.0 }, { "poder", 1.0, 1.5 }, { "atordoa", 0.5, 1.0 } };
inline constexpr Value V_folego_curto[] = { { "energia", 14.0, 14.0 }, { "recarga", 35.0, 35.0 }, { "duracao", 20.0, 20.0 }, { "velocidade", 0.08, 0.22 } };
inline constexpr Value V_sequencia_de_tres[] = { { "energia", 12.0, 16.0 }, { "recarga", 6.0, 6.0 }, { "poder", 2.6, 3.9 } };
inline constexpr Value V_varrida[] = { { "energia", 12.0, 15.0 }, { "recarga", 7.0, 7.0 }, { "poder", 1.3, 2.0 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_sino[] = { { "energia", 13.0, 16.0 }, { "recarga", 9.0, 9.0 }, { "poder", 1.3, 2.0 }, { "alvos", 5.0, 5.0 }, { "atordoa", 0.5, 1.0 } };
inline constexpr Value V_queda_do_martelo[] = { { "energia", 14.0, 18.0 }, { "recarga", 10.0, 10.0 }, { "poder", 2.5, 3.7 } };
inline constexpr Value V_pressagio[] = { { "energia", 0.0, 0.0 }, { "marca_dano", 0.02, 0.05 } };
inline constexpr Value V_mau_pressagio[] = { { "energia", 16.0, 20.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 1.0, 1.0 }, { "poder", 0.4, 0.6 }, { "alvos", 5.0, 5.0 }, { "enfraquece", 0.08, 0.22 }, { "enfraquece_dura", 12.0, 12.0 } };
inline constexpr Value V_veu_rasgado[] = { { "energia", 12.0, 14.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 0.8, 0.8 }, { "poder", 0.6, 1.0 }, { "alvos", 3.0, 3.0 }, { "exposto", 0.05, 0.15 }, { "exposto_dura", 10.0, 10.0 } };
inline constexpr Value V_fardo[] = { { "energia", 14.0, 17.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 0.8, 0.8 }, { "poder", 0.6, 0.9 }, { "alvos", 6.0, 6.0 }, { "lentidao", 0.25, 0.5 }, { "lentidao_dura", 8.0, 8.0 } };
inline constexpr Value V_sussurro[] = { { "energia", 12.0, 16.0 }, { "recarga", 2.0, 2.0 }, { "conjuracao", 1.5, 1.5 }, { "poder", 1.7, 2.5 } };
inline constexpr Value V_sentenca[] = { { "energia", 18.0, 24.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 1.8, 1.8 }, { "poder", 2.6, 3.9 }, { "ganho_alvo_ferido", 0.5, 0.5 } };
inline constexpr Value V_luz_revelada[] = { { "energia", 18.0, 24.0 }, { "recarga", 9.0, 9.0 }, { "conjuracao", 1.4, 1.4 }, { "poder", 1.2, 1.8 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_essencia[] = { { "energia", 0.0, 0.0 }, { "dano_com_essencia", 0.05, 0.15 } };
inline constexpr Value V_trofeus[] = { { "energia", 0.0, 0.0 }, { "reforca_dano", 0.01, 0.05 } };
inline constexpr Value V_flecha_farpada[] = { { "energia", 11.0, 14.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.4, 2.1 }, { "corrosao", 0.12, 0.22 }, { "corrosao_dura", 8.0, 8.0 } };
inline constexpr Value V_ponta_preparada[] = { { "energia", 14.0, 14.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "reforca_dano", 0.05, 0.15 } };
inline constexpr Value V_laco_no_chao[] = { { "energia", 10.0, 12.0 }, { "recarga", 12.0, 9.0 }, { "poder", 0.6, 0.8 }, { "prende", 2.0, 4.0 } };
inline constexpr Value V_tiro_de_abate[] = { { "energia", 18.0, 25.0 }, { "recarga", 15.0, 15.0 }, { "conjuracao", 1.3, 1.3 }, { "poder", 2.8, 4.2 }, { "ganho_alvo_ferido", 0.5, 0.5 } };
inline constexpr Value V_tiro_perfurante[] = { { "energia", 13.0, 18.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.4, 2.1 }, { "alvos", 4.0, 4.0 } };
inline constexpr Value V_esfolar[] = { { "energia", 10.0, 13.0 }, { "recarga", 8.0, 8.0 }, { "poder", 2.0, 3.0 } };
inline constexpr Value V_mira_cravada[] = { { "energia", 0.0, 0.0 }, { "dano_por_acerto_seguido", 0.008, 0.018 } };
inline constexpr Value V_rajada[] = { { "energia", 18.0, 24.0 }, { "recarga", 12.0, 12.0 }, { "conjuracao", 1.8, 1.8 }, { "poder", 3.0, 4.5 } };
inline constexpr Value V_mao_leve[] = { { "energia", 14.0, 14.0 }, { "recarga", 35.0, 35.0 }, { "duracao", 20.0, 20.0 }, { "velocidade", 0.08, 0.22 } };
inline constexpr Value V_respirar_fundo[] = { { "energia", 14.0, 14.0 }, { "recarga", 30.0, 30.0 }, { "duracao", 30.0, 30.0 }, { "reforca_dano", 0.05, 0.15 } };
inline constexpr Value V_tiro_de_misericordia[] = { { "energia", 20.0, 28.0 }, { "recarga", 18.0, 18.0 }, { "conjuracao", 1.5, 1.5 }, { "poder", 3.0, 4.6 }, { "ganho_alvo_ferido", 0.5, 0.5 } };
inline constexpr Value V_tiro_certeiro[] = { { "energia", 12.0, 16.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.8, 2.7 }, { "atordoa", 0.3, 0.6 } };
inline constexpr Value V_flecha_longa[] = { { "energia", 13.0, 18.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.7, 2.5 }, { "alvos", 4.0, 4.0 } };
inline constexpr Value V_vinculo[] = { { "energia", 0.0, 0.0 }, { "poder", 0.45, 0.85 }, { "intervalo", 1.5, 1.5 } };
inline constexpr Value V_atacar[] = { { "energia", 12.0, 16.0 }, { "recarga", 7.0, 7.0 }, { "poder", 2.0, 3.0 } };
inline constexpr Value V_guarda[] = { { "energia", 12.0, 12.0 }, { "recarga", 18.0, 18.0 }, { "alvos", 4.0, 4.0 }, { "duracao", 5.0, 9.0 } };
inline constexpr Value V_acalmar[] = { { "energia", 16.0, 20.0 }, { "recarga", 20.0, 20.0 }, { "alvos", 3.0, 3.0 }, { "duracao", 3.0, 6.0 } };
inline constexpr Value V_virar[] = { { "energia", 20.0, 26.0 }, { "recarga", 24.0, 24.0 }, { "conjuracao", 1.0, 1.0 }, { "duracao", 5.0, 10.0 } };
inline constexpr Value V_alvoroco[] = { { "energia", 18.0, 24.0 }, { "recarga", 10.0, 10.0 }, { "conjuracao", 1.0, 1.0 }, { "poder", 1.2, 1.9 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_flecha_de_sinal[] = { { "energia", 10.0, 13.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.6, 2.4 }, { "exposto", 0.03, 0.08 }, { "exposto_dura", 8.0, 8.0 } };
inline constexpr Value V_terreno[] = { { "energia", 0.0, 0.0 }, { "reforca_dano", 0.03, 0.12 } };
inline constexpr Value V_mina[] = { { "energia", 16.0, 20.0 }, { "recarga", 9.0, 9.0 }, { "poder", 1.8, 2.8 }, { "alvos", 6.0, 6.0 } };
inline constexpr Value V_estrepes[] = { { "energia", 14.0, 17.0 }, { "recarga", 12.0, 12.0 }, { "poder", 0.5, 0.8 }, { "alvos", 6.0, 6.0 }, { "corrosao", 0.08, 0.15 }, { "corrosao_dura", 8.0, 8.0 }, { "lentidao", 0.2, 0.4 }, { "lentidao_dura", 8.0, 8.0 } };
inline constexpr Value V_rede[] = { { "energia", 14.0, 16.0 }, { "recarga", 20.0, 20.0 }, { "poder", 0.4, 0.6 }, { "alvos", 6.0, 6.0 }, { "prende", 2.0, 3.0 } };
inline constexpr Value V_poco[] = { { "energia", 16.0, 21.0 }, { "recarga", 14.0, 14.0 }, { "poder", 2.6, 4.0 }, { "prende", 1.0, 2.0 } };
inline constexpr Value V_fumaca[] = { { "energia", 12.0, 15.0 }, { "recarga", 16.0, 16.0 }, { "poder", 0.3, 0.5 }, { "alvos", 5.0, 5.0 }, { "enfraquece", 0.08, 0.2 }, { "enfraquece_dura", 8.0, 8.0 } };
inline constexpr Value V_campo_minado[] = { { "energia", 28.0, 36.0 }, { "recarga", 30.0, 30.0 }, { "poder", 2.4, 3.6 }, { "alvos", 8.0, 8.0 } };
inline constexpr Value V_tiro_nos_tendoes[] = { { "energia", 11.0, 14.0 }, { "recarga", 8.0, 8.0 }, { "poder", 1.5, 2.2 }, { "corrosao", 0.08, 0.15 }, { "corrosao_dura", 6.0, 6.0 }, { "lentidao", 0.2, 0.4 }, { "lentidao_dura", 5.0, 5.0 } };

inline constexpr Skill SKILLS[] = {
	{ "golpe_pesado", "Golpe Pesado", "golpe", "", false, V_golpe_pesado, 3 },
	{ "investida", "Investida", "golpe", "", false, V_investida, 4 },
	{ "corte_amplo", "Corte Amplo", "golpe", "", false, V_corte_amplo, 4 },
	{ "provocar", "Provocar", "provocar", "", false, V_provocar, 4 },
	{ "firmeza", "Firmeza", "reforco_proprio", "", false, V_firmeza, 4 },
	{ "pericia_com_armas", "Perícia com Armas", "passiva", "", false, V_pericia_com_armas, 2 },
	{ "folego_de_batalha", "Fôlego de Batalha", "passiva", "", false, V_folego_de_batalha, 2 },
	{ "chama", "Chama", "golpe", "fogo", false, V_chama, 4 },
	{ "jato_de_agua", "Jato de Água", "golpe", "agua", false, V_jato_de_agua, 6 },
	{ "estaca_de_pedra", "Estaca de Pedra", "golpe", "terra", false, V_estaca_de_pedra, 5 },
	{ "sopro", "Sopro", "golpe", "vento", false, V_sopro, 5 },
	{ "muro_de_terra", "Muro de Terra", "escudo", "terra", false, V_muro_de_terra, 4 },
	{ "estudo_dos_elementos", "Estudo dos Elementos", "passiva", "", false, V_estudo_dos_elementos, 2 },
	{ "mente_calma", "Mente Calma", "passiva", "", false, V_mente_calma, 2 },
	{ "cura", "Cura", "cura", "", false, V_cura, 4 },
	{ "luz_ferina", "Luz Ferina", "golpe", "sagrado", true, V_luz_ferina, 4 },
	{ "bencao", "Bênção", "reforco_do_grupo", "", false, V_bencao, 4 },
	{ "passo_ligeiro", "Passo Ligeiro", "reforco_do_grupo", "", false, V_passo_ligeiro, 4 },
	{ "escudo_de_fe", "Escudo de Fé", "escudo", "", false, V_escudo_de_fe, 4 },
	{ "pericia_com_martelo", "Perícia com Martelo", "passiva", "", false, V_pericia_com_martelo, 2 },
	{ "devocao", "Devoção", "passiva", "", false, V_devocao, 3 },
	{ "tiro_focado", "Tiro Focado", "golpe", "", false, V_tiro_focado, 3 },
	{ "tiro_duplo", "Tiro Duplo", "golpe", "", false, V_tiro_duplo, 3 },
	{ "chuva_de_flechas", "Chuva de Flechas", "golpe", "", false, V_chuva_de_flechas, 4 },
	{ "concentracao", "Concentração", "reforco_proprio", "", false, V_concentracao, 4 },
	{ "recuo", "Recuo", "recuo", "", false, V_recuo, 2 },
	{ "olho_treinado", "Olho Treinado", "passiva", "", false, V_olho_treinado, 3 },
	{ "braco_longo", "Braço Longo", "a_definir", "", false, nullptr, 0 },
	{ "impeto", "Ímpeto", "passiva", "", false, V_impeto, 2 },
	{ "ordem_de_ataque", "Ordem de Ataque", "reforco_do_grupo", "", false, V_ordem_de_ataque, 4 },
	{ "mestre_de_armas", "Mestre de Armas", "passiva", "", false, V_mestre_de_armas, 2 },
	{ "romper", "Romper", "a_definir", "", false, nullptr, 0 },
	{ "estandarte", "Estandarte", "a_definir", "", false, nullptr, 0 },
	{ "montaria", "Montaria", "a_definir", "", false, nullptr, 0 },
	{ "contragolpe", "Contragolpe", "golpe", "", false, V_contragolpe, 3 },
	{ "meia_lua", "Meia-Lua", "golpe", "", false, V_meia_lua, 4 },
	{ "cadencia", "Cadência", "reforco_proprio", "", false, V_cadencia, 4 },
	{ "redemoinho", "Redemoinho", "golpe", "", false, V_redemoinho, 4 },
	{ "golpe_final", "Golpe Final", "golpe", "", false, V_golpe_final, 4 },
	{ "muralha_de_lancas", "Muralha de Lanças", "golpe", "", false, V_muralha_de_lancas, 4 },
	{ "fileira", "Fileira", "golpe", "", false, V_fileira, 4 },
	{ "justa", "Justa", "golpe", "", false, V_justa, 3 },
	{ "atropelar", "Atropelar", "golpe", "", false, V_atropelar, 4 },
	{ "pavio", "Pavio", "a_definir", "", false, nullptr, 0 },
	{ "luz_da_lampada", "Luz da Lâmpada", "provocar", "", false, V_luz_da_lampada, 4 },
	{ "vigilia", "Vigília", "reforco_do_grupo", "", false, V_vigilia, 4 },
	{ "juramento", "Juramento", "a_definir", "", false, nullptr, 0 },
	{ "mao_que_levanta", "Mão que Levanta", "cura", "", false, V_mao_que_levanta, 3 },
	{ "arma_consagrada", "Arma Consagrada", "reforco_proprio", "sagrado", false, V_arma_consagrada, 4 },
	{ "postura_de_escudo", "Postura de Escudo", "passiva", "", false, V_postura_de_escudo, 2 },
	{ "pancada_de_escudo", "Pancada de Escudo", "golpe", "", false, V_pancada_de_escudo, 4 },
	{ "lancar_escudo", "Lançar Escudo", "golpe", "", false, V_lancar_escudo, 4 },
	{ "quebra_elmo", "Quebra-Elmo", "golpe", "", false, V_quebra_elmo, 5 },
	{ "martelo_da_promessa", "Martelo da Promessa", "golpe", "sagrado", false, V_martelo_da_promessa, 3 },
	{ "roda_de_ferro", "Roda de Ferro", "golpe", "", false, V_roda_de_ferro, 4 },
	{ "contrato", "Contrato", "passiva", "", false, V_contrato, 2 },
	{ "duas_armas", "Duas Armas", "passiva", "", false, V_duas_armas, 2 },
	{ "sangue_frio", "Sangue-Frio", "reforco_proprio", "", false, V_sangue_frio, 4 },
	{ "lamina_envenenada", "Lâmina Envenenada", "golpe", "", false, V_lamina_envenenada, 5 },
	{ "faca_de_arremesso", "Faca de Arremesso", "golpe", "", false, V_faca_de_arremesso, 3 },
	{ "poeira_nos_olhos", "Poeira nos Olhos", "golpe", "", false, V_poeira_nos_olhos, 5 },
	{ "passo_de_lado", "Passo de Lado", "reforco_proprio", "", false, V_passo_de_lado, 4 },
	{ "cem_cortes", "Cem Cortes", "golpe", "", false, V_cem_cortes, 3 },
	{ "cruzada", "Cruzada", "golpe", "", false, V_cruzada, 4 },
	{ "ponto_cego", "Ponto Cego", "golpe", "", false, V_ponto_cego, 3 },
	{ "punhado_de_facas", "Punhado de Facas", "golpe", "", false, V_punhado_de_facas, 4 },
	{ "tempera", "Têmpera", "passiva", "", false, V_tempera, 2 },
	{ "bigorna_de_campo", "Bigorna de Campo", "reforco_do_grupo", "", false, V_bigorna_de_campo, 5 },
	{ "amassar_armadura", "Amassar Armadura", "golpe", "", false, V_amassar_armadura, 5 },
	{ "couraca_remendada", "Couraça Remendada", "escudo", "", false, V_couraca_remendada, 4 },
	{ "brasa_viva", "Brasa Viva", "golpe", "fogo", false, V_brasa_viva, 6 },
	{ "forjar", "Forjar", "a_definir", "", false, nullptr, 0 },
	{ "obra_prima", "Obra-Prima", "a_definir", "", false, nullptr, 0 },
	{ "rachar", "Rachar", "golpe", "", false, V_rachar, 3 },
	{ "derrubada", "Derrubada", "golpe", "", false, V_derrubada, 4 },
	{ "malhar", "Malhar", "golpe", "", false, V_malhar, 5 },
	{ "tremor", "Tremor", "golpe", "", false, V_tremor, 6 },
	{ "carga", "Carga", "passiva", "", false, V_carga, 2 },
	{ "diluvio", "Dilúvio", "golpe", "agua", false, V_diluvio, 7 },
	{ "tempestade", "Tempestade", "golpe", "raio", false, V_tempestade, 5 },
	{ "nevasca", "Nevasca", "golpe", "gelo", false, V_nevasca, 7 },
	{ "chao_em_brasas", "Chão em Brasas", "area_no_chao", "fogo", false, V_chao_em_brasas, 6 },
	{ "anel_de_gelo", "Anel de Gelo", "golpe", "gelo", false, V_anel_de_gelo, 6 },
	{ "queda_do_ceu", "Queda do Céu", "golpe", "", false, V_queda_do_ceu, 6 },
	{ "fincar", "Fincar", "a_definir", "", false, nullptr, 0 },
	{ "replica", "Réplica", "a_definir", "", false, nullptr, 0 },
	{ "companhia", "Companhia", "a_definir", "", false, nullptr, 0 },
	{ "espirito_do_lobo", "Espírito do Lobo", "reforco_do_grupo", "", false, V_espirito_do_lobo, 4 },
	{ "espirito_do_urso", "Espírito do Urso", "reforco_do_grupo", "", false, V_espirito_do_urso, 4 },
	{ "espirito_do_falcao", "Espírito do Falcão", "reforco_do_grupo", "", false, V_espirito_do_falcao, 4 },
	{ "espirito_do_rio", "Espírito do Rio", "cura_no_chao", "", false, V_espirito_do_rio, 5 },
	{ "toque_fantasma", "Toque Fantasma", "golpe", "fantasma", false, V_toque_fantasma, 4 },
	{ "voz_dos_antigos", "Voz dos Antigos", "golpe", "sagrado", false, V_voz_dos_antigos, 5 },
	{ "chamado", "Chamado", "a_definir", "", false, nullptr, 0 },
	{ "totem", "Totem", "a_definir", "", false, nullptr, 0 },
	{ "corte_da_alma", "Corte da Alma", "golpe", "fantasma", false, V_corte_da_alma, 3 },
	{ "afinidade", "Afinidade", "passiva", "", false, V_afinidade, 2 },
	{ "labareda", "Labareda", "golpe", "fogo", false, V_labareda, 6 },
	{ "espinho_de_pedra", "Espinho de Pedra", "golpe", "terra", false, V_espinho_de_pedra, 6 },
	{ "lamina_de_ar", "Lâmina de Ar", "golpe", "vento", false, V_lamina_de_ar, 3 },
	{ "afogar", "Afogar", "golpe", "agua", false, V_afogar, 6 },
	{ "confluencia", "Confluência", "golpe", "", false, V_confluencia, 4 },
	{ "foco_absoluto", "Foco Absoluto", "reforco_proprio", "", false, V_foco_absoluto, 4 },
	{ "dobrar", "Dobrar", "a_definir", "", false, nullptr, 0 },
	{ "gravar", "Gravar", "a_definir", "", false, nullptr, 0 },
	{ "vela_dos_mortos", "Vela dos Mortos", "passiva", "", false, V_vela_dos_mortos, 2 },
	{ "praga", "Praga", "golpe", "trevas", false, V_praga, 7 },
	{ "definhar", "Definhar", "golpe", "trevas", false, V_definhar, 7 },
	{ "maldicao", "Maldição", "golpe", "trevas", false, V_maldicao, 7 },
	{ "mao_da_cova", "Mão da Cova", "golpe", "trevas", false, V_mao_da_cova, 6 },
	{ "chamar_espirito", "Chamar Espírito", "espirito", "trevas", false, V_chamar_espirito, 7 },
	{ "fogo_fatuo", "Fogo-Fátuo", "golpe", "fogo", false, V_fogo_fatuo, 4 },
	{ "colheita", "Colheita", "golpe", "trevas", false, V_colheita, 5 },
	{ "pacto_sombrio", "Pacto Sombrio", "reforco_proprio", "", false, V_pacto_sombrio, 4 },
	{ "eco", "Eco", "a_definir", "", false, nullptr, 0 },
	{ "procissao", "Procissão", "a_definir", "", false, nullptr, 0 },
	{ "uncao", "Unção", "passiva", "", false, V_uncao, 2 },
	{ "cura_em_grupo", "Cura em Grupo", "cura_em_grupo", "", false, V_cura_em_grupo, 4 },
	{ "socorro", "Socorro", "cura", "", false, V_socorro, 3 },
	{ "santuario", "Santuário", "cura_no_chao", "", false, V_santuario, 5 },
	{ "ressuscitar", "Ressuscitar", "levantar", "", false, V_ressuscitar, 4 },
	{ "cantico", "Cântico", "reforco_do_grupo", "", false, V_cantico, 4 },
	{ "intercessao", "Intercessão", "salvar", "", false, V_intercessao, 3 },
	{ "exorcismo", "Exorcismo", "golpe", "sagrado", true, V_exorcismo, 5 },
	{ "martelo_de_luz", "Martelo de Luz", "golpe", "sagrado", false, V_martelo_de_luz, 3 },
	{ "halo", "Halo", "a_definir", "", false, nullptr, 0 },
	{ "semente", "Semente", "passiva", "", false, V_semente, 2 },
	{ "bosque", "Bosque", "cura_no_chao", "", false, V_bosque, 5 },
	{ "pele_de_casca", "Pele de Casca", "reforco_do_grupo", "", false, V_pele_de_casca, 4 },
	{ "raizes", "Raízes", "golpe", "", true, V_raizes, 6 },
	{ "enxame", "Enxame", "golpe", "", true, V_enxame, 7 },
	{ "passo_do_cervo", "Passo do Cervo", "reforco_do_grupo", "", false, V_passo_do_cervo, 4 },
	{ "flor_de_cura", "Flor de Cura", "a_definir", "", false, nullptr, 0 },
	{ "tronco", "Tronco", "golpe", "", false, V_tronco, 4 },
	{ "abalar_a_terra", "Abalar a Terra", "golpe", "", false, V_abalar_a_terra, 6 },
	{ "trepadeira", "Trepadeira", "a_definir", "", false, nullptr, 0 },
	{ "resolucao", "Resolução", "passiva", "", false, V_resolucao, 2 },
	{ "punho_aceso", "Punho Aceso", "reforco_proprio", "", false, V_punho_aceso, 4 },
	{ "corpo_de_rocha", "Corpo de Rocha", "reforco_proprio", "", false, V_corpo_de_rocha, 4 },
	{ "palma_aberta", "Palma Aberta", "cura_propria", "", false, V_palma_aberta, 3 },
	{ "mil_passos", "Mil Passos", "golpe", "", false, V_mil_passos, 3 },
	{ "toque_do_silencio", "Toque do Silêncio", "golpe", "", false, V_toque_do_silencio, 4 },
	{ "folego_curto", "Fôlego Curto", "reforco_proprio", "", false, V_folego_curto, 4 },
	{ "sequencia_de_tres", "Sequência de Três", "golpe", "", false, V_sequencia_de_tres, 3 },
	{ "varrida", "Varrida", "golpe", "", false, V_varrida, 4 },
	{ "sino", "Sino", "golpe", "", false, V_sino, 5 },
	{ "queda_do_martelo", "Queda do Martelo", "golpe", "", false, V_queda_do_martelo, 3 },
	{ "pressagio", "Presságio", "passiva", "", false, V_pressagio, 2 },
	{ "mau_pressagio", "Mau Presságio", "golpe", "", true, V_mau_pressagio, 7 },
	{ "veu_rasgado", "Véu Rasgado", "golpe", "", true, V_veu_rasgado, 7 },
	{ "fardo", "Fardo", "golpe", "", true, V_fardo, 7 },
	{ "visao", "Visão", "a_definir", "", false, nullptr, 0 },
	{ "sussurro", "Sussurro", "golpe", "fantasma", true, V_sussurro, 4 },
	{ "sentenca", "Sentença", "golpe", "trevas", true, V_sentenca, 5 },
	{ "luz_revelada", "Luz Revelada", "golpe", "sagrado", true, V_luz_revelada, 5 },
	{ "veredito", "Veredito", "a_definir", "", false, nullptr, 0 },
	{ "olho_aberto", "Olho Aberto", "a_definir", "", false, nullptr, 0 },
	{ "essencia", "Essência", "passiva", "", false, V_essencia, 2 },
	{ "trofeus", "Troféus", "passiva", "", false, V_trofeus, 2 },
	{ "flecha_farpada", "Flecha Farpada", "golpe", "", false, V_flecha_farpada, 5 },
	{ "ponta_preparada", "Ponta Preparada", "reforco_proprio", "", false, V_ponta_preparada, 4 },
	{ "laco_no_chao", "Laço no Chão", "golpe", "", false, V_laco_no_chao, 4 },
	{ "tiro_de_abate", "Tiro de Abate", "golpe", "", false, V_tiro_de_abate, 5 },
	{ "capturar", "Capturar", "a_definir", "", false, nullptr, 0 },
	{ "tiro_perfurante", "Tiro Perfurante", "golpe", "", false, V_tiro_perfurante, 4 },
	{ "esfolar", "Esfolar", "golpe", "", false, V_esfolar, 3 },
	{ "mira_cravada", "Mira Cravada", "passiva", "", false, V_mira_cravada, 2 },
	{ "rajada", "Rajada", "golpe", "", false, V_rajada, 4 },
	{ "mao_leve", "Mão Leve", "reforco_proprio", "", false, V_mao_leve, 4 },
	{ "respirar_fundo", "Respirar Fundo", "reforco_proprio", "", false, V_respirar_fundo, 4 },
	{ "tiro_de_misericordia", "Tiro de Misericórdia", "golpe", "", false, V_tiro_de_misericordia, 5 },
	{ "tiro_certeiro", "Tiro Certeiro", "golpe", "", false, V_tiro_certeiro, 4 },
	{ "ponto_fraco", "Ponto Fraco", "a_definir", "", false, nullptr, 0 },
	{ "flecha_longa", "Flecha Longa", "golpe", "", false, V_flecha_longa, 4 },
	{ "vinculo", "Vínculo", "criatura", "", false, V_vinculo, 3 },
	{ "atacar", "Atacar!", "golpe", "", false, V_atacar, 3 },
	{ "guarda", "Guarda", "criatura_guarda", "", false, V_guarda, 4 },
	{ "acalmar", "Acalmar", "acalmar", "", false, V_acalmar, 4 },
	{ "virar", "Virar", "virar", "", false, V_virar, 4 },
	{ "alvoroco", "Alvoroço", "golpe", "", false, V_alvoroco, 5 },
	{ "racao", "Ração", "a_definir", "", false, nullptr, 0 },
	{ "flecha_de_sinal", "Flecha de Sinal", "golpe", "", false, V_flecha_de_sinal, 5 },
	{ "dois_contra_um", "Dois Contra Um", "a_definir", "", false, nullptr, 0 },
	{ "terreno", "Terreno", "passiva", "", false, V_terreno, 2 },
	{ "mina", "Mina", "golpe", "", false, V_mina, 4 },
	{ "estrepes", "Estrepes", "golpe", "", false, V_estrepes, 8 },
	{ "rede", "Rede", "golpe", "", false, V_rede, 5 },
	{ "poco", "Poço", "golpe", "", false, V_poco, 4 },
	{ "fumaca", "Fumaça", "golpe", "", false, V_fumaca, 6 },
	{ "campo_minado", "Campo Minado", "golpe", "", false, V_campo_minado, 4 },
	{ "tiro_nos_tendoes", "Tiro nos Tendões", "golpe", "", false, V_tiro_nos_tendoes, 7 },
	{ "tiro_de_gatilho", "Tiro de Gatilho", "a_definir", "", false, nullptr, 0 },
};

inline constexpr int B_espadachim[] = { 0, 3, 0, 1, 3, 0, 2, 3, 0, 1, 3, 0, 2, 3, 0 };
inline constexpr int B_mago[] = { 4, 2, 4, 4, 5, 4, 2, 4, 3, 4, 2, 4, 5, 4, 2 };
inline constexpr int B_clerigo[] = { 5, 3, 4, 5, 3, 5, 4, 5, 3, 5, 4, 5, 3, 4, 5 };
inline constexpr int B_arqueiro[] = { 2, 1, 2, 3, 1, 2, 1, 2, 2, 1, 2, 3, 1, 2, 0 };
inline constexpr int B_cavaleiro[] = { 0, 1, 3, 0, 1, 0, 1, 3, 0, 1, 0, 1, 3, 0, 1, 0, 1, 3, 0, 1 };
inline constexpr int B_templario[] = { 3, 0, 5, 3, 3, 3, 0, 5, 3, 3, 3, 0, 5, 3, 3, 3, 0, 5, 3, 3 };
inline constexpr int B_mercenario[] = { 1, 2, 1, 0, 1, 1, 2, 1, 0, 1, 1, 2, 1, 0, 1, 1, 2, 1, 0, 1 };
inline constexpr int B_ferreiro[] = { 0, 3, 0, 0, 2, 0, 3, 0, 0, 2, 0, 3, 0, 0, 2, 0, 3, 0, 0, 2 };
inline constexpr int B_bruxo[] = { 4, 2, 4, 3, 4, 2, 4, 5, 2, 4, 4, 2, 4, 3, 4, 2, 4, 5, 2, 4 };
inline constexpr int B_shaman[] = { 5, 4, 5, 3, 4, 5, 4, 5, 3, 4, 5, 4, 5, 3, 4, 5, 4, 5, 3, 4 };
inline constexpr int B_feiticeiro[] = { 4, 2, 4, 4, 2, 4, 2, 4, 4, 2, 4, 2, 4, 4, 2, 4, 2, 4, 4, 2 };
inline constexpr int B_necromante[] = { 4, 3, 5, 4, 2, 4, 3, 5, 4, 2, 4, 3, 5, 4, 2, 4, 3, 5, 4, 2 };
inline constexpr int B_sacerdote[] = { 5, 3, 5, 4, 5, 4, 3, 5, 2, 4, 5, 3, 5, 4, 5, 4, 3, 5, 2, 4 };
inline constexpr int B_druida[] = { 5, 3, 0, 4, 5, 5, 3, 0, 4, 5, 5, 3, 0, 4, 5, 5, 3, 0, 4, 5 };
inline constexpr int B_monge[] = { 1, 0, 1, 3, 0, 1, 0, 1, 3, 0, 1, 0, 1, 3, 0, 1, 0, 1, 3, 0 };
inline constexpr int B_oraculo[] = { 4, 5, 2, 4, 5, 4, 5, 2, 4, 5, 4, 5, 2, 4, 5, 4, 5, 2, 4, 5 };
inline constexpr int B_cacador[] = { 2, 1, 2, 3, 0, 2, 1, 2, 3, 0, 2, 1, 2, 3, 0, 2, 1, 2, 3, 0 };
inline constexpr int B_atirador[] = { 2, 1, 2, 3, 1, 2, 1, 2, 5, 1, 2, 1, 2, 3, 1, 2, 1, 2, 5, 1 };
inline constexpr int B_domador[] = { 2, 5, 3, 2, 4, 2, 5, 3, 2, 4, 2, 5, 3, 2, 4, 2, 5, 3, 2, 4 };
inline constexpr int B_armadilheiro[] = { 2, 4, 2, 1, 3, 2, 4, 2, 1, 3, 2, 4, 2, 1, 3, 2, 4, 2, 1, 3 };

inline constexpr Class CLASSES[] = {
	{ "aprendiz", 0, "", 10.0, nullptr, 0 },
	{ "espadachim", 1, "aprendiz", 14.0, B_espadachim, 15 },
	{ "mago", 1, "aprendiz", 8.5, B_mago, 15 },
	{ "clerigo", 1, "aprendiz", 12.0, B_clerigo, 15 },
	{ "arqueiro", 1, "aprendiz", 10.5, B_arqueiro, 15 },
	{ "cavaleiro", 2, "espadachim", 14.0, B_cavaleiro, 20 },
	{ "templario", 2, "espadachim", 14.0, B_templario, 20 },
	{ "mercenario", 2, "espadachim", 14.0, B_mercenario, 20 },
	{ "ferreiro", 2, "espadachim", 14.0, B_ferreiro, 20 },
	{ "bruxo", 2, "mago", 8.5, B_bruxo, 20 },
	{ "shaman", 2, "mago", 8.5, B_shaman, 20 },
	{ "feiticeiro", 2, "mago", 8.5, B_feiticeiro, 20 },
	{ "necromante", 2, "mago", 8.5, B_necromante, 20 },
	{ "sacerdote", 2, "clerigo", 12.0, B_sacerdote, 20 },
	{ "druida", 2, "clerigo", 12.0, B_druida, 20 },
	{ "monge", 2, "clerigo", 12.0, B_monge, 20 },
	{ "oraculo", 2, "clerigo", 12.0, B_oraculo, 20 },
	{ "cacador", 2, "arqueiro", 10.5, B_cacador, 20 },
	{ "atirador", 2, "arqueiro", 10.5, B_atirador, 20 },
	{ "domador", 2, "arqueiro", 10.5, B_domador, 20 },
	{ "armadilheiro", 2, "arqueiro", 10.5, B_armadilheiro, 20 },
};
} // namespace gehena
