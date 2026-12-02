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

## Custom recipes

`CobbleverseBedrock/custom_recipes/campfire_pot.json`. `build_campfire_recipes.py` merges **Cobblemon 116 + custom 5 = 121**. 

Custom:
- `custom_cheri_berry_fire_ember`
- `custom_berry_sweet`
- `custom_candied_berry`
- `custom_berry_juice`
- `custom_sniffer_berry_pack`

`CAMPFIRE_RECIPES`, `cobblemon:cooking_pot_shapeless`, `ingredients`, `result`, `seasoningTag`, `seasoningProcessors`, `heatRequired`. 

`py CobbleverseBedrock/build_campfire_recipes.py`. 
