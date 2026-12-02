"""Cobblemon battle mechanics -> Bedrock Script API.

Best-effort, adapted implementation. NOT a full Pokémon Showdown port.
Sources reviewed (open source, MIT / etc.; see docs/battle_sources.md):
- Cobblemon (CobblemonTeam/Cobblemon / cable-mc Cobblemon) — uses Pokémon Showdown gen9 engine internally.
- smogon/pokemon-showdown — singles/doubles/triples/multi/freeforall, dynamax/gigantamax, terastallize.
- pret/pokeemerald, pret/pokecrystal, pret/pokediamond, pret/pokeplatinum — GBA/NDS original logic.
- rh-hideout/pokeemerald-expansion — Gigantamax/Tera etc.
- pkmn/engine — minimal complete battle simulation engine, single/double.
- pagefaultgames/pokerogue — SpeciesFormChange, FormChangePhase, EvolutionPhase, MegaEvolutionAccessModifier, GigantamaxAccessModifier, TerastallizeAccessModifier, EvolutionItemModifier.
- REA — inspect Cobblemon jar where source unavailable.

This module emits `scripts/battle.js`, `scripts/pokemon_data.json`.
"""

from __future__ import annotations

import json

from ..model import SourceMod
from .base import MechanicsContext, register

# Species capable of Gigantamax (mainline Gen 8 list; Mega Showdown may extend).
GMAX_SPECIES = {
    "venusaur", "charizard", "blastoise", "butterfree", "pikachu", "meowth", "machamp",
    "gengar", "kingler", "lapras", "eevee", "snorlax", "garbodor", "melmetal",
    "rillaboom", "cinderace", "inteleon", "corviknight", "orbeetle", "drednaw", "coalossal",
    "flapple", "appletun", "sandaconda", "toxtricity", "sandaconda",
    "centiskorch", "hatterene", "grimmsnarl", "alcremie", "copperajah", "duraludon",
    "urshifu",
}

GMAX_MOVE = {
    "venusaur": "gmax_vine_lash",
    "charizard": "gmax_wildfire",
    "blastoise": "gmax_cannonade",
    "butterfree": "gmax_befuddle",
    "pikachu": "gmax_volt_crash",
    "meowth": "gmax_gold_rush",
    "machamp": "gmax_chi_strike",
    "gengar": "gmax_terror",
    "kingler": "gmax_foam_burst",
    "lapras": "gmax_resonance",
    "eevee": "gmax_cuddle",
    "snorlax": "gmax_replenish",
    "garbodor": "gmax_malodor",
    "melmetal": "gmax_meltdown",
    "rillaboom": "gmax_drum_solo",
    "cinderace": "gmax_fireball",
    "inteleon": "gmax_hydrosnipe",
    "corviknight": "gmax_wind_rage",
    "orbeetle": "gmax_gravitas",
    "drednaw": "gmax_stonesurge",
    "coalossal": "gmax_volcalith",
    "flapple": "gmax_tartness",
    "appletun": "gmax_sweetness",
    "sandaconda": "gmax_sandblast",
    "toxtricity": "gmax_stun_shock",
    "centiskorch": "gmax_centiferno",
    "hatterene": "gmax_smite",
    "grimmsnarl": "gmax_snooze",
    "alcremie": "gmax_finale",
    "copperajah": "gmax_steelsurge",
    "duraludon": "gmax_depletion",
    "urshifu": "gmax_one_blow",
}

# Pokémon Showdown `move MOVESPEC ...` action keywords (adapted).
ACTION_KEYWORDS = ["mega", "zmove", "ultra", "dynamax", "gigantamax", "terastalize", "terastallize"]

