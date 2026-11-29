"""Conversión best-effort de Cobblemon spawn_pool_world -> Bedrock spawn_rules.

Cobblemon define spawns en `data/<ns>/spawn_pool_world/*.json` con condiciones
ricas (biome tags, bucket, sky light, weather, presets...). Bedrock usa
`spawn_rules/*.json` con un modelo más simple. La conversión es aproximada:
se preserva el intento de spawn natural cuando es posible y se documentan
limitaciones en el informe.
"""

from __future__ import annotations

from typing import Any

from ..model import Kind, Status, slug

_SPAWN_DIRS = (
    "data/{}/spawn_pool_world",
    "data/{}/spawn_pool_world/",
)

# Mapeo aproximado Cobblemon bucket -> peso Bedrock.
_BUCKET_WEIGHT = {
    "common": 100,
    "uncommon": 50,
    "rare": 20,
    "ultra-rare": 8,
}

# Mapeo aproximado de tags Cobblemon -> filtros Bedrock.
# Conservador: solo tags con equivalente razonable.
_BIOME_TAG_MAP = {
    "#cobblemon:is_overworld": {"test": "has_biome_tag", "value": "overworld"},
    "#cobblemon:is_plains": {"test": "has_biome_tag", "value": "plains"},
    "#cobblemon:is_forest": {"test": "has_biome_tag", "value": "forest"},
    "#cobblemon:is_taiga": {"test": "has_biome_tag", "value": "taiga"},
    "#cobblemon:is_jungle": {"test": "has_biome_tag", "value": "jungle"},
    "#cobblemon:is_desert": {"test": "has_biome_tag", "value": "desert"},
    "#cobblemon:is_savanna": {"test": "has_biome_tag", "value": "savanna"},
    "#cobblemon:is_swamp": {"test": "has_biome_tag", "value": "swamp"},
    "#cobblemon:is_beach": {"test": "has_biome_tag", "value": "beach"},
    "#cobblemon:is_ocean": {"test": "has_biome_tag", "value": "ocean"},
    "#cobblemon:is_river": {"test": "has_biome_tag", "value": "river"},
    "#cobblemon:is_mountain": {"test": "has_biome_tag", "value": "mountain"},
    "#cobblemon:is_hills": {"test": "has_biome_tag", "value": "mountain"},
    "#cobblemon:is_snowy": {"test": "has_biome_tag", "value": "frozen"},
    "#cobblemon:is_freezing": {"test": "has_biome_tag", "value": "frozen"},
    "#cobblemon:is_cold": {"test": "has_biome_tag", "value": "cold"},
    "#cobblemon:is_temperate": {"test": "has_biome_tag", "value": "overworld"},
    "#cobblemon:is_warm": {"test": "has_biome_tag", "value": "warm"},
    "#cobblemon:is_arid": {"test": "has_biome_tag", "value": "desert"},
    "#cobblemon:is_badlands": {"test": "has_biome_tag", "value": "mesa"},
    "#cobblemon:is_mushroom": {"test": "has_biome_tag", "value": "mooshroom_island"},
    "#cobblemon:is_cave": {"test": "has_biome_tag", "value": "caves"},
    "#cobblemon:is_deep_dark": {"test": "has_biome_tag", "value": "deep_dark"},
    "#cobblemon:is_dripstone": {"test": "has_biome_tag", "value": "dripstone_caves"},
    "#cobblemon:is_lush": {"test": "has_biome_tag", "value": "lush_caves"},
    "#cobblemon:is_floral": {"test": "has_biome_tag", "value": "flower_forest"},
    "#cobblemon:is_spooky": {"test": "has_biome_tag", "value": "roofed"},
    "#cobblemon:is_magical": {"test": "has_biome_tag", "value": "roofed"},
    "#cobblemon:is_volcanic": {"test": "has_biome_tag", "value": "extreme_hills"},
    "#cobblemon:is_sky": {"test": "has_biome_tag", "value": "the_end"},
    "#cobblemon:is_end": {"test": "has_biome_tag", "value": "the_end"},
    "#cobblemon:nether/is_basalt": {"test": "has_biome_tag", "value": "basalt_deltas"},
    "#cobblemon:nether/is_crimson": {"test": "has_biome_tag", "value": "crimson_forest"},
    "#cobblemon:nether/is_warped": {"test": "has_biome_tag", "value": "warped_forest"},
    "#cobblemon:nether/is_soul_sand": {"test": "has_biome_tag", "value": "soulsand_valley"},
    "#cobblemon:nether/is_wasteland": {"test": "has_biome_tag", "value": "nether_wastes"},
    "#cobblemon:is_freshwater": {"test": "has_biome_tag", "value": "river"},
    "#cobblemon:is_coast": {"test": "has_biome_tag", "value": "beach"},
    "#minecraft:is_overworld": {"test": "has_biome_tag", "value": "overworld"},
    "#minecraft:is_nether": {"test": "has_biome_tag", "value": "nether"},
    "#minecraft:is_end": {"test": "has_biome_tag", "value": "the_end"},
    "#minecraft:is_ocean": {"test": "has_biome_tag", "value": "ocean"},
    "#minecraft:is_deep_ocean": {"test": "has_biome_tag", "value": "deep_ocean"},
    "#minecraft:is_beach": {"test": "has_biome_tag", "value": "beach"},
    "#minecraft:is_river": {"test": "has_biome_tag", "value": "river"},
    "#minecraft:is_hill": {"test": "has_biome_tag", "value": "mountain"},
    "#minecraft:is_mountain": {"test": "has_biome_tag", "value": "mountain"},
    "#minecraft:is_forest": {"test": "has_biome_tag", "value": "forest"},
    "#minecraft:is_jungle": {"test": "has_biome_tag", "value": "jungle"},
    "#minecraft:is_taiga": {"test": "has_biome_tag", "value": "taiga"},
    "#minecraft:is_savanna": {"test": "has_biome_tag", "value": "savanna"},
    "#minecraft:is_badlands": {"test": "has_biome_tag", "value": "mesa"},
}


