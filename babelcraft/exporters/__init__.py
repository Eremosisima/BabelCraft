"""Exportadores para interoperabilidad con herramientas externas (Blender/Godot).

Actualmente soporta exportación estática de geometrías Bedrock (.geo.json)
a formatos comunes:
- glTF 2.0 (.glb / .gltf)
- Wavefront OBJ (+ .mtl)

Nota: exportación estática (geometría/material/UV). No incluye animaciones,
skinning ni scripts Molang.
"""

from .bedrock_geo import load_geo_file, iter_geometries
from .gltf_export import export_geo_to_gltf
from .obj_export import export_geo_to_obj

__all__ = [
    "load_geo_file",
    "iter_geometries",
    "export_geo_to_gltf",
    "export_geo_to_obj",
]
