"""Regenerate the T=4096 QKV .bin from its npz source and verify it.

Same recipe as top10/check_i08_bin.py: concatenate k, v, q as float32
little-endian, keeping the first 128 columns of each. The known sha256 is the
one of the validated bin (a T=8960 export once overwrote it silently).
"""
import hashlib
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NPZ = os.path.join(HERE, "i08_qkv_L0_H2x128_T4096.npz")
BIN = os.path.join(HERE, "i08_qkv_D128_T4096_real.bin")
KNOWN_SHA256 = "e473c67437f520876bb5001bd650af1e8770922d13fdb73004230b3b29ab58cf"


def main():
    d = np.load(NPZ)
    data = b"".join(np.ascontiguousarray(d[k][:, :128], dtype="<f4").tobytes() for k in ("k", "v", "q"))
    with open(BIN, "wb") as f:
        f.write(data)
    got = hashlib.sha256(data).hexdigest()
    if got != KNOWN_SHA256:
        print(f"FAIL: sha256 {got} != known {KNOWN_SHA256}")
        return 1
    print(f"OK: {BIN} ({len(data)} bytes, sha256 {got})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
