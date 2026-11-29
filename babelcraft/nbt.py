"""Lector/escritor NBT mínimo (Named Binary Tag) para Bedrock/Java tooling.

Implementación stdlib, enfocada en necesidades de BabelCraft:
- lectura/escritura de tags compuestos usados en estructuras
- soporte de tipos básicos (byte/short/int/long/float/double/string/list/compound/byte_array/int_array/long_array)

Nota: implementación inicial para groundwork de conversión de estructuras
(.nbt Java -> .mcstructure Bedrock). Puede ampliarse según casos reales.
"""

from __future__ import annotations

import gzip
import io
import struct
from dataclasses import dataclass
from typing import Any, Tuple

TAG_END = 0
TAG_BYTE = 1
TAG_SHORT = 2
TAG_INT = 3
TAG_LONG = 4
TAG_FLOAT = 5
TAG_DOUBLE = 6
TAG_BYTE_ARRAY = 7
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10
TAG_INT_ARRAY = 11
TAG_LONG_ARRAY = 12


@dataclass
class NBT:
    name: str
    value: Any


def _read_exact(f: io.BufferedIOBase, n: int) -> bytes:
    b = f.read(n)
    if len(b) != n:
        raise EOFError("NBT truncado")
    return b


def _read_string(f: io.BufferedIOBase) -> str:
    ln = struct.unpack(">H", _read_exact(f, 2))[0]
    return _read_exact(f, ln).decode("utf-8", errors="replace")


def _read_payload(f: io.BufferedIOBase, tag_type: int):
    if tag_type == TAG_BYTE:
        return struct.unpack(">b", _read_exact(f, 1))[0]
    if tag_type == TAG_SHORT:
        return struct.unpack(">h", _read_exact(f, 2))[0]
    if tag_type == TAG_INT:
        return struct.unpack(">i", _read_exact(f, 4))[0]
    if tag_type == TAG_LONG:
        return struct.unpack(">q", _read_exact(f, 8))[0]
    if tag_type == TAG_FLOAT:
        return struct.unpack(">f", _read_exact(f, 4))[0]
    if tag_type == TAG_DOUBLE:
        return struct.unpack(">d", _read_exact(f, 8))[0]
    if tag_type == TAG_BYTE_ARRAY:
        ln = struct.unpack(">i", _read_exact(f, 4))[0]
        return list(struct.unpack(">" + "b" * ln, _read_exact(f, ln))) if ln else []
    if tag_type == TAG_STRING:
        return _read_string(f)
    if tag_type == TAG_LIST:
        inner = struct.unpack(">b", _read_exact(f, 1))[0]
        ln = struct.unpack(">i", _read_exact(f, 4))[0]
        return [ _read_payload(f, inner) for _ in range(ln) ]
    if tag_type == TAG_COMPOUND:
        out = {}
        while True:
            t = struct.unpack(">b", _read_exact(f, 1))[0]
            if t == TAG_END:
                break
            name = _read_string(f)
            out[name] = _read_payload(f, t)
        return out
    if tag_type == TAG_INT_ARRAY:
        ln = struct.unpack(">i", _read_exact(f, 4))[0]
        return list(struct.unpack(">" + "i" * ln, _read_exact(f, 4 * ln))) if ln else []
    if tag_type == TAG_LONG_ARRAY:
        ln = struct.unpack(">i", _read_exact(f, 4))[0]
        return list(struct.unpack(">" + "q" * ln, _read_exact(f, 8 * ln))) if ln else []
    raise ValueError(f"Tipo NBT no soportado: {tag_type}")


def load(data: bytes, compressed: bool | None = None) -> NBT:
    """Carga NBT desde bytes. Si compressed es None, detecta gzip."""
    raw = data
    if compressed is None:
        compressed = len(data) >= 2 and data[:2] == b"\x1f\x8b"
    if compressed:
        raw = gzip.decompress(data)
    f = io.BytesIO(raw)
    tag_type = struct.unpack(">b", _read_exact(f, 1))[0]
    if tag_type == TAG_END:
        return NBT("", {})
    name = _read_string(f)
    value = _read_payload(f, tag_type)
    return NBT(name=name, value=value)


def _write_string(f: io.BufferedIOBase, s: str) -> None:
    b = s.encode("utf-8")
    f.write(struct.pack(">H", len(b)))
    f.write(b)


@dataclass
class Byte:
    value: int

@dataclass
class Short:
    value: int

@dataclass
class Int:
    value: int

@dataclass
class Long:
    value: int

