// Sniffer -> Cobbleverse / Pokéverse berries + roots + block-under-aware picks
// Bedrock `minecraft:sniffer`. Adapted runtime drop replacement.
// ONLY the block underneath the Sniffer matters. No biome. No vanilla behavior-pack override.
import { world, system, ItemStack } from "@minecraft/server";

const SNIFFER_TYPE = "minecraft:sniffer";
const SNIFFER_RADIUS = 4;
const SNIFFER_ROOT_CHANCE = 0.25; // adapted; not full vanilla Sniffer loot table

const SNIFFER_BERRIES = [
  "cobblemon:oran_berry","cobblemon:cheri_berry","cobblemon:chesto_berry","cobblemon:pecha_berry",
  "cobblemon:aspear_berry","cobblemon:rawst_berry","cobblemon:leppa_berry","cobblemon:persim_berry",
  "cobblemon:lum_berry","cobblemon:sitrus_berry","cobblemon:figy_berry","cobblemon:wiki_berry",
  "cobblemon:mago_berry","cobblemon:aguav_berry","cobblemon:iapapa_berry","cobblemon:occa_berry",
  "cobblemon:passho_berry","cobblemon:wacan_berry","cobblemon:rindo_berry","cobblemon:yache_berry",
  "cobblemon:chople_berry","cobblemon:kebia_berry","cobblemon:shuca_berry","cobblemon:coba_berry",
  "cobblemon:payapa_berry","cobblemon:tanga_berry","cobblemon:charti_berry","cobblemon:kasib_berry",
  "cobblemon:haban_berry","cobblemon:colbur_berry","cobblemon:babiri_berry","cobblemon:roseli_berry",
  "cobblemon:chilan_berry","cobblemon:liechi_berry","cobblemon:ganlon_berry","cobblemon:salac_berry",
  "cobblemon:petaya_berry","cobblemon:apicot_berry","cobblemon:lansat_berry","cobblemon:starf_berry",
  "cobblemon:micle_berry","cobblemon:custap_berry","cobblemon:jaboca_berry","cobblemon:rowap_berry",
  "cobblemon:kee_berry","cobblemon:maranga_berry","cobblemon:enigma_berry","cobblemon:bluk_berry",
  "cobblemon:nanab_berry","cobblemon:wepear_berry","cobblemon:pinap_berry","cobblemon:razz_berry",
  "cobblemon:cornn_berry","cobblemon:magost_berry","cobblemon:rabuta_berry","cobblemon:nomel_berry",
  "cobblemon:spelon_berry","cobblemon:pamtre_berry","cobblemon:watmel_berry","cobblemon:durin_berry",
  "cobblemon:belue_berry","cobblemon:tamato_berry","cobblemon:grepa_berry","cobblemon:hondew_berry",
  "cobblemon:kelpsy_berry","cobblemon:qualot_berry","cobblemon:pomeg_berry","cobblemon:apricorn_berry",
];

// Raíces / herbs (Cobblemon `revival_herb`, `energy_root`, `big_root`, etc. + vanilla roots)
const SNIFFER_ROOTS = [
  "cobblemon:revival_herb",
  "cobblemon:energy_root",
  "cobblemon:big_root",
  "cobblemon:medicinal_leek",
  "cobblemon:hearty_grains",
  "cobblemon:miracle_seed",
  "cobblemon:ponigiri_beetroot",
  "minecraft:carrot",
  "minecraft:potato",
  "minecraft:beetroot",
  "minecraft:glowstone_dust",
  "minecraft:redstone",
  "minecraft:nether_wart",
];

const SNIFFER_LOOT = SNIFFER_BERRIES.concat(SNIFFER_ROOTS);

