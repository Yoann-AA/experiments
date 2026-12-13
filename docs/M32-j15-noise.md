# M32 — J-15 : isométrie aveugle sous bruit croissant

Machine : Windows, 2 cœurs, 16 Go. Python 3.10.4, numpy 2.2.6, torch 2.9.1+cpu, transformers 5.15.0.
Date : 2026-12-13.

## 1. Le script d'origine

`experiments/science/j15_blind_isometry.py` :

- Embeddings réels Qwen2.5-0.5B (couche 12), texte de 1024 tokens, tronqué à 1024,
  réduits par PCA à **D = 64** dimensions → **N = 1024** vecteurs `E`.
- `R` = facteur orthogonal de `qr(matA)` avec `A` gaussien (seed 0). Clés `K = E`, requêtes `Q = E`,
  chiffrées par `K̃ = K Rᵀ`, `Q̃ = Q Rᵀ`.
- **Récupération de R** (Procrustes orthogonal sur la paire clair/chiffré) :
  `U, S, Vt = svd(Kᵀ K̃)`, `M = U Vt`, `R_rec = Mᵀ`.
- **Erreur mesurée** : `err = ||R_rec − R||_F` (norme de Frobenius) et `cos = tr(R_recᵀ R)/D`.

Résultat de référence du registre, reproduit à l'identique avant toute modification :

```
real embeddings: N=1024 D=64
argmax identical under rotation: True  (2 == 2)
UB_ball shift under rotation: 8.41e-02  (plain 2909984.5000 rot 2909984.4159, rel 2.89e-08)
UB_box shift under rotation: 12.3228  (expect NON-zero: AABB not invariant)
Procrustes recovery of R from (K, K~): ||R_rec - R|| = 4.96e-14  cos = 1.000000  (=> R is recoverable)
```

Durée totale : ~165 s au premier lancement (téléchargement/cache du modèle inclus), ~10 s ensuite.

## 2. Question ouverte : R reste-t-il récupérable avec du bruit ?

Modèle de bruit : `K̃_bruité = K Rᵀ + σ · K_rms · G`, `G` gaussien iid, `K_rms = ||K||_F/√(N·D) = 6.782`.
Donc **σ est le niveau de bruit relatif** par entrée. Même `R` (seed 0), `seeds` bruits indépendants
`default_rng(0..seeds−1)`.

### Édition minimale (opt-in, défaut inchangé)

Ajout en fin de script, déclenché uniquement par la variable d'environnement `noise_sweep` :

- `noise_sweep=1` active le balayage ; `SIGMA` = liste (défaut `0,1e-6,1e-3,1e-2,1e-1`) ; `SEEDS` = nombre de seeds (défaut 5).
- Sans `noise_sweep`, rien ne change (sortie identique, re-vérifiée : `||R_rec − R|| = 4.96e-14`, `cos = 1.000000`).

### Commandes exactes

```powershell
# référence
python experiments/science/j15_blind_isometry.py

# balayage principal (20 seeds)
$env:noise_sweep="1"; $env:SEEDS="20"; python experiments/science/j15_blind_isometry.py

# contre-vérification (5 seeds)
$env:noise_sweep="1"; $env:SEEDS="5";  python experiments/science/j15_blind_isometry.py
```

## 3. Résultats mesurés

N = 1024, D = 64, 20 seeds. `err` = moyenne ± écart-type de `||R_rec − R||_F`, `cos` = moyenne.
Temps = durée des 20 récupérations pour ce niveau (modèle déjà chargé).

| σ (bruit relatif) | erreur de R (moyenne ± σ) | cos | temps (s) |
|---|---|---|---|
| 0     | 4.9556e-14 ± 0.0000e+00 | 1.000000    | 0.182 |
| 1e-6  | 2.0802e-05 ± 5.1734e-07 | 1.000000    | 0.173 |
| 1e-3  | 2.0803e-02 ± 5.1671e-04 | 0.999997    | 0.194 |
| 1e-2  | 2.0812e-01 ± 5.1021e-03 | 0.999661    | 0.162 |
| 1e-1  | 2.0975e+00 ± 4.2190e-02 | 0.965616    | 0.172 |
| 1     | 8.9424e+00 ± 1.1360e-01 | 0.375159    | 0.422 |

