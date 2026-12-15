"""N-09: analytic model of the XENO bf16 ratio, validated against the E8 sources.

Field model read from xeno_cross.h (xeno_compress_bf16_best -> xeno_v6_enc_blk):
  sm plane   : sign + 7 mantissa bits stored raw                      = 8 bits/elem
  exponent   : 4-bit rank code (15 most frequent exponent bytes per tensor,
               code 15 = escape), entropy-coded per block (rANS M=2048, 4 lanes)
  exceptions : exponent outside the LUT -> (u16 index, u8 exponent)  = 3 bytes each
  v6 block   : 8 mode + 70 header + rANS stream + 16 flush + 16384 sm + 3*n_exc
  v7 block   : 8 mode + 28 header + 8192 nibbles + 16384 sm + 3*n_exc
  raw block  : 8 mode + 32768
The block picks min(v7, v6, raw); an 8-byte offset per block is counted in the total.

ratio = [8 + H(code) + 24*P_exc + 102*8/16384] / 16   (all bits per element, v6 mode)
      = 0.5 + H/16 + 0.0031 + 1.5*P_exc

The synthetic sources replay e08's exact rng stream (default_rng(0)), so the
measured column reproduces docs/bench/actions/e08_ratio_invariance.txt.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.environ.get("XENO_PATH", r"C:\Users\Yuri\Documents\xeno-repos\xenocodec"))
import xeno_py
from xeno_py.bf16 import f32_to_bf16

BLK = 16384
M = 2048


def norm_freqs(cnt):
    """Exact copy of xeno_v6_norm (M=2048)."""
    tot = cnt.sum()
    f = np.zeros(16, dtype=np.int64)
    rem = M
    for s in range(16):
        if cnt[s] == 0:
            continue
        v = int(cnt[s] * M // tot)
        f[s] = max(v, 1)
        rem -= f[s]
    while rem > 0:
        b = int(np.argmax(cnt))
        f[b] += 1
        rem -= 1
    while rem < 0:
        b = max((s for s in range(16) if f[s] > 1), key=lambda s: f[s])
        f[b] -= 1
        rem += 1
    return f


def tensor_lut(raw):
    """Exact copy of the per-tensor LUT: top 15 exponent bytes of the padded array."""
    cnt = np.bincount(((raw[:262144] >> 7) & 0xFF).astype(np.int64), minlength=256)
    lut, c = np.zeros(16, dtype=np.int64), cnt.copy()
    for k in range(15):
        b = int(np.argmax(c))
        lut[k] = b
        c[b] = 0
    return lut


def analyze(name, raw):
    raw = np.ascontiguousarray(raw, dtype=np.uint16).reshape(-1)
    n = raw.size
    payload, off = xeno_py.compress_bf16(raw)
    offs = np.frombuffer(off, dtype=np.uint64)
    nblk = len(offs)
    assert np.array_equal(xeno_py.decompress_bf16(payload, off, nblk * BLK)[:n], raw)
    meas = (len(off) + payload.nbytes) / (n * 2)
    lut = tensor_lut(np.pad(raw, (0, (-n) % BLK)))  # the codec samples the padded array
    pred = n_exc = stream = n_coded = 0
    for b in range(nblk):
        p = int(offs[b])
        w = np.pad(raw[b * BLK:(b + 1) * BLK], (0, BLK - min(BLK, n - b * BLK)))
        e = ((w >> 7) & 0xFF).astype(np.int64)
        code = np.full(w.size, 15, dtype=np.int64)
        for k in range(15):
            code[e == lut[k]] = k
        cnt = np.bincount(code, minlength=16).astype(np.int64)
        ne = int(cnt[15])
        f = norm_freqs(cnt)
        pmod = f / M
        Hq = -np.sum(pmod[pmod > 0] * np.log2(pmod[pmod > 0]))
        v6 = 8 + 70 + Hq * BLK / 8 + 16 + BLK + 3 * ne
        v7 = 8 + 28 + BLK // 2 + BLK + 3 * ne
        mode = min((v6, 3), (v7, 0), (8 + 2 * BLK, 2))[1]
        pred += min(v6, v7, 8 + 2 * BLK) + 8  # + 8-byte offset entry
        if mode == 3:
            n_coded += 1
            n_exc += ne
            stream += Hq * BLK / 8 + 16
    H = (stream - 16 * n_coded) * 8 / (n_coded * BLK)
    print(f"{name:26s} n={n:7d}  mesure={meas:.4f}  modele={pred / (n * 2):.4f}  "
          f"delta={pred / (n * 2) - meas:+.4f}  H={H:.3f}  P_exc={n_exc / (n_coded * BLK):.2e}  "
          f"blocs v6={n_coded}/{nblk}  pad=x{nblk * BLK / n:.3f}")


def analytic_gauss(scale=1.0):
    """Exponent-bin probabilities of N(0,scale^2) by integration (no sampling)."""
    Phi = lambda x: 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))  # noqa: E731
    ps = {}
    for k in range(-30, 12):
        p = 2.0 * (Phi(2.0 ** (k + 1) / scale) - Phi(2.0 ** k / scale))
        if p > 1e-300:
            ps[k + 127] = p
    ps[0] = 2.0 * Phi(2.0 ** -30 / scale)
    order = sorted(ps.items(), key=lambda kv: -kv[1])
    pexc = sum(v for _, v in order[15:])
    H = -sum(v * math.log2(v) for _, v in order[:15])
    if pexc:
        H -= pexc * math.log2(pexc)
    return H, pexc


def main():
    rng = np.random.default_rng(0)
    gauss = rng.standard_normal((512, 512)).astype(np.float32)
    analyze("gaussian N(0,1)", f32_to_bf16(gauss).reshape(-1))
    unif = rng.uniform(-1, 1, (512, 512)).astype(np.float32)
    analyze("uniform [-1,1]", f32_to_bf16(unif).reshape(-1))
    lowrank = (rng.standard_normal((512, 8)) @ rng.standard_normal((8, 512))
               + 0.1 * rng.standard_normal((512, 512)))
    analyze("lowrank r=8 + bruit", f32_to_bf16(lowrank.astype(np.float32)).reshape(-1))
    q = np.clip(np.round(rng.standard_normal((512, 512)) * 30), -127, 127)
    analyze("int8-quantifie", f32_to_bf16(q.astype(np.float32)).reshape(-1))
    onehot = np.zeros((4096, 64), dtype=np.float32)
    onehot[np.arange(4096), rng.integers(0, 64, 4096)] = 1.0
    analyze("one-hot", f32_to_bf16(onehot).reshape(-1))
    analyze("constant 0.5", f32_to_bf16(np.full((512, 512), 0.5, dtype=np.float32)).reshape(-1))
    tiny = (1e-3 * rng.standard_normal((512, 512))).astype(np.float32)
    analyze("bruit fin 1e-3", f32_to_bf16(tiny).reshape(-1))

    H, pexc = analytic_gauss()
    print(f"\nGaussien analytique : H16={H:.4f} bits  P_exc={pexc:.2e}  "
          f"ratio predit={(8 + H + 24 * pexc + 102 * 8 / BLK) / 16:.4f}")
    ps = {127 - i: 2.0 ** -i for i in range(1, 40)}
    order = sorted(ps.items(), key=lambda kv: -kv[1])
    pexc = sum(v for _, v in order[15:])
    H = -sum(v * math.log2(v) for _, v in order[:15]) - pexc * math.log2(pexc)
    print(f"Uniforme analytique : H16={H:.4f} bits  P_exc={pexc:.2e}  "
          f"ratio predit={(8 + H + 24 * pexc + 102 * 8 / BLK) / 16:.4f}")

    import torch
    from torchvision.models import resnet18, ResNet18_Weights
    net = resnet18(weights=ResNet18_Weights.DEFAULT).eval()
    torch.manual_seed(0)
    acts = {}
    hooks = [m.register_forward_hook(lambda mod, i, o, k=k: acts.__setitem__(k, o.detach()))
             for m, k in ((net.conv1, "conv1"), (net.layer1, "layer1"), (net.layer3, "layer3"))]
    with torch.no_grad():
        net(torch.rand(4, 3, 224, 224))
    for hh in hooks:
        hh.remove()
    for k, v in acts.items():
        analyze(f"resnet18 act {k}", f32_to_bf16(v.flatten().float().numpy()).reshape(-1))
    w = net.conv1.weight.detach().flatten().float().numpy()
    analyze("resnet18 w conv1", f32_to_bf16(np.ascontiguousarray(w, dtype=np.float32)))


if __name__ == "__main__":
    main()
