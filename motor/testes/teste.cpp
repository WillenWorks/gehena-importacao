// Confere gehena_motor.hpp contra casos.txt, gerado pelo simulador.
// Visual Studio: cl /std:c++17 /EHsc /W4 /WX /I..\cpp teste.cpp && teste.exe casos.txt
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include "gehena_motor.hpp"
int main( int argc, char** argv ){
	std::ifstream in( argc > 1 ? argv[1] : "casos.txt" ); std::string line; int total = 0, wrong = 0;
	while( std::getline( in, line ) ){
		std::istringstream r( line ); std::string kind; r >> kind; std::vector<double> got, want; const auto rest = [&]{ double x; while( r >> x ) want.push_back( x ); };
		if( kind == "ficha" ){
			std::string job, weapon, armor, shield; gehena::Build b; r >> job >> b.level >> b.class_level >> weapon >> armor >> shield >> b.refine; for( int& x : b.attributes ) r >> x;
			b.job = gehena::job( job ); b.weapon = gehena::weapon( weapon );
			b.armor = armor == "pesada" ? gehena::Armor::Heavy : armor == "media" ? gehena::Armor::Medium : gehena::Armor::Light;
			b.shield = shield == "pesado" ? gehena::Shield::Heavy : shield == "leve" ? gehena::Shield::Light : gehena::Shield::None;
			const auto s = gehena::compute( b ); rest();
			got = { s.health, s.energy, s.energy_per_second, s.power, s.magic_power, s.heal_power, s.defense, s.resistance, s.interval, s.cast_factor, s.critical };
		}else if( kind == "sugere" ){ int n; gehena::Attributes g; r >> n; for( int& x : g ) r >> x; for( int x : gehena::suggest( g, n ) ) got.push_back( x ); rest(); }
		else if( kind == "nivel" ){ int n; r >> n; rest(); got = { double( gehena::points_at( n ) ), double( gehena::monster_xp( n ) ), double( gehena::xp_to_level( n ) ), gehena::kills_to_level( n ), gehena::kills_to_class_level( 1, std::min( 30, n ) ), gehena::kills_to_class_level( 2, std::min( 40, n ) ), double( gehena::cost_to( n ) ) }; }
		else if( kind == "diferenca" ){ int d; r >> d; rest(); got = { gehena::xp_factor( 50 + d, 50 ) }; }
		else if( kind == "acerto" ){ int a, b, d; double c; r >> a >> b >> c >> d; rest(); got = { gehena::hit_chance( a, b, c, d ) }; }
		else if( kind == "reducao" ){ double d; int n; r >> d >> n; rest(); got = { gehena::reduction( d, n ) }; }
		else if( kind == "valor" ){ std::string id, key; int lv; r >> id >> key >> lv; rest(); got = { gehena::value( *gehena::skill( id ), key, lv ) }; }
		bool ok = !got.empty() && got.size() == want.size(); for( std::size_t i = 0; ok && i < got.size(); i++ ) ok = std::abs( got[i] - want[i] ) <= 1e-8 * std::max( 1., std::abs( want[i] ) );
		total++; if( !ok && ++wrong < 6 ) std::printf( "diferente: %s\n", line.c_str() );
	}
	std::printf( "%d casos, %d diferentes\n", total, wrong ); return wrong || !total;
}
