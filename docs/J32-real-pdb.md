# J-32 sur une vraie structure PDB (M-44)

Date : 2026-12-15. Question de l'issue : « le gain est prouvé sur manifold synthétique
seulement. » Fini quand : gain mesuré sur une vraie structure PDB.

## Dispositif

`science/j32_protein_loop.py --pdb 1D3Z` : au lieu du manifold synthétique (arc + modes
sinusoïdaux), les conformations sont de **vraies conformations** - chaque fenêtre de 32
résidus de chaque modèle de l'ensemble NMR de l'ubiquitine humaine 1D3Z (RCSB, téléchargé
et mis en cache dans `science/data/1D3Z.pdb`). 11 modèles x 45 fenêtres = **495
conformations réelles**, bibliothèque 372 / requêtes 123, mêmes ancres (16 résidus),
même masque (16 résidus), même pipeline (superposition Kabsch sur les ancres, noyau
Boltzmann, bornes AABB par chunks).

## Résultats

| | synthétique (N=16384) | réel PDB (N=495) |
|---|---|---|
| oracle | 0.0000 | 0.0000 |
| R0 (moyenne inconditionnelle) | 0.2045 | 6.312 |
| R1 (plus proche voisin) | **0.1151** | 0.089 |
| noyau (posterior mean) | 0.1442 | **0.077** |
| noyau bat R0 | oui | oui |
| noyau bat R1 | **non** | oui (de peu) |
| chunks AABB ouverts | 99.86 % | 66.08 % |

(RMSD de la boucle masquée, en Å, moyenne ± écart-type.)

## Ce que ça dit

1. Sur les vraies conformations, l'estimation par noyau est **précise** (0.077 Å) et bat
   les deux baselines - mais de peu face au plus proche voisin (0.089 Å, soit 14 %).
2. Sur le manifold synthétique publié, le noyau **perd** face au plus proche voisin
   (0.144 vs 0.115) : la claim n'était déjà pas soutenue en synthétique.
3. L'élagage AABB est **bien plus faible** sur données réelles (66 % de chunks ouverts
   contre 99.9 %) : l'ensemble NMR est très resserré (h = 0.31 Å), les bornes par chunks
   ne séparent donc presque rien. Avec N=495 on est de toute façon très loin de l'échelle
   du papier (2^20).

## Limites (importantes)

- Un seul protéine, un seul ensemble NMR : 11 modèles indépendants seulement ; les 45
  fenêtres par modèle se chevauchent donc fortement (échantillons corrélés, le split
  bibliothèque/requêtes n'est pas i.i.d.).
- N=495, pas 2^20 ; chunk de 32 au lieu de 128.
- La comparaison au synthétique utilise un autre N et un autre manifold.

## Risque résiduel

Avec un vrai ensemble conformational large et non corrélé (MD ou structures homologues),
la conclusion « noyau vs plus proche voisin » pourrait changer ; ici, 11 modèles corrélés
donnent un avantage mince (0.012 Å) qui n'est pas significatif.