// ONLY block under Sniffer -> preferred berries/roots. No biome.
const SNIFFER_BLOCK_MAP = [
  { keys:["minecraft:grass_block","minecraft:dirt","minecraft:grass_path","minecraft:coarse_dirt","minecraft:rooted_dirt"], berries:["cobblemon:oran_berry","cobblemon:cheri_berry","cobblemon:pecha_berry","cobblemon:leppa_berry"], roots:["minecraft:carrot","minecraft:potato","cobblemon:medicinal_leek"] },
  { keys:["minecraft:sand","minecraft:red_sand","minecraft:gravel"], berries:["cobblemon:tanga_berry","cobblemon:charti_berry","cobblemon:leppa_berry","cobblemon:rawst_berry"], roots:["minecraft:beetroot","cobblemon:energy_root"] },
  { keys:["minecraft:mycelium","minecraft:mushroom"], berries:["cobblemon:kasib_berry","cobblemon:lum_berry","cobblemon:wiki_berry","cobblemon:mago_berry"], roots:["cobblemon:big_root","cobblemon:kasib_berry"] },
  { keys:["minecraft:moss_block","minecraft:podzol","minecraft:mud","minecraft:clay"], berries:["cobblemon:oran_berry","cobblemon:wiki_berry","cobblemon:mago_berry","cobblemon:aguav_berry","cobblemon:iapapa_berry"], roots:["cobblemon:revival_herb","cobblemon:big_root","cobblemon:medicinal_leek"] },
  { keys:["minecraft:stone","minecraft:deepslate","minecraft:tuff","minecraft:calcite","minecraft:dripstone"], berries:["cobblemon:kasib_berry","cobblemon:colbur_berry","cobblemon:babiri_berry","cobblemon:chilan_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust"] },
  { keys:["minecraft:netherrack","minecraft:basalt","minecraft:blackstone"], berries:["cobblemon:haban_berry","cobblemon:roseli_berry","cobblemon:tamato_berry"], roots:["minecraft:glowstone_dust","minecraft:redstone"] },
  { keys:["minecraft:crimson_nylium","minecraft:warped_nylium"], berries:["cobblemon:enigma_berry","cobblemon:spelon_berry","cobblemon:rabuta_berry","cobblemon:kasib_berry"], roots:["minecraft:glowstone_dust","cobblemon:energy_root"] },
  { keys:["minecraft:soul_sand","minecraft:soul_soil"], berries:["cobblemon:kasib_berry","cobblemon:haban_berry","cobblemon:roseli_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust"] },
  { keys:["minecraft:end_stone","minecraft:purpur_block","minecraft:purpur_pillar"], berries:["cobblemon:lum_berry","cobblemon:enigma_berry","cobblemon:starf_berry","cobblemon:micle_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust","cobblemon:revival_herb"] },
  { keys:["minecraft:water","minecraft:kelp","minecraft:seagrass"], berries:["cobblemon:watmel_berry","cobblemon:kelpsy_berry","cobblemon:belue_berry","cobblemon:durin_berry"], roots:["minecraft:beetroot","cobblemon:kelpsy_berry"] },
  { keys:["minecraft:snow","minecraft:ice","minecraft:packed_ice","minecraft:blue_ice"], berries:["cobblemon:aspear_berry","cobblemon:yache_berry","cobblemon:chilan_berry"], roots:["cobblemon:revival_herb"] },
  // Cobblemon planted berry blocks underneath -> same berry
  { keys:["cobblemon:revival_herb"], berries:["cobblemon:revival_herb"], roots:["cobblemon:revival_herb"] },

  // Nether wart block / piedra del End
  { keys:["minecraft:nether_wart_block"], berries:["cobblemon:haban_berry","cobblemon:roseli_berry","cobblemon:kasib_berry","cobblemon:enigma_berry","cobblemon:tamato_berry"], roots:["minecraft:glowstone_dust","minecraft:redstone","cobblemon:energy_root","minecraft:nether_wart"] },
  { keys:["minecraft:end_stone"], berries:["cobblemon:lum_berry","cobblemon:enigma_berry","cobblemon:starf_berry","cobblemon:micle_berry","cobblemon:chilan_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust","cobblemon:revival_herb"] },

  // Sculk ("skulk") variants
  { keys:["minecraft:sculk","minecraft:sculk_catalyst","minecraft:sculk_vein","minecraft:sculk_sensor","minecraft:sculk_shrieker"], berries:["cobblemon:kasib_berry","cobblemon:colbur_berry","cobblemon:babiri_berry","cobblemon:roseli_berry","cobblemon:chilan_berry","cobblemon:enigma_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust","cobblemon:revival_herb","cobblemon:energy_root"] },

  // Bedrock
  { keys:["minecraft:bedrock"], berries:["cobblemon:lum_berry","cobblemon:enigma_berry","cobblemon:starf_berry","cobblemon:micle_berry","cobblemon:kasib_berry","cobblemon:chilan_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust","cobblemon:revival_herb","cobblemon:energy_root","cobblemon:big_root"] },
];

