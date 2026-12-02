// Sniffer -> Cobbleverse berries
// Bedrock `minecraft:sniffer`. Adapted: when Sniffer spawns a drop near itself,
// replace it with a Cobbleverse/Pokéverse berry (Pokeverse = Cobbleverse+Cobblemon).
import { world, system, ItemStack } from "@minecraft/server";

const SNIFFER_TYPE = "minecraft:sniffer";
const SNIFFER_BERRIES = [
  // Cobblemon/Pokéverse berries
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
const SNIFFER_RADIUS = 4;

function dimLoc(e) { return { dim: e?.dimension, loc: e?.location }; }
function dist(a, b) { return Math.hypot((a.x-b.x), (a.y-b.y), (a.z-b.z)); }

function isNearSniffer(dim, loc) {
  if (!dim || !loc) return false;
  try {
    const sniffers = dim.getEntities({ type: SNIFFER_TYPE });
    for (const s of sniffers) if (dist(loc, s.location) <= SNIFFER_RADIUS) return true;
  } catch (e) {}
  return false;
}

function pickBerry() { return SNIFFER_BERRIES[Math.floor(Math.random() * SNIFFER_BERRIES.length)]; }

function replaceSnifferDrop(itemEntity) {
  try {
    if (!itemEntity || itemEntity.typeId !== "minecraft:item") return;
    const { dim, loc } = dimLoc(itemEntity);
    if (!dim || !loc) return;
    if (!isNearSniffer(dim, loc)) return;
    // don't replace already-Cobblemon/Pokéverse berries
    const stack = itemEntity.itemStack || itemEntity.getComponent("minecraft:item")?.itemStack;
    const current = stack?.typeId || "";
    if (SNIFFER_BERRIES.includes(current)) return;
    itemEntity.remove();
    dim.spawnItem(new ItemStack(pickBerry(), 1), loc);
  } catch (e) {}
}

// Sniffer dig/drop events + item spawn fallback
world.afterEvents.itemSpawn?.subscribe((ev) => system.run(() => replaceSnifferDrop(ev.entity)));
world.afterEvents.entitySpawn?.subscribe((ev) => { if (ev.entity?.typeId === "minecraft:item") system.run(() => replaceSnifferDrop(ev.entity)); });

// Poll sniffers for recently spawned drops (robust fallback)
system.runInterval(() => {
  for (const dimName of ["overworld","nether","the_end"]) {
    try {
      const dim = world.getDimension(dimName);
      for (const item of dim.getEntities({ type: "minecraft:item" })) replaceSnifferDrop(item);
    } catch (e) {}
  }
}, 20);
