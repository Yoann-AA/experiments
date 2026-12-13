# J-22 (XENO-DP-ORACLE) : mécanisme de Laplace, epsilon exact, et composition

Machine : 2 cœurs, 16 Go. Python 3.10.4, numpy 2.2.6.
Script : `experiments/science/j22_dp_oracle.py` (seul fichier modifié).

## 1. Le script d'origine

Requête de comptage `f(D) = 500` sur une base binaire, base voisine `D'` avec `f(D') = 501`
(sensibilité 1). Le mécanisme de Laplace ajoute `Lap(1/eps)`.

Ce qui est vérifié :

- l'échelle du bruit vaut bien `1/eps` (écart-type empirique sur 2 000 000 tirages) ;
- la garantie eps-DP par le **rapport de densités exact** `p(x|D)/p(x|D')` sur une grille de 4000
  points, comparé à `e^eps`. Les densités sont les formules analytiques de Laplace, donc ce
  rapport est calculé exactement sur la grille (le supremum est atteint près de la frontière
  des deux pics, la grille l'encadre) ;
- le compromis utilité/vie privée (MAE décroît quand eps croît).

`max ratio` égale `e^eps` à l'affichage près (1.1052, 1.6487, 2.7183, 7.3891) : la borne est
**atteinte**, pas seulement respectée. Le mécanisme de Laplace à sensibilité 1 est donc
eps-DP avec un epsilon serré.

## 2. Extension : composition de deux mécanismes

Ajout : `--compose`. Sans l'option, la sortie d'origine est **identique** (vérifié).
Deux mécanismes de Laplace, sensibilité 1 chacun, échelles `b1 = 1/eps1`, `b2 = 1/eps2`.

Densité exacte de `Lap(b1) + Lap(b2)` (convolution, forme fermée, écrite en log pour rester
stable dans les queues) :

- `b1 == b2` : `(|t| + b) e^{-|t|/b} / (4 b²)`
- sinon : `(b1 e^{-|t|/b1} - b2 e^{-|t|/b2}) / (2 (b1² - b2²))`

L'epsilon exact composé est `sup_t log[p(t|D)/p(t|D')]` avec `D' = D + 1`, calculé par
**énumération sur la densité composée** : grille dense sur ±60(b1+b2), raffinement local
(4 zooms), plus un balayage de queue (le sup est approché lentement dans la queue quand
`b1 == b2`, une fenêtre finie seule le sous-estimerait). Ce n'est **pas** `eps1 + eps2`.

Contrôle interne de la forme fermée (assertions) : elle intègre à 1 (à 1e-6 près) pour
(0.5, 0.5), (2, 1), (10, 1) ; et la branche `b1 == b2` est bien la limite de la branche générale.

## 3. Résultats mesurés

| cas (eps1, eps2) | eps exact composé | eps naïf (somme) | écart | écart relatif |
|---|---|---|---|---|
| 0.1, 0.1 | 0.100037 | 0.200000 | 0.099963 | 49.98 % |
| 0.1, 0.5 | 0.100037 | 0.600000 | 0.499963 | 83.33 % |
| 0.5, 1.0 | 0.500000 | 1.500000 | 1.000000 | 66.67 % |
| 1.0, 1.0 | 1.000000 | 2.000000 | 1.000000 | 50.00 % |
| 1.0, 2.0 | 1.000000 | 3.000000 | 2.000000 | 66.67 % |
| 2.0, 2.0 | 2.000000 | 4.000000 | 2.000000 | 50.00 % |

Observation mesurée : l'epsilon exact composé vaut **le maximum** des deux epsilons
(`max(eps1, eps2)`) à 4e-5 près sur tous les cas (l'écart résiduel en 0.1, 0.1 vient du
supremum approché dans la queue, pas d'un défaut du modèle). La composition de deux mécanismes
de Laplace de même sensibilité ne coûte donc, à ce niveau de mesure, rien de plus que le plus
grand des deux : c'est le comportement du budget « à queue lourde » de Laplace, très différent
du pire cas additif. L'écart avec la somme est de 50 % à 83 %.

## 4. Commandes exactes

```
python experiments\science\j22_dp_oracle.py
python experiments\science\j22_dp_oracle.py --compose
```

Durée mesurée : ~47 s (mode par défaut), ~30 s (`--compose`, qui inclut aussi le mode par défaut).

## 5. Verdict

**VRAI (mesuré).** Le script d'origine vérifie correctement eps-DP pour le mécanisme de
Laplace simple (borne atteinte). La composition est vérifiée par énumération de la densité
composée : l'epsilon exact composé est le maximum des deux epsilons (à 4e-5 près), et la
somme `eps1 + eps2` est une borne supérieure valide mais **très lâche** (50 % à 83 % d'écart
relatif sur ces cas).

Risque résiduel / non vérifié :

- l'epsilon composé est un supremum numérique, pas une preuve symbolique : il est encadré par
  la grille et le balayage de queue mais pas démontré exact ; la valeur vraie peut dépasser
  légèrement ce qui est affiché ;
- seules deux mécanismes de Laplace, de sensibilité 1, sont testés ; la composition plus
  longue (k mécanismes) ou d'autres mécanismes (Gaussien) n'est pas couverte ;
- la valeur affichée dépend de la machine pour l'écart-type empirique (graine fixée `0`, donc
  reproductible, mais les chiffres à 3 décimales du MAE et de l'écart-type restent des
  estimations Monte-Carlo).