(σ = 1 ajouté via `SIGMA="0,1e-6,1e-3,1e-2,1e-1,1"`, 20 seeds : la ruine de la récupération apparaît
entre σ = 1e-1 et σ = 1.)

Run 5 seeds (contre-vérification, mêmes ordres de grandeur) :
`4.9556e-14`, `2.0860e-05 ± 6.8919e-07`, `2.0862e-02 ± 6.8942e-04`, `2.0874e-01 ± 6.8927e-03`,
`2.0975e+00 ± 5.2176e-02` ; cos : 1.000000, 1.000000, 0.999997, 0.999659, 0.965608.

Le cos de σ = 0 est affiché par le script avec 6 décimales : `1.000000`.

## 4. Vérification des chiffres

[CLAIM] L'erreur croît linéairement avec σ.
-> [CHECK] pente `err/σ` sur 4 décades (mesuré, 20 seeds).
-> [EVIDENCE] 2.0802e-05/1e-6 = 20.80 ; 2.0803e-02/1e-3 = 20.80 ; 2.0812e-01/1e-2 = 20.81 ;
   2.0975/1e-1 = 20.98. Pentes quasi identiques.
-> [VERDICT] **TRUE** (linéaire, écart < 1 % sur 4 décades, 1 % de déviation à σ = 1e-1).

[CLAIM] L'ordre de grandeur correspond à l'erreur attendue au premier ordre.
-> [CHECK] (a) borne de Lipschitz de la polarisation `2||Δ||_F/s_min(K)²` avec
   `||Δ||_F = √(N·D)·σ = 256σ`, `s_min(K) = 5.7034` ; (b) prédiction du premier ordre exacte
   (formule de Lyapunov : `E||Ω||² = Σ_{i<j} 2(v_ij+v_ji)/(s_i+s_j)²`, `v_ij = σ_K² ||K[:,i]||²`,
   `σ_K = 6.782`) ; (c) contrôle isotrope numpy seul (K 1024×64 colonnes de norme 5, R aléatoire,
   20 seeds) validant l'estimateur Procrustes et la formule.
-> [EVIDENCE]
   (a) `2·256/5.7034² = 15.7` → même ordre que la pente mesurée 20.81 ; K est très mal conditionné
   (`s_max/s_min = 1706.8/5.7 ≈ 299`) ;
   (b) formule du premier ordre → pente 344.7, qui **surestime** 20.81 d'un facteur ~16 (le bruit
   n'est pas dans le régime asymptotique à σ = 1e-2 pour un K aussi mal conditionné) ;
   (c) contrôle isotrope : pente mesurée 10.6 (identique à σ = 1e-3 et 1e-2), formule du premier
   ordre 7.04 → même ordre (facteur 1.5).
-> [VERDICT] **TRUE pour la linéarité**, **PARTIEL pour la constante** : la pente mesurée 20.8 est
   du même ordre que les prédictions (15.7 à 344.7) mais aucune ne la prédit exactement ;
   l'estimateur Procrustes lui-même est validé (contrôle isotrope : mesure 10.6, prédiction 7.04).

[CLAIM] R est récupéré quasi exactement tant que σ ≤ 1e-3.
-> [CHECK] cos moyen ≥ 0.999997, erreur ≤ 2.1e-2.
-> [EVIDENCE] tableau ci-dessus.
-> [VERDICT] **TRUE**.

[CLAIM] R est encore récupéré exactement à σ = 1e-1 (10 % de bruit relatif).
-> [CHECK] erreur 2.0975, cos 0.9656.
-> [EVIDENCE] tableau ci-dessus.
-> [VERDICT] **FALSE** (dégradation, mais pas de rupture : cos reste > 0.96).

## 5. Verdict global

**TRUE** : la récupération de R résiste au bruit croissant, avec une dégradation **linéaire** en σ
(sans seuil marqué), pente mesurée ≈ 20.8. Récupération quasi exacte (cos ≥ 0.999997) jusqu'à σ = 1e-3,
erreur 0.21 à σ = 1e-2 (cos 0.99966), erreur 2.10 à σ = 1e-1 (cos 0.966), puis effondrement à σ = 1
(erreur 8.94, cos 0.375).
La frontière de sécurité reste donc celle du script : obfuscation, pas chiffrement.

Caveat : un seul `R` (seed 0) et un seul texte ; N = 1024, D = 64. Le comportement à grandes
dimensions ou avec un K mieux conditionné n'est pas mesuré ici.
