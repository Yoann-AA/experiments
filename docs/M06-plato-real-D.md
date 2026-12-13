# M-06 - Plato's Key sur vrais hidden states a D != 128

**Date:** 2026-12-14 · **Chantier:** M-06 (`experiments/docs/MUST-HAVES.md`)
**Systeme:** `experiments/plato/m06_plato_real_d.py` -> `experiments/plato/m06_plato_real_d_result.json`
**Critere "fini quand":** s et R retrouves sur Qwen pour D=64/128/256, cos > 0.99.

## Question

Deux axes avaient ete mesures separement, jamais croises :
- generalite en D (`plato_d_generality.py`, `docs/bench/PLATO-D-generality.md`) : D = 32..512, mais ancres **synthetiques** ;
- donnees reelles (`plato_real_system.py`, `docs/goal/P1-P4-plato-real.md`) : vrais hidden states Qwen2.5-0.5B <-> -Instruct, mais a la largeur native **896** seulement.

M-06 les croise : vrais hidden states, sous-echantillonnes a D = 64 / 128 / 256.

## Methode (mesuree, non tautologique)

- Couche 12 des deux modeles, texte reel, 2048 tokens (meme texte que `plato_real_system.py`).
- Split train/test 50/50 sur les tokens, **3 graines de split** (0, 1, 2) : chaque graine est une
  permutation fraiche ; R et s sont fittes sur train seulement, le cos est rapporte sur held-out.
- Sous-echantillonnage : **PCA par modele, ajustee sur les tokens TRAIN seulement**, puis
  projection des deux splits avec les memes directions. Aucune fuite de test dans la projection.
- Meme Procrustes en forme fermee que `plato_real_system.py` : `R = V U^T` de SVD(Xc^T Yc),
  `s = sum(S) / ||Xc||_F^2`, et le meme critere de cos (X centre, remappe dans l'espace Y avec
  `+ my_d`, compare a Y brut).
- Controle interne : a **D = 896** (pleine largeur, PCA orthogonale), le cos doit reproduire le
  chiffre P1 publie (held-out 0.9968). Il le reproduit exactement (voir table).

## Resultats (mesures)

| D | graines | cos held-out median | cos min | s median | cos > 0.99 partout |
|---|---|---|---|---|---|
| 64 | 3 | **0.9975** | 0.9974 | 0.9442 | oui |
| 128 | 3 | **0.9975** | 0.9975 | 0.9442 | oui |
| 256 | 3 | **0.9974** | 0.9973 | 0.9442 | oui |
| 896 (reference) | 3 | **0.9968** | 0.9964 | 0.9442 | oui |

Detail par graine (held-out) : D=64 : 0.9974 / 0.9975 / 0.9975 ; D=128 : 0.9975 / 0.9975 / 0.9976 ;
D=256 : 0.9974 / 0.9973 / 0.9976 ; D=896 : 0.9968 / 0.9964 / 0.9970.
Erreur d'orthogonalite `||RR^T - I||` : 1.6e-6 a 6.8e-6 (D<=256), 1.5e-5 (D=896).
cos train : 0.9976-0.9985 selon D (aucun ecart train/held-out notable -> pas de surapprentissage).

## Commandes exactes

```powershell
cd C:\Users\Yuri\Documents\papersclean
python experiments\plato\m06_plato_real_d.py              # D = 64 128 256 896, 3 graines
python experiments\plato\m06_plato_real_d.py --dims 32 64 # tout D <= 896
```

## Verdict : TRUE (mesure) - cos > 0.99 a chaque D

Le critere de M-06 est atteint : a D = 64, 128 et 256, sur de vrais hidden states Qwen, s et R sont
retrouves et le cos held-out vaut 0.9973-0.9976 (> 0.99 requis), sur 3 graines. Le croisement des
deux axes tient, sans degradation significative quand D baisse : le cos est meme legerement
meilleur a D=64/128 qu'a la pleine largeur 896.

## Caveats

- Une seule paire (meme famille), une seule couche (12), un seul texte (2048 tokens), 3 graines de
  split. Ce n'est pas une preuve de transfert cross-famille (deja mesure ailleurs : 0.8542).
- La PCA fit sur train jette de l'information a faible D : le resultat prouve que l'essentiel du
  signal tient dans 64 dimensions, pas que chaque dimension individuelle est preservee.
- Le cos a D=896 depend de la graine (0.9964-0.9970) : l'ecart au chiffre P1 (0.9968, un seul split)
  est de cet ordre, pas une divergence.
