"""Reassemble verified blocks to ordinary data files for memory mapping."""

import hashlib
import json
from pathlib import Path
import tempfile
import zlib

import numpy as np

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
LIMIT = 40 * 1024 * 1024
FILES = [
    "camera.npz",
    "city.npz",
    "firmament.rgba",
    "inlay.rgba",
    "dance60.npz",
    "chest.npy",
    "chest-damped.npy",
    "chain.npy",
    "fibres-map.npz",
    "fibres.npy",
    "fibre-fit.npy",
    "fibre-row.npy",
    "sewn.npy",
]
FILES += [
    f"woven-{name}.{ext}"
    for name in ("outer-gown", "petals-capeL", "petals-capeR", "sleeves-silkL", "sleeves-silkR")
    for ext in ("npz", "npy")
]


def block_path(root, filename, index):
    return root / f"{filename}.{index:03d}.zlib"


def restore(buf, word, span, lanes):
    if not span:
        return buf
    n = len(buf) // span * span
    planes = np.frombuffer(buf[:n], "u1").reshape(lanes, -1)
    a = planes.T.copy().view("<u%d" % word).reshape(-1, span // word)
    np.add.accumulate(a, axis=0, dtype=a.dtype, out=a)
    return a.tobytes() + buf[n:]


def checked_block(name, index, expected):
    path = block_path(DATA, name, index)
    if not path.is_file() or path.stat().st_size > LIMIT + 1024**2:
        raise ValueError(f"Missing or invalid asset {path}. Restore it from Git.")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Damaged asset {path}. Restore it from Git.")
    return data


def unpack(name, item, out):
    sha = hashlib.sha256()
    tmp = tempfile.NamedTemporaryFile(dir=out.parent, delete=False, suffix=".part")
    try:
        with tmp:
            for i, (length, digest) in enumerate(item["blocks"]):
                if not 0 < length <= LIMIT:
                    raise ValueError(f"Invalid block length in {name}")
                data = checked_block(name, i, digest)
                dec = zlib.decompressobj()
                payload = dec.decompress(data, length + 1)
                if len(payload) != length or not dec.eof or dec.unused_data:
                    raise ValueError(f"Invalid compressed data in {name}, block {i}")
                raw = restore(payload, item["word"], item["span"], item["lanes"])
                sha.update(raw)
                tmp.write(raw)
            if tmp.tell() != item["size"] or sha.hexdigest() != item["sha256"]:
                raise ValueError(f"Asset verification failed for {name}")
        Path(tmp.name).replace(out)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def prepare(root, verify=False):
    manifest = (DATA / "manifest.json").read_bytes()
    doc = json.loads(manifest)
    if doc["version"] != 1 or set(doc["files"]) != set(FILES):
        raise ValueError("Unknown or incomplete render asset set.")
    # A new pack gets its own cache. Never overwrite the caller's source files.
    folder = Path(root) / ("lunaria-" + hashlib.sha256(manifest).hexdigest()[:16])
    folder.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        item = doc["files"][name]
        path = folder / name
        ready = path.is_file() and path.stat().st_size == item["size"]
        if ready and verify:
            for i, (_, digest) in enumerate(item["blocks"]):
                checked_block(name, i, digest)
            with path.open("rb") as f:
                ready = hashlib.file_digest(f, "sha256").hexdigest() == item["sha256"]
        if not ready:
            print(f"Unpacking {name}", flush=True)
            unpack(name, item, path)
    return folder
