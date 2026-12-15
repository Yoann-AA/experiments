"""Export real Qwen2.5-0.5B L0 q/k/v as a raw KVQ file for plato/c/xp_plato_d128.c.

Same recipe as xpv4/make_bin.py: k, v, q concatenated as float32 little-endian,
keeping the first D columns of each (D = 64 / 128 / 256 = 1 / 2 / 4 heads).
The C harness then reads the file with KVQFILE and uses the real keys, values
and query; only the receiver transform stays simulated (it needs a ground truth).

Usage: python plato/make_kvq.py [D ...]   (writes %TEMP%/plato_kvq_D<D>.bin)
"""
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NPZ = os.path.join(HERE, "..", "xpv4", "i08_qkv_L0_H2x128_T4096.npz")


def main(dims):
    d = np.load(NPZ)
    for D in dims:
        data = b"".join(np.ascontiguousarray(d[k][:, :D], dtype="<f4").tobytes() for k in ("k", "v", "q"))
        out = os.path.join(tempfile.gettempdir(), f"plato_kvq_D{D}.bin")
        with open(out, "wb") as f:
            f.write(data)
        print(f"OK: {out} ({len(data)} bytes, T={d['k'].shape[0]}, D={D})")


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [64, 128, 256])
