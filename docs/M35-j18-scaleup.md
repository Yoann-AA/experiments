# M-35 · J-18 Zero-Epoch Local KRR : scale-up en dimension d

Date : 2026-12-14 · Machine : Windows, 4 processeurs logiques (2 cœurs), 16 Go RAM
Python 3.10.4, numpy 2.2.6, torch 2.9.1+cpu (2 threads)

Question ouverte : le registre dit « MLP 10x meilleur ». Est-ce vrai à tout réglage ?
Balayage de la dimension d'entrée `d ∈ {4, 8, 16, 32, 64}` (1500 train / 400 test),
avec MSE mesuré pour (a) local KRR, (b) Nadaraya-Watson, (c) MLP Adam.

## Résultat du registre (rappel, chiffre exact)

`docs/NEGATIVE-RESULTS.md` : meilleure KRR `0.0910` (γ=0.1) contre MLP `0.00932`
→ le MLP est **9.8x** meilleur (arrondi « 10x »). KRR principale (γ calibré) : `2.3235`.

## Édition

Édition minimale de `experiments/science/j18_local_krr.py` : deux variables
d'environnement, défauts inchangés (4 et 1200).

```python
D_DIM = int(os.environ.get("J18_D", "4"))         # input dimension (4 = default)
STEPS = int(os.environ.get("J18_STEPS", "1200"))  # MLP Adam steps (1200 = default)
...
Xtr, ytr = make_data(1500, D_DIM)
Xte, yte = make_data(400, D_DIM)
...
def mlp(Xtr, ytr, Xte, steps=STEPS):
```

`d ≥ 4` est requis : la cible du script (`make_data`) indexe `X[:, 0..3]` ; pour
`d > 4` les coordonnées supplémentaires sont des features de bruit pur.

## Commandes exactes

```
# défaut, re-vérifié après l'édition (d=4, 1200 étapes MLP)
python experiments\science\j18_local_krr.py

# balayage (un run par d, même budget MLP de 200 étapes)
$env:J18_D=8; $env:J18_STEPS=200; python experiments\science\j18_local_krr.py
```

(d = 4, 8, 16, 32, 64 ; sorties brutes : `%TEMP%\opencode\j18_d<d>.out`)

## Résultats mesurés

Config principale du script : KRR `k=20, λ=0.1`, NW `k=64`, γ calibré sur la distance
médiane au plus proche voisin, MLP `64-64` ReLU, Adam `lr=1e-2`, 200 étapes.
`KRR*` = meilleure KRR du run (sur `k∈{8,20,64,128}×λ∈{1e-3,1e-2,1e-1}` et sur le
contrôle γ, `k=20, λ=1e-2`).

| d | KRR (a) | KRR* (a) | NW (b) | MLP (c) | ratio c/KRR* | temps MLP | KRR ms/q | NW ms/q |
|---|---|---|---|---|---|---|---|---|
| 4  | 2.32352 | **0.0910** (γ=0.1) | 0.31860 | 0.02765 | 3.3x | 132.90 s | 1.53 | 0.74 |
| 8  | 0.99841 | **0.3781** (γ=0.1) | 0.79378 | 0.04559 | 8.3x | 158.93 s | 1.27 | 1.01 |
| 16 | 1.71994 | **1.34824** (k=128, λ=1e-3) | 2.30345 | 0.14750 | 9.1x | 144.38 s | 2.21 | 1.07 |
| 32 | 2.02839 | **1.77925** (k=64, λ=1e-3) | 2.33065 | 0.32427 | 5.5x | 190.79 s | 1.60 | 1.34 |
| 64 | 2.76296 | **2.54965** (k=128, λ=0.1) | 2.72453 | 0.79378 | 3.2x | 553.61 s | 3.88 | 5.30 |

Ancre à budget plein (défaut, 1200 étapes MLP, d=4) : KRR `2.32352`, NW `0.31860`,
MLP `0.00932` (1276.46 s) → MLP/KRR* = **9.8x** (KRR* `0.0910`).

Détails par d :

- γ calibré : 6.745 (d=4), 0.613 (d=8), 0.126 (d=16), 0.039 (d=32), 0.014 (d=64).
- Le γ calibré est catastrophique à petit d (d=4 : `2.2716` contre `0.0910` à γ=0.1,
  soit 25x pire) mais devient le meilleur choix à d≥32 (`1.9956` à d=32, `2.7619` à d=64).
- KRR* bat NW à tous les d (3.5x à d=4 ; 2.1x ; 1.7x ; 1.3x ; 1.07x à d=64).
  La KRR principale, elle, perd contre NW à d=4 et d=8 (artefact γ).

## Vérifications

- Défaut re-vérifié après édition : MSE identiques au run d'avant édition
  (`2.32352` / `0.31860` / `0.00932`, balayage k×λ et contrôle γ identiques). Seuls
  les temps diffèrent (charge machine) : MLP 619.29 s avant, 1276.46 s après ;
  KRR 1.41 → 1.68 ms/query.
- Chaque chiffre du tableau vient d'un run réel (6 invocations : défaut + d=4..64).
  Aucune valeur extrapolée.
- Non mesuré : le MLP à 1200 étapes pour d>4. À 200 étapes il n'est pas convergé
  (d=4 : 0.02765 contre 0.00932 à 1200 étapes), donc les marges à d>4 sont des
  minorants optimistes pour le MLP.
- Limite machine : le MLP torch coûte 0.46 à 2.8 s/étape ici (mesuré) ; un run à
  1200 étapes dure 10 à 21 min, un run à 200 étapes 2.2 à 9.2 min.
  « Sous ~3 minutes par run » n'est atteignable qu'avec un budget d'étapes très réduit.

## Verdict

- « Le MLP est 10x meilleur **à tout réglage** » : **FAUX** au sens littéral. Le facteur
  mesuré varie de **3.2x à 9.1x** sur d ∈ {4..64} à budget MLP égal (200 étapes), et
  vaut 9.8x au réglage du registre (d=4, 1200 étapes). Ce n'est pas une constante.
- « Le MLP bat KRR et NW **à tout réglage testé** » : **VRAI** sur d ∈ {4, 8, 16, 32, 64}.
  La KRR locale sans époque ne gagne nulle part, et son avantage sur NW ne tient qu'après
  réglage de γ.
- Toutes les méthodes se dégradent avec d (MLP 0.028→0.79, KRR* 0.091→2.55,
  NW 0.32→2.72) : en grande dimension la KRR locale devient un simple prédicteur moyen.
- Risque résiduel : le MLP étant sous-entraîné à 200 étapes, une marge > 10x à grand d
  reste possible avec 1200 étapes ; non mesurée car un run coûterait ~55 min à d=64.
