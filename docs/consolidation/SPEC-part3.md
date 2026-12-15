# Consolidation specs - part 3

**Portee :** 8 specs de `C:\Users\Yuri\Desktop\PROMPTS\` :
XENO-METABOLIC-FBA, CRISPR, XENO-ACOUSTIC-SURGERY, Sub-Millisecond Bayesian Hypocenter,
Zero-MCMC Exoplanet, Data-Driven Subgrid-Scale LES, Anchor-Conditioned Protein Loop,
Exact 40-Qubit Spin-Glass.
**Source :** spec (claims de tete) vs rapport(s) livre(s) sous `docs/`. Aucun chiffre n'est
invente : chaque mesure est citee telle quelle du rapport.
**Contexte :** tous les rapports sont a echelle reduite et le disent (code, donnees et
materiel des papiers non publies). Une reduction d'echelle explicitement citee est classee
ECART DOCUMENTE, pas NON TESTE.

Legende des verdicts :
- **CIBLE ATTEINTE** : mesure egale ou meilleure que la cible.
- **ECART DOCUMENTE** : mesure differente (souvent moindre), et le rapport le dit.
- **ECART NON DOCUMENTE** : ecart presente comme s'il etait atteint.
- **NON TESTE** : aucune mesure correspondante.

---

## 1. XENO-METABOLIC-FBA.md - rapport `J-26-result.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Echelle : 2^20 modes, 32 reactions | 1 048 576, R^32 | 100 000 (3 125 boites x 32), 10 reactions | ECART DOCUMENTE | spec:17-28 ; J-26-result.md:9-15 |
| Dinkelbach atteint le ratio max exact | optimum exact | 20/20 lambda et 20/20 argmax identiques a la force brute | CIBLE ATTEINTE | spec:208 ; J-26-result.md:49, :67 |
| Convergence en 1-3 iterations | 1-3 | mises a jour lambda 1..3 (20/20) ; evaluations Q 2..4, <=3 dans 19/20 (draw 14 = 4) | ECART DOCUMENTE | spec:208 ; J-26-result.md:50, :68 |
| Lift +60% (0.96 -> 1.54) | +60% | lift moyen +3.0% (0.0%..+7.5%) ; direction coherente, nombres non reproduits | ECART DOCUMENTE | spec:74, :303 ; J-26-result.md:51, :70 |
| Latences 0.88 ms / 0.12 ms, zero rebuild | 0.88 / 0.12 ms | non mesurees ; 54.6 s pour 20 tirages (numpy) | NON TESTE | spec:74, :106 ; J-26-result.md:58, :72 |
| Pruning knockout sans faux elagage | 0 faux elagage | 0 faux elagage sur 20 tirages x 2 ensembles x 3 125 boites ; selectivite non exercee (tout-ou-rien) | CIBLE ATTEINTE | spec:94-106 ; J-26-result.md:52-53, :69 |
| Rxn 0..3 bloquees -> rxn 4..7 a 0.792 | 0.792 | non teste : aucun indice 4..7 n'existe parmi 32 reactions ; claim incoherent | NON TESTE | spec:106, :304 ; J-26-result.md:71 |
| ASAN/UBSAN propre | propre | non teste (Python/numpy) | NON TESTE | spec:106 ; J-26-result.md:76 |

