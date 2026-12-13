# Résultats négatifs et non reproduits

Consolidation des résultats que les sources qualifient de négatifs, non reproduits ou partiels. Extraits uniquement de `docs/bench/*.md`, `docs/goal/*.md` et `roadmap/ISSUES.md` : aucun chiffre n'est recalculé ni arrondi autrement, ils sont recopiés tels quels, avec le séparateur décimal d'origine (point ou virgule).

« partiel » = le cœur mesuré tient, mais une partie du claim échoue, n'est pas reproduite ou n'est pas vérifiable à cette échelle ; cela ne change pas le statut du registre. « non reproduit » = le chiffre du papier n'a pas été retrouvé.

---

## J-02 · XPv4

- **Claim testé :** l'argmax renvoyé par XPv4 est toujours correct (hits = argmax XPv4 == brute-force FP32), y compris à contexte long.
- **Mesuré à la place :** sur vraies Q,K,V Qwen2.5-0.5B (T=4096, D=128 = concat de 2 têtes) : int8 `1/1`, `2/8`, `4/16` (B=1/8/16), inchangé à DSCALE=100 et 1000 ; int4 `0/1`, `0/8`, `0/16` ; sonde FP32 `1/1`, `8/8`, `16/16` (speedup B=16 `3.5x`). À T=8960 : int8 `4/16`, FP32 `16/16` (speedup `31.5x` / `30.5x`). Tête native 64-d : int8 `0/16`, FP32 `16/16`, pages ouvertes `100%`. Trois documents rapportent `16/16` avec sonde FP32 ; le registre du 2026-12-13 note : « 4/16 int8, 4/16 probe FP32 — le 16/16 du rapport n'est pas reproductible ».
- **Verdict :** partiel. Le 16/16 FP32 était contredit par le registre ; **résolu le 2026-12-13** : l'élection finale comparait le score exact au `m_best` int8 surestimé (bug corrigé dans I-09). Avec `XP_FP32_RERANK` : `1/1`, `8/8`, `16/16` (5.6x vs FP32, dlogZ `6e-5`). Le chemin int8 pur reste `4/16`.
- **Preuve :** `docs/goal/I-09-xpv4-real-data.md`, `docs/goal/G-2-xpv4-longer-context.md`, `docs/goal/J-02-selfimpl.md`, `roadmap/ISSUES.md`.

## J-03 · XPv4-EXACT-FACTORIZED

- **Claim testé :** l'élagage par borne de XPv4 donne un gain utilisable tout en restant exact.
- **Mesuré à la place :** baseline exacte, `100.0%` de blocs ouverts (d=8 et 64, B=64) et `96.7%` (d=16, B=8). Score cutoff : `2.2%`–`47.2%` de blocs ouverts, erreur relative `2.67e+00` à `5.62e-03`, toutes les lignes `REJECT`. Borne oracle : `0.0%`–`0.1%` ouverts, erreur `4.65e+01`, `6.97e+01`, `2.32e+01`. Budget cutoff à `delta_cut = 1` : `93.0%`–`99.5%` ouverts, erreur `1.11e-07` à `1.13e-04`.
- **Verdict :** négatif.
- **Preuve :** `docs/bench/J03-improve.md` ; `docs/goal/PLAN-FEASIBLE.md` (F2) ; `roadmap/ISSUES.md` (J-03).

## J-06 · XENO-FMM-64D

- **Claim testé :** le FMM accélère la somme directe.
- **Mesuré à la place :** `5.6x` à D=2, `1.0x` à D=64.
- **Verdict :** partiel (aucun gain à D=64).
- **Preuve :** `roadmap/ISSUES.md` (J-06, statut M).

## J-11 · Greedy Rank-1 CP Tensor 1M

- **Claim testé :** la reconstruction CP rang-1 gloutonne approche le tenseur.
- **Mesuré à la place :** « monotone, suboptimal » (aucun autre chiffre dans les sources).
- **Verdict :** partiel.
- **Preuve :** `roadmap/ISSUES.md` (J-11, statut M).

## J-16 · RADIANCE

