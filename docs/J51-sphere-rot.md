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

## Extension : dimension D = 256 (2026-12-15)

Question : la dérive avec l'angle était attribuée à la limite de projection en
dimension 128 ; la cohérence augmente-t-elle à D = 256 ? Le script lit maintenant
`J51_D` (défaut 128, sortie par défaut inchangée) :

```powershell
C:\Python310\python.exe science\j51_sphere_rot.py                      # D = 128
$env:J51_D="256"; C:\Python310\python.exe science\j51_sphere_rot.py    # D = 256
```

Même graine (`default_rng(0)`), mêmes 512 panoramas ; seul D change. Chaque run dure
plusieurs minutes sur cette machine (le run CI documenté ci-dessus : 5.65 s).

| yaw | cos brut D=128 | cos brut D=256 | cos après clé D=128 | cos après clé D=256 | dérive D=128 | dérive D=256 |
|---|---|---|---|---|---|---|
| 5.62° | 0.3365 | 0.1719 | 0.9692 | **0.9887** | 0.2483 | 0.1504 |
| 22.50° | 0.0643 | 0.0422 | 0.7857 | **0.9040** | 0.6539 | 0.4378 |
| 45.00° | -0.0080 | 0.0003 | 0.7288 | **0.8820** | 0.7308 | 0.4861 |
| 90.00° | 0.0060 | 0.0073 | 0.7536 | **0.8747** | 0.7016 | 0.5002 |

Clé held-out : 0.9282 (D=128) -> 0.9647 (D=256).

Affirmations :

- **VRAI** : le cosinus après clé augmente aux quatre angles (0.9692 -> 0.9887,
  0.7857 -> 0.9040, 0.7288 -> 0.8820, 0.7536 -> 0.8747) et la dérive diminue aux
  quatre angles (0.2483 -> 0.1504, 0.6539 -> 0.4378, 0.7308 -> 0.4861,
  0.7016 -> 0.5002).
- **VRAI** : le gain est le plus fort aux grands angles (+0.020 à 5.62°, +0.118 à
  22.5°, +0.153 à 45°, +0.121 à 90°) - c'est là que la limite de rang mordait.
- **VRAI** : la clé held-out s'améliore aussi (0.9282 -> 0.9647).
- **VRAI** : la dépendance à l'angle ne disparaît pas (0.9887 -> 0.8747 à D=256).
- **NON ÉTABLI** : que la limite de rang 128 soit la cause du gain. Un seul seed,
  et les projections elles-mêmes diffèrent entre les deux runs (la forme des
  projections change la consommation du générateur : le cos brut change aussi,
  ex. 0.3365 -> 0.1719 à 5.62°) : une part du delta peut être de la variance de
  tirage, pas l'effet de D.

## Risque résiduel (extension)

Un seul seed par dimension, pas d'estimation de variance inter-seeds ; D n'est pas
isolé de la variance de tirage des projections. L'amélioration est cohérente avec
l'hypothèse de la limite de rang, sans la prouver.

Reproductibilite CI (2026-12-15, run 49541376192, ench.yml avec J51_D=256) : cos alignes 0.9887 / 0.9040 / 0.8820 / 0.8747 et held-out 0.9647 - identiques au run local ci-dessus (script deterministe a graines fixes), preuve dans docs/bench/actions/j51_sphere_rot.txt.