## 2. CRISPR.md - rapport `J-27-result.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Echelle 2^20 loci, 64D | 1 048 576 | M=4096 et 65 536 ; D=64 ; beta=18 | ECART DOCUMENTE | spec:13-25 ; J-27-result.md:7-11 |
| Z_off exact (BVH = somme exacte) | exact | err. rel. max 5.3e-16 (PASS <= 1e-12) ; 2.2e-14 a M=65536 | CIBLE ATTEINTE | spec:44-55 ; J-27-result.md:26-27, :55 |
| P_on = 0.8924 | 0.8924 | P_on = 0.500000 (artefact de definition : Z_off inclut la cible) | ECART DOCUMENTE | spec:122, :441 ; J-27-result.md:22, :70-74 |
| Selectivite Mut/WT 47.01x | 47.01x | 3.486780731704e12, degenere (A_wt = 0, c0=1) ; non comparable | ECART DOCUMENTE | spec:122 ; J-27-result.md:44, :65-69 |
| Latence 11.02 ms ; build 996.40 ms | 11.02 ms | non teste a 2^20 ; a M=4096 BVH 47.585 ms vs brute 0.801 ms (M=65536 : 780.849 vs 32.841) | ECART DOCUMENTE | spec:122, :435 ; J-27-result.md:30-31, :57 |
| Dinkelbach 1-SNP exact | optimum | 4 iterations, argmax t=242 et ratio 1.604444 identiques a la brute | CIBLE ATTEINTE | spec:356-426 ; J-27-result.md:38-42, :58-60 |
| Aff(Mut)=1.5017, Aff(WT)=1.2878 | 1.5017 / 1.2878 | non testes (liste explicite) | NON TESTE | spec:159, :442 ; J-27-result.md:86-87 |
| ASAN/UBSAN, zero rebuild | propre | non testes | NON TESTE | spec:122 ; J-27-result.md:92-94 |

## 3. XENO-ACOUSTIC-SURGERY.md - rapport `J-batch12-goal-ideas.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Echelle 1 048 576 wavefronts, 65 536 chunks | 1M / 65 536 | N=8192, 512 chunks de 16 | ECART DOCUMENTE | spec:286, :1087-1101 ; J-batch12:48, :82 |
| Aucun faux negatif, argmax = oracle FP64 | exact | 0/20 desaccords vs oracle exhaustif | CIBLE ATTEINTE | spec:286, :1078 ; J-batch12:51 |
| Convergence en 3 iterations | 3 | 3.6 | ECART DOCUMENTE | spec:286 ; J-batch12:52 |
| 51 chunks ouverts au total | 51 | 51.8% de chunks par iteration (papier 51/65536 = 0.078%) | ECART DOCUMENTE | spec:286, :1169 ; J-batch12:53 |
| Suppression 1 003 044x (0.7950 -> 7.926e-7) | 1 003 044x | mediane 4.9x (c0=0.01 plafonne I_B) | ECART DOCUMENTE | spec:286-298 ; J-batch12:55-57 |
| Retention cible 79.3% (0.7888 vs 0.9951) | 0.793 | 0.647 | ECART DOCUMENTE | spec:298 ; J-batch12:58 |
| Latence 1.64 ms | 1.64 ms | non mesuree | NON TESTE | spec:286 ; J-batch12:46-58 |

## 4. Sub-Millisecond Bayesian Hypocenter Inve.md - rapport `J-batch12-goal-ideas.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Echelle 2^20, 16 stations, build 870.56 ms | 2^20 / 16 | grille 32^3, 8 stations, 3 hors ligne | ECART DOCUMENTE | spec:17-29 ; J-batch12:62-63, :83 |
| Posterior exact vs FP64 : 4.26e-14 | 4.26e-14 | max \|moyenne\| 6.4e-14 km ; max \|std\| 5.1e-13 km | ECART DOCUMENTE | spec:106 ; J-batch12:67-68 |
| 0.708%-6.316% chunks ouverts | 0.708% | 25.78% | ECART DOCUMENTE | spec:106 ; J-batch12:69 |
| Latence 0.42-1.05 ms | 0.42-1.05 ms | non mesuree | NON TESTE | spec:106 ; J-batch12:60-76 |
| Marginalisation exacte des stations hors ligne, zero rebuild | exacte | piege Q_offline=0 : 31.36 km vs 0.00 km avec masque actif | CIBLE ATTEINTE | spec:38-99 ; J-batch12:71-73 |
| Dinkelbach demix Lat -73.2 -> -11.5 km (vrai -4.12) | -11.5 km | lambda 3.60 (vrai 3.5) mais moyenne encore a 12.19 km | ECART DOCUMENTE | spec:106 ; J-batch12:74-76 |
| Benchmark 16 stations : Lat -4.09+-0.87, Lon 21.97+-1.31, Depth 24.9+-1.6 | ces valeurs | a 8 stations : -3.79+-3.01, 22.16+-2.89, 24.1+-3.7 (vrai -4, 22, 25) | ECART DOCUMENTE | spec:433 ; J-batch12:65-66 |

