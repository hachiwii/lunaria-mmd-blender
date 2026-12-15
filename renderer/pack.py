"""Lossless producer for the render assets. Not required for a checkout.

Use a new, empty output directory. Only the explicit production assets are
included, never arbitrary files in a working directory. Shuffling unsigned
words, including the file header, is reversible without float arithmetic.
"""

import argparse
import hashlib
import json
from pathlib import Path
import zlib

import numpy as np

from assets import FILES, LIMIT, block_path


def layout(src):
    if src.suffix == ".rgba":
        return 1, 4, 4  # difference between pixels, then separate R, G, B, A
    if src.suffix == ".npy":
        a = np.load(src, mmap_mode="r", allow_pickle=False)
        if a.ndim > 1:
            return a.itemsize, a.strides[0], a.itemsize
    return 1, 0, 1


def predict(buf, word, span, lanes):
    if not span:
        return buf
    # Each block is independent. Predict the next sample of the same vertex.
    n = len(buf) // span * span
    a = np.frombuffer(buf[:n], "<u%d" % word).reshape(-1, span // word)
    d = np.empty_like(a)
    d[:1] = a[:1]
    np.subtract(a[1:], a[:-1], out=d[1:])
    return d.view("u1").reshape(-1, lanes).T.tobytes() + buf[n:]


def pack(src, dest):
    word, span, lanes = layout(src)
    chunk = LIMIT // (span or 1) * (span or 1)
    sha = hashlib.sha256()
    parts = []
    with src.open("rb") as f:
        while raw := f.read(chunk):
            sha.update(raw)
            data = zlib.compress(predict(raw, word, span, lanes), level=4)
            block_path(dest, src.name, len(parts)).write_bytes(data)
            parts.append([len(raw), hashlib.sha256(data).hexdigest()])
    return dict(
        size=src.stat().st_size, sha256=sha.hexdigest(), word=word, span=span, lanes=lanes, blocks=parts
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    out = args.output
    if out.exists() and any(out.iterdir()):
        p.error("Use an empty directory for the new pack.")
    out.mkdir(exist_ok=True, parents=True)
    catalog = {}
    for name in FILES:
        catalog[name] = pack(args.source / name, out)
        print(name, catalog[name]["sha256"], flush=True)
    (out / "manifest.json").write_text(
        json.dumps({"version": 1, "files": catalog}, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
