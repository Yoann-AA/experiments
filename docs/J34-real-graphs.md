# J-34 sur graphes réels (M-45)

Date : 2026-12-14. Question de l'issue : « AUC 22.4 vs 0.27 sur un seul graphe - généralise-t-elle ? »
Fini quand : AUC mesurée sur d'autres graphes.

## Dispositif

`science/j34_spectral_forensics.py --real [--nodes=K]` : les graphes de fond ne sont plus le
modèle synthétique « hubs », mais des sous-graphes connectés réels tirés de jeux embarqués
dans networkx 3.4.2 (karate club, Davis Southern women, familles florentines, Les Misérables,
Krackhardt kite). Un « anneau » = le même type de sous-graphe réel avec un cycle planté de
5-8 nœuds + 20 arêtes de camouflage (comme dans le modèle synthétique). Tout le reste du
pipeline est inchangé (signature NetLSD 64-D, z-score sur le fond, requêtes KDE).

Le mode par défaut reproduit exactement la sortie publiée (ring-bg 22.44 vs bg-bg 0.27,
top-8 précision 0.52) - la comparaison est donc valide.

## Résultats (4000 graphes, 8 anneaux injectés, sigma = 0.10)

| condition | ring-bg | bg-bg | top-8 précision | top-8 rappel | ratio N_eff |
|---|---|---|---|---|---|
| synthétique (référence publiée) | 22.44 | 0.27 | 0.52 | 0.59 | 98.7 |
| réel, taille variable (10-40 nœuds) | 0.30 | 0.05 | **0.00** | **0.00** | 366.9 |
| réel, taille fixe 30 nœuds | 2.91 | 0.00 | **0.16** | **0.18** | 19.0 |

## Ce que ça dit

Le pouvoir détecteur ne généralise pas aux graphes réels : la précision top-8 tombe de 0.52
à 0.00 (taille variable) ou 0.16 (taille fixe). Avec taille variable, la variance de la
signature entre sous-graphes réels (densité, taille) domine complètement un petit cycle
planté : l'anneau est plus loin du fond que le fond ne l'est de lui-même (0.30 vs 0.05),
mais ne se distingue plus des autres sous-graphes. La taille fixée à 30 nœuds remonte un
peu le signal (0.16) mais reste 3x sous le synthétique.

Le ratio N_eff reste élevé (367 / 19) : il ne mesure pas la détectabilité, ce qui confirme
que c'est une mauvaise statistique de séparation pour ce problème.

## Limites

- Jeux networkx classiques, petits (10 à 77 nœuds) ; le fond contient des doublons quand
  la taille fixe dépasse la taille d'un jeu (bg-bg = 0.00 le reflète).
- 8 anneaux seulement : précision et rappel ont une variance élevée.
- L'injection (cycle + camouflage) est la même qu'en synthétique, mais rien ne dit qu'elle
  ressemble à une anomalie réelle.

## Risque résiduel

La conclusion négative porte sur ce type d'anomalie plantée et ces 5 jeux ; d'autres
graphes réels ou un autre type d'anomalie pourraient donner un autre résultat. La
reproduction exacte du mode synthétique est vérifiée, pas re-mesurée sur un autre seed.