BATTLE_JS = r'''// BabelCraft Cobblemon Battle Engine (adapted, not full Showdown)
// Sources: Cobblemon(+Showdown gen9), Pokémon Showdown, PRET GBA/NDS, pkmn/engine, PokéRogue.
// 2vs2 doubles now. 3vs3 triples scaffold. NOT full Pokémon battle parity.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

// ---------------- Types / formats ----------------
const TYPES = ["normal","fire","water","electric","grass","ice","fighting","poison","ground","flying","psychic","bug","rock","ghost","dragon","dark","steel","fairy","stellar"];
const TYPE_CHART = {
  normal: { rock:0.5, ghost:0, steel:0.5 },
  fire: { fire:0.5, water:0.5, grass:2, ice:2, bug:2, rock:0.5, dragon:0.5, steel:2 },
  water: { fire:2, water:0.5, grass:0.5, ground:2, rock:2, dragon:0.5 },
  electric: { electric:0.5, grass:0.5, ground:0, flying:2, water:2, dragon:0.5 },
  grass: { fire:0.5, grass:0.5, poison:0.5, ground:2, flying:0.5, bug:0.5, rock:2, dragon:0.5, steel:0.5, water:2 },
  ice: { fire:0.5, ice:0.5, steel:0.5, water:0.5, grass:2, ground:2, flying:2, dragon:2 },
  fighting: { normal:2, ice:2, poison:0.5, flying:0.5, psychic:0.5, bug:0.5, rock:2, ghost:0, dark:2, steel:2, fairy:0.5 },
  poison: { poison:0.5, ground:0.5, rock:0.5, ghost:0.5, steel:0, grass:2, fairy:2 },
  ground: { fire:2, electric:2, grass:0.5, poison:2, flying:0, bug:0.5, rock:2, steel:2 },
  flying: { electric:0.5, grass:2, fighting:2, bug:2, rock:0.5, steel:0.5 },
  psychic: { fighting:2, poison:2, psychic:0.5, dark:0, steel:0.5 },
  bug: { fire:0.5, grass:2, fighting:0.5, poison:0.5, flying:0.5, psychic:2, ghost:0.5, dark:2, steel:0.5, fairy:0.5 },
  rock: { fire:2, ice:2, fighting:0.5, ground:0.5, flying:2, bug:2, steel:0.5 },
  ghost: { normal:0, psychic:2, ghost:2, dark:0.5 },
  dragon: { dragon:2, steel:0.5, fairy:0 },
  dark: { fighting:0.5, psychic:2, ghost:2, dark:0.5, fairy:0.5 },
  steel: { fire:0.5, water:0.5, electric:0.5, ice:2, rock:2, steel:0.5, fairy:2 },
  fairy: { fire:0.5, fighting:2, poison:0.5, dragon:2, dark:2, steel:0.5 },
  stellar: {}
};
const FORMAT = {
  singles: { teamSize: 3, active: 1 },
  doubles: { teamSize: 4, active: 2 }, // 2vs2 now
  triples: { teamSize: 6, active: 3 }, // 3vs3 scaffold/open
  multi: { teamSize: 4, active: 2 },
  freeforall: { teamSize: 6, active: 3 },
};
let CURRENT_FORMAT = "doubles";

// ---------------- Moves ----------------
const MOVES = {
  tackle: { type:"normal", category:"physical", power:40, accuracy:100, pp:35 },
  growl: { type:"normal", category:"status", power:0, accuracy:100, pp:40, effect:"lower_attack" },
  tailwhip: { type:"normal", category:"status", power:0, accuracy:100, pp:30, effect:"lower_defense" },
  scratch: { type:"normal", category:"physical", power:40, accuracy:100, pp:35 },
  ember: { type:"fire", category:"physical", power:40, accuracy:100, pp:25, effect:"burn" },
  vinewhip: { type:"grass", category:"physical", power:45, accuracy:100, pp:25 },
  watergun: { type:"water", category:"special", power:40, accuracy:100, pp:25 },
  thundershock: { type:"electric", category:"special", power:40, accuracy:100, pp:30, effect:"paralyze" },
  psychic: { type:"psychic", category:"special", power:90, accuracy:100, pp:10, effect:"lower_special_defense" },
  shadowball: { type:"ghost", category:"special", power:80, accuracy:100, pp:15 },
  earthquake: { type:"ground", category:"physical", power:100, accuracy:100, pp:10, spread:true },
  icebeam: { type:"ice", category:"special", power:90, accuracy:100, pp:10, effect:"freeze" },
  protect: { type:"normal", category:"status", power:0, accuracy:100, pp:10, protect:true },
  swordsdance: { type:"normal", category:"status", power:0, accuracy:100, pp:20, effect:"raise_attack_2" },
  recover: { type:"normal", category:"status", power:0, accuracy:100, pp:5, effect:"heal" },
  // Max Moves (Showdown adapted)
  max_strike: { type:"normal", category:"physical", power:90, accuracy:100, pp:5, maxMove:true },
  max_flare: { type:"fire", category:"physical", power:90, accuracy:100, pp:5, maxMove:true, spread:true },
  max_geyser: { type:"water", category:"special", power:90, accuracy:100, pp:5, maxMove:true, spread:true },
  max_lightning: { type:"electric", category:"special", power:90, accuracy:100, pp:5, maxMove:true, spread:true },
  max_overgrowth: { type:"grass", category:"special", power:90, accuracy:100, pp:5, maxMove:true, spread:true },
  // G-Max (not full)
  gmax_vine_lash: { type:"grass", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_wildfire: { type:"fire", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_cannonade: { type:"water", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_befuddle: { type:"bug", category:"status", power:0, accuracy:100, pp:5, gmax:true },
  gmax_volt_crash: { type:"electric", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_gold_rush: { type:"normal", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_chi_strike: { type:"fighting", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_terror: { type:"ghost", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_foam_burst: { type:"water", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_resonance: { type:"water", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_cuddle: { type:"normal", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_replenish: { type:"normal", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_malodor: { type:"poison", category:"status", power:0, accuracy:100, pp:5, gmax:true },
  gmax_meltdown: { type:"steel", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_drum_solo: { type:"grass", category:"physical", power:160, accuracy:100, pp:5, gmax:true },
  gmax_fireball: { type:"fire", category:"physical", power:160, accuracy:100, pp:5, gmax:true },
  gmax_hydrosnipe: { type:"water", category:"special", power:160, accuracy:100, pp:5, gmax:true },
  gmax_wind_rage: { type:"flying", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_gravitas: { type:"psychic", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_stonesurge: { type:"water", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_volcalith: { type:"rock", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_tartness: { type:"grass", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_sweetness: { type:"grass", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_sandblast: { type:"ground", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_stun_shock: { type:"electric", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_one_blow: { type:"fighting", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_rapid_flow: { type:"water", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_centiferno: { type:"fire", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_smite: { type:"psychic", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_snooze: { type:"dark", category:"status", power:0, accuracy:100, pp:5, gmax:true },
  gmax_finale: { type:"fairy", category:"special", power:90, accuracy:100, pp:5, gmax:true },
  gmax_steelsurge: { type:"steel", category:"physical", power:90, accuracy:100, pp:5, gmax:true },
  gmax_depletion: { type:"dragon", category:"special", power:90, accuracy:100, pp:5, gmax:true },
};

// Gigantamax access (PokéRogue `GigantamaxAccessModifier`, Showdown `gigantamax`)
const GMAX_SPECIES = __GMAX_SPECIES__;
const GMAX_MOVE = __GMAX_MOVE__;

// ---------------- Stats / damage ----------------
function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
function randInt(n) { return Math.floor(Math.random() * n); }
function otherType(type) { return type === "stellar" ? "normal" : type; }

function effectiveTypes(pokemon) {
  let types = [pokemon.primaryType || "normal"];
  if (pokemon.secondaryType) types.push(pokemon.secondaryType);
  if (pokemon.terastallized && pokemon.teraType) types = [pokemon.teraType]; // Tera changes defensive typing
  if (pokemon.mega && pokemon.megaType) types = pokemon.megaType;
  return types;
}

function typeEffectiveness(moveType, defenderTypes) {
  // Terastallization STAB rules simplified. Stellar adapted.
  if (moveType === "stellar") return 2;
  let mult = 1;
  for (const t of defenderTypes) {
    const chart = TYPE_CHART[moveType] || {};
    const m = chart[t];
    if (m !== undefined) mult *= m;
  }
  return mult;
}

function isStab(attacker, moveType) {
  const types = effectiveTypes(attacker);
  if (attacker.terastallized && attacker.teraType) {
    if (moveType === attacker.teraType) return 2; // Tera STAB simplified
    if (types.includes(moveType)) return 1.5;
  }
  return types.includes(moveType) ? 1.5 : 1;
}

function stat(pokemon, name, stageName) {
  const base = pokemon.baseStats?.[name] ?? pokemon.baseStats?.[name === "defence" ? "defense" : name] ?? 50;
  const stage = pokemon.stages?.[stageName || name] ?? 0;
  const mult = stage >= 0 ? (2 + stage) / 2 : 2 / (2 - stage);
  return Math.floor(base * mult);
}

function maxHpFor(pokemon) {
  const base = pokemon.baseStats?.hp ?? 50;
  const level = pokemon.level ?? 5;
  let hp = Math.floor(((2 * base + (pokemon.iv ?? 15)) * level) / 100) + level + 10;
  if (pokemon.dynamaxed || pokemon.gmaxed) hp *= 2; // Showdown Dynamax; PokéRogue Gmax differs
  if (pokemon.mega && pokemon.megaHpMult) hp = Math.floor(hp * pokemon.megaHpMult);
  return hp;
}

function calcDamage(attacker, defender, move) {
  if (!move || !move.power || move.category === "status") return 0;
  const level = attacker.level ?? 5;
  const power = move.power;
  const atkName = move.category === "special" ? "special_attack" : "attack";
  const defName = move.category === "special" ? "special_defence" : "defence";
  const atk = stat(attacker, atkName);
  const def = Math.max(1, stat(defender, defName));
  let dmg = Math.floor(Math.floor(Math.floor(2 * level / 5 + 2) * power * atk / def) / 50) + 2;
  const stab = isStab(attacker, move.type);
  const eff = typeEffectiveness(move.type, effectiveTypes(defender));
  const crit = Math.random() < (1 / 16) ? 1.5 : 1;
  const random = 0.85 + Math.random() * 0.15;
  dmg = Math.floor(dmg * stab * eff * crit * random);
  if (defender.protecting) dmg = 0;
  return Math.max(eff > 0 ? 1 : 0, dmg);
}

// ---------------- Battle state ----------------
let BATTLES = new Map(); // key -> Battle
let PARTY_KEY = "cobbleverse:party";
let BATTLE_ACCESS_KEY = "cobbleverse:battle_access";

function send(player, msg) { try { player.sendMessage(msg); } catch (e) {} }
function sendAll(msg) { try { world.sendMessage(msg); } catch (e) {} }

function defaultMoves(pokemon) {
  const learned = (pokemon.moves || []).map((m) => {
    const name = typeof m === "string" ? m.split(":").pop() : m.name;
    return (name || "").toLowerCase().replace(/[^a-z0-9]/g, "");
  }).filter((n) => n && (MOVES[n] || n));
  // Always at least tackle.
  return (learned.length ? learned.slice(0, 4) : ["tackle"]);
}

function makePokemon(seed, side) {
  const id = (seed.id || seed.entity || seed.name || "cobblemon:bulbasaur").toLowerCase();
  const base = id.includes(":") ? id.split(":").pop() : id;
  const pokemon = {
    id, name: seed.name || base, side,
    level: seed.level ?? 5,
    primaryType: (seed.primaryType || "normal").toLowerCase(),
    secondaryType: seed.secondaryType ? seed.secondaryType.toLowerCase() : null,
    baseStats: seed.baseStats || { hp:50, attack:50, defence:50, special_attack:50, special_defence:50, speed:50, defense:50 },
    moves: seed.moves || [], moveList: [],
    stages: { attack:0, defence:0, special_attack:0, special_defence:0, speed:0 },
    hp: 0, maxHp: 0,
    teraType: (seed.teraType || seed.primaryType || "normal").toLowerCase(),
    terastallized: false, teraPrepared: false,
    mega: false, megaType: seed.megaType || null, megaHpMult: seed.megaHpMult || null,
    dynamaxed: false, gmaxed: false, gmaxFactor: !!seed.gmaxFactor || GMAX_SPECIES.includes(base),
    ultraBursted: false, primal: false,
    protecting: false, evolvesTo: seed.evolutions || [], xp: seed.xp || 0, fainted: false,
  };
  pokemon.moveList = seed.moveList || defaultMoves(pokemon);
  pokemon.maxHp = maxHpFor(pokemon);
  pokemon.hp = pokemon.maxHp;
  return pokemon;
}

function activePokemon(battle, side) {
  return battle.sides[side].active.map((i) => battle.sides[side].team[i]).filter(Boolean);
}

function living(battle, side) { return activePokemon(battle, side).filter((p) => !p.fainted && p.hp > 0); }

function sendOutNext(battle, side, slot) {
  const s = battle.sides[side];
  const current = s.team[s.active[slot]];
  if (current && current.hp > 0) return;
  const next = s.team.findIndex((p, i) => p.hp > 0 && !p.fainted && !s.active.includes(i));
  if (next !== -1) {
    s.active[slot] = next;
  } else {
    s.active[slot] = -1;
  }
}

function checkWin(battle) {
  const a = battle.sides.A.team.some((p) => p.hp > 0 && !p.fainted);
  const b = battle.sides.B.team.some((p) => p.hp > 0 && !p.fainted);
  if (!a || !b) {
    battle.finished = true;
    const winner = a ? "A" : "B";
    sendAll(`[Cobbleverse Battle] Battle finished. Winner: ${winner}`);
    // Evolution check for winners (adapted; not full PokéRogue)
    for (const p of battle.sides[winner].team) tryEvolve(p, null);
  }
  return battle.finished;
}

// ---------------- Gimmicks ----------------
function canMega(pokemon) { return !pokemon.mega && !pokemon.dynamaxed && !pokemon.gmaxed && !pokemon.terastallized; }
function canDynamax(pokemon) { return !pokemon.dynamaxed && !pokemon.gmaxed && !pokemon.terastallized && !pokemon.mega; }
function canGmax(pokemon) { return canDynamax(pokemon) && pokemon.gmaxFactor && GMAX_SPECIES.includes((pokemon.id.split(":").pop())); }
function canTera(pokemon) { return !pokemon.terastallized && !pokemon.dynamaxed && !pokemon.gmaxed && !pokemon.mega; }

function applyGimmick(pokemon, action) {
  // Showdown keywords adapted. Once per pokemon/battle simplified.
  if (action.mega && canMega(pokemon)) {
    pokemon.mega = true;
    sendAll(`[Cobbleverse Battle] ${pokemon.name} Mega Evolved!`);
  }
  if ((action.ultra || action.ultraBurst) && !pokemon.ultraBursted) {
    pokemon.ultraBursted = true;
    pokemon.mega = true;
    sendAll(`[Cobbleverse Battle] ${pokemon.name} Ultra Burst!`);
  }
  if ((action.zmove || action.zMove) ) {
    pokemon.zMove = true;
    sendAll(`[Cobbleverse Battle] ${pokemon.name} used a Z-Move!`);
  }
  if (action.gigantamax || action.gmax || action.dynamax) {
    if (action.gigantamax || action.gmax) {
      if (canGmax(pokemon)) { pokemon.gmaxed = true; pokemon.dynamaxed = true; sendAll(`[Cobbleverse Battle] ${pokemon.name} Gigantamaxed!`); }
      else if (canDynamax(pokemon)) { pokemon.dynamaxed = true; sendAll(`[Cobbleverse Battle] ${pokemon.name} Dynamaxed!`); }
    } else if (canDynamax(pokemon)) { pokemon.dynamaxed = true; sendAll(`[Cobbleverse Battle] ${pokemon.name} Dynamaxed!`); }
  }
  if (action.terastalize || action.terastallize || action.tera) {
    if (canTera(pokemon)) { pokemon.terastallized = true; sendAll(`[Cobbleverse Battle] ${pokemon.name} Terastallized into ${pokemon.teraType}!`); }
  }
}

function moveFor(pokemon, moveName) {
  let name = (moveName || "tackle").toLowerCase().replace(/[^a-z0-9]/g, "");
  if (pokemon.gmaxed && GMAX_MOVE[pokemon.id.split(":").pop()]) {
    // G-Max replaces move of own type in Showdown; simplified to signature move.
    name = GMAX_MOVE[pokemon.id.split(":").pop()];
  } else if (pokemon.dynamaxed) {
    // Max Move simplified by category/type.
    if (!MOVES[name]) name = "max_strike";
    else if (MOVES[name].category === "status") name = "max_strike";
    else name = "max_strike";
  }
  return MOVES[name] || MOVES.tackle;
}

// ---------------- Targeting / doubles ----------------
function chooseTargets(battle, attackerSide, move, requestedTargets) {
  const foe = attackerSide === "A" ? "B" : "A";
  const allies = activePokemon(battle, attackerSide).filter((p) => p.hp > 0);
  const foes = activePokemon(battle, foe).filter((p) => p.hp > 0);
  if (requestedTargets && requestedTargets.length) return requestedTargets;
  if (move.spread) return foes.concat(allies.filter((p) => p !== arguments)); // spread hits foes; ally filtered later
  if (foes.length === 0) return [];
  return [foes[randInt(foes.length)]];
}

function spreadMultiplier(targetCount) { return targetCount > 1 ? 0.5 : 1; }

// ---------------- Evolution / forms ----------------
function tryEvolve(pokemon, trigger) {
  const evolutions = pokemon.evolvesTo || [];
  for (const evo of evolutions) {
    const variant = (evo.variant || evo.type || "level_up").toLowerCase();
    const reqs = evo.requirements || [];
    let ok = true;
    for (const req of reqs) {
      const v = (req.variant || "").toLowerCase();
      if (v === "level" && pokemon.level < (req.minLevel ?? req.min_level ?? 999)) ok = false;
      if (v === "friendship" && (pokemon.friendship ?? 50) < (req.amount ?? req.minFriendship ?? 200)) ok = false;
      if (v === "trade" && !trigger?.trade) ok = false;
      if ((v === "item" || v === "evolution_item") && !trigger?.item) ok = false;
    }
    if (variant === "level_up" || variant === "level" || variant === "levelup") {
      const minLevel = evo.minLevel ?? evo.min_level ?? reqs.find(r=>(r.variant||"").toLowerCase()==="level")?.minLevel ?? 999;
      if (pokemon.level < minLevel) ok = false;
    }
    if (!ok) continue;
    const result = (evo.result || evo.target || "").toLowerCase();
    if (!result) continue;
    const old = pokemon.name;
    pokemon.id = result.includes(":") ? result : "cobblemon:" + result;
    pokemon.name = result.split(":").pop();
    // stats reload would need pokemon_data lookup; mark adapted.
    sendAll(`[Cobbleverse Battle] ${old} evolved into ${pokemon.name}!`);
    pokemon.evolvesTo = []; // simple once
    return true;
  }
  return false;
}

// Gigantamax + Tera forms adapted (PokéRogue `SpeciesFormChange`)
function setForm(pokemon, form) { pokemon.form = form; }
function unmax(pokemon) { pokemon.dynamaxed = false; pokemon.gmaxed = false; pokemon.terastallized = false; pokemon.mega = false; }

// ---------------- Battle run ----------------
function runTurn(battle, actionsA, actionsB) {
  if (battle.finished) return;
  battle.turn++;
  for (const side of ["A","B"]) for (const p of battle.sides[side].team) { p.protecting = false; p.zMove = false; }

  // Build action list, order by speed (adapted Showdown). 2vs2 doubles + 3vs3 triples.
  const actions = [];
  const fmt = FORMAT[CURRENT_FORMAT] || FORMAT.doubles;
  const activeCount = fmt.active;
  for (const side of ["A","B"]) {
    const acts = side === "A" ? actionsA : actionsB;
    for (let slot = 0; slot < activeCount; slot++) {
      const attacker = battle.sides[side].team[battle.sides[side].active[slot]];
      if (!attacker || attacker.hp <= 0 || attacker.fainted) continue;
      const a = acts[slot] || { move: "tackle" };
      if (a.action === "switch") { /* switch scaffold */ }
      applyGimmick(attacker, a);
      actions.push({ side, slot, attacker, action: a });
    }
  }
  actions.sort((x, y) => {
    const sx = stat(x.attacker, "speed"); const sy = stat(y.attacker, "speed");
    return sy - sx;
  });

  for (const act of actions) {
    if (battle.finished) break;
    const attacker = act.attacker;
    if (attacker.hp <= 0 || attacker.fainted) continue;
    const moveName = act.action.move || act.action.moveName || "tackle";
    const move = moveFor(attacker, moveName);
    if ((moveName === "protect" || move.protect)) { attacker.protecting = true; sendAll(`[Cobbleverse Battle] ${attacker.name} protected itself!`); continue; }
    if (move.category === "status" && move.effect === "raise_attack_2") { attacker.stages.attack += 2; continue; }
    if (move.effect === "heal") { attacker.hp = Math.min(attacker.maxHp, attacker.hp + Math.floor(attacker.maxHp/2)); continue; }
    const foe = act.side === "A" ? "B" : "A";
    let targets = [];
    if (move.spread) {
      targets = activePokemon(battle, foe).filter((p)=>p.hp>0);
    } else {
      const foes = activePokemon(battle, foe).filter((p)=>p.hp>0);
      targets = foes.length ? [foes[randInt(foes.length)]] : [];
    }
    // Spread moves halve in doubles/triples (Showdown adapted)
    const mult = move.spread && targets.length > 1 ? 0.5 : 1;
    for (const target of targets) {
      const dmg = Math.floor(calcDamage(attacker, target, move) * mult);
      target.hp = Math.max(0, target.hp - dmg);
      sendAll(`[Cobbleverse Battle] ${attacker.name} used ${moveName} on ${target.name} for ${dmg}. ${target.name} HP ${target.hp}/${target.maxHp}`);
      if (target.hp <= 0) { target.fainted = true; sendAll(`[Cobbleverse Battle] ${target.name} fainted!`); attacker.xp += 10; tryEvolve(attacker, null); }
    }
  }
  // switches
  for (const side of ["A","B"]) { const s = battle.sides[side]; for (let slot=0;slot<activeCount;slot++) sendOutNext(battle, side, slot); }
  checkWin(battle);
}

function startBattle(player, format) {
  CURRENT_FORMAT = FORMAT[format] ? format : "doubles";
  const fmt = FORMAT[CURRENT_FORMAT];
  // Read owned party from player dynamic property; fallback demo.
  let party = [];
  try { const raw = player.getDynamicProperty(PARTY_KEY); if (raw) party = JSON.parse(raw); } catch (e) {}
  if (!party.length) {
    party = [
      { id:"cobblemon:bulbasaur", name:"Bulbasaur", primaryType:"grass", secondaryType:"poison", baseStats:{hp:45,attack:49,defence:49,special_attack:65,special_defence:65,speed:45}, moves:["1:tackle","1:growl","3:vinewhip"], level:5 },
      { id:"cobblemon:charmander", name:"Charmander", primaryType:"fire", baseStats:{hp:39,attack:52,defence:43,special_attack:60,special_defence:50,speed:65}, moves:["1:scratch","1:growl","7:ember"], level:5 },
      { id:"cobblemon:squirtle", name:"Squirtle", primaryType:"water", baseStats:{hp:44,attack:48,defence:65,special_attack:50,special_defence:64,speed:43}, moves:["1:tackle","1:tailwhip","7:watergun"], level:5 },
      { id:"cobblemon:pikachu", name:"Pikachu", primaryType:"electric", baseStats:{hp:35,attack:55,defence:40,special_attack:50,special_defence:50,speed:90}, moves:["1:thundershock","1:growl"], level:5 },
      { id:"cobblemon:eevee", name:"Eevee", primaryType:"normal", baseStats:{hp:55,attack:55,defence:50,special_attack:45,special_defence:65,speed:55}, moves:["1:tackle","1:tailwhip"], level:5 },
      { id:"cobblemon:gengar", name:"Gengar", primaryType:"ghost", secondaryType:"poison", baseStats:{hp:60,attack:65,defence:60,special_attack:130,special_defence:75,speed:110}, moves:["1:shadowball","1:tackle"], level:5 },
    ];
  }
  const teamSize = Math.min(fmt.teamSize, Math.max(fmt.active, party.length));
  const teamA = party.slice(0, teamSize).map((p, i)=>makePokemon(p, "A"));
  const teamB = party.slice(0, teamSize).map((p, i)=>makePokemon(p, "B")); // demo opponent mirror; wild/trainer integration TODO
  const battle = {
    id: "b_" + Date.now(),
    player, format: CURRENT_FORMAT, turn: 0, finished: false,
    sides: {
      A: { active: [...Array(fmt.active).keys()], team: teamA },
      B: { active: [...Array(fmt.active).keys()], team: teamB },
    },
  };
  BATTLES.set(player.name, battle);
  send(player, `[Cobbleverse Battle] Started ${CURRENT_FORMAT} (${fmt.active}vs${fmt.active}). Turn 1.`);
  send(player, `A: ${activePokemon(battle,"A").map(p=>p.name).join(", ")}`);
  send(player, `B: ${activePokemon(battle,"B").map(p=>p.name).join(", ")}`);
  // auto demo turn for testing: `!battle` runs one turn with tackle 2vs2
  runTurn(battle,
    activePokemon(battle,"A").map(()=>({move:"tackle"})),
    activePokemon(battle,"B").map(()=>({move:"tackle"})),
  );
}

// Chat interface
world.afterEvents.chatSend.subscribe((ev) => {
  const player = ev.sender; if (!player) return;
  const msg = (ev.message || "").trim();
  if (msg === "!battle" || msg.startsWith("!battle ")) {
    const fmt = msg.slice("!battle".length).trim() || "doubles";
    system.run(() => startBattle(player, fmt));
  } else if (msg === "!battle2v2" || msg === "!2v2") {
    system.run(() => startBattle(player, "doubles"));
  } else if (msg === "!battle3v3" || msg === "!3v3") {
    system.run(() => startBattle(player, "triples"));
  } else if (msg === "!evolve") {
    const party = JSON.parse(player.getDynamicProperty(PARTY_KEY) || "[]");
    for (const p of party) tryEvolve(p, {item:null, trade:false});
    player.setDynamicProperty(PARTY_KEY, JSON.stringify(party));
    send(player, "[Cobbleverse] Evolution check done (adapted; reload party to see stat changes).");
  } else if (msg === "!gmax" || msg === "!gigantamax") {
    const b = BATTLES.get(player.name); if (b) { const p=activePokemon(b,"A")[0]; if (p && canGmax(p)) { p.gmaxed=true; p.dynamaxed=true; send(player,"Gigantamax ready!"); } }
  } else if (msg === "!tera" || msg === "!terastallize" || msg === "!teracristalizar") {
    const b = BATTLES.get(player.name); if (b) { const p=activePokemon(b,"A")[0]; if (p && canTera(p)) { p.terastallized=true; send(player,"Terastallized into " + p.teraType); } }
  }
});
'''