function dimLoc(e) { return { dim: e?.dimension, loc: e?.location }; }
function dist(a, b) { return Math.hypot((a.x-b.x), (a.y-b.y), (a.z-b.z)); }
function pick(list) { return list[Math.floor(Math.random() * list.length)]; }
function isNearSniffer(dim, loc) {
  if (!dim || !loc) return false;
  try { for (const s of dim.getEntities({ type: SNIFFER_TYPE })) if (dist(loc, s.location) <= SNIFFER_RADIUS) return true; } catch (e) {}
  return false;
}

// ONLY block under Sniffer. No biome. `minecraft:...` + `cobblemon:...`.
function blockBelowType(dim, loc) {
  try { const b = dim.getBlock({ x: loc.x, y: loc.y - 1, z: loc.z }); return (b?.typeId || "").toLowerCase(); } catch (e) { return ""; }
}

function firstMatching(map, haystack) {
  for (const entry of map) if (entry.keys.some((k) => haystack.includes(k))) return entry;
  return null;
}

function pickSnifferDrop(dim, loc) {
  const below = blockBelowType(dim, loc); // only block underneath Sniffer
  const match = firstMatching(SNIFFER_BLOCK_MAP, below);

  // Raíces / revival herb / etc.
  if (Math.random() < SNIFFER_ROOT_CHANCE) {
    const roots = (match?.roots || []).concat(SNIFFER_ROOTS);
    return pick(roots.length ? roots : SNIFFER_ROOTS);
  }

  // Bayas según bloque bajo el Sniffer. Luego global.
  const berries = match?.berries || [];
  if (berries.length) return pick(berries);
  return pick(SNIFFER_BERRIES);
}

function replaceSnifferDrop(itemEntity) {
  try {
    if (!itemEntity || itemEntity.typeId !== "minecraft:item") return;
    const { dim, loc } = dimLoc(itemEntity);
    if (!dim || !loc) return;
    if (!isNearSniffer(dim, loc)) return;
    const stack = itemEntity.itemStack || itemEntity.getComponent("minecraft:item")?.itemStack;
    const current = stack?.typeId || "";
    if (SNIFFER_LOOT.includes(current)) return;
    const drop = pickSnifferDrop(dim, loc);
    itemEntity.remove();
    dim.spawnItem(new ItemStack(drop, 1), loc);
  } catch (e) {}
}

// Sniffer dig/drop events + item spawn fallback
world.afterEvents.itemSpawn?.subscribe((ev) => system.run(() => replaceSnifferDrop(ev.entity)));
world.afterEvents.entitySpawn?.subscribe((ev) => { if (ev.entity?.typeId === "minecraft:item") system.run(() => replaceSnifferDrop(ev.entity)); });

// Poll sniffers for recently spawned drops (robust fallback)
system.runInterval(() => {
  for (const dimName of ["overworld","nether","the_end"]) {
    try { const dim = world.getDimension(dimName); for (const item of dim.getEntities({ type: "minecraft:item" })) replaceSnifferDrop(item); } catch (e) {}
  }
}, 20);
