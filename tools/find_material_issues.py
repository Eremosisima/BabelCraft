#!/usr/bin/env python3
"""
Busca bloques que tengan material_instances mezclando opaque y transparent
"""
import json
from pathlib import Path

bp_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted\BP_cobbleverse\blocks")

print("Buscando bloques con material_instances problemáticos...\n")

problemas = []

for block_file in bp_dir.glob("*.json"):
    try:
        with open(block_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Buscar material_instances
        if 'minecraft:geometry' in data.get('components', {}):
            geom = data['components']['minecraft:geometry']
            if 'material_instances' in geom:
                materials = geom['material_instances']
                
                # Contar tipos de material
                opaque_count = 0
                transparent_count = 0
                
                for face, mat_data in materials.items():
                    if isinstance(mat_data, dict):
                        render_method = mat_data.get('render_method', 'opaque')
                        if render_method in ['opaque', '']:
                            opaque_count += 1
                        else:
                            transparent_count += 1
                
                # Si hay mezcla de opaque y transparent, es un problema
                if opaque_count > 0 and transparent_count > 0:
                    problemas.append({
                        'file': block_file.name,
                        'opaque': opaque_count,
                        'transparent': transparent_count,
                        'materials': materials
                    })
        
        # También verificar en components directos
        if 'minecraft:material_instances' in data.get('components', {}):
            materials = data['components']['minecraft:material_instances']
            
            opaque_count = 0
            transparent_count = 0
            
            for face, mat_data in materials.items():
                if isinstance(mat_data, dict):
                    render_method = mat_data.get('render_method', 'opaque')
                    if render_method in ['opaque', '']:
                        opaque_count += 1
                    else:
                        transparent_count += 1
            
            if opaque_count > 0 and transparent_count > 0:
                problemas.append({
                    'file': block_file.name,
                    'opaque': opaque_count,
                    'transparent': transparent_count,
                    'materials': materials
                })
    
    except Exception as e:
        print(f"Error procesando {block_file.name}: {e}")

print(f"Encontrados {len(problemas)} bloques con material_instances mezclados:\n")

for prob in problemas:
    print(f"\n{prob['file']}:")
    print(f"  Opaque: {prob['opaque']}, Transparent: {prob['transparent']}")
    print(f"  Materiales:")
    for face, mat_data in prob['materials'].items():
        if isinstance(mat_data, dict):
            render_method = mat_data.get('render_method', 'opaque')
            print(f"    {face}: {render_method}")