def convert(ctx) -> None:
    mod, writer, result = ctx.mod, ctx.writer, ctx.result
    ns = ctx.ns

    # Recoger todos los spawns por entidad
    entity_spawns: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    spawn_files: list[str] = []

    for fmt in _SPAWN_DIRS:
        prefix = fmt.format(ns).rstrip("/")
        for path in mod.source.glob(prefix + "/"):
            if not path.endswith(".json"):
                continue
            spawn_files.append(path)
            data = mod.source.read_json_or(path)
            if not isinstance(data, dict):
                result.residue(path, Kind.WORLDGEN, "spawn_pool_world JSON ilegible")
                continue
            spawns = data.get("spawns")
            if not isinstance(spawns, list):
                result.residue(path, Kind.WORLDGEN, "spawn_pool_world sin lista 'spawns'")
                continue
            for spawn in spawns:
                if not isinstance(spawn, dict):
                    continue
                pokemon = str(spawn.get("pokemon") or "").strip()
                if not pokemon:
                    continue
                ident = f"{ns}:{pokemon}" if ":" not in pokemon else pokemon
                entity_spawns.setdefault(ident, []).append((path, spawn))

    # Generar una regla de spawn por entidad (combinando condiciones)
    for ident, entries in entity_spawns.items():
        # Solo generar spawn rules para entidades que el addon conoce/emite
        raw_name = ident.split(":", 1)[1]
        entity_name = slug(raw_name).strip("_")
        if not entity_name:
            for src_path, _ in entries:
                result.residue(src_path, Kind.WORLDGEN, f"spawn_pool_world con identificador no portable: {ident!r}")
            continue
        safe_ident = f"{ns}:{entity_name}"
        bp_entity = f"entities/{ns}_{entity_name}.entity.json"
        if bp_entity not in writer.bp and safe_ident not in ctx.entity_ids:
            # Puede ser una variante no generada; igual intentar si parece válido
            pass

        conditions = []
        notes: list[str] = []
        for src_path, spawn in entries:
            cond = _spawn_condition(spawn, notes)
            if cond:
                conditions.append(cond)

        if not conditions:
            # Sin condiciones mapeables: crear una regla permisiva básica
            conditions = [_fallback_condition(notes)]

        rule = {
            "format_version": "1.8.0",
            "minecraft:spawn_rules": {
                "description": {
                    "identifier": safe_ident,
                    "population_control": "animal",
                },
                "conditions": conditions,
            },
        }
        out_path = f"spawn_rules/{ns}_{entity_name}.spawn.json"
        writer.bp_json(out_path, rule)

        for src_path, _ in entries:
            e = result.entry(src_path, Kind.WORLDGEN)
            e.status = Status.ADAPTED
            e.note(f"spawn_pool_world convertido best-effort a spawn_rules/{ns}_{entity_name}.spawn.json")
            if notes:
                # anotar solo una vez por archivo
                for n in notes[:3]:
                    e.note(n)
                notes.clear()

    # Los archivos spawn_pool_world que no produjeron nada útil ya se marcarán por accounting;
    # los procesados quedan como ADAPTED con nota.


