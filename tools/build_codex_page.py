"""Build docs/codex.html - the showcase page (GitHub Pages).

Reads docs/feed.json for the catalogue and embeds the stable summary tables
(consolidation, spec audit, persona bench) kept here with their sources.
Regenerate with: python tools/build_codex_page.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")

DEFECTS = [
    ("J-51", "metric", "3e brut ecrit 0.01, le rapport donne -0.0080", "raw 0.34/0.06/-0.01/0.01"),
    ("J-51", "detail", "cause 'rank-128 limit' presentee comme etablie alors que le rapport la dit NON ETABLIE", "reformule en 'NOT established'"),
    ("J-19", "detail", "sweep 5 graines attribue a un txt qui contient desormais le run 12 graines", "ecarts-types retires (plus archives)"),
    ("J-35", "detail", "'58 named knots' faux : 58 noeuds dont 4 nommes", "58 knots (4 named, 8 I, 6 Ix2, 40 random)"),
    ("J-07", "detail", "plage de stockage 7-1024x, la table va de 2.6x (r=32) a 1024x", "2.6-1024x; 7x at r=16"),
    ("J-11", "detail", "hypothese ('missing joint ALS') presentee comme un fait", "prefixe 'hypothesis:'"),
    ("J-22", "detail", "chiffres du round-2 attribues a J22-scaleup.md qui ne les contient pas", "pointeur vers PROMPT-BENCH-REAL2.md"),
    ("J-24", "detail", "'conserved ~1e-13' alors que la derive mesuree est 5.95e-13", "drift 5.95e-13 / 1.82e-14"),
    ("J-37", "metric", "L_inf<=7e-7 etiquete CPU, c'est une valeur T4 RMSNorm (CPU max 1.91e-12)", "1.91e-12 CPU (7.2e-7 T4)"),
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
    ("v1.2 (installee)", 10.33, "9-11", True),
]

NEGS = [
    ("M-02", "Probe int8 exacte", "16/16 hits mais jamais plus rapide que l'int8 ; K=16 echoue 0/16 sur un 2e jeu de donnees (rang 750-896)."),
    ("M-08 / N-05", "Borne duale et noyau elague", "0 faux negatif, mais le noyau elague materialise est 6.8-16.6x PLUS LENT que la brute : la borne coute plus qu'elle ne rapporte."),
    ("M-21 / J-31", "Convergence LES", "Erreur non monotone sur 5 graines (n=64 pire que n=32), ordre de Richardson negatif ou changeant de signe."),
    ("R-2 / J-19", "MPPI CartPole", "A 12 graines l'ecart-type (~0.7) vaut 3x l'effet de K (0.2) : plus de rollouts n'aide pas de facon fiable."),
    ("M-20", "Biais Heston", "Le +1.77 SE du registre n'est pas un biais : +0.06 SE sur 4 graines a 400 pas. Un biais +4 SE existe seulement a 100 pas."),
    ("E8", "Ratio XENO", "Sur donnees structurees XENO perd contre zstd (0.5103 vs 0.0138) et grossit sur un petit tenseur (1.2991) ; fp16 brut non compresse (1.0005)."),
    ("J-18", "KRR locale", "Environ 10x pire qu'un MLP entraine, meme calibree."),
]

LIMITS = [
    "Machine : laptop 2 coeurs, 16 Go, sans GPU - les timings varient de 2 a 4x ; seuls les invariants deterministes (hits, ratios, exactitude, hashes) sont reproductibles.",
    "Les references de convergence ne sont pas des solutions exactes : elles sont nommees telles quelles dans chaque rapport.",
    "Les specs visent la pleine echelle ; les runs sont a echelle reduite - les verdicts ne transferent pas a la pleine echelle.",
    "Les ratios ZipNN dependent de la version et de la config, donnees avec chaque chiffre.",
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
<html lang="fr">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>codex · experiments</title>
<meta name="description" content="Le codex complet : 93 experiences mesurees, la consolidation des 39 papers, l'audit des specs, le benchmark du persona." />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700;900&family=Archivo:ital,wght@0,400;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  :root{
    --paper:#FFF4E6; --white:#FFFDF7; --ink:#111111; --muted:#5c564d;
    --lime:#D7FF3E; --pink:#FF3D9A; --blue:#3D5AFF; --orange:#FF5C1A;
    --mono:"JetBrains Mono",ui-monospace,Consolas,monospace;
    --sans:"Archivo",system-ui,sans-serif;
    --disp:"Unbounded",var(--sans);
  }
  *{box-sizing:border-box}
  html{scroll-behavior:smooth}
  body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);-webkit-font-smoothing:antialiased}
  body::after{content:"";position:fixed;inset:0;pointer-events:none;z-index:300;opacity:.6;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)' opacity='0.06'/%3E%3C/svg%3E")}
  a{color:inherit;text-decoration:none}
  ::selection{background:var(--lime)}
  .mono{font-family:var(--mono)}

  header{position:sticky;top:0;z-index:100;background:var(--paper);border-bottom:3px solid var(--ink)}
  .bar{display:flex;align-items:center;gap:18px;height:58px;max-width:1280px;margin:0 auto;padding:0 20px}
  .brand{display:flex;align-items:center;gap:11px;font-family:var(--disp);font-weight:900;font-size:14px;text-transform:uppercase;letter-spacing:-.02em}
  .brand .mark{width:15px;height:15px;background:var(--pink);border:3px solid var(--ink);transform:rotate(45deg);flex:none}
  .nav{margin-left:auto;display:flex;gap:4px;font-family:var(--mono);font-size:11.5px;text-transform:uppercase;letter-spacing:.06em}
  .nav a{padding:6px 10px;border:2px solid transparent}
  .nav a:hover,.nav a.on{border-color:var(--ink);background:var(--lime)}

  .layout{max-width:1280px;margin:0 auto;padding:0 20px;display:grid;grid-template-columns:210px 1fr;gap:44px}
  @media (max-width:900px){.layout{grid-template-columns:1fr}.toc{display:none}}

  .toc{position:sticky;top:90px;align-self:start;padding:26px 0;font-family:var(--mono);font-size:12px}
  .toc .t{font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin-bottom:12px}
  .toc a{display:flex;gap:10px;padding:7px 0;border-bottom:1px dashed #d6cec0}
  .toc a b{color:var(--pink)}
  .toc a:hover{background:var(--lime)}

  main{padding:34px 0 80px;min-width:0}
  .hero{padding:26px 0 8px;border-bottom:3px solid var(--ink);margin-bottom:30px}
  .kick{font-family:var(--mono);font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);margin:0 0 14px}
  h1{font-family:var(--disp);font-weight:900;font-size:clamp(52px,9vw,120px);line-height:.92;letter-spacing:-.045em;margin:0 0 20px}
  h1 .hl{display:inline-block;background:var(--pink);color:var(--white);border:4px solid var(--ink);box-shadow:8px 8px 0 var(--ink);padding:0 .06em;transform:rotate(-1.4deg)}
  .lede{max-width:640px;font-size:16.5px;line-height:1.55;margin:0 0 26px}
  .stats{display:flex;flex-wrap:wrap;border:3px solid var(--ink);background:var(--white);box-shadow:8px 8px 0 var(--ink);margin-bottom:26px}
  .stat{flex:1 1 120px;padding:14px 18px;border-right:3px solid var(--ink)}
  .stat:last-child{border-right:0}
  .stat .n{font-family:var(--disp);font-weight:900;font-size:clamp(26px,4vw,40px);line-height:1}
  .stat .l{font-family:var(--mono);font-size:10px;text-transform:uppercase;letter-spacing:.14em;margin-top:8px;color:var(--muted)}

  section{padding:34px 0 6px;border-bottom:2px solid var(--ink)}
  section:last-of-type{border-bottom:0}
  .chapter{display:flex;align-items:baseline;gap:14px;margin:0 0 18px}
  .chapter .n{font-family:var(--mono);font-weight:700;font-size:12px;background:var(--ink);color:var(--lime);padding:3px 9px}
  h2{font-family:var(--disp);font-weight:900;font-size:clamp(24px,3.4vw,40px);letter-spacing:-.03em;margin:0}
  .note{font-family:var(--mono);font-size:11.5px;color:var(--muted);margin:0 0 20px;line-height:1.6}
  .note b{color:var(--ink)}
  p.body{font-size:15px;line-height:1.6;max-width:760px}

  table{width:100%;border-collapse:collapse;background:var(--white);border:3px solid var(--ink);box-shadow:6px 6px 0 var(--ink);margin:0 0 22px;font-size:13.5px}
  th,td{text-align:left;padding:8px 11px;border-bottom:1.5px solid #d6cec0;vertical-align:top}
  th{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.08em;background:var(--paper);border-bottom:2px solid var(--ink)}
  tr:last-child td{border-bottom:0}
  td.id{font-family:var(--mono);font-weight:700;white-space:nowrap}
  td.num{font-family:var(--mono);font-weight:700}
  td.muted{color:var(--muted)}
  td.ok{color:#15803d;font-weight:700}
  td.bad{color:#dc2626;font-weight:700}
  tr.hl td{background:var(--lime)}

  .bar-stack{display:flex;height:34px;border:3px solid var(--ink);margin:0 0 8px;box-shadow:6px 6px 0 var(--ink)}
  .bar-stack div{display:grid;place-items:center;font-family:var(--mono);font-size:10.5px;font-weight:700;overflow:hidden;white-space:nowrap}
  .b-a{background:var(--lime)} .b-d{background:var(--blue);color:var(--white)} .b-nd{background:var(--pink);color:var(--white)} .b-u{background:#e7e0d4}
  .legend{display:flex;flex-wrap:wrap;gap:14px;font-family:var(--mono);font-size:11px;margin:0 0 22px}
  .legend i{display:inline-block;width:11px;height:11px;border:2px solid var(--ink);margin-right:5px;vertical-align:-1px}

  .controls{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
  .chip{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;padding:5px 10px;border:2px solid var(--ink);background:var(--white);cursor:pointer;box-shadow:3px 3px 0 var(--ink)}
  .chip b{font-weight:700}
  .chip.on{background:var(--ink);color:var(--lime);box-shadow:3px 3px 0 var(--pink)}
  .search{border:2px solid var(--ink);background:var(--white);box-shadow:3px 3px 0 var(--ink);padding:4px 10px;font-family:var(--mono);font-size:12px;outline:0;width:210px}

  .cat{display:grid;gap:12px}
  .exp{border:2.5px solid var(--ink);background:var(--white);padding:13px 15px;box-shadow:4px 4px 0 var(--ink)}
  .exp .top{display:flex;flex-wrap:wrap;align-items:center;gap:9px;margin-bottom:6px}
  .exp .id{font-family:var(--mono);font-weight:700;font-size:11.5px;background:var(--ink);color:var(--lime);padding:2px 7px}
  .exp .dom{font-family:var(--mono);font-size:9.5px;text-transform:uppercase;letter-spacing:.08em;border:1.5px solid var(--ink);padding:1px 6px}
  .exp .date{font-family:var(--mono);font-size:10px;color:var(--muted);margin-left:auto}
  .exp h3{margin:0 0 5px;font-size:15px;letter-spacing:-.01em}
  .exp .metric{font-family:var(--mono);font-size:12px;background:var(--paper);border-left:4px solid var(--pink);padding:4px 8px;margin:0 0 7px}
  .exp .detail{font-size:13.5px;line-height:1.5;color:#33302b;margin:0 0 7px}
  .exp .rep{font-family:var(--mono);font-size:11px;color:var(--muted)}
  .exp .rep a{border-bottom:1.5px dashed var(--muted)}
  .exp .rep a:hover{background:var(--lime);color:var(--ink)}

  .neg{border:2.5px solid var(--ink);background:var(--white);padding:12px 15px;box-shadow:4px 4px 0 var(--ink);margin-bottom:10px}
  .neg h4{margin:0 0 5px;font-size:14px}
  .neg h4 span{font-family:var(--mono);font-size:11px;background:var(--pink);color:var(--white);padding:1px 7px;margin-right:7px}
  .neg p{margin:0;font-size:13.5px;line-height:1.5}

  ul.limits{font-size:14px;line-height:1.6;padding-left:20px;margin:0 0 22px}
  pre{background:var(--ink);color:#e8e4dc;font-family:var(--mono);font-size:12.5px;line-height:1.7;padding:18px 20px;border:3px solid var(--ink);box-shadow:6px 6px 0 var(--lime);overflow-x:auto;margin:0 0 24px}
  pre b{color:var(--lime);font-weight:400}

  footer{margin-top:60px;background:var(--ink);color:var(--paper);padding:34px 0}
  footer .inner{max-width:1280px;margin:0 auto;padding:0 20px;display:flex;flex-wrap:wrap;gap:20px;align-items:center;font-family:var(--mono);font-size:11.5px}
  footer .inner span{flex:1 1 300px;color:#b9b2a6}
  footer .btn{font-weight:700;text-transform:uppercase;letter-spacing:.06em;padding:9px 14px;background:var(--lime);color:var(--ink);border:2px solid var(--lime)}
  footer .btn.alt{background:transparent;color:var(--lime)}
  footer .btn:hover{background:var(--pink);border-color:var(--pink);color:var(--white)}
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
    <div class="t">Chapitres</div>
    <a href="#c1"><b>01</b> Chiffres cles</a>
    <a href="#c2"><b>02</b> Catalogue</a>
    <a href="#c3"><b>03</b> Consolidation</a>
    <a href="#c4"><b>04</b> Audit des specs</a>
    <a href="#c5"><b>05</b> Persona</a>
    <a href="#c6"><b>06</b> Negatifs</a>
    <a href="#c7"><b>07</b> Limites</a>
    <a href="#c8"><b>08</b> Reproduction</a>
  </aside>

  <main>
    <div class="hero">
      <p class="kick">bahira/experiments · ledger reproductible</p>
      <h1>LE <span class="hl">CODEX</span></h1>
      <p class="lede">Tout ce qui a ete mesure dans ce depot, en un document : le catalogue complet des experiences, la consolidation des 39 papers, l'audit des specs originales contre les resultats livres, et le benchmark du persona. Chaque chiffre pointe vers son rapport de preuve.</p>
      <div class="stats">
        <div class="stat"><div class="n">__NEXP__</div><div class="l">experiences</div></div>
        <div class="stat"><div class="n">__NDOM__</div><div class="l">domaines</div></div>
        <div class="stat"><div class="n">__NREP__</div><div class="l">rapports</div></div>
        <div class="stat"><div class="n">__NDEF__</div><div class="l">defauts corriges</div></div>
      </div>
    </div>

    <section id="c1">
      <div class="chapter"><span class="n">01</span><h2>Chiffres cles</h2></div>
      <table>
        <tr><th>quoi</th><th>mesure</th></tr>
        <tr><td>Ratio XENO bf16, 3 LLM</td><td class="num">0.6664 / 0.6673 / 0.6651</td></tr>
        <tr><td>XENO vs autres, LFM3-1.7B (3457 MB)</td><td>XENO 0.6651 &gt; lzma 0.7043 &gt; ZipNN 0.7125 &gt; zstd 0.7720</td></tr>
        <tr><td>Modele analytique du ratio</td><td class="num">ratio = P*(0.5 + H/16 + 0.0031 + 1.5p), 11 sources a 0.0011 pres</td></tr>
        <tr><td>XPv4 speedup vs FP32 (B=16)</td><td class="num">1.0x (T=2048) -> 3.0x (T=8960)</td></tr>
        <tr><td>SHARP-P 30 qubits</td><td class="num">2^30 etats en 29.5 s, Z a 6e-16 pres</td></tr>
        <tr><td>Twin selectivity 1M cles</td><td class="num">lambda = brute a 0 ulp, x10.6-12.8</td></tr>
        <tr><td>Persona v1.2</td><td class="num">10.33 [9-11] defauts verifies (n=6)</td></tr>
      </table>
    </section>

    <section id="c2">
      <div class="chapter"><span class="n">02</span><h2>Catalogue des experiences</h2></div>
      <p class="note"><b>__NEXP__</b> entrees, chacune avec son domaine, sa metrique et son rapport de preuve. Filtre par domaine ou cherche un mot ; &laquo; detail &raquo; deplie l'explication complete de l'entree.</p>
      <div class="controls">
        <button class="chip on" data-d="all">tous</button>
        __CHIPS__
        <input class="search" id="q" placeholder="chercher..." />
      </div>
      <div class="cat" id="cat"></div>
    </section>

    <section id="c3">
      <div class="chapter"><span class="n">03</span><h2>Consolidation des 39 papers</h2></div>
      <p class="note">Chaque entree J-* comparee a son rapport par un swarm de 6 parts non chevauchantes : chaque nombre du feed doit exister dans le rapport cite. <b>__NDEF__ defauts</b> sur ~350 claims verifiees - tous corriges. Aucun nombre fabrique : ce sont des attributions, libelles et causes non etablies.</p>
      <table>
        <tr><th>entree</th><th>champ</th><th>defaut constate</th><th>correction appliquee</th></tr>
        __CONS_ROWS__
      </table>
      <p class="note">Residus documentes : le conflit inter-rapports J-02 a ete tranche par la CI (rerank 16/16) ; le &laquo; best KRR &raquo; de J-18 reste contradictoire entre deux rapports ; arrondis non verbatim.</p>
    </section>

    <section id="c4">
      <div class="chapter"><span class="n">04</span><h2>Audit des specs originales</h2></div>
      <p class="note">40 specs de papers confrontees aux resultats livres, 5 parts : <b>__SPEC_TOT__ claims</b>. Les specs visent la pleine echelle, les runs sont a echelle reduite sur un laptop - l'ecart est mesure, pas masque.</p>
      <div class="bar-stack">
        <div class="b-a" style="width:__BAR_A__">atteinte __SPEC_A__</div>
        <div class="b-d" style="width:__BAR_D__">ecart doc. __SPEC_D__</div>
        <div class="b-nd" style="width:__BAR_ND__">NON doc. __SPEC_ND__</div>
        <div class="b-u" style="width:__BAR_U__">non teste __SPEC_U__</div>
      </div>
      <div class="legend"><span><i style="background:var(--lime)"></i>cible atteinte</span><span><i style="background:var(--blue)"></i>ecart documente</span><span><i style="background:var(--pink)"></i>ecart NON documente</span><span><i style="background:#e7e0d4"></i>non teste</span></div>
      <table>
        <tr><th>part</th><th>claims</th><th>atteinte</th><th>ecart doc.</th><th>ecart NON doc.</th><th>non teste</th></tr>
        __SPEC_ROWS__
        <tr><th>total</th><th>__SPEC_TOT__</th><th>__SPEC_A__</th><th>__SPEC_D__</th><th>__SPEC_ND__</th><th>__SPEC_U__</th></tr>
      </table>
      <p class="note">Les 6 ecarts silencieux : Kessler/3-body/Heston/DP-oracle mesurent une propriete voisine de la cible numerique de la spec, J-17 change N et D sans commentaire, et la substitution d'estimateur Ricci est marquee TRUE sans reserve. Les 109 non testes sont surtout les echelles annoncees par les specs (1M, 2^128, 2^30), le GPU et les sanitizers.</p>
    </section>

    <section id="c5">
      <div class="chapter"><span class="n">05</span><h2>Benchmark du persona</h2></div>
      <p class="note">Audit repeté d'un feed fige : nombre de defauts reellement trouves par run. v1.2 est la version installee ; son intervalle ne chevauche pas celui du prompt de base.</p>
      <table>
        <tr><th>variante</th><th>moyenne</th><th>plage</th></tr>
        __PERSONA_ROWS__
      </table>
      <p class="note">Ablation des clauses de v1.2 (3 runs chacune) : W1 hierarchie de preuve 9.33, W2 auto-falsification 10.67, W3 contrat sous-agent 10.00 - chaque clause seule bat la base et la meilleure variante v1.1, donc pas de classement entre clauses etabli.</p>
    </section>

    <section id="c6">
      <div class="chapter"><span class="n">06</span><h2>Resultats negatifs conserves</h2></div>
      <p class="note">Un negatif mesure vaut un positif : il ferme une direction avec preuve.</p>
      __NEG_CARDS__
    </section>

    <section id="c7">
      <div class="chapter"><span class="n">07</span><h2>Limites</h2></div>
      <ul class="limits">__LIMITS__</ul>
    </section>

    <section id="c8">
      <div class="chapter"><span class="n">08</span><h2>Reproduction</h2></div>
      <pre><b># feed et dashboard</b>
python docs/check_feed.py
<b># regenerer cette page et le codex</b>
python tools/build_codex_page.py
python tools/build_codex.py
<b># runs lourds sur GitHub Actions (gratuit sur repo public)</b>
gh workflow run bench.yml -f scripts="j36_hear_the_drum" -f repeats=3
gh workflow run xpv4.yml -f Ts="2048 4096 8192 8960" -f rerank=1
gh workflow run compress.yml -f model=LiquidAI/LFM3-1.7B
gh workflow run plato.yml -f D=256</pre>
      <p class="note">Chaque entree cite son rapport : <a href="feed.json" style="border-bottom:1.5px dashed">feed.json</a> est la source de verite, <a href="CODEX.md" style="border-bottom:1.5px dashed">CODEX.md</a> la version texte, <a href="index.html" style="border-bottom:1.5px dashed">index.html</a> le dashboard vivant.</p>
    </section>
  </main>
</div>

<footer>
  <div class="inner">
    <span>mesure, pas affirme - chaque chiffre vient d'un run, d'un fichier lu ou d'une derivation exacte.</span>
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
      <div class="rep">preuve : <a href="${esc(e.report||"")}">${esc(e.report||"")}</a></div>
    </article>`).join("") || '<div class="exp">aucun resultat</div>';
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