- **Claim testé :** élagage certifié `e^-28` avec `6.297%` de chunks ouverts en moyenne (et `6.05e-08` d'erreur RGB vs oracle).
- **Mesuré à la place :** exactitude `2.2e-16`, écart certifié `-47` (règle : `-28`), runs bit-identiques, mais `48.4%` de blocs ouverts (papier : `6.3%`).
- **Verdict :** partiel.
- **Preuve :** `docs/goal/PLAN.md` (M3) ; `docs/goal/J-16-spec.md`.

## J-18 · Zero-Epoch Local KRR

- **Claim testé :** la KRR locale sans époque égale ou bat une sonde entraînée.
- **Mesuré à la place :** « MLP 10x meilleur à tout réglage ».
- **Verdict :** négatif.
- **Preuve :** `roadmap/ISSUES.md` (J-18, statut M).

## J-21 · XENO-CAUSAL-RUNG3

- **Claim testé :** le Rung 3 causal apporte une amélioration sur le Rung 2.
- **Mesuré à la place :** `Rung-2 2e-3`, `Rung-3 = Rung-2`.
- **Verdict :** partiel.
- **Preuve :** `roadmap/ISSUES.md` (J-21, statut M).

## J-25 · XENO-HESTON-COV

- **Claim testé :** le prix fermé Heston est validé contre Monte-Carlo et Black-Scholes.
- **Mesuré à la place :** `1.77 SE`, `biais non résolu`.
- **Verdict :** partiel.
- **Preuve :** `roadmap/ISSUES.md` (J-25, statut M).

## J-26 · XENO-METABOLIC-FBA

- **Claim testé :** le lift Dinkelbach « +60% » d'efficacité énergétique sur le coin max-produit, avec un optimum certifié.
- **Mesuré à la place :** Dinkelbach exact `20/20` (lambda et argmax) ; lift moyen `+3.0%` (min `+0.0%`, max `+7.5%`) au lieu de `+60%` (le spec note `+61.5%` exact) ; écart polytope-échantillon moyen `0.138896`, médian `0.106045`, max `0.355255` ; knockouts continus définis `0/20`, sparse `19/20` ; faux élagages `0` ; runtime `54.6 s`. Les latences `0.88 ms` / `0.12 ms` ne sont pas testées.
- **Verdict :** partiel.
- **Preuve :** `docs/goal/J-26-result.md` ; `docs/goal/J-26-spec.md` ; `roadmap/ISSUES.md`.

## J-27 · CRISPR

- **Claim testé :** BVH exact qui élague et accélère la somme de partition ; puis solver Dinkelbach 1-SNP.
- **Mesuré à la place :** `Z_bvh` et `Z_brute` = `8.239752e+159` (accord ~14 chiffres, pas bit-à-bit), erreur max `5.300e-16` (PASS `<= 1e-12`) ; mais `47.585 ms` (BVH) vs `0.801 ms` (brute vectorisée) à M=4096 et `780.849 ms` vs `32.841 ms` à M=65536 ; `P_on = 0.500000` (définition) au lieu de `0.8924` ; sélectivité `3.486780731704e12` dégénérée (`A_wt = 0`) au lieu de `47.01x`. Dinkelbach : `4` itérations, argmax `t = 242` identique à la brute, ratio `1.604444` identique.
- **Verdict :** partiel (exactitude oui, vitesse non).
- **Preuve :** `docs/goal/J-27-result.md` ; `roadmap/ISSUES.md`.

## J-28 · XENO-ACOUSTIC-SURGERY

- **Claim testé :** élagage certifié zéro faux négatif avec `51` chunks ouverts au total (sur `65 536`) et suppression `1 003 044x` vs focus.
- **Mesuré à la place :** `0/20` mismatch avec l'oracle, `3.6` itérations Dinkelbach, `51.8%` de chunks par itération, suppression `4.9x` (plafonnée par `c0`).
- **Verdict :** partiel.
- **Preuve :** `docs/goal/PLAN.md` (M2) ; `docs/goal/J-28-spec.md` ; `roadmap/ISSUES.md`.

## J-29 · Sub-ms Bayesian Hypocenter

- **Claim testé :** `0.42 ms` et `0.708%` de chunks ouverts (3/16 stations), `1.05 ms` et `6.316%` (13/16), accord oracle `4.26e-14`.
- **Mesuré à la place :** exactitude `6.4e-14 km` vs force brute ; piège des stations mortes `31.36 km` vs `0.00` ; `25.78%` de blocs ouverts ; demix `lambda 3.60`.
- **Verdict :** partiel.
- **Preuve :** `docs/goal/PLAN.md` (M5) ; `docs/goal/J-29-spec.md` ; `roadmap/ISSUES.md`.

## J-30 · Zero-MCMC Exoplanet Retrieval

- **Claim testé :** la requête zero-pad est fortement biaisée, le masque actif la ramène dans 1σ et élague davantage.
- **Mesuré à la place :** zero-pad `(-4.000, 500.0 K)`, `|Delta| = 1.521 dex, 586.6 K` vs moyenne a posteriori (biais fort reproduit) ; masque actif `(-1.778, 500.0 K)`, `0.701 dex` (dans 1σ pour CH4) mais `586.6 K` (~1.4σ, hors 1σ pour Teq) ; pruning proxy : A `1/64 = 1.56%`, B `3/64 = 4.69%`, ratio `0.33x` (B ouvre plus de tuiles que A). Critère de pass : `A biaisé = YES`, `B dans 1σ = NO`, `B ouvre moins = NO`.
- **Verdict :** partiel.
- **Preuve :** `docs/goal/J-30-result.md` ; `roadmap/ISSUES.md`.

## J-31 · Data-Driven LES Turbulence

- **Claim testé :** erreur relative `0.84%`, `99.85%` de patches éliminés, `0.36 ms/query`.
- **Mesuré à la place :** erreur L2 moyenne `0.1787` (médiane `0.1251`, p90 `0.3668`, agrégée `0.1982`) vs Smagorinsky `1.0006` et modèle nul `1.0000` ; `97.901%` éliminés / `2.099%` retenus ; latence `1.763 ms/query` ; contrôle labels mélangés moyenne `1.7036`, agrégé `0.8076` ; convergence en grille non concluante (k=1 : `0.796` d'écart relatif 256-128 ; énergie `5.3100e-03` -> `3.1907e-03`, ~40% de baisse). Critère de pass inféré : erreur OK, `retained 2.099% < 1%` FAUX, `1.763 ms < 1 ms` FAUX -> FAIL.
- **Verdict :** partiel (mécanisme appris, chiffres du papier non reproduits).
- **Preuve :** `docs/goal/J-31-result.md` ; `roadmap/ISSUES.md`.

## J-32 · Anchor-Conditioned Protein Loop

- **Claim testé :** le noyau postérieur bat R0 (moyenne) et R1 (1-NN), avec `2.708%` de chunks ouverts, `Neff = 1.8629`, `1.63 ms`.
- **Mesuré à la place :** à `h0`, noyau `0.1442 ± 0.0686 Å` vs R0 `0.2045 ± 0.0788` et R1 `0.1151 ± 0.0579` (perd contre 1-NN) ; avec `h_CV = 0.25 h0`, noyau `0.0936 ± 0.0485` (anchor `0.0174`), gain apparié `+0.0215 Å` (se `0.0023`), 1-NN meilleur sur `26.8%` des requêtes ; AABB `99.860% ± 2.732%` de chunks ouverts (papier `2.708%`), `max |lb-actual| = 0` ; `Neff = 2044.2474 ± 1077.3293` ; `58.2083 ± 39.2465 ms/query` ; local-linear `0.0028 Å` rejeté (fuite, §3 du rapport).
- **Verdict :** partiel.
- **Preuve :** `docs/goal/J-32-result.md` ; `docs/bench/J32-improve.md` ; `roadmap/ISSUES.md`.

## J-33 · Exact 40-Qubit Spin-Glass

- **Claim testé :** énergie minimale exacte et logZ exact par élagage.
- **Mesuré à la place :** à 24q, `Emin` exact, `99.96%` élagué, mais `logZ` non exact.
- **Verdict :** partiel.
- **Preuve :** `roadmap/ISSUES.md` (J-33, statut M) ; optimisation associée dans `docs/bench/RESULTS.md` (voir plus bas).

## J-34 · Spectral Heat-Kernel Forensics

- **Claim testé :** les anneaux se séparent (N_eff bas) et le top-8 NN retrouve les anneaux injectés.
- **Mesuré à la place :** anneaux séparés `22.44` vs `0.27`, précision top-8 `0.52`, ratio N_eff `98.7` (papier `~6e4`) : « mechanism yes, magnitude no ».
- **Verdict :** partiel.
- **Preuve :** `docs/goal/PLAN.md` (M1) ; `docs/goal/J-34-spec.md` ; `roadmap/ISSUES.md`.

## J-36 · XENO-HEAR-THE-DRUM

- **Claim testé :** la jauge canonique (`b2=0, a2>=0`) ramène l'erreur audio sous `0.25` et au moins 2× sous l'erreur O(2) moyennée.
- **Mesuré à la place :** `E_unconstrained = 1.316639`, `E_gauge-fixed = 0.893904`, ratio `1.4729` ; critère `FAIL` (`1.3166 > 1.7878 : False` ; `0.8939 < 0.25 : False`) ; sur 20 graines, `0/20` passent le ratio, `0/20` passent `E_g < 0.25`, `0/20` passent les deux ; `E_g` `0.8519`–`0.9154` ; masse sur l'orbite vraie `0.0340`–`0.2288`. L'annulation O(2) est reproduite (moyenne non contrainte `[0, 0, 0, 0]`, amplitude `0.00000` vs `0.06488` vraie) ; la jauge récupère `a2 = 0.04696` (72%) mais `a3 = b3 = 0`.
- **Verdict :** partiel.
- **Preuve :** `docs/goal/J-36-result.md` ; `roadmap/ISSUES.md`.

## J-39 · XENO-SYNAPSE-LORA

- **Claim testé :** le test MSE LoRA exact bat SGD.
- **Mesuré à la place :** `9.7x` sur la variété 8D, `1.2x` en plein-rang.
- **Verdict :** partiel.
- **Preuve :** `roadmap/ISSUES.md` (J-39, statut M).

## G1 · Roundtrip ZipNN

- **Claim testé :** ZipNN est lossless (roundtrip bit-exact).
- **Mesuré à la place :** sur un tenseur de `8 716 288` octets, `6 536 269 / 8 716 288` octets diffèrent (`75%`), `sorted(original) != sorted(back)`, lectures uint16 contradictoires. Depuis, le wheel officiel `zipnn 0.1.1` est bit-exact pour float32, float16, uint8, int16 et une matrice type poids (ratios `1.17-3.06`) ; l'ancien « 75% » venait du build mingw.
- **Verdict :** non reproduit (artefact de build, clos depuis).
- **Preuve :** `docs/goal/G1-zipnn-roundtrip.md` ; `docs/goal/PLAN-FEASIBLE.md` (F1).

## G2 + G4 · Débit à threads égal

- **Claim testé :** XENO est compétitif en vitesse à ratio égal.
- **Mesuré à la place :** XENO `0.6664`, médiane `46.1 MB/s` (std `19.2`) ; ZipNN `0.6661`, `102.7 MB/s` (std `52.7`) ; zstd -3 `0.7756`, `109.2 MB/s` (std `63.3`) ; zstd -19 `0.7693`, `1.0 MB/s` (std `0.37`). XENO est ~`2,2×` plus lent que ZipNN à ratio égal, même à threads égal.
- **Verdict :** négatif (vitesse) ; les ratios restent solides.
- **Preuve :** `docs/goal/G2-G4-fair-thread-stats.md`.

## M4 · validate_real.py

- **Claim testé :** TriStream T0 (25% des dimensions par énergie) préserve l'argmax ; le lifting XENO-SORT réduit le rayon de page.
- **Mesuré à la place :** tête 0 : énergie `95.19%`, argmax `6/64`, cos(softmax) `0.1078`, dlogZ `0.0431` ; tête 1 : `98.01%`, `31/64`, `0.4985`, `0.1601`. Lifting : tête 0 `13.427 -> 14.251` (`+6.14%`), tête 1 `16.027 -> 17.602` (`+9.83%`). La borne reste exacte (`0` manqué) mais `98-100%` des chunks s'ouvrent.
- **Verdict :** partiel (exactitude oui, T0 faible et lifting contre-productif).
- **Preuve :** `docs/goal/M4-validate-real.md`.

## Plato · Généralité en D (lifting)

- **Claim testé :** le lifting `b = s R a` reste valide et élague à tout D.
- **Mesuré à la place :** valide en C de D=32 à D=1024 (chaque run PASS) et en numpy de 32 à 512 (`15/15` runs passent), `query cos > 0.99998`, top-1 `15/15`, `0` violation de borne ; mais le slack médian de la borne de page croît de `1.6` (D=32) à `28.1` (D=512), donc l'élagage relatif se dégrade. Les ancres sont synthétiques (pas de hidden states réels).
- **Verdict :** partiel.
- **Preuve :** `docs/bench/PLATO-D-generality.md`.

## Optimisations mesurées puis rejetées

| Script | Mesuré | Verdict | Source |
|---|---|---|---|
| J-33 spin glass | `669 MB -> 35.7 MB`, sortie identique, mais `3.98 s` vs `6.07 s` (1.5x plus lent) | reverté | `docs/bench/RESULTS.md` |
| J-27 CRISPR BVH | `22.36 ms -> 3.69 ms` par requête (M=4096), Z exact, mais force brute `0.92 ms` et feuilles `26 -> 1` | non fusionné | `docs/bench/RESULTS.md` |
| J-36 hear-the-drum | solveur subset `eigh` plus lent, timeout `300 s` (baseline `242 s`) | reverté | `docs/bench/R1-J36.md` |
| J-31 LES | aucun gain sûr ; DNS ~`71 s` sur `114 s` (`23.8 s` à 128² + `5.4 s` à 128² + `40.9 s` à 256²), noyau ~`8 s` | aucun gain | `docs/goal/PLAN-REMAINING.md` |
| J-26 FBA | pas lent en direct, `54.8 s` (`48.3 s` in-process) ; timeouts harnais `300 s`/`600 s` = artefact | aucun gain | `docs/goal/PLAN-REMAINING.md` |
| J-30 / J-38 | déjà rapides seuls (`19.13 s` / `7.81 s`) | aucun gain | `docs/goal/PLAN-REMAINING.md` |

## Tableau récapitulatif

| ID | Sujet | Verdict |
|---|---|---|
| J-02 | XPv4 | partiel (int8 4/16 ; 16/16 exact avec rerank + correctif) |
| J-03 | XPv4-EXACT-FACTORIZED | négatif (élagage) |
| J-06 | XENO-FMM-64D | partiel (1.0x à D=64) |
| J-11 | Greedy Rank-1 CP Tensor 1M | partiel (suboptimal) |
| J-16 | RADIANCE | partiel (48.4% vs 6.3%) |
| J-18 | Zero-Epoch Local KRR | négatif (MLP 10x meilleur) |
| J-21 | XENO-CAUSAL-RUNG3 | partiel (Rung-3 = Rung-2) |
| J-25 | XENO-HESTON-COV | partiel (biais non résolu) |
| J-26 | XENO-METABOLIC-FBA | partiel (+3.0% vs +60%) |
| J-27 | CRISPR | partiel (exact, plus lent) |
| J-28 | XENO-ACOUSTIC-SURGERY | partiel (4.9x vs 1 003 044x) |
| J-29 | Sub-ms Bayesian Hypocenter | partiel (25.78% blocs) |
| J-30 | Zero-MCMC Exoplanet Retrieval | partiel (Teq hors 1σ, plus de tuiles) |
| J-31 | Data-Driven LES Turbulence | partiel (0.1787 ; 0.84% non reproduit) |
| J-32 | Anchor-Conditioned Protein Loop | partiel (AABB 99.86% vs 2.708%) |
| J-33 | Exact 40-Qubit Spin-Glass | partiel (logZ non exact) |
| J-34 | Spectral Heat-Kernel Forensics | partiel (magnitude no) |
| J-36 | XENO-HEAR-THE-DRUM | partiel (critère FAIL 0/20) |
| J-39 | XENO-SYNAPSE-LORA | partiel (1.2x plein-rang) |
| G1 | ZipNN roundtrip | non reproduit (clos par F1) |
| G2+G4 | Débit threads-égal | négatif (XENO ~2,2x plus lent) |
| M4 | validate_real | partiel (T0 6/64 ; lifting +6-10%) |
| Plato | Généralité en D | partiel (slack 1.6 -> 28.1) |
