# M47 — J-39 : où est la frontière du retrieval isométrique (SYNAPSE-LORA) ?

Machine : Windows, 2 cœurs, 16 Go. Python 3.10.4, numpy 2.2.6.
Date : 2026-12-14.
Script : `experiments/science/j39_synapse_lora.py`.

Question : le registre annonce **9.7x sur manifold 8D** et **1.2x à plein rang** (le 19.6x du
papier exige le prior manifold). Où bascule-t-on de l'un à l'autre ? On balaie la dimension
intrinsèque du manifold : 2, 4, 8, 16, 32, 48, 64 (= plein rang, car l'adaptateur est un
vecteur 64D).

## 1. Rappel du dispositif

- Adaptateur 4×16 = vecteur **64D** ; 8 sondes × 4 sorties = **32 réponses observées**.
- Famille indexée : `N = 2^16` vecteurs tirés sur un manifold intrinsèque de dimension `m`
  (`A` gaussien 64×m, normalisation sur la sphère), indexés par leurs 32 réponses.
- Une observation bruitée (`sigma = 0.25`) ; le retrieval prend l'espérance isométrique
  (cosinus, `beta = 40`) des voisins indexés.
- Référence : SGD 80 pas, meilleur lr parmi 5, sur les **mêmes 8 shots** ; MSE de test sur 64
  entrées 16D non vues. Le ratio rapporté est `MSE(SGD) / MSE(retrieval)` = gain de qualité à
  budget d'échantillons égal, **pas** un gain de temps.
- `N = 2^16` ici alors que le papier indexe `2^20` : les chiffres absolus ne sont pas
  comparables au papier, seule la tendance en fonction de `m` l'est.

## 2. Édition minimale (opt-in, défaut inchangé)

Trois variables d'environnement (ou le premier argument CLI pour les dimensions) :

- `J39_INTRINSIC` : liste de dimensions, ex. `2,4,8,16,32,64` (défaut : `64,8`).
- `J39_SEEDS` : nombre de seeds `0..n-1` (défaut : `5`).
- `J39_TIME` : si non vide, ajoute `[t_ret …, t_sgd …]` à la ligne MEAN (défaut : absent).

```python
def _dims():
    spec = os.environ.get("J39_INTRINSIC") or (sys.argv[1] if len(sys.argv) > 1 else "")
    return [int(x) for x in spec.split(",")] if spec else [64, 8]

NSEEDS = int(os.environ.get("J39_SEEDS", 5))
SHOW_TIME = bool(os.environ.get("J39_TIME"))
```

`run()` retourne en plus `t_ret` (temps du retrieval) et `t_sgd` (temps de la recherche du
meilleur lr, 5 × 80 pas). Aucun tirage aléatoire n'est modifié.

**Défaut re-vérifié identique** : sans variable d'environnement, la sortie MEAN est exactement
celle d'avant l'édition :

```
  MEAN over 5 seeds, intrinsic 64: SGD 0.1362 +- 0.0194   retrieval 0.1169 +- 0.0154   -> 1.2x
  MEAN over 5 seeds, intrinsic  8: SGD 0.1305 +- 0.0168   retrieval 0.0134 +- 0.0095   -> 9.7x
```

