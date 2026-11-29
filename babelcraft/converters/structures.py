"""Conversión/preservación de estructuras Java.

Genera `.mcstructure` best-effort desde `data/**/structure(s)/**/*.nbt` y
preserva los originales en `BP/structures_java/`.
Incluye mapeo básico Java→Bedrock, reporte de bloques no mapeados y
validación estructural de los `.mcstructure` generados.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict

from ..model import Kind, Status

BEDROCK_BLOCK_DATA_VERSION = 17959425

# Mapeos explícitos Java -> Bedrock (ampliable)
BLOCK_ID_MAP = {
    "minecraft:grass": "minecraft:grass_block",  # legacy name safety
}

# Estados Java que suelen no existir igual en Bedrock; se eliminan o normalizan
DROP_STATE_KEYS = {
    "waterlogged",  # común en Java; en Bedrock a menudo es bloque separado/estado distinto
}


def _iter_structure_paths(mod):
    seen = set()
    for path in mod.source.walk():
        low = path.lower()
        if not low.endswith(".nbt"):
            continue
        if "/structure/" in low or "/structures/" in low:
            if path not in seen:
                seen.add(path)
                yield path


def _sanitize_name(s: str) -> str:
    s = s.lower().replace("\\", "/")
    s = re.sub(r"[^a-z0-9/_\-\.]+", "_", s)
    s = s.replace(".nbt", "")
    s = s.strip("/_") or "structure"
    return s


def _parse_bool(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        lv = v.lower()
        if lv == "true":
            return True
        if lv == "false":
            return False
    return None


def _coerce_state_value(v):
    b = _parse_bool(v)
    if b is not None:
        return b
    if isinstance(v, str):
        try:
            if re.fullmatch(r"-?\d+", v):
                return int(v)
        except Exception:
            pass
        return v
    if isinstance(v, (int, float)):
        return int(v)
    return v


def _map_block(name: str, props: dict, known_block_ids: set[str]):
    notes = []
    mapped_name = BLOCK_ID_MAP.get(name, name)
    states = {}
    for k, val in (props.items() if isinstance(props, dict) else []):
        ks = str(k)
        if ks in DROP_STATE_KEYS:
            continue
        states[ks] = _coerce_state_value(val)

    status = "mapped"
    if ":" in mapped_name and not mapped_name.startswith("minecraft:"):
        # Si el bloque fue convertido al addon, es más probable que exista en Bedrock
        if mapped_name in known_block_ids:
            status = "mapped_pack"
        else:
            status = "unmapped_mod"
            notes.append(f"bloque no-vanilla/mod no mapeado: {mapped_name}")
    return mapped_name, states, status, notes


def _java_structure_to_mcstructure(nbt_value: dict, known_block_ids: set[str]):
    notes = []
    stats = {
        "placed_blocks": 0,
        "palette_size": 0,
        "entities_omitted": 0,
        "block_entities_seen": 0,
        "block_entities_converted_basic": 0,
        "mapped": 0,
        "mapped_pack": 0,
        "unmapped_mod": 0,
        "unmapped_blocks": Counter(),
    }

    size = nbt_value.get("size") or [0, 0, 0]
    if not (isinstance(size, list) and len(size) == 3):
        raise ValueError("estructura Java sin size válido")
    sx, sy, sz = [int(x) for x in size]
    if sx <= 0 or sy <= 0 or sz <= 0:
        raise ValueError("estructura Java con dimensiones vacías")

    jpalette = nbt_value.get("palette") or []
    jblocks = nbt_value.get("blocks") or []
    if not isinstance(jpalette, list) or not isinstance(jblocks, list):
        raise ValueError("estructura Java sin palette/blocks válidos")

    bpalette = []
    palette_status = []
    for b in jpalette:
        if not isinstance(b, dict):
            bpalette.append({"name": "minecraft:air", "states": {}, "version": BEDROCK_BLOCK_DATA_VERSION})
            palette_status.append("mapped")
            continue
        bname = str(b.get("Name") or "minecraft:air")
        mapped_name, states, st, n = _map_block(bname, b.get("Properties") or {}, known_block_ids)
        bpalette.append({"name": mapped_name, "states": states, "version": BEDROCK_BLOCK_DATA_VERSION})
        palette_status.append(st)
        stats[st] = stats.get(st, 0) + 1
        if st == "unmapped_mod":
            stats["unmapped_blocks"][mapped_name] += 1
        notes.extend(n)
    stats["palette_size"] = len(bpalette)

    total = sx * sy * sz
    primary = [-1] * total
    secondary = [-1] * total

    def idx(x, y, z):
        return (x * sy + y) * sz + z

    block_position_data = {}

    for blk in jblocks:
        if not isinstance(blk, dict):
            continue
        pos = blk.get("pos")
        state = blk.get("state")
        if not (isinstance(pos, list) and len(pos) == 3):
            continue
        try:
            x, y, z = int(pos[0]), int(pos[1]), int(pos[2])
            si = int(state)
        except Exception:
            continue
        if not (0 <= x < sx and 0 <= y < sy and 0 <= z < sz):
            continue
        if si < 0 or si >= len(bpalette):
            continue
        bname = bpalette[si].get("name")
        primary[idx(x, y, z)] = -1 if bname == "minecraft:air" else si
        stats["placed_blocks"] += 1

        # Basic block entity preservation in block_position_data (best-effort)
        nbt = blk.get("nbt")
        if isinstance(nbt, dict):
            stats["block_entities_seen"] += 1
            # Store minimal raw info under a custom key for manual inspection/tools.
            # Bedrock expects specific tick/container data; full conversion is out of scope.
            try:
                key = str(idx(x, y, z))
                block_position_data[key] = {
                    "block_entity_data": {
                        "babelcraft_java_nbt_present": True,
                        "id": nbt.get("id") if isinstance(nbt.get("id"), str) else None,
                    }
                }
                stats["block_entities_converted_basic"] += 1
            except Exception:
                pass

    jentities = nbt_value.get("entities") or []
    if isinstance(jentities, list) and len(jentities) > 0:
        stats["entities_omitted"] = len(jentities)
        notes.append(f"{len(jentities)} entidades omitidas (formato Java no portable directamente)")

    try:
        from ..nbt import Int
    except Exception:
        def Int(x): return int(x)

    mc = {
        "format_version": Int(1),
        "size": [Int(sx), Int(sy), Int(sz)],
        "structure_world_origin": [Int(0), Int(0), Int(0)],
        "structure": {
            "block_indices": [primary, secondary],
            "entities": [],
            "palette": {
                "default": {
                    "block_palette": bpalette,
                    "block_position_data": block_position_data,
                }
            },
        },
    }
    # unique notes
    dedup_notes = []
    seen = set()
    for n in notes:
        if n not in seen:
            seen.add(n)
            dedup_notes.append(n)
    stats["unmapped_blocks"] = dict(stats["unmapped_blocks"])
    return mc, {**stats, "notes": dedup_notes}


def _as_int(v):
    # Soporta Int wrappers de babelcraft.nbt y valores nativos
    if hasattr(v, "value"):
        try:
            return int(v.value)
        except Exception:
            pass
    return int(v)


def _validate_mcstructure(mc: dict):
    issues = []
    try:
        size = mc.get("size") or []
        if not (isinstance(size, list) and len(size) == 3):
            issues.append("size inválido")
            return issues
        sx, sy, sz = [_as_int(x) for x in size]
        total = sx * sy * sz
        st = mc.get("structure") or {}
        bi = st.get("block_indices") or []
        if not (isinstance(bi, list) and len(bi) == 2):
            issues.append("block_indices inválido")
        else:
            for i, layer in enumerate(bi):
                if not isinstance(layer, list) or len(layer) != total:
                    issues.append(f"block_indices[{i}] longitud inválida ({len(layer) if isinstance(layer, list) else 'n/a'} != {total})")
        pal = (((st.get("palette") or {}).get("default") or {}).get("block_palette"))
        if not isinstance(pal, list):
            issues.append("block_palette inválido")
            pal = []
        pal_len = len(pal)
        # range check
        for i, layer in enumerate(bi if isinstance(bi, list) else []):
            if not isinstance(layer, list):
                continue
            for v in layer:
                if isinstance(v, bool):
                    continue
                try:
                    iv = int(v)
                except Exception:
                    continue
                if iv >= pal_len:
                    issues.append(f"índice fuera de paleta en capa {i}: {iv} >= {pal_len}")
                    break
                if iv < -1:
                    issues.append(f"índice inválido en capa {i}: {iv}")
                    break
        for b in pal[:5000]:
            if not isinstance(b, dict) or not b.get("name"):
                issues.append("entrada de paleta sin name")
                break
    except Exception as ex:  # noqa: BLE001
        issues.append(f"excepción de validación: {ex!r}")
    return issues


def convert(ctx) -> None:
    mod, writer, result = ctx.mod, ctx.writer, ctx.result
    items = []
    generated = 0
    preserved = 0
    validation_ok = 0
    validation_failed = 0
    agg_unmapped = Counter()

    try:
        from ..nbt import load as nbt_load, dump as nbt_dump, NBT
    except Exception as ex:  # noqa: BLE001
        nbt_load = nbt_dump = NBT = None
        result.error("structures.nbt", "structures", f"módulo NBT no disponible: {ex!r}")

    ns = ctx.ns or mod.namespace or "babelcraft"
    known_block_ids = set(getattr(ctx, "block_ids", set()) or [])

    for path in sorted(_iter_structure_paths(mod)):
        e = result.entry(path, Kind.STRUCTURE)
        rel = path
        rel_out = rel[len("data/"):] if rel.startswith("data/") else rel
        preserve_rpath = f"structures_java/{rel_out}"

        raw = None
        try:
            raw = mod.source.read_bytes(path)
            writer.bp_blob(preserve_rpath, raw)
            preserved += 1
        except Exception as ex:  # noqa: BLE001
            e.status = Status.RESIDUE
            e.note(f"no se pudo preservar la estructura Java: {ex!r}")
            continue

        item = {
            "source": path,
            "preserved_at": f"BP/{preserve_rpath}",
            "format": "java_nbt",
            "mcstructure": None,
            "convertible_to_bedrock_mcstructure": False,
            "validation": None,
        }

        if nbt_load and nbt_dump and raw is not None:
            try:
                jnbt = nbt_load(raw)
                if not isinstance(jnbt.value, dict):
                    raise ValueError("NBT raíz no es compound")
                mc, meta = _java_structure_to_mcstructure(jnbt.value, known_block_ids)
                issues = _validate_mcstructure(mc)
                rel_name = _sanitize_name(rel_out)
                out_rel = f"structures/{ns}/{rel_name}.mcstructure"
                writer.bp_blob(out_rel, nbt_dump(NBT(name="", value=mc), compressed=False))
                generated += 1
                item["mcstructure"] = f"BP/{out_rel}"
                item["convertible_to_bedrock_mcstructure"] = True
                item["mcstructure_meta"] = {
                    "placed_blocks": meta.get("placed_blocks"),
                    "palette_size": meta.get("palette_size"),
                    "entities_omitted": meta.get("entities_omitted"),
                    "block_entities_seen": meta.get("block_entities_seen"),
                    "block_entities_converted_basic": meta.get("block_entities_converted_basic"),
                    "mapped": meta.get("mapped"),
                    "mapped_pack": meta.get("mapped_pack"),
                    "unmapped_mod": meta.get("unmapped_mod"),
                }
                item["unmapped_blocks"] = meta.get("unmapped_blocks", {})
                agg_unmapped.update(meta.get("unmapped_blocks", {}))
                item["validation"] = {"ok": len(issues) == 0, "issues": issues}

                if issues:
                    validation_failed += 1
                    e.status = Status.ADAPTED
                    e.note("estructura convertida a .mcstructure pero con incidencias de validación")
                    for iss in issues[:10]:
                        e.note(f"validación: {iss}")
                else:
                    validation_ok += 1
                    e.status = Status.ADAPTED
                    e.note("estructura Java convertida (best-effort) a .mcstructure")

                # summarize mapping concerns
                if meta.get("unmapped_mod"):
                    e.note(f"{meta.get('unmapped_mod')} bloques no-vanilla sin mapeo confirmado (pueden faltar en Bedrock)")
                if meta.get("block_entities_seen"):
                    e.note(f"{meta.get('block_entities_seen')} block entities detectadas; conversión básica/parcial")
                if meta.get("entities_omitted"):
                    e.note(f"{meta.get('entities_omitted')} entidades omitidas (formato Java no portable)")
            except Exception as ex:  # noqa: BLE001
                e.status = Status.RESIDUE
                e.note("estructura Java (.nbt) preservada en BP como referencia; conversión best-effort a .mcstructure falló")
                e.note(str(ex))
        else:
            e.status = Status.RESIDUE
            e.note("estructura Java (.nbt) preservada en BP como referencia; módulo NBT no disponible")

        items.append(item)

    if items:
        writer.bp_json("structures_java/index.json", {
            "format": "babelcraft-java-structures-index",
            "count": len(items),
            "preserved": preserved,
            "generated_mcstructure_best_effort": generated,
            "validation_ok": validation_ok,
            "validation_failed": validation_failed,
            "note": "Estructuras Java preservadas y convertidas best-effort a .mcstructure. Revisar bloques no mapeados, estados y entidades/block entities.",
            "top_unmapped_blocks": dict(agg_unmapped.most_common(50)),
            "items": items,
        })
        writer.bp_json("structures_java/conversion_report.json", {
            "generated": generated,
            "preserved": preserved,
            "validation_ok": validation_ok,
            "validation_failed": validation_failed,
            "top_unmapped_blocks": dict(agg_unmapped.most_common(100)),
        })
