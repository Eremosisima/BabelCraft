// Sniffer -> Cobbleverse / Pokéverse berries + roots + biome/block-aware picks
// Bedrock `minecraft:sniffer`. Adapted runtime drop replacement.
// NOT a full vanilla Sniffer behavior-pack override.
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
];

const SNIFFER_LOOT = SNIFFER_BERRIES.concat(SNIFFER_ROOTS);

// Biome -> preferred berries/roots (adapted; Cobblemon/Pokéverse + vanilla + Bedrock IDs)
const SNIFFER_BIOME_MAP = [
  { keys:["minecraft:plains","minecraft:sunflower_plains","minecraft:meadow","minecraft:cherry_grove"], berries:["cobblemon:oran_berry","cobblemon:sitrus_berry","cobblemon:leppa_berry","cobblemon:cheri_berry"], roots:["cobblemon:medicinal_leek","minecraft:carrot"] },
  { keys:["minecraft:forest","minecraft:birch_forest","minecraft:dark_forest","minecraft:grove","minecraft:taiga","minecraft:snowy_taiga"], berries:["cobblemon:cheri_berry","cobblemon:pecha_berry","cobblemon:rawst_berry","cobblemon:persim_berry","cobblemon:oran_berry","cobblemon:aspear_berry","cobblemon:chople_berry"], roots:["cobblemon:revival_herb","cobblemon:energy_root"] },
  { keys:["minecraft:jungle","minecraft:sparse_jungle","minecraft:bamboo_jungle","minecraft:mangrove_swamp"], berries:["cobblemon:wiki_berry","cobblemon:mago_berry","cobblemon:aguav_berry","cobblemon:iapapa_berry","cobblemon:bluk_berry","cobblemon:nanab_berry","cobblemon:wepear_berry","cobblemon:pinap_berry","cobblemon:razz_berry","cobblemon:chesto_berry"], roots:["cobblemon:big_root","cobblemon:medicinal_leek"] },
  { keys:["minecraft:savanna","minecraft:savanna_plateau","minecraft:windswept_savanna"], berries:["cobblemon:figy_berry","cobblemon:tamato_berry","cobblemon:sitrus_berry","cobblemon:leppa_berry"], roots:["cobblemon:tamato_berry","minecraft:beetroot"] },
  { keys:["minecraft:desert","minecraft:badlands","minecraft:wooded_badlands","minecraft:eroded_badlands","minecraft:sand"], berries:["cobblemon:leppa_berry","cobblemon:rawst_berry","cobblemon:tanga_berry","cobblemon:charti_berry","cobblemon:haban_berry"], roots:["minecraft:beetroot","cobblemon:energy_root"] },
  { keys:["minecraft:snowy","minecraft:frozen","minecraft:ice","minecraft:snowy_plains","minecraft:snowy_slopes","minecraft:frozen_peaks"], berries:["cobblemon:aspear_berry","cobblemon:yache_berry","cobblemon:chilan_berry","cobblemon:oran_berry"], roots:["cobblemon:revival_herb"] },
  { keys:["minecraft:swamp","minecraft:mangrove_swamp"], berries:["cobblemon:chesto_berry","cobblemon:kasib_berry","cobblemon:watmel_berry","cobblemon:durin_berry"], roots:["cobblemon:big_root","cobblemon:medicinal_leek"] },
  { keys:["minecraft:ocean","minecraft:river","minecraft:beach","minecraft:deep_ocean","minecraft:warm_ocean","minecraft:cold_ocean","minecraft:frozen_ocean"], berries:["cobblemon:kelpsy_berry","cobblemon:watmel_berry","cobblemon:durin_berry","cobblemon:belue_berry","cobblemon:pamtre_berry"], roots:["cobblemon:kelpsy_berry","minecraft:beetroot"] },
  { keys:["minecraft:nether","minecraft:nether_wastes","minecraft:basalt_deltas","minecraft:crimson_forest","minecraft:warped_forest","minecraft:soul_sand_valley"], berries:["cobblemon:haban_berry","cobblemon:roseli_berry","cobblemon:tamato_berry","cobblemon:spelon_berry","cobblemon:rabuta_berry","cobblemon:enigma_berry"], roots:["minecraft:glowstone_dust","minecraft:redstone","cobblemon:energy_root"] },
  { keys:["minecraft:end","minecraft:the_end","minecraft:end_barrens","minecraft:end_midlands","minecraft:end_highlands","minecraft:small_end_islands"], berries:["cobblemon:lum_berry","cobblemon:enigma_berry","cobblemon:starf_berry","cobblemon:micle_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust","cobblemon:revival_herb"] },
  { keys:["minecraft:mushroom_island","minecraft:mushroom","minecraft:island"], berries:["cobblemon:wiki_berry","cobblemon:mago_berry","cobblemon:aguav_berry","cobblemon:kasib_berry","cobblemon:lum_berry"], roots:["cobblemon:big_root","cobblemon:kasib_berry"] },
  { keys:["minecraft:cave","minecraft:lush_caves","minecraft:dripstone_caves","minecraft:deep_dark"], berries:["cobblemon:kasib_berry","cobblemon:colbur_berry","cobblemon:babiri_berry","cobblemon:roseli_berry","cobblemon:chilan_berry"], roots:["cobblemon:revival_herb","cobblemon:energy_root","minecraft:glowstone_dust"] },
];

