# M-48 · J-04 : bornes duales AABB ∩ balle sous cas adversariaux

Machine : Windows, 2 cœurs, 16 Go. Python 3.10.4, numpy.
Script : `experiments/science/j04_dual_bounds.py`.
Registre vérifié : « 0 faux négatif ; borne ball invariante, AABB non ».

Un **faux négatif** pour une borne = `borne > distance_min_vraie`, où
`distance_min_vraie` est le minimum brutal sur toutes les clés du chunk
(`min ‖q − k‖`). Deux tolérances sont comptées :

- **absolue** `1e-9` : la règle exacte du script d'origine (`borne > vrai + 1e-9`) ;
- **relative** `1e-12 · max(1, vrai)` : la même règle, mise à l'échelle de la distance.

## 1. Défaut inchangé (re-vérifié après édition)

```
python experiments/science/j04_dual_bounds.py
```

```
D=64 chunk=256 trials=400
false negatives  AABB: 0   ball: 0   dual: 0  (must be 0)
dual bound mean slack (true - bound): 8.7519  (>=0 = valid)
dual bound tightness: mean bound/true = 0.103

under rotation R:
  ball bound shift: 1.78e-15  (expect ~0 = invariant)
  AABB bound shift: 0.3367  (expect NON-zero)

VERDICT: TRUE (dual bound valid, ball rotation-invariant)
```

Sortie identique à l'avant-édition, ligne pour ligne.

## 2. Édition minimale

Seul fichier touché : `experiments/science/j04_dual_bounds.py`.

- `import os, time` ajouté ;
- fonctions génératrices de familles et `adversarial()` ajoutées en fin de fichier ;
- bloc `if os.environ.get("J04_EXT"): adversarial()`.

Sans variable d'environnement, rien du nouveau code ne s'exécute : la sortie du §1 est
celle d'origine. Les générateurs utilisent chacun `np.random.default_rng(0)`, donc les
comptes sont reproductibles (rejoués deux fois : identiques).

Commande d'extension :

```
$env:J04_EXT="1"; python experiments/science/j04_dual_bounds.py
```

Familles (chunk de 256 clés, sauf `high_dim` en D=2048) :

| famille | ce qu'elle vise |
|---|---|
| `base` | référence gaussienne D=64 |
| `far_query` | requête à 1e6 du chunk (direction aléatoire) |
| `huge_coords` | clés et requête décalées de +1e9 |
| `anisotropic` | clés/requête × `logspace(-6, 6, D)` par dimension |
| `high_dim` | D = 2048 |
| `flat_chunk` | clés sur un plan de rang 2 (bruit 1e-9), D=64 |
| `degenerate` | clés confondues à 1e-12 près |
| `tight_far6` | borne **serrée par construction**, requête à 1e6 |
| `tight_far9` | borne **serrée par construction**, requête à 1e9 |

Les deux dernières familles sont les seules qui peuvent réellement casser une borne
mathématiquement valide : les clés sont sur un segment de rayon 1 centré en `c`, avec une
clé au pôle proche de `q = c + mag·u`. Alors `ball = aabb = vrai` à l'arrondi près, donc
c'est l'arrondi flottant qui décide.

## 3. Résultats mesurés

```
$env:J04_EXT="1"; python experiments/science/j04_dual_bounds.py
```

Faux négatifs, tolérance **absolue 1e-9** (300 essais, 50 pour `high_dim`) :

| famille | faux nég AABB | ball | dual | temps s |
|---|---|---|---|---|
| base | 0 | 0 | 0 | 1.05 |
| far_query | 0 | 0 | 0 | 1.11 |
| huge_coords | 0 | 0 | 0 | 1.10 |
| anisotropic | 0 | 0 | 0 | 1.17 |
| high_dim (D=2048) | 0 | 0 | 0 | 6.86 |
| flat_chunk | 0 | 0 | 0 | 2.02 |
| degenerate | 0 | 0 | 0 | 1.59 |
| tight_far6 | 0 | 0 | 0 | 2.10 |
| tight_far9 | **35** | **45** | **60** | 1.97 |

Temps = un run (bruit : `high_dim` a oscillé entre 6.51 et 7.04 s, `tight_far9`
entre 1.97 et 3.94 s selon la charge machine).

Avec la tolérance **relative 1e-12**, les neuf familles donnent **0 faux négatif** pour
AABB, ball et dual. Écart dual − vrai maximal par famille (mesuré par le script) :
`tight_far6` = 2.33e-10, `tight_far9` = 2.38e-07, toutes les autres = 0.00e+00.

## 4. Verdict

- **Ball invariante, AABB non : confirmé.** Sous rotation R, décalage de la balle
  `1.78e-15` (invariante), décalage AABB `0.3367` (non invariante).
- **0 faux négatif : vrai pour huit familles sur neuf, faux pour `tight_far9` en
  tolérance absolue.** À 1e9 de distance et borne serrée, AABB (35/300), balle (45/300)
  et dual (60/300) dépassent la distance vraie. Le dépassement maximal mesuré est
  `2.38e-07`, soit une erreur relative de l'ordre de `2.4e-16` : ce n'est pas une
  invalidité mathématique des bornes, c'est l'arrondi flottant (ulp ≈ 1e-7 à 1e9) qui
  dépasse la constante absolue `1e-9`.
- **Conséquence honnête.** La règle « 0 faux négatif » du registre n'est vraie qu'à
  tolérance relative. Avec le test absolu d'origine, une décision d'élagage à l'échelle
  1e9 peut, en théorie, écarter un vrai plus proche voisin situé à moins de 2.4e-7.
- **Les autres familles ne cassent rien** : anisotropie, D=2048, chunk plat, chunk
  dégénéré, requête lointaine (1e6) restent tous à 0. Le `huge_coords` (+1e9) reste à 0
  parce que la borne y est très lâche (marge ≫ 1e-7) : seul le cas serré révèle le défaut.

## 5. Non vérifié / risque résiduel

- Une seule graine (`default_rng(0)`) par famille ; pas de balayage de graines.
- Le seul régime qui échoue est `tight_far9` : borne serrée **et** coordonnées ~1e9.
  Les magnitudes intermédiaires (1e6 → 1e9) n'ont été testées qu'à deux points.
- Aucun élagage réel n'est exécuté : on compte la violation de la borne, pas une perte
  effective de voisin dans un index. Le risque de 2.4e-7 est déduit du test de borne,
  pas observé sur un pruneur complet.
- Pas de mesure de vitesse au-delà du temps du script (numpy, un cœur effectif sur ces
  boucles Python).