## 5. Zero-MCMC Exoplanet Transmission Retriev.md - rapport `J-30-result.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Echelle 2^20 spectres, 64 bandes, 8/64 masquees | 2^20 / 64 | grille 64x64 = 4096, 32 bandes, 4/32 masquees (indices 9-12) | ECART DOCUMENTE | spec:32-45 ; J-30-result:8-14, :27 |
| Zero-pad biaise : >1 dex, 437 K | >1 dex / 437 K | 1.521 dex et 586.6 K vs moyenne posterior (1.9 dex / 750 K vs verite, derive) | CIBLE ATTEINTE | spec:45-75 ; J-30-result:36-44, :57-61 |
| Masque actif : logCH4 -2.20+-0.15, Teq 1245+-40 K | -2.20 / 1245 | logCH4 -1.778 (dans 1 sigma) ; Teq 500 K (borne, ~1.4 sigma) | ECART DOCUMENTE | spec:75 ; J-30-result:38-44, :63-68 |
| Ouverture chunks 12.7x (14.77% -> 1.16%) | 1.16% | proxy : A 1/64 vs B 3/64 (ratio 0.33x), sens inverse | ECART DOCUMENTE | spec:75 ; J-30-result:46-52, :70-75 |
| Latence 1.26 ms, 4.23e-05 vs oracle, ASAN | 1.26 ms | non testes | NON TESTE | spec:75 ; J-30-result:99-100 |
| Valeurs absolues -3.20/-2.12, 816/1253 K, +-0.15, +-40 K | ces valeurs | non testees (donnees/modele du papier requis) | NON TESTE | spec:67-75 ; J-30-result:95-96 |

## 6. Data-Driven Subgrid-Scale LES Turbulence.md - rapport `J-31-result.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Echelle 2^20 patches R^32 | 2^20 | N=16 384 (DNS 128^2 2D), 32-D | ECART DOCUMENTE | spec:16-44 ; J-31-result:7-11 |
| Erreur relative 0.84% | 0.84% | 0.1787 moyenne (0.1982 agregee) | ECART DOCUMENTE | spec:87-115 ; J-31-result:58-60, :106 |
| Latence 0.36 ms, 2 778 q/s (8 coeurs) | 0.36 ms | 1.763 ms/requete, 567.2 q/s (1 thread) | ECART DOCUMENTE | spec:115 ; J-31-result:61, :108 |
| 99.85% elague / 0.148% chunks ouverts | 0.148% | 97.901% elague / 2.099% retenu | ECART DOCUMENTE | spec:115, :312 ; J-31-result:60, :107 |
| ASAN/UBSAN propre | propre | non teste (numpy) | NON TESTE | spec:115 ; J-31-result:134-145 |

## 7. Anchor-Conditioned 3D Protein Loop Inpai.md - rapport `J-32-result.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Echelle 2^20 conformations, D=96, masque 24..71, ancres 0..23/72..95 | 2^20 | N=2^14 ; masque 8..23, ancres 0..7/24..31 (convention d'indices differente, non discutee) | ECART DOCUMENTE | spec:6-18 ; J-32-result:10-11, :26 |
| Neff = 1 862.9 | 1 862.9 | moyenne 2 044.2 +- 1 077.3 (estimateur non defini dans le papier) | ECART DOCUMENTE | spec:18 ; J-32-result:28, :55 |
| 2.708% chunks ouverts | 2.708% | 99.860% | ECART DOCUMENTE | spec:18 ; J-32-result:29, :56 |
| Latence 1.63 ms | 1.63 ms | 58.21 +- 39.25 ms/requete | ECART DOCUMENTE | spec:18 ; J-32-result:30, :57 |
| Anchor-RMSD 0.0039 ; Loop-Middle-RMSD 0.0086 | 0.0039 / 0.0086 | 0.0449 / 0.1442 A | ECART DOCUMENTE | spec:18 ; J-32-result:36-37, :54 |
| ASAN/UBSAN propre | propre | non teste | NON TESTE | spec:18 ; J-32-result:70-76 |

