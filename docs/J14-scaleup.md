# J-14 élargi : ascension répulsive sur la sphère (balayage de beta)

Machine : 2 cœurs, 16 Go. Script : `experiments/science/j14_repulsive_ascent.py` (numpy).
Date d'exécution : 2026-12-13. Tous les nombres ci-dessous ont été mesurés sur cette machine ;
aucun chiffre n'est repris de la littérature ou du registre sans avoir été ré-exécuté.

## 1. État initial : lecture et exécution du script tel quel

- **Densité cible** : mélange de 64 modes (`M=64`) sur la sphère unitaire de dimension
  `D=64` (S^63), chaque mode bruité de 0,15 et portant 1024 points, soit `N = 65536`
  points normalisés. (Le script note lui-même : le papier utilise 1 M de points.)
- **Température / beta** : `beta = 30,0`, soit une température `T = 1/beta ≈ 0,0333`.
  `beta` pondère le softmax `p ∝ exp(beta X x)` du champ de Hopfield.
- **Ce qui est vérifié (KL / logZ)** : le script ne calcule **pas** un KL. Il calcule
  `logdensity(x) = logsumexp(beta X x) − log N`, c'est-à-dire `log Z_hat − log N`, un
  estimateur par échantillonnage de logZ (moyenne Monte-Carlo de exp(beta X x) sur les N
  points), évalué au point de la sonde avant et après 18 pas d'ascension répulsive
  (`x ← x − eta (m − x)`, reprojeté sur la sphère, `eta=0,5`). La « chute de log-densité »
  est donc en réalité `logZ_hat(final) − logZ_hat(départ)`. Aucune comparaison à une
  référence n'est faite dans le script d'origine ; la section 4 la fournit.

Exécution telle quelle (PowerShell) :

```powershell
Measure-Command { python experiments\science\j14_repulsive_ascent.py | Tee-Object -Variable out } | Select-Object TotalSeconds; $out
```

Temps mesuré : **21,07 s**. Sortie :

```
stored N=65536 D=64 modes=64 beta=30.0
start: nn_dist=0.6140  log-density=+16.442
end  : nn_dist=1.0806  log-density=+4.722
nearest-neighbor distance expansion: 1.76x  (0.6140 -> 1.0806)
log-density drop: +16.442 -> +4.722  (delta -11.721)
VERDICT: TRUE (probe fled the cluster into a void)
```

Le registre annonce « NN 1.76x, logZ −11.7 » : **reproduit** (1,76x ; −11,721).

## 2. Modification minimale (défaut inchangé)

Deux lignes dans le même fichier : `import os`, puis

```python
beta = float(os.environ.get("J14_BETA", "30.0"))
```

Sans variable d'environnement, le comportement est identique : la ré-exécution par défaut a
redonné exactement `1.76x` et `delta -11.721`, `0.6140 -> 1.0806`.

## 3. Balayage de beta (sous 3 minutes au total)

Commande exacte :

```powershell
foreach ($b in '10','20','30','50','80') {
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $out = if ($b -eq '30') { python experiments\science\j14_repulsive_ascent.py } else { $env:J14_BETA=$b; python experiments\science\j14_repulsive_ascent.py }
  Remove-Item Env:J14_BETA -ErrorAction SilentlyContinue
  $sw.Stop()
  "### beta=$b  elapsed=$([math]::Round($sw.Elapsed.TotalSeconds,2))s"
  $out | Select-String '^(start|end|nearest|log-density|VERDICT)'
}
```

Total des cinq exécutions : 19,83 + 13,55 + 20,56 + 30,20 + 25,56 = **109,7 s** (≈ 1 min 50 s).

| température T = 1/beta | beta | NN dist (départ → fin) | logZ (départ → fin, delta) | temps |
|---|---|---|---|---|
| 0,1000 | 10 | 0,6140 → 0,9501 (1,55x) | +2,548 → +0,421 (−2,127) | 19,83 s |
| 0,0500 | 20 | 0,6140 → 1,0782 (1,76x) | +9,281 → +2,166 (−7,115) | 13,55 s |
| 0,0333 | 30 (défaut) | 0,6140 → 1,0806 (1,76x) | +16,442 → +4,722 (−11,721) | 20,56 s |
| 0,0200 | 50 | 0,6140 → 1,1117 (1,81x) | +31,407 → +11,039 (−20,368) | 30,20 s |
| 0,0125 | 80 | 0,6140 → 1,1184 (1,82x) | +54,900 → +21,248 (−33,653) | 25,56 s |

