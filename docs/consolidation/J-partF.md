# Consolidation J-* - part F (8 entrees)

Date: 2026-12-15. Regle appliquee: `docs/consolidation/PLAN.md` (regles 1-4).
Rapports lus integralement: J-32-result.md, J-36-result.md, J02-int4-vs-int8.md,
J02-root-cause.md, J05-scaleup.md, J27-real-guides.md, J32-real-pdb.md, J03-dual-bound.md.
Methode: lecture complete de chaque rapport + extraction de chaque token numerique des entrees
feed (metric/detail) et recherche du token (ou de sa forme equivalente: arrondi, notation
scientifique, separateur de milliers) dans le rapport cite. Aucun chiffre ni aucune ligne n'a
ete invente; chaque evidence est une ligne reellement lue.

## J-32 - Protein loop kernel posterior (synthetic manifold, reduced)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-32 | metric: kernel 0.1442 A vs R1 0.1151 | present (table noyau / R1) | J-32-result.md:36, :35 | TRUE |
| J-32 | metric: 99.86% chunks open | present (99.860%, sd 2.732%) | J-32-result.md:29 | TRUE |
| J-32 | detail: N=2^14, 16,000 library / 384 queries | present ("N = 16384 = 2^14 ... library 16000 / queries 384") | J-32-result.md:23 | TRUE |
| J-32 | detail: 32 C-alpha | present ("Base = 32 C-alpha") | J-32-result.md:11 | TRUE |
| J-32 | detail: kernel beats R0 (0.1442 vs 0.2045 A) | present (R0 0.2045, noyau 0.1442, lignes de verdict) | J-32-result.md:34, :36, :50 | TRUE |
| J-32 | detail: loses to R1 (0.1151 A) | present ("not reproduced", R1 0.1151) | J-32-result.md:35, :51 | TRUE |
| J-32 | detail: AABB lower bound never exceeds the true minimum (0 violation) | present (max lb-actual = 0.000e+00, "never positive") | J-32-result.md:29, :53 | TRUE |
| J-32 | detail: 58.2 ms/query | present (58.2083 +/- 39.2465 ms) | J-32-result.md:30 | TRUE |

Aucune section posterieure ne retracte le resume; le "Reading of the negative result" (:59-61)
explique la perte face a R1 sans la contredire. Aucun DEFAUT.

## J-36 - XENO-HEAR-THE-DRUM gauge experiment (reduced)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-36 | metric: E unc 1.3166 vs gauge 0.8939 | present (1.316639 / 0.893904) | J-36-result.md:37, :38 | TRUE |
| J-36 | metric: 0/20 seeds pass | present ("passes both: 0/20") | J-36-result.md:50 | TRUE |
| J-36 | detail: 128 entries (8 shapes x 16 rotations) | present | J-36-result.md:12, :23 | TRUE |
| J-36 | detail: 10 eigenvalues | present (10, first 16 solved) | J-36-result.md:13 | TRUE |
| J-36 | detail: 5% noise | present ("5% spectral noise", "5% noise on 10 eigenvalues") | J-36-result.md:65, :92 | TRUE |
| J-36 | detail: O(2) averaging cancels coefficients (0.00000 vs 0.06488) | present (amplitude true 0.06488 / unc 0.00000) | J-36-result.md:43 | TRUE |
| J-36 | detail: gauge recovers a2 = 0.04696, not a3/b3 | present (a2 0.04696; a3/b3 average to 0) | J-36-result.md:41, :62-63 | TRUE |
| J-36 | detail: pass criterion fails (0/20) | present ("FAIL ... 0/20 pass both") | J-36-result.md:44, :50 | TRUE |
| J-36 | detail: rotation check 1.2387% (<2%) | present | J-36-result.md:30 | TRUE |

Le "Solver caveat" (:101-108) ne retracte rien du resume: il qualifie les magnitudes absolues
(~4% de biais), coherent avec les differences de rotation a 1.24%. Aucun DEFAUT.

## J-02-int4 - XPv4 argmax vs key precision (int8 vs int4, with/without rerank)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-02-int4 | metric: rerank 16/16 at D=32/64/128 | present (table, rangées "oui", int8 et int4) | J02-int4-vs-int8.md:58-59, :62-63, :66-67 | TRUE |
| J-02-int4 | metric: no rerank D=128: int8 4/16, int4 0/16 | present (table) | J02-int4-vs-int8.md:64-65 | TRUE |
| J-02-int4 | detail: full 4096-token scan reproduces XPv4 hits 6/6 | present ("6 combinaisons sur 6") | J02-int4-vs-int8.md:85 | TRUE |
| J-02-int4 | detail: argmax loss from key quantization, not page pruning | present (phrase identique) | J02-int4-vs-int8.md:85-86 | TRUE |
| J-02-int4 | detail: rerank int4 = int8 (16/16, min_cos 1.0, max_dlogZ <= 6e-5) | present; "6e-5" ecrit 0.00006 dans le rapport | J02-int4-vs-int8.md:66-67, :92 | TRUE |
| J-02-int4 | detail: sans rerank int4 pire (min_cos 0.962 vs 0.995 a D=128) | present; 0.995 est l'arrondi de 0.994773 | J02-int4-vs-int8.md:64-65, :98 | TRUE |
| J-02-int4 | coherence inter-rapports: rerank D=128 = 16/16 | contredit par J02-root (4/16) avec le meme drapeau, les memes donnees et le meme ck=2907 / min_cos=1.000000 / max_dlogZ=0.00006 | J02-int4-vs-int8.md:66 vs J02-root-cause.md:51 | UNVERIFIABLE (residu R1) |

