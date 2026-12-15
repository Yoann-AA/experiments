"""J-54 / XENO-HOLOGRAPHIC-CRYPT -- exact MAP decoding and soft-LLR posteriors at the Shannon limit.

A random binary linear [n, k] code over a BSC(p): every codeword is enumerated, so
  - ML decoding is exact (min Hamming distance),
  - the posterior per bit P(c_i=1|y) is exact (sum over the codewords),
  - the LLR L_i = log P(c_i=0)/P(c_i=1) is an exact soft output.
Three checks beyond the block-error curve:
  1. calibration: among bits with |LLR| in a bin, the predicted error 1/(1+e^|LLR|)
     must match the empirical error rate (it only does if the posterior is exact);
  2. ML optimality: the exact ML block error <= a syndrome (table) decoder's;
  3. Shannon: the measured threshold is compared with the capacity bound C(p) = R.
"""
import numpy as np

n, k = 20, 10
rng = np.random.default_rng(0)
G = np.vstack([np.eye(k, dtype=np.uint8), rng.integers(0, 2, (k, n - k), dtype=np.uint8).T]).T.T  # k x n
G = rng.integers(0, 2, (k, n), dtype=np.uint8)
G[:k, :k] = np.eye(k, dtype=np.uint8)
CW = (np.arange(1 << k)[:, None] >> np.arange(k)) & 1      # all messages
CW = (CW @ G) % 2                                         # (2^k, n) codewords
dmin = min(int(c.sum()) for c in CW[1:])
print(f"[{n},{k}] random linear code, {len(CW)} codewords, min distance = {dmin}")
R = k / n


def h2(p):
    return -p * np.log2(p) - (1 - p) * np.log2(1 - p) if 0 < p < 1 else 0.0


def capacity(p):
    return 1 - h2(p)


# syndrome table for the baseline decoder: coset leader per syndrome
H = G[:, k:].T if False else None
# parity check H = [G1^T | I] for G = [I | P]
Pm = G[:, k:]
H = np.hstack([Pm.T, np.eye(n - k, dtype=np.uint8)]) % 2
assert not ((H @ G.T) % 2).any(), "H is not a parity check of the code"
table = {}
for e in sorted((np.arange(1 << n)[:, None] >> np.arange(n)) & 1, key=lambda v: v.sum()):
    s = tuple(((H @ e) % 2).tolist())
    if s not in table:
        table[s] = e
    if len(table) == 1 << (n - k):
        break

ps = [0.02, 0.05, 0.08, 0.10, 0.11, 0.12, 0.15]
NT = 2000
print(f"{'p':>5} {'C(p)':>6} {'R<C':>5} {'block err ML':>12} {'block err synd':>14} {'ber ML':>8}")
cal = {}
ties = 0
for p in ps:
    be_ml = be_sy = ber = nties = 0
    for _ in range(NT):
        m = rng.integers(0, 1 << k)
        c = (np.array([int(b) for b in format(m, f'0{k}b')], dtype=np.uint8) @ G) % 2
        e = (rng.random(n) < p).astype(np.uint8)
        y = (c + e) % 2
        d = (CW != y).sum(1)
        tied = np.flatnonzero(d == d.min())
        w = p ** d * (1 - p) ** (n - d)
        c_hat = CW[rng.choice(tied)] if len(tied) > 1 else CW[tied[0]]
        be_ml += not np.array_equal(c_hat, c)
        s = tuple(((H @ y) % 2).tolist())
        be_sy += not np.array_equal((y + table[s]) % 2, c)
        ber += (c_hat != c).sum()
        nties += len(tied) > 1
        # exact posteriors for the LLR calibration
        l0 = w[CW[:, 0] == 0].sum()
        l1 = w[CW[:, 0] == 1].sum()
        llr = np.log(l0 / l1) if l0 > 0 and l1 > 0 else np.sign(l0 - l1) * 50
        b = min(int(abs(llr)), 6)
        q = 1 / (1 + np.exp(min(abs(llr), 50)))
        # Bayes bit decision among tied codewords (majority), the one q refers to
        p0 = w[(d == d.min()) & (CW[:, 0] == 0)].sum()
        p1 = w[(d == d.min()) & (CW[:, 0] == 1)].sum()
        bayes_bit = int(p1 > p0)
        acc = cal.setdefault(b, [0, 0.0, 0])
        acc[0] += 1
        acc[1] += q
        acc[2] += int(c[0] != bayes_bit)
    star = '*' if R < capacity(p) else ' '
    ties += nties
    print(f"{p:5.2f} {capacity(p):6.3f} {star:>5} {be_ml/NT:12.4f} {be_sy/NT:14.4f} {ber/(NT*n):8.4f}")
print(f"\ndistance ties encountered: {ties} of {NT*len(ps)} words (tie-break randomized)")

p_star = next(p for p in np.linspace(0.05, 0.2, 151) if capacity(p) < R)
print(f"\nShannon limit for R={R:.2f}: p* = {p_star:.3f} (C(p*)=R)")

print(f"\n{'|LLR| bin':>9} {'count':>6} {'predicted P(err)':>16} {'empirical':>10}")
for b in sorted(cal):
    cnt, qsum, wrong = cal[b]
    if cnt >= 20:
        print(f"{b:>9} {cnt:>6} {qsum/cnt:16.4f} {wrong/cnt:10.4f}")
