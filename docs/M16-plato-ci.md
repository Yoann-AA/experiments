# M-16 — Plato à D=1024 sur GitHub Actions

Date: 2026-12-13. Chantier préparé, rien n'a été poussé ni lancé (ni `git`, ni `gh`).

## Source

- Originale: `C:\Users\Yuri\Documents\xeno-repos\xpv4-plato-d128\xp_plato_d128.c`
- Copiée à l'identique dans `experiments\plato\c\xp_plato_d128.c`
  (SHA256 des deux fichiers: `A2BE38541C9AC4CB396928ADF917F86896BC5A11472459CAE22C876FF83A0CB5` → TRUE).
- `D` est un paramètre de compilation (`#ifndef D #define D 128`). La source n'inclut pas
  `windows.h` (sous mingw il définit `D 32` et écraserait `-DD`) ; je n'ai pas touché à ça.

## Commande exacte

Linux / runner Ubuntu (celle utilisée par le workflow):

```bash
gcc -O2 -Wall -DD=1024 -o plato plato/c/xp_plato_d128.c -lm
./plato
```

Windows local (même source, mingw gcc 15.2.0 x86_64-w64-mingw32):

```powershell
gcc -O2 -DD=1024 -o xp_plato_d1024.exe experiments\plato\c\xp_plato_d128.c -lm
.\xp_plato_d1024.exe
```

## Résultat local à D=1024 (mesuré)

Compilation: exit 0, aucune erreur. Exécution: exit 0, **wall 811,71 s** (~13,5 min,
mesure `Measure-Command` en PowerShell, machine locale Windows).

```
D=1024 N=262144 anchors=4096 sigma=0.030 anoise=0.020
Build+index: 803356.2 ms
Procrustes fit: s=1.85001 (true 1.85000) | orth_err=2.606e-10 | adjoint_id_err=3.446e-13
Query alignment cos(s R^T qB, s R_true^T qB)=0.999992 | control (no adjoint) cos=0.00951
Retrieval: top-1 fit=81318 true=81318 agree=1 | value transfer cos=0.999992
XPv4 nearest arg=81318 ... bounds 0 viol
RESULT: PASS
```

Note: la ligne `Build+index` (803 s) couvre tout ce qui est chronométré avant la requête:
génération des souvenirs, ajustement Procrustes (40 itérations d'inversion D×D en double,
O(40·D³) ≈ 4·10¹⁰ opérations à D=1024) et construction des bornes de pages/chunks. C'est
donc l'ajustement, pas l'indexation, qui domine.

## Workflow créé

`experiments\.github\workflows\plato.yml` (nouveau fichier; `bench.yml` n'a pas été modifié):

```yaml
name: plato

# Compile and run the Plato C experiment at a chosen embedding width D on a
# GitHub-hosted runner instead of a laptop.
# Trigger from the UI or: gh workflow run plato.yml -f D=1024
on:
  workflow_dispatch:
    inputs:
      D:
        description: "embedding width D (compile-time -DD)"
        required: false
        default: "128"

permissions:
  contents: write

jobs:
  plato:
    runs-on: ubuntu-latest
    timeout-minutes: 120
    steps:
      - uses: actions/checkout@v4
      - name: Install gcc
        run: sudo apt-get update && sudo apt-get install -y gcc
      - name: Build and run
        run: |
          mkdir -p docs/bench/actions
          out="docs/bench/actions/plato_D${{ inputs.D }}.txt"
          {
            echo "# plato D=${{ inputs.D }} on ubuntu-latest, $(date -u +%FT%TZ)"
            gcc -O2 -Wall -DD=${{ inputs.D }} -o plato plato/c/xp_plato_d128.c -lm \
              && /usr/bin/time -f "wall %e s, max RSS %M KB" ./plato \
              || echo "FAILED with exit $?"
          } > "$out" 2>&1
          cat "$out"
      - name: Commit the results
        if: always()                                   # a killed run still publishes what it wrote
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add docs/bench/actions
          git commit -m "plato: Actions result for D=${{ inputs.D }}" || { echo "nothing to commit"; exit 0; }
          git pull --rebase --autostash                  # concurrent runs push at the same time
          git push
```

La sortie est écrite dans `docs/bench/actions/plato_D<D>.txt`, puis commitée/poussée avec
le même motif que `bench.yml` (`if: always()`, `pull --rebase --autostash` avant `push`).

## Vérifications faites / non faites

- Fait: source copiée bit à bit (hash), compilation locale OK à D=1024, exécution locale
  PASS à D=1024 avec temps mesuré.
- Non fait: exécution sur un runner GitHub (pas lancée, comme demandé), donc **le temps sur
  ubuntu-latest n'est pas connu**. Le seul chiffre de durée disponible est local.
- Non fait: `git status`/`git add`/`gh` (pas exécutés).

## Risques

1. **Durée runner inconnue.** Le run local prend 13,5 min; le CPU d'un runner partagé peut
   être plus lent (le timeout est à 120 min, marge large pour D=1024, moins pour D≥2048:
   le coût de l'inversion croît en D³ et la mémoire en D²).
2. **Mémoire.** À D=1024: K et V pèsent 2 × 1 GiB, plus les tableaux statiques
   (matrices D×D en double: plusieurs dizaines de MiB, blocs de chunks ≈ 190 MiB).
   Total estimé ≈ 2,3 GiB; un runner ubuntu-latest a 16 GiB, donc confortable, mais à
   D=4096 on dépasserait la limite.
3. **Échec silencieux masqué.** `... || echo "FAILED with exit $?"` fait que l'étape reste
   verte même si le programme échoue (le motif vient de `bench.yml`). Le fichier de sortie
   contient alors `FAILED with exit N` et le `RESULT: FAIL` éventuel; c'est le fichier qui
   fait foi, pas la couleur du check.
4. **Injection shell via l'input `D`.** La valeur est interpolée directement dans le script.
   Seuls les utilisateurs ayant le droit d'écrire peuvent déclencher `workflow_dispatch`,
   donc le risque est faible; passer un entier (ex. `1024`) et rien d'autre.
5. **Push concurrent.** Deux runs simultanés écrivant le même fichier peuvent se contredire;
   `--rebase --autostash` évite l'échec du push mais le dernier écrase le premier contenu
   pour un même D. Lancer des D différents en parallèle est sans problème.
6. **Coût de l'inversion à grand D.** 40 itérations d'inversion D×D dominent tout; si
   D=2048 dépasse le timeout, réduire le nombre d'itérations serait une modification de la
   source, à valider séparément (rien n'a été modifié ici).
