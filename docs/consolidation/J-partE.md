# Consolidation J-* - part E

**Portee :** J-28, J-29, J-10, J-26, J-27, J-30, J-31 (7 entrees).
**Source :** `docs/feed.json` (mise a jour 2026-12-15) vs rapports cites par chaque entree.
**Regle :** `PLAN.md` §Regle d'audit (1 chiffre->rapport, 2 rapport->lui-meme, 3 pointeur, 4 obsolescence).

Legende : TRUE = claim confirmee par le rapport cite (fichier:ligne) ; les agregations exactes
sont signalees. Aucune ligne n'est inventee : chaque numero de ligne renvoie au fichier cite.

## J-28 - XENO-ACOUSTIC-SURGERY

| Entree | Claim | Verification | Preuve | Verdict |
|---|---|---|---|---|
| J-28 | metric : `0/20 oracle mismatch` | 0/20 desaccords argmax vs oracle FP64 | J-batch12-goal-ideas.md:51 | TRUE |
| J-28 | metric : `3.6 iters` | 3.6 iterations Dinkelbach (papier : 3) | J-batch12-goal-ideas.md:52 | TRUE |
| J-28 | metric : `51.8% chunks/iter` | 51.8% de chunks ouverts par iteration (papier 51/65536 = 0.078%) | J-batch12-goal-ideas.md:53 | TRUE |
| J-28 | detail : `N=8192 ... 512 chunks (paper 1M, 65536), c0=0.01` | N=8192, 512 chunks de 16, c0=0.01 ; papier 1M / 65 536 chunks | J-batch12-goal-ideas.md:48, :82 | TRUE |
| J-28 | detail : `suppression 4.9x median (paper 1e6x) ... excludes c0` | mediane 4.9x ; papier 1 003 044x ; plafond c0 confirme | J-batch12-goal-ideas.md:55-57 | TRUE |
| J-28 | detail : `Target retention 0.647 vs 0.793` | 0.647 (papier : 0.793) | J-batch12-goal-ideas.md:58 | TRUE |
| J-28 | detail : `M-42 ... 51.8->26.1, 4.9x->9.5x, 53.7, 23.8, 14.9x` | 5 lignes du tableau hetero ; le bruit est le facteur dominant | J28-hetero.md:20-24, :31-34 | TRUE |
| J-28 | detail : `0/20 oracle mismatch in every cell` | 0/20 desaccord oracle dans les 5 cellules | J28-hetero.md:38-39 | TRUE |

## J-29 - Sub-Millisecond Bayesian Hypocenter Inversion

| Entree | Claim | Verification | Preuve | Verdict |
|---|---|---|---|---|
| J-29 | metric : `posterior exact 6.4e-14 km` | max diff moyenne 6.4e-14 km (ecart-type 5.1e-13) | J-batch12-goal-ideas.md:67 | TRUE |
| J-29 | metric : `dropout trap 31.36 km vs 0.00` | piege Q_offline=0 : 31.36 km ; masque actif : 0.00 km | J-batch12-goal-ideas.md:71-73 | TRUE |
| J-29 | detail : `32^3 grid, 8 stations, 3 offline (paper 2^20, 16)` | 32^3, 8 stations, hors ligne {2,5,7} ; papier 2^20, 16 stations | J-batch12-goal-ideas.md:62-63, :83 | TRUE |
| J-29 | detail : `25.78% blocks opened vs 0.708%` | 25.78% (papier : 0.708% a 3/16 hors ligne) | J-batch12-goal-ideas.md:69 | TRUE |
| J-29 | detail : `Demix lambda 3.60 vs true 3.5 ... 12.19 km off` | lambda 3.60, vrai 3.5, moyenne encore a 12.19 km | J-batch12-goal-ideas.md:74-76 | TRUE |
| J-29 | detail : `M-43 ... 3.6e-14 km, 0.00, 6.28 km, 41.41%, 9.8 vs 3.7 km` | tableau stations reelles Parkfield | J29-real-stations.md:23-30 | TRUE |
| J-29 | detail : `near-linear real network is the worst case` | geometrie quasi lineaire = pire cas d'elagage | J29-real-stations.md:38-42 | TRUE |

## J-10 - Sub-11ms Retrieval / Histogram Softmax

