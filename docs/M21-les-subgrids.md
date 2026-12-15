# M-21 · J-31 LES : erreur des 3 sous-grilles vs DNS par résolution

Statut du registre : la convergence grille de J-31 était « non concluante »
(`docs/J-31-result.md` § « Grid convergence »). Critère de fin : **erreur sous-grille vs DNS
par résolution**. Ce document le mesure pour n = 32, 64, 128 contre la référence n = 256, et
garde visible le résultat négatif antérieur (ordre de Richardson négatif).

Script : `experiments/science/j31_les_turbulence.py`, mode `--grid-study`.
Machine : Windows, 2 cœurs, Python 3.10.4, numpy 2.2.6, BLAS 1 thread (le script force
`*_NUM_THREADS=1`). Aucune valeur n'est estimée : toutes les tables sortent du stdout.

## Méthode (ce que le mode `--grid-study` mesure)

- Même physique pour toutes les grilles : T=10, `nu=1e-4`, grand-scale friction
  `alpha_fric=0.2` (k<=2), même forçage, `frac=0.25`.
- `--grid-shared-ic` : une seule condition initiale, générée sur la grille la plus fine puis
  tronquée spectralement à chaque grille (vérifiée : E0 = 7.991115e-03 identique sur
  32/64/128/256, et le champ tronqué égale exactement le champ 256 échantillonné aux points
  grossiers).
- E et Z moyennés sur le dernier quart de chaque run ; la dissipation visqueuse en 2D
  périodique est exacte : `eps = 2*nu*Z`.
