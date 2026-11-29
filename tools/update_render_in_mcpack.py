#!/usr/bin/env python3
"""
Actualiza solo el render controller en los mcpacks existentes sin regenerar todo el addon.
Mucho más rápido que recrear todo.
"""
import zipfile
import json
from pathlib import Path

base_dir = Path(r"C:\Users\PC\Documents\Proyecto predeterminado\BabelCraft\out\cobbleverse_converted")
rp_mcpack = base_dir / "cobbleverse_RP.mcpack"

# Nuevo contenido del render controller (formato correcto)
new_rc = {
    "format_version": "1.10.0",
    "render_controllers": {
        "controller.render.cobblemon.default": {
            "geometry": "Geometry.default",
            "materials": [{"*": "Material.default"}],
            "textures": ["Texture.default"]
        }
    }
}

print(f"Actualizando render controller en {rp_mcpack.name}...")

# Leer todos los archivos del mcpack actual
with zipfile.ZipFile(rp_mcpack, 'r') as zf_in:
    files = {}
    for item in zf_in.infolist():
        files[item.filename] = zf_in.read(item.filename)

# Actualizar el archivo de render controllers
rc_path = "render_controllers/cobblemon_entity.render_controllers.json"
files[rc_path] = json.dumps(new_rc, indent=2).encode('utf-8')

# Crear un nuevo mcpack con los archivos actualizados
temp_mcpack = base_dir / "cobbleverse_RP_new.mcpack"
with zipfile.ZipFile(temp_mcpack, 'w', zipfile.ZIP_DEFLATED) as zf_out:
    for filename, data in files.items():
        zf_out.writestr(filename, data)

# Reemplazar el mcpack original
rp_mcpack.unlink()
temp_mcpack.rename(rp_mcpack)

print(f"[OK] {rp_mcpack.name} actualizado")

# Verificar
with zipfile.ZipFile(rp_mcpack, 'r') as zf:
    rc_data = json.loads(zf.read(rc_path))
    print(f"[OK] Render controller verificado:")
    print(json.dumps(rc_data, indent=2))
