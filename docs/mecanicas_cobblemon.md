# Mecánicas Cobblemon — estado en BabelCraft

## Implementado (Bedrock / Script API)

### Starter selection + tutorial básico (nuevo)
Implementado en `babelcraft/mechanics/cobblemon.py` + `babelcraft/pack.py`.

- `CobblemonMechanicsConverter` ahora genera un behavior pack con **Script API**:
  - módulo `script` en `BP/manifest.json`
  - `scripts/main.js`
  - `scripts/starters.json` (normalizado)
  - deps nativas `@minecraft/server@1.17.0`, `@minecraft/server-ui@1.0.0`
- Lee `starters.json` de Cobblemon si existe (`config/cobblemon/starters.json`, `starters.json`, `data/cobblemon/starters.json`); `convert_cobbleverse.py` copia `overrides/config/cobblemon/starters.json` al merged source.
- Honra `allowStarterOnJoin`, `promptStarterOnceOnly`, `starters`, `name/displayName`, `pokemon`.
- Cobblemon extras en strings (`level=5`, `region_bias`, `pokeball`, `moves`, `gender`, `cosplay`) se marcan `adapted`; base Pokémon se usa.
- `world.afterEvents.playerSpawn` + `initialSpawn`.
- Persistencia `player.setDynamicProperty`:
  - `cobbleverse:starter_chosen`
  - `cobbleverse:tutorial_seen`
- Selección:
  - `@minecraft/server-ui` `ActionFormData`
  - comandos `!starter`, `!starter <nombre>`
- Tutorial básico:
  - `!tutorial`, `!help`, `!ayuda`
  - mensajes de ayuda
- `@minecraft/server` `player.dimension.spawnEntity` / `summon`.

**Adaptado, no 1:1:** Cobblemon starter pokemon son `owned` + nivel 5 + PC. Bedrock aquí spawnea entidad `cobblemon:<nombre>` sin sistema completo de owned/PC/nivel.

### Poké Balls aproximadas
`babelcraft/mechanics/cobblemon_items.py` + `babelcraft/converters/items.py`.

- clasifica `ball/pokeball`
- `minecraft:throwable`
- `minecraft:projectile` → `minecraft:snowball`
- `minecraft:cooldown`
- `minecraft:use_animation: bow`
- icono/textura

**NO implementado:** captura, probabilidad, Poké Ball custom projectile, efecto de bola, `minecraft:projectile` custom `cobblemon:...`, batalla.

### Spawn natural best-effort
`babelcraft/converters/spawn.py`.

- convierte `data/<ns>/spawn_pool_world/*.json`
- genera `BP/spawn_rules/*.spawn.json`
- mapea bucket/peso, `spawnablePositionType`, biomas comunes, `minSkyLight/maxSkyLight`, `brightness_filter`
- marca `isRaining`, `timeRange`, biomas no mapeados, presets como adapted/notas
- no porta worldgen Java, `neededInstalledMods`, `neededUninstalledMods`, `presets`, etc.

### Estructuras
`babelcraft/converters/structures.py`.

- preserva `.nbt` en `BP/structures_java`
- genera `.mcstructure` best-effort en `BP/structures`
- 913 preserved + 913 generated en Cobbleverse actual
- `/structure load` para `.mcstructure`

**Importante `/place structure`:**
- En **Bedrock**, `/place structure` existe pero **solo para estructuras jigsaw** (`minecraft:trail_ruins`, `minecraft:trial_chambers`, custom jigsaw; abandoned camps en versiones nuevas).
- **No carga `.mcstructure`**.
- Las estructuras Cobbleverse convertidas **no aparecen con `/place structure`**.
- Usa `/structure load <nombre> ~ ~ ~`.
- `/structure load` con autocomplete (Tab) en el chat.
- `minecraft:structure_block` modo Load.
- `/structure save`, `/structure delete`.
- Requiere cheats + GameTest Framework.
- `STRUCTURE_REPORT`/`REPORT` lista unmapped/adapted.
- Cobblemon `.mcstructure` carga bloques, pero mecánicas Pokémon no son 1:1.

### Campfire pot
- item + bloque convertidos
- `minecraft:block_placer`
- `minecraft:block` custom
- geometry + material_instances + collision/selection
- `minecraft:icon` string

**NO implementado:** crafting in pot, broth, recipes de campfire pot, Pokémon restaurant mechanics, block entity logic. Campfire pot de Cobblemon tiene lógica Java que no se porta.

