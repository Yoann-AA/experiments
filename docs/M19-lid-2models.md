# M-19 · J-13 étendu : LID sur un 2e modèle

**Question :** le LID qui chute de `809` (L3) à `2.5` (L24) sur Qwen2.5-0.5B est-il un artefact du modèle ?
**Méthode :** même procédure exacte (Levina-Bickel MLE, même texte de 80 répétitions, dédoublonnage `np.unique`, `T=4096`, `K=10`) appliquée à un 2e modèle, puis comparaison de la forme de la courbe LID vs k.

**Machine :** Windows, 2 cœurs, 16 Go · torch 2.9.1+cpu · transformers 5.15.0 · numpy 2.2.6

## Modèles

| # | Modèle | Couches | dim | Tokens (n) |
|---|--------|--------:|----:|-----------:|
| 1 | `Qwen/Qwen2.5-0.5B` (défaut du script) | 25 hidden states | 896 | 1921 |
| 2 | `Qwen/Qwen2-0.5B-Instruct` | 25 hidden states | 896 | 1921 |

Le 2e modèle est le seul petit modèle en cache, de contexte long, réellement chargeable ici.
Le texte fait ~2,8k tokens en BPE GPT-2 : `distilgpt2` (1024 positions), `opt-125m` (2048) et les
modèles BERT (512) **n'ont pas été mesurés** car leur limite de positions est inférieure à la longueur
du texte (distilgpt2 a été essayé : `IndexError: index out of range in self` sur `wpe`).
`Qwen/Qwen3.5-0.8B` n'a pas été mesuré (pas de `config.json` dans le cache, donc non chargeable en l'état).

## Édition du script

`experiments/science/r1_lid.py` : deux options d'environnement, défaut inchangé.
- `R1_MODEL` (défaut `Qwen/Qwen2.5-0.5B`)
- `R1_KS` (défaut `5,10,20`) : valeurs de k du balayage sur la dernière couche.

Vérification du défaut : après édition, `python experiments\science\r1_lid.py` produit les 25 lignes
par couche **identiques** au run d'avant édition (`LID mean across layers: min=2.46 (L24) max=809.33 (L3) median=5.88`).

## Commandes exactes

```powershell
# Modèle 1, défaut (avant/après édition)
python experiments\science\r1_lid.py

# Modèle 1, balayage k étendu
$env:R1_KS='2,4,5,10,20,40,80'; python experiments\science\r1_lid.py

# Modèle 2, balayage k étendu
$env:R1_MODEL='Qwen/Qwen2-0.5B-Instruct'; $env:R1_KS='2,4,5,10,20,40,80'; python experiments\science\r1_lid.py
```

## Tableau k | LID modèle 1 | LID modèle 2

Dernière couche (L24), points dédoublonnés. Toutes les valeurs sont mesurées.

| k | M1 moyenne | M1 médiane | M2 moyenne | M2 médiane |
|--:|-----------:|-----------:|-----------:|-----------:|
| 2 | 41.20 | 6.62 | 38.77 | 6.25 |
| 4 | 3.38 | 2.98 | 3.29 | 2.66 |
| 5 | 3.02 | 2.68 | 2.99 | 2.42 |
| 10 | 2.46 | 2.20 | 2.49 | 2.04 |
| 20 | 2.26 | 2.04 | 2.17 | 1.75 |
| 40 | 2.05 | 1.76 | 1.90 | 1.44 |
| 80 | 0.93 | 0.48 | 1.02 | 0.53 |

## Profil par couche (moyenne / médiane)

Mesuré avec `k=10` sur chaque couche. M1 = Qwen2.5-0.5B, M2 = Qwen2-0.5B-Instruct.

| couche | M1 moyenne | M1 médiane | M2 moyenne | M2 médiane |
|-------:|-----------:|-----------:|-----------:|-----------:|
| 0 | 21.84 | 23.09 | 23.71 | 21.38 |
| 1 | 4.17 | 1.38 | 23.34 | 1.40 |
| 2 | 6.47 | 2.26 | 37.01 | 1.49 |
| 3 | 809.33 | 2.16 | 121.49 | 2.57 |
| 4 | 8.34 | 1.96 | 73.56 | 2.86 |
| 5 | 4.88 | 1.93 | 16.08 | 2.55 |
| 6 | 5.85 | 2.14 | 28.95 | 2.26 |
| 7 | 5.74 | 1.96 | 4.42 | 2.35 |
| 8 | 71.64 | 1.89 | 25.11 | 2.57 |
| 9 | 5.09 | 1.86 | 6.16 | 2.68 |
| 10 | 3.89 | 1.87 | 5.33 | 2.66 |
| 11 | 4.72 | 1.89 | 5.66 | 2.74 |
| 12 | 5.81 | 1.90 | 3.96 | 2.52 |
| 13 | 7.83 | 1.97 | 4.40 | 2.31 |
| 14 | 6.48 | 2.13 | 3.98 | 2.23 |
| 15 | 9.74 | 2.14 | 5.72 | 2.19 |
| 16 | 5.27 | 2.15 | 4.56 | 2.22 |
| 17 | 48.41 | 2.00 | 3.12 | 2.15 |
| 18 | 9.43 | 2.01 | 3.25 | 2.14 |
| 19 | 6.05 | 2.07 | 3.39 | 2.15 |
| 20 | 5.88 | 2.10 | 3.46 | 2.13 |
| 21 | 59.59 | 2.15 | 2.94 | 2.10 |
| 22 | 2.59 | 2.24 | 2.78 | 2.08 |
| 23 | 2.56 | 2.25 | 2.91 | 2.05 |
| 24 | 2.46 | 2.20 | 2.49 | 2.04 |

Résumé mesuré : M1 `min=2.46 (L24) max=809.33 (L3) médiane=5.88` · M2 `min=2.49 (L24) max=121.49 (L3) médiane=4.56`.

## Verdict

**Même forme de courbe : oui (qualitativement).**

- **LID vs k (dernière couche) :** même forme pour les deux modèles. k=2 est instable et énorme
  (41.2 vs 38.8 en moyenne), puis décroissance monotone quasi identique (écart ≤ 0.29 en moyenne,
  ≤ 0.32 en médiane pour k ≥ 4), ~2.5 à k=10, et < 1 à k=80 pour les deux.
  Le LID < 1 à k=80 est le biais connu de l'estimateur MLE avec des points quasi dupliqués, pas une dimension.
- **Profil en profondeur :** même forme qualitative pour les deux modèles : pic très élevé en début
  de réseau (maximum en L3) puis effondrement vers ~2.5 en profondeur. La **valeur exacte du pic est
  propre au modèle** : 809.33 pour M1 contre 121.49 pour M2 (facteur ~6.7), et la médiane globale diffère (5.88 vs 4.56).

**Conclusion :** le chiffre `809` n'est pas reproductible tel quel sur un 2e modèle, mais la forme
« pic précoce → compression profonde vers ~2.5 » se reproduit. Ce n'est donc pas un artefact d'un seul
checkpoint ; l'amplitude exacte du pic, elle, dépend du modèle.

## Ce qui n'a PAS été mesuré (aucune estimation)

- Aucune architecture réellement différente (distilgpt2/opt/BERT bloqués par la longueur de contexte) :
  les deux modèles testés sont de la famille Qwen2. Un biais propre à cette architecture ne peut donc
  pas être exclu par ces mesures.
- Pas de balayage k sur toutes les couches (le k ne varie que sur la dernière couche, comme dans la procédure d'origine).
- Un seul texte d'entrée, une seule graine (aucune graine : l'inférence est déterministe).
