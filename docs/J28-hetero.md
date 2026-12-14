# J-28 en milieu plus hétérogène (M-42)

Date : 2026-12-14. Question de l'issue : « 52 % de chunks : sur un milieu plus dur ? »
Fini quand : taux et gain mesurés en milieu plus hétérogène.

## Dispositif

`science/j28_acoustic_surgery.py` paramétré : le « milieu » est la bibliothèque de
fronts d'onde (N=8192 vecteurs unitaires 64-D), construit comme `NCLUSTERS` centres
aléatoires + bruit gaussien d'écart `NOISE`, renormalisé. Plus de centres et plus de
bruit = milieu plus hétérogène. L'oracle (force brute FP64) certifie chaque tirage.
Options ajoutées : `--clusters=`, `--noise=`, `--draws=` (défauts = valeurs d'origine).

Commande : `python science/j28_acoustic_surgery.py --clusters=64 --noise=0.1`

## Résultats (20 tirages, 512 chunks de 16, c0 = 0.01)

| clusters | bruit | chunks ouverts / itération | itérations | suppression médiane | rétention |
|---|---|---|---|---|---|
| 8  | 0.02 | 51.8 % | 3.6 | 4.9x | 0.647 |
| 8  | 0.10 | 26.1 % | 3.8 | 9.5x | 0.603 |
| 32 | 0.06 | 30.9 % | 4.1 | 12.5x | 0.605 |
| 64 | 0.02 | 53.7 % | 4.0 | 7.7x | 0.558 |
| 64 | 0.10 | 23.8 % | 4.0 | 14.9x | 0.592 |

La première ligne **reproduit exactement** les chiffres publiés de J-28 (51.8 %, 3.6,
4.9x, 0.647), donc les autres lignes sont comparables.

## Ce que ça dit

1. **Le taux d'ouverture ne monte pas en milieu plus dur : il descend.** C'est le
   *bruit* qui le fait baisser (8 clusters : 51.8 % -> 26.1 % quand le bruit passe de
   0.02 à 0.10), pas le nombre de structures (8 -> 64 clusters à bruit fixe : 51.8 % ->
   53.7 %, quasi inchangé).
2. **Le gain, lui, augmente** : suppression médiane de l'organe 4.9x -> 14.9x, avec un
   minimum par tirage qui passe de 1.0x à 5.7x. La rétention de la cible baisse un peu
   (0.647 -> 0.558-0.605).
3. **La certification reste exacte partout** : 0/20 désaccord avec l'oracle dans les
   cinq cellules - aucun faux négatif, quel que soit le milieu.

Interprétation prudente : plus de bruit éloigne chaque vecteur de son centre, donc le
majorant par boule est plus lâche en valeur absolue mais l'optimum de Dinkelbach est
mieux séparé des autres chunks, ce qui élague plus tôt. Le mécanisme exact n'est pas
démontré ici - seul le fait mesuré l'est.

## Limites

- « Milieu plus hétérogène » est modélisé par la dispersion des fronts d'onde ; le
  milieu acoustique réel de l'article n'est pas ce modèle synthétique.
- c0 = 0.01 plancher I_B : la suppression est plafonnée, la comparaison au 1e6x de
  l'article (qui exclut c0) reste hors de portée à cette échelle.
- 20 tirages, 512 chunks (l'article : 1M vecteurs, 65 536 chunks).

## Risque résiduel

Les tendances (bruit = frein à l'ouverture, gain en suppression) sont mesurées à
N=8192 ; à N=1M les proportions peuvent différer, l'ordre des facteurs n'est pas garanti.
