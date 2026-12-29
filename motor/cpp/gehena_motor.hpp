// Regras de RPG do Gehena em C++17, sem dependencias. As mesmas contas do pacote C# (Rules.cs).
// Conferido por motor/testes/teste.cpp contra o simulador. Porcentagens sao fracoes: 0.1 e 10%.
// Atributos na ordem: forca, agilidade, destreza, vitalidade, intelecto, graca.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <string_view>
#include "gehena_dados.hpp"

namespace gehena {

using Attributes = std::array<int, 6>;
enum class Armor { Light, Medium, Heavy };
enum class Shield { None, Light, Heavy };

template <class T, std::size_t N>
constexpr const T* find( const T (&all)[N], std::string_view id ){
	for( const T& one : all ) if( id == one.id ) return &one;
	return nullptr;
}
inline const Weapon* weapon( std::string_view id ){ return find( WEAPONS, id ); }
inline const Skill* skill( std::string_view id ){ return find( SKILLS, id ); }
inline const Class* job( std::string_view id ){ return find( CLASSES, id ); }

// Valor da habilidade no nivel 1 a 5; 0 se ela nao tem esse valor.
inline double value( const Skill& s, std::string_view key, int level ){
	for( int i = 0; i < s.count; i++ )
		if( key == s.values[i].key ) return s.values[i].first + ( s.values[i].last - s.values[i].first ) * ( level - 1 ) / 4;
	return 0;
}

struct Build {
	const Class* job = nullptr;
	const Weapon* weapon = nullptr;
	int level = 1, class_level = 1, refine = 0;
	Armor armor = Armor::Light;
	Shield shield = Shield::None;
	Attributes attributes{ 5, 5, 5, 5, 5, 5 };
};

struct Sheet {
	Attributes total{};
	double health, energy, energy_per_second, power, magic_power, heal_power, defense, resistance, interval, cast_factor, critical;
};

constexpr int cost_to_raise( int from ){ return 1 + from / 20; }
constexpr int points_at( int level ){ return 5 * ( level - 1 ); }
constexpr int cost_to( int value ){ int sum = 0; for( int i = 5; i < value; i++ ) sum += cost_to_raise( i ); return sum; }
constexpr int monster_xp( int level ){ return 5 * level + 10; }
inline double kills_to_level( int level ){ return 5 + 1.6 * std::pow( level, 1.5 ); }
inline int xp_to_level( int level ){ return static_cast<int>( std::nearbyint( monster_xp( level ) * kills_to_level( level ) ) ); }
inline double kills_to_class_level( int stage, int class_level ){ return ( stage == 1 ? 3.3 : 13.9 ) * std::pow( class_level, 1.5 ); }
inline double xp_factor( int monster_level, int level ){
	const int d = monster_level - level;
	return d > 10 ? .6 : d > 0 ? 1 + .04 * std::min( d, 5 ) : d >= -5 ? 1 : d >= -10 ? .8 : d >= -20 ? .4 : d >= -30 ? .15 : .05;
}
inline double group_share( int members, double bonus_per_extra = .15 ){ return ( 1 + bonus_per_extra * ( std::min( members, 5 ) - 1 ) ) / members; }
inline double reduction( double defense, int attacker_level ){ return defense / ( defense + 100 + 8 * attacker_level ); }
inline double hit_chance( int dexterity, int level, double target_agility, int target_level ){
	return std::clamp( .92 + ( dexterity - target_agility ) / 300 + ( level - target_level ) * .01, .4, 1. );
}

// skill: 1 e o golpe comum, 2.8 e uma habilidade de 280%. roll: sorteio de 0 a 1 para a variacao de 5%.
inline double damage( double power, double skill, double bonus, double exposed, double target_defense, int attacker_level, bool magic, bool critical, double roll = .5 ){
	return power * skill * ( 1 + bonus ) * ( 1 + exposed ) * ( critical ? 1.5 : 1 ) * ( 1 - reduction( target_defense * ( magic ? .8 : 1 ), attacker_level ) ) * ( .95 + .1 * roll );
}
inline double heal( double heal_power, double skill, double bonus ){ return heal_power * skill * ( 1 + bonus ); }

inline Attributes suggest( const Attributes& goal, int level ){
	Attributes a{ 5, 5, 5, 5, 5, 5 };
	int points = points_at( level );
	for( ;; ){
		int best = -1; double done = 0;
		for( int i : { 1, 2, 0, 5, 4, 3 } ){
			if( goal[i] <= 5 || a[i] >= std::min( 99, goal[i] ) || cost_to_raise( a[i] ) > points ) continue;
			const double d = ( a[i] - 5 ) / static_cast<double>( goal[i] - 5 );
			if( best < 0 || d < done || ( d == done && goal[i] > goal[best] ) ){ best = i; done = d; }
		}
		if( best < 0 ) return a;
		points -= cost_to_raise( a[best] ); a[best]++;
	}
}

inline Sheet compute( const Build& b ){
	Sheet s{}; Attributes& t = s.total = b.attributes;
	const auto bonus = [&t]( const Class& c, int level ){ for( int i = 0; i < level / 2 && i < c.bonus_count; i++ ) t[c.bonus[i]]++; };
	if( b.job->stage == 2 ) bonus( *job( b.job->base ), 30 );
	if( b.job->stage >= 1 ) bonus( *b.job, b.class_level );
	const Weapon& w = *b.weapon;
	const int n = b.level, tier = std::max( 1, n / 10 * 10 );
	const double refine = 1 + .02 * b.refine, raw = 10 + 2 * tier;
	s.power = ( std::nearbyint( raw * w.factor * refine ) + n ) * ( 1 + ( t[w.main] + t[w.support] / 2. ) / 100 );
	s.magic_power = w.magic ? s.power : ( raw * refine + n ) * ( 1 + ( std::max( t[4], t[5] ) + std::min( t[4], t[5] ) / 2. ) / 100 );
	s.heal_power = ( raw * ( std::string_view( w.id ) == "cetro" ? 1.2 : 1 ) * refine + n ) * ( 1 + ( t[5] + t[4] / 2. ) / 100 );
	const double armor = b.armor == Armor::Heavy ? 7 : b.armor == Armor::Medium ? 4 : 2.5, ward = b.armor == Armor::Heavy ? 2 : b.armor == Armor::Medium ? 3 : 4;
	const double shield = b.shield == Shield::Heavy ? 10 + 2 * tier : b.shield == Shield::Light ? 5 + tier : 0, slow = b.shield == Shield::Heavy ? 1.06 : b.shield == Shield::Light ? 1.03 : 1;
	s.defense = ( 10 + armor * tier ) * refine + 2 * t[3] + shield;
	s.resistance = ( 10 + ward * tier ) * refine + t[4] + t[5];
	s.health = ( 80 + b.job->health * n ) * ( 1 + t[3] / 100. );
	s.energy = ( 50 + 3 * n ) * ( 1 + t[4] / 100. );
	s.energy_per_second = .015 * s.energy * ( 1 + t[5] / 100. );
	s.interval = w.interval * slow / ( 1 + t[1] / 150. );
	s.cast_factor = 1 / ( 1 + t[2] / 150. );
	s.critical = .02 + t[5] / 400. + t[2] / 800.;
	return s;
}

} // namespace gehena
