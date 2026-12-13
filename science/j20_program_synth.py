"""J-20 / Program-Synth -- enumerate-and-prune synthesis from I/O examples.

Given input/output examples for a hidden 2-input function, synthesize an expression
over {a,b,0,1} with {+,-,*} by enumerating expression trees and pruning equivalent
programs (dedupe by their value-vector on the examples). Measure: found program, number
of unique candidates explored. This is the classic semantic-dedup synthesizer.

Env knobs (defaults reproduce the registered run exactly):
  J20_GRID=5        examples on a,b in range(GRID) (GRID**2 examples)
  J20_OPS=+,-,*     comma list from {+,-,*,max,min,%,//}
  J20_CONSTS=       extra integer constants seeded into the pool, e.g. "2,-1"
  J20_MAXDEPTH=3    enumerate depths 1..MAXDEPTH (original: 1..3)
  J20_EXHAUSTIVE=0  1 = keep enumerating and count every exact expression
  J20_MAXPOOL=1e9   cap on new signatures kept per depth
"""
import itertools
import os
import time

GRID = int(os.environ.get("J20_GRID", "5"))
MAXD = int(os.environ.get("J20_MAXDEPTH", "3"))
OPS = [o for o in os.environ.get("J20_OPS", "+,-,*").split(",") if o]
CONSTS = [int(c) for c in os.environ.get("J20_CONSTS", "").split(",") if c]
EXHAUSTIVE = os.environ.get("J20_EXHAUSTIVE", "0") == "1"
MAXPOOL = int(os.environ.get("J20_MAXPOOL", "1000000000"))
VARIANT = any(k in os.environ for k in
              ("J20_GRID", "J20_MAXDEPTH", "J20_OPS", "J20_CONSTS", "J20_EXHAUSTIVE"))

OPF = {"+": lambda x, y: x + y, "-": lambda x, y: x - y, "*": lambda x, y: x * y,
       "max": lambda x, y: max(x, y), "min": lambda x, y: min(x, y),
       "%": lambda x, y: x % y if y else 0, "//": lambda x, y: x // y if y else 0}

rng_ex = [(a, b) for a in range(GRID) for b in range(GRID)]
target_fn = lambda a, b: a * a + b
target = tuple(target_fn(a, b) for a, b in rng_ex)

def vals(env_fn):
    return tuple(env_fn(a, b) for a, b in rng_ex)

# seed pool: expression string -> value tuple
pool = {
    "a": vals(lambda a, b: a),
    "b": vals(lambda a, b: b),
    "0": vals(lambda a, b: 0),
    "1": vals(lambda a, b: 1),
}
for c in CONSTS:
    pool[str(c)] = vals(lambda a, b, c=c: c)
by_sig = {v: k for k, v in pool.items()}   # signature -> representative expr
found = None
exacts = set()
explored = len(by_sig)
t0 = time.time()

for depth in range(1, MAXD + 1):
    items = list(by_sig.items())            # (sig, expr)
    new = {}
    raw = 0
    for (s1, e1), (s2, e2) in itertools.product(items, items):
        for op in OPS:
            fn = OPF[op]
            raw += 1
            sig = tuple(fn(x, y) for x, y in zip(s1, s2))
            if sig == target:
                expr = f"({e1} {op} {e2})"
                exacts.add(expr)
                if found is None:
                    found = expr
                if not EXHAUSTIVE:
                    break
            if sig not in by_sig and sig not in new and len(new) < MAXPOOL:
                new[sig] = f"({e1} {op} {e2})"
        if found and not EXHAUSTIVE:
            break
    by_sig.update(new)
    explored = len(by_sig)
    if VARIANT:
        print(f"depth {depth}: raw={raw} new={len(new)} pool={explored} exacts={len(exacts)}")
    if found and not EXHAUSTIVE:
        break

print(f"examples: {len(rng_ex)}  target: a*a+b")
print(f"unique candidate programs explored: {explored}")
print(f"synthesized: {found}")
if found:
    chk = all(eval(found, {}, {"a": a, "b": b}) == target_fn(a, b) for a, b in rng_ex)
    print(f"matches all examples: {chk}")
print("VERDICT:", "TRUE (program synthesized, fits all examples)" if found else "not found within depth 3")
if VARIANT:
    print(f"variant: grid={GRID} ops={','.join(OPS)} consts={CONSTS} maxdepth={MAXD} "
          f"exhaustive={EXHAUSTIVE} maxpool={MAXPOOL}")
    print(f"exact candidates (distinct exprs fitting all examples): {len(exacts)}  "
          f"elapsed: {time.time() - t0:.2f} s")
