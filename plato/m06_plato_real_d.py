"""M-06: Plato's Key on REAL hidden states at D != 128 (crossing the two axes).

The repo measured D-generality on synthetic anchors (plato_d_generality.py) and real
hidden states only at the native hidden width 896 (plato_real_system.py). This script
crosses them: real Qwen2.5-0.5B <-> Qwen2.5-0.5B-Instruct hidden states, sub-sampled to
D = 64 / 128 / 256 by per-token PCA (fit on TRAIN tokens only), then the SAME closed-form
Procrustes as plato_real_system.py (R = V U^T, s = sum(S)/||Xc||_F^2) fits the key on
TRAIN and the alignment cosine is reported on HELD-OUT tokens.

D = 896 (the native width) is included as the reference row: per-token PCA at full rank
is an orthogonal change of basis, so its held-out cosine must reproduce the published
P1 number (0.9968) -- an internal check that the sub-sampling path is faithful.

Usage:
  python experiments/plato/m06_plato_real_d.py                    # D = 64 128 256 896
  python experiments/plato/m06_plato_real_d.py --dims 32 64      # any D <= hidden
"""
import argparse, json, os
import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

BASE = "Qwen/Qwen2.5-0.5B"
INSTR = "Qwen/Qwen2.5-0.5B-Instruct"
LAYER = 12
T = 2048
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m06_plato_real_d_result.json")

TEXT = (
    "Attention maps a query into a key space and mixes values by softmax weights. "
    "Compression removes redundancy while preserving the information that matters. "
    "A rotation aligns two coordinate systems without changing distances. "
    "Retrieval finds the nearest memory for a query in a shared latent space. "
) * 80


def hidden_states(model_name, ids):
    m = AutoModel.from_pretrained(model_name, dtype=torch.float32)
    m.eval()
    with torch.no_grad():
        out = m(ids, output_hidden_states=True)
    h = out.hidden_states[LAYER][0].float().numpy()   # [T, hidden]
    del m
    return h


def pca_fit(X, d):
    """Top-d principal directions of X (X is already train-centered)."""
    _, _, Vt = np.linalg.svd(X, full_matrices=False)
    return Vt[:d].T                                   # [hidden, d]


def procrustes(X, Y):
    """Same closed form as plato_real_system.py, on already-centered data."""
    U, S, Vt = np.linalg.svd(X.T @ Y)
    R = Vt.T @ U.T
    s = S.sum() / (X ** 2).sum()
    return R, s


def align_cos(Xc, Y, R, s, my):
    """Exactly plato_real_system.align_cos: Xc is centered, mapped back into Y-space (+my),
    and compared to the RAW (uncentered) Y -- so the D=896 row is comparable to P1."""
    Xm = s * Xc @ R.T + my
    a = Xm / (np.linalg.norm(Xm, axis=1, keepdims=True) + 1e-12)
    b = Y / (np.linalg.norm(Y, axis=1, keepdims=True) + 1e-12)
    return float((a * b).sum(1).mean())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dims", type=int, nargs="+", default=[64, 128, 256, 896])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2],
                    help="train/test split seeds (each a fresh 50/50 permutation)")
    a = ap.parse_args(argv)

    tok = AutoTokenizer.from_pretrained(BASE)
    ids = tok(TEXT, return_tensors="pt", truncation=True, max_length=T)["input_ids"]
    Tt = ids.shape[1]
    print(f"tokens: {Tt}")
    print("forward A (base)...");     X_all = hidden_states(BASE, ids)
    print("forward B (instruct)..."); Y_all = hidden_states(INSTR, ids)
    hidden = X_all.shape[1]
    assert X_all.shape == Y_all.shape, "hidden dims must match for exact Procrustes"
    print(f"hidden width: {hidden}")

    rows = []
    for seed in a.seeds:
        rng = np.random.default_rng(seed)
        perm = rng.permutation(Tt)
        ntr = Tt // 2
        tr, te = perm[:ntr], perm[ntr:]
        mx, my = X_all[tr].mean(0), Y_all[tr].mean(0)
        Xtr_c, Ytr_c = X_all[tr] - mx, Y_all[tr] - my
        Xte_c, Yte_c = X_all[te] - mx, Y_all[te] - my
        for D in a.dims:
            if D > hidden:
                ap.error(f"D={D} > hidden width {hidden}")
            Px, Py = pca_fit(Xtr_c, D), pca_fit(Ytr_c, D)
            Xtr, Ytr = Xtr_c @ Px, Ytr_c @ Py
            Xte, Yte = Xte_c @ Px, Yte_c @ Py
            R, s = procrustes(Xtr, Ytr)
            orth = float(np.linalg.norm(R @ R.T - np.eye(D)))
            # Y-space mean projected into the Y subspace: at D=896 (Py orthogonal) this is
            # exactly plato_real_system's `my`, so the reference row reproduces P1.
            my_d = my @ Py
            c_tr = align_cos(Xtr, Y_all[tr] @ Py, R, s, my_d)
            c_te = align_cos(Xte, Y_all[te] @ Py, R, s, my_d)
            raw_te = float((Xte / (np.linalg.norm(Xte, axis=1, keepdims=True) + 1e-12) *
                            Yte / (np.linalg.norm(Yte, axis=1, keepdims=True) + 1e-12)).sum(1).mean())
            rows.append(dict(seed=seed, D=D, s=float(s), ortho_err=orth,
                             cos_train=c_tr, cos_heldout=c_te, cos_raw_heldout=raw_te))
            print(f"seed {seed} D={D:>3d}: s={s:.4f}  ortho={orth:.2e}  "
                  f"cos train={c_tr:.4f}  held-out={c_te:.4f}  (raw {raw_te:+.4f})")

    print(f"\n{'D':>5}  {'seeds':>5}  {'cos median':>10}  {'cos min':>8}  {'s median':>8}  {'>0.99':>5}")
    summary = []
    for D in a.dims:
        r = [x for x in rows if x["D"] == D]
        c = np.array([x["cos_heldout"] for x in r])
        s = np.array([x["s"] for x in r])
        ok = bool((c > 0.99).all())
        summary.append(dict(D=D, seeds=len(r), cos_median=float(np.median(c)),
                            cos_min=float(c.min()), s_median=float(np.median(s)),
                            all_above_099=ok))
        print(f"{D:>5}  {len(r):>5}  {np.median(c):>10.4f}  {c.min():>8.4f}  "
              f"{np.median(s):>8.4f}  {str(ok):>5}")
    ref = next((x for x in summary if x["D"] == hidden), None)
    if ref is not None:
        print(f"\nreference check at D={hidden}: cos {ref['cos_median']:.4f} "
              f"(published P1 held-out 0.9968)")
    print("VERDICT:", "cos > 0.99 at every D" if all(x["all_above_099"] for x in summary)
          else "a D failed the 0.99 target")

    with open(OUT, "w") as f:
        json.dump(dict(pair=[BASE, INSTR], layer=LAYER, tokens=int(Tt), hidden=int(hidden),
                       rows=rows, summary=summary), f, indent=2)
    print("saved:", OUT)


if __name__ == "__main__":
    main()
