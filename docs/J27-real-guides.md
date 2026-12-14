# J-27 sur guides réels (M-41)

Date : 2026-12-15. Question de l'issue : « BVH exact mais plus lent que la brute sur données
synthétiques. Fini quand : gain mesuré sur guides réels. »

## Dispositif

`science/j27_crispr.py --real` : les loci ne sont plus des séquences aléatoires uniformes,
mais les **2497 fenêtres de 16 nt** qui chevauchent l'ARNm réel de TP53 (NM_000546.6, NCBI
E-utilities, fichier `science/data/tp53_NM_000546.fasta`). Le guide interrogé est la fenêtre
#1248 avec 3 substitutions ; les requêtes de contrôle sont 5 fenêtres réelles tirées au hasard.
Le mode synthétique par défaut est inchangé (erreur max 5.3e-16, M=4096/65536).

## Résultats

| | synthétique M=4096 | réel TP53 M=2497 |
|---|---|---|
| exactitude Z vs brute | 5.68e-14 | **0.00** (et 1.14e-13 sur 5 requêtes) |
| feuilles évaluées | 26/4096 (0.63 %) | **21/2497 (0.84 %)** |
| bornes valides (auto-contrôle) | - | **oui** (marge min 0.0) |
| BVH ms/requête | 13.49 | 17.87 |
| brute ms/requête | 0.73 | 0.63 |
| **gain BVH** | **0.05x** | **0.04x** |

## Ce que ça dit

- L'**exactitude** et l'**élagage** généralisent : sur une vraie séquence, 99.2 % des loci
  sont élagués et Z est identique à la brute (erreur relative 0.0).
- Le **gain de vitesse ne se matérialise pas** : la BVH est ~25-28x plus lente que la force
  brute numpy, sur synthétique comme sur réel. La traversée d'arbre en Python coûte plus cher
  que le produit matrice-vecteur vectorisé qu'elle évite ; l'élagage élimine 99 % des feuilles
  mais visite encore ~2100 nœuds un par un.
- Le résultat est donc **négatif et confirmé sur données réelles** : à cette échelle et en
  Python, la BVH ne gagne pas. Elle ne pourrait gagner qu'avec une implémentation compilée et
  un M bien plus grand (le papier : 2^20 loci), où le coût par feuille domine.

## Limites

- Un seul gène (TP53), fenêtres chevauchantes donc très redondantes ; un génome complet
  serait plus proche du problème d'off-target.
- Les poids w_p restent inventés (le papier n'en donne pas), beta = 18 comme dans le papier.
- Chronométrage sur cette machine (i7-7660U), à ±2-4x près ; l'erreur relative d'exactitude
  n'en dépend pas.

## Risque résiduel

Le verdict « plus lent » pourrait s'inverser à M = 2^20 avec du code compilé ; je n'ai mesuré
que M <= 65536 en Python.
