#!/usr/bin/env python3
"""
Analiza errores específicos de iconos de items
"""
import json
from pathlib import Path
from collections import defaultdict

logs_dir = Path(r"C:\Users\PC\AppData\Roaming\Minecraft Bedrock\logs")
log_files = sorted(logs_dir.glob("ContentLog*.txt"), reverse=True)

if not log_files:
    print("No se encontró ningún content log")
    exit()

log_file = log_files[0]
print(f"Analizando: {log_file.name}\n")

with open(log_file, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Analizar errores de "Missing icon"
missing_icon_errors = [l.strip() for l in lines if 'Missing icon for data-driven item' in l and 'error' in l.lower()]

print(f"=== ERRORES DE MISSING ICON ===")
print(f"Total: {len(missing_icon_errors)}\n")

# Extraer nombres de items
item_names = []
for error in missing_icon_errors:
    # Extraer el nombre del item entre comillas
    if "'" in error:
        parts = error.split("'")
        if len(parts) >= 2:
            item_names.append(parts[1])

# Contar por item
item_counts = defaultdict(int)
for name in item_names:
    item_counts[name] += 1

print(f"Items únicos con missing icon: {len(item_counts)}\n")
print("Top 20 items con más errores:\n")

for name, count in sorted(item_counts.items(), key=lambda x: x[1], reverse=True)[:20]:
    print(f"  {name}: {count} veces")

# Mostrar ejemplos completos
print("\n\n=== EJEMPLOS DE ERRORES COMPLETOS ===\n")
for i, err in enumerate(missing_icon_errors[:10], 1):
    print(f"[{i}] {err}")

# Verificar si los items existen en el BP
print("\n\n=== VERIFICACIÓN DE ITEMS EN BP ===\n")

bp_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted\BP_cobbleverse\items")
rp_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted\RP_cobbleverse\textures\items")

if bp_dir.exists():
    print(f"Items en BP: {len(list(bp_dir.glob('*.json')))}")

if rp_dir.exists():
    print(f"Texturas de items en RP: {len(list(rp_dir.glob('*.png')))}")

# Verificar un item específico
test_item = "cobblemon:aguav_berry"
item_name = test_item.split(":")[1]

print(f"\nVerificando item: {test_item}")

# Buscar en BP
bp_file = bp_dir / f"cobblemon_{item_name}.json"
if bp_file.exists():
    print(f"  BP file existe: {bp_file}")
    with open(bp_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"  Contenido BP: {json.dumps(data, indent=2)[:500]}...")
else:
    print(f"  BP file NO existe: {bp_file}")

# Buscar textura en RP
texture_file = rp_dir / f"{item_name}.png"
if texture_file.exists():
    print(f"  Textura existe: {texture_file}")
else:
    print(f"  Textura NO existe: {texture_file}")
    # Buscar textura alternativa
    alt_textures = list(rp_dir.glob(f"*{item_name}*.png"))
    if alt_textures:
        print(f"  Texturas alternativas encontradas: {[t.name for t in alt_textures[:3]]}")
