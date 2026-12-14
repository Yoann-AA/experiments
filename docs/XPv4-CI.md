# XPv4 dans GitHub Actions

Job CI qui compile et exécute le harness C de XPv4-D128 sur les vraies données
QKV (T=4096) du dépôt `bahira/experiments`, sur un runner `ubuntu-latest`.

Les sources d'origine dans `top10/xpv4_real/` n'ont pas été modifiées : tout le
travail se fait sur des copies dans `experiments/xpv4/`.

## Fichiers livrés

| Fichier | Rôle |
|---|---|
| `experiments/xpv4/xp_d128_gqa.c` | copie de `top10/xpv4_real/xp_d128_gqa.c`, avec le chemin du `.bin` rendu surchargeable |
| `experiments/xpv4/xp512_d128.c` | copie, kernels AVX-512 VNNI (dispatch runtime) |
| `experiments/xpv4/xp512_d128.h` | copie |
| `experiments/xpv4/i08_qkv_L0_H2x128_T4096.npz` | copie des données (5 865 193 octets) |
| `experiments/xpv4/make_bin.py` | régénère le `.bin` depuis le npz et vérifie son sha256 |
| `experiments/.github/workflows/xpv4.yml` | nouveau workflow (`workflow_dispatch`) |
| `docs/bench/XPv4-CI.md` | ce document |

Seul changement dans la source C (ligne ~937 de la copie) :

```c
/* XP_BIN overrides the local default (CI regenerates the file in-tree). */
const char *binp = getenv("XP_BIN");
if (!binp) binp = "C:\\Users\\Yuri\\Documents\\papersclean\\top10\\i08_qkv_D128_T4096_real.bin";
```

Le défaut local est inchangé ; la CI passe `XP_BIN=./i08_qkv_D128_T4096_real.bin`.

## Commande exacte

Locale (Windows, PowerShell, MinGW-w64 gcc 15.2.0) :

```powershell
cd C:\Users\Yuri\Documents\papersclean\experiments\xpv4
python make_bin.py
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -c xp_d128_gqa.c -o xp_d128_gqa.o
gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xp512_d128.c -o xp512_d128.o
gcc -fopenmp xp_d128_gqa.o xp512_d128.o -o xp_d128_gqa.exe -lm
$env:XP_BIN="./i08_qkv_D128_T4096_real.bin"; .\xp_d128_gqa.exe
```

CI (identique, sans suffixe `.exe`, exécuté dans `xpv4/` après `apt-get install -y gcc`) :

```bash
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -c xp_d128_gqa.c -o xp_d128_gqa.o
gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xp512_d128.c -o xp512_d128.o
gcc -fopenmp xp_d128_gqa.o xp512_d128.o -o xp_d128_gqa -lm
XP_BIN=./i08_qkv_D128_T4096_real.bin ./xp_d128_gqa
```

Notes sur les flags :

- `-DN_TOK=4096` est obligatoire : le défaut de la source est `1u << 20` (1 048 576 tokens),
  alors que le npz T=4096 ne contient que 4096 tokens.
- `xp_d128_gqa.c` (AVX2/FMA/OpenMP) et `xp512_d128.c` (AVX-512) sont compilés séparément :
  les flags AVX-512 ne s'appliquent qu'aux kernels, qui ne sont appelés que si
  `use_avx512()` détecte `avx512f`+`avx512bw`+`avx512vnni` sur le CPU.

## sha256 vérifié

Recette de `top10/check_i08_bin.py` : concaténer `k`, `v`, `q` en float32
little-endian, 128 premières colonnes chacune.

```
taille : 6 291 456 octets  (= 3 × 4096 × 128 × 4)
sha256 : e473c67437f520876bb5001bd650af1e8770922d13fdb73004230b3b29ab58cf
```

Vérifications faites localement :

- `top10/check_i08_bin.py` -> `OK: ...\i08_qkv_D128_T4096_real.bin matches ...npz (6291456 bytes, sha256 e473c67437f52087)`
- `experiments/xpv4/make_bin.py` -> `OK: ... (6291456 bytes, sha256 e473c674...b58cf)`

Le `.bin` voisin `top10/i08_qkv_D128_T4096.bin` fait 13 762 560 octets (export T=8960
périmé) : il n'est pas utilisé.

## Contenu du workflow

`experiments/.github/workflows/xpv4.yml` :