## 8. Exact 40-Qubit Bounded-Cut Spin-Glass Ground States and Partition Functions.md - rapports `J-batch11-retrieval-spinglass.md`, `J33-scaleup.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| 40 qubits, D_cut=8, 2^40 etats | 40 qubits | 24/26/28 qubits, D_cut=4 | ECART DOCUMENTE | spec:11-41 ; J-batch11:25-27 ; J33-scaleup:11-15 |
| E_min exact | exact | exact vs force brute a 24/26/28q (-56.839049 / -61.823571 / -70.199056) | CIBLE ATTEINTE | spec:232-247 ; J-batch11:31 ; J33-scaleup:23-25 |
| 99.99128% paires elaguees (374 584 evaluees) | 99.99128% | 99.96 / 99.997 / 99.99% (28/8/68 paires ouvertes a 24/26/28q) | ECART DOCUMENTE | spec:232 ; J-batch11:31-32 ; J33-scaleup:13-15 |
| lnZ(4.0) exact par pruning | 113.543826 | 100% des paires ouvertes ; lnZ exact seulement par force brute (281.928844 a 28q) | ECART DOCUMENTE | spec:232-247 ; J-batch11:33-35 ; J33-scaleup:47-48 |
| E_min = 28.049337, lnZ = 113.543826, Omega_eff = 22.40 | ces valeurs | non testes (instance differente) | NON TESTE | spec:232 ; J-batch11:29 ; J33-scaleup:23-25 |
| 860.85 ms (8 coeurs) | 860.85 ms | 12.1 / 25.6 / 229.0 s (2 coeurs) | ECART DOCUMENTE | spec:247 ; J33-scaleup:11-15 |
| ASAN/UBSAN propre | propre | non teste | NON TESTE | spec:247 ; J-batch11:23-37 ; J33-scaleup:78-84 |

---

## Recapitulatif par verdict

| VERDICT | n | part |
|---|---:|---:|
| CIBLE ATTEINTE | 8 | 14.8% |
| ECART DOCUMENTE | 33 | 61.1% |
| ECART NON DOCUMENTE | 0 | 0.0% |
| NON TESTE | 13 | 24.1% |
| **Total** | **54** | 100% |

Par spec (CIBLE / ECART DOC / ECART NON DOC / NON TESTE) :
METABOLIC-FBA 2/3/0/3 - CRISPR 2/4/0/2 - ACOUSTIC 1/5/0/1 - HYPOCENTER 1/5/0/1 -
EXOPLANET 1/3/0/2 - LES 0/4/0/1 - PROTEIN LOOP 0/5/0/1 - SPIN-GLASS 1/4/0/2.

## Lecture

- Aucun ecart non documente : chaque claim non reproduite est explicitement signalee
  comme telle dans son rapport.
- Les mecanismes exacts reproduisent (Dinkelbach exact, BVH = somme exacte, 0 faux
  negatif acoustique, piege des stations mortes, E_min exact du spin-glass), mais les
  chiffres de performance du papier (latence, suppression, taux d'ouverture, echelle 2^20)
  ne sont pas atteints aux echelles testees.
- Les 13 NON TESTE sont surtout : latences absolues et ASAN/UBSAN (C non fourni),
  valeurs d'instance du papier (Aff(Mut)/Aff(WT), E_min/lnZ/Omega_eff a 40 qubits),
  et 40 qubits / D_cut=8 (memoire : 30 qubits ~26 GB estime, non lance).
- Risque residuel : les rapports sont a echelle reduite et sur des instances
  synthetiques differentes ; une reproduction a l'echelle du papier reste impossible
  sans son code, ses donnees et son materiel.
