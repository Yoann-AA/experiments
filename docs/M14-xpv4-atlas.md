# M-14 - Atlas XPv4 par couche / tete sur Qwen2.5-0.5B

**Date:** 2026-12-14 · **Chantier:** M-14 (`experiments/docs/MUST-HAVES.md`)
**Systeme:** `experiments/plato/m14_xpv4_atlas.py` -> `experiments/plato/m14_xpv4_atlas_result.json`
**Critere "fini quand":** table hits par couche.

## Question

Ou l'argmax int8 d'XPv4 casse-t-il : couche 0 seulement, ou partout ? Le rapport
`docs/bench/J02-root-cause.md` avait localise la cause (election finale partant du `m_best`
int8 surestime) mais mesure une seule configuration : D=128, couche 0, tete 0+1 concatenees.

## Methode

- Modele reel **Qwen2.5-0.5B** : 24 couches, 14 tetes Q, 2 tetes KV (GQA, repetition x7), head_dim 64.
- Pour chaque couche : hidden state reel en entree de couche, `input_layernorm`, puis les vrais
  poids `q_proj`/`k_proj` et la **RoPE reelle** (`apply_rotary_pos_emb` de transformers), K repete
  comme le fait le modele. 2048 tokens de texte reel, **chaque token sert de requete**.
- Sonde Tier-0 int8 reimplementee a l'identique de `top10/j02_xpv4.py` : cles quantifiees int8 par
  ligne avec une echelle par ligne, requete int16, score
  `(K_i8 . q_i32) * q_s * K_sc / sqrt(d)` compare au **vrai argmax FP32** `(K q) / sqrt(d)`.
- **Etape d'elagage non simulee (choix explicite)** : XPv4 ouvre tout token pouvant contenir le max,
  la seule source residuelle d'un ratage est donc **la sonde int8**. L'atlas isole et localise cette
  erreur ; il ne mesure pas l'elagage, qui ne depend d'aucun modele et coute du temps.
- **Ancrage** : sur L0 H0 tokens 0..7, ma reimplementation et le harness independant
  `j02_xpv4.search` donnent la meme reponse sur **8/8** requetes (verifie a la main ; le script
  fait aussi un controle sur le token 0 a chaque run : `same=True`).

## Resultats (mesures) - hits int8 en % des 2048 requetes

| couche | H0 | H1 | H2 | H3 | H4 | H5 | H6 | H7 | H8 | H9 | H10 | H11 | H12 | H13 | moyenne |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 10 | 54 | 8 | 9 | 65 | 60 | 16 | 89 | 2 | 33 | 2 | 51 | 7 | 54 | **32.9** |
| 1 | 98 | 97 | 97 | 91 | 98 | 97 | 99 | 27 | 60 | 88 | 56 | 60 | 24 | 36 | **73.4** |
| 2 | 98 | 96 | 94 | 95 | 89 | 92 | 95 | 76 | 88 | 77 | 70 | 82 | 89 | 74 | **86.9** |
| 3 | 98 | 95 | 99 | 100 | 100 | 97 | 100 | 95 | 98 | 100 | 96 | 98 | 97 | 99 | **98.0** |
| 4 | 99 | 98 | 99 | 98 | 87 | 98 | 99 | 100 | 99 | 100 | 89 | 89 | 98 | 94 | **96.1** |
| 5 | 92 | 98 | 94 | 92 | 99 | 100 | 97 | 100 | 98 | 96 | 100 | 100 | 100 | 100 | **97.6** |
| 6 | 100 | 97 | 100 | 100 | 99 | 98 | 97 | 100 | 100 | 98 | 100 | 100 | 100 | 99 | **99.2** |
| 7 | 98 | 100 | 99 | 100 | 95 | 100 | 100 | 99 | 96 | 98 | 97 | 98 | 96 | 95 | **97.9** |
| 8 | 99 | 35 | 44 | 65 | 55 | 57 | 63 | 100 | 97 | 98 | 99 | 95 | 99 | 97 | **78.9** |
| 9 | 95 | 95 | 100 | 99 | 91 | 94 | 100 | 100 | 89 | 98 | 97 | 96 | 91 | 89 | **95.4** |
| 10 | 100 | 100 | 99 | 94 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | **99.4** |
| 11 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 90 | 88 | 98 | 100 | 89 | 100 | **97.4** |
| 12 | 99 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 98 | 99 | 100 | 99 | 96 | 99 | **99.4** |
| 13 | 99 | 100 | 98 | 98 | 99 | 100 | 99 | 100 | 97 | 96 | 99 | 99 | 91 | 97 | **97.9** |
| 14 | 97 | 96 | 95 | 100 | 89 | 100 | 100 | 100 | 100 | 97 | 98 | 100 | 100 | 100 | **97.9** |
| 15 | 91 | 96 | 100 | 97 | 90 | 89 | 100 | 100 | 100 | 99 | 99 | 100 | 100 | 100 | **97.2** |
| 16 | 95 | 100 | 94 | 68 | 97 | 100 | 90 | 94 | 100 | 88 | 98 | 100 | 97 | 100 | **94.3** |
| 17 | 91 | 100 | 100 | 99 | 100 | 100 | 100 | 100 | 99 | 100 | 99 | 99 | 100 | 98 | **98.9** |
| 18 | 100 | 100 | 100 | 100 | 100 | 100 | 98 | 100 | 100 | 97 | 100 | 99 | 100 | 100 | **99.5** |
| 19 | 99 | 99 | 99 | 98 | 99 | 96 | 99 | 96 | 95 | 98 | 100 | 95 | 95 | 100 | **97.7** |
| 20 | 100 | 100 | 100 | 95 | 100 | 100 | 99 | 100 | 100 | 99 | 99 | 100 | 100 | 97 | **99.2** |
| 21 | 100 | 100 | 99 | 100 | 99 | 100 | 100 | 99 | 100 | 98 | 100 | 100 | 99 | 100 | **99.5** |
| 22 | 97 | 98 | 99 | 99 | 98 | 98 | 100 | 98 | 95 | 100 | 98 | 99 | 100 | 99 | **98.2** |
| 23 | 100 | 99 | 95 | 98 | 97 | 99 | 98 | 99 | 99 | 99 | 99 | 98 | 99 | 98 | **98.3** |