- Erreur relative de chaque grille contre la **grille la plus fine** (n=128 pour l'étude à
  3 grilles, n=256 pour l'étude à 4 grilles), plus l'ordre observé de Richardson
  `p = log(|f_n-f_2n| / |f_2n-f_4n|) / log(2)`.

La référence n'est **pas** une solution exacte : c'est le run le plus fin disponible
(n=128 pour l'étude à 3 grilles, n=256 pour celle à 4 grilles), lui-même solution numérique
discrétisée.

## 1. Étude à 3 grilles, référence = n=128 (répétition du run CI)

```
C:\Python310\python.exe science\j31_les_turbulence.py --grid-study --grids 32,64,128 --grid-T 10 --grid-shared-ic
```

```
[grid study] T=10, nu=0.0001, alpha_fric=0.2 (k<=2), frac=0.25, grids=(32, 64, 128), shared_ic=True
  DNS n= 32  T=10  dt=0.02454  steps=  407  wall=  1.39s  umax=0.231
  DNS n= 64  T=10  dt=0.01227  steps=  815  wall=  3.82s  umax=0.218
  DNS n=128  T=10  dt=0.00614  steps= 1630  wall= 19.70s  umax=0.290
  time-averaged over the last 0.25 of each run; dissipation epsilon = 2*nu*Z ; reference = n=128
     n      energy E    dissip eps  err E vs ref  err eps vs ref    err E(k)   wall s
    32    3.5952e-03    6.9601e-06         0.298           0.181       0.313      1.4
    64    3.6216e-03    7.0931e-06         0.293           0.166       0.308      3.8
   128    5.1238e-03    8.5003e-06         0.000           0.000       0.000     19.7
  observed order p (Richardson): p = log(|f_n-f_2n| / |f_2n-f_4n|) / log(r)
    energy       32/64/128: p=-5.83
    dissipation  32/64/128: p=-3.40
```

Valeurs identiques au run CI enregistré (`docs/bench/actions/j31_les_turbulence.txt`,
2026-12-14) : E, eps, umax, erreurs et p à la précision affichée ; seuls les temps muraux
diffèrent (CI ~15x plus rapide sur n=128 : 1.34 s contre 19.70 s ici). Le résultat négatif antérieur est donc reproduit,
pas écarté : p = **-5.83** (énergie) et **-3.40** (dissipation). Le signe négatif vient de
ce que |E32-E64| = 2.64e-05 est bien plus petit que |E64-E128| = 1.50e-03 : la grille 64 est
plus proche de 32 que de 128, et l'erreur vs référence stagne (0.298 -> 0.293) entre 32 et
64 au lieu de décroître.

## 2. Trois sous-grilles vs référence n=256, graine 0

```
C:\Python310\python.exe science\j31_les_turbulence.py --grid-study --grids 32,64,128,256 --grid-T 10 --grid-shared-ic
```

```
[grid study] T=10, nu=0.0001, alpha_fric=0.2 (k<=2), frac=0.25, grids=(32, 64, 128, 256), shared_ic=True
  DNS n= 32  T=10  dt=0.02454  steps=  407  wall=  1.57s  umax=0.232
  DNS n= 64  T=10  dt=0.01227  steps=  815  wall=  4.56s  umax=0.199
  DNS n=128  T=10  dt=0.00614  steps= 1630  wall= 16.63s  umax=0.231
  DNS n=256  T=10  dt=0.00307  steps= 3259  wall=107.57s  umax=0.246
  time-averaged over the last 0.25 of each run; dissipation epsilon = 2*nu*Z ; reference = n=256
     n      energy E    dissip eps  err E vs ref  err eps vs ref    err E(k)   wall s
    32    3.9842e-03    6.7268e-06         0.051           0.092       0.263      1.6
    64    3.1251e-03    6.1218e-06         0.256           0.174       0.308      4.6
   128    4.1810e-03    7.5859e-06         0.004           0.023       0.079     16.6
   256    4.1993e-03    7.4120e-06         0.000           0.000       0.000    107.6
  observed order p (Richardson): p = log(|f_n-f_2n| / |f_2n-f_4n|) / log(r)
    energy       32/64/128: p=-0.30  64/128/256: p=5.84
    dissipation  32/64/128: p=-1.27  64/128/256: p=3.07
```

Table d'erreur par résolution (graine 0, référence 256) :

| n | erreur E | erreur eps | erreur E(k) k<=8 |
|---:|---:|---:|---:|
| 32 | 5.1 % | 9.2 % | 26.3 % |
| 64 | **25.6 %** | **17.4 %** | 30.8 % |
| 128 | 0.4 % | 2.3 % | 7.9 % |

## 3. Contrôle : deuxième graine (même étude 4 grilles)

```
C:\Python310\python.exe science\j31_les_turbulence.py --grid-study --grids 32,64,128,256 --grid-T 10 --grid-shared-ic --seed 1
```

```
[grid study] T=10, nu=0.0001, alpha_fric=0.2 (k<=2), frac=0.25, grids=(32, 64, 128, 256), shared_ic=True
  DNS n= 32  T=10  dt=0.02454  steps=  407  wall=  1.09s  umax=0.226
  DNS n= 64  T=10  dt=0.01227  steps=  815  wall=  2.35s  umax=0.188
  DNS n=128  T=10  dt=0.00614  steps= 1630  wall= 18.82s  umax=0.271
  DNS n=256  T=10  dt=0.00307  steps= 3259  wall=148.57s  umax=0.243
  time-averaged over the last 0.25 of each run; dissipation epsilon = 2*nu*Z ; reference = n=256
     n      energy E    dissip eps  err E vs ref  err eps vs ref    err E(k)   wall s
    32    5.5400e-03    1.0256e-05         0.294           0.163       0.321      1.1
    64    3.7936e-03    7.2988e-06         0.114           0.172       0.409      2.3
   128    3.6976e-03    7.6161e-06         0.136           0.136       0.250     18.8
   256    4.2800e-03    8.8168e-06         0.000           0.000       0.000    148.6
  observed order p (Richardson): p = log(|f_n-f_2n| / |f_2n-f_4n|) / log(r)
    energy       32/64/128: p=4.19  64/128/256: p=-2.60
    dissipation  32/64/128: p=3.22  64/128/256: p=-1.92
```

| n | erreur E | erreur eps | erreur E(k) k<=8 |
|---:|---:|---:|---:|
| 32 | 29.4 % | 16.3 % | 32.1 % |
| 64 | 11.4 % | 17.2 % | 40.9 % |
| 128 | 13.6 % | 13.6 % | 25.0 % |

## 4. Claims TRUE / FALSE

| Claim | Mesure | Verdict |
|---|---|---|
| L'erreur sous-grille décroît avec la résolution | graine 0 : E 5.1 -> 25.6 -> 0.4 % ; eps 9.2 -> 17.4 -> 2.3 % ; graine 1 : E 29.4 -> 11.4 -> 13.6 % ; eps 16.3 -> 17.2 -> 13.6 % | **FALSE** (non monotone aux deux graines) |
| L'ordre observé de Richardson est stable | graine 0 : E -0.30 puis +5.84 ; eps -1.27 puis +3.07 ; graine 1 : E +4.19 puis -2.60 ; eps +3.22 puis -1.92 | **FALSE** (le signe change avec la graine) |
| Le run 3 grilles antérieur est reproductible | p=-5.83 / -3.40 identiques au run CI enregistré | **TRUE** |
| La condition initiale est partagée | E0 = 7.991115e-03 sur 32/64/128/256 ; champ tronqué = champ 256 échantillonné | **TRUE** |
| La référence n=256 est un DNS convergé | aucune preuve indépendante ; l'écart 128-256 vaut 0.4 % (E, graine 0) mais 13.6 % (E, graine 1) | **NON ÉTABLI** |
| n=128 est déjà convergé (erreur ~0 vs DNS) | erreur vs 256 : 0.4 % / 2.3 % (graine 0) mais 13.6 % / 13.6 % (graine 1) | **FALSE** |

## 5. Lecture

L'erreur par résolution est maintenant chiffrée (§2), mais **aucune convergence n'est
observée** : à n=64 l'erreur est plus grande qu'à n=32 (graine 0), et à n=128 plus grande
qu'à n=64 en énergie (graine 1). L'ordre de Richardson change de signe d'une graine à
l'autre, alors qu'un schéma convergé devrait donner un ordre positif et à peu près stable. La comparaison est dominée
par la divergence chaotique de trajectoire (chaque grille évolue sa propre solution après
t=0, une seule réalisation, moyenne sur les 2.5 derniers temps) et non par une tendance
systématique de résolution. C'est cohérent avec le verdict « non concluant » de J-31, et le
chiffre négatif p=-5.83/-3.40 est conservé tel quel.

## 6. Vérifié / non vérifié

Vérifié :

- Les tables ci-dessus (stdout réel, commandes exactes).
- La reproductibilité du run CI à 3 grilles (valeurs identiques).
- Le partage de la condition initiale entre grilles.
- La dissipation `eps = 2*nu*Z` est exacte en 2D périodique (identité de la viscosité).

Non vérifié :

- Qu'une référence plus fine changerait le signe ou la magnitude des erreurs : n=256 est
  la plus fine grille lancée (107-149 s par run sur cette machine).
- La convergence statistique : une seule réalisation par grille, pas d'ensemble.
- Toute généralisation 3D ou à d'autres nombres de Reynolds.

## 7. Risque résiduel

- **LES n'est pas DNS** : l'erreur est mesurée contre le run le plus fin disponible
  (n=256), pas contre une solution exacte. Si 256 n'est pas convergé, toutes les erreurs
  sont relatives à une référence biaisée.
- **Divergence chaotique** : après quelques temps, chaque résolution suit une trajectoire
  différente ; une comparaison point par point à T=10 mêle erreur de discrétisation et
  décorrélation. Une comparaison de statistiques longues ou à temps court serait plus
  propre.
- **Forçage non synchronisé** : `run_dns` rafraîchit le forçage tous les `round(1.0/dt)`
  pas avec une phase `seed*1000 + it` ; `dt` dépend de n, donc à un même temps physique les
  grilles voient des réalisations de forçage différentes. Ce biais existe déjà dans le run
  antérieur et n'est pas corrigé ici.
- **2D + friction grande échelle** (`alpha_fric=0.2`, k<=2) : ce n'est pas le cas 3D du
  paper J-31 ; le résultat ne présume rien de la convergence en 3D.
- Estimation (dérivée, pas mesurée) : avec eps ~ 7e-6 et nu = 1e-4, l'échelle de
  Kolmogorov k_eta = (eps/nu^3)^(1/4) ~ 51 ; n=32 (kmax ~ 11) et n=64 (kmax ~ 21) sont donc
  très sous-résolus, ce qui explique la taille des erreurs mais pas leur non-monotonie.

## Extension (N-03, 2026-12-15) : ensemble de 5 réalisations (Actions)

`--grid-seeds 0,1,2,3,4` (nouvelle option, défaut inchangé ; `seed` alimente déjà
`initial_vorticity` et le forçage). Stdout réel : `docs/bench/actions/j31_les_turbulence.txt`
(5 tables de 4 grilles, run Actions). Agrégats calculés depuis ce stdout :

| n | err E moyenne (5 seeds) | err eps moyenne |
|---|---|---|
| 32 | 0.1378 +- 0.1369 | 0.0814 +- 0.0511 |
| 64 | **0.2562 +- 0.1242** | **0.1602 +- 0.0377** |
| 128 | 0.0984 +- 0.0933 | 0.0642 +- 0.0476 |

Lecture : même moyennée sur 5 réalisations, l'erreur n'est **pas monotone** (n=64 pire que
n=32 et n=128) et l'écart-type entre réalisations dépasse les écarts entre grilles. La
non-convergence n'est donc pas un artefact d'une réalisation isolée : elle tient avec 5
graines. Les ordres de Richardson individuels restent erratiques (-0.30 à +5.84 selon la
graine). Limite : la référence n=256 n'est elle-même pas convergée.
