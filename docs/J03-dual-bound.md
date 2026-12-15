# J-03 · Borne duale (ellipsoïde) vs borne balle : faux négatifs et taux d'élagage

Critère d'élagage alternatif pour XPv4 factorisé, avec preuve de validité et taux d'élagage
mesuré. Machine : Windows 10, 4 processeurs logiques, Python 3.10.4, numpy 2.2.6.

Script : `science/j03_xpv4_factorized.py` (T = 65536 clés groupées en 16 clusters, ordre
BVH), **non modifié**. Les mesures passent par `science/j03_dual_grid.py`, un pilote qui
importe `run_ext()` : aucune logique n'y est réimplémentée, les bornes et la règle
d'élagage sont celles du script.

## Bornes comparées

- **balle** (Cauchy-Schwarz par bloc) : `s_max <= (q·k̄ + ‖q‖·max_t‖k_t − k̄‖)/√d`.
- **ellipsoïde** (norme duale) : chaque bloc de clés est contenu dans
  `E = {x : (x−c)ᵀA⁻¹(x−c) ≤ 1}`, `c` = centroïde, `A = Σ_t (k_t−c)(k_t−c)ᵀ` ; la fonction
  support de E donne `s_max <= (q·c + √(qᵀAq))/√d`.
  Preuve de validité : `A − uuᵀ` est semi-définie positive pour chaque clé `u = k_t − c`,
  donc chaque clé est dans E ; le support de E majore donc le max réel du bloc.

Règle d'élagage, identique pour les deux bornes : ouvrir le bloc si
`exp(ub − s_max)·(B + ‖v_bloc‖₁) > δ`, avec δ ∈ {1e-4, 1e-2}.

## Métriques

- **faux négatif** : bloc où `ub < max réel du bloc − 1e-9`, la borne étant comparée au max
  bruteforce sur **toutes** les clés du bloc. 0 faux négatif = la borne ne peut pas masquer
  le max.
- **élagués** : blocs fermés / blocs totaux (N = 8192 à B = 8, 4096 à B = 16, 2048 à B = 32).
- **err** : erreur relative L2 `‖out_élagué − out‖ / ‖out‖`, où `out` est la sortie
  d'attention softmax bruteforce sur les T clés.

## Commandes exactes

```powershell
cd experiments
python science/j03_dual_grid.py 1e-4
python science/j03_dual_grid.py 1e-2
```

## Résultats, δ = 1e-4

Faux négatif : **0 pour la balle et 0 pour l'ellipsoïde dans les 27 cellules**.
Les 6 premières lignes de sortie du script (sa table par défaut, inchangée) sont omises.

| d | B | graine | élagués balle | élagués ellipsoïde | err balle | err ellipsoïde |
|---|---|---|---|---|---|---|
| 16 | 8 | 0 | 267/8192 | 513/8192 | 6.17e-07 | 1.35e-06 |
| 16 | 8 | 1 | 0/8192 | 0/8192 | 3.69e-15 | 3.69e-15 |
| 16 | 8 | 2 | 503/8192 | 663/8192 | 1.62e-07 | 2.26e-06 |
| 16 | 16 | 0 | 1/4096 | 142/4096 | 2.14e-08 | 7.06e-07 |
| 16 | 16 | 1 | 0/4096 | 0/4096 | 3.69e-15 | 3.69e-15 |
| 16 | 16 | 2 | 220/4096 | 251/4096 | 1.41e-07 | 1.52e-07 |
| 16 | 32 | 0 | 0/2048 | 0/2048 | 1.62e-14 | 1.62e-14 |
| 16 | 32 | 1 | 0/2048 | 0/2048 | 3.69e-15 | 3.69e-15 |
| 16 | 32 | 2 | 6/2048 | 25/2048 | 1.76e-08 | 4.75e-08 |
| 32 | 8 | 0 | 0/8192 | 469/8192 | 1.30e-14 | 1.70e-06 |
| 32 | 8 | 1 | 0/8192 | 1/8192 | 4.84e-15 | 3.53e-07 |
| 32 | 8 | 2 | 118/8192 | 1694/8192 | 4.21e-08 | 2.99e-06 |
| 32 | 16 | 0 | 0/4096 | 29/4096 | 1.30e-14 | 2.95e-07 |
| 32 | 16 | 1 | 0/4096 | 0/4096 | 4.84e-15 | 4.84e-15 |
| 32 | 16 | 2 | 0/4096 | 392/4096 | 8.14e-15 | 4.15e-07 |
| 32 | 32 | 0 | 0/2048 | 0/2048 | 1.30e-14 | 1.30e-14 |
| 32 | 32 | 1 | 0/2048 | 0/2048 | 4.84e-15 | 4.84e-15 |
| 32 | 32 | 2 | 0/2048 | 9/2048 | 8.14e-15 | 2.21e-08 |
| 64 | 8 | 0 | 0/8192 | 501/8192 | 7.57e-15 | 4.20e-07 |
| 64 | 8 | 1 | 0/8192 | 0/8192 | 1.03e-14 | 1.03e-14 |
| 64 | 8 | 2 | 0/8192 | 0/8192 | 1.16e-14 | 1.16e-14 |
| 64 | 16 | 0 | 0/4096 | 192/4096 | 7.57e-15 | 3.50e-07 |
| 64 | 16 | 1 | 0/4096 | 0/4096 | 1.03e-14 | 1.03e-14 |
| 64 | 16 | 2 | 0/4096 | 0/4096 | 1.16e-14 | 1.16e-14 |
| 64 | 32 | 0 | 0/2048 | 0/2048 | 7.57e-15 | 7.57e-15 |
| 64 | 32 | 1 | 0/2048 | 0/2048 | 1.03e-14 | 1.03e-14 |
| 64 | 32 | 2 | 0/2048 | 0/2048 | 1.16e-14 | 1.16e-14 |