Lecture honnête des temps : le coût par exécution ne dépend pas de beta (même N, mêmes 18 pas) ;
l'écart 13,6–30,2 s est du bruit d'horloge murale sur 2 cœurs, pas un effet de beta. Le ratio NN
croît de 1,55 (beta=10) à 1,82 (beta=80) puis sature (1,81 → 1,82 entre 50 et 80) ; la chute de
logZ croît avec beta, ce qui est mécanique puisque `logZ_hat` est multiplié par beta.

## 4. Vérification indépendante à chaque réglage

Script de contrôle : `C:\Users\Yuri\AppData\Local\Temp\opencode\j14_reference.py`
(hors dépôt, pour ne toucher aucun autre fichier). Trois contrôles par réglage :

1. **Rejeu du même jeu de données** (graine et ordre de tirage identiques) avec des
   formulations différentes : `np.logaddexp.reduce` au lieu du décalage par le max,
   distances au carré `2 − 2 x·w` au lieu de `‖X − x‖`, softmax en `exp(s − lse)`.
2. **Calcul brut en Python pur** sur les points de départ et d'arrivée : boucles
   explicites de produits scalaires et de distances, `math.fsum` pour le logsumexp.
3. **Distance à la fin au centre de mode le plus proche** (vérifie l'idée de « vide »).

```powershell
foreach ($b in '10','20','30','50','80') { $env:J14_BETA=$b; python C:\Users\Yuri\AppData\Local\Temp\opencode\j14_reference.py }
```

Résultats de référence (identiques aux valeurs du tableau à la précision affichée, 4 décimales
pour NN, 3 pour logZ) :

| beta | NN fin (réf.) | logZ fin (réf.) | delta logZ (réf.) | centre de mode le plus proche |
|---|---|---|---|---|
| 10 | 0,950078 | +0,421431 | −2,1267 | 1,0990 |
| 20 | 1,078236 | +2,165863 | −7,1153 | 1,2708 |
| 30 | 1,080557 | +4,721509 | −11,7206 | 1,2834 |
| 50 | 1,111750 | +11,038574 | −20,3684 | 1,2640 |
| 80 | 1,118443 | +21,247565 | −33,6527 | 1,2527 |

Le rejeu numpy et le calcul Python pur concordent entre eux et avec le script d'origine pour
les cinq réglages. À beta ≥ 20, la sonde finale est à ~1,27 du centre de mode le plus proche
(les modes sont à distance mutuelle ~√2 en moyenne sur la sphère) : elle a bien quitté le
voisinage de son mode de départ.

## 5. Verdict

**TRUE pour les cinq réglages** : dans chaque cas, la distance au plus proche voisin augmente
et logZ estimé diminue (le critère `nn1 > nn0 et ld1 < ld0` du script). L'effet est le plus
faible à beta=10 (1,55x, −2,13) et sature vers beta=50–80 (1,81–1,82x). Le réglage par défaut
beta=30 est un bon compromis : ratio 1,76x pour un coût identique aux autres.

## 6. Limites et risque résiduel

- La référence de la section 4 partage le jeu de données et le même algorithme (eta=0,5,
  18 pas) : elle valide l'arithmétique et l'implémentation, **pas** la justesse de l'algorithme
  lui-même ni la valeur exacte de logZ (estimateur Monte-Carlo à N=65536 points, biais
  inconnu et non quantifié ici).
- N = 65536 points, pas 1 M comme dans le papier ; les grandes déviations de logZ à beta=80
  ne sont donc pas testées à l'échelle du papier.
- L'étiquette « log-densité » du script est un `logZ_hat − log N` : ce n'est pas une densité
  normalisée ni un KL. Toute lecture du « drop » comme un KL serait fausse.
- Trois exécutions seulement pour les temps : l'incertitude d'horloge est de plusieurs secondes.
