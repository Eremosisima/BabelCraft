#!/usr/bin/env python3
"""
Analiza TODOS los bloques del BP para encontrar errores de MaterialInstances
"""
import json
from pathlib import Path
from collections import defaultdict

bp_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted\BP_cobbleverse\blocks")

print("Analizando TODOS los bloques del BP...\n")

total_bloques = 0
bloques_con_materiales = 0
bloques_con_problemas = 0

problemas_por_bloque = []
render_methods_por_bloque = defaultdict(set)

for block_file in bp_dir.glob("*.json"):
    total_bloques += 1
    
    try:
        with open(block_file, 'r', encoding='utf-8') as f:
            content = f.read()
            data = json.loads(content)
        
        # Buscar material_instances en la estructura correcta
        block_def = data.get('minecraft:block', {})
        components = block_def.get('components', {})
        material_instances = components.get('minecraft:material_instances', {})
        
        if material_instances:
            bloques_con_materiales += 1
            
            # Analizar render_methods de este bloque
            render_methods = set()
            for material_name, material_data in material_instances.items():
                if isinstance(material_data, dict):
                    render_method = material_data.get('render_method', 'opaque')
                    render_methods.add(render_method)
                    render_methods_por_bloque[block_file.name].add(render_method)
            
            # Si hay más de un render_method, es un problema
            if len(render_methods) > 1:
                bloques_con_problemas += 1
                problemas_por_bloque.append({
                    'file': block_file.name,
                    'render_methods': list(render_methods),
                    'materials': material_instances
                })
    
    except Exception as e:
        pass

print(f"Total de bloques analizados: {total_bloques}")
print(f"Bloques con material_instances: {bloques_con_materiales}")
print(f"Bloques con múltiples render_methods: {bloques_con_problemas}")

if bloques_con_problemas > 0:
    print(f"\n=== BLOQUES CON PROBLEMAS DE MATERIALINSTANCES ===\n")
    print(f"Encontrados {bloques_con_problemas} bloques con mezcla de render_methods:\n")
    
    for i, problema in enumerate(problemas_por_bloque[:20], 1):
        print(f"\n[{i}] {problema['file']}")
        print(f"    Render methods mezclados: {', '.join(problema['render_methods'])}")
        print(f"    Detalles de materiales:")
        for mat_name, mat_data in problema['materials'].items():
            if isinstance(mat_data, dict):
                render_method = mat_data.get('render_method', 'opaque')
                texture = mat_data.get('texture', 'N/A')
                print(f"      {mat_name}:")
                print(f"        render_method: {render_method}")
                print(f"        texture: {texture[:60]}...")
else:
    print("\nNo se encontraron bloques con problemas de MaterialInstances en el BP")
    print("Los errores pueden estar en el RP o en la estructura de los bloques")
