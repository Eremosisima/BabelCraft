// BabelCraft: Cobblemon starter selection + basic tutorial (Script API)
// NOTA: No implementa batalla Pokémon, captura con Poké Balls, PC ni evolución.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const STARTER_PROP = "cobbleverse:starter_chosen";
const TUTORIAL_PROP = "cobbleverse:tutorial_seen";
const NAMESPACE = "cobblemon";
const STARTERS = [{"name": "Kanto", "displayName": "Kanto", "pokemon": [{"name": "Charmander", "entity": "cobblemon:charmander", "raw": "Charmander level=5", "level": 5, "adapted": true}, {"name": "Squirtle", "entity": "cobblemon:squirtle", "raw": "Squirtle level=5", "level": 5, "adapted": true}, {"name": "Bulbasaur", "entity": "cobblemon:bulbasaur", "raw": "Bulbasaur level=5", "level": 5, "adapted": true}]}];

const TUTORIAL_LINES = [
  "¡Bienvenido a Cobbleverse en Bedrock!",
  "Selecciona tu inicial con el formulario o escribiendo: !starter <nombre>",
  "Ejemplo: !starter bulbasaur | !starter charmander | !starter squirtle",
  "Este modo tutorial es básico. Las batallas Pokémon no están implementadas en Bedrock.",
  "Poké Balls se aproximan como objetos lanzables; no capturan Pokémon.",
  "Escribe !tutorial para volver a ver esta ayuda.",
  "Escribe !starter para elegir otro inicial.",
];

function sendMessage(player, msg) {
  try { player.sendMessage(msg); } catch (e) { world.sendMessage(msg); }
}

function showTutorial(player) {
  for (const line of TUTORIAL_LINES) sendMessage(player, "[Cobbleverse] " + line);
  try { player.setDynamicProperty(TUTORIAL_PROP, true); } catch (e) {}
}

function findStarter(query) {
  if (!query) return null;
  const q = query.toLowerCase().trim();
  for (const cat of STARTERS) {
    for (const p of cat.pokemon) {
      if (p.name.toLowerCase() === q || p.entity.toLowerCase().endsWith(":" + q)) return p;
    }
  }
  return null;
}

function chooseStarter(player, entityId) {
  if (!entityId) return;
  const loc = player.location;
  try {
    player.dimension.spawnEntity(entityId, { x: loc.x, y: loc.y, z: loc.z });
  } catch (e) {
    try { player.runCommand("summon " + entityId + " ~ ~ ~"); } catch (e2) {}
  }
  try { player.setDynamicProperty(STARTER_PROP, entityId); } catch (e) {}
  try {
    const raw = player.getDynamicProperty("cobbleverse:party");
    const party = raw ? JSON.parse(raw) : [];
    party.push({ id: entityId, name: entityId.split(":").pop(), level: 5 });
    player.setDynamicProperty("cobbleverse:party", JSON.stringify(party.slice(0, 6)));
  } catch (e) {}
  sendMessage(player, "[Cobbleverse] Inicial seleccionado: " + entityId);
  showTutorial(player);
}

async function showStarterSelection(player) {
  // Formulario si @minecraft/server-ui está disponible; fallback a comandos.
  try {
    const buttons = [];
    for (const cat of STARTERS) {
      for (const p of cat.pokemon) {
        buttons.push({ label: cat.name + ": " + p.name, entity: p.entity });
      }
    }
    const form = new ActionFormData()
      .title("Cobbleverse - Elegir inicial")
      .body("Selecciona tu Pokémon inicial. (Nivel 5 en Java; Bedrock no porta owned PC completo.)");
    for (const b of buttons) form.button(b.label);
    const res = await form.show(player);
    if (res.canceled) {
      sendMessage(player, "[Cobbleverse] Selección cancelada. Escribe !starter para volver a abrir.");
      return;
    }
    const idx = res.selection;
    if (typeof idx === "number" && buttons[idx]) {
      chooseStarter(player, buttons[idx].entity);
      return;
    }
  } catch (e) {
    // Fallback a comandos de chat.
  }
  sendMessage(player, "[Cobbleverse] Elige inicial escribiendo: !starter bulbasaur | !starter charmander | !starter squirtle");
  for (const cat of STARTERS) {
    sendMessage(player, "[Cobbleverse] " + cat.name + ": " + cat.pokemon.map((p) => p.name).join(", "));
  }
}

function alreadyChosen(player) {
  try { return Boolean(player.getDynamicProperty(STARTER_PROP)); } catch (e) { return false; }
}

world.afterEvents.worldInitialize?.subscribe(() => {
  // no-op: mundo inicializado
});

world.afterEvents.playerSpawn.subscribe((ev) => {
  const player = ev.player;
  if (!player) return;
  if (ev.initialSpawn === false) return;
  system.run(() => {
    if (alreadyChosen(player)) {
      if (!player.getDynamicProperty(TUTORIAL_PROP)) showTutorial(player);
      return;
    }
    showStarterSelection(player);
  });
});

world.afterEvents.chatSend.subscribe((ev) => {
  const player = ev.sender;
  if (!player) return;
  const msg = (ev.message || "").trim();
  if (msg === "!tutorial" || msg === "!ayuda" || msg === "!help") {
    showTutorial(player);
    return;
  }
  if (msg === "!starter" || msg.startsWith("!starter ")) {
    const arg = msg.slice("!starter".length).trim();
    if (!arg) {
      system.run(() => showStarterSelection(player));
      return;
    }
    const p = findStarter(arg);
    if (p) chooseStarter(player, p.entity);
    else sendMessage(player, "[Cobbleverse] No encontré inicial: " + arg + ". Usa !starter sin argumento para listar.");
    return;
  }
});

system.run(() => {
  // inicialización lista
});


// BabelCraft battle mechanics
import "./battle.js";

// CobbleverseBedrock campfire pot
import "./campfire_pot.js";

// Sniffer -> Pokéverse berries
import "./sniffer.js";

// Berry planting + growth review
import "./berry.js";
