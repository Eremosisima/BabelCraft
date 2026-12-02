# Estado Actual y Limitaciones

## ✅ Addon Recién Generado

El addon `cobbleverse.mcaddon` (109.36 MB, 13,683 archivos) está listo con fixes:

1. **`minecraft:icon`** formato corregido (string, no objeto)
2. **`saturation_modifier`** numérico 0.1 (no string "low")
3. **Render controller** formato array correcto
4. **MaterialInstances** render_methods unificados
5. **Molang NaN** reemplazado
6. **Script API starter selection + tutorial básico** (`scripts/main.js`, `scripts/starters.json`, `@minecraft/server`, `@minecraft/server-ui`)

**⚠️ NECESITAS REINSTALAR EL ADDON** en Minecraft Bedrock para que los fixes tengan efecto. El log que estás analizando es del addon anterior.

---

## 🔴 Problemas Identificados

### 1. Pokeballs funcionan como bolas de nieve, no atrapan Pokémon

**Causa:** Bedrock no tiene sistema de captura de Pokémon. Las pokeballs tienen:
- `minecraft:throwable` → se lanzan como proyectil
- `minecraft:projectile` → `minecraft:snowball` (bola de nieve)
- NO hay componente de captura

**Realidad:** Convertir la lógica Java `PokeBall.capture()` a Bedrock requiere **Script API** (`@minecraft/server`). No se puede hacer solo con JSON. Ver `babelcraft/mechanics/cobblemon_items.py`.

**Solución:** Documentado como "mecánica aproximada". Para captura real necesitas agregar scripts JS/TS en BP.

### 2. Campfire pots no se pueden colocar

**Análisis:** Bloque `cobblemon_campfire_pot_black` tiene:
- `minecraft:geometry` custom
- `minecraft:material_instances`
- `minecraft:collision_box`
- NO `minecraft:placement_filter`

**Posible causa:** Geometría custom + alpha_test + collision_box puede fallar. Necesita `minecraft:placement_filter` o `minecraft:collision_box: false`.

### 3. No hay iconos para items

**Análisis:** 
- `minecraft:icon` corregido a string
- 854 texturas registradas en `item_texture.json`
- Master ball: `cobblemon_item_poke_balls_master_ball` ✅
- poke_puff_overlay: `cobblemon_item_poke_puffs_*` ✅

**⚠️ PERO:** El log analizado es del addon VIEJO. Reinstala el nuevo.

### 4. Debugger puerto 19145

**Estado:** ✅ `TCP 0.0.0.0:19145 LISTENING` + test `node` = `LISTENING`
**Nota:** El script debugger de Minecraft **NO** permite ejecutar comandos de Minecraft directamente. Es para debugging de JavaScript/TypeScript en behavior packs con scripts.

---

## 📊 Errores Restantes (del log VIEJO)

- Molang: 1,742 (NaN fix aplicado en nuevo addon)
- Item: 85,768 (log acumulado + addon viejo)
- Recipes: 356
- Animation: 61
- Blocks: 12

---

## ✅ Siguiente Paso

**Reinstala el nuevo addon `cobbleverse.mcaddon` y carga el mundo.** Luego analiza el nuevo Content Log.
