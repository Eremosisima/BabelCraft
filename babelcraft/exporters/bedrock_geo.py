"""Carga y utilidades para geometrías Bedrock (.geo.json)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Tuple


def load_geo_file(path: str | Path) -> Dict[str, Any]:
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def iter_geometries(doc: Dict[str, Any]) -> Iterator[Dict[str, Any]]:
    geos = doc.get("minecraft:geometry")
    if isinstance(geos, list):
        for g in geos:
            if isinstance(g, dict):
                yield g
    elif isinstance(geos, dict):
        yield geos
    # formatos legacy: {"geometry.name": {...}}
    for k, v in doc.items():
        if k.startswith("geometry.") and isinstance(v, dict):
            desc = v.get("description") or {}
            if "identifier" not in desc:
                desc = {**desc, "identifier": k}
            yield {**v, "description": desc}


def texture_size(geo: Dict[str, Any]) -> Tuple[int, int]:
    desc = geo.get("description") or {}
    tw = int(desc.get("texture_width") or 16)
    th = int(desc.get("texture_height") or 16)
    return max(1, tw), max(1, th)


def bones_index(geo: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for b in geo.get("bones") or []:
        if isinstance(b, dict) and isinstance(b.get("name"), str):
            out[b["name"]] = b
    return out