def _extract_pokemon_data(mod: SourceMod) -> list[dict]:
    out: list[dict] = []
    seen = set()
    try:
        paths = list(mod.source.walk())
    except Exception:
        paths = []
    for path in paths:
        if not path.endswith(".json"):
            continue
        low = path.lower()
        if "data/cobblemon/species/" not in low:
            continue
        if "/species_additions/" in low or "/species_features/" in low:
            continue
        try:
            data = mod.source.read_json_or(path)
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        name = (data.get("name") or path.rsplit("/", 1)[-1].removesuffix(".json")).lower()
        name = "".join(ch if ch.isalnum() or ch in {"_", ".", "-"} else "_" for ch in name)
        if not name or name in seen:
            continue
        seen.add(name)
        out.append({
            "id": f"cobblemon:{name}",
            "name": data.get("name") or name,
            "primaryType": (data.get("primaryType") or "normal").lower(),
            "secondaryType": (data.get("secondaryType") or None),
            "baseStats": data.get("baseStats") or {},
            "moves": data.get("moves") or [],
            "evolutions": data.get("evolutions") or [],
            "catchRate": data.get("catchRate"),
            "baseExperienceYield": data.get("baseExperienceYield"),
            "experienceGroup": data.get("experienceGroup"),
            "labels": data.get("labels") or [],
            "aspects": data.get("aspects") or [],
            "abilities": data.get("abilities") or [],
            "teraType": data.get("teraType") or data.get("primaryType"),
            "gmaxFactor": name in GMAX_SPECIES,
            "gmaxMove": GMAX_MOVE.get(name),
            "sourcePath": path,
        })
    return out


