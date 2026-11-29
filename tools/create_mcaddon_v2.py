#!/usr/bin/env python3
"""
Crea archivos .mcpack separados para BP y RP, luego los empaqueta en un .mcaddon.
Esto es mas rapido y menos propenso a errores que comprimir todo directamente.
"""
import zipfile
import os
import sys
from pathlib import Path

# Configurar salida UTF-8
sys.stdout.reconfigure(encoding='utf-8')

def create_mcpack(pack_name, pack_dir, output_dir):
    """Crea un archivo .mcpack desde un directorio."""
    output_file = output_dir / f"{pack_name}.mcpack"
    
    if output_file.exists():
        output_file.unlink()
        print(f"Eliminando existente: {output_file}")
    
    print(f"Creando {pack_name}.mcpack...")
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(pack_dir):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(pack_dir)
                zipf.write(file_path, arcname)
    
    size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"[OK] {pack_name}.mcpack creado ({size_mb:.2f} MB)")
    
    # Verificar integridad
    with zipfile.ZipFile(output_file, 'r') as zipf:
        bad = zipf.testzip()
        if bad:
            print(f"[ERROR] archivo corrupto en {bad}")
            return False
        else:
            print(f"[OK] Integridad verificada: {len(zipf.namelist())} archivos")
    
    return True

def create_mcaddon(mcpack_files, output_file):
    """Crea un .mcaddon a partir de archivos .mcpack."""
    if output_file.exists():
        output_file.unlink()
        print(f"Eliminando existente: {output_file}")
    
    print(f"Creando {output_file.name}...")
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for mcpack in mcpack_files:
            # Agregar el archivo .mcpack al .mcaddon
            zipf.write(mcpack, mcpack.name)
    
    size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"[OK] {output_file.name} creado ({size_mb:.2f} MB)")
    
    # Verificar integridad
    with zipfile.ZipFile(output_file, 'r') as zipf:
        bad = zipf.testzip()
        if bad:
            print(f"[ERROR] archivo corrupto en {bad}")
            return False
        else:
            print(f"[OK] Integridad verificada: {len(zipf.namelist())} archivos")
    
    return True

def main():
    base_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted")
    
    # Crear .mcpack para BP
    bp_dir = base_dir / "BP_cobbleverse"
    bp_pack = create_mcpack("cobbleverse_BP", bp_dir, base_dir)
    if not bp_pack:
        return
    
    # Crear .mcpack para RP
    rp_dir = base_dir / "RP_cobbleverse"
    rp_pack = create_mcpack("cobbleverse_RP", rp_dir, base_dir)
    if not rp_pack:
        return
    
    # Crear .mcaddon con ambos .mcpack
    mcpack_files = [base_dir / "cobbleverse_BP.mcpack", base_dir / "cobbleverse_RP.mcpack"]
    mcaddon_file = base_dir / "cobbleverse.mcaddon"
    
    if create_mcaddon(mcpack_files, mcaddon_file):
        print(f"\n[TODOS LOS ARCHIVOS CREADOS EXITOSAMENTE]")
        print(f"\nPuedes instalar cobbleverse.mcaddon en Minecraft Bedrock")
    else:
        print(f"\n[ERROR AL CREAR .mcaddon]")

if __name__ == "__main__":
    main()
