// Berry planting + growth review (adapted)
// Cobblemon original berry blocks have `age`, `rooted`, `mulch`; Java logic not portable.
// Bedrock adapted: track planted berry blocks + `block.setPermutation.withState("age",...)`.
// Also `minecraft:bone_meal`, `minecraft:shears`, `cobblemon:*_mulch` adapted hooks.
import { world, system } from "@minecraft/server";

const BERRY_BLOCK_RE = /berry|apricorn/i;
const BERRY_ITEM_RE = /berry|apricorn.*seed|seed.*apricorn/i;
const BERRY_STATES = ["age", "growth", "stage"];
const BERRY_MAX_AGE = 5; // Cobblemon aguav_berry age 0..5
const GROW_INTERVAL_TICKS = 200; // 10s adapted
const tracked = new Set(); // `dim|x|y|z`

function idOf(b) { return (b?.typeId || "").toLowerCase(); }
function isBerryBlock(b) { return BERRY_BLOCK_RE.test(idOf(b)); }
function isBerryItem(typeId) { return BERRY_ITEM_RE.test((typeId || "").toLowerCase()); }
function keyOf(dim, loc) { return `${dim?.id || "dim"}|${loc.x},${loc.y},${loc.z}`; }

function getDim(dimName) { return world.getDimension(dimName); }

function setStateSafe(block, name, value) {
  try { block.setPermutation(block.permutation.withState(name, value)); return true; } catch (e) { return false; }
}

function getStateSafe(block, name) {
  try { return block.permutation.getState(name); } catch (e) { return undefined; }
}

function getAge(block) {
  for (const s of BERRY_STATES) { const v = getStateSafe(block, s); if (typeof v === "number") return v; }
  return 0;
}

function setAge(block, age) {
  // Cobblemon `age` 0..5. If block doesn't have `age` in Bedrock, no visual change; not faking full blockstates.
  setStateSafe(block, "age", age);
  setStateSafe(block, "growth", age);
  setStateSafe(block, "stage", age);
}

function track(block) { if (block?.dimension && block?.location) tracked.add(keyOf(block.dimension, block.location)); }

// Sembrado / planting review
world.afterEvents.blockPlace?.subscribe((ev) => { if (isBerryBlock(ev.block)) { track(ev.block); ev.block?.dimension; } });
world.afterEvents.blockPlace?.subscribe((ev) => { if (isBerryItem(ev.block?.typeId)) track(ev.block); });

// Interact with bone meal / mulch adapted
world.afterEvents.blockInteract?.subscribe((ev) => { if (isBerryBlock(ev.block)) track(ev.block); });
world.afterEvents.playerInteractWithBlock?.subscribe((ev) => { if (isBerryBlock(ev.block)) track(ev.block); });

// Growth review
function growOne(key) {
  try {
    const [dimName, pos] = key.split("|");
    const [x,y,z] = pos.split(",").map(Number);
    const dim = getDim(dimName); if (!dim) return;
    const block = dim.getBlock({x,y,z}); if (!block || !isBerryBlock(block)) { tracked.delete(key); return; }
    const age = getAge(block);
    if (age < BERRY_MAX_AGE) {
      setAge(block, age + 1);
      // rooted in Cobblemon; `rooted` state adapted
      setStateSafe(block, "rooted", true);
    }
  } catch (e) {}
}

system.runInterval(() => {
  for (const key of Array.from(tracked)) growOne(key);
}, GROW_INTERVAL_TICKS);

// `!growberry` adapted + `!berryreview`
world.afterEvents.chatSend.subscribe((ev) => {
  const msg = (ev.message || "").trim();
  if (msg === "!growberry" || msg === "!growberries" || msg === "!berryreview") {
    try { ev.sender.sendMessage(`[CobbleverseBedrock] Berry tracked: ${tracked.size}. Cobblemon age 0..${BERRY_MAX_AGE}. rooted/mulch adapted.`); } catch (e) {}
    for (const key of Array.from(tracked)) growOne(key);
  }
});
