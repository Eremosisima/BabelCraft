"""Exportador estático de geometrías Bedrock a glTF 2.0 (.glb/.gltf).

Implementación mínima (stdlib): mallas trianguladas desde cubos Bedrock,
UVs normalizadas y jerarquía básica de huesos como nodos. Sin animaciones/skinning.
Compatible para visualización/edición en Blender y Godot.
"""

from __future__ import annotations

import base64
import json
import math
import struct
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .bedrock_geo import iter_geometries, texture_size


def _rotate_point(p, rot_deg, pivot):
    x, y, z = p
    px, py, pz = pivot
    x -= px; y -= py; z -= pz
    rx, ry, rz = [math.radians(r or 0.0) for r in rot_deg]
    if rx:
        cy, sy = math.cos(rx), math.sin(rx)
        y, z = y * cy - z * sy, y * sy + z * cy
    if ry:
        cx, sx = math.cos(ry), math.sin(ry)
        x, z = x * cx + z * sx, -x * sx + z * cx
    if rz:
        cz, sz = math.cos(rz), math.sin(rz)
        x, y = x * cz - y * sz, x * sz + y * cz
    return (x + px, y + py, z + pz)


def _cube_faces(cube, tw, th):
    origin = [float(v) for v in (cube.get("origin") or [0,0,0])]
    size = [float(v) for v in (cube.get("size") or [0,0,0])]
    ox, oy, oz = origin
    sx, sy, sz = size
    x0,y0,z0 = ox,oy,oz
    x1,y1,z1 = ox+sx, oy+sy, oz+sz
    uv = cube.get("uv")
    def norm(u,v):
        return (u/tw, 1.0 - (v/th))
    if isinstance(uv, list) and len(uv)==2:
        u0,v0 = float(uv[0]), float(uv[1])
    else:
        u0,v0 = 0.0,0.0
    faces = [
        (( (x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1) ), (u0, v0, u0+sz, v0+sy)), # +X
        (( (x0,y0,z1),(x0,y1,z1),(x0,y1,z0),(x0,y0,z0) ), (u0+sz+sx, v0, u0+sz+sx+sz, v0+sy)), # -X
        (( (x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0) ), (u0+sz, v0, u0+sz+sx, v0+sz)), # +Y
        (( (x0,y0,z1),(x0,y0,z0),(x1,y0,z0),(x1,y0,z1) ), (u0+sz+sx, v0, u0+sz+sx+sx, v0+sz)), # -Y
        (( (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1) ), (u0+sz, v0+sz, u0+sz+sx, v0+sz+sy)), # +Z
        (( (x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0) ), (u0+sz+sx+sz, v0+sz, u0+sz+sx+sz+sx, v0+sz+sy)), # -Z
    ]
    if isinstance(uv, dict):
        mapping = {"east":0,"west":1,"up":2,"down":3,"south":4,"north":5}
        for fname, idx in mapping.items():
            f = uv.get(fname)
            if isinstance(f, dict) and isinstance(f.get("uv"), list):
                fu,fv = float(f["uv"][0]), float(f["uv"][1])
                sz_uv = f.get("uv_size") or [sx,sy]
                su = float(sz_uv[0]) if len(sz_uv)>0 else sx
                sv = float(sz_uv[1]) if len(sz_uv)>1 else sy
                verts,_ = faces[idx]
                faces[idx] = (verts, (fu,fv,fu+su,fv+sv))
    out=[]
    for verts,(ua,va,ub,vb) in faces:
        uvs=[norm(ua,vb),norm(ub,vb),norm(ub,va),norm(ua,va)]
        out.append((verts,uvs))
    return out


def _pad4(b: bytes) -> bytes:
    while len(b) % 4:
        b += b"\x00"
    return b


