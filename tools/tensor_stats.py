"""Tensor-type compression statistics from an e07 per-tensor JSONL.

Reads the incremental JSONL written by bench/e07_weight_compression.py and groups
the tensors by kind inferred from their names, reporting the XENO/zstd/lzma ratios
per kind. Pure stdlib: no model, no compute, no memory beyond the JSONL.

Usage: python tools/tensor_stats.py [path/to/e07_per_tensor.jsonl]
"""
import collections
import json
import os
import sys

P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bench", "e07_per_tensor.jsonl")

# longest suffix first: attn q_proj must match before the generic "proj"
RULES = [
    ("embed", ("embed_tokens", "wte", "tok_embeddings")),
    ("lm_head", ("lm_head",)),
    ("attn.qkv", ("qkv",)),
    ("attn.q", ("q_proj", "query")),
    ("attn.k", ("k_proj", "key")),
    ("attn.v", ("v_proj", "value")),
    ("attn.o", ("o_proj", "out_proj", "dense")),
    ("mlp.gate", ("gate_proj", "w1", "fc1")),
    ("mlp.up", ("up_proj", "w3")),
    ("mlp.down", ("down_proj", "w2", "fc2")),
    ("norm", ("norm", "ln_")),
    ("conv", ("conv",)),
    ("other", ()),
]


def kind(name):
    n = name.lower()
    for k, pats in RULES:
        if any(p in n for p in pats):
            return k
    return "other"


agg = collections.defaultdict(lambda: dict(n=0, raw=0, xeno=0, zstd=0, lzma=0))
with open(P, encoding="utf-8") as f:
    for line in f:
        d = json.loads(line)
        a = agg[kind(d["tensor"])]
        a["n"] += 1
        for key in ("raw", "xeno", "zstd", "lzma"):
            a[key] += d[key]

print(f"{os.path.basename(P)}: {sum(a['n'] for a in agg.values())} tensors, {len(agg)} kinds")
print(f"{'kind':<10} {'n':>4} {'raw MB':>9} {'XENO':>7} {'zstd':>7} {'lzma':>7}  best")
for k, a in sorted(agg.items(), key=lambda kv: -kv[1]["raw"]):
    r = {c: a[c] / a["raw"] for c in ("xeno", "zstd", "lzma")}
    best = min(r, key=r.get)
    print(f"{k:<10} {a['n']:>4} {a['raw']/1e6:9.1f} {r['xeno']:7.4f} {r['zstd']:7.4f} {r['lzma']:7.4f}  {best}")
tot = {c: sum(a[c] for a in agg.values()) / sum(a["raw"] for a in agg.values()) for c in ("xeno", "zstd", "lzma")}
print(f"{'ALL':<10} {sum(a['n'] for a in agg.values()):>4} {sum(a['raw'] for a in agg.values())/1e6:9.1f} "
      f"{tot['xeno']:7.4f} {tot['zstd']:7.4f} {tot['lzma']:7.4f}")
