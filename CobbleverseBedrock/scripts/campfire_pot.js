// CobbleverseBedrock campfire pot (independent adapted mechanic)
// Original Cobblemon: `minecraft`-like `cobblemon:campfire_pot_*` + `cobblemon:cooking_pot_shapeless`.
// Bedrock adaptation: click pot -> spawn `cojin` seat + open crafting form.
// Requires `@minecraft/server`, `@minecraft/server-ui`.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { CAMPFIRE_RECIPES } from "./campfire_recipes.js";

const CAMPFIRE_BLOCKS = [
  "cobblemon:campfire_pot_black", "cobblemon:campfire_pot_blue", "cobblemon:campfire_pot_green",
  "cobblemon:campfire_pot_pink", "cobblemon:campfire_pot_red", "cobblemon:campfire_pot_white",
  "cobblemon:campfire_pot_yellow",
];
const HEAT_BLOCKS = new Set([
  "minecraft:fire", "minecraft:soul_fire",
  "minecraft:campfire", "minecraft:soul_campfire",
  "minecraft:lava", "minecraft:magma_block",
  "minecraft:furnace", "minecraft:lit_furnace", "minecraft:blast_furnace", "minecraft:smoker",
  "cobblemon:campfire",
  ...CAMPFIRE_BLOCKS,
]);
const HEAT_RADIUS = 1;
const COJIN_ENTITIES = ["cobblemon:cojin", "cobbleverse:cojin", "minecraft:cojin"];
const COJIN_FALLBACK = "minecraft:armor_stand";

function send(player, msg) { try { player.sendMessage(msg); } catch (e) {} }
function blockId(block) { return (block?.typeId || "").toLowerCase(); }
function isCampfirePot(block) { return CAMPFIRE_BLOCKS.includes(blockId(block)) || blockId(block).startsWith("cobblemon:campfire_pot"); }

function isHeatSource(typeId) {
  const id = (typeId || "").toLowerCase();
  if (HEAT_BLOCKS.has(id)) return true;
  if (id.includes("campfire") && !id.includes("pot")) return true;
  if (id.endsWith("_fire") || id === "minecraft:fire" || id === "minecraft:soul_fire") return true;
  if (id === "minecraft:lava" || id === "minecraft:magma_block") return true;
  return false;
}

// Revisión de fuente de calor cercana (HEAT_RADIUS blocks)
function nearHeatSource(block) {
  const dim = block?.dimension; const loc = block?.location;
  if (!dim || !loc) return false;
  if (isHeatSource(blockId(block))) return true;
  for (let dx = -HEAT_RADIUS; dx <= HEAT_RADIUS; dx++) {
    for (let dy = -HEAT_RADIUS; dy <= HEAT_RADIUS; dy++) {
      for (let dz = -HEAT_RADIUS; dz <= HEAT_RADIUS; dz++) {
        if (dx === 0 && dy === 0 && dz === 0) continue;
        try {
          const b = dim.getBlock({ x: loc.x + dx, y: loc.y + dy, z: loc.z + dz });
          if (b && isHeatSource(blockId(b))) return true;
        } catch (e) {}
      }
    }
  }
  return false;
}

function spawnCojin(block) {
  const dim = block?.dimension; const loc = block?.location;
  if (!dim || !loc) return false;
  const pos = { x: loc.x + 0.5, y: loc.y + 0.5, z: loc.z + 0.5 };
  for (const type of COJIN_ENTITIES) {
    try { const e = dim.spawnEntity(type, pos); if (e) return true; } catch (e) {}
  }
  try {
    const e = dim.spawnEntity(COJIN_FALLBACK, pos);
    try { e.nameTag = "cojin"; } catch (e2) {}
    return true;
  } catch (e) {}
  return false;
}

function ingredientKey(ing) { return ing?.item || ing?.tag || ing?.id || ""; }
function ingredientCount(ing) { return ing?.count ?? ing?.amount ?? 1; }

function getContainer(player) {
  try { return player.getComponent("minecraft:inventory")?.container; } catch (e) { return null; }
}

function hasIngredients(player, recipe) {
  const container = getContainer(player); if (!container) return false;
  const need = new Map();
  for (const ing of recipe.ingredients || []) {
    const key = ingredientKey(ing); if (!key) continue;
    need.set(key, (need.get(key) || 0) + ingredientCount(ing));
  }
  for (const [item, count] of need) {
    let have = 0;
    for (let i = 0; i < container.size; i++) {
      try { const slot = container.getItem(i); if (slot && slot.typeId === item) have += slot.amount; } catch (e) {}
    }
    if (have < count) return false;
  }
  return true;
}

function clearIngredient(player, item, count) {
  try { player.runCommand(`clear @s ${item} ${count}`); return true; } catch (e) { return false; }
}

