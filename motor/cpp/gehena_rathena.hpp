// Ponte entre o motor e as habilidades do rAthena. Usada pelos arquivos que conversores/rathena.py gera.
// A porcentagem do guia entra sobre o ataque calculado pelo rAthena.
#pragma once
#include <memory>
#include <map/skill.hpp>
#include <map/skills/skill_impl.hpp>
#include "gehena_motor.hpp"

namespace gehena::ro {

template <class Base> class Strike final : public Base {
	const Skill& data_;
public:
	Strike( uint16 id, const char* key ) : Base( static_cast<e_skill>( id ) ), data_( *skill( key ) ){}
	void calculateSkillRatio( const Damage*, const block_list*, const block_list*, uint16 lv, int32& ratio, int32 ) const override {
		ratio += static_cast<int32>( 100 * value( data_, "poder", lv ) + .5 ) - 100;
	}
};

} // namespace gehena::ro
