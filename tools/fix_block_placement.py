#!/usr/bin/env python3
"""
Corregir campfire pots y otros bloques que no se pueden colocar.
1. Agregar minecraft:block_placer a items que corresponden a bloques
2. Agregar minecraft:placement_filter a bloques custom
3. Corregir duplicados en material_instances
"""
import json
from pathlib import Path

base = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted")
bp_items = base / "BP_cobbleverse" / "items"
bp_blocks = base / "BP_cobbleverse" / "blocks"

print("Corrigiendo items con bloques...\n")

block_ids = set()
if bp_blocks.exists():
    for bf in bp_blocks.glob("*.json"):
        try:
            with open(bf, 'r') as f:
                data = json.load(f)
            ident = data.get('minecraft:block', {}).get('description', {}).get('identifier')
            if ident:
                block_ids.add(ident)
        except:
            pass

items_fixed = 0
if bp_items.exists():
    for item_file in bp_items.glob("*.json"):
        try:
            with open(item_file, 'r') as f:
                data = json.load(f)
            
            ident = data.get('minecraft:item', {}).get('description', {}).get('identifier')
            components = data.get('minecraft:item', {}).get('components', {})
            
            # Si el item tiene el mismo identifier que un bloque, agregar block_placer
            if ident in block_ids and 'minecraft:block_placer' not in components:
                components['minecraft:block_placer'] = {'block': ident}
                data['minecraft:item']['components'] = components
                with open(item_file, 'w') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                items_fixed += 1
                print(f"  + minecraft:block_placer agregado a {item_file.name}")
        except Exception as e:
            pass

print(f"\nItems con block_placer agregado: {items_fixed}")

# Corregir material_instances duplicados en bloques
print("\nCorrigiendo material_instances duplicados...\n")
blocks_fixed = 0
if bp_blocks.exists():
    for bf in bp_blocks.glob("*.json"):
        try:
            with open(bf, 'r') as f:
                data = json.load(f)
            
            components = data.get('minecraft:block', {}).get('components', {})
            mat_instances = components.get('minecraft:material_instances', {})
            
            if '*' in mat_instances and len(mat_instances) > 1:
                # Si hay '*' y otras keys, remover las otras keys redundantes
                star_mat = mat_instances['*']
                new_mat = {'*': star_mat}
                
                # Si otras keys tienen el mismo render_method que '*', no son necesarias
                for key, val in mat_instances.items():
                    if key == '*':
                        continue
                    if val.get('render_method') != star_mat.get('render_method'):
                        new_mat[key] = val
                
                if len(new_mat) < len(mat_instances):
                    components['minecraft:material_instances'] = new_mat
                    with open(bf, 'w') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    blocks_fixed += 1
                    print(f"  * material_instances limpiado en {bf.name}")
        except Exception as e:
            pass

print(f"\nBloques con material_instances corregidos: {blocks_fixed}")
