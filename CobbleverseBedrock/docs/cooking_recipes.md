# Cocina: recetas campfire + efectos adapted

Cobblemon `campfire_pot` ya incluye **116 `cobblemon:cooking_pot_shapeless`** + seasonings. `CobbleverseBedrock` agrega recetas custom. 

`campfire_recipes` actual: **127**. 

## Fuentes revisadas
- Cobblemon `data/cobblemon/recipe/campfire_pot/**/*.json`
- `seasoningTag`: `cobblemon:empty`, `cobblemon:recipe_filters/nutrition_seasoning`, `flavour_seasoning`, `tea_seasoning`, `bait_seasoning`, `effect_seasoning`, `cobblemon:recipe_filters/*`
- `seasoningProcessors`, `minecraft:food`, `mob_effects`, `minecraft:suspicious_stew_effects`
- `data/cobblemon/seasonings/*.json`
- `data/cobblemon/tags/item/recipe_filters/*`
- Bedrock `minecraft:food`: `nutrition`, `saturation_modifier`, `can_always_eat`, `using_converts_to`, `effects`, `name/chance/duration/amplifier`, `remove_effects` deprecated
- Bedrock `minecraft:suspicious_stew` + `minecraft:suspicious_stew_effects`
- Bedrock `@minecraft/server` `player.addEffect`, `minecraft:...`, `effect @s`. 

## Ya cubierto
- ingredients/result/heat
- `minecraft:...` + `cobblemon:...`
- output `minecraft:...`
- seasoningTag display

## `applyRecipeEffects`
`CobbleverseBedrock/scripts/campfire_pot.js`. 
- `recipe.effects`, `recipe.mob_effects`, `recipe.seasoningEffects`, `recipe.result.effects`, `recipe.result.minecraft_food.effects`
- `name`, `id`, `effect.id`, `effect`, `type`
- `chance`, `probability`, `duration`, `ticks`, `amplifier`, `level`, `showParticles`, `show_icon`
- `minecraft:` prefix
- `player.addEffect(effectId, duration, {amplifier, showParticles})`
- `player.runCommand("effect @s ...")` fallback. 

## Recetas custom revisadas / propuestas
Cobblemon ya tiene medicina, bayas, `minecraft:cake`, `minecraft:beetroot_soup`, `minecraft:candied_*`, `cobblemon:*`, `mochi`, `malasada`, `berry_juice`, `berry_sweet`, `clover_sweet`, `flower_sweet`, `love_sweet`, `strawberry_sweet`, `poke_puff`, `tea`, `seasoning`. 

CobbleverseBedrock custom añade:
- `custom_warm_berry_soup` → `minecraft:mushroom_stew` + saturation + regeneration
- `custom_revival_root_tea` → `minecraft:honey_bottle` + regeneration + absorption + `revival_herb/energy_root`
- `custom_sculk_berry_cake` → `minecraft:cake` + night_vision + sculk + kasib/chilan
- `custom_nether_wart_broth` → `minecraft:beetroot_soup` + fire_resistance + saturation + `minecraft:nether_wart`, `minecraft:nether_wart_block`, `cobblemon:haban_berry`
- `custom_end_stone_berry_stew` → `minecraft:rabbit_stew` + resistance + saturation + `minecraft:end_stone`, `cobblemon:lum_berry`, `cobblemon:starf_berry`
- `custom_bedrock_berry_tonic` → `minecraft:golden_apple` + absorption + resistance + `minecraft:bedrock`, `cobblemon:micle_berry`, `cobblemon:enigma_berry`
- `custom_*`. 

### Otras recetas que se podrían agregar (no 1:1, revisar ingredients/result)
- `minecraft:golden_carrot`, `minecraft:golden_apple`, `minecraft:enchanted_golden_apple`
- `minecraft:mushroom_stew`, `minecraft:rabbit_stew`, `minecraft:beetroot_soup`, `minecraft:suspicious_stew`
- `minecraft:honey_bottle`, `minecraft:pumpkin_pie`, `minecraft:mushroom_stew`
- `minecraft:cooked_*`, `minecraft:...`, `minecraft:soup`, `minecraft:stew`
- `minecraft:suspicious_stew_effects`: `minecraft:...` effects `duration`, `id`
- `cobblemon:berry_juice`, `cobblemon:candied_berry`, `cobblemon:berry_sweet`, `cobblemon:big_malasada`, `cobblemon:casteliacone`, `cobblemon:power...`, `cobblemon:clever...`, `cobblemon:courage...`, `cobblemon:...`, `cobblemon:healing`, `cobblemon:full_restore`, `cobblemon:revival...`, `cobblemon:...`. 

## `seasoningProcessors` realidad
Preservados en `CAMPFIRE_RECIPES` + `seasoningTag` display. `applyRecipeEffects` adapted. **No full Cobblemon `nutrition_seasoning/flavour_seasoning/effect_seasoning` pipeline.** 

## Bedrock `minecraft:food` `effects` vs `applyRecipeEffects`
Si hiciéramos custom output items, `minecraft:food.effects` es la forma nativa. Actualmente no crea custom food items; `applyRecipeEffects` aplica efectos al jugador después de `giveResult`. No fingir custom item effects si no hay item custom. 