Aucune correction interne au rapport. Aucun DEFAUT intra-entree; voir le residu R1.

## J-02-root - Root cause of XPv4 4/16 hits at B=16

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-02-root | metric: true token opened 16/16 | present ("exactly scored ... for every query", pactive/opened=1 sur 16 lignes) | J02-root-cause.md:121, :137 | TRUE |
| J-02-root | metric: elected 4/16 | present ("only 4 are elected"; hits B=16 = 4/16) | J02-root-cause.md:138, :51 | TRUE |
| J-02-root | metric: FP32 probe + rerank 16/16 | present (hits=16/16) | J02-root-cause.md:128 | TRUE |
| J-02-root | detail: verdict B, election int8 probe vs FP32 chunk max, strict > | present (verdict B; mecanisme detaille) | J02-root-cause.md:135, :138 | TRUE |
| J-02-root | detail: exact probe + rerank 16/16; exact probe + int8 chunk 4/16 | present (16/16 puis 4/16) | J02-root-cause.md:128-129 | TRUE |

La note :141 ("the strict > itself is not the trigger") ne retracte pas le verdict : elle precise
que l'absence d'egalite n'est pas en cause, pas que la comparaison inter-domaines ne l'est pas.
Aucun DEFAUT.

## J-05-scaleup - Shannon rate-distortion frontier at larger N

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-05-scaleup | metric: 0 points below Shannon; mean gap +0.947 bits at N=800k | present (8 points, 0 sous Shannon, +0.9470 moyen) | J05-scaleup.md:55 | TRUE |
| J-05-scaleup | detail: N=800,000, b=1..8, 8 points, 0 below, +0.9470 | present | J05-scaleup.md:55, :70-72 | TRUE |
| J-05-scaleup | detail: default N=400,000 +0.8446 | present (registre +0.8446) | J05-scaleup.md:18, :54 | TRUE |
| J-05-scaleup | detail: N=2,000,000: 0 below, +0.8472 | present (7 points, 0, +0.8472) | J05-scaleup.md:56 | TRUE |
| J-05-scaleup | detail: memory <= 104.6 MB | present (104.6 Mo, budget 8 Go) | J05-scaleup.md:56, :97 | TRUE |
| J-05-scaleup | detail: gap measures quantizer suboptimality, not the bound | present ("pas une mesure de precision de la borne mais de la sous-optimalite du quantifieur") | J05-scaleup.md:90-91 | TRUE |

Aucune section posterieure ne retracte le resume; la convergence de Lloyd est explicitement
declaree non verifiee (:95-96, :107) et le feed ne l'affirme pas. Aucun DEFAUT.

## J-27-real - CRISPR BVH on real TP53 guides

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-27-real | metric: 21/2497 leaves (0.84%) | present (table) | J27-real-guides.md:19 | TRUE |
| J-27-real | metric: Z rel err 0.0 | present (0.00; 1.14e-13 sur 5 requetes de controle) | J27-real-guides.md:18 | TRUE |
| J-27-real | metric: BVH 0.04x brute | present (gain 0.04x) | J27-real-guides.md:23 | TRUE |
| J-27-real | detail: 2497 real 16-nt windows of TP53 | present | J27-real-guides.md:9 | TRUE |
| J-27-real | detail: pruning/exactness generalize (0.84% leaves, Z identical) | present (99.2% elagues; erreur relative 0.0) | J27-real-guides.md:18-19, :27-28 | TRUE |
| J-27-real | detail: ~25x slower (17.87 vs 0.63 ms/query) | present; le rapport dit "~25-28x" et le ratio exact 17.87/0.63 = 28.4x | J27-real-guides.md:21-22, :29 | TRUE |
| J-27-real | detail: negative result confirmed on real data | present ("negatif et confirme sur donnees reelles") | J27-real-guides.md:33 | TRUE |

Aucun DEFAUT. Le "~25x" du feed est une borne basse de la plage du rapport (28.4x exact) -
imprecision cosmetique, pas un chiffre invente.

