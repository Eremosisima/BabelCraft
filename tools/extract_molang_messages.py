#!/usr/bin/env python3
"""
Extrae mensajes completos de errores de Molang para análisis detallado
"""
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

# Extraer mensajes completos de errores de Molang
print("=== MENSAJES COMPLETOS DE ERRORES DE MOLANG ===\n")

molang_messages = []

for line in lines:
    if '[Molang]' in line and 'error' in line:
        # Extraer el mensaje después de [error]-
        match = re.search(r'\[Molang\]\[error\]-(.+)', line)
        if match:
            message = match.group(1).strip()
            molang_messages.append(message)

print(f"Total de mensajes extraídos: {len(molang_messages)}\n")

# Mostrar los primeros 20 mensajes completos
print("--- Primeros 20 mensajes ---\n")
for i, msg in enumerate(molang_messages[:20], 1):
    print(f"[{i}] {msg}")
    print()

# Agrupar por patrón de error
print("\n=== AGRUPACIÓN POR PATRÓN ===\n")

patrones = defaultdict(list)

for msg in molang_messages:
    # Extraer el tipo de error
    if 'not found' in msg.lower():
        if 'animation' in msg.lower():
            patrones['animation_not_found'].append(msg)
        elif 'query' in msg.lower():
            patrones['query_not_found'].append(msg)
        elif 'variable' in msg.lower():
            patrones['variable_not_found'].append(msg)
        else:
            patrones['other_not_found'].append(msg)
    elif 'unsupported' in msg.lower() or 'unknown' in msg.lower():
        patrones['unsupported'].append(msg)
    elif 'syntax' in msg.lower() or 'parse' in msg.lower():
        patrones['syntax_error'].append(msg)
    elif 'math.abs' in msg:
        patrones['math_abs'].append(msg)
    else:
        patrones['other'].append(msg)

for patron, mensajes in sorted(patrones.items(), key=lambda x: len(x[1]), reverse=True):
    print(f"\n{patron}: {len(mensajes)} errores")
    if mensajes:
        print(f"  Ejemplo: {mensajes[0][:150]}...")
