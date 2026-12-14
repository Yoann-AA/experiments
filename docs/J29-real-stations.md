# J-29 avec stations réelles (M-43)

Date : 2026-12-15. Question de l'issue : « le piège des stations mortes est démontré ; la solution
généralise-t-elle ? » Fini quand : résultat sur un catalogue réel de stations.

## Dispositif

`science/j29_hypocenter.py --stations=parkfield` : les 8 stations uniformes dans [-50, 50]²
sont remplacées par 8 vraies stations du réseau NC autour de Parkfield, CA (service FDSN
EarthScope, relevé du 2026-12-15), choisies par échantillonnage du point le plus éloigné
parmi les 26 présentes dans la fenêtre - aucune sélection à la main. Elles sont projetées
en km (x est, y nord) puis uniformément remises à l'échelle du domaine. La graine est
consommée de la même façon dans les deux modes, donc Q, le bruit et tout l'aval sont
identiques : seule la géométrie des stations change.

Le mode par défaut reproduit exactement les chiffres publiés (6.4e-14 km, 25.78 %,
31.36 km, lambda 3.60) - la comparaison est valide.

## Résultats (32³ hypocentres, 8 stations, 3 hors ligne [2,5,7], beta=4)

| | stations uniformes | stations réelles (Parkfield) |
|---|---|---|
| exactitude vs force brute (moyenne) | 6.4e-14 km | **3.6e-14 km** |
| exactitude vs force brute (écart-type) | 5.1e-13 km | **9.4e-14 km** |
| blocs ouverts | 25.78 % | **41.41 %** (papier : 0.708 %) |
| piège Q_hors-ligne = 0 | 31.36 km | 23.54 km |
| résidu avec masque actif | **0.00 km** | **0.00 km** |
| demix lambda | 3.60 (vrai 3.5) | 3.60 (vrai 3.5) |
| demix écart au postérieur propre | 12.19 km | **6.28 km** |
| écart-type postérieur profondeur | 3.7 km | **9.8 km** |

## Ce que ça dit

La **solution** généralise : avec la géométrie réelle, le masque actif garde un résidu exact
(0.00 km), l'inférence reste exacte à 1e-14 km près du force brute, et la déminxation retrouve
le même ratio (3.60) avec un écart deux fois plus petit (6.28 vs 12.19 km).

Le **gain d'élagage** est moins bon : 41.41 % de blocs ouverts au lieu de 25.78 %, parce que
les stations réelles sont concentrées le long de la faille de San Andreas (géométrie quasi
linéaire), ce qui donne de mauvaises bornes en profondeur - l'écart-type postérieur en
profondeur triple (9.8 vs 3.7 km). Le papier annonce 0.708 % : on en reste très loin dans
les deux cas, et la géométrie réaliste est le pire cas pour l'élagage.

C'est un résultat mixte honnête : correct (la méthode ne casse pas), mais moins efficace
(l'élagage se dégrade de 1.6x) sur une vraie géométrie.

## Limites

- 8 stations sur 26 disponibles ; une sélection différente changerait les chiffres.
- Le vrai réseau a des altitudes, des bruits de mesure et des stations hors ligne non
  aléatoires ; ici seules les positions x-y sont réelles.
- Domaine et modèle de vitesse restent synthétiques (v(z) = 6 + 0.05 z).

## Risque résiduel

La conclusion d'élagage dépend du nombre et de la répartition des stations choisies ; avec 16
stations réelles (échelle du papier), la borne pourrait se resserrer. Non mesuré ici.