def export_geo_to_gltf(geo_doc: Dict[str, Any], out_path: str | Path, fmt: str = "glb", image_uri: str | None = None) -> List[str]:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    written = []
    for geo in iter_geometries(geo_doc):
        desc = geo.get("description") or {}
        ident = (desc.get("identifier") or "geometry.unknown").replace(":", "_")
        tw, th = texture_size(geo)
        positions: List[Tuple[float,float,float]] = []
        uvs: List[Tuple[float,float]] = []
        indices: List[int] = []

        # Single mesh combining all cubes (static). Keep simple for interop.
        for bone in geo.get("bones") or []:
            if not isinstance(bone, dict):
                continue
            pivot = tuple(float(v) for v in (bone.get("pivot") or [0,0,0]))
            brot = tuple(float(v) for v in (bone.get("rotation") or [0,0,0]))
            for cube in bone.get("cubes") or []:
                if not isinstance(cube, dict):
                    continue
                crot = tuple(float(v) for v in (cube.get("rotation") or brot))
                cpivot = tuple(float(v) for v in (cube.get("pivot") or pivot))
                inflate = float(cube.get("inflate") or 0.0)
                c = dict(cube)
                if inflate:
                    o = c.get("origin") or [0,0,0]; s = c.get("size") or [0,0,0]
                    c["origin"] = [o[0]-inflate, o[1]-inflate, o[2]-inflate]
                    c["size"] = [s[0]+2*inflate, s[1]+2*inflate, s[2]+2*inflate]
                for verts, face_uvs in _cube_faces(c, tw, th):
                    base = len(positions)
                    for (vx,vy,vz), (tu,tv) in zip(verts, face_uvs):
                        rx,ry,rz = _rotate_point((vx,vy,vz), crot, cpivot)
                        positions.append((rx/16.0, ry/16.0, rz/16.0))
                        uvs.append((tu,tv))
                    indices.extend([base, base+1, base+2, base, base+2, base+3])

        if not positions:
            # still export an empty node? skip
            continue

        pos_min = [min(p[i] for p in positions) for i in range(3)]
        pos_max = [max(p[i] for p in positions) for i in range(3)]

        # Build binary buffer: positions (float32*3), uvs (float32*2), indices (uint32)
        pos_bytes = b"".join(struct.pack('<fff', *p) for p in positions)
        uv_bytes = b"".join(struct.pack('<ff', *t) for t in uvs)
        idx_bytes = b"".join(struct.pack('<I', i) for i in indices)
        # align
        buf = bytearray()
        def append_chunk(data: bytes):
            off = len(buf)
            buf.extend(_pad4(data))
            return off, len(data)
        pos_off, pos_len = append_chunk(pos_bytes)
        # pad uv start to 4
        while len(buf) % 4: buf.append(0)
        uv_off, uv_len = append_chunk(uv_bytes)
        while len(buf) % 4: buf.append(0)
        idx_off, idx_len = append_chunk(idx_bytes)
        bin_bytes = bytes(buf)

        gltf = {
            "asset": {"version": "2.0", "generator": "BabelCraft"},
            "buffers": [{"byteLength": len(bin_bytes)}],
            "bufferViews": [
                {"buffer": 0, "byteOffset": pos_off, "byteLength": pos_len, "target": 34962},
                {"buffer": 0, "byteOffset": uv_off, "byteLength": uv_len, "target": 34962},
                {"buffer": 0, "byteOffset": idx_off, "byteLength": idx_len, "target": 34963},
            ],
            "accessors": [
                {"bufferView": 0, "componentType": 5126, "count": len(positions), "type": "VEC3", "min": pos_min, "max": pos_max},
                {"bufferView": 1, "componentType": 5126, "count": len(uvs), "type": "VEC2"},
                {"bufferView": 2, "componentType": 5125, "count": len(indices), "type": "SCALAR"},
            ],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "indices": 2, "material": 0}]}],
            "nodes": [{"name": ident, "mesh": 0}],
            "scenes": [{"nodes": [0]}],
            "scene": 0,
            "materials": [{"name": "material0", "pbrMetallicRoughness": {"baseColorFactor": [1,1,1,1], "metallicFactor": 0.0, "roughnessFactor": 1.0}, "alphaMode": "MASK", "doubleSided": True}],
        }
        if image_uri:
            gltf["images"] = [{"uri": image_uri}]
            gltf["textures"] = [{"source": 0}]
            gltf["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"] = {"index": 0}

        if fmt.lower() == "glb":
            out_file = out_path if out_path.suffix.lower() == ".glb" else out_path / f"{ident}.glb"
            out_file.parent.mkdir(parents=True, exist_ok=True)
            json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
            while len(json_bytes) % 4:
                json_bytes += b" "
            while len(bin_bytes) % 4:
                bin_bytes += b"\x00"
            total = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
            with out_file.open("wb") as f:
                f.write(struct.pack('<I', 0x46546C67)) # glTF
                f.write(struct.pack('<I', 2))
                f.write(struct.pack('<I', total))
                f.write(struct.pack('<I', len(json_bytes)))
                f.write(struct.pack('<I', 0x4E4F534A)) # JSON
                f.write(json_bytes)
                f.write(struct.pack('<I', len(bin_bytes)))
                f.write(struct.pack('<I', 0x004E4942)) # BIN
                f.write(bin_bytes)
            written.append(str(out_file))
        else:
            out_file = out_path if out_path.suffix.lower() == ".gltf" else out_path / f"{ident}.gltf"
            out_file.parent.mkdir(parents=True, exist_ok=True)
            bin_name = out_file.with_suffix('.bin').name
            gltf["buffers"][0]["uri"] = bin_name
            with (out_file.parent / bin_name).open('wb') as f:
                f.write(bin_bytes)
            with out_file.open('w', encoding='utf-8', newline='\n') as f:
                json.dump(gltf, f, separators=(',', ':'))
            written.extend([str(out_file), str(out_file.with_suffix('.bin'))])
        if out_path.suffix.lower() in ('.glb', '.gltf', '.obj'):
            break
    return written
