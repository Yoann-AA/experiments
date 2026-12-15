"""E8 - Is the XENO bf16 ratio a constant (~2/3) outside Transformer weights?

Same tensor selection and codec call as e07 (>=4096 elements, bf16 uint16
payload, xeno_py.compress_bf16, bit-exact roundtrip), but on non-LLM bf16
sources: random noise, low-rank, int8-quantized, image-model weights and
activations. LLM weights measured 0.6651-0.6673 (3 models): if the ratio stays
~0.666 here it is a property of the bf16 format itself; if it tracks structure,
it is a property of trained weights.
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


def check(name, f32):
    raw = f32_to_bf16(np.ascontiguousarray(f32, dtype=np.float32)).reshape(-1)
    if raw.size < 4096:
        print(f"skip {name}: {raw.size} elements")
        return
    payload, off = xeno_py.compress_bf16(raw)
    back = xeno_py.decompress_bf16(payload, off, ((len(raw) + xeno_py.v7.BLK - 1) // xeno_py.v7.BLK) * xeno_py.v7.BLK)[:len(raw)]
    assert np.array_equal(back, raw), f"XENO roundtrip mismatch on {name}"
    xeno = len(off) + payload.nbytes
    z = len(zc.compress(raw.tobytes()))
    rows.append((name, raw.nbytes, xeno / raw.nbytes, z / raw.nbytes))
    print(f"{name:28s} {raw.nbytes/1e6:8.2f} MB  xeno {xeno/raw.nbytes:.4f}  zstd-19 {z/raw.nbytes:.4f}  roundtrip exact")


# --- synthetic bf16 sources ------------------------------------------------
check("gaussian N(0,1)", rng.standard_normal((512, 512)).astype(np.float32))
check("uniform [-1,1]", rng.uniform(-1, 1, (512, 512)).astype(np.float32))
lowrank = (rng.standard_normal((512, 8)) @ rng.standard_normal((8, 512))
           + 0.1 * rng.standard_normal((512, 512)))
check("lowrank r=8 + noise", lowrank.astype(np.float32))
q = np.clip(np.round(rng.standard_normal((512, 512)) * 30), -127, 127)
check("int8-quantized gauss", (q.astype(np.float32)))
onehot = np.zeros((4096, 64), dtype=np.float32)
onehot[np.arange(4096), rng.integers(0, 64, 4096)] = 1.0
check("one-hot tokens", onehot)
check("constant 0.5", np.full((512, 512), 0.5, dtype=np.float32))
check("tiny noise 1e-3", (1e-3 * rng.standard_normal((512, 512))).astype(np.float32))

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
    for k, v in net.state_dict().items():
        if v.numel() >= 4096 and v.dim() >= 2:
            check(f"resnet18 w {k}", v.flatten().float().numpy())
            break  # one representative weight tensor is enough next to the activations
except ImportError:
    print("torch/torchvision not installed: image sources skipped")

print()
print(f"{'source':28s} {'MB':>9s}  {'xeno':>6s}  {'zstd':>6s}")
for n, mb, x, z in rows:
    print(f"{n:28s} {mb/1e6:8.2f} MB  {x:6.4f}  {z:6.4f}")
xr = [x for _, _, x, _ in rows]
print(f"\nxeno ratio over {len(xr)} sources: min {min(xr):.4f} max {max(xr):.4f} mean {np.mean(xr):.4f}")
