# Cobbleverse berry planting, growth, Sniffer, custom recipes

**Pokeverse** here = Cobbleverse + Cobblemon berries (`cobblemon:*_berry`, Pokéverse `cobblemon:*` + `minecraft:*`).

## Sembrado y crecimiento de bayas

Reviewed `Cobblemon` source `assets/cobblemon/blockstates/<berry>.json`. Example `aguav_berry`:

- `age`: **0..5**
- `rooted`: false/true
- `mulch`: `coarse`, `growth`, `humid`, `loamy`, `peat`, `rich`, `sandy`, `surprise`
- multipart models `planted`, `planted_bound`, `<berry>_sprout`, `<berry>_young`, `<berry>_mature`
- `cobblemon:...` berry blocks + `apricorn` saplings/seeds in Cobblemon. 

**BabelCraft base** doesn't convert full blockstates `age/rooted/mulch`. **CobbleverseBedrock adapted** `scripts/berry.js`:

- `world.afterEvents.blockPlace`
- `world.afterEvents.blockInteract` / `playerInteractWithBlock`
- `tracked` planted berry blocks
- `system.runInterval(..., 200)` = 10s growth
- `setStateSafe`, `block.permutation.withState`, `block.setPermutation`
- `age`, `growth`, `stage`, `rooted`, `age 0..5`
- `!growberry`, `!growberries`, `!berryreview`
- `minecraft:bone_meal`, mulch hooks scaffold. 

**Not full:** full visual `planted/sprout/young/mature` model swapping, `mulch` effects, `rooted`, Java `berry` growth, bone meal count, `Cobblemon` spawn/growth. If block lacks `age`, no visual update; not faking. 

## Sniffer obtiene bayas de Pokéverse

**Bedrock `minecraft:sniffer`.** `scripts/sniffer.js`:

- `world.afterEvents.itemSpawn`, `world.afterEvents.entitySpawn`, `minecraft:item`, `itemStack`, `minecraft:item`
- `isNearSniffer`, `minecraft:sniffer`, radius 4
- replaces Sniffer drop (`minecraft:torchflower`, `minecraft:pitcher_plant`, etc.) with **`SNIFFER_BERRIES`**
- `system.runInterval`, `dim.getEntities`, `ItemStack`, `dim.spawnItem`
- `SNIFFER_BERRIES`: `cobblemon:oran_berry`, `cheri`, `chesto`, `pecha`, `aspear`, `rawst`, `leppa`, `persim`, `lum`, `sitrus`, `figy`, `wiki`, `mago`, `aguav`, `iapapa`, `occa`, `passho`, `wacan`, `rindo`, `yache`, `chople`, `kebia`, `shuca`, `coba`, `payapa`, `tanga`, `charti`, `kasib`, `haban`, `colbur`, `babiri`, `roseli`, `chilan`, `liechi`, `ganlon`, `salac`, `petaya`, `apicot`, `lansat`, `starf`, `micle`, `custap`, `jaboca`, `rowap`, `kee`, `maranga`, `enigma`, `bluk`, `nanab`, `wepear`, `pinap`, `razz`, `cornn`, `magost`, `rabuta`, `nomel`, `spelon`, `pamtre`, `watmel`, `durin`, `belue`, `tamato`, `grepa`, `hondew`, `kelpsy`, `qualot`, `pomeg`, `apricorn`. 

**Not full:** doesn't change vanilla Sniffer behavior pack JSON; uses runtime drop replacement. No custom `minecraft:sniffer` variant. 

## Sniffer raíces + solo bloque bajo

**Raíces / `revival herb`.** `SNIFFER_ROOTS`, `SNIFFER_ROOT_CHANCE=0.25`. `pickSnifferDrop`, `roots`. 
- `cobblemon:revival_herb` ("revival herb" raíz Cobblemon)
- `cobblemon:energy_root`
- `cobblemon:big_root`
- `cobblemon:medicinal_leek`
- `cobblemon:hearty_grains`
- `cobblemon:miracle_seed`
- `cobblemon:ponigiri_beetroot`
- `minecraft:carrot`, `minecraft:potato`, `minecraft:beetroot`
- `minecraft:glowstone_dust`, `minecraft:redstone`, `minecraft:nether_wart`

**ONLY block underneath Sniffer. No biome.** `SNIFFER_BLOCK_MAP`, `blockBelowType`, `dim.getBlock`. `minecraft:*` + `cobblemon:*` + Pokéverse. 
- `minecraft:grass_block/dirt/podzol/moss/mud/clay` -> oran/cheri/pecha/leppa/wiki/mago/aguav/iapapa + roots
- `minecraft:sand/red_sand/gravel` -> tanga/charti/leppa/rawst + beetroot/energy_root
- `minecraft:mycelium/mushroom` -> kasib/lum/wiki/mago + big_root
- `minecraft:stone/deepslate/tuff/calcite/dripstone` -> kasib/colbur/babiri/chilan + redstone/glowstone
- `minecraft:netherrack/basalt/blackstone` -> haban/roseli/tamato + glowstone/redstone
- `minecraft:crimson_nylium/warped_nylium` -> enigma/spelon/rabuta/kasib + glowstone/energy_root
- `minecraft:soul_sand/soul_soil` -> kasib/haban/roseli + redstone/glowstone
- `minecraft:end_stone/purpur` -> lum/enigma/starf + redstone/glowstone
- `minecraft:water/kelp/seagrass` -> watmel/kelpsy/belue/durin + beetroot
- `minecraft:snow/ice` -> aspear/yache/chilan + revival_herb
- `cobblemon:revival_herb`
- **`minecraft:nether_wart_block`** (verruga del inframundo) -> haban/roseli/kasib/enigma/tamato + glowstone/redstone/energy_root/`minecraft:nether_wart`
- **`minecraft:end_stone`** (piedra del End) -> lum/enigma/starf/micle/chilan + redstone/glowstone/revival_herb
- **`minecraft:sculk` / `minecraft:sculk_catalyst` / `minecraft:sculk_vein` / `minecraft:sculk_sensor` / `minecraft:sculk_shrieker`** ("skulk"/sculk) -> kasib/colbur/babiri/roseli/chilan/enigma + redstone/glowstone/revival_herb/energy_root
- **`minecraft:bedrock`** -> lum/enigma/starf/micle/kasib/chilan + redstone/glowstone/revival_herb/energy_root/big_root

Priority: raíces chance → bloque bajo → global `SNIFFER_BERRIES`. `SNIFFER_LOOT`. No biome. **Not full** vanilla Sniffer loot tables. 

## Custom recipes

`CobbleverseBedrock/custom_recipes/campfire_pot.json`. `build_campfire_recipes.py` merges **Cobblemon 116 + custom = 127**. `applyRecipeEffects`. 

Custom:
- `custom_cheri_berry_fire_ember`
- `custom_berry_sweet`
- `custom_candied_berry`
- `custom_berry_juice`
- `custom_sniffer_berry_pack`

`CAMPFIRE_RECIPES`, `cobblemon:cooking_pot_shapeless`, `ingredients`, `result`, `seasoningTag`, `seasoningProcessors`, `heatRequired`. 

`py CobbleverseBedrock/build_campfire_recipes.py`. 
