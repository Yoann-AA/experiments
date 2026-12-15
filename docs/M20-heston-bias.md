# M20 · J-25 XENO-HESTON-COV — le biais Heston est-il réel ?

Statut du registre : `1.77 SE`, « biais non résolu » (`roadmap/ISSUES.md` J-25,
`docs/NEGATIVE-RESULTS.md`, `experiments/docs/J-batch9-xpv4-heston.md`).
Question : ce `1.77 SE` est-il un biais systématique ou une fluctuation d'une seule graine ?
Script : `experiments/science/r3_heston.py`. Machine : Windows, 2 cœurs, 16 Go (sous forte charge).

Paramètres (ceux du script, inchangés) : `S0=K=100`, `r=0.02`, `T=1`, `v0=theta=0.04`,
`kappa=1.5`, `xi=0.3`, `rho=-0.6`. Condition de Feller `2*kappa*theta = 0.12 > xi^2 = 0.09`,
donc le processus `v` touche rarement 0 (le biais de troncature pleine est attendu petit).

## 1. La référence n'est pas en cause

Le prix fermé (inversion de Gil-Pelaez, quadrature trapézoïdale sur `[0, U]`) est
**8.637773083**, inchangé sur trois raffinements : `U=200, n=2e5` → `U=500, n=1e6` →
`U=2000, n=4e6` (mêmes 9 décimales). L'intégrande vaut `2.4e-25` à `u=200` : la troncature est
négligeable. La limite `xi -> 0` retrouve Black-Scholes à `7.19e-06` près.
La référence est donc exacte à mieux que `1e-6` : tout écart restant vient du Monte Carlo.

## 2. Résultats mesurés

Référence = 8.637773. « SE » = erreur standard du Monte Carlo pour la ligne ; pour les moyennes
de graines, SE de la moyenne (dispersion inter-graines / sqrt(k)).

| chemins | pas | graine | prix MC | référence | biais | SE (1 run) | biais/SE |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 400000 | 400 | 1 | 8.669772 | 8.637773 | +0.032 | 0.018126 | +1.77 |
| 400000 | 50 | 7 | 8.600720 | 8.637773 | -0.037 | 0.018040 | -2.05 |
| 400000 | 100 | 7 | 8.604585 | 8.637773 | -0.033 | 0.018011 | -1.84 |
| 400000 | 400 | 7 | 8.623903 | 8.637773 | -0.014 | 0.018055 | -0.77 |
| 400000 | 1600 | 7 | 8.608633 | 8.637773 | -0.029 | 0.018052 | -1.61 |
| 400000 | 100 | 1 | 8.659602 | 8.637773 | +0.022 | 0.018077 | +1.21 |
| 400000 | 400 | 2 | 8.640541 | 8.637773 | +0.003 | 0.018102 | +0.15 |
| 400000 | 400 | 3 | 8.637699 | 8.637773 | -0.000 | 0.018077 | -0.00 |
| 400000 | 400 | 4 | 8.630048 | 8.637773 | -0.008 | 0.018072 | -0.43 |
| 400000 | 400 | 5 | 8.643477 | 8.637773 | +0.006 | 0.018140 | +0.31 |
| 400000 | 100 | 2 | 8.644374 | 8.637773 | +0.007 | 0.018059 | +0.37 |
| 400000 | 100 | 3 | 8.640512 | 8.637773 | +0.003 | 0.018088 | +0.15 |
| 400000 | 100 | 4 | 8.648618 | 8.637773 | +0.011 | 0.018092 | +0.60 |
| 400000 | 100 | 5 | 8.648428 | 8.637773 | +0.011 | 0.018119 | +0.59 |

Moyennes de graines (calculées par le script) :

| pas | graines | moyenne | biais moyen | SE du biais | biais/SE |
|---:|---|---:|---:|---:|---:|
| 400 | 2,3,4,5 | 8.637941 | +0.000168 | 0.002883 | **+0.06** |
| 100 | 2,3,4,5 | 8.645483 | +0.007710 | 0.001925 | **+4.01** |

Ligne dérivée des prix listés ci-dessus (même arithmétique, graine 1 incluse) : 5 graines à
400 pas → moyenne `8.644307`, biais `+0.006534`, SE `0.006768` → `+0.97 SE`.

## 3. Lecture

