#!/usr/bin/env python3
"""CobbleverseBedrock independent project builder.

Does NOT modify BabelCraft. Uses existing generated BP/RP + overlays scripts.
Converter Java->Bedrock can stay in background. 
"""
from __future__ import annotations
import json
import shutil
import zipfile
from pathlib import Path

def main() -> None:
    repo = Path(__file__).resolve().parent
    babel = repo.parent
    generated = babel / "out" / "cobbleverse_converted"
    out = repo / "build"
    bp_out = out / "BP_cobbleverse"
    rp_out = out / "RP_cobbleverse"
    out.mkdir(exist_ok=True)

    # clean
    for p in (bp_out, rp_out):
        if p.exists(): shutil.rmtree(p)
    # copy generated
    if (generated / "BP_cobbleverse").exists(): shutil.copytree(generated / "BP_cobbleverse", bp_out)
    else: bp_out.mkdir(parents=True, exist_ok=True)
    if (generated / "RP_cobbleverse").exists(): shutil.copytree(generated / "RP_cobbleverse", rp_out)
    else: rp_out.mkdir(parents=True, exist_ok=True)

    # overlay independent scripts
    scripts_out = bp_out / "scripts"
    scripts_out.mkdir(parents=True, exist_ok=True)
    for f in (repo / "scripts").glob("*"):
        if f.is_file(): shutil.copy2(f, scripts_out / f.name)

    # ensure Script API module
    manifest_path = bp_out / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"format_version":2, "header":{"name":"CobbleverseBedrock","description":"","uuid":"00000000-0000-0000-0000-000000000001","version":[1,0,0],"min_engine_version":[1,21,60]}, "modules":[], "dependencies":[]}
    modules = manifest.setdefault("modules", [])
    if not any(m.get("type")=="script" for m in modules):
        modules.append({"type":"script","language":"javascript","uuid":"00000000-0000-0000-0000-000000000002","version":[1,0,0],"entry":"scripts/main.js"})
    deps = manifest.setdefault("dependencies", [])
    dep_names = {d.get("module_name") for d in deps}
    if "@minecraft/server" not in dep_names: deps.append({"module_name":"@minecraft/server","version":"1.17.0"})
    if "@minecraft/server-ui" not in dep_names: deps.append({"module_name":"@minecraft/server-ui","version":"1.0.0"})
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    addon = out / "cobbleverse_bedrock.mcaddon"
    if addon.exists(): addon.unlink()
    with zipfile.ZipFile(addon, "w", zipfile.ZIP_DEFLATED) as z:
        for base in (bp_out, rp_out):
            for f in base.rglob("*"):
                if f.is_file(): z.write(f, f.relative_to(out).as_posix())
    print(f"wrote {addon}")

if __name__ == "__main__":
    main()
