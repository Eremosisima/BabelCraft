#!/usr/bin/env python3
import zipfile
import os
from pathlib import Path

def create_mcaddon():
    base_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted")
    output_file = base_dir / "cobbleverse.mcaddon"
    
    # Eliminar si existe
    if output_file.exists():
        output_file.unlink()
        print(f"Eliminando archivo existente: {output_file}")
    
    # Crear nuevo archivo mcaddon
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Agregar BP_cobbleverse
        bp_dir = base_dir / "BP_cobbleverse"
        for root, dirs, files in os.walk(bp_dir):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(base_dir)
                zipf.write(file_path, arcname)
        
        # Agregar RP_cobbleverse
        rp_dir = base_dir / "RP_cobbleverse"
        for root, dirs, files in os.walk(rp_dir):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(base_dir)
                zipf.write(file_path, arcname)
    
    size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"[OK] mcaddon creado: {output_file}")
    print(f"  Tamano: {size_mb:.2f} MB")
    
    # Verificar integridad
    with zipfile.ZipFile(output_file, 'r') as zipf:
        bad_file = zipf.testzip()
        if bad_file:
            print(f"[ERROR] archivo corrupto en {bad_file}")
        else:
            print(f"[OK] Integridad verificada: {len(zipf.namelist())} archivos")

if __name__ == "__main__":
    create_mcaddon()