Agrégats (sortie du pilote, 27 cellules par critère) :

```
# ball: false_neg total 0, opened mean 99.4% (min 93.9%, max 100.0%), max rel_err 6.17e-07
# ell: false_neg total 0, opened mean 97.3% (min 79.3%, max 100.0%), max rel_err 2.99e-06
```

## Résultats, δ = 1e-2

Faux négatif : **0 pour la balle et 0 pour l'ellipsoïde dans les 27 cellules**.

| d | B | graine | élagués balle | élagués ellipsoïde | err balle | err ellipsoïde |
|---|---|---|---|---|---|---|
| 16 | 8 | 0 | 577/8192 | 1960/8192 | 4.77e-05 | 5.96e-04 |
| 16 | 8 | 1 | 4/8192 | 581/8192 | 1.26e-05 | 3.42e-04 |
| 16 | 8 | 2 | 2458/8192 | 4619/8192 | 8.58e-05 | 6.02e-04 |
| 16 | 16 | 0 | 257/4096 | 339/4096 | 1.34e-06 | 8.22e-05 |
| 16 | 16 | 1 | 0/4096 | 4/4096 | 3.69e-15 | 1.93e-05 |
| 16 | 16 | 2 | 755/4096 | 1247/4096 | 2.52e-05 | 8.95e-05 |
| 16 | 32 | 0 | 128/2048 | 128/2048 | 1.32e-06 | 1.32e-06 |
| 16 | 32 | 1 | 0/2048 | 0/2048 | 3.69e-15 | 3.69e-15 |
| 16 | 32 | 2 | 212/2048 | 206/2048 | 6.14e-06 | 5.72e-06 |
| 32 | 8 | 0 | 498/8192 | 2285/8192 | 2.02e-06 | 7.05e-04 |
| 32 | 8 | 1 | 165/8192 | 2450/8192 | 9.12e-06 | 5.00e-04 |
| 32 | 8 | 2 | 2334/8192 | 5392/8192 | 1.10e-05 | 2.81e-04 |
| 32 | 16 | 0 | 248/4096 | 301/4096 | 1.99e-06 | 5.04e-05 |
| 32 | 16 | 1 | 0/4096 | 572/4096 | 4.84e-15 | 7.70e-05 |
| 32 | 16 | 2 | 797/4096 | 1948/4096 | 3.29e-06 | 6.49e-05 |
| 32 | 32 | 0 | 117/2048 | 123/2048 | 1.81e-06 | 1.97e-06 |
| 32 | 32 | 1 | 0/2048 | 4/2048 | 4.84e-15 | 2.55e-06 |
| 32 | 32 | 2 | 270/2048 | 465/2048 | 1.01e-06 | 5.69e-06 |
| 64 | 8 | 0 | 500/8192 | 2599/8192 | 4.24e-07 | 6.04e-04 |
| 64 | 8 | 1 | 0/8192 | 1710/8192 | 1.03e-14 | 2.65e-04 |
| 64 | 8 | 2 | 0/8192 | 2162/8192 | 1.16e-14 | 7.72e-04 |
| 64 | 16 | 0 | 205/4096 | 546/4096 | 3.82e-07 | 5.52e-05 |
| 64 | 16 | 1 | 0/4096 | 195/4096 | 1.03e-14 | 3.50e-05 |
| 64 | 16 | 2 | 0/4096 | 124/4096 | 1.16e-14 | 3.77e-05 |
| 64 | 32 | 0 | 3/2048 | 125/2048 | 4.63e-08 | 4.21e-07 |
| 64 | 32 | 1 | 0/2048 | 0/2048 | 1.03e-14 | 1.03e-14 |
| 64 | 32 | 2 | 0/2048 | 0/2048 | 1.16e-14 | 1.16e-14 |

Agrégats :

```
# ball: false_neg total 0, opened mean 93.7% (min 70.0%, max 100.0%), max rel_err 8.58e-05
# ell: false_neg total 0, opened mean 82.6% (min 34.2%, max 100.0%), max rel_err 7.72e-04
```