def _spawn_condition(spawn: dict[str, Any], notes: list[str]) -> dict[str, Any] | None:
    cond: dict[str, Any] = {}

    # Posición de spawn
    pos = str(spawn.get("spawnablePositionType") or "grounded").lower()
    if pos in ("grounded", "surface"):
        cond["minecraft:spawns_on_surface"] = {}
    elif pos in ("submerged", "seafloor", "underwater"):
        cond["minecraft:spawns_underwater"] = {}
        cond["minecraft:spawns_on_surface"] = {}
    elif pos in ("underground", "cave"):
        cond["minecraft:spawns_underground"] = {}
    else:
        cond["minecraft:spawns_on_surface"] = {}

    # Peso
    bucket = str(spawn.get("bucket") or "uncommon").lower()
    base_weight = _BUCKET_WEIGHT.get(bucket, 20)
    w = spawn.get("weight")
    try:
        wf = float(w)
        if wf <= 0:
            wf = 1.0
        # Escala Cobblemon (normalmente 0.1-10) a peso Bedrock razonable
        weight = max(1, min(100, int(base_weight * max(0.2, min(5.0, wf)))))
    except Exception:
        weight = base_weight
    cond["minecraft:weight"] = {"default": weight}

    # Herd/tamaño grupo
    cond["minecraft:herd"] = {"min_size": 1, "max_size": 1}

    # Densidad básica para evitar saturación
    cond["minecraft:density_limit"] = {"surface": 4}

    # Condiciones Cobblemon
    condition = spawn.get("condition")
    if isinstance(condition, dict):
        _apply_condition_filters(condition, cond, notes)

    # Si es nether/end por biome, ajustar flags
    _adjust_dimension_flags(spawn, cond)

    return cond


def _apply_condition_filters(condition: dict[str, Any], cond: dict[str, Any], notes: list[str]) -> None:
    # Biomas
    biomes = condition.get("biomes")
    if isinstance(biomes, list):
        biome_filter = _map_biomes([str(b) for b in biomes], notes)
        if biome_filter:
            cond["minecraft:biome_filter"] = biome_filter

    # Luz de cielo
    min_sky = condition.get("minSkyLight")
    max_sky = condition.get("maxSkyLight")
    if min_sky is not None or max_sky is not None:
        try:
            mn = int(min_sky) if min_sky is not None else 0
            mx = int(max_sky) if max_sky is not None else 15
            cond["minecraft:brightness_filter"] = {
                "min": max(0, min(15, mn)),
                "max": max(0, min(15, mx)),
                "adjust_for_weather": True,
            }
        except Exception:
            pass

    # Lluvia/tiempo: Bedrock no tiene filtro directo simple equivalente; documentar
    if condition.get("isRaining") is not None:
        notes.append("condición isRaining no portable directamente a Bedrock spawn_rules; ignorada")
    if condition.get("timeRange") is not None:
        notes.append("condición timeRange no portable directamente; ignorada")


def _map_biomes(biomes: list[str], notes: list[str]) -> dict[str, Any] | None:
    filters: list[dict[str, Any]] = []
    unmapped: list[str] = []
    for b in biomes:
        b = b.strip()
        if not b:
            continue
        negated = b.startswith("!")
        tag = b[1:] if negated else b
        mapped = _BIOME_TAG_MAP.get(tag)
        if mapped is None:
            # Intentar mapeo directo si parece tag minecraft simple
            if tag.startswith("#minecraft:"):
                mapped = {"test": "has_biome_tag", "value": tag.split(":", 1)[1].replace("is_", "")}
            elif tag.startswith("#cobblemon:is_"):
                mapped = {"test": "has_biome_tag", "value": tag.split("is_", 1)[1]}
        if mapped is None:
            unmapped.append(tag)
            continue
        f = dict(mapped)
        if negated:
            f["operator"] = "!="
        filters.append(f)

    if unmapped:
        notes.append(f"biomas Cobblemon sin mapeo directo: {', '.join(unmapped[:5])}")

    if not filters:
        return None
    if len(filters) == 1:
        return filters[0]
    return {"any_of": filters}


def _adjust_dimension_flags(spawn: dict[str, Any], cond: dict[str, Any]) -> None:
    condition = spawn.get("condition")
    if not isinstance(condition, dict):
        return
    biomes = condition.get("biomes")
    if not isinstance(biomes, list):
        return
    biome_strs = [str(b).lower() for b in biomes]
    if any("nether" in b for b in biome_strs):
        cond.pop("minecraft:spawns_on_surface", None)
        cond["minecraft:spawns_underground"] = {}
    if any("end" in b or "is_sky" in b for b in biome_strs):
        cond.pop("minecraft:spawns_underground", None)
        cond["minecraft:spawns_on_surface"] = {}


def _fallback_condition(notes: list[str]) -> dict[str, Any]:
    notes.append("sin condiciones mapeables; se generó regla de spawn permisiva básica")
    return {
        "minecraft:spawns_on_surface": {},
        "minecraft:weight": {"default": 10},
        "minecraft:herd": {"min_size": 1, "max_size": 1},
        "minecraft:density_limit": {"surface": 4},
    }
