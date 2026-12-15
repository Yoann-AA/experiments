"""Build docs/codex.html - the showcase page (GitHub Pages), English, dark mode.

Reads docs/feed.json for the catalogue and embeds the stable summary tables
(consolidation, spec audit, persona bench) kept here with their sources.
Regenerate with: python tools/build_codex_page.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")

DEFECTS = [
    ("J-51", "metric", "3rd raw value written as 0.01, the report gives -0.0080", "raw 0.34/0.06/-0.01/0.01"),
    ("J-51", "detail", "'rank-128 limit' cause presented as established while the report calls it NOT established", "reworded as 'NOT established'"),
    ("J-19", "detail", "5-seed sweep attributed to a txt that now holds the 12-seed run", "stds removed (no longer archived)"),
    ("J-35", "detail", "'58 named knots' false: 58 nodes, only 4 named", "58 knots (4 named, 8 I, 6 Ix2, 40 random)"),
    ("J-07", "detail", "storage range 7-1024x while the table spans 2.6x (r=32) to 1024x", "2.6-1024x; 7x at r=16"),
    ("J-11", "detail", "hypothesis ('missing joint ALS') presented as a fact", "prefixed 'hypothesis:'"),
    ("J-22", "detail", "round-2 numbers attributed to J22-scaleup.md which does not contain them", "pointer to PROMPT-BENCH-REAL2.md"),
    ("J-24", "detail", "'conserved ~1e-13' while the measured drift is 5.95e-13", "drift 5.95e-13 / 1.82e-14"),
    ("J-37", "metric", "L_inf<=7e-7 labelled CPU, it is a T4 RMSNorm value (CPU max 1.91e-12)", "1.91e-12 CPU (7.2e-7 T4)"),
]

SPEC_GROUPS = [
    ("1", 47, 13, 11, 0, 23),
    ("2", 35, 0, 2, 5, 28),
    ("3", 54, 8, 33, 0, 13),
    ("4", 53, 17, 15, 0, 21),
    ("5", 44, 4, 6, 1, 24),
]

PERSONA = [
    ("C (base)", 7.33, "5-9", False),
    ("V3 calibration labels", 7.67, "6-9", False),
    ("V4 self-falsification", 7.67, "6-9", False),
    ("V5 internal consistency", 7.00, "5-8", False),
    ("V6 all combined", 9.00, "8-10", False),
    ("v1.2 (installed)", 10.33, "9-11", True),
]

NEGS = [
    ("M-02", "Exact int8 probe", "16/16 hits but never faster than int8; K=16 fails 0/16 on a second dataset (rank 750-896)."),
    ("M-08 / N-05", "Dual bound and pruned kernel", "0 false negatives, but the materialized pruned kernel is 6.8-16.6x SLOWER than brute force: the bound costs more than it saves."),
    ("M-21 / J-31", "LES convergence", "Non-monotone error over 5 seeds (n=64 worse than n=32), Richardson order negative or sign-flipping."),
    ("R-2 / J-19", "MPPI CartPole", "At 12 seeds the std (~0.7) is 3x the K effect (0.2): more rollouts do not reliably help."),
    ("M-20", "Heston bias", "The registry's +1.77 SE is not a bias: +0.06 SE over 4 seeds at 400 steps. A +4 SE bias exists only at 100 steps."),
    ("E8", "XENO ratio", "On structured data XENO loses to zstd (0.5103 vs 0.0138) and inflates on a small tensor (1.2991); raw fp16 is not compressed (1.0005)."),
    ("J-18", "Local KRR", "About 10x worse than a trained MLP, even when calibrated."),
]

LIMITS = [
    "Machine: 2-core laptop, 16 GB, no GPU - timings vary 2-4x; only deterministic invariants (hits, ratios, exactness, hashes) are reproducible.",
    "Convergence references are not exact solutions: they are named as such in every report.",
    "The specs target full scale; runs are reduced-scale - verdicts do not transfer to full scale.",
    "ZipNN ratios depend on version and config, given with each number.",
]

CHIPS = [
    ("compression", "compression"), ("attention", "attention"), ("plato", "plato"), ("lid", "lid"),
    ("control", "control"), ("finance", "finance"), ("vision", "vision"), ("generative", "generative"),
    ("retrieval", "retrieval"), ("ml", "ml"),
]


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def main():
    feed = json.load(open(os.path.join(DOCS, "feed.json"), encoding="utf-8-sig"))
    exps = feed["experiments"]
    domains = feed["domains"]
    data = json.dumps(exps, ensure_ascii=False)
    nrep = len({e.get("report", "") for e in exps})

    def domain_chips():
        return "".join(f'<button class="chip" data-d="{d}">{d} <b>{sum(1 for e in exps if e.get("domain") == d)}</b></button>'
                       for d in domains)

    spec_tot = [sum(row[i] for row in SPEC_GROUPS) for i in range(1, 6)]
    cons_rows = "".join(
        f'<tr><td class="id">{i}</td><td>{esc(f)}</td><td>{esc(w)}</td><td>{esc(d)}</td></tr>'
        for i, f, w, d in DEFECTS)
    spec_rows = "".join(
        f'<tr><td>{g}</td><td>{c}</td><td class="ok">{a}</td><td>{dd}</td><td class="{"bad" if nd else ""}">{nd}</td><td class="muted">{u}</td></tr>'
        for g, c, a, dd, nd, u in SPEC_GROUPS)
    persona_rows = "".join(
        f'<tr class="{"hl" if hl else ""}"><td>{esc(n)}</td><td class="num">{m:.2f}</td><td class="muted">{r}</td></tr>'
        for n, m, r, hl in PERSONA)
    neg_cards = "".join(
        f'<article class="neg"><h4><span>{esc(i)}</span> {esc(t)}</h4><p>{esc(d)}</p></article>'
        for i, t, d in NEGS)
    lim_items = "".join(f"<li>{esc(x)}</li>" for x in LIMITS)
    total_claims = spec_tot[0]
    pct = lambda v: f"{100 * v / total_claims:.1f}%"

    html = PAGE.replace("__DATA__", data).replace("__NEXP__", str(len(exps))) \
        .replace("__NDOM__", str(len(domains))).replace("__NREP__", str(nrep)) \
        .replace("__CHIPS__", domain_chips()).replace("__CONS_ROWS__", cons_rows) \
        .replace("__SPEC_ROWS__", spec_rows).replace("__PERSONA_ROWS__", persona_rows) \
        .replace("__NEG_CARDS__", neg_cards).replace("__LIMITS__", lim_items) \
        .replace("__SPEC_TOT__", str(total_claims)).replace("__SPEC_A__", str(spec_tot[1])) \
        .replace("__SPEC_D__", str(spec_tot[2])).replace("__SPEC_ND__", str(spec_tot[3])) \
        .replace("__SPEC_U__", str(spec_tot[4])) \
        .replace("__BAR_A__", pct(spec_tot[1])).replace("__BAR_D__", pct(spec_tot[2])) \
        .replace("__BAR_ND__", pct(spec_tot[3])).replace("__BAR_U__", pct(spec_tot[4])) \
        .replace("__NDEF__", str(len(DEFECTS)))
    out = os.path.join(DOCS, "codex.html")
    open(out, "w", encoding="utf-8", newline="\n").write(html)
    print(f"wrote {out} ({len(html)} chars, {len(exps)} experiments)")


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>codex · experiments</title>
<meta name="description" content="The full codex: every measured experiment, the consolidation of the 39 papers, the spec audit and the persona benchmark." />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700;900&family=Archivo:ital,wght@0,400;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  :root{
    --paper:#12100d; --white:#1b1813; --ink:#F2EAD9; --muted:#a39a8a;
    --lime:#D7FF3E; --pink:#FF4FA3; --blue:#6B82FF; --orange:#FF7A3D;
    --mono:"JetBrains Mono",ui-monospace,Consolas,monospace;
    --sans:"Archivo",system-ui,sans-serif;
    --disp:"Unbounded",var(--sans);
  }
  *{box-sizing:border-box}
  html{scroll-behavior:smooth}
  body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);-webkit-font-smoothing:antialiased}
  body::after{content:"";position:fixed;inset:0;pointer-events:none;z-index:300;opacity:.35;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)' opacity='0.06'/%3E%3C/svg%3E")}
  a{color:inherit;text-decoration:none}
  ::selection{background:var(--lime);color:#111}
  .mono{font-family:var(--mono)}

  header{position:sticky;top:0;z-index:100;background:var(--paper);border-bottom:3px solid var(--ink)}
  .bar{display:flex;align-items:center;gap:18px;height:58px;max-width:1280px;margin:0 auto;padding:0 20px}
  .brand{display:flex;align-items:center;gap:11px;font-family:var(--disp);font-weight:900;font-size:14px;text-transform:uppercase;letter-spacing:-.02em}
  .brand .mark{width:15px;height:15px;background:var(--pink);border:3px solid var(--ink);transform:rotate(45deg);flex:none}
  .nav{margin-left:auto;display:flex;gap:4px;font-family:var(--mono);font-size:11.5px;text-transform:uppercase;letter-spacing:.06em}
  .nav a{padding:6px 10px;border:2px solid transparent}
  .nav a:hover,.nav a.on{border-color:var(--ink);background:var(--lime);color:#111}

  .layout{max-width:1280px;margin:0 auto;padding:0 20px;display:grid;grid-template-columns:210px 1fr;gap:44px}
  @media (max-width:900px){.layout{grid-template-columns:1fr}.toc{display:none}}

  .toc{position:sticky;top:90px;align-self:start;padding:26px 0;font-family:var(--mono);font-size:12px}
  .toc .t{font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin-bottom:12px}
  .toc a{display:flex;gap:10px;padding:7px 0;border-bottom:1px dashed #3a352c}
  .toc a b{color:var(--pink)}
  .toc a:hover{background:var(--lime);color:#111}

  main{padding:34px 0 80px;min-width:0}
  .hero{padding:26px 0 8px;border-bottom:3px solid var(--ink);margin-bottom:30px}
  .kick{font-family:var(--mono);font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);margin:0 0 14px}
  h1{font-family:var(--disp);font-weight:900;font-size:clamp(52px,9vw,120px);line-height:.92;letter-spacing:-.045em;margin:0 0 20px}
  h1 .hl{display:inline-block;background:var(--pink);color:#111;border:4px solid var(--ink);box-shadow:8px 8px 0 var(--ink);padding:0 .06em;transform:rotate(-1.4deg)}
  .lede{max-width:640px;font-size:16.5px;line-height:1.55;margin:0 0 26px;color:#d8d0c1}
  .stats{display:flex;flex-wrap:wrap;border:3px solid var(--ink);background:var(--white);box-shadow:8px 8px 0 var(--pink);margin-bottom:26px}
  .stat{flex:1 1 120px;padding:14px 18px;border-right:3px solid var(--ink)}
  .stat:last-child{border-right:0}
  .stat .n{font-family:var(--disp);font-weight:900;font-size:clamp(26px,4vw,40px);line-height:1}
  .stat .l{font-family:var(--mono);font-size:10px;text-transform:uppercase;letter-spacing:.14em;margin-top:8px;color:var(--muted)}

  section{padding:34px 0 6px;border-bottom:2px solid #3a352c}
  section:last-of-type{border-bottom:0}
  .chapter{display:flex;align-items:baseline;gap:14px;margin:0 0 18px}
  .chapter .n{font-family:var(--mono);font-weight:700;font-size:12px;background:var(--lime);color:#111;padding:3px 9px}
  h2{font-family:var(--disp);font-weight:900;font-size:clamp(24px,3.4vw,40px);letter-spacing:-.03em;margin:0}
  .note{font-family:var(--mono);font-size:11.5px;color:var(--muted);margin:0 0 20px;line-height:1.6}
  .note b{color:var(--ink)}
  p.body{font-size:15px;line-height:1.6;max-width:760px}

  table{width:100%;border-collapse:collapse;background:var(--white);border:3px solid var(--ink);box-shadow:6px 6px 0 #3a352c;margin:0 0 22px;font-size:13.5px}
  th,td{text-align:left;padding:8px 11px;border-bottom:1.5px solid #3a352c;vertical-align:top}
  th{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.08em;background:#0d0b09;border-bottom:2px solid var(--ink)}
  tr:last-child td{border-bottom:0}
  td.id{font-family:var(--mono);font-weight:700;white-space:nowrap}
  td.num{font-family:var(--mono);font-weight:700;color:var(--lime)}
  td.muted{color:var(--muted)}
  td.ok{color:var(--lime);font-weight:700}
  td.bad{color:var(--pink);font-weight:700}
  tr.hl td{background:#2a2519}
  tr.hl td:first-child{color:var(--lime);font-weight:700}

  .bar-stack{display:flex;height:34px;border:3px solid var(--ink);margin:0 0 8px;box-shadow:6px 6px 0 #3a352c}
  .bar-stack div{display:grid;place-items:center;font-family:var(--mono);font-size:10.5px;font-weight:700;overflow:hidden;white-space:nowrap;color:#111}
  .b-a{background:var(--lime)} .b-d{background:var(--blue)} .b-nd{background:var(--pink)} .b-u{background:#57503f;color:var(--ink)}
  .legend{display:flex;flex-wrap:wrap;gap:14px;font-family:var(--mono);font-size:11px;margin:0 0 22px}
  .legend i{display:inline-block;width:11px;height:11px;border:2px solid var(--ink);margin-right:5px;vertical-align:-1px}

  .controls{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
  .chip{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;padding:5px 10px;border:2px solid var(--ink);background:var(--white);color:var(--ink);cursor:pointer;box-shadow:3px 3px 0 #3a352c}
  .chip b{font-weight:700}
  .chip.on{background:var(--lime);color:#111;box-shadow:3px 3px 0 var(--pink)}
  .search{border:2px solid var(--ink);background:var(--white);color:var(--ink);box-shadow:3px 3px 0 #3a352c;padding:4px 10px;font-family:var(--mono);font-size:12px;outline:0;width:210px}
  .search::placeholder{color:var(--muted)}

  .cat{display:grid;gap:12px}
  .exp{border:2.5px solid var(--ink);background:var(--white);padding:13px 15px;box-shadow:4px 4px 0 #3a352c}
  .exp .top{display:flex;flex-wrap:wrap;align-items:center;gap:9px;margin-bottom:6px}
  .exp .id{font-family:var(--mono);font-weight:700;font-size:11.5px;background:var(--lime);color:#111;padding:2px 7px}
  .exp .dom{font-family:var(--mono);font-size:9.5px;text-transform:uppercase;letter-spacing:.08em;border:1.5px solid var(--ink);padding:1px 6px}
  .exp .date{font-family:var(--mono);font-size:10px;color:var(--muted);margin-left:auto}
  .exp h3{margin:0 0 5px;font-size:15px;letter-spacing:-.01em}
  .exp .metric{font-family:var(--mono);font-size:12px;background:#0d0b09;border-left:4px solid var(--pink);padding:4px 8px;margin:0 0 7px}
  .exp .detail{font-size:13.5px;line-height:1.5;color:#cfc7b8;margin:0 0 7px}
  .exp .rep{font-family:var(--mono);font-size:11px;color:var(--muted)}
  .exp .rep a{border-bottom:1.5px dashed var(--muted)}
  .exp .rep a:hover{background:var(--lime);color:#111}

  .neg{border:2.5px solid var(--ink);background:var(--white);padding:12px 15px;box-shadow:4px 4px 0 #3a352c;margin-bottom:10px}
  .neg h4{margin:0 0 5px;font-size:14px}
  .neg h4 span{font-family:var(--mono);font-size:11px;background:var(--pink);color:#111;padding:1px 7px;margin-right:7px}
  .neg p{margin:0;font-size:13.5px;line-height:1.5;color:#cfc7b8}

  ul.limits{font-size:14px;line-height:1.6;padding-left:20px;margin:0 0 22px;color:#d8d0c1}
  pre{background:#0a0908;color:#d8d2c6;font-family:var(--mono);font-size:12.5px;line-height:1.7;padding:18px 20px;border:3px solid var(--ink);box-shadow:6px 6px 0 var(--lime);overflow-x:auto;margin:0 0 24px}
  pre b{color:var(--lime);font-weight:400}

  footer{margin-top:60px;background:var(--lime);color:#111;padding:34px 0}
  footer .inner{max-width:1280px;margin:0 auto;padding:0 20px;display:flex;flex-wrap:wrap;gap:20px;align-items:center;font-family:var(--mono);font-size:11.5px}
  footer .inner span{flex:1 1 300px}
  footer .btn{font-weight:700;text-transform:uppercase;letter-spacing:.06em;padding:9px 14px;background:#111;color:var(--lime);border:2px solid #111}
  footer .btn.alt{background:transparent;color:#111}
  footer .btn:hover{background:var(--pink);border-color:var(--pink);color:#111}
</style>
</head>
<body>
<header>
  <div class="bar">
    <div class="brand"><span class="mark"></span>experiments <span class="mono" style="font-size:10px;color:var(--muted);font-weight:400;letter-spacing:.14em">CODEX</span></div>
    <nav class="nav">
      <a href="index.html">dashboard</a>
      <a href="codex.html" class="on">codex</a>
      <a href="feed.json" target="_blank">feed</a>
      <a href="https://github.com/bahira/experiments" target="_blank">github</a>
    </nav>
  </div>
</header>

<div class="layout">
  <aside class="toc">
    <div class="t">Chapters</div>
    <a href="#c1"><b>01</b> Key numbers</a>
    <a href="#c2"><b>02</b> Catalogue</a>
    <a href="#c3"><b>03</b> Paper consolidation</a>
    <a href="#c4"><b>04</b> Spec audit</a>
    <a href="#c5"><b>05</b> Persona bench</a>
    <a href="#c6"><b>06</b> Negatives</a>
    <a href="#c7"><b>07</b> Limits</a>
    <a href="#c8"><b>08</b> Reproduction</a>
  </aside>

  <main>
    <div class="hero">
      <p class="kick">bahira/experiments · reproducible ledger</p>
      <h1>THE <span class="hl">CODEX</span></h1>
      <p class="lede">Everything measured in this repository, in one document: the complete experiment catalogue, the consolidation of the 39 papers, the audit of the original specs against the delivered results, and the persona benchmark. Every number points to its proof report.</p>
      <div class="stats">
        <div class="stat"><div class="n">__NEXP__</div><div class="l">experiments</div></div>
        <div class="stat"><div class="n">__NDOM__</div><div class="l">domains</div></div>
        <div class="stat"><div class="n">__NREP__</div><div class="l">reports</div></div>
        <div class="stat"><div class="n">__NDEF__</div><div class="l">defects fixed</div></div>
      </div>
    </div>

    <section id="c1">
      <div class="chapter"><span class="n">01</span><h2>Key numbers</h2></div>
      <table>
        <tr><th>what</th><th>measured</th></tr>
        <tr><td>XENO bf16 ratio, 3 LLMs</td><td class="num">0.6664 / 0.6673 / 0.6651</td></tr>
        <tr><td>XENO vs others, LFM3-1.7B (3457 MB)</td><td>XENO 0.6651 &gt; lzma 0.7043 &gt; ZipNN 0.7125 &gt; zstd 0.7720</td></tr>
        <tr><td>Analytic ratio model</td><td class="num">ratio = P*(0.5 + H/16 + 0.0031 + 1.5p), 11 sources within 0.0011</td></tr>
        <tr><td>XPv4 speedup vs FP32 (B=16)</td><td class="num">1.0x (T=2048) -> 3.0x (T=8960)</td></tr>
        <tr><td>SHARP-P 30 qubits</td><td class="num">2^30 states in 29.5 s, Z cross-checked at 6e-16</td></tr>
        <tr><td>Twin selectivity, 1M keys</td><td class="num">lambda = brute at 0 ulp, x10.6-12.8</td></tr>
        <tr><td>Persona v1.2</td><td class="num">10.33 [9-11] verified defects (n=6)</td></tr>
      </table>
    </section>

    <section id="c2">
      <div class="chapter"><span class="n">02</span><h2>Experiment catalogue</h2></div>
      <p class="note"><b>__NEXP__</b> entries, each with its domain, its metric and its proof report. Filter by domain or search a word; &laquo; detail &raquo; unfolds the full entry explanation.</p>
      <div class="controls">
        <button class="chip on" data-d="all">all</button>
        __CHIPS__
        <input class="search" id="q" placeholder="search..." />
      </div>
      <div class="cat" id="cat"></div>
    </section>

    <section id="c3">
      <div class="chapter"><span class="n">03</span><h2>Consolidation of the 39 papers</h2></div>
      <p class="note">Every J-* entry compared with its report by a swarm of 6 non-overlapping parts: every number in the feed must exist in the cited report. <b>__NDEF__ defects</b> over ~350 claims checked - all fixed. No fabricated number: they are attributions, labels and unestablished causes.</p>
      <table>
        <tr><th>entry</th><th>field</th><th>defect found</th><th>fix applied</th></tr>
        __CONS_ROWS__
      </table>
      <p class="note">Documented residues: the J-02 cross-report conflict was settled by CI (rerank 16/16); J-18's &laquo; best KRR &raquo; remains contradictory between two reports; non-verbatim roundings.</p>
    </section>

    <section id="c4">
      <div class="chapter"><span class="n">04</span><h2>Spec audit</h2></div>
      <p class="note">40 paper specs checked against the delivered results, 5 parts: <b>__SPEC_TOT__ claims</b>. The specs target full scale, the runs are reduced-scale on a laptop - the gap is measured, not hidden.</p>
      <div class="bar-stack">
        <div class="b-a" style="width:__BAR_A__">reached __SPEC_A__</div>
        <div class="b-d" style="width:__BAR_D__">documented __SPEC_D__</div>
        <div class="b-nd" style="width:__BAR_ND__">UNDOCUMENTED __SPEC_ND__</div>
        <div class="b-u" style="width:__BAR_U__">untested __SPEC_U__</div>
      </div>
      <div class="legend"><span><i style="background:var(--lime)"></i>target reached</span><span><i style="background:var(--blue)"></i>documented gap</span><span><i style="background:var(--pink)"></i>UNDOCUMENTED gap</span><span><i style="background:#57503f"></i>untested</span></div>
      <table>
        <tr><th>part</th><th>claims</th><th>reached</th><th>documented</th><th>UNDOCUMENTED</th><th>untested</th></tr>
        __SPEC_ROWS__
        <tr><th>total</th><th>__SPEC_TOT__</th><th>__SPEC_A__</th><th>__SPEC_D__</th><th>__SPEC_ND__</th><th>__SPEC_U__</th></tr>
      </table>
      <p class="note">The 6 silent gaps: Kessler/3-body/Heston/DP-oracle measure a property adjacent to the spec's numeric target, J-17 changes N and D without a comment, and the Ricci estimator substitution is marked TRUE with no caveat. The 109 untested are mostly the scales the specs announce (1M, 2^128, 2^30), the GPU and the sanitizers.</p>
    </section>

    <section id="c5">
      <div class="chapter"><span class="n">05</span><h2>Persona benchmark</h2></div>
      <p class="note">Repeated audit of a frozen feed: how many defects each run actually finds. v1.2 is the installed version; its range does not overlap the base prompt's.</p>
      <table>
        <tr><th>variant</th><th>mean</th><th>range</th></tr>
        __PERSONA_ROWS__
      </table>
      <p class="note">Ablation of the v1.2 clauses (3 runs each): W1 proof hierarchy 9.33, W2 self-falsification 10.67, W3 subagent contract 10.00 - every clause alone beats the base and the best v1.1 variant, so no clause ranking is established.</p>
    </section>

    <section id="c6">
      <div class="chapter"><span class="n">06</span><h2>Kept negative results</h2></div>
      <p class="note">A measured negative is worth a positive: it closes a direction with proof.</p>
      __NEG_CARDS__
    </section>

    <section id="c7">
      <div class="chapter"><span class="n">07</span><h2>Limits</h2></div>
      <ul class="limits">__LIMITS__</ul>
    </section>

    <section id="c8">
      <div class="chapter"><span class="n">08</span><h2>Reproduction</h2></div>
      <pre><b># feed and dashboard</b>
python docs/check_feed.py
<b># regenerate this page and the codex</b>
python tools/build_codex_page.py
python tools/build_codex.py
<b># heavy runs on GitHub Actions (free on a public repo)</b>
gh workflow run bench.yml -f scripts="j36_hear_the_drum" -f repeats=3
gh workflow run xpv4.yml -f Ts="2048 4096 8192 8960" -f rerank=1
gh workflow run compress.yml -f model=LiquidAI/LFM3-1.7B
gh workflow run plato.yml -f D=256</pre>
      <p class="note">Every entry cites its report: <a href="feed.json" style="border-bottom:1.5px dashed">feed.json</a> is the source of truth, <a href="CODEX.md" style="border-bottom:1.5px dashed">CODEX.md</a> the text version, <a href="index.html" style="border-bottom:1.5px dashed">index.html</a> the live dashboard.</p>
    </section>
  </main>
</div>

<footer>
  <div class="inner">
    <span>measured, not assumed - every number comes from a run, a file read or an exact derivation.</span>
    <a class="btn" href="index.html">dashboard</a>
    <a class="btn alt" href="https://github.com/bahira/experiments">github</a>
  </div>
</footer>

<script>
const EXPS = __DATA__;
const state = {domain: "all", q: ""};
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function render(){
  const q = state.q.toLowerCase();
  const rows = EXPS.filter(e => (state.domain === "all" || e.domain === state.domain) &&
    (!q || (e.id + " " + e.title + " " + (e.metric||"") + " " + (e.detail||"")).toLowerCase().includes(q)));
  document.getElementById("cat").innerHTML = rows.map(e => `
    <article class="exp">
      <div class="top"><span class="id">${esc(e.id)}</span><span class="dom">${esc(e.domain||"")}</span>
        <span class="date">${esc(e.date||"")}</span></div>
      <h3>${esc(e.title)}</h3>
      <div class="metric">${esc(e.metric||"")}</div>
      <details><summary class="mono" style="cursor:pointer;font-size:11px;color:var(--muted)">detail</summary>
        <p class="detail">${esc(e.detail||"")}</p></details>
      <div class="rep">proof: <a href="${esc(e.report||"")}">${esc(e.report||"")}</a></div>
    </article>`).join("") || '<div class="exp">no match</div>';
}
document.querySelectorAll(".chip").forEach(c => c.addEventListener("click", () => {
  document.querySelectorAll(".chip").forEach(o => o.classList.toggle("on", o === c));
  state.domain = c.dataset.d; render();
}));
document.getElementById("q").addEventListener("input", e => { state.q = e.target.value; render(); });
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
