"""Regenerate a QKV .bin from its npz source and verify it.

Same recipe as top10/check_i08_bin.py: concatenate k, v, q as float32
little-endian, keeping 128 columns of each (the first 128 by default). T <= 4096
comes from the T=4096 npz, larger T from the T=9201 npz (truncated, PAGE_SZ=256
multiples). The known sha256 is the one of the validated T=4096 bin (a T=8960
export once overwrote it silently); other T or column ranges only print their
hash.

Usage: python make_bin.py [--T 8960] [--cols 128:256]
"""
import argparse
import hashlib
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NPZ_4096 = os.path.join(HERE, "i08_qkv_L0_H2x128_T4096.npz")
NPZ_9201 = os.path.join(HERE, "i08_qkv_L0_H2x128_T9201.npz")
KNOWN_SHA256 = "e473c67437f520876bb5001bd650af1e8770922d13fdb73004230b3b29ab58cf"
PAGE_SZ = 256


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=int, default=4096)
    ap.add_argument("--cols", default="0:128", help="column range START:END (default 0:128)")
    a = ap.parse_args()
    try:
        c0, c1 = (int(x) for x in a.cols.split(":"))
    except ValueError:
        print(f"FAIL: --cols {a.cols!r} is not START:END")
        return 1
    if a.T % PAGE_SZ:
        print(f"FAIL: T={a.T} is not a multiple of PAGE_SZ={PAGE_SZ}")
        return 1
    npz = NPZ_4096 if a.T <= 4096 else NPZ_9201
    d = np.load(npz)
    if a.T > d["k"].shape[0]:
        print(f"FAIL: T={a.T} exceeds {npz} ({d['k'].shape[0]} tokens)")
        return 1
    if not (0 <= c0 < c1 <= d["k"].shape[1]):
        print(f"FAIL: cols {c0}:{c1} outside 0:{d['k'].shape[1]}")
        return 1
    default_cols = (c0, c1) == (0, 128)
    suffix = "_real" if default_cols else f"_c{c0}_{c1}"
    out = os.path.join(HERE, f"i08_qkv_D128_T{a.T}{suffix}.bin")
    data = b"".join(
        np.ascontiguousarray(d[k][: a.T, c0:c1], dtype="<f4").tobytes() for k in ("k", "v", "q")
    )
    with open(out, "wb") as f:
        f.write(data)
    got = hashlib.sha256(data).hexdigest()
    if a.T == 4096 and default_cols and got != KNOWN_SHA256:
        print(f"FAIL: sha256 {got} != known {KNOWN_SHA256}")
        return 1
    print(f"OK: {out} ({len(data)} bytes, T={a.T}, cols={c0}:{c1}, sha256 {got})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