class CobblemonBattleConverter:
    id = "cobblemon_battle"
    name = "Cobblemon Battle Mechanics"

    def matches(self, mod: SourceMod) -> bool:
        ns = (getattr(mod, "namespace", "") or "").lower()
        name = (getattr(mod, "name", "") or "").lower()
        modid = (getattr(mod, "modid", "") or "").lower()
        haystack = " ".join([ns, name, modid])
        return "cobblemon" in haystack or "cobbleverse" in haystack

    def convert(self, ctx: MechanicsContext) -> None:
        js = BATTLE_JS.replace("__GMAX_SPECIES__", json.dumps(sorted(GMAX_SPECIES)))
        js = js.replace("__GMAX_MOVE__", json.dumps(GMAX_MOVE, ensure_ascii=False))
        ctx.writer.bp_blob("scripts/battle.js", js.encode("utf-8"))
        pokemon = _extract_pokemon_data(ctx.mod)
        ctx.writer.bp_json("scripts/pokemon_data.json", {
            "format_version": 1,
            "source": "Cobblemon data/cobblemon/species + Pokémon Showdown + PokéRogue + REA + PRET",
            "count": len(pokemon),
            "pokemon": pokemon,
        })
        ctx.note(
            "Cobblemon battle mechanics: adapted Script API engine `scripts/battle.js` "
            "(2vs2 doubles now; 3vs3 triples scaffold; mega/zmove/dynamax/gigantamax/tera; evolution). "
            "NOT full Pokémon Showdown/PokéRogue parity."
        )


register(CobblemonBattleConverter())
