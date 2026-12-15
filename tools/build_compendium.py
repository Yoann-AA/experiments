"""Build docs/COMPENDIUM.md - one document for everything done in this repo.

The experiment catalogue is generated from docs/feed.json (the source of
truth); the session log and the limits are static text kept here so the whole
document is reproducible with: python tools/build_compendium.py
"""
import json
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
FEED = os.path.join(DOCS, "feed.json")
OUT = os.path.join(DOCS, "COMPENDIUM.md")

SESSION = [
    ("M-06", "Plato sur vrais hidden states Qwen, D=64/128/256",
     "PASS : s=1.84983/1.85009/1.84997 (vrai 1.85), cos(adjoint) 0.999991-0.999993, 0 borne violee ; mode synthetique inchange",
     "2ecd803", "M06-plato-real-dims.md"),
    ("M-07", "XPv4 a contexte long sur la CI (T=2048/4096/8192/8960)",
     "hits et cos invariants en T (1/1, 2/8, 4/16) ; speedup FP32 B=16 : 1.0x -> 1.4x -> 2.7x -> 3.0x (checks plafonnes a 2907)",
     "7ba3012", "M07-long-context-actions.md"),
    ("M-08", "J-03 borne duale (ellipsoide) vs balle",
     "0 faux negatif sur 108 runs ; a delta=1e-2, 82.6 % de blocs ouverts vs 93.7 % (balle) ; pas uniformement plus serree (1/27) ; pas de gain de vitesse",
     "f7d8e4d", "J03-dual-bound.md"),
    ("M-09", "Dashboard complet",
     "34 entrees ajoutees, 48 -> 86 experiences, check_feed vert, aucun rapport de mesure orphelin",
     "619331c", "M09-feed-completeness.md"),
    ("M-02", "Probe int8 exacte (shortlist top-K + rescore exact)",
     "16/16 hits a B=16 (contre 4/16) mais jamais plus rapide que l'int8 (+0-12 %) : critere de vitesse NON rempli ; exactitude empirique (rang pire 10-11), pas une preuve pire-cas",
     "5b889a8", "M02-int8-probe.md"),
    ("M-20", "Biais Heston : reel ou bruit de graine ?",
     "400 pas, 4 graines : +0.06 SE (le +1.77 SE du registre = bruit d'une graine) ; 100 pas : biais systematique +4.0 SE (+0.0077), coherent avec O(dt)",
     "ba68212", "M20-heston-bias.md"),
    ("M-21", "J-31 LES : 3 sous-grilles vs reference fine",
     "pas de convergence monotone (n=64 pire que n=32, ordre Richardson change de signe entre graines) ; resultat negatif honnete, la reference n=256 n'est pas un DNS converge",
     "eb6fa88", "M21-les-subgrids.md"),
    ("M-23 / #16", "XENO vs ZipNN sur LFM3-1.7B (Llama-3 substitue, licence HF)",
     "XENO 0.6651 vs lzma 0.7043, ZipNN 0.7125, zstd 0.7720 (3457.2 MB) ; bit-exact ; 566.7 vs 274.2 MB/s ; ratio stable sur 3 modeles (0.6664/0.6673/0.6651)",
     "b4b119b", "LFM3-xeno-vs-zipnn.md"),
    ("Prompt bench", "Persona SENTINEL-APEX : v1.2 mesuree meilleure",
     "v1.2 moyenne 10.67 defauts verifies (n=3) vs 9.00 meilleure variante v1.1 et 7.33 base ; chaque clause seule 9.3-10.7 -> gain de formulation, pas d'une clause ; v1.2 installee dans AGENTS.md",
     "3ff4136", "bench/prompt-bench/PROMPT-BENCH-REAL2.md"),
    ("E8 / N-09", "Ratio XENO bf16 ~2/3 : mesure puis derivation",
     "dense/high-entropy 0.629-0.686 (3 LLM 0.6651-0.6673) ; fp16 brut non compresse (1.0005) ; modele analytique ratio = P*(0.5 + H/16 + 0.0031 + 1.5p), predit les 11 sources a 0.0011 pres, plancher 0.50311, inflation via padding P=1.741",
     "5bd3cda", "E8-ratio-invariance.md"),
    ("N-06", "M-02 sur un second jeu de donnees",
     "K=16 ECHOUE 0/16 (rang int8 du vrai max 750-896) ; K=2048+ redonne 16/16 : l'exactitude de M-02 etait propre au premier jeu, le mode d'echec est maintenant observe",
     "cf15ae6", "M02-int8-probe.md"),
    ("N-10", "RK4(5) adaptatif au pericentre (j23)",
     "e=0.99 : fermeture 1.15e-07 vs 1.42e-01 fixe a ~6x moins d'evaluations ; depend de la tolerance ; pas uniformement meilleur (e=0.3 le fixe gagne) ; defaut inchange",
     "fbaac00", "M40-j23-orbits.md"),
]

LIMITS = [
    "Machine de mesure : laptop 2 coeurs, 16 Go, sans GPU - les **timings** varient de 2-4x selon la charge ; seuls les invariants deterministes (hits, ratios, exactitude, hashes) sont reproductibles.",
    "Les runs lourds passent par GitHub Actions (bench.yml, compress.yml, zipnn.yml, xpv4.yml, plato.yml) ; les resultats sont re-committes par le bot dans docs/bench/actions/.",
    "Les references de convergence (LES, Heston, MPPI) ne sont pas des solutions exactes : elles sont nommees telles quelles dans chaque rapport.",
    "Les ratios ZipNN dependent de la version/config (0.5.4 source vs wheel officiel 0.1.1) : la config de chaque chiffre est donnee avec le chiffre.",
    "Les resultats negatifs sont conserves (voir NEGATIVE-RESULTS.md) : non-monotonie MPPI, pas de gain de vitesse M-02/M-08, pas de convergence M-21, biais Heston, etc.",
]