// Block under Sniffer / drop location -> preferred berries/roots
const SNIFFER_BLOCK_MAP = [
  { keys:["minecraft:grass_block","minecraft:dirt","minecraft:grass_path","minecraft:coarse_dirt","minecraft:rooted_dirt"], berries:["cobblemon:oran_berry","cobblemon:cheri_berry","cobblemon:pecha_berry","cobblemon:leppa_berry"], roots:["minecraft:carrot","minecraft:potato","cobblemon:medicinal_leek"] },
  { keys:["minecraft:sand","minecraft:red_sand","minecraft:gravel"], berries:["cobblemon:tanga_berry","cobblemon:charti_berry","cobblemon:leppa_berry","cobblemon:rawst_berry"], roots:["minecraft:beetroot","cobblemon:energy_root"] },
  { keys:["minecraft:mycelium","minecraft:mushroom"], berries:["cobblemon:kasib_berry","cobblemon:lum_berry","cobblemon:wiki_berry","cobblemon:mago_berry"], roots:["cobblemon:big_root","cobblemon:kasib_berry"] },
  { keys:["minecraft:moss_block","minecraft:podzol","minecraft:mud","minecraft:clay"], berries:["cobblemon:oran_berry","cobblemon:wiki_berry","cobblemon:mago_berry","cobblemon:aguav_berry","cobblemon:iapapa_berry"], roots:["cobblemon:revival_herb","cobblemon:big_root","cobblemon:medicinal_leek"] },
  { keys:["minecraft:stone","minecraft:deepslate","minecraft:tuff","minecraft:calcite","minecraft:dripstone"], berries:["cobblemon:kasib_berry","cobblemon:colbur_berry","cobblemon:babiri_berry","cobblemon:chilan_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust"] },
  { keys:["minecraft:netherrack","minecraft:basalt","minecraft:blackstone"], berries:["cobblemon:haban_berry","cobblemon:roseli_berry","cobblemon:tamato_berry"], roots:["minecraft:glowstone_dust","minecraft:redstone"] },
  { keys:["minecraft:crimson_nylium","minecraft:warped_nylium"], berries:["cobblemon:enigma_berry","cobblemon:spelon_berry","cobblemon:rabuta_berry","cobblemon:kasib_berry"], roots:["minecraft:glowstone_dust","cobblemon:energy_root"] },
  { keys:["minecraft:soul_sand","minecraft:soul_soil"], berries:["cobblemon:kasib_berry","cobblemon:haban_berry","cobblemon:roseli_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust"] },
  { keys:["minecraft:end_stone","minecraft:purpur_block","minecraft:purpur_pillar"], berries:["cobblemon:lum_berry","cobblemon:enigma_berry","cobblemon:starf_berry"], roots:["minecraft:redstone","minecraft:glowstone_dust"] },
  { keys:["minecraft:water","minecraft:kelp","minecraft:seagrass"], berries:["cobblemon:watmel_berry","cobblemon:kelpsy_berry","cobblemon:belue_berry","cobblemon:durin_berry"], roots:["minecraft:beetroot","cobblemon:kelpsy_berry"] },
  { keys:["minecraft:snow","minecraft:ice","minecraft:packed_ice","minecraft:blue_ice"], berries:["cobblemon:aspear_berry","cobblemon:yache_berry","cobblemon:chilan_berry"], roots:["cobblemon:revival_herb"] },
  // Cobblemon planted berry blocks underneath -> same berry
  { keys:["cobblemon:revival_herb"], berries:["cobblemon:revival_herb"], roots:["cobblemon:revival_herb"] },
];

function dimLoc(e) { return { dim: e?.dimension, loc: e?.location }; }
function dist(a, b) { return Math.hypot((a.x-b.x), (a.y-b.y), (a.z-b.z)); }
function pick(list) { return list[Math.floor(Math.random() * list.length)]; }
function isNearSniffer(dim, loc) {
  if (!dim || !loc) return false;
  try { for (const s of dim.getEntities({ type: SNIFFER_TYPE })) if (dist(loc, s.location) <= SNIFFER_RADIUS) return true; } catch (e) {}
  return false;
}

function getBiomeId(dim, loc) {
  try { const b = dim.getBiome(loc); return String(b?.id || b?.name || b || "").toLowerCase(); } catch (e) { return ""; }
}

function blockBelowType(dim, loc) {
  try { const b = dim.getBlock({ x: loc.x, y: loc.y - 1, z: loc.z }); return (b?.typeId || "").toLowerCase(); } catch (e) { return ""; }
}

function blockAtType(dim, loc) {
  try { const b = dim.getBlock({ x: loc.x, y: loc.y, z: loc.z }); return (b?.typeId || "").toLowerCase(); } catch (e) { return ""; }
}

function firstMatching(map, haystack) {
  for (const entry of map) if (entry.keys.some((k) => haystack.includes(k))) return entry;
  return null;
}

function pickSnifferDrop(dim, loc) {
  const biome = getBiomeId(dim, loc);
  const below = blockBelowType(dim, loc) || blockAtType(dim, loc);
  const haystack = `${biome} ${below}`;
  const blockMatch = firstMatching(SNIFFER_BLOCK_MAP, haystack);
  const biomeMatch = firstMatching(SNIFFER_BIOME_MAP, haystack);

  // Raíces / revival herb / etc.
  if (Math.random() < SNIFFER_ROOT_CHANCE) {
    const roots = (blockMatch?.roots || []).concat(biomeMatch?.roots || []).concat(SNIFFER_ROOTS);
    return pick(roots.length ? roots : SNIFFER_ROOTS);
  }

  // Bayas por bloque sobre el que se encuentra primero, luego bioma, luego global.
  const blockBerries = blockMatch?.berries || [];
  const biomeBerries = biomeMatch?.berries || [];
  if (blockBerries.length) return pick(blockBerries);
  if (biomeBerries.length) return pick(biomeBerries);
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
