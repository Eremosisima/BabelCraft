#!/usr/bin/env python3
"""
Actualiza el mcaddon con los mcpacks corregidos.
"""
import zipfile
from pathlib import Path

base_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted")
bp_mcpack = base_dir / "cobbleverse_BP.mcpack"
rp_mcpack = base_dir / "cobbleverse_RP.mcpack"
mcaddon = base_dir / "cobbleverse.mcaddon"

print(f"Creando {mcaddon.name} desde los mcpacks...")

if mcaddon.exists():
    mcaddon.unlink()

with zipfile.ZipFile(mcaddon, 'w', zipfile.ZIP_STORED) as zf:
    zf.write(bp_mcpack, bp_mcpack.name)
    zf.write(rp_mcpack, rp_mcpack.name)

print(f"[OK] {mcaddon.name} creado ({mcaddon.stat().st_size / (1024*1024):.2f} MB)")

# Verificar integridad
with zipfile.ZipFile(mcaddon, 'r') as zf:
    bad = zf.testzip()
    if bad:
        print(f"[ERROR] archivo corrupto en {bad}")
    else:
        print(f"[OK] Integridad verificada: {len(zf.namelist())} archivos")
