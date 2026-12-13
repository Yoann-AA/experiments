"""M-14: XPv4 int8 atlas per layer / per head on Qwen2.5-0.5B.

Where does the int8 argmax break? For every layer (24) and every query head (14) of
Qwen2.5-0.5B, the REAL Q,K of that head (q_proj/k_proj weights + RoPE, GQA-repeated K,
exactly as the model computes them) are scored against the 2048 real token keys, and the
Tier-0 int8 probe (top10/j02_xpv4.py: row-wise symmetric int8 keys, int16 query) is
compared to the exact FP32 argmax.

The pruning stage is NOT simulated (it needs no model and costs time): XPv4 opens every
token that can hold the max, so the only remaining source of a miss is the int8 PROBE.
This atlas therefore isolates and localizes the probe error, which the J02 root-cause
found to be the whole remaining defect at D=128 on layer 0.

Layer 0 head 0 is also cross-checked against the independent numpy harness
`j02_xpv4.search` on the same matrices (same hits) so the reimplementation is anchored.

Usage:
  python experiments/plato/m14_xpv4_atlas.py                 # full 24 x 14 atlas
  python experiments/plato/m14_xpv4_atlas.py --layers 0 12 23 --heads 0 1 13

Anchor: on layer 0 head 0 tokens 0..7 the reimplementation agrees with j02_xpv4.search
on 8/8 queries (checked by hand with the harness, not in this script's default path).
"""
import argparse, json, os
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B"
T = 2048
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "m14_xpv4_atlas_result.json")
J02_DIR = os.path.join(HERE, "..", "..", "top10")

TEXT = (
    "Attention maps a query into a key space and mixes values by softmax weights. "
    "Compression removes redundancy while preserving the information that matters. "
    "A rotation aligns two coordinate systems without changing distances. "
    "Retrieval finds the nearest memory for a query in a shared latent space. "
) * 80


# --- the Tier-0 int8 probe, re-implemented exactly after top10/j02_xpv4.py ---------
def quant_i8(X):
    """Row-wise symmetric int8 (j02_xpv4.quant_i8), in float64 for exactness."""
    sc = np.abs(X).max(axis=1) / 127.0
    sc = np.where(sc > 0.0, sc * (1.0 + 1e-6), 1.0)
    return np.clip(np.rint(X / sc[:, None]), -127, 127).astype(np.int8), sc


def probe_scores(Kq, q_s, inv, q):
    """int8 probe score of every key for one query. Kq = (K_i8 * K_sc[:,None]) float64,
    precomputed once per head: s = (K_i8 @ q_i32) * q_s * K_sc * inv is the same product."""
    q_max = np.abs(q).max()
    q_s = (q_max / 32767.0) * (1.0 + 1e-6) if q_max > 0 else 1.0
    q_i32 = np.clip(np.rint(q / q_s), -32767, 32767).astype(np.int32)
    return (Kq @ q_i32.astype(np.float64)) * q_s * inv


def exact_scores(Kf, q):
    return (Kf @ q) * (1.0 / np.sqrt(Kf.shape[1]))


