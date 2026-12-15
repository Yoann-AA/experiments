"""Build docs/CODEX.md - the complete, reusable codex of this project.

Sources of truth: docs/feed.json (experiments), docs/CONSOLIDATION-39-PAPERS.md
(audit layers 1-2), docs/bench/prompt-bench/PROMPT-BENCH-REAL2.md (persona bench),
docs/MUST-HAVES.md (roadmap). Regenerate with: python tools/build_codex.py
"""
import json
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
OUT = os.path.join(DOCS, "CODEX.md")

PROMPT_BENCH = """| variant | verified defects per run | mean | range |
|---|---|---|---|
| C (base) | 5, 9, 8 | 7.33 | 5-9 |
| V3 (+ calibration labels) | 8, 9, 6 | 7.67 | 6-9 |
| V4 (+ self-falsification) | 8, 9, 6 | 7.67 | 6-9 |
| V5 (+ internal consistency) | 8, 8, 5 | 7.00 | 5-8 |
| V6 (all combined) | 10, 9, 8 | 9.00 | 8-10 |
| **v1.2 (installed in AGENTS.md)** | 11, 10, 11 | 10.67 | 10-11 |
| **v1.2, n=6** | 11, 10, 11, 10, 11, 9 | **10.33** | **9-11** |

Clause ablation (each v1.2-only clause alone on the v1.1 base, 3 runs): W1 proof hierarchy 9.33,
W2 self-falsification 10.67, W3 subagent contract 10.00. Every clause alone beats the base and
the best v1.1 variant; W2's multiset equals v1.2's, so no clause ranking is established."""

KEY_NUMBERS = """| what | measured |
|---|---|
| XENO bf16 ratio, 3 LLMs | 0.6664 (Qwen2.5-0.5B) / 0.6673 (opt-125m) / 0.6651 (LFM3-1.7B) |
| XENO vs others, LFM3-1.7B (3457.2 MB) | XENO 0.6651 > lzma-9 0.7043 > ZipNN 0.7125 > zstd-19 0.7720 |
| XENO bf16 ratio, non-LLM dense sources | 0.629-0.686 (28 sources, 3 dtypes) |
| XENO ratio model (N-09) | ratio = P*(0.5 + H/16 + 0.0031 + 1.5p), all 11 sources within 0.0011 |
| raw fp16 through the bf16 codec | 1.0005 (not compressed - the codec is bf16-specific) |
| XPv4 speedup vs FP32 (B=16) | 1.0x (T=2048) -> 3.0x (T=8960), checks plateau at 2907 |
| XPv4 int8 hits vs FP32 (B=16) | 4/16 int8, 16/16 with top-K shortlist + exact rescore or FP32 rerank |"""

NEG = [
    "M-02: the fixed int8 probe reaches 16/16 but is never faster than int8, and K=16 fails 0/16 on a second dataset (rank 750-896)",
    "M-08 / N-05: the dual bound prunes more but gives no speed gain; materialized pruning is 6.8-16.6x SLOWER than brute force",
    "M-21 / J-31: no observable LES convergence, Richardson order negative or flipping sign between seeds",
    "MPPI (R-2 / J-19): 12-seed spread (~0.7) dwarfs any K effect; some seeds fail (-0.84)",
    "J-18: local KRR is ~10x worse than a trained MLP even when calibrated",
    "M-20: the registry's Heston +1.77 SE was one-seed noise (+0.06 SE over 4 seeds); a +4 SE bias exists only at 100 steps",
    "E8: XENO is worse than zstd on structured data (0.5103 vs 0.0138 on one-hot) and inflates to 1.2991 on a small tensor",
]

REPRO = """```powershell
python docs/check_feed.py                 # feed valid
python tools/build_codex.py               # regenerate this codex
python tools/build_compendium.py          # regenerate the shorter compendium
gh workflow run bench.yml -f scripts="j36_hear_the_drum" -f repeats=3
gh workflow run compress.yml -f model=LiquidAI/LFM3-1.7B
gh workflow run zipnn.yml -f model=LiquidAI/LFM3-1.7B
gh workflow run xpv4.yml -f Ts="2048 4096 8192 8960" -f rerank=1
gh workflow run plato.yml -f D=256
```"""