| Entree | Claim | Verification | Preuve | Verdict |
|---|---|---|---|---|
| J-10 | metric : `exact m_best 0` | abs(m_best - m_ref) = 0.00e+00 (papier : 1.78e-15) | J-batch12-goal-ideas.md:172 | TRUE |
| J-10 | metric : `lnZ 3.55e-15` | abs(lnZ_hist - lnZ_ref) = 3.55e-15 (papier : 1.63e-13) | J-batch12-goal-ideas.md:173-174 | TRUE |
| J-10 | metric : `0.46x brute time` | 0.46x = (12.8+61.2)/160.6 ms (agregation exacte) | J-batch12-goal-ideas.md:181 | TRUE |
| J-10 | metric : `906k terms` | 906 084 paires (bucket, code) non nulles | J-batch12-goal-ideas.md:176 | TRUE |
| J-10 | detail : `N=2^21, 4096 buckets, 256 codes (paper 2^30, 65536), 200 random queries` | N=2 097 152 ; 4096 buckets ; 256 codes ; 200 requetes ; papier 2^30 / 65 536 | J-batch12-goal-ideas.md:169-170 | TRUE |
| J-10 | detail : `top-1 100%` | accord top-1 100% | J-batch12-goal-ideas.md:175 | TRUE |
| J-10 | detail : `2.3x ... 64x per bucket ... ~43% of pairs` | 2 097 152/906 084 = 2.31 ; 256/bucket vs ~512 ; ~43% gardes | J-batch12-goal-ideas.md:176-180 | TRUE |

## J-26 - XENO-METABOLIC-FBA

| Entree | Claim | Verification | Preuve | Verdict |
|---|---|---|---|---|
| J-26 | metric : `Dinkelbach exact 20/20` | lambda 20/20 et argmax 20/20 vs force brute | J-26-result.md:49 | TRUE |
| J-26 | metric : `0 false prunes` | 0 faux elagages (20 tirages x 2 ensembles x 3125 boites) | J-26-result.md:57 | TRUE |
| J-26 | metric : `lift +3.0%` | lift moyen +3.0% (min 0.0, max 7.5) | J-26-result.md:51 | TRUE |
| J-26 | detail : `N=100,000, 10 reactions, 20 draws, 3,125 boxes` | 100 000 = 3125 boites x 32 ; 10 reactions ; 20 tirages | J-26-result.md:13-14 | TRUE |
| J-26 | detail : `continuous prune fraction 100%, sparse diagnostic mean 5.0%` | 100.0% ; 5.0% (min 0, max 100) | J-26-result.md:52-53 | TRUE |
| J-26 | detail : `polytope-vs-sample gap mean 0.1389` | moyenne 0.138896 | J-26-result.md:54 | TRUE |
| J-26 | detail : `selectivity is untested; runtime 54.6 s` | « Selectivity untested » ; runtime 54.6 s | J-26-result.md:69, :58 | TRUE |

## J-27 - CRISPR-Cas9 off-target

| Entree | Claim | Verification | Preuve | Verdict |
|---|---|---|---|---|
| J-27 | metric : `Z max rel err 5.3e-16` | max 5.300e-16 sur 5 guides (PASS <= 1e-12) | J-27-result.md:27 | TRUE |
| J-27 | metric : `26/4096 leaves` | 26/4096 = 0.0063 | J-27-result.md:30 | TRUE |
| J-27 | metric : `4 Dinkelbach iters` | iterations = 4 (PASS <= 10) | J-27-result.md:38 | TRUE |
| J-27 | detail : `M=4096/65536, D=64, beta=18 ... 2.2e-14 at M=65536` | M=4096 (a/c), 65536 (b) ; D=64 ; beta=18 ; rel_err 2.20e-14 | J-27-result.md:8-10, :31 | TRUE |
| J-27 | detail : `0.63%/0.05% of leaves` | 0.0063 = 26/4096 -> 0.63% ; 0.0005 = 31/65536 -> 0.05% (agregation exacte) | J-27-result.md:30-31 | TRUE |
| J-27 | detail : `argmax and ratio match brute force` | t=242 des deux cotes ; ratio 1.604444, rel_diff 0 | J-27-result.md:41-42 | TRUE |
| J-27 | detail : `BVH slower (47.6 vs 0.8 ms/query)` | BVH 47.585 ms vs brute 0.801 ms (M=4096) | J-27-result.md:30 | TRUE |

## J-30 - Reduced-scale exoplanet transmission retrieval

