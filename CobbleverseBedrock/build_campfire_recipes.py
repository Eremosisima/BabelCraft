#!/usr/bin/env python3
"""Genera scripts/campfire_recipes.js desde Cobblemon `recipe/campfire_pot/**/*.json`."""
from __future__ import annotations
import json
from pathlib import Path

def main() -> None:
    repo = Path(__file__).resolve().parent
    babel = repo.parent
    sources = [
        babel / "out" / "cobbleverse_merged_source" / "data" / "cobblemon" / "recipe" / "campfire_pot",
        babel / "BabelCraft" / "out" / "cobbleverse_merged_source" / "data" / "cobblemon" / "recipe" / "campfire_pot",
    ]
    recipes = []
    for src in sources:
        if not src.exists():
            continue
        for f in src.rglob("*.json"):
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(d, dict):
                continue
            result = d.get("result") or {}
            recipes.append({
                "id": f.stem,
                "name": f.stem.replace("_", " ").title(),
                "type": d.get("type"),
                "category": d.get("category"),
                "ingredients": d.get("ingredients") or [],
                "result": result,
                "seasoningTag": d.get("seasoningTag"),
                "seasoningProcessors": d.get("seasoningProcessors") or [],
                "heatRequired": True,
                "source": f"data/cobblemon/recipe/campfire_pot/{f.relative_to(src).as_posix()}",
            })
        break
    recipes.sort(key=lambda r: r["id"])
    custom = repo / "custom_recipes" / "campfire_pot.json"
    custom_recipes = []
    if custom.exists():
        try:
            custom_recipes = json.loads(custom.read_text(encoding="utf-8"))
        except Exception:
            custom_recipes = []
    if isinstance(custom_recipes, list):
        for r in custom_recipes:
            if isinstance(r, dict):
                r.setdefault("heatRequired", True)
                r.setdefault("source", "CobbleverseBedrock custom recipe")
                recipes.append(r)
    recipes.sort(key=lambda r: (r.get("source","").startswith("CobbleverseBedrock custom"), r["id"]))
    out = repo / "scripts" / "campfire_recipes.js"
    out.write_text(
        "// Generated from Cobblemon data/cobblemon/recipe/campfire_pot + CobbleverseBedrock custom_recipes. Adapted for Bedrock.\n"
        "export const CAMPFIRE_RECIPES = " + json.dumps(recipes, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    (repo / "scripts" / "campfire_recipes.json").write_text(json.dumps(recipes, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(recipes)} campfire pot recipes -> {out}")

if __name__ == "__main__":
    main()
