"""Exportador estático de geometrías Bedrock a Wavefront OBJ.

Genera un .obj (y .mtl opcional) con mallas basadas en cubos de Bedrock.
Útil para inspección/edición en Blender y Godot.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .bedrock_geo import iter_geometries, texture_size


def _rotate_point(p: Tuple[float, float, float], rot_deg: Tuple[float, float, float], pivot: Tuple[float, float, float]):
    # Bedrock rotations are in degrees, typically XYZ order is not strictly specified;
    # we apply X, Y, Z around pivot which works reasonably for many cases.
    x, y, z = p
    px, py, pz = pivot
    x -= px; y -= py; z -= pz
    rx, ry, rz = [math.radians(r or 0.0) for r in rot_deg]
    # X
    if rx:
        cy, sy = math.cos(rx), math.sin(rx)
        y, z = y * cy - z * sy, y * sy + z * cy
    # Y
    if ry:
        cx, sx = math.cos(ry), math.sin(ry)
        x, z = x * cx + z * sx, -x * sx + z * cx
    # Z
    if rz:
        cz, sz = math.cos(rz), math.sin(rz)
        x, y = x * cz - y * sz, x * sz + y * cz
    return (x + px, y + py, z + pz)


def _cube_faces_uv(cube: Dict[str, Any], tw: int, th: int):
    # Simplified box UV handling:
    # - if uv is [u,v], we generate generic per-face UVs in that region is not fully known;
    #   but Bedrock per-face UV layout is complex. For static viewing, we map each face to
    #   a reasonable rectangle derived from cube dimensions.
    origin = cube.get("origin") or [0, 0, 0]
    size = cube.get("size") or [0, 0, 0]
    ox, oy, oz = [float(v) for v in origin]
    sx, sy, sz = [float(v) for v in size]
    uv = cube.get("uv")
    # base pixel coords
    if isinstance(uv, list) and len(uv) == 2:
        u0, v0 = float(uv[0]), float(uv[1])
    elif isinstance(uv, dict):
        # per-face UVs exist; fallback to 0,0 base for simplicity
        u0, v0 = 0.0, 0.0
    else:
        u0, v0 = 0.0, 0.0

    def norm(u, v):
        return (u / tw, 1.0 - (v / th))

    # Box net approximation (not exact Bedrock unwrap, but stable for preview)
    # Faces: +X,-X,+Y,-Y,+Z,-Z
    # We'll generate quads with simple UV rectangles.
    # Using sizes in pixels notionally for offsets; if inaccurate, still previewable.
    faces = []
    # Define 6 faces vertices in local cube space
    x0, y0, z0 = ox, oy, oz
    x1, y1, z1 = ox + sx, oy + sy, oz + sz
    # Each face: (verts, uv_rect)
    # right (+X): x1
    faces.append((( (x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1) ), (u0, v0, u0+sz, v0+sy)))
    # left (-X): x0
    faces.append((( (x0,y0,z1),(x0,y1,z1),(x0,y1,z0),(x0,y0,z0) ), (u0+sz+sx, v0, u0+sz+sx+sz, v0+sy)))
    # top (+Y): y1
    faces.append((( (x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0) ), (u0+sz, v0, u0+sz+sx, v0+sz)))
    # bottom (-Y): y0
    faces.append((( (x0,y0,z1),(x0,y0,z0),(x1,y0,z0),(x1,y0,z1) ), (u0+sz+sx, v0, u0+sz+sx+sx, v0+sz)))
    # front (+Z): z1
    faces.append((( (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1) ), (u0+sz, v0+sz, u0+sz+sx, v0+sz+sy)))
    # back (-Z): z0
    faces.append((( (x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0) ), (u0+sz+sx+sz, v0+sz, u0+sz+sx+sz+sx, v0+sz+sy)))
    # If per-face uv dict provided, use it when possible
    if isinstance(uv, dict):
        # Try to honor per-face uv/uv_size roughly
        mapping = {"east":0,"west":1,"up":2,"down":3,"south":4,"north":5}
        for fname, idx in mapping.items():
            f = uv.get(fname)
            if isinstance(f, dict) and isinstance(f.get("uv"), list):
                fu, fv = float(f["uv"][0]), float(f["uv"][1])
                sz_uv = f.get("uv_size") or [sx, sy]
                su = float(sz_uv[0]) if len(sz_uv) > 0 else sx
                sv = float(sz_uv[1]) if len(sz_uv) > 1 else sy
                verts, _ = faces[idx]
                faces[idx] = (verts, (fu, fv, fu+su, fv+sv))
    # Normalize UVs
    out = []
    for verts, (ua, va, ub, vb) in faces:
        uvs = [norm(ua, vb), norm(ub, vb), norm(ub, va), norm(ua, va)]
        out.append((verts, uvs))
    return out


def export_geo_to_obj(geo_doc: Dict[str, Any], out_path: str | Path, texture_name: str | None = None) -> List[str]:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    mtl_path = out_path.with_suffix(".mtl")
    written = []
    for geo in iter_geometries(geo_doc):
        desc = geo.get("description") or {}
        ident = (desc.get("identifier") or "geometry.unknown").replace(":", "_")
        tw, th = texture_size(geo)
        obj_file = out_path if out_path.suffix.lower() == ".obj" else out_path / f"{ident}.obj"
        obj_file.parent.mkdir(parents=True, exist_ok=True)
        cur_mtl = obj_file.with_suffix(".mtl")
        vertices = []
        texcoords = []
        normals = []
        faces_lines = []
        # accumulate
        for bone in geo.get("bones") or []:
            if not isinstance(bone, dict):
                continue
            bname = bone.get("name") or "bone"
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
                for verts, uvs in _cube_faces_uv(c, tw, th):
                    idxs = []
                    for (vx,vy,vz), (tu,tv) in zip(verts, uvs):
                        rx,ry,rz = _rotate_point((vx,vy,vz), crot, cpivot)
                        # Bedrock coords: Y up, but units are pixels/16 in-game; keep as-is
                        vertices.append((rx/16.0, ry/16.0, rz/16.0))
                        texcoords.append((tu,tv))
                        vi = len(vertices); ti = len(texcoords)
                        idxs.append((vi, ti))
                    # two triangles
                    faces_lines.append((bname, idxs[0], idxs[1], idxs[2]))
                    faces_lines.append((bname, idxs[0], idxs[2], idxs[3]))

        with obj_file.open("w", encoding="utf-8", newline="\n") as f:
            f.write(f"mtllib {cur_mtl.name}\n")
            f.write(f"o {ident}\n")
            f.write("usemtl material0\n")
            for x,y,z in vertices:
                f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
            for u,v in texcoords:
                f.write(f"vt {u:.6f} {v:.6f}\n")
            for _, a,b,c in faces_lines:
                f.write(f"f {a[0]}/{a[1]} {b[0]}/{b[1]} {c[0]}/{c[1]}\n")
        with cur_mtl.open("w", encoding="utf-8", newline="\n") as f:
            f.write("newmtl material0\n")
            f.write("Ka 1.000 1.000 1.000\nKd 1.000 1.000 1.000\nKs 0.000 0.000 0.000\nd 1.0\nillum 1\n")
            if texture_name:
                f.write(f"map_Kd {texture_name}\n")
        written.extend([str(obj_file), str(cur_mtl)])
        if out_path.suffix.lower() == ".obj":
            break
    return written