| Entree | Claim | Verification | Preuve | Verdict |
|---|---|---|---|---|
| J-30 | metric : `zero-pad bias 1.521 dex / 586.6 K` | abs(Delta) vs moyenne posterior : 1.521 dex, 586.6 K | J-30-result.md:37 | TRUE |
| J-30 | metric : `active mask Teq 1.4 sigma` | Teq 500 K a ~1.4 sigma (586.6/408.7) | J-30-result.md:65 | TRUE |
| J-30 | detail : `32 bands, 64x64 grid, 4/32 masked channels` | 32 bandes ; 4096 spectres ; 4/32 = 12.5% (indices 9-12) | J-30-result.md:10-14 | TRUE |
| J-30 | detail : `zero-pad ... fails 1-sigma coverage` | A zero-pad [False, False] a 1 sigma | J-30-result.md:43 | TRUE |
| J-30 | detail : `within 1 sigma for logCH4 (0.701 dex)` | 0.701 < 0.738 | J-30-result.md:39, :64 | TRUE |
| J-30 | detail : `Active mask opens 3/64 tiles vs 1/64` | A 1/64 ; B 3/64 ; proxy non reproduit | J-30-result.md:46, :70-75 | TRUE |
| J-30 | detail : `Grid posterior agrees with 1e5-step MCMC` | (-2.479, 1086.6)/(0.738, 408.7) vs (-2.457, 1112.9)/(0.734, 411.7), 86% | J-30-result.md:31-34, :78-80 | TRUE |

## J-31 - SGS LES closure (2D, reduced)

| Entree | Claim | Verification | Preuve | Verdict |
|---|---|---|---|---|
| J-31 | metric : `kernel err 0.1787 vs Smagorinsky 1.0006` | moyenne 0.1787 ; Smagorinsky 1.0006 | J-31-result.md:58, :66 | TRUE |
| J-31 | metric : `retained 2.099%` | retained fraction 2.099% (97.901% defausse) | J-31-result.md:60 | TRUE |
| J-31 | detail : `128x128 DNS, N=16,384 patches, 32-D features` | 128x128 ; library N=16 384 cellules ; 32-D (nombre exact, le rapport dit « cells ») | J-31-result.md:8-9 | TRUE |
| J-31 | detail : `median 0.1251, 1.763 ms/query` | mediane 0.1251 ; 1.763 ms/query | J-31-result.md:58, :61 | TRUE |
| J-31 | detail : `error shrinks with N (0.5097 at 1k, 0.2765 at 4k)` | 0.5097 (N=1024), 0.2765 (N=4096) | J-31-result.md:74-75 | TRUE |
| J-31 | detail : `Pass criterion FAIL on retained <1% and <1 ms` | retained 2.099% < 1% : False ; 1.763 < 1 : False -> FAIL | J-31-result.md:78-80 | TRUE |
| J-31 | detail : `Grid convergence n=64/128/256 is inconclusive` | « NOT conclusive », condensee dominee par le condensat | J-31-result.md:94-99 | TRUE |

## Bilan part E

**7 entrees auditees, 0 DEFAUT.**

- Chiffre -> rapport : tous les nombres des `metric`/`detail` apparaissent dans les rapports cites,
  directement ou par agregation exacte verifiee : 0.46x = (12.8+61.2)/160.6 ;
  0.63% = 26/4096 ; 0.05% = 31/65536 ; 906k = 906 084 ; 2.3x = 2 097 152/906 084 ;
  0.1389 = 0.138896 ; 2.1M = 2 097 152.
- Rapport -> lui-meme (pattern I-09) : aucune contradiction. Les sections « caveats »/« verdicts »
  (J-26 : selectivity untested ; J-27 : selectivite degeneree ; J-30 : partiel ; J-31 : controle
  non ~1 en moyenne) ne retirent rien que les entrees affirment.
- Obsolescence : J-28/J-29 citent deja leurs rapports de suivi M-42/M-43 ; M-21 et M-22
  confirment respectivement « non concluant » (J-31) et les chiffres J-30 - aucune invalidation.
- Pointeurs : les 5 rapports cites existent sous `docs/` et contiennent les chiffres.

**Residu de forme (non DEFAUT, aucune correction de feed.json requise) :**
J-31 detail dit `N=16,384 patches` alors que le rapport dit « cells » (J-31-result.md:8-9).
Texte propose si le parent veut harmoniser : `N=16,384 cellules DNS`.
