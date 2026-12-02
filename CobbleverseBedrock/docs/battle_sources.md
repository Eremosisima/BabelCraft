# Fuentes seguras para mecánicas Pokémon adaptadas

BabelCraft/CobbleverseBedrock no porta Java arbitrario ni redistribuye ROMs. La mecánica es **adapted**, no 1:1. No se usan fuentes no revisadas. Revisar licencia antes de redistribuir código; este pack no vendora fuentes completas.

## Fuentes seguras

- **Cobblemon / Cobbleverse**
  - `CobblemonTeam/Cobblemon` / `cable-mc/cobblemon`
  - `Cobblemon` data `data/cobblemon/species`, `species_features`, `species_additions`, `global_species_features`
  - `baseStats`, `primaryType`, `secondaryType`, `moves`, `evolutions`, `catchRate`, `baseExperienceYield`, `experienceGroup`, `abilities`, `labels`, `aspects`, `teraType`, `tera_form`
  - Cobblemon usa Pokémon Showdown gen9 internamente. Cobbleverse + Mega Showdown. CobbleverseBedrock (este proyecto independiente).
- **Pokémon Showdown**
  - `smogon/pokemon-showdown` (MIT)
  - `sim`, `sim/SIM-PROTOCOL`, `data`, `data/moves`, `data/pokedex`, `data/rulesets`, `data/text`
  - `gametype singles/doubles/triples/multi/freeforall`; **2vs2=doubles**, **3vs3=triples**
  - `move MOVESPEC mega`, `zmove`, `ultra`, `dynamax`, `gigantamax`, `terastalize`
  - daño/STAB/type chart/crit/random/speed/spread/protect/switches/XP; `tera`, `max`, `maxhp`, `gmax`, `canDynamax`
  - Dynamax/Gigantamax doubling max HP simplified
- **pkmn/engine**
  - `pkmn/engine` MIT
  - `libpkmn`, `update`, `choices`, single/double, protocol/showdown compat. Not embedded; inspired.
- **PokéRogue**
  - `pagefaultgames/pokerogue`
  - `SpeciesFormChange`, `FormChangePhase`, `EvolutionPhase`, `SpeciesFormChangeTeraTrigger`, `SpeciesFormChangeItemTrigger`, `PokemonFormChangeItemModifier`, `MegaEvolutionAccessModifier`, `GigantamaxAccessModifier`, `TerastallizeAccessModifier`, `TerastallizeModifier`, `EvolutionItemModifier`, `EvolutionStatBoosterModifier`
  - evolution level/friendship/trade/item/minLevel/result/variant; forms; Tera; Gigantamax. Not full parity.
- **Pokemon-Essentials / RPG libre** (revisar licencia; no vendora)
  - turnos, elemental weakness, party/inventory, damage, UI; adaptar a Bedrock `@minecraft/server-ui`.
- **Bedrock / BabelCraft**
  - `@minecraft/server`, `@minecraft/server-ui`, `world`, `system`, `ActionFormData`, `player.setDynamicProperty`, `minecraft:inventory`, `minecraft:block`, `minecraft:structure_block`, `.mcstructure`, `minecraft:projectile`, `minecraft:throwable`, `minecraft:food`, `minecraft:block_placer`, `minecraft:material_instances`, `render_controllers`, `molang`.
  - `scripts/pokemon_data.json`, `scripts/starters.json`, `scripts/battle.js`, `scripts/campfire_recipes.js`, `scripts/campfire_pot.js`.
  - `CobbleverseBedrock` proyecto independiente usando `out/cobbleverse_converted` + scripts. No Java.

## REA

`REA.open_binary`, `decompile_*`, `inspect_*`, `search_*`, `close_binary`. Inspeccioné `Cobblemon-fabric-1.7.3+1.21.1.jar` (`sha256 f7c25955176badc444ad6211fc556514fedbdba776227f105fe899f8819d74e3`, zip). No se usan fuentes no revisadas. 

## CobbleverseBedrock

Proyecto independiente en `CobbleverseBedrock/`. Deja en segundo plano el conversor Java→Bedrock.

`CobbleverseBedrock/build.py` copia BP/RP generado + overlay `scripts`; produce `.mcaddon`. 

`CobbleverseBedrock/build_campfire_recipes.py` genera `scripts/campfire_recipes.js` + `.json` desde `data/cobblemon/recipe/campfire_pot`. 

### Campfire pot

- Bloques `cobblemon:campfire_pot_*`.
- Click pot -> **usa entidad cojin** `cobblemon:cojin` / `cobbleverse:cojin` / `minecraft:cojin`, fallback `minecraft:armor_stand` named `cojin`.
- **Form** `@minecraft/server-ui` con **todas las recetas** `CAMPFIRE_RECIPES` (116 en Cobblemon 1.7.3 merged).
- Original `cobblemon:cooking_pot_shapeless`, ingredients, result, `seasoningTag`, `seasoningProcessors`.
- `seasoningTag`, `seasoningProcessors` preservados/display; seasoning effects not full.
- **Fuente de calor cercana** `nearHeatSource`, `HEAT_RADIUS=1`.
- `HEAT_BLOCKS`: `minecraft:fire`, `soul_fire`, `campfire`, `soul_campfire`, `lava`, `magma_block`, `furnace`, `lit_furnace`, `blast_furnace`, `smoker`, `cobblemon:campfire`, `cobblemon:campfire_pot_*`.
- `isHeatSource`, `hasIngredients`, `consumeIngredients`, `giveResult`, `clear`, `give`.
- Nota: no se encontró `cobblemon:cojin` en Cobblemon 1.7.3; se usa `cobblemon:cojin` si existe, sino fallback. **No inventar entidad `cojin` funcional.**

### Batalla

`scripts/battle.js`, `!battle2v2`, `!2v2`, `!battle3v3`, `!3v3`, `!evolve`, `!gmax`, `!tera`, `!battle`. No full parity.

## NO implementado

- full parity with older games (removido)
- full Showdown gen9
- full Cobblemon battle
- full PokéRogue
- Poké Ball capture
- full campfire seasoning effects, full recipe output variations, seasoning processors, open/broth blockstates, Pokémon cooking with `seasoningTag` full
- owned PC/party full
- Java arbitrary logic