(9.7x et 1.2x : le registre est reproduit à l'identique.)

## 3. Commandes exactes

```powershell
# référence (défaut inchangé)
python experiments\science\j39_synapse_lora.py

# balayage principal : 20 seeds, 6 dimensions, temps affichés
$env:J39_INTRINSIC="2,4,8,16,32,64"; $env:J39_SEEDS="20"; $env:J39_TIME="1"; python experiments\science\j39_synapse_lora.py

# contre-vérification : 10 seeds
$env:J39_INTRINSIC="2,4,8,16,32,64"; $env:J39_SEEDS="10"; $env:J39_TIME="1"; python experiments\science\j39_synapse_lora.py

# point intermédiaire pour resserrer la frontière
$env:J39_INTRINSIC="48"; $env:J39_SEEDS="20"; $env:J39_TIME="1"; python experiments\science\j39_synapse_lora.py
```

## 4. Résultats mesurés

20 seeds (0..19), moyenne ± écart-type (`np.std`, ddof = 0) sur les seeds. Dimension
intrinsèque `m` ; `m = 64` = plein rang. Temps : moyenne par exécution, en ms, sur cette
machine (2 cœurs).

| dim intrinsèque | MSE retrieval | MSE SGD | ratio SGD/retrieval | t retrieval (ms) | t SGD (ms) |
|---|---|---|---|---|---|
| 2  | 0.0006 ± 0.0010 | 0.1429 ± 0.0227 | 230.5x | 30.5 | 44.5 |
| 4  | 0.0027 ± 0.0019 | 0.1396 ± 0.0312 | 52.3x  | 34.6 | 47.2 |
| 8  | 0.0119 ± 0.0069 | 0.1446 ± 0.0210 | 12.1x  | 35.0 | 58.4 |
| 16 | 0.0390 ± 0.0095 | 0.1363 ± 0.0255 | 3.5x   | 37.1 | 63.9 |
| 32 | 0.0905 ± 0.0263 | 0.1404 ± 0.0271 | 1.6x   | 26.4 | 64.2 |
| 48 | 0.1304 ± 0.0296 | 0.1421 ± 0.0281 | 1.1x   | 47.9 | 59.1 |
| 64 | 0.1254 ± 0.0250 | 0.1339 ± 0.0175 | 1.1x   | 38.1 | 57.1 |

La ligne 48 vient d'une exécution séparée (`J39_INTRINSIC="48"`, 20 seeds) ; les autres lignes
viennent d'une seule exécution du balayage.

Sortie brute des lignes MEAN (balayage 20 seeds) :

```
  MEAN over 20 seeds, intrinsic  2: SGD 0.1429 +- 0.0227   retrieval 0.0006 +- 0.0010   -> 230.5x   [t_ret 30.5 ms, t_sgd 44.5 ms]
  MEAN over 20 seeds, intrinsic  4: SGD 0.1396 +- 0.0312   retrieval 0.0027 +- 0.0019   -> 52.3x   [t_ret 34.6 ms, t_sgd 47.2 ms]
  MEAN over 20 seeds, intrinsic  8: SGD 0.1446 +- 0.0210   retrieval 0.0119 +- 0.0069   -> 12.1x   [t_ret 35.0 ms, t_sgd 58.4 ms]
  MEAN over 20 seeds, intrinsic 16: SGD 0.1363 +- 0.0255   retrieval 0.0390 +- 0.0095   -> 3.5x   [t_ret 37.1 ms, t_sgd 63.9 ms]
  MEAN over 20 seeds, intrinsic 32: SGD 0.1404 +- 0.0271   retrieval 0.0905 +- 0.0263   -> 1.6x   [t_ret 26.4 ms, t_sgd 64.2 ms]
  MEAN over 20 seeds, intrinsic 64: SGD 0.1339 +- 0.0175   retrieval 0.1254 +- 0.0250   -> 1.1x   [t_ret 38.1 ms, t_sgd 57.1 ms]
```

Contre-vérification 10 seeds (mêmes seeds 0..9, donc MSE identiques à ceux du run 20 seeds
restreint à ces seeds ; seuls les temps diffèrent) :

```
  MEAN over 10 seeds, intrinsic  2: SGD 0.1481 +- 0.0222   retrieval 0.0009 +- 0.0013   -> 165.5x   [t_ret 65.6 ms, t_sgd 118.6 ms]
  MEAN over 10 seeds, intrinsic  4: SGD 0.1360 +- 0.0342   retrieval 0.0029 +- 0.0025   -> 46.5x   [t_ret 112.3 ms, t_sgd 84.6 ms]
  MEAN over 10 seeds, intrinsic  8: SGD 0.1357 +- 0.0182   retrieval 0.0115 +- 0.0072   -> 11.8x   [t_ret 48.0 ms, t_sgd 180.9 ms]
  MEAN over 10 seeds, intrinsic 16: SGD 0.1400 +- 0.0279   retrieval 0.0402 +- 0.0100   -> 3.5x   [t_ret 68.2 ms, t_sgd 80.6 ms]
  MEAN over 10 seeds, intrinsic 32: SGD 0.1286 +- 0.0255   retrieval 0.0911 +- 0.0279   -> 1.4x   [t_ret 55.0 ms, t_sgd 78.8 ms]
  MEAN over 10 seeds, intrinsic 64: SGD 0.1339 +- 0.0165   retrieval 0.1307 +- 0.0306   -> 1.0x   [t_ret 25.8 ms, t_sgd 37.9 ms]
```

## 5. Vérification des chiffres

[CLAIM] Le registre (9.7x à 8D, 1.2x à 64D) est reproduit.
-> [CHECK] exécution du script par défaut (5 seeds), avant et après l'édition.
-> [EVIDENCE] `9.7x` et `1.2x` dans les deux cas (bloc du §2), valeurs MSE identiques au bit près.
-> [VERDICT] **TRUE**.

[CLAIM] Le 9.7x à 8D est une valeur stable.
-> [CHECK] même point, 5 / 10 / 20 seeds.
-> [EVIDENCE] 9.7x / 11.8x / 12.1x ; MSE retrieval 0.0134 ± 0.0095 à 5 seeds, 0.0119 ± 0.0069 à
   20 seeds. L'écart-type du MSE retrieval (≈ 60 % de la moyenne à 8D) rend le ratio instable.
-> [VERDICT] **PARTIEL** : l'ordre de grandeur (10x) est robuste, la valeur exacte dépend des
   seeds ; seul le run 5 seeds vaut 9.7x.

[CLAIM] Le retrieval égale SGD au plein rang.
-> [CHECK] m = 64, 20 seeds.
-> [EVIDENCE] 0.1254 vs 0.1339 → 1.1x (1.0x à 10 seeds, 1.2x à 5 seeds).
-> [VERDICT] **TRUE** (avantage ≤ 1.2x, dans le bruit des seeds).

[CLAIM] La frontière se situe entre 16 et 32.
-> [CHECK] interpolation des mesures 16 / 32 / 48 / 64.
-> [EVIDENCE] 3.5x (16D) → 1.6x (32D) → 1.1x (48D) → 1.1x (64D). Le ratio passe sous 2 entre
   16 et 32, et atteint le niveau plein rang dès 48.
-> [VERDICT] **TRUE** : le retrieval garde un avantage net (≥ 3x) jusqu'à 16D, il est marginal
   (≈ 1.5x) à 32D et nul au-delà de 48D.

[CLAIM] Le retrieval est 9.7x plus rapide que SGD.
-> [CHECK] colonnes de temps du même run.
-> [EVIDENCE] t retrieval 26–48 ms vs t SGD 45–64 ms → facteur 1.5 à 2.4 en horloge murale. Les
   9.7x (et 230x à 2D) sont des ratios de **MSE**, pas de temps.
-> [VERDICT] **FALSE** pour le temps ; **TRUE** pour la qualité à budget égal.

[CLAIM] Le ratio du tableau est recalculable à partir des colonnes.
-> [CHECK] `MSE SGD / MSE retrieval` sur les valeurs arrondies à 4 décimales.
-> [EVIDENCE] ex. 8D : 0.1446/0.0119 = 12.15 (affiché 12.1) ; 2D : 0.1429/0.0006 = 238
   (affiché 230.5). Le script calcule le ratio sur les moyennes non arrondies : à 2D,
   0.0006 arrondit une valeur bien plus petite, d'où l'écart de 3 %.
-> [VERDICT] **TRUE** (à l'arrondi près ; les ratios affichés sont les valeurs exactes du script).

## 6. Verdict

- Le gain du retrieval dépend fortement du prior manifold : **230x à 2D, 52x à 4D, 12x à 8D,
  3.5x à 16D, 1.6x à 32D, 1.1x à 48D et 64D** (20 seeds).
- La frontière d'utilité est donc **large et progressive, pas un seuil** : la décroissance est
  continue dès 2D. Le retrieval reste clairement gagnant jusqu'à 16D, marginal à 32D, et
  équivalent à SGD à partir de 48D, soit **avant** le plein rang (64).
- Le 9.7x du registre est le point 8D (5 seeds) ; à 20 seeds on lit 12.1x. Le 1.2x du registre
  (plein rang) est 1.1x à 20 seeds.
- Interprétation (non mesurée, à prendre comme hypothèse) : à N fixé (2^16), la densité de
  points indexés par axe chute avec la dimension (256 en 2D, 4 en 8D, ~1.4 en 32D), donc
  l'espérance des voisins se dégrade dès 8D ; de plus au-delà de 32D la sonde 32×64 a un noyau
  non trivial sur le manifold, donc une partie de `V_true` devient inobservable et l'erreur ne
  peut plus décroître.
- Le "speedup" est un gain de qualité, pas de temps : en horloge murale le retrieval n'est que
  ~1.5–2x plus rapide que la recherche SGD sur 5 lr × 80 pas (et il exclut la construction de
  l'index, commune aux deux et amortie).
- Limites : N = 2^16 (papier : 2^20), dimension de test 64 × 16D, une seule observation
  bruitée par seed, sigma = 0.25 et beta = 40 non balayés ; les temps sur 2 cœurs varient de
  ±50 % entre exécutions et ne doivent pas être lus finement.
