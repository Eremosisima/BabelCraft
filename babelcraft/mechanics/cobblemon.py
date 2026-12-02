"""Conversor de mecánicas específicas de Cobblemon.

Implementa scaffold + mecánicas mínimas portables a Bedrock Script API:
- starter selection (inicial)
- tutorial mode básico

NO implementa batalla Pokémon real, captura con Poké Balls, PC, evolución,
ni lógica Java arbitraria. Esas mecánicas quedan como adapted/residue y
requieren un behavior pack con Script API más completo o una implementación
externa.
"""

from __future__ import annotations

import json

from ..model import SourceMod
from .base import MechanicsContext, register

# Iniciales por defecto si no se encuentra `starters.json` en la fuente.
DEFAULT_STARTERS = [
    {
        "name": "Kanto",
        "displayName": "Kanto",
        "pokemon": ["Charmander level=5", "Squirtle level=5", "Bulbasaur level=5"],
    }
]

STARTER_PROP = "cobbleverse:starter_chosen"
TUTORIAL_PROP = "cobbleverse:tutorial_seen"


def _read_starters(mod: SourceMod) -> dict:
    """Lee starters.json de Cobblemon si existe; si no, usa Kanto."""
    candidates = [
        "config/cobblemon/starters.json",
        "starters.json",
        "data/cobblemon/starters.json",
        "assets/cobblemon/starters.json",
    ]
    for rel in candidates:
        try:
            data = mod.source.read_json_or(rel)
            if isinstance(data, dict) and isinstance(data.get("starters"), list) and data["starters"]:
                return data
        except Exception:
            continue
    return {"allowStarterOnJoin": True, "promptStarterOnceOnly": True, "starters": DEFAULT_STARTERS}


def _pokemon_base_name(pokemon_str: str) -> str:
    """Extrae nombre base de `Bulbasaur level=5 ...`."""
    if not isinstance(pokemon_str, str):
        return ""
    return pokemon_str.strip().split(" ")[0].strip()


def _entity_id(pokemon_base: str, namespace: str = "cobblemon") -> str:
    name = pokemon_base.lower().strip()
    name = "".join(ch if ch.isalnum() or ch in {"_", ".", "-"} else "_" for ch in name)
    return f"{namespace}:{name}" if name else ""


def _normalize_starters(data: dict, namespace: str = "cobblemon") -> list[dict]:
    out: list[dict] = []
    for cat in data.get("starters") or []:
        if not isinstance(cat, dict):
            continue
        pokemon_list = cat.get("pokemon")
        if not isinstance(pokemon_list, list):
            continue
        norm_pokemon = []
        for p in pokemon_list:
            base = _pokemon_base_name(p)
            if not base:
                continue
            norm_pokemon.append({
                "name": base,
                "entity": _entity_id(base, namespace),
                "raw": p if isinstance(p, str) else base,
                # Cobblemon extras no portables directamente:
                "level": 5,
                "adapted": isinstance(p, str) and (" " in p.strip()),
            })
        if not norm_pokemon:
            continue
        out.append({
            "name": cat.get("name") or "Starters",
            "displayName": cat.get("displayName") or cat.get("name") or "Starters",
            "pokemon": norm_pokemon,
        })
    return out or [
        {
            "name": "Kanto",
            "displayName": "Kanto",
            "pokemon": [
                {"name": "Charmander", "entity": _entity_id("Charmander", namespace), "level": 5, "adapted": False},
                {"name": "Squirtle", "entity": _entity_id("Squirtle", namespace), "level": 5, "adapted": False},
                {"name": "Bulbasaur", "entity": _entity_id("Bulbasaur", namespace), "level": 5, "adapted": False},
            ],
        }
    ]