## J-32-pdb - Protein loop kernel on real PDB conformations (1D3Z)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-32-pdb | metric: kernel 0.077 A beats R1 0.089 | present (table) | J32-real-pdb.md:22-23 | TRUE |
| J-32-pdb | metric: 66.08% chunks open | present (table) | J32-real-pdb.md:26 | TRUE |
| J-32-pdb | detail: 495 conformations (11 models x 45 windows, 372/123 split) | present (11 x 45 = 495; 372 + 123 = 495) | J32-real-pdb.md:11-12 | TRUE |
| J-32-pdb | detail: kernel 0.077 beats R0 6.312 and R1 0.089 (14%) | present (R0 6.312, R1 0.089, "soit 14 %") | J32-real-pdb.md:21-23, :33 | TRUE |
| J-32-pdb | detail: AABB weaker (66.08% open vs 99.9% synthetic) | present (table 99.86 %, texte "99.9 %") | J32-real-pdb.md:26, :36 | TRUE |
| J-32-pdb | detail: single protein, correlated windows | present (11 modeles, fenetres chevauchantes, split non i.i.d.) | J32-real-pdb.md:43-45 | TRUE |

Aucun DEFAUT. Note: le "Risque residuel" (:51-53) qualifie l'avantage sur R1 (0.012 A) de non
significatif; le feed le dit "beats" comme la table du rapport (:25 "oui (de peu)") et mentionne
deja les fenetres correlees - pas de contradiction, mais une nuance possible pour le parent.

## J-03-dual - J-03 dual (ellipsoid) vs ball bound

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-03-dual | metric: 0 false negatives in 108 runs | present (27 cellules x 2 bornes x 2 tolerances; 0 FN partout) | J03-dual-bound.md:129, :131 | TRUE |
| J-03-dual | metric: opened 82.6% ell vs 93.7% ball at delta=1e-2 | present (agregats) | J03-dual-bound.md:119-120 | TRUE |
| J-03-dual | detail: T=65536, 16 clusters, 27 cells x 2 bounds x 2 tolerances | present | J03-dual-bound.md:6, :129 | TRUE |
| J-03-dual | detail: max rel error 2.99e-06 (1e-4) and 7.72e-04 (1e-2) | present (agregats et claims) | J03-dual-bound.md:79, :120, :134 | TRUE |
| J-03-dual | detail: ellipsoid prunes more on average (17.4% vs 6.3% at 1e-2) | present (complement exact de 82.6 % / 93.7 %) | J03-dual-bound.md:137-138 | TRUE |
| J-03-dual | detail: not always tighter (1/27 cell worse) | present (d=16, B=32, graine 2, 1e-2: 206 vs 212) | J03-dual-bound.md:148-151 | TRUE |
| J-03-dual | detail: at 1e-4 still opens 97.3% on average | present (opened mean 97.3%, min 79.3%) | J03-dual-bound.md:79, :159 | TRUE |
| J-03-dual | detail: no speed gain measured | present | J03-dual-bound.md:172-173 | TRUE |

Aucune section de correction; les claims FALSE (:145-151) portent sur des affirmations externes
("bit a bit", "toujours plus serre") que le feed ne reprend pas. Aucun DEFAUT.

## Resume

- Entrees auditees: 8. DEFAUTS constates: **0**.
- Chaque token numerique des 8 entrees feed a ete retrouve dans son rapport cite, soit
  litteralement, soit sous une forme equivalente verifiee: `6e-5` = `0.00006`
  (J02-int4-vs-int8.md:92), `0.995` = arrondi de `0.994773` (:98), `99.9` = arrondi de `99.86`
  (J32-real-pdb.md:36). Aucune correction de feed n'est proposee, faute de DEFAUT.
- Residus:
  - **R1 (a arbitrer par le parent)**: conflit inter-rapports non resolu sur le rerank a D=128.
    J02-int4-vs-int8.md:66 donne 16/16 hits; J02-root-cause.md:51 donne 4/16 avec le meme
    drapeau `XP_FP32_RERANK`, le meme fichier de donnees, et des valeurs identiques de
    ck=2907, min_cos=1.000000, max_dlogZ=0.00006. Les deux builds int8 sans rerank concordent
    (4/16), seul le chemin rerank diverge: une resolution demande de re-executer les deux
    binaires, je ne peux pas trancher par lecture seule et je ne propose pas de correction
    inventee.
  - **R2 (cosmetique)**: J-27-real "~25x" est la borne basse de "~25-28x" (J27-real-guides.md:29);
    le ratio exact des ms cites est 28.4x.
  - **R3 (cosmetique)**: J-02-int4 "0.995" est l'arrondi de 0.994773 (J02-int4-vs-int8.md:98).
  - **R4 (nuance)**: J-32-pdb "beats R1" porte sur 0.012 A que le rapport (:51-53) declare non
    significatif; le feed mentionne deja "correlated windows".
- Non verifie: je n'ai re-execute aucun binaire ni script; seules la consistance documentaire
  et la presence des chiffres ont ete verifiees.
