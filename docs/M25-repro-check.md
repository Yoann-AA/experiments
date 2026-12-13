# M-25 — Repro-check local vs CI

## But

Rejouer **en local** un script de `science/` et le comparer à la sortie que le CI a commitée
dans `docs/bench/actions/<script>.txt`, pour savoir si un résultat est reproductible.

Le workflow `.github/workflows/bench.yml` écrit pour chaque script :

```
# <script> on ubuntu-latest, <date>, run <r>      <- en-tete
<stdout + stderr du script>
wall <x> s, max RSS <y> KB                        <- ligne /usr/bin/time
```

En local, `python science/<script>.py` produit le même texte, en-tête et ligne de temps en moins.

## Outil : `experiments/tools/repro_check.py` (stdlib seulement)

```
python tools/repro_check.py <script> [<script> ...] [options]
```

| option | defaut | role |
|---|---|---|
| `--rtol` | `0` | tolerance relative sur les nombres (0 = comparaison exacte) |
| `--atol` | `0` | tolerance absolue sur les nombres |
| `--args` | `""` | arguments passes a chaque script (ex. `--args "--sweep"`) |
| `--max-show` | `5` | nombre max de lignes divergentes affichees par script |
| `--timeout` | `600` | duree max (s) d'un run local |

Traitement :

1. lance le script depuis `experiments/` (cwd identique en pratique), stdout+stderr fusionnes
   comme dans le fichier CI (`> "$out" 2>&1`) ;
2. normalise les deux sorties : retire l'en-tête `# ... on ...` et la ligne `wall ... s, max RSS ... KB`,
   remplace les jetons de temps (`12.3 s`, `4 ms`, `1.5e-3 s`, ...) par `<T>`, supprime les fins de ligne vides ;
3. compare ligne par ligne : égalité exacte, ou, si une tolérance est donnée, même structure de texte
   et nombres égaux à `atol + rtol*|ref|` pres ;
4. affiche `IDENTIQUE` ou `DIFFERE` avec, pour chaque écart, le numéro de ligne, la ligne CI et la ligne locale.

Codes de sortie : `0` tout IDENTIQUE, `1` au moins un DIFFERE (ou timeout), `2` erreur d'usage
(script ou fichier de référence absent).

## Tests réels

Exécutés sur la machine locale (Windows, Python 3.10.4, numpy 2.2.6), les 2026-12-13.

### 1. `j05_shannon_rd` — IDENTIQUE

```
$ python tools/repro_check.py j05_shannon_rd
$ 'C:\Python310\python.exe' 'C:\Users\Yuri\Documents\papersclean\experiments\science\j05_shannon_rd.py'
  CI: 13 lignes | local: 13 lignes
  RESULTAT: IDENTIQUE
```

### 2. `j17_rff_omp` et `j22_dp_oracle` — IDENTIQUE

```
$ python tools/repro_check.py j05_shannon_rd j17_rff_omp j22_dp_oracle
...
$ ...\science\j17_rff_omp.py
  CI: 5 lignes | local: 5 lignes
  RESULTAT: IDENTIQUE

$ ...\science\j22_dp_oracle.py
  CI: 12 lignes | local: 12 lignes
  RESULTAT: IDENTIQUE
```

### 3. `j07_tt_contraction` — DIFFERE en exact, IDENTIQUE avec tolerance

Sans tolerance :

```
$ python tools/repro_check.py j06_fmm_64d j07_tt_contraction j09_bitbucket j10_histogram_softmax
...
$ ...\science\j07_tt_contraction.py
  CI: 12 lignes | local: 12 lignes
  RESULTAT: DIFFERE
    ligne 3:
      CI   : reconstruction max error: 2.33e-14
      local: reconstruction max error: 2.40e-14
    ligne 4:
      CI   : inner product  dense=-18.1377412709  TT=-18.1377412709  |diff|=5.47e-13
      local: inner product  dense=-18.1377412709  TT=-18.1377412709  |diff|=3.20e-13
    ligne 8:
      CI   :   tol=1e-12: storage=17472  recon_err=2.33e-14  (bound respected: True)
      local:   tol=1e-12: storage=17472  recon_err=2.40e-14  (bound respected: True)
    ...
```

Avec `--atol 1e-12` (les écarts sont au niveau de l'arrondi SVD entre BLAS) :

```
$ python tools/repro_check.py j07_tt_contraction --atol 1e-12
  CI: 12 lignes | local: 12 lignes
  RESULTAT: IDENTIQUE  (5 ligne(s) egale(s) a la tolerance pres)
```

## Verdict

- **Outil** : fonctionne ; il sépare bien un écart de bruit numérique d'un écart de contenu, et la
  tolérance est configurable (`--rtol`/`--atol`).
- **Reproductibilité** : `j05`, `j17`, `j22` sont identiques au CI au bit près après retrait des temps ;
  `j07` diffère seulement dans les chiffres de dernier bit (2.33e-14 vs 2.40e-14) et passe avec
  `--atol 1e-12`.
- **Limites connues (à savoir avant de conclure à un bug)** : un `DIFFERE` peut venir des
  *paramètres par défaut*, pas d'un code non déterministe. Le CI lance parfois les scripts avec des
  variables d'environnement (champ `args` du workflow), ex. `J09_N=16000000` ou `J10_LOGN=23` :
  sans ces variables le local tourne avec d'autres valeurs par défaut et diffère légitimement.
  De même, un run CI en échec (ex. j10 : `/usr/bin/time: cannot run J10_LOGN=23`, exit 127) est
  capturé tel quel dans le fichier de référence. Pour comparer à armes égales, reproduire ces
  variables (le script les lit via `os.environ`) ; `--args` ne transmet que des arguments de ligne de commande.
- **Référence périmée possible** : pour `j06_fmm_64d`, le fichier CI ne contient que les lignes
  `D=2, 8, 64` alors que le script actuel en imprime six (`2, 8, 16, 32, 48, 64`) : la capture a
  probablement été faite avec une version antérieure du script. Un `DIFFERE` n'y prouve pas un
  non-déterminisme, seulement que référence et code ne correspondent plus.
