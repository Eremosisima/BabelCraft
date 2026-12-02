# Fuentes para mecánicas Pokémon adaptadas

BabelCraft no porta Java arbitrario. La mecánica de batalla es **adapted**, no 1:1. `scripts/battle.js` es un motor mínimo en Bedrock Script API inspirado y enriquecido con datos de proyectos open source. Revisar licencias antes de redistribuir código; este pack no vendora sus fuentes completas.

## Cobblemon / Cobbleverse (principal)

- `CobblemonTeam/Cobblemon` / `cable-mc/cobblemon`
- `Cobblemon` `src/battle`, `battle/` (Kotlin/Java)
- `Cobblemon` data: `data/cobblemon/species/`, `baseStats`, `primaryType`, `secondaryType`, `moves`, `evolutions`, `catchRate`, `baseExperienceYield`, `experienceGroup`, `labels`, `aspects`, `abilities`
- `data/cobblemon/species_features/tera_form.json` (`tera_form`, `terastal`, `stellar`)
- `data/cobblemon/species_additions`, `species_features`, `global_species_features`
- Cobbleverse `starters.json`, `mega_showdown`, `cobblemon-battle-extras`, `cobblemon-battle-positions`, `cobblemonraiddens`, `fightorflight`, `rctmod`, `capturexp`, `playerxp`
- Cobblemon docs/web search results: Cobblemon uses Pokémon Showdown gen9 engine; singles/doubles/triples/multi/battle royale. Cobbleverse base Cobblemon 1.7.3 + Mega Showdown sidemod for Mega Evolution/Z-Moves/Dynamax/Gigantamax/Terastallization/Ultra Burst/Primal/fusion. Base Cobblemon no gimmicks in 1.7.3; Cobbleverse includes Mega Showdown.

## Pokémon Showdown (no revisable por REA nativo; fuente open source)

- `smogon/pokemon-showdown`
- `sim/`, `sim/SIM-PROTOCOL.md`, `data/`, `data/moves`, `data/pokedex`, `data/rulesets`, `data/text`
- `GAMETYPE`: `singles`, `doubles`, `triples`, `multi`, `freeforall`
- **2vs2 = `doubles`**, **3vs3 = `triples`**
- actions: `move MOVESPEC terastalize`, `dynamax`, `gigantamax`, `mega`, `zmove`, `ultra`
- `tera:TYPE`, `terastallized`, `max`, `maxhp`, `gigantamax`, `canDynamax`, `dynamax`, `gmax`, `tera`
- Showdown damage formula simplified in `calcDamage`
- Dynamax/Gigantamax doubles max HP in Showdown adapted implementation; PokéRogue differs (noted)
- spread moves halve in doubles/triples
- speed order, protect, switches, status simplified
- **`pkmn/engine`**: `pkmn/engine` MIT, `libpkmn`, `update`, `choices`, `single`/`double`, `protocol`, `showdown` compat. We do not embed C/Zig; inspired.
- `LinusU/pokemon-crystal-battle-engine` Python/Rust Crystal battle engine. Inspired.

## PokéRogue (no revisable por REA nativo; open source)

- `pagefaultgames/pokerogue`
- `src/data/pokemon-forms.ts`, `src/data/form-change-triggers.ts`, `src/data/pokemon-evolutions.ts`
- `SpeciesFormChange`, `FormChangePhase`, `EvolutionPhase`, `EvolutionStatBoosterModifier`, `SpeciesFormChangeTeraTrigger`, `SpeciesFormChangeItemTrigger`, `PokemonFormChangeItemModifier`
- `MegaEvolutionAccessModifier`, `GigantamaxAccessModifier`, `TerastallizeAccessModifier`, `TerastallizeModifier`, `EvolutionItemModifier`
- `FormChangeTrigger`, `SpeciesFormChangeCompoundTrigger`
- **Mega Evolution + Gigantamax do not revert on switch/turns** in PokéRogue; not full parity here
- **PokéRogue Terastallization once per biome**; `Tera Orb`, `Tera Shard`, `Terapagos`, `Ogerpon`, `Shedinja`, `Stellar`, `Starter` Tera type; not full parity here
- **Gigantamax** uses `Max Mushroom`, `Dynamax Band`, `GigantamaxAccessModifier`, unique base stats/abilities in PokéRogue; Showdown uses `gigantamax` + Max HP. This pack uses simplified Showdown-style.
- **Evolution** `EvolutionPhase`, `EvolutionItemModifier`, `EvolutionStatBooster`, `Friendship`, `Trade`, `Linking Cord`, `EvolutionItem`, `minLevel`, `result`, `variant`. This pack has `tryEvolve` adapted; not full reload stats.
- **Mainline**: Mega Bracelet + Mega Stone; Z-Ring + Z-Crystal; Tera Orb; G-Max Factor + Max Soup. Not full items inventory. 

## REA / original GBA/NDS open source