```yaml
name: xpv4

# Compile and run the XPv4-D128 C harness on the real T=4096 QKV data.
# Trigger from the UI or: gh workflow run xpv4.yml
on:
  workflow_dispatch:

permissions:
  contents: write

jobs:
  xpv4:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
      - name: Install gcc
        run: |
          sudo apt-get update
          sudo apt-get install -y gcc
      - name: Regenerate the QKV .bin from the npz
        working-directory: xpv4
        run: |
          python3 -c "import numpy" 2>/dev/null || python3 -m pip install numpy
          python3 make_bin.py
      - name: Compile
        working-directory: xpv4
        run: |
          gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -c xp_d128_gqa.c -o xp_d128_gqa.o
          gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xp512_d128.c -o xp512_d128.o
          gcc -fopenmp xp_d128_gqa.o xp512_d128.o -o xp_d128_gqa -lm
      - name: Run
        working-directory: xpv4
        run: |
          mkdir -p ../docs/bench/actions
          {
            echo "# xpv4 on ubuntu-latest, $(date -u +%FT%TZ)"
            XP_BIN=./i08_qkv_D128_T4096_real.bin ./xp_d128_gqa || echo "FAILED with exit $?"
          } > ../docs/bench/actions/xpv4.txt 2>&1
          cat ../docs/bench/actions/xpv4.txt
      - name: Commit the results
        if: always()                                   # a killed run still publishes what it wrote
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add docs/bench/actions
          git commit -m "xpv4: Actions results" || { echo "nothing to commit"; exit 0; }
          git pull --rebase --autostash                  # concurrent runs push at the same time
          git push
```

`bench.yml` et `plato.yml` n'ont pas été touchés.

## Résultat local (mesuré)

Machine locale Windows 2 cœurs / 16 Go, MinGW-w64 gcc 15.2.0, avec `XP_BIN` :

```
OK: C:\Users\Yuri\Documents\papersclean\experiments\xpv4\i08_qkv_D128_T4096_real.bin (6291456 bytes, sha256 e473c67437f520876bb5001bd650af1e8770922d13fdb73004230b3b29ab58cf)
loaded REAL Q,K,V from ./i08_qkv_D128_T4096_real.bin (N_TOK=4096, D=128)
Build XPv4-D128 (T=4096, D=128): 1742.41 ms | L3 SuperPages=0.01 MiB | Total XPv4=1.17 MiB (vs 4.0 MiB FP32)
[D=128 B= 1] XPv4: min=56.257 ms avg=74.371 ms (13 q/s) | Van FP32: 188.46 ms -> 3.4x | hits=1/1 | min_cos=0.998636 | max_dlogZ=0.99817 | ck=178
[D=128 B= 8] XPv4: min=56.935 ms avg=112.397 ms (71 q/s) | Van FP32: 2313.32 ms -> 40.6x | hits=2/8 | min_cos=0.998409 | max_dlogZ=1.35229 | ck=1447
[D=128 B=16] XPv4: min=108.469 ms avg=139.046 ms (115 q/s) | Van FP32: 4946.19 ms -> 45.6x | hits=4/16 | min_cos=0.994773 | max_dlogZ=1.70679 | ck=2907
exit=0
```

Sans `XP_BIN`, la même exécution repart du chemin codé en dur :

```
loaded REAL Q,K,V from C:\Users\Yuri\Documents\papersclean\top10\i08_qkv_D128_T4096_real.bin (N_TOK=4096, D=128)
Build XPv4-D128 (T=4096, D=128): 1310.63 ms | ...
exit=0
```

Ces durées sont celles de cette machine à 2 cœurs ; ce ne sont pas des
prédictions des temps du runner GitHub.

## Risques

1. **Le workflow n'a jamais tourné sur GitHub.** Aucune commande `git`/`gh`
   n'a été lancée (consigne). Le YAML est copié du pattern `bench.yml`, mais
   son exécution réelle reste à vérifier au premier `workflow_dispatch`.
2. **Chemin AVX-512 non validé en CI.** `xp512_d128.o` est compilé avec des flags
   AVX-512 mais n'est appelé que si le CPU du runner les expose ; sinon le code
   AVX2 tourne. Le chemin AVX-512 n'a été exercé ni localement ni sur le runner
   (on ne sait pas quel CPU sera attribué).
3. **Chronométrage bruité.** Les runners partagés sont bruyants, comme le note
   déjà `bench.yml` : interpréter les ms comme un ordre de grandeur, pas comme
   une mesure fine.
4. **Cohérence données/`N_TOK`.** Le harness lit exactement `N_TOK*128` floats ;
   un `.bin` plus long serait lu partiellement sans erreur. La garde sha256 de
   `make_bin.py` (et son échec en cas de divergence) est la protection.
5. **numpy sur le runner.** Si l'image n'en a pas, le workflow tente
   `pip install numpy` ; sur un Python « externally managed » ce pip peut
   échouer. Solution de repli : `apt-get install -y python3-numpy`.
6. **Concurrence git.** `git pull --rebase --autostash` avant `git push` réduit
   le risque mais ne l'élimine pas si plusieurs workflows écrivent en même temps
   (même limite que `bench.yml`).
7. **`if: always()` commite même un run en échec** : `docs/bench/actions/xpv4.txt`
   peut contenir `FAILED with exit N` ; c'est voulu (trace publiée).
8. **Divergence MinGW local / glibc CI.** Le code compile et tourne avec MinGW-w64
   gcc 15.2.0 ; le comportement numérique doit être identique (mêmes algorithmes),
   mais seule l'exécution CI le confirmera.
9. **Le `.bin` de 6 Mo n'est pas commité.** Il est régénéré à chaque run ; seul
   `docs/bench/actions/xpv4.txt` est ajouté à l'index.