### Pokeball model attachables
Si el item tiene modelo, `models.py` genera attachables. Pero `minecraft:projectile` sigue `minecraft:snowball`; no hay `cobblemon:pokeball_projectile`.

---

## Falta implementar (requiere Script API / pack propio)

### Batalla Pokémon
No hay batalla. Cobblemon Java tiene batallas (`cobblemon-battle-extras`, `cobblemon-battle-positions`, `rctmod`, `fightorflight`, etc.). Bedrock no tiene sistema Pokémon. Necesita Script API extenso:
- `world.afterEvents.entityHitEntity` / `entityHurt`
- entidades custom `cobblemon:...`
- stats/moves/types
- turn-based battle UI (`@minecraft/server-ui`)
- damage, capture, evolution, XP
- `system.runInterval`
- `world.sendMessage`, `player.sendMessage`
- `entity.getComponent`, `entity.setComponent`
- Pokémon owned/party/PC model

**No se puede convertir automáticamente desde Java.** BabelCraft no finge batalla.

### Captura con Poké Balls
No hay captura. Requiere Script API:
- proyectil custom + `world.afterEvents.projectileHit` / `entitySpawn` / `entityDie`
- `world.afterEvents.itemUse` / `playerInteract`
- `world.afterEvents.entityHitEntity`
- `entity.kill`, `entity.remove`, `player.dimension.spawnEntity`
- `player.setDynamicProperty` owned Pokémon
- `@minecraft/server-ui` for confirmation
- `minecraft:projectile` custom `projectile_entity` `cobblemon:pokeball_projectile`

Actualmente aproximado `minecraft:snowball`.

### PC / caja de Pokémon
No hay PC owned. `minecraft:block` + Script API:
- `world.afterEvents.blockPlace`
- `world.afterEvents.blockInteract` / `playerInteractWithBlock`
- `player.dimension.spawnEntity`
- `player.setDynamicProperty` party/storage
- `@minecraft/server-ui` storage UI

### Evolución / nivel / XP
No implementado. Requiere Script API `world.afterEvents.entityDie` + `player.setDynamicProperty` + UI.

### Pokédex
No implementado. `@minecraft/server-ui` + owned discovery.

### Healing
`minecraft:food`, consumibles aproximados para bayas/curación. No healing Pokémon. Campfire pot no healing. PC no healing. `minecraft:health` no se modifica.

### Moves / batalla
No moves. `minecraft:use_animation`, `minecraft:throwable`, `minecraft:projectile`, `minecraft:cooldown` no equivalen a moves.

### Rideable / fight-or-flight
No rideable/fight-or-flight. Cobblemon Java + `fightorflight`. Requiere `minecraft:rideable`, `minecraft:behavior.*`, `minecraft:movement.*`, `minecraft:attack`, `minecraft:hurts`, `minecraft:physics`, Script API.

### Cobblemon spawn logic
Spawn rules best-effort. No `spawn_pool` Java full semantics, no `spawnContext`, no `presets`, no `neededInstalledMods`, no `neededUninstalledMods`, no `spawnRestriction`, no `isRaining`, `timeRange` advanced.

### Java lógica arbitraria
No se puede portar `.class`. Bedrock no puede ejecutar Java. Requiere reimplementar en JS/TS con Script API.

---

## ¿Cómo probar starter/tutorial?

1. Reinstala `cobbleverse.mcaddon`.
2. Cheats habilitados.
3. Nuevo mundo / `!starter`.
4. Espera `worldInitialize` + `playerSpawn`.
5. Content Log activado.
6. Script API no requiere experimental "Beta APIs" si versiones stable coinciden (`@minecraft/server@1.17.0`, `@minecraft/server-ui@1.0.0`). Si tu Bedrock no tiene esas versiones, ajusta `pack.py` o usa versiones soportadas.
7. Conecta debugger `/script debugger listen 19145` y `/script debugger connect 127.0.0.1 19145` si hay scripts + cheats. MCP ya tiene `minecraft-debug-connect` y adapter `minecraft-js`.

## ¿Cómo probar estructuras?

No `/place structure` para `.mcstructure`. Usa:

```mcfunction
/structure load cobblemon:<estructura> ~ ~ ~
```

Si `/place structure` no muestra Cobbleverse, no es bug: `/place structure` solo lista jigsaw. Usa `/structure load`.

## Resumen honesto

BabelCraft convierte contenido declarativo + genera adaptaciones best-effort. **No finge lógica no soportada.** Poké Balls son `throwable` + `snowball`. Batalla/captura/PC no implementados. Starter selection + tutorial básico ahora implementados con Script API minimal.
