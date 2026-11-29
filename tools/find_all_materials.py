#!/usr/bin/env python3
"""
Busca TODOS los bloques que tengan material_instances y analiza su estructura
"""
import json
from pathlib import Path

bp_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted\BP_cobbleverse\blocks")

print("Buscando TODOS los bloques con material_instances...\n")

bloques_con_material = []

for block_file in bp_dir.glob("*.json"):
    try:
        with open(block_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Buscar material_instances en múltiples ubicaciones posibles
        material_instances = None
        location = None
        
        # Ubicación 1: components.minecraft:material_instances
        if 'components' in data and 'minecraft:material_instances' in data['components']:
            material_instances = data['components']['minecraft:material_instances']
            location = 'components.minecraft:material_instances'
        
        # Ubicación 2: components.minecraft:geometry.material_instances
        elif 'components' in data and 'minecraft:geometry' in data['components']:
            geom = data['components']['minecraft:geometry']
            if isinstance(geom, dict) and 'material_instances' in geom:
                material_instances = geom['material_instances']
                location = 'components.minecraft:geometry.material_instances'
        
        # Ubicación 3: Directo en la raíz
        elif 'material_instances' in data:
            material_instances = data['material_instances']
            location = 'root.material_instances'
        
        if material_instances:
            bloques_con_material.append({
                'file': block_file.name,
                'location': location,
                'materials': material_instances
            })
    
    except Exception as e:
        pass

print(f"Encontrados {len(bloques_con_material)} bloques con material_instances:\n")

# Mostrar los primeros 10 como ejemplos
for i, bloque in enumerate(bloques_con_material[:10]):
    print(f"\n[{i+1}] {bloque['file']}")
    print(f"    Ubicación: {bloque['location']}")
    print(f"    Materiales:")
    
    for face, mat_data in bloque['materials'].items():
        if isinstance(mat_data, dict):
            render_method = mat_data.get('render_method', 'opaque')
            texture = mat_data.get('texture', 'N/A')
            print(f"      {face}: render_method={render_method}, texture={texture[:50] if texture != 'N/A' else 'N/A'}...")
        else:
            print(f"      {face}: {mat_data}")

# Analizar patrones de render_method
print(f"\n\n=== ANÁLISIS DE RENDER_METHOD ===\n")

render_methods_count = {}

for bloque in bloques_con_material:
    for face, mat_data in bloque['materials'].items():
        if isinstance(mat_data, dict):
            render_method = mat_data.get('render_method', 'opaque')
            render_methods_count[render_method] = render_methods_count.get(render_method, 0) + 1

print("Distribución de render_method:")
for method, count in sorted(render_methods_count.items(), key=lambda x: x[1], reverse=True):
    print(f"  {method}: {count}")

# Buscar bloques que tengan múltiples render_methods diferentes
print(f"\n\n=== BLOQUES CON MÚLTIPLES RENDER_METHODS ===\n")

bloques_mixed = []

for bloque in bloques_con_material:
    methods = set()
    for face, mat_data in bloque['materials'].items():
        if isinstance(mat_data, dict):
            render_method = mat_data.get('render_method', 'opaque')
            methods.add(render_method)
    
    if len(methods) > 1:
        bloques_mixed.append({
            'file': bloque['file'],
            'methods': list(methods),
            'materials': bloque['materials']
        })

print(f"Encontrados {len(bloques_mixed)} bloques con múltiples render_methods:\n")

for i, bloque in enumerate(bloques_mixed[:10]):
    print(f"\n[{i+1}] {bloque['file']}")
    print(f"    Métodos: {', '.join(bloque['methods'])}")
    print(f"    Detalle por cara:")
    for face, mat_data in bloque['materials'].items():
        if isinstance(mat_data, dict):
            render_method = mat_data.get('render_method', 'opaque')
            print(f"      {face}: {render_method}")