- **REA**: `open_binary`, `decompile_*`, `inspect_*`, `search_*`, `close_binary`. Used to inspect `Cobblemon-fabric-1.7.3+1.21.1.jar` (`sha256 f7c25955176badc444ad6211fc556514fedbdba776227f105fe899f8819d74e3`, `format=zip`, `kind=archive`). Java sources may not always be recoverable; fallback to open source.
- `pret/pokeemerald` (GBA C decompilation), `pret/pokeruby`, `pret/pokefirered`, `src/battle_main.c`, `src/battle_util.c`, `src/battle_script_commands.c`, `data/`
- `pret/pokecrystal` (NDS/C Crystal), `engine/battle/core.asm`, `data/`
- `pret/pokediamond`, `pret/pokeplatinum`, `pret/pokeheartgold`, `pret/pokesoulsilver`
- `rh-hideout/pokeemerald-expansion` (`pokeemerald-expansion`, Gigantamax/Tera/etc, `FEATURES.md`, `pokemon-forms`)
- **PRET-style mechanics reimplemented**: type chart, STAB, critical hit, random 0.85-1, accuracy, physical/special/status, stat stages, speed, switch, protect, status, XP, catchRate, baseStats, EV/IV simplified, evolution, forms. Not full byte-for-byte.

## Código libre RPG adaptado

Si no se puede revisar original por REA, usar proyectos libres RPG y adaptar a Pokémon:
- `smogon/pokemon-showdown` MIT
- `pkmn/engine` MIT
- `pagefaultgames/pokerogue` (revisar LICENSE del proyecto)
- `Pokemon-Essentials` / RPG Maker MV Pokémon Essentials (revisar licencia; no vendora)
- `Pokemon-Showdown` data + `pkmn/engine` datasets
- `pret/*` disassembly (revisar licencia; no vendora ROM)
- `pokeemerald-expansion`

Adaptar:
- turnos
- ATB/turn order -> speed order
- elemental weakness -> 18 types + stellar
- party/inventory -> owned Pokémon dynamic property
- damage -> Showdown/PRET simplified
- `@minecraft/server-ui` forms instead of RPG UI
- Minecraft entities instead of sprites
- `minecraft:*` instead of RMXP skills/items

## Implementado en `scripts/battle.js`

- `TYPE_CHART` 18 + stellar (simplified; not full Gen9 modern type chart edge cases)
- `FORMAT`: singles, **doubles 2vs2**, **triples 3vs3 scaffold**, multi, freeforall
- `active` 1/2/3
- `MOVES`: tackle/growl/tailwhip/scratch/ember/vinewhip/watergun/thundershock/psychic/shadowball/earthquake/icebeam/protect/swordsdance/recover + max/gmax simplified
- `calcDamage`: level/stats/power/STAB/effectiveness/crit/random
- `effectiveTypes`, `isStab`, `typeEffectiveness`
- `stat` stages
- `maxHpFor` + Dynamax/Gmax + simplified mega
- `applyGimmick`: `mega`, `zmove`, `ultra`, `dynamax`, `gigantamax`, `terastalize`, `terastallize`, `tera`
- `canMega`, `canDynamax`, `canGmax`, `canTera`
- `GMAX_SPECIES`, `GMAX_MOVE` (mainline list + Mega Showdown noted; not full)
- `tryEvolve` adapted `level_up`, `minLevel`, `result`, `requirements`, `variant`, `trade`, `item`, `friendship`
- `setForm`, `unmax`, `SpeciesFormChange` style scaffold
- `startBattle`, `runTurn`, `sendOutNext`, `checkWin`
- **2vs2**: `!battle doubles`, `!battle2v2`, `!2v2`
- **3vs3**: `!battle triples`, `!battle3v3`, `!3v3`
- `!evolve`, `!gmax`, `!gigantamax`, `!tera`, `!terastallize`, `!teracristalizar`
- `scripts/pokemon_data.json` generated from Cobblemon `species`
- `PARTY_KEY` `cobbleverse:party`, `BATTLE_ACCESS_KEY`, `Player.setDynamicProperty`
- demo fallback party. Opponent mirror scaffold; wild/trainer integration TODO.

## NO implementado (no fingir)

- full Pokémon Showdown gen9 parity
- every move, every ability, every form, every held item, hidden power, IV/EV full calculators, natures, individual values randomness
- complete Cobblemon battle Java reimplementation
- real owned Pokémon PC/party integration with Cobblemon Pokémon entities (currently dynamic JSON party + demo opponent)
- wild/trainer owned model integration
- Poké Ball capture with battle integration (currently `minecraft:snowball`, not custom proyectil)
- Z-Crystal inventory/key item full logic
- Mega stone holding + Mega Bracelet full logic
- Tera Shard 50 + Tera Orb charges full logic
- G-Max Factor + Max Soup full inventory logic
- full Gigantamax unique stats/abilities and form models
- full PokéRogue `SpeciesFormChange` data
- full PRET byte-for-byte
- battle UI (only chat + `@minecraft/server-ui` scaffold in starter; battle itself chat)
- persistence/reload stat recalculation after evolution (adapted mark)
- `minecraft:projectile` custom `cobblemon:pokeball_projectile`
- GBA/NDS ROMs/code vendoring (sources reviewed; not redistributed)

## REA + open source workflow

1. Try REA on Cobblemon jar / Cobbleverse jar.
2. If managed Java not decompilable, use Cobblemon GitHub + Cobbleverse repo.
3. If no source, use Pokémon Showdown + PRET + PokéRogue + `pkmn/engine`.
4. Reimplement minimal in Bedrock Script API, mark adapted/residue. 
