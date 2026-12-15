"""E8 - Is the XENO bf16 ratio a constant (~2/3) outside Transformer weights?

Same tensor selection and codec call as e07 (>=4096 elements, bf16 uint16
payload, xeno_py.compress_bf16, bit-exact roundtrip), but on non-LLM bf16
sources: random noise, low-rank, int8-quantized, image-model weights and
activations. LLM weights measured 0.6651-0.6673 (3 models): if the ratio stays
~0.666 here it is a property of the bf16 format itself; if it tracks structure,
it is a property of trained weights.

N-01 extension: every source also in fp16, with the two protocols of
M50-opt125m - (a) raw fp16 bits through the uint16 codec (out of the design
format, bit-exact) and (b) the bf16-rounded version (native format) - plus an
explicit dtype column and ALL resnet18 weight tensors aggregated
(sum compressed / sum raw).
"""
import os
import sys
import time

import numpy as np
import zstandard as zstd

sys.path.insert(0, os.environ.get("XENO_PATH", r"C:\Users\Yuri\Documents\xeno-repos\xenocodec"))
import xeno_py
from xeno_py.bf16 import f32_to_bf16

zc = zstd.ZstdCompressor(level=19)
rng = np.random.default_rng(0)
rows = []
t0 = time.time()


def xeno_zstd(raw):
    """XENO bf16 codec on a uint16 payload (roundtrip asserted) and zstd-19 on the same bytes."""
    payload, off = xeno_py.compress_bf16(raw)
    back = xeno_py.decompress_bf16(payload, off, ((len(raw) + xeno_py.v7.BLK - 1) // xeno_py.v7.BLK) * xeno_py.v7.BLK)[:len(raw)]
    assert np.array_equal(back, raw), "XENO roundtrip mismatch"
    return len(off) + payload.nbytes, len(zc.compress(raw.tobytes()))


def record(name, dtype, nbytes, xeno, z):
    rows.append((name, dtype, nbytes, xeno / nbytes, z / nbytes))
    print(f"{name:30s} {nbytes/1e6:8.2f} MB  xeno {xeno/nbytes:.4f}  zstd-19 {z/nbytes:.4f}  roundtrip exact")


def check(name, f32, dtype="bf16<-f32"):
    raw = f32_to_bf16(np.ascontiguousarray(f32, dtype=np.float32)).reshape(-1)
    if raw.size < 4096:
        print(f"skip {name}: {raw.size} elements")
        return
    record(name, dtype, raw.nbytes, *xeno_zstd(raw))


def check_fp16(name, f32):
    """Same array as fp16, both protocols of M50-opt125m: (a) raw fp16 bits through the
    uint16 codec (out of the design format, bit-exact) and (b) the bf16-rounded version
    (native format, 3 mantissa bits lost). zstd runs on the exact bytes XENO sees."""
    h = np.ascontiguousarray(f32, dtype=np.float32).astype(np.float16).reshape(-1)
    if h.size < 4096:
        print(f"skip {name} fp16: {h.size} elements")
        return
    raw = h.view(np.uint16)
    record(f"{name} fp16 raw", "fp16 raw", raw.nbytes, *xeno_zstd(raw))
    check(f"{name} fp16->bf16", h.astype(np.float32), dtype="fp16->bf16")


# --- synthetic sources, bf16 (f32 rounded) then fp16 ----------------------
gauss = rng.standard_normal((512, 512)).astype(np.float32)
check("gaussian N(0,1)", gauss)
check_fp16("gaussian N(0,1)", gauss)

unif = rng.uniform(-1, 1, (512, 512)).astype(np.float32)
check("uniform [-1,1]", unif)
check_fp16("uniform [-1,1]", unif)

lowrank = (rng.standard_normal((512, 8)) @ rng.standard_normal((8, 512))
           + 0.1 * rng.standard_normal((512, 512)))
check("lowrank r=8 + noise", lowrank.astype(np.float32))
check_fp16("lowrank r=8 + noise", lowrank.astype(np.float32))

q = np.clip(np.round(rng.standard_normal((512, 512)) * 30), -127, 127)
check("int8-quantized gauss", q.astype(np.float32))
check_fp16("int8-quantized gauss", q.astype(np.float32))

onehot = np.zeros((4096, 64), dtype=np.float32)
onehot[np.arange(4096), rng.integers(0, 64, 4096)] = 1.0
check("one-hot tokens", onehot)
check_fp16("one-hot tokens", onehot)

const = np.full((512, 512), 0.5, dtype=np.float32)
check("constant 0.5", const)
check_fp16("constant 0.5", const)

tiny = (1e-3 * rng.standard_normal((512, 512))).astype(np.float32)
check("tiny noise 1e-3", tiny)
check_fp16("tiny noise 1e-3", tiny)

# --- real non-LLM bf16: image model weights + activations -------------------
try:
    import torch
    import torchvision
    from torchvision.models import resnet18, ResNet18_Weights

    net = resnet18(weights=ResNet18_Weights.DEFAULT).eval()
    acts = {}

    def hook(mod, inp, out, key):
        acts[key] = out.detach()

    h = [net.conv1.register_forward_hook(lambda m, i, o: hook(m, i, o, "conv1")),
         net.layer1.register_forward_hook(lambda m, i, o: hook(m, i, o, "layer1")),
         net.layer3.register_forward_hook(lambda m, i, o: hook(m, i, o, "layer3"))]
    with torch.no_grad():
        net(torch.rand(4, 3, 224, 224))
    for hh in h:
        hh.remove()
    for k, v in acts.items():
        check(f"resnet18 act {k}", v.flatten().float().numpy())
    check_fp16("resnet18 act conv1", acts["conv1"].flatten().float().numpy())

    # every weight tensor of the model, aggregated as sum compressed / sum raw
    tot = [0, 0, 0]
    n_w = 0
    for k, v in net.state_dict().items():
        if v.numel() >= 4096 and v.dim() >= 2:
            raw = f32_to_bf16(np.ascontiguousarray(v.flatten().float().numpy(), dtype=np.float32))
            x, z = xeno_zstd(raw)
            tot[0] += raw.nbytes; tot[1] += x; tot[2] += z; n_w += 1
            if k == "conv1.weight":  # kept alone: the one tensor that inflates (1.2991)
                record(f"resnet18 w {k}", "bf16<-f32", raw.nbytes, x, z)
    record(f"resnet18 w ALL ({n_w})", "bf16<-f32", *tot)
except ImportError:
    print("torch/torchvision not installed: image sources skipped")

print()
print(f"{'source':30s} {'dtype':10s} {'MB':>9s}  {'xeno':>6s}  {'zstd':>6s}")
for n, d, mb, x, z in rows:
    print(f"{n:30s} {d:10s} {mb/1e6:8.2f} MB  {x:6.4f}  {z:6.4f}")
xr = [x for _, _, _, x, _ in rows]
print(f"\nxeno ratio over {len(xr)} sources: min {min(xr):.4f} max {max(xr):.4f} mean {np.mean(xr):.4f}")
for d in dict.fromkeys(r[1] for r in rows):
    xd = [x for _, dd, _, x, _ in rows if dd == d]
    print(f"  {d:10s} n={len(xd):2d} min {min(xd):.4f} max {max(xd):.4f} mean {np.mean(xd):.4f}")
print(f"wall {time.time() - t0:.2f} s")