def main():
    feed = json.load(open(os.path.join(DOCS, "feed.json"), encoding="utf-8-sig"))
    exps = feed["experiments"]
    domains = feed["domains"]
    cons = open(os.path.join(DOCS, "CONSOLIDATION-39-PAPERS.md"), encoding="utf-8").read()
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    reports = sorted({e.get("report", "") for e in exps})

    L = []
    a = L.append
    a("# CODEX - bahira/experiments")
    a("")
    a(f"> Genere le {stamp} par `tools/build_codex.py` (sources : `docs/feed.json`,")
    a("> `docs/CONSOLIDATION-39-PAPERS.md`, `docs/bench/prompt-bench/PROMPT-BENCH-REAL2.md`,")
    a("> `docs/MUST-HAVES.md`). Pret a coller : chaque section est autonome.")
    a("")
    a("## Table des matieres")
    a("")
    for i, t in enumerate(["Ce que c'est", "Methodes et regles", "Etat", "Chiffres cles",
                          "Catalogue des experiences", "Consolidation et audit des specs",
                          "Benchmark du persona", "Resultats negatifs", "Limites", "Reproduction",
                          "Index des rapports"], 1):
        a(f"{i}. {t}")
    a("")
    a("## 1. Ce que c'est")
    a("")
    a("Un corpus d'experiences scientifiques et d'ingenierie - attention XPv4, compression XENO,")
    a("transfert latent Plato, retrieval, ML, finance, vision - reproduites et mesurees, plus un")
    a("codec de poids XENO et son banc contre zstd/lzma/ZipNN. Rien n'est affirme : chaque chiffre")
    a("vient d'un run, d'un fichier lu ou d'une derivation exacte, et pointe vers son rapport.")
    a("")
    a("## 2. Methodes et regles")
    a("")
    a("- Un item n'est « fait » que **mesure** : un chiffre, une commande, une preuve.")
    a("- Un speedup n'est cite qu'avec son invariant ; une optimisation n'est adoptee qu'apres")
    a("  mesure avant/apres repetee.")
    a("- Les resultats negatifs sont conserves. Un ecart a la spec est nomme, jamais masque.")
    a("- Les runs lourds tournent sur GitHub Actions ; le bot re-committe les sorties.")
    a("")
    a("## 3. Etat")
    a("")
    a(f"- {len(exps)} experiences au feed, {len(domains)} domaines, check_feed vert.")
    a("- Roadmap MUST-HAVES TOP 10 / TOP 25 / TOP 50 : clos (2026-12-15), plus une vague 2 de 10 suites.")
    a("- Issues GitHub : aucune ouverte. Consolidation des 39 papers : faite.")
    a("- Seul item de suivi local restant : `I-01` (compte OpenReview) - action humaine.")
    a("")
    a("## 4. Chiffres cles")
    a("")
    a(KEY_NUMBERS)
    a("")
    a("## 5. Catalogue des experiences")
    a("")
    for d in domains:
        es = [e for e in exps if e.get("domain") == d]
        if not es:
            continue
        a(f"### {d} ({len(es)})")
        a("")
        for e in es:
            a(f"- **{e['id']}** - {e['title']} - *{e.get('metric', '')}*")
            if e.get("detail"):
                a(f"  {e['detail']}")
            a(f"  Preuve : `docs/{e.get('report', '')}`.")
        a("")
    a("## 6. Consolidation et audit des specs")
    a("")
    a("Deux couches : (1) feed vs rapports sur 43 entrees J-* (9 defauts corriges) ;")
    a("(2) specs originales vs resultats livres sur 40 specs / 233 claims.")
    a("")
    a(cons)
    a("")
    a("### Reprise de R1 (2026-12-15, CI)")
    a("")
    a("Le rerank FP32 a T=4096, D=128 redonne **16/16 hits** a B=16 sur la CI (run")
    a("`49544958838`, `docs/bench/actions/xpv4_rerank_T4096.txt`, cos 1.000000) : le conflit")
    a("J-02 est tranche en faveur de `J02-int4-vs-int8.md:66` ; le 4/16 de")
    a("`J02-root-cause.md:51` est perime.")
    a("")
    a("## 7. Benchmark du persona")
    a("")
    a("Frozen audit input, verified defects per run (policy-dependent rows explained in the doc) :")
    a("")
    a(PROMPT_BENCH)
    a("")
    a("## 8. Resultats negatifs majeurs")
    a("")
    for n in NEG:
        a(f"- {n}")
    a("- Liste complete : `docs/NEGATIVE-RESULTS.md`.")
    a("")
    a("## 9. Limites")
    a("")
    a("- Machine de mesure : laptop 2 coeurs, 16 Go, sans GPU - les timings varient de 2-4x ;")
    a("  seuls les invariants deterministes (hits, ratios, exactitude, hashes) sont reproductibles.")
    a("- Les references de convergence ne sont pas des solutions exactes : elles sont nommees")
    a("  telles quelles dans chaque rapport.")
    a("- Les specs visent la pleine echelle ; les runs sont a echelle reduite - les verdicts de")
    a("  la couche 2 ne transferent pas a la pleine echelle.")
    a("")
    a("## 10. Reproduction")
    a("")
    a(REPRO)
    a("")
    a("## 11. Index des rapports")
    a("")
    for r in reports:
        if r:
            a(f"- `docs/{r}`")
    a("")

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print(f"wrote {OUT} ({len(L)} lines, {len(exps)} experiments, {len(reports)} reports)")


if __name__ == "__main__":
    main()
