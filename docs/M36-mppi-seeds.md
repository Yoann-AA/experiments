# M36 · MPPI CartPole swing-up : le K-sweep non monotone est-il du bruit ?

Expérience R-2 (Paper 4 / XENO-MPPI), script `experiments/science/r2_mppi_cartpole.py` (numpy),
machine Windows 2 cœurs / 16 Go.

## État de la session : ARRÊTÉ sur ordre, aucune mesure nouvelle

L'ordre d'arrêter les calculs lourds est arrivé pendant le run de référence (configuration par
défaut). Le run a été terminé de force avant sa première sortie : le script n'imprime ses résultats
qu'à la fin, donc **le fichier de sortie était vide et aucun chiffre n'a été capturé**.

- Processus arrêté : vérifié par `Get-CimInstance Win32_Process` — aucun processus
  `r2_mppi_cartpole.py` ne tourne (les autres `python.exe` actifs appartiennent à d'autres travaux).
- **Le balayage multi-seeds n'a jamais été lancé** : il attendait la fin du run de référence.
- **Aucun nombre de ce document n'a été mesuré aujourd'hui sur cette machine.**

## Tableau demandé (K × seeds) : NON MESURÉ

Reward = reward moyen en régime établi (derier tiers de l'épisode, `mean(cos theta)` sur les
dernières 1/3 épisodes, seuil de réussite > 0.8 comme dans le script). Écart-type sur les seeds.

| K | reward moyen | écart-type | réussites | temps |
|---|---|---|---|---|
| 16 | non mesuré | non mesuré | non mesuré | non mesuré |
| 32 | non mesuré | non mesuré | non mesuré | non mesuré |
| 64 | non mesuré | non mesuré | non mesuré | non mesuré |
| 128 | non mesuré | non mesuré | non mesuré | non mesuré |
| 256 | non mesuré | non mesuré | non mesuré | non mesuré |

Aucune estimation n'est fournie à la place des mesures.

## Commandes exactes

Prévue, **non exécutée** (arrêt demandé avant) :

```powershell
$env:MPPI_K_SWEEP="16,32,64,128,256"; $env:MPPI_SEEDS="5"; $env:MPPI_EPISODES="200"
python experiments/science/r2_mppi_cartpole.py
```

Run de référence lancé puis interrompu :

```powershell
python experiments/science/r2_mppi_cartpole.py
```

(exit code du job tué ; sortie vide, rien d'exploitable).

## Édition minimale du script (faite)

Ajout piloté par variables d'environnement dans `r2_mppi_cartpole.py` :

- `MPPI_K_SWEEP` (ex. `16,32,64,128,256`) : active le balayage multi-seeds ;
- `MPPI_SEEDS` (défaut 5) et `MPPI_EPISODES` (défaut 200) ;
- imprime par (K, seed) le reward en régime établi, la moyenne du run et le temps, puis par K la
  moyenne, l'écart-type (`ddof=1`), le nombre de réussites et le temps total.

Si `MPPI_K_SWEEP` est absent, le code par défaut est inchangé. La syntaxe a été vérifiée
(`python -m py_compile` : OK). **L'identité de sortie du défaut après édition n'a PAS été
re-vérifiée par exécution**, faute de calcul autorisé.

## Chiffres déjà documentés auparavant (PAS de cette session, PAS de cette machine)

À titre de contexte uniquement, tels que consignés dans les documents existants :

- `experiments/docs/J-batch10-partial-completion.md` (§ J-19), un seul seed sur CPU :
  K=100 → 0.991, K=400 → 0.706, K=800 → 0.997 (reward en régime établi) ; hasard 0.017.
- `experiments/docs/J-T4-gpu-results.md` (§ J-19), 10 seeds sur T4 (moyenne ± écart-type) :
  K=100 → −0.136 ± 0.651, K=400 → −0.059 ± 0.641, K=1000 → −0.198 ± 0.571.

Ces chiffres ne comportent ni nombre de réussites ni temps, portent sur d'autres K et une autre
machine ; ils ne remplacent pas le tableau ci-dessus.

## Verdict

**Indéterminé par cette session** : aucune mesure n'a été obtenue. Les données antérieures
documentées (écart-type ≈ 0.6 entre seeds, plus grand que tout effet de K) penchent pour
« bruit », mais ce n'est pas re-mesuré ici et rien ne permet de l'affirmer aujourd'hui.