def _starter_script(starters: list[dict], namespace: str) -> str:
    starters_json = json.dumps(starters, ensure_ascii=False)
    return f"""// BabelCraft: Cobblemon starter selection + basic tutorial (Script API)
// NOTA: No implementa batalla Pokémon, captura con Poké Balls, PC ni evolución.
import {{ world, system }} from "@minecraft/server";
import {{ ActionFormData }} from "@minecraft/server-ui";

const STARTER_PROP = {json.dumps(STARTER_PROP)};
const TUTORIAL_PROP = {json.dumps(TUTORIAL_PROP)};
const NAMESPACE = {json.dumps(namespace)};
const STARTERS = {starters_json};

const TUTORIAL_LINES = [
  "¡Bienvenido a Cobbleverse en Bedrock!",
  "Selecciona tu inicial con el formulario o escribiendo: !starter <nombre>",
  "Ejemplo: !starter bulbasaur | !starter charmander | !starter squirtle",
  "Este modo tutorial es básico. Las batallas Pokémon no están implementadas en Bedrock.",
  "Poké Balls se aproximan como objetos lanzables; no capturan Pokémon.",
  "Escribe !tutorial para volver a ver esta ayuda.",
  "Escribe !starter para elegir otro inicial.",
];

function sendMessage(player, msg) {{
  try {{ player.sendMessage(msg); }} catch (e) {{ world.sendMessage(msg); }}
}}

function showTutorial(player) {{
  for (const line of TUTORIAL_LINES) sendMessage(player, "[Cobbleverse] " + line);
  try {{ player.setDynamicProperty(TUTORIAL_PROP, true); }} catch (e) {{}}
}}

function findStarter(query) {{
  if (!query) return null;
  const q = query.toLowerCase().trim();
  for (const cat of STARTERS) {{
    for (const p of cat.pokemon) {{
      if (p.name.toLowerCase() === q || p.entity.toLowerCase().endsWith(":" + q)) return p;
    }}
  }}
  return null;
}}

function chooseStarter(player, entityId) {{
  if (!entityId) return;
  const loc = player.location;
  try {{
    player.dimension.spawnEntity(entityId, {{ x: loc.x, y: loc.y, z: loc.z }});
  }} catch (e) {{
    try {{ player.runCommand("summon " + entityId + " ~ ~ ~"); }} catch (e2) {{}}
  }}
  try {{ player.setDynamicProperty(STARTER_PROP, entityId); }} catch (e) {{}}
  try {{
    const raw = player.getDynamicProperty("cobbleverse:party");
    const party = raw ? JSON.parse(raw) : [];
    party.push({{ id: entityId, name: entityId.split(":").pop(), level: 5 }});
    player.setDynamicProperty("cobbleverse:party", JSON.stringify(party.slice(0, 6)));
  }} catch (e) {{}}
  sendMessage(player, "[Cobbleverse] Inicial seleccionado: " + entityId);
  showTutorial(player);
}}

async function showStarterSelection(player) {{
  // Formulario si @minecraft/server-ui está disponible; fallback a comandos.
  try {{
    const buttons = [];
    for (const cat of STARTERS) {{
      for (const p of cat.pokemon) {{
        buttons.push({{ label: cat.name + ": " + p.name, entity: p.entity }});
      }}
    }}
    const form = new ActionFormData()
      .title("Cobbleverse - Elegir inicial")
      .body("Selecciona tu Pokémon inicial. (Nivel 5 en Java; Bedrock no porta owned PC completo.)");
    for (const b of buttons) form.button(b.label);
    const res = await form.show(player);
    if (res.canceled) {{
      sendMessage(player, "[Cobbleverse] Selección cancelada. Escribe !starter para volver a abrir.");
      return;
    }}
    const idx = res.selection;
    if (typeof idx === "number" && buttons[idx]) {{
      chooseStarter(player, buttons[idx].entity);
      return;
    }}
  }} catch (e) {{
    // Fallback a comandos de chat.
  }}
  sendMessage(player, "[Cobbleverse] Elige inicial escribiendo: !starter bulbasaur | !starter charmander | !starter squirtle");
  for (const cat of STARTERS) {{
    sendMessage(player, "[Cobbleverse] " + cat.name + ": " + cat.pokemon.map((p) => p.name).join(", "));
  }}
}}

function alreadyChosen(player) {{
  try {{ return Boolean(player.getDynamicProperty(STARTER_PROP)); }} catch (e) {{ return false; }}
}}

world.afterEvents.worldInitialize?.subscribe(() => {{
  // no-op: mundo inicializado
}});

world.afterEvents.playerSpawn.subscribe((ev) => {{
  const player = ev.player;
  if (!player) return;
  if (ev.initialSpawn === false) return;
  system.run(() => {{
    if (alreadyChosen(player)) {{
      if (!player.getDynamicProperty(TUTORIAL_PROP)) showTutorial(player);
      return;
    }}
    showStarterSelection(player);
  }});
}});

world.afterEvents.chatSend.subscribe((ev) => {{
  const player = ev.sender;
  if (!player) return;
  const msg = (ev.message || "").trim();
  if (msg === "!tutorial" || msg === "!ayuda" || msg === "!help") {{
    showTutorial(player);
    return;
  }}
  if (msg === "!starter" || msg.startsWith("!starter ")) {{
    const arg = msg.slice("!starter".length).trim();
    if (!arg) {{
      system.run(() => showStarterSelection(player));
      return;
    }}
    const p = findStarter(arg);
    if (p) chooseStarter(player, p.entity);
    else sendMessage(player, "[Cobbleverse] No encontré inicial: " + arg + ". Usa !starter sin argumento para listar.");
    return;
  }}
}});

system.run(() => {{
  // inicialización lista
}});
"""


