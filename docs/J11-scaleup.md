# J-11 — CP tensor glouton rang-1 : le multi-init aide-t-il ?

Machine : 2 cœurs, 16 Go. Script : `experiments/science/j11_cp_tensor.py` (numpy).
Résultat du registre : « monotone, suboptimal ».

## 1. Ce que fait l'expérience

Tenseur aléatoire gaussien `T` de forme 8×8×8 (`n = 8`, `||T|| = 22.853`), graine 0.
On approche `T` par une somme de `R` termes rang-1 (CP) choisis **gloutonnement** : à chaque
étape on cherche la meilleure approximation rang-1 du résidu par itération de puissance
(200 itérations), on la soustrait, et on mesure `||résidu|| / ||T||` pour `R = 1..10`.
Comparaison avec une troncature HOSVD (Tucker) de rang multilinéaire `R`.

Tenseur : 8×8×8, 512 coefficients. Rang : `R = 1..10` termes (10 itérations gloutonnes).
Vérification de l'erreur : reconstruction dense explicite `T - Σ λ a⊗b⊗c` (voir §4).

## 2. Exécution telle quelle (comportement d'origine)

```
cd C:\Users\Yuri\Documents\papersclean
python experiments\science\j11_cp_tensor.py
```

```
3D tensor (8, 8, 8), ||T||=22.853, inits=1, seed=0
  R   greedy CP  HOSVD(Tucker)
  1      0.9490         0.9946
  2      0.9001         0.9162
  3      0.8563         0.8706
  4      0.8252         0.8122
  5      0.7900         0.7340
  6      0.7549         0.6186
  7      0.7230         0.4271
  8      0.6836         0.0000
  9      0.6423         0.0000
 10      0.6126         0.0000
```

Lecture honnête : le CP glouton décroît de façon monotone (garanti : soustraire le meilleur
terme rang-1 ne peut pas augmenter `||résidu||`), mais reste très au-dessus du HOSVD à rang
égal jusqu'à R = 7 (1.7× l'erreur HOSVD à R = 7). Le « 612624639.3× » affiché par la version
d'origine à R = 10 n'a aucun sens : à `R = 8 = n` le HOSVD est **exact** (erreur 0), donc le
rapport est une division par ~0. La ligne de rapport est maintenant imprimée au dernier R où
le HOSVD n'est pas exact (R = 7).

## 3. Modification testée : plusieurs inits à budget de calcul constant

Édition minimale dans `experiments/science/j11_cp_tensor.py` :

- `best_rank1(X, iters=200, n_inits=1)` : `n_inits` inits aléatoires, chacune recevant
  `iters // n_inits` itérations de puissance, et on **garde celle qui capture le plus d'énergie**
  (`|λ|` maximal, car `||X - λa⊗b⊗c||² = ||X||² - λ²`). Budget total identique : 200 itérations.
- Options `--inits` (défaut 1) et `--seed` (défaut 0) ; avec les défauts, la sortie est
  **numériquement identique** à l'originale (0.6126 à R = 10, vérifié).
- Impression d'une ligne `RESULT ...` (erreur, erreur dense, temps) pour la collecte.

Balayage : `--inits ∈ {1, 2, 4, 8, 20}` × `--seed ∈ {0..4}` (5 tenseurs différents), 25 exécutions.

```
foreach ($i in 1,2,4,8,20) { foreach ($s in 0,1,2,3,4) {
  python experiments\science\j11_cp_tensor.py --inits $i --seed $s | Select-String '^RESULT' } }
```

## 4. Vérification de l'erreur (reconstruction dense directe)

Le script reconstruit maintenant l'approximation entière en dense
(`approx = Σ λ a⊗b⊗c`) et compare `||T - approx|| / ||T||` à l'erreur suivie par le résidu,
avec un `assert` à `1e-10`. **L'assertion est passée dans les 25 exécutions** (chaque ligne
`RESULT` a `err_R10` égal à `dense`, par ex. `0.612625 dense=0.612625`). Les nombres du
tableau ci-dessous sont donc mesurés, et non une accumulation d'erreurs de résidu.

## 5. Résultats

Erreur relative à R = 10, moyenne sur 5 graines, [min–max] sur ces graines.

| init | erreur (R=10) | temps (s) |
|---|---|---|
| 1 (défaut) | 0.598327 [0.588343 – 0.612625] | 5.10 [3.53 – 6.61] |
| 2 | 0.597084 [0.589073 – 0.610913] | 2.44 [1.67 – 3.68] |
| 4 | 0.596657 [0.589810 – 0.609179] | 4.19 [2.86 – 5.68] |
| 8 | 0.596024 [0.588023 – 0.611405] | 3.84 [1.41 – 9.24] |
| 20 | 0.597658 [0.589861 – 0.611270] | 6.53 [1.48 – 10.87] |

Erreur par graine (pour voir la dispersion) :

| init \ graine | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 1 | 0.612625 | 0.604113 | **0.588343** | 0.592820 | 0.593734 |
| 2 | 0.610913 | 0.603328 | 0.590049 | **0.589073** | 0.592059 |
| 4 | **0.609179** | 0.602026 | 0.590820 | 0.589810 | 0.591449 |
| 8 | 0.611405 | 0.602246 | 0.588866 | 0.589578 | **0.588023** |
| 20 | 0.611270 | **0.601748** | 0.591717 | 0.589861 | 0.593694 |

## 6. Verdict

**NON, le multi-init n'aide pas de façon significative.**

- Meilleur gain moyen : 0.598327 (init = 1) → 0.596024 (init = 8), soit **−0.0023 d'erreur
  (−0.38 % relatif)**. Comparaison appariée par tenseur (1 init vs 8 inits) : gain positif sur
  4 graines sur 5 (+0.0012, +0.0019, −0.0005, +0.0032, +0.0057), moyenne +0.0023.
- La dispersion entre graines est **0.0243** à init = 1, soit ~10× le gain du multi-init : le
  choix du tenseur compte bien plus que le nombre d'inits.
- Aucun init n'est systématiquement gagnant : le meilleur est 4, 20, 1, 2, 8 selon la graine.
  Le meilleur run global (0.588023, init = 8, graine 4) ne bat le meilleur run à 1 init
  (0.588343, graine 2) que de 0.0003.
- Les temps ne sont pas interprétables : le travail est identique par construction
  (10 termes × 200 itérations), et les temps varient de 1.4 s à 10.9 s sans tendance liée à
  `--inits` (machine à 2 cœurs, exécutions sérialisées, bruit de charge).

Conclusion : l'initialisation gloutonne est bien sous-optimale, mais le multi-init ne la
corrige pas. Hypothèse (non mesurée ici) : à n = 8, l'itération de puissance converge déjà
vers le même rang-1 dominant quel que soit l'init, et le vrai défaut est l'absence de
**raffinement conjoint** des facteurs accumulés (type ALS sur les R termes).
Le multi-init ne corrige pas ça ; c'est la piste à tester ensuite.

`--inits` reste disponible (défaut 1 = comportement d'origine).

## 7. Limites et risque résiduel

- 5 graines seulement : les écarts de ~0.002 sont au niveau du bruit d'échantillonnage.
- Une graine change à la fois le tenseur `T` et les inits : la dispersion mesurée est donc une
  borne supérieure de la dispersion due aux seuls inits.
- Le rang-1 de chaque étape est approché par itération de puissance (200 itérations) : ce n'est
  pas le rang-1 exact (SVD de dépliage), mais la convergence est bonne à n = 8.
- La comparaison HOSVD n'a de sens que pour R ≤ 7 (à R ≥ 8 = n, le HOSVD est exact par construction).
