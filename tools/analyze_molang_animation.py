#!/usr/bin/env python3
"""
Analiza en detalle los errores de Molang y Animation
"""
import json
import re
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

# Analizar errores de Molang
molang_errors = []
animation_ref_errors = []
query_unsupported = []
math_abs_errors = []

for line in lines:
    if '[Molang]' in line and 'error' in line:
        molang_errors.append(line.strip())
        
        if 'animation_ref' in line:
            animation_ref_errors.append(line.strip())
        elif 'query_unsupported' in line or 'Unknown query' in line:
            query_unsupported.append(line.strip())
        elif 'math.abs' in line:
            math_abs_errors.append(line.strip())

print(f"=== ERRORES DE MOLANG ===")
print(f"Total: {len(molang_errors)}")
print(f"  - animation_ref: {len(animation_ref_errors)}")
print(f"  - query_unsupported: {len(query_unsupported)}")
print(f"  - math.abs: {len(math_abs_errors)}")
print(f"  - otros: {len(molang_errors) - len(animation_ref_errors) - len(query_unsupported) - len(math_abs_errors)}")

if animation_ref_errors:
    print(f"\n--- Primeros 10 errores de animation_ref ---")
    for err in animation_ref_errors[:10]:
        print(err[:200])

if query_unsupported:
    print(f"\n--- Primeros 10 errores de query_unsupported ---")
    for err in query_unsupported[:10]:
        print(err[:200])

if math_abs_errors:
    print(f"\n--- Errores de math.abs ---")
    for err in math_abs_errors[:10]:
        print(err[:200])

# Analizar errores de Animation
animation_errors = []
animation_length_errors = []
bone_errors = []
other_animation_errors = []

for line in lines:
    if '[Animation]' in line and 'error' in line:
        animation_errors.append(line.strip())
        
        if 'animation_length' in line:
            animation_length_errors.append(line.strip())
        elif 'bone' in line:
            bone_errors.append(line.strip())
        else:
            other_animation_errors.append(line.strip())

print(f"\n\n=== ERRORES DE ANIMATION ===")
print(f"Total: {len(animation_errors)}")
print(f"  - animation_length: {len(animation_length_errors)}")
print(f"  - bone: {len(bone_errors)}")
print(f"  - otros: {len(other_animation_errors)}")

if animation_length_errors:
    print(f"\n--- Errores de animation_length ---")
    for err in animation_length_errors:
        print(err[:200])

if bone_errors:
    print(f"\n--- Errores de bone ---")
    for err in bone_errors:
        print(err[:200])

if other_animation_errors:
    print(f"\n--- Primeros 10 otros errores de animation ---")
    for err in other_animation_errors[:10]:
        print(err[:200])