@dataclass
class Float:
    value: float

@dataclass
class IntArray:
    values: list[int]

@dataclass
class LongArray:
    values: list[int]


def _unwrap(value: Any):
    if isinstance(value, (Byte, Short, Int, Long, Float)):
        return value.value
    if isinstance(value, (IntArray, LongArray)):
        return list(value.values)
    return value


def _infer_tag_type(value: Any) -> int:
    if isinstance(value, bool):
        return TAG_BYTE
    if isinstance(value, Byte):
        return TAG_BYTE
    if isinstance(value, Short):
        return TAG_SHORT
    if isinstance(value, Int):
        return TAG_INT
    if isinstance(value, Long):
        return TAG_LONG
    if isinstance(value, Float):
        return TAG_FLOAT
    if isinstance(value, IntArray):
        return TAG_INT_ARRAY
    if isinstance(value, LongArray):
        return TAG_LONG_ARRAY
    if isinstance(value, int):
        # Bedrock suele esperar ints de 32-bit para muchos campos; preferir INT.
        if -2147483648 <= value <= 2147483647:
            return TAG_INT
        return TAG_LONG
    if isinstance(value, float):
        return TAG_DOUBLE
    if isinstance(value, str):
        return TAG_STRING
    if isinstance(value, list):
        return TAG_LIST
    if isinstance(value, dict):
        return TAG_COMPOUND
    if isinstance(value, (bytes, bytearray)):
        return TAG_BYTE_ARRAY
    raise TypeError(f"No se puede inferir tipo NBT para {type(value)!r}")


def _write_payload(f: io.BufferedIOBase, tag_type: int, value: Any) -> None:
    value = _unwrap(value)
    if tag_type == TAG_BYTE:
        f.write(struct.pack(">b", int(bool(value)) if isinstance(value, bool) else int(value)))
    elif tag_type == TAG_SHORT:
        f.write(struct.pack(">h", int(value)))
    elif tag_type == TAG_INT:
        f.write(struct.pack(">i", int(value)))
    elif tag_type == TAG_LONG:
        f.write(struct.pack(">q", int(value)))
    elif tag_type == TAG_FLOAT:
        f.write(struct.pack(">f", float(value)))
    elif tag_type == TAG_DOUBLE:
        f.write(struct.pack(">d", float(value)))
    elif tag_type == TAG_BYTE_ARRAY:
        arr = list(value)
        f.write(struct.pack(">i", len(arr)))
        if arr:
            f.write(struct.pack(">" + "b" * len(arr), *[int(x) for x in arr]))
    elif tag_type == TAG_STRING:
        _write_string(f, str(value))
    elif tag_type == TAG_LIST:
        items = list(value)
        if not items:
            inner = TAG_END
        else:
            # Heurística: listas homogéneas de enteros -> TAG_INT para compatibilidad Bedrock
            if all(isinstance(x, (int, bool, Byte, Short, Int, Long)) and not isinstance(x, (IntArray, LongArray, Float)) for x in items):
                inner = TAG_INT
            else:
                inner = _infer_tag_type(items[0])
        f.write(struct.pack(">b", inner))
        f.write(struct.pack(">i", len(items)))
        for it in items:
            itv = _unwrap(it)
            _write_payload(f, inner, itv)
    elif tag_type == TAG_COMPOUND:
        for k, v in dict(value).items():
            t = _infer_tag_type(v)
            f.write(struct.pack(">b", t))
            _write_string(f, str(k))
            _write_payload(f, t, v)
        f.write(struct.pack(">b", TAG_END))
    elif tag_type == TAG_INT_ARRAY:
        arr = list(value)
        f.write(struct.pack(">i", len(arr)))
        if arr:
            f.write(struct.pack(">" + "i" * len(arr), *[int(x) for x in arr]))
    elif tag_type == TAG_LONG_ARRAY:
        arr = list(value)
        f.write(struct.pack(">i", len(arr)))
        if arr:
            f.write(struct.pack(">" + "q" * len(arr), *[int(x) for x in arr]))
    else:
        raise ValueError(f"Tipo NBT no soportado al escribir: {tag_type}")


def dump(nbt: NBT, compressed: bool = False) -> bytes:
    f = io.BytesIO()
    t = TAG_COMPOUND if isinstance(nbt.value, dict) else _infer_tag_type(nbt.value)
    f.write(struct.pack(">b", t))
    _write_string(f, nbt.name or "")
    _write_payload(f, t, nbt.value)
    data = f.getvalue()
    return gzip.compress(data) if compressed else data
