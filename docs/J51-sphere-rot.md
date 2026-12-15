# Cohérence rotationnelle sphérique de la clé de Plato (J-51)

Date : 2026-12-15. Motivé par 360-JEPA (DeepCybo et al., 2026) - un encodeur de panoramas
doit respecter la géométrie de la sphère : tourner l'image doit tourner le latent de la
même rotation. Question ici : la clé de Plato, qui aligne deux familles d'embeddings,
transporte-t-elle l'opérateur de rotation d'une famille à l'autre ?

## Dispositif (`science/j51_sphere_rot.py`)

- Panorama ERP synthétique 64x32 : champ aléatoire sur S² limité en bande (degrés
  l <= 6, coefficients aléatoires), 512 panoramas.
- Deux familles = deux projections aléatoires indépendantes des 2048 pixels vers
  D = 128 (deux « encodeurs » différents du même signal).
- Rotation = lacet (yaw) autour de l'axe polaire, qui sur un ERP est un décalage
  cyclique exact de colonnes (1 colonne = 5.625°).
- L'opérateur induit par la rotation dans chaque espace est estimé par moindres carrés
  (G = argmin ||G·proj(x) - proj(rot(x))||), puis transporté par la clé
  (Procrustes A -> B en forme fermée, ajustée sur 384 panoramas d'entraînement).
- Mesures : cosinus de la clé en held-out ; cosinus brut entre les deux opérateurs ;
  cosinus après transport par la clé ; dérive relative ||R GA Rᵀ − GB|| / ||GB||.

## Résultats

Clé : cosinus held-out **0.9282** (384 entraînement / 128 test).

| yaw | décalage | cos brut (GA, GB) | cos après clé | dérive relative |
|---|---|---|---|---|
| 5.62° | 1 | 0.3365 | **0.9692** | 0.2483 |
| 22.50° | 4 | 0.0643 | **0.7857** | 0.6539 |
| 45.00° | 8 | -0.0080 | **0.7288** | 0.7308 |
| 90.00° | 16 | 0.0060 | **0.7536** | 0.7016 |

## Ce que ça dit

- Sans la clé, les opérateurs de rotation des deux familles ne se ressemblent pas
  (cos <= 0.34, ~0 au-delà de 22°) : deux embeddings différents d'un même signal
  n'ont pas de rotation « comparable » a priori.
- Avec la clé, le même opérateur se retrouve dans l'autre famille (cos 0.73-0.97) :
  la clé est **cohérente avec la rotation** sur données sphériques - c'est exactement la
  propriété qu'un encodeur 360 doit avoir, mesurée ici sur un embedding synthétique.
- La cohérence décroît avec l'angle (0.97 -> 0.73) : à grand décalage la permutation des
  pixels est moins bien représentée dans un espace de dimension 128 - c'est une limite
  de projection, pas une rupture de la géométrie.

## Limites

- Embeddings synthétiques (projections linéaires aléatoires), pas de vrai encodeur
  visuel ; le champ est un processus gaussien isotrope, sans structures d'image.
- Le lacet est la seule rotation testée : c'est la seule qui soit exacte sur un ERP
  (un tangage exige un ré-échantillonnage sphérique, qui ajouterait son propre biais).
- D = 128, 512 panoramas, l <= 6 : échelle réduite.

## Risque résiduel

Sur de vraies images panoramiques et un vrai encodeur (non linéaire, local), la
cohérence pourrait être plus faible que sur des projections linéaires ; le fait que
la clé transporte la rotation est mesuré ici dans le cas linéaire le plus favorable.
