# Campfire Pot adapted mechanic

**Original:** Cobblemon `cobblemon:campfire_pot_*`, `cobblemon:cooking_pot_shapeless`, `data/cobblemon/recipe/campfire_pot/**/*.json`, seasonings, open/broth variants, heat requirement.

**Bedrock adapted:**

1. Click `cobblemon:campfire_pot_*`.
2. Spawn `cojin` seat: `cobblemon:cojin` / `cobbleverse:cojin` / `minecraft:cojin`, fallback `minecraft:armor_stand` named `cojin`.
3. `@minecraft/server-ui` `ActionFormData` form opens.
4. Form lists **all `CAMPFIRE_RECIPES`**.
5. `nearHeatSource(block)` checks nearby `HEAT_BLOCKS` within radius 1.
6. `hasIngredients` reads `minecraft:inventory`.
7. `consumeIngredients`, `giveResult`, `applyRecipeEffects`.
8. `seasoningTag`, `seasoningProcessors` preserved/displayed; `applyRecipeEffects` + custom `effects`. Full seasoning pipeline not implemented.
9. Original `result`, `ingredients`, `category` used. `minecraft:*` + `cobblemon:*` items. 

**Heat:** `minecraft:fire`, `soul_fire`, `campfire`, `soul_campfire`, `lava`, `magma_block`, `furnace`, `lit_furnace`, `blast_furnace`, `smoker`, `cobblemon:campfire`, `cobblemon:campfire_pot_*`.

**Recipes:** `build_campfire_recipes.py` scans `data/cobblemon/recipe/campfire_pot` + `custom_recipes`; generated `scripts/campfire_recipes.js` + `.json`. Cobblemon 1.7.3 **116 + custom = 127**. See `docs/cooking_recipes.md`. 

**`cojin`:** no `cobblemon:cojin` found in Cobblemon 1.7.3. Not invented; `cobblemon:cojin` attempted first, then `cobbleverse:cojin`, `minecraft:cojin`, `minecraft:armor_stand`.

**Not full:** `seasoningTag` effects, `seasoningProcessors`, `cobblemon:*` output custom variants, open/broth blockstates, Pokémon cooking, block-entity state, recipe output conditions. 
