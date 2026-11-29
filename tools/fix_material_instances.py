#!/usr/bin/env python3
"""
Corrige los 33 bloques que tienen mezcla de render_methods en material_instances.
Bedrock requiere que TODOS los materiales de un bloque usen el mismo render_method.
Si alguno necesita transparencia, todos deben usar alpha_test.
"""
import json
from pathlib import Path

bp_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted\BP_cobbleverse\blocks")

print("Corrigiendo bloques con material_instances mezclados...\n")

corregidos = 0

for block_file in bp_dir.glob("*.json"):
    try:
        with open(block_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        block_def = data.get('minecraft:block', {})
        components = block_def.get('components', {})
        material_instances = components.get('minecraft:material_instances', {})
        
        if material_instances:
            # Analizar render_methods de este bloque
            render_methods = set()
            for material_name, material_data in material_instances.items():
                if isinstance(material_data, dict):
                    render_method = material_data.get('render_method', 'opaque')
                    render_methods.add(render_method)
            
            # Si hay más de un render_method, corregir
            if len(render_methods) > 1:
                # Si alguno usa alpha_test, todos deben usar alpha_test
                if 'alpha_test' in render_methods:
                    target_method = 'alpha_test'
                else:
                    target_method = 'opaque'
                
                # Actualizar todos los materiales
                for material_name, material_data in material_instances.items():
                    if isinstance(material_data, dict):
                        if 'render_method' in material_data:
                            material_data['render_method'] = target_method
                        else:
                            material_data['render_method'] = target_method
                
                # Guardar el archivo corregido
                with open(block_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                
                corregidos += 1
                print(f"[OK] Corregido: {block_file.name} -> {target_method}")
    
    except Exception as e:
        print(f"[ERROR] Error procesando {block_file.name}: {e}")

print(f"\n=== RESUMEN ===")
print(f"Total de bloques corregidos: {corregidos}")
print(f"\nAhora regenera el addon con:")
print(f"  py tools/create_mcaddon.py")