- **À 400 pas, le biais n'est pas résolu : il est nul à l'échelle mesurée.** 4 graines
  donnent `+0.000168 +/- 0.002883` (`+0.06 SE`) ; les signes sont mélangés
  (`+0.15, -0.00, -0.43, +0.31 SE`). Le `+1.77 SE` du registre (graine 1) est une fluctuation :
  4 autres graines à la même résolution donnent `+0.15, -0.00, -0.43, +0.31 SE`.
- **À 100 pas, un petit biais de discrétisation existe** : `+0.0077 +/- 0.0019`
  (`+4.0 SE`), et les 4 graines sont positives (`+0.37, +0.15, +0.60, +0.59 SE`), donc
  systématique et non un tirage. Il vaut `0.4` fois l'erreur standard d'un seul run.
- **Convergence en `dt`** : extrapolé linéairement (`O(dt)`), `+0.0077` à 100 pas prédit
  `+0.0019` à 400 pas, compatible avec le `+0.0002 +/- 0.0029` mesuré. Les runs à une graine
  de l'audit (50/100/400/1600 pas, graine 7) sont tous négatifs et sans tendance monotone :
  à une graine ils ne résolvent rien, ce qui est cohérent avec un biais `<= 0.01`.

## 4. Commandes exactes

```
python experiments\science\r3_heston.py
$env:R3_SWEEP="2,3,4,5"; python experiments\science\r3_heston.py
$env:R3_SWEEP="2,3,4,5"; $env:R3_STEPS="100"; python experiments\science\r3_heston.py
```

Édition du script (minimale, défaut inchangé) : variables d'environnement `R3_N` (défaut 400000),
`R3_STEPS` (400), `R3_SEED` (1), et un bloc optionnel `R3_SWEEP=graines` qui rejoue le MC sur
plusieurs graines et re-vérifie la référence en quadrature raffinée (`U=2000, n=4e6`).
Sans variable d'environnement, la sortie par défaut est identique à l'originale : le run
post-édition reproduit exactement `8.637773` / `8.669772 +/- 0.018126` / `+1.77 SE` et
l'audit `-2.05/-1.84/-0.77/-1.61 SE`.

## 5. Verdict

**Biais réduit sous 1 erreur standard à la résolution du registre (400 pas, n=400k)** :
`+0.06 SE` sur 4 graines (`+0.97 SE` en incluant la graine 1), contre `1.77 SE` annoncé.
Le biais résiduel est un effet de discrétisation du schéma d'Euler à troncature pleine,
`~0.008` à 100 pas, qui décroît avec le pas et devient indétectable à 400 pas. Le chiffre
`1.77 SE` du registre n'est pas un biais : c'est le bruit d'une seule graine.

Limites : la SE inter-graines est elle-même estimée sur 4 prix (queue lourde du payoff), donc
les `biais/SE` des moyennes sont eux-mêmes incertains d'un facteur ~2 ; la SE robuste d'un run
reste `0.018`. Les runs d'un même jeu de graines à des pas différents partagent le flux
aléatoire : les comparer entre pas est indicatif, pas indépendant.

## Extension (N-04, 2026-12-15) : 4 graines à 1600 pas, sur Actions

Commande : `gh workflow run bench.yml -f scripts="r3_heston" -f args="R3_SWEEP=2,3,4,5 R3_STEPS=1600"` (run Actions, stdout réel dans `docs/bench/actions/r3_heston.txt`).

| pas | graines | moyenne | biais moyen | SE du biais | biais/SE |
|---:|---|---:|---:|---:|---:|
| 1600 | 2,3,4,5 | 8.620968 | **-0.016805** | 0.007656 | **-2.20** |

Graines individuelles : -1.65, -0.17, -1.68, -0.22 SE. 

Lecture honnête : à 1600 pas le biais n'est **ni nul ni positif** au sens strict - il est négatif
à -2.2 SE, porté par 2 graines sur 4, avec une SE inter-graines estimée sur 4 points (facteur
d'incertitude ~2). Le biais de discrétisation positif mesuré à 100 pas (+4.0 SE) ne se retrouve
donc pas à 1600 pas ; mais ce résultat ne prouve pas un biais négatif : il montre que la
dispersion inter-graines (0.0077 sur la moyenne) est du même ordre que le biais lui-même. La
question « biais < 1 SE » reste tranchée seulement à 400 pas (+0.06 SE), là où 4 graines
convergent.