Global : hits moyens **0.9297**, minimum **0.0166** (L0 H8), maximum **1.0000**.
Rang median de la reponse int8 dans l'ordre exact : 1.0 dans la plupart des tetes, 6.0 pour L0 H0.

## Commandes exactes

```powershell
cd C:\Users\Yuri\Documents\papersclean
python experiments\plato\m14_xpv4_atlas.py                              # atlas complet 24 x 14
python experiments\plato\m14_xpv4_atlas.py --layers 0 12 23 --heads 0 13  # sous-ensemble
```

## Lecture

- **L'argmax int8 ne casse pas seulement a la couche 0 : il casse surtout la.** La couche 0 est la
  pire (moyenne 32.9 %, de 2 % a 89 % selon la tete) et les couches 1-2 sont encore degradees
  (73.4 %, 86.9 %). Des la couche 3 on est a 94-99.5 %, et le plancher profond est L8 (78.9 %,
  portee par ses tetes basses H1-H6 qui descendent a 35-65 %). Aucune couche n'est parfaite.
- **Ce n'est pas uniforme par tete :** L0 H8 = 1.7 % contre L0 H7 = 89 % : l'erreur depend de la tete,
  pas seulement de la couche. Une meme couche peut contenir la pire et une bonne tete.
- Le rang median 6.0 a L0 H0 (contre 1.0 ailleurs) dit la meme chose en detail : quand elle rate,
  la sonde int8 choisit souvent un token mal classe, pas le 2e exact.
- Le cout d'un ratage int8 est un argmax faux, pas une valeur fausse : le rapport J02 montre que la
  valeur/logZ restent exacts sous rerank.

## Verdict : MESURE - la table hits par couche est complete (24 couches x 14 tetes)

L'int8 casse **partout ou presque**, avec un maximum net dans les premieres couches (0-2) et un
second creux a la couche 8 ; la couche 0 seule n'explique pas tout. Un probe exact a cout int8
(M-02) doit donc tenir sur toutes ces configurations, pas seulement L0 H0.

## Caveats

- Une seule couche par tete mesuree avec un seul texte, un seul forward ; pas de mediane sur
  plusieurs textes (le hasard entre tokens n'est pas moyenne sur plusieurs corpus).
- L'atlas mesure la **sonde** int8, pas l'elagage : les bornes et pages d'XPv4 ne sont pas
  simulees ici (elles sont validees ailleurs : `j02_xpv4.py` selftest, 0 violation).
- Les cles sont quantifiees par ligne sur chaque tete separement (head_dim 64), comme la sonde
  d'origine ; l'atlas D=128 sur 2 tetes concatenees n'est pas reproduit.
- 1.7 % a L0 H8 est sur 2048 requetes, pas zero : ce n'est pas du bruit de mesure (deterministe).
