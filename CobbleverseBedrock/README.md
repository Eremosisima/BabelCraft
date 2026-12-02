# CobbleverseBedrock

Independent Minecraft Bedrock project for **Cobbleverse**, separate from the BabelCraft Java→Bedrock converter (which can stay in background).

**Safe sources only:** Cobblemon/Cobbleverse, Pokémon Showdown, PokéRogue, `pkmn/engine`, Pokemon-Essentials (review license), Bedrock Script API, generated data. No unsafe ROMs or disassemblies.

## Status

Adapted, not 1:1:
- starter selection + tutorial (`scripts/main.js`)
- `scripts/battle.js`: Pokémon battle engine, **2vs2** + **3vs3 scaffold**, mega/z/dynamax/gigantamax/tera, evolution
- `scripts/pokemon_data.json`: Cobblemon species data
- **Campfire pot**: `scripts/campfire_pot.js`, `scripts/campfire_recipes.js`, `scripts/campfire_recipes.json`
  - click `cobblemon:campfire_pot_*`
  - uses `cojin` entity (`cobblemon:cojin` / `cobbleverse:cojin` / `minecraft:cojin`, fallback `minecraft:armor_stand`)
  - `@minecraft/server-ui` form listing all `CAMPFIRE_RECIPES`
  - `nearHeatSource` + `HEAT_BLOCKS`
  - ingredients check/consume + result give
  - `cobblemon:cooking_pot_shapeless`, `seasoningTag`, `seasoningProcessors`
  - Note: `cobblemon:cojin` not present in base Cobblemon 1.7.3; fallback used; seasoning effects not full.
- **Custom campfire recipes**: `custom_recipes/campfire_pot.json` merged by `build_campfire_recipes.py`. **127 total** + **`applyRecipeEffects`**. See `docs/cooking_recipes.md`.
- **Sniffer**: `scripts/sniffer.js`, `minecraft:sniffer` drops -> `cobblemon:*_berry` Pokéverse berries + `SNIFFER_ROOTS` (`cobblemon:revival_herb`, `energy_root`, `big_root`, `medicinal_leek`, `hearty_grains`, roots) + `SNIFFER_BIOME_MAP` + `SNIFFER_BLOCK_MAP`.
- **Berry planting/growth**: `scripts/berry.js`, `age 0..5`, `rooted`, `mulch`, adapted `block.setPermutation.withState`. `!growberry`, `!growberries`, `!berryreview`.

## Build

```powershell
# optional: regenerate campfire recipes from Cobblemon merged source
py CobbleverseBedrock/build_campfire_recipes.py

# build independent addon using existing generated Cobbleverse BP/RP
py CobbleverseBedrock/build.py
```

Output: `CobbleverseBedrock/build/cobbleverse_bedrock.mcaddon`.

## Requirements

- Minecraft Bedrock Script API stable `@minecraft/server@1.17.0`, `@minecraft/server-ui@1.0.0`
- generated Cobbleverse `out/cobbleverse_converted/BP_cobbleverse` + `RP_cobbleverse` (or empty fallback)
- cheats + Content Log

## Commands

```text
!starter
!tutorial
!battle2v2
!2v2
!battle3v3
!3v3
!battle triples
!evolve
!gmax
!tera
!campfire
!campfirepot
!growberry
!growberries
!berryreview
```

Click campfire pot to open form. Requires nearby heat source.

See `docs/battle_sources.md`, `docs/campfire_pot.md`, `docs/berry_farming.md`.