function giveResult(player, result) {
  const id = result?.id || result?.item || result?.typeId; const count = result?.count ?? result?.amount ?? 1;
  if (!id) return false;
  try { player.runCommand(`give @s ${id} ${count}`); return true; } catch (e) {
    try { return false; } catch (e2) { return false; }
  }
}

function applyRecipeEffects(player, recipe) {
  // Cobblemon seasoningProcessors + adapted `effects`/`mob_effects`.
  const lists = []
    .concat(recipe.effects || [])
    .concat(recipe.mob_effects || [])
    .concat(recipe.seasoningEffects || [])
    .concat(recipe.result?.effects || [])
    .concat(recipe.result?.minecraft_food?.effects || []);
  for (const eff of lists) {
    try {
      if (Math.random() > (eff.chance ?? eff.probability ?? 1.0)) continue;
      const id = eff.name || eff.id || eff.effect?.id || eff.effect || eff.type;
      if (!id) continue;
      const effectId = String(id).startsWith("minecraft:") ? String(id) : "minecraft:" + String(id).replace(/^minecraft:/, "");
      const duration = eff.duration ?? eff.ticks ?? 200;
      const amplifier = eff.amplifier ?? eff.level ?? 0;
      const showParticles = eff.showParticles ?? eff.show_icon ?? true;
      // Bedrock Script API + command fallback
      if (typeof player.addEffect === "function") {
        player.addEffect(effectId, duration, { amplifier, showParticles });
      } else {
        player.runCommand(`effect @s ${effectId} ${Math.floor(duration/20)} ${amplifier}`);
      }
    } catch (e) {}
  }
  // `minecraft:food` `using_converts_to` + suspicious stew scaffold
  try { /* output item conversion remains vanilla/give based; not full inventory return */ } catch (e) {}
}

function consumeIngredients(player, recipe) {
  for (const ing of recipe.ingredients || []) {
    const key = ingredientKey(ing); if (!key) continue;
    clearIngredient(player, key, ingredientCount(ing));
  }
}

async function openCampfireForm(player, block) {
  // Fuente de calor requerida
  if (!nearHeatSource(block)) {
    send(player, "[Cobbleverse] La olla de campfire necesita una fuente de calor cercana (fuego/campfire/lava/magma/smoker/furnace...).");
    return;
  }
  // Usar entidad cojin para el campfire pot + abrir form
  spawnCojin(block);
  const heat = nearHeatSource(block);
  const recipes = CAMPFIRE_RECIPES.filter(() => true); // 116 recetas Cobblemon adapted
  const form = new ActionFormData()
    .title("Campfire Pot — Craftear/Cocinar")
    .body(`${recipes.length} recetas. Calor cercano: ${heat ? "sí" : "no"}. Requiere ingredientes + calor.`);
  for (const r of recipes) {
    const ing = (r.ingredients || []).map((x) => `${ingredientKey(x)} x${ingredientCount(x)}`).join(", ");
    form.button(`${r.name}\n-> ${r.result?.id || r.result?.item || "?"}${ing ? " | " + ing : ""}`);
  }
  const res = await form.show(player);
  if (res.canceled) return;
  const recipe = recipes[res.selection];
  if (!recipe) return;
  if (recipe.heatRequired && !nearHeatSource(block)) { send(player, "[Cobbleverse] Falta fuente de calor cercana."); return; }
  if (!hasIngredients(player, recipe)) { send(player, `[Cobbleverse] Faltan ingredientes para ${recipe.name}.`); return; }
  consumeIngredients(player, recipe);
  const ok = giveResult(player, recipe.result);
  applyRecipeEffects(player, recipe);
  send(player, `[Cobbleverse] ${recipe.name}: ${ok ? "craft/cocinado" : "no se pudo entregar"}. Seasoning tag: ${recipe.seasoningTag || "cobblemon:empty"}`);
}

// Click pot
world.afterEvents.blockInteract?.subscribe((ev) => {
  if (!ev?.block || !ev?.player) return;
  if (!isCampfirePot(ev.block)) return;
  system.run(() => { void openCampfireForm(ev.player, ev.block); });
});

// Compatibilidad con nombres de evento de Script API.
world.afterEvents.playerInteractWithBlock?.subscribe((ev) => {
  if (!ev?.block || !ev?.player) return;
  if (!isCampfirePot(ev.block)) return;
  system.run(() => { void openCampfireForm(ev.player, ev.block); });
});

// Comandos auxiliares
world.afterEvents.chatSend.subscribe((ev) => {
  const player = ev.sender; if (!player) return;
  const msg = (ev.message || "").trim();
  if (msg === "!campfire" || msg === "!campfirepot") {
    send(player, `[Cobbleverse] Click una campfire pot. ${CAMPFIRE_RECIPES.length} recetas. Requiere calor cercano.`);
  }
});
