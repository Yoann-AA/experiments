# M-28 · J-08 marginalisation à 2^21 (scale-up)

Date : 2026-12-13 · Machine : Windows, 4 processeurs logiques (2 cœurs), 16 Go RAM
Python 3.10.4, numpy 2.2.6

## Édition

Édition minimale de `experiments/science/j08_subset_marginalization.py` : une variable
d'environnement `J08_NV` (défaut 20, inchangé) règle le nombre de variables binaires.

```python
NV = int(os.environ.get("J08_NV", 20))  # variables (20 default, 21 = 2M scale-up)
```

## Commandes exactes

```
# défaut (2^20), re-vérifié après l'édition
python experiments\science\j08_subset_marginalization.py

# scale-up (2^21)
$env:J08_NV=21; Measure-Command { python experiments\science\j08_subset_marginalization.py }
```

## Résultats mesurés

Joint : tenseur (2,)*NV, uniforme aléatoire normalisé. Exactitude : `np.allclose` (atol 1e-15)
de la marge vectorisée (`J.sum(axis=complement)`) contre l'accumulation force brute
(boucle Python sur tous les indices).

| taille | sous-ensemble gardé | exact vs brute | speedup vs brute | temps vectorisé | temps brute |
|---|---|---|---|---|---|
| 2^20 (1 048 576) | [0, 5, 11, 19] | True | 436x | 50.04 ms | 21 821.0 ms |
| 2^20 | [3, 7] | True | 4 438x | 3.11 ms | 13 791.1 ms |
| 2^20 | 9 axes pairs | True | 45x | 440.02 ms | 19 886.8 ms |
| 2^21 (2 097 152) | [0, 5, 11, 19] | True | 91x | 201.41 ms | 18 424.4 ms |
| 2^21 | [3, 7] | True | 3 219x | 5.97 ms | 19 208.5 ms |
| 2^21 | 9 axes pairs | True | 79x | 500.77 ms | 39 539.3 ms |

Marge complète (normalisation) : somme = 1.000000 aux deux tailles.
Durée totale du run 2^21 : **78.4 s** (sous la limite de ~3 minutes).

## Vérifications

- Exactitude vérifiée contre la force brute pour **chaque** sous-ensemble testé, aux deux
  tailles (6 comparaisons, toutes True). Aucun chiffre n'est extrapolé.
- Le 3257x du registre était à échelle réduite et **dépend de la machine** : à 2^20 sur
  cette machine le maximum mesuré est 4 438x ([3, 7]) ; un run antérieur du même script a
  donné 369x / 6 431x / 114x pour les mêmes sous-ensembles. Le bruit inter-run sur les temps
  brute force dépasse 2x (9.3 s vs 21.8 s pour [0,5,11,19] à 2^20) : seule l'exactitude est
  stable, les speedups sont indicatifs.

## Verdict

À 2^21 : marginalisation sur sous-ensemble arbitraire **exacte** (contre la force brute,
pour chaque sous-ensemble testé), vectorisée 79x à 3 219x plus rapide que la boucle brute,
run complet en 78.4 s. La promesse tient à 2M d'entrées ; les facteurs de speedup sont
machine- et run-dépendants et ne doivent pas être cités comme une constante.