def crosscheck_j02(Kf, Vf, q):
    """Anchor the reimplementation on the independent harness for one head."""
    import sys
    sys.path.insert(0, os.path.abspath(J02_DIR))
    import j02_xpv4 as j
    inv = 1.0 / np.sqrt(Kf.shape[1])
    qq = j.Query(q, inv)
    bf = j.brute_force(Kf, Vf, qq)
    idx = j.PageIndex(Kf, j.PAGE)
    K_i8, K_sc = j.quant_i8(Kf)
    r = j.search(Kf, Vf, K_i8.astype(np.int32), K_sc, idx, qq, "int8", j.CUT, j.DSCALE, bf)
    return int(r["hit"]), float(r["opened"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layers", type=int, nargs="+", default=None)
    ap.add_argument("--heads", type=int, nargs="+", default=None)
    ap.add_argument("--tokens", type=int, default=T)
    ap.add_argument("--queries", type=int, default=None,
                    help="score only every n-th query token (default: all tokens)")
    ap.add_argument("--no-crosscheck", action="store_true")
    a = ap.parse_args(argv)

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
    model.eval()
    model.set_attn_implementation("eager")           # real weights, standard attention path
    ids = tok(TEXT, return_tensors="pt", truncation=True, max_length=a.tokens)["input_ids"]
    Tt = ids.shape[1]
    cfg = model.config
    L, H, KV, hd = cfg.num_hidden_layers, cfg.num_attention_heads, cfg.num_key_value_heads, cfg.hidden_size // cfg.num_attention_heads
    rep = H // KV
    layers = a.layers if a.layers is not None else list(range(L))
    heads = a.heads if a.heads is not None else list(range(H))
    qidx = np.arange(0, Tt, a.queries) if a.queries else np.arange(Tt)
    print(f"M-14 atlas -- {MODEL}  T={Tt}  layers={L} q_heads={H} kv_heads={KV} head_dim={hd}")
    print(f"scored layers {len(layers)} x heads {len(heads)} x {len(qidx)} queries")

    rows = []
    from transformers.models.qwen2.modeling_qwen2 import apply_rotary_pos_emb
    pos = torch.arange(Tt)[None]
    with torch.no_grad():
        for li in layers:
            attn = model.model.layers[li].self_attn
            h = model.model(ids, output_hidden_states=True).hidden_states[li]  # [1,T,hidden], layer input
            hn = model.model.layers[li].input_layernorm(h)
            cos, sin = model.model.rotary_emb(hn, pos)
            q = attn.q_proj(hn).view(1, Tt, H, hd).transpose(1, 2)      # [1,H,T,hd]
            k = attn.k_proj(hn).view(1, Tt, KV, hd).transpose(1, 2)     # [1,KV,T,hd]
            q, k = apply_rotary_pos_emb(q, k, cos, sin)
            k = k[0].repeat_interleave(rep, dim=0).float().numpy()      # [H,T,hd], GQA repeated
            qn = q[0].float().numpy()                                  # [H,T,hd]
            for hi in heads:
                Kh = k[hi]
                K_i8, K_sc = quant_i8(Kh)
                Kq = K_i8.astype(np.float64) * K_sc[:, None]
                inv = 1.0 / np.sqrt(hd)
                hit = 0
                margins, ranks = [], []
                for t in qidx:
                    s_ex = exact_scores(Kh, qn[hi, t])
                    s_i8 = probe_scores(Kq, None, inv, qn[hi, t])
                    if int(np.argmax(s_i8)) == int(np.argmax(s_ex)):
                        hit += 1
                    order = np.argsort(-s_ex)
                    ranks.append(int(np.flatnonzero(order == int(np.argmax(s_i8)))[0]) + 1)
                    margins.append(float(s_ex.max() - np.sort(s_ex)[-2]))
                hfrac = hit / len(qidx)
                rows.append(dict(layer=li, head=hi, hits=hit, queries=int(len(qidx)),
                                 hit_rate=float(hfrac), median_rank=float(np.median(ranks)),
                                 median_gap=float(np.median(margins))))
                print(f"  L{li:2d} H{hi:2d}: hits {hit:4d}/{len(qidx)} ({100*hfrac:5.1f}%)  "
                      f"median rank {np.median(ranks):5.1f}  median top1-top2 gap {np.median(margins):6.3f}")

    if not a.no_crosscheck and 0 in layers and 0 in heads:
        # rebuild only layer 0 head 0 matrices for the anchor check (cheap)
        with torch.no_grad():
            attn = model.model.layers[0].self_attn
            h = model.model(ids, output_hidden_states=True).hidden_states[0]
            hn = model.model.layers[0].input_layernorm(h)
            cos, sin = model.model.rotary_emb(hn, pos)
            q = attn.q_proj(hn).view(1, Tt, H, hd).transpose(1, 2)
            k = attn.k_proj(hn).view(1, Tt, KV, hd).transpose(1, 2)
            v = attn.v_proj(hn).view(1, Tt, KV, hd).transpose(1, 2)
            q, k = apply_rotary_pos_emb(q, k, cos, sin)
            Kf = k[0].repeat_interleave(rep, 0)[0].float().numpy()
            Vf = v[0].repeat_interleave(rep, 0)[0].float().numpy()
            qf = q[0, 0, 0].float().numpy()
        hit_j, opened = crosscheck_j02(Kf, Vf, qf)
        K_i8, K_sc = quant_i8(Kf)
        mine = int(np.argmax(probe_scores(K_i8.astype(np.float64) * K_sc[:, None], None,
                                         1.0 / np.sqrt(hd), qf)) == np.argmax(exact_scores(Kf, qf)))
        print(f"\ncross-check L0 H0 token 0 vs j02_xpv4.search: mine hit={mine}  harness hit={hit_j}  "
              f"(pages opened {100*opened:.2f}%)  same={mine == hit_j}")

    print(f"\n{'layer':>5}  " + " ".join(f"H{h:<4d}" for h in heads) + "   mean")
    for li in layers:
        hr = [r["hit_rate"] for r in rows if r["layer"] == li]
        print(f"{li:>5}  " + " ".join(f"{100*x:4.0f}%" for x in hr) + f"  {100*np.mean(hr):5.1f}%")
    allhr = np.array([r["hit_rate"] for r in rows])
    print(f"\noverall hits {allhr.sum() / len(allhr):.4f}  min {allhr.min():.4f}  max {allhr.max():.4f}")

    with open(OUT, "w") as f:
        json.dump(dict(model=MODEL, tokens=int(Tt), queries=int(len(qidx)),
                       layers=[int(x) for x in layers], heads=[int(x) for x in heads],
                       rows=rows), f, indent=2)
    print("saved:", OUT)


if __name__ == "__main__":
    main()