REPRO = """```powershell
# Feed / dashboard
python docs/check_feed.py

# Un script scientifique sur la CI
gh workflow run bench.yml -f scripts="j36_hear_the_drum" -f repeats=3

# Compression XENO vs zstd/lzma sur un checkpoint HF
gh workflow run compress.yml -f model=LiquidAI/LFM3-1.7B

# Baseline ZipNN sur le meme checkpoint
gh workflow run zipnn.yml -f model=LiquidAI/LFM3-1.7B

# Courbe XPv4 vs T (donnees reelles Qwen)
gh workflow run xpv4.yml -f Ts="2048 4096 8192 8960"

# Plato a une dimension D
gh workflow run plato.yml -f D=256

# Recompiler ce compendium
python tools/build_compendium.py
```"""


def main():
    with open(FEED, encoding="utf-8-sig") as f:
        feed = json.load(f)
    exps = feed["experiments"]
    domains = feed["domains"]
    by_dom = {d: [e for e in exps if e.get("domain") == d] for d in domains}
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    L = []
    L.append("# Compendium - bahira/experiments")
    L.append("")
    L.append(f"> Genere le {stamp} par `tools/build_compendium.py` depuis `docs/feed.json`")
    L.append("> (source de verite). Chaque entree du catalogue renvoie a son rapport de")
    L.append("> preuve dans `docs/`. Le detail du roadmap est dans `docs/MUST-HAVES.md`.")
    L.append("")
    L.append("## 1. Ce que c'est")
    L.append("")
    L.append("Un corpus d'experiences scientifiques et d'ingenierie - attention XPv4, compression")
    L.append("XENO, transfert latent Plato, retrieval, ML - reproduites et mesurees, plus un codec")
    L.append("de poids XENO et son banc contre zstd/lzma/ZipNN. Rien n'est affirme : chaque chiffre")
    L.append("vient d'un run, d'un fichier lu ou d'une derivation exacte, et pointe vers son rapport.")
    L.append("")
    L.append("## 2. Methode et regles")
    L.append("")
    L.append("- Un item n'est « fait » que **mesure** : un chiffre, une commande, une preuve.")
    L.append("- Un speedup n'est cite qu'avec son invariant ; une optimisation n'est adoptee")
    L.append("  qu'apres mesure avant/apres repetee.")
    L.append("- Les resultats negatifs sont conserves.")
    L.append("- Les runs lourds tournent sur GitHub Actions ; le bot re-committe les sorties.")
    L.append("")
    L.append("## 3. Ou on en est")
    L.append("")
    L.append(f"- **{len(exps)} experiences** dans le feed, {len(domains)} domaines, check_feed vert.")
    L.append("- Roadmap MUST-HAVES **TOP 10 / TOP 25 / TOP 50 : tous clos** (2026-12-15).")
    L.append("- Issues GitHub : **aucune ouverte** (#1 et #16 fermees).")
    L.append("- Le seul item de suivi local restant est `I-01` (compte OpenReview) : action humaine.")
    L.append("")
    L.append("| domaine | experiences |")
    L.append("|---|---:|")
    for d in domains:
        L.append(f"| {d} | {len(by_dom[d])} |")
    L.append("")
    L.append("## 4. Catalogue des experiences (par domaine)")
    L.append("")
    for d in domains:
        if not by_dom[d]:
            continue
        L.append(f"### {d} ({len(by_dom[d])})")
        L.append("")
        for e in by_dom[d]:
            L.append(f"- **{e['id']}** - {e['title']}. *{e.get('metric', '')}*. ")
            det = e.get("detail", "")
            if det:
                L.append(f"  {det}")
            L.append(f"  Preuve : `docs/{e.get('report', '')}` ({e.get('date', '')}).")
        L.append("")
    L.append("## 5. Resultats negatifs majeurs (conserves)")
    L.append("")
    L.append("- M-02 : la probe int8 corrigee atteint 16/16 mais n'est **jamais plus rapide** que l'int8.")
    L.append("- M-08 : la borne duale n'apporte **aucun gain de vitesse** mesure et n'est pas uniformement plus serree.")
    L.append("- M-21 / J-31 : **pas de convergence** LES observable, ordre Richardson negatif ou changeant de signe.")
    L.append("- MPPI (R-2 / J-19) : la dispersion entre graines **ecrase tout effet de K** ; certains seeds echouent (-0.8).")
    L.append("- J-18 : la KRR locale, meme calibree, est ~10x pire qu'un MLP entraine.")
    L.append("- M-20 : le +1.77 SE du registre Heston n'est **pas un biais** - c'est le bruit d'une graine.")
    L.append("- Liste complete : `docs/NEGATIVE-RESULTS.md`.")
    L.append("")
    L.append("## 6. Derniere session (2026-12-15)")
    L.append("")
    L.append("| item | sujet | resultat mesure | commit | preuve |")
    L.append("|---|---|---|---|---|")
    for it in SESSION:
        L.append(f"| {it[0]} | {it[1]} | {it[2]} | `{it[3]}` | `docs/{it[4]}` |")
    L.append("")
    L.append("## 7. Limites et risques residuels")
    L.append("")
    for lim in LIMITS:
        L.append(f"- {lim}")
    L.append("")
    L.append("## 8. Reproduction")
    L.append("")
    L.append(REPRO)
    L.append("")

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print(f"wrote {OUT} ({len(L)} lines, {len(exps)} experiments)")


if __name__ == "__main__":
    main()