class CobblemonMechanicsConverter:
    id = "cobblemon"
    name = "Cobblemon Mechanics"

    def matches(self, mod: SourceMod) -> bool:
        ns = (getattr(mod, "namespace", "") or "").lower()
        name = (getattr(mod, "name", "") or "").lower()
        modid = (getattr(mod, "modid", "") or "").lower()
        haystack = " ".join([ns, name, modid])
        if "cobblemon" in haystack or "cobbleverse" in haystack:
            return True
        # Heurística por assets conocidos
        try:
            for p in mod.source.glob("assets/cobblemon/"):
                if p:
                    return True
        except Exception:
            pass
        return False

    def convert(self, ctx: MechanicsContext) -> None:
        """Aplica mecánicas Cobblemon portables a Bedrock Script API."""
        starters_data = _read_starters(ctx.mod)
        namespace = ctx.namespace or "cobblemon"
        # Cobblemon usa namespace 'cobblemon' para entidades, aunque el modpack sea Cobbleverse.
        entity_namespace = "cobblemon"
        starters = _normalize_starters(starters_data, entity_namespace)

        allow_on_join = starters_data.get("allowStarterOnJoin", True)
        prompt_once = starters_data.get("promptStarterOnceOnly", True)

        script = _starter_script(starters, entity_namespace)
        # Cargar motor de batalla adaptado (Cobblemon + Showdown + PokéRogue + PRET + pkmn/engine + REA)
        script = script + "\n\n// BabelCraft battle mechanics\nimport \"./battle.js\";\n"
        ctx.writer.bp_blob("scripts/main.js", script.encode("utf-8"))

        # Guardar datos normalizados para inspección/provenance.
        ctx.writer.bp_json("scripts/starters.json", {
            "format_version": 1,
            "namespace": entity_namespace,
            "allowStarterOnJoin": allow_on_join,
            "promptStarterOnceOnly": prompt_once,
            "starter_prop": STARTER_PROP,
            "tutorial_prop": TUTORIAL_PROP,
            "starters": starters,
        })

        ctx.note(
            "Cobblemon detectado: starter selection + tutorial básico implementados con Script API "
            "(scripts/main.js). Batalla Pokémon, captura con Poké Balls, PC, evolución y lógica Java "
            "NO implementados; marcados como adapted/residue."
        )


# Registro automático al importar.
register(CobblemonMechanicsConverter())