Les cellules communes avec la première mesure graine 0 (`docs/M08-j03-dual-bound.md`)
se reproduisent : d = 16, B = 8, graine 0, δ = 1e-4 → balle 96.74 % ouverts / 6.17e-07,
ellipsoïde 93.74 % / 1.35e-06 (document précédent : 96.7 % / 93.7 %, mêmes erreurs).

## Claims TRUE / FALSE

Mesuré sur 108 runs (27 cellules × 2 bornes × 2 tolérances) :

- **TRUE** : 0 faux négatif partout. La borne n'est jamais sous le max réel d'un bloc,
  pour aucune des deux bornes, à aucune des deux tolérances.
- **TRUE** : le résultat élagué reste égal au bruteforce à la tolérance près. Erreur
  relative maximale 2.99e-06 (δ = 1e-4) et 7.72e-04 (δ = 1e-2), toutes deux très en dessous
  de δ. Quand aucun bloc n'est élagué, l'écart n'est que du bruit de sommation
  (≤ 1.62e-14).
- **TRUE** : l'ellipsoïde élague plus en moyenne. À δ = 1e-2, 17.4 % de blocs élagués en
  moyenne contre 6.3 % pour la balle (≈ 2.8x) ; à δ = 1e-4, 2.7 % contre 0.6 %. Meilleure
  cellule (d = 32, B = 8, graine 2) : 1694/8192 (20.7 %) élagués contre 118/8192 (1.4 %) à
  δ = 1e-4, et 5392/8192 (65.8 %) contre 2334/8192 (28.5 %) à δ = 1e-2.
- **TRUE (dérivation)** : le jeton du max global n'est jamais élagué. Le bloc qui contient
  le max vérifie `ub ≥ s_max` (conséquence du 0 faux négatif), donc sa masse majorée vaut
  `exp(ub − s_max)·(B + ‖v‖₁) ≥ B(1 − 1e−9) > δ` ; le max des scores et son jeton sont donc
  identiques au bruteforce. Ce n'est pas une mesure séparée.
- **FALSE** : « le résultat élagué est identique bit à bit au bruteforce ». Dès qu'un bloc
  est élagué, la masse abandonnée change la sortie (erreurs mesurées ci-dessus) ; seules
  les cellules sans élagage sont identiques à la précision machine.
- **FALSE** : « l'ellipsoïde est toujours plus serré que la balle ». Ce n'est pas un
  théorème (`√(qᵀAq)` peut atteindre `√B·rad > rad`) et c'est contredit par la mesure :
  d = 16, B = 32, graine 2, δ = 1e-2 → 206/2048 élagués par l'ellipsoïde contre 212/2048
  par la balle (1 cellule sur 27 à ce δ).

## Verdict

Le critère alternatif tient ses deux promesses mesurables : **la borne est prouvée valide
et mesurée sans faux négatif** (0/108), et **son taux d'élagage est mesuré, supérieur à
celui de la balle en moyenne** (82.6 % de blocs ouverts contre 93.7 % à δ = 1e-2). L'écart
reste toutefois modeste en absolu : à δ = 1e-4, tolérance usuelle du script, l'ellipsoïde
ouvre encore 97.3 % des blocs en moyenne (79.3 % au mieux), et l'élagage ne devient franc
qu'à δ = 1e-2, où l'erreur relative acceptée monte à 7.72e-04. L'ellipsoïde aide surtout
sur les petits blocs (B = 8) et peut être moins serré que la balle sur les gros blocs.

## Non vérifié / risque résiduel

- Données synthétiques seulement : 16 clusters gaussiens, T = 65536, d ≤ 64, 3 graines.
  Des clés réelles (attention Qwen) ne sont pas des clusters gaussiens ; les taux
  d'élagage dépendent fortement de la distribution.
- L'erreur relative est une borne empirique : la garantie mathématique porte sur la masse
  softmax abandonnée (≤ δ par bloc fermé), pas directement sur l'erreur L2 de sortie ; les
  deux vont dans le même sens sans être la même quantité. Aucune configuration ne garantit
  a priori err ≤ δ.
- Pas de gain de vitesse mesuré : le calcul de la borne est O(B·d) par bloc et l'élagage
  n'est pas matérialisé dans un noyau ; un vrai kernel devrait sauter les blocs fermés.
  Les temps par run ne sont pas rapportés (bruit de ±0.2 s).
- Le 0 faux négatif est mesuré avec une tolérance de 1e-9 (bruit flottant) ; une violation
  plus petite que cette tolérance ne serait pas vue.
- La préservation du jeton d'argmax est déduite du 0 faux négatif, pas vérifiée jeton par
  jeton.

Résumé en une ligne : borne duale valide (0 faux négatif sur 108 runs) et plus élaguante
que la balle en moyenne (82.6 % de blocs ouverts contre 93.7 % à δ = 1e-2, erreur relative
≤ 7.72e-04), mais l'élagage reste marginal à δ = 1e-4 (97.3 % ouverts) et aucun gain de
vitesse n'est mesuré.
