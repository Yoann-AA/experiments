# E8 - Le ratio XENO bf16 ~2/3 est-il une propriete du format ou des poids de LLM ?

**Date:** 2026-12-15 · **Script:** `bench/e08_ratio_invariance.py` · **Actions:** run `49524679821` · **Preuve:** `docs/bench/actions/e08_ratio_invariance.txt`
**N-01 (dtypes + vision complet) :** run local Windows 2026-12-15 · **Preuve :** `docs/bench/actions/e08_ratio_invariance_n01.txt`

## Question

Les poids de 3 LLM donnent XENO 0.6651 / 0.6673 / 0.6664 - a moins de 0.4 % de 2/3.
Est-ce une constante du codec bf16, ou une propriete des poids entraines ? Test : memes
regles que e07 (tenseurs >= 4096 elements, payload bf16 uint16, `xeno_py.compress_bf16`,
roundtrip verifie bit-exact), mais sur des sources **non-LLM**.

## Resultats mesures (stdout CI identique au local)

| source | MB | XENO | zstd-19 |
|---|---:|---:|---:|
| poids 3 LLM (rappel, autres runs) | 987.9 / 3457.2 | 0.6651-0.6673 | 0.7714-0.7720 |
| gaussien N(0,1) | 0.52 | 0.6622 | 0.7774 |
| lowrank r=8 + bruit | 0.52 | 0.6670 | 0.7790 |
| bruit fin 1e-3 | 0.52 | 0.6625 | 0.7761 |
| uniforme [-1,1] | 0.52 | 0.6291 | 0.7721 |
| int8-quantifie | 0.52 | 0.6560 | 0.5351 |
| activations resnet18 conv1 / layer1 / layer3 | 6.42 / 1.61 / 0.40 | 0.6856 / 0.6581 / 0.6818 | 0.6957 / 0.5822 / 0.4300 |
| one-hot | 0.52 | 0.5103 | 0.0138 |
| constant | 0.52 | 0.5031 | 0.0001 |
| poids resnet18 conv1 (petit, haute entropie) | 0.02 | **1.2991** | 0.8286 |

Agregat : 11 sources, XENO min 0.5031 max 1.2991 mean 0.6922 ; wall 10.67 s.

## Lecture

- **TRUE (mesure) :** sur toute source dense a haute entropie - gaussien, lowrank, bruit,
  activations vision reelles - XENO tombe dans 0.629-0.686, qui recouvre la plage des
  3 LLM. L'invariance ~2/3 est donc une propriete du **format bf16** (redondance de
  l'exposant partage), pas du modele entraine : n'importe quelle distribution d'exposants
  etalee et stationnaire atterrit au meme endroit.
- **FALSE : « le ratio est ~2/3 partout ».** Les donnees structurees tombent au plancher du
  codec (0.5031 constant, 0.5103 one-hot) et un petit tenseur haute entropie **grossit**
  (1.2991 : l'en-tete par bloc depasse le brut).
- **FALSE : « XENO domine zstd sur tout bf16 ».** Sur one-hot zstd fait 0.0138 contre
  0.5103.

## Limites

11 sources, 0.02-6.4 MB chacune, un seul dtype (bf16), un seul modele vision. Les
activations varient a la 4e decimale entre local et CI (image aleatoire non seedee) ; les
ratios synthetiques et le poids conv1 sont identiques au bit.

## Modele analytique

**Codec lu :** `xeno_cross.h` (xeno-repos/xenocodec/xeno_py), appele par
`xeno_py.compress_bf16` -> `xeno_compress_bf16_best` -> `xeno_v6_enc_blk`.
**Validation :** `bench/n09_ratio_model.py` rejoue les generateurs de e08 (meme flux
`default_rng(0)`), parse les en-tetes de blocs du payload et compare le modele a la
taille reelle bloc par bloc (roundtrip bit-exact verifie).

### Modele de champs (lu dans le code)

Un bf16 = [signe 1][exposant 8][mantisse 7]. Le codec ne code pas les 16 bits ensemble :

| champ | traitement | cout |
|---|---|---|
| signe + mantisse | plan `sm` stocke brut, 16384 octets/bloc (`xeno_v7_enc_blk`) | 8 bits/element |
| exposant | code 4 bits = rang dans une LUT de 15 exposants par tenseur, code 15 = echappement ; flux entropique par bloc (rANS M=2048, 4 voies) | H bits/element |
| exposant hors LUT | `XenoV7Exc` = (idx u16, exp u8) | 3 octets/exception |
| en-tete | 8 (mode+taille) + 70 (v6) ou 28 (v7) + 16 (flush rANS) + 8 (offset) par bloc de 16384 | 102 octets/bloc (v6) |

Chaque bloc choisit le plus petit de {v6 entropique, v7 a 4 bits fixes, brut 32768 o}.
`H` = entropie du code d'exposant, `p` = fraction d'exceptions, `N = nblk*16384`
elements codes, `P = N/n` facteur de padding :

    ratio = P/16 * [8 + H + 24p + 102*8/16384] = P * [0.5 + H/16 + 0.0031 + 1.5p]

pour un bloc v6 (tous les blocs E8 sauf 12 blocs bruts dans act conv1 de la run
locale). `P = 1` quand n est multiple de 16384.

### Derivation gaussienne

Pour X ~ N(0,1), l'exposant bf16 vaut e = 127 + floor(log2|x|), donc

    P(e = k+127) = 2 (Phi(2^(k+1)) - Phi(2^k)),  Phi = CDF gaussienne.

Evaluation numerique (integration, sans echantillonnage) : H16 = 2.5443 bits,
P_exc = 2.58e-4, d'ou

    ratio = (8 + 2.5443 + 24*2.58e-4 + 0.0498)/16 = 0.6625

contre 0.6622 mesure. Le modele exact par bloc (LUT et comptes reels) redonne 0.6622.
Uniforme [-1,1] : P(e) = 2^(e-128), H = 2 bits exactement ; H16 = 1.9999,
P_exc = 3.05e-5 -> 0.6282 predit contre 0.6291 mesure. L'ecart (0.0009) est la
quantification rANS : M=2048 force f >= 1 pour les symboles rares, H quantifie = 2.013
bits, ce qui redonne 0.6291.

### Predit vs mesure

| source | mesure | modele | delta | H bits | P_exc | padding |
|---|---:|---:|---:|---:|---:|---:|
| gaussien N(0,1) | 0.6622 | 0.6622 | 0.0000 | 2.541 | 1.7e-4 | x1 |
| uniforme [-1,1] | 0.6291 | 0.6291 | +0.0001 | 2.014 | 8.8e-5 | x1 |
| lowrank r=8 + bruit | 0.6670 | 0.6669 | -0.0001 | 2.616 | 1.8e-4 | x1 |
| int8-quantifie | 0.6560 | 0.6558 | -0.0001 | 2.444 | 0 | x1 |
| one-hot | 0.5103 | 0.5104 | +0.0001 | 0.116 | 0 | x1 |
| constant 0.5 | 0.5031 | 0.5031 | 0.0000 | 0 | 0 | x1 |
| bruit fin 1e-3 | 0.6625 | 0.6625 | 0.0000 | 2.545 | 2.0e-4 | x1 |
| resnet18 act conv1 (†) | 0.6858 | 0.6857 | -0.0001 | 2.173 | 1.75e-2 | x1 |
| resnet18 act layer1 (†) | 0.6577 | 0.6576 | -0.0001 | 2.468 | 1.2e-4 | x1 |
| resnet18 act layer3 (†) | 0.6820 | 0.6815 | -0.0004 | 2.220 | 2.4e-4 | x1.061 |
| resnet18 w conv1 | 1.2991 | 1.2980 | -0.0011 | 2.894 | 4.1e-2 | x1.741 |

(†) image aleatoire non seedee : la mesure locale et le modele sont sur la meme image
(E8 CI : 0.6856 / 0.6581 / 0.6818). H et P_exc comptes sur les elements codes, padding
inclus ; act conv1 = 184 blocs v6 + 12 blocs bruts (arbitrage min()).

### Lecture

- **TRUE (derive) :** `ratio = P * (0.5 + H/16 + 0.0031 + 1.5p)`, verifie sur les
  11 sources E8 avec |delta| <= 0.0011 (le pire cas est un tenseur d'un seul bloc).
- **TRUE :** le plancher 0.5031 est le meme modele avec H=0, p=0, P=1 :
  (8 + 0.0498)/16 = 0.50311. Rien d'autre que le plan `sm` de 8 bits + l'en-tete.
- **TRUE :** le 1.2991 est le meme modele multiplie par le padding :
  P = 16384/9408 = 1.7415 (16384 elements codes pour 9408 valeurs reelles) ;
  (8 + 2.894 + 0.981 + 0.0498)/16 * 1.7415 ~ 1.298.
- **TRUE :** « ~2/3 » <=> H ~ 2.62 bits. Gaussien 2.54 -> 0.662 ; lowrank 2.62 ->
  0.667 ; uniforme 2.01 -> 0.629. Les 3 LLM (0.6651-0.6673) impliquent H = 2.59-2.63,
  la meme plage que lowrank.
- **TRUE :** pour un tenseur multiple de 16384 sans exception, le format borne le
  ratio : min(v6, v7) <= 0.7513 (v7 = 24612 o + 8 offset par bloc) ; avec exceptions
  le mode brut plafonne a 1.0.
- **FALSE :** « le ratio ~2/3 est une constante du format ». Le format fixe le
  plancher 0.5 et le plafond ~0.751 ; la valeur 0.66 est l'entropie du code
  d'exposant de la source (0 a 4 bits). Une distribution d'exposants uniforme sur
  16 codes donnerait 0.751, pas 0.66.
- **FALSE :** « XENO domine zstd sur tout bf16 » (inchange : one-hot 0.5103 contre
  0.0138).

### Ce qui reste inexplique

- Le residu rANS : 0.0001 sur les gros tenseurs, 0.0011 sur conv1.weight (19 octets
  sur 24436) - arrondi du rANS et normalisation M=2048, pas un terme manquant.
- L'adaptation par bloc : H mesure par bloc est legerement inferieur a H global
  (le modele analytique donne 0.6625, le modele exact par bloc 0.6622).
- La LUT est echantillonnee sur les 262144 premiers elements **padding inclus** :
  pour conv1.weight les 6976 zeros de padding font entrer l'exposant 0 dans la LUT.
  Le modele le reproduit, mais c'est un detail d'implementation du codec.
- Un dtype (bf16), un modele vision, 0.02-6.4 MB par source : inchange.

## N-01 - extension : fp16 natif, fp32->bf16 explicite, tous les poids resnet18

Le script garde les 11 sources ci-dessus et ajoute, pour les memes tableaux :

- **bf16 <- f32** : l'arrondi direct f32 -> bf16 deja utilise (`f32_to_bf16`), rendu
  explicite dans la colonne dtype ;
- **fp16 brut** : le meme tableau converti en float16, ses bits passes tels quels au codec
  uint16 (`compress_bf16`), roundtrip bit-exact exige - protocole (a) de
  `M50-opt125m.md`, hors du format de conception ;
- **fp16 -> bf16** : ce payload fp16 arrondi en bf16 (fp16 -> f32 -> bf16, 3 bits de
  mantisse perdus), le format natif du codec - protocole (b) de `M50-opt125m.md` ;
- **resnet18 w ALL** : les 21 tenseurs de poids >= 4096 elements agreges en
  somme compresse / somme brut, au lieu du seul conv1.

Chaque cellule = XENO / zstd-19 (plus petit = mieux). Stdout complet :
`docs/bench/actions/e08_ratio_invariance_n01.txt`.

| source | bf16 <- f32 | fp16 brut | fp16 -> bf16 |
|---|---:|---:|---:|
| gaussien N(0,1) | 0.6622 / 0.7774 | 1.0005 / 0.9196 | 0.6622 / 0.7686 |
| uniforme [-1,1] | 0.6291 / 0.7721 | 1.0005 / 0.8980 | 0.6292 / 0.7498 |
| lowrank r=8 + bruit | 0.6670 / 0.7790 | 1.0005 / 0.9235 | 0.6670 / 0.7828 |
| int8-quantifie | 0.6560 / 0.5351 | 1.0005 / 0.5377 | 0.6560 / 0.5351 |
| one-hot | 0.5103 / 0.0138 | 0.5103 / 0.0134 | 0.5103 / 0.0138 |
| constant | 0.5031 / 0.0001 | 0.5031 / 0.0001 | 0.5031 / 0.0001 |
| bruit fin 1e-3 | 0.6625 / 0.7761 | 1.0005 / 0.9179 | 0.6624 / 0.7705 |
| resnet18 act conv1 | 0.6858 / 0.6913 | 0.9643 / 0.8106 | 0.6849 / 0.6637 |
| resnet18 w conv1.weight | 1.2991 / 0.8286 | - | - |
| resnet18 w ALL (21 tenseurs, 23.36 MB) | 0.6725 / 0.7660 | - | - |

Agregats stdout :

```
xeno ratio over 28 sources: min 0.5031 max 1.2991 mean 0.7230
  bf16<-f32  n=12 min 0.5031 max 1.2991 mean 0.6906
  fp16 raw   n= 8 min 0.5031 max 1.0005 mean 0.8725
  fp16->bf16 n= 8 min 0.5031 max 0.6849 mean 0.6219
wall 276.13 s
```

## Lecture N-01

- **TRUE (mesure) - le ~2/3 est une propriete du payload bf16, pas du dtype source :**
  sur les 8 sources communes, fp16 -> bf16 redonne le ratio de f32 -> bf16 a 0.0009 pres
  (gaussien 0.6622 = 0.6622, lowrank 0.6670 = 0.6670, int8 0.6560 = 0.6560, one-hot et
  constant identiques, uniforme 0.6292 vs 0.6291, bruit fin 0.6624 vs 0.6625, activation
  conv1 0.6849 vs 0.6858). Sur les sources denses a haute entropie, bf16 <- f32 donne
  0.6291-0.6858 et fp16 -> bf16 0.6292-0.6849 : la plage LLM 0.6651-0.6673 y est.
- **TRUE - l'inflation 1.2991 n'est pas une propriete des poids vision :** les 21
  tenseurs resnet18 agreges (23.36 MB) donnent XENO 0.6725 vs zstd 0.7660, a ~0.005 de
  la plage LLM. Le 1.2991 de conv1 seul (0.02 MB) est l'en-tete par bloc qui depasse le
  brut sur un petit tenseur, pas un echec du codec sur les poids resnet18.
- **FALSE - « XENO compresse le fp16 » :** en fp16 brut, XENO reste a 1.0005 sur les 5
  sources synthetiques denses (0.9643 sur l'activation conv1), alors que zstd compresse
  ce meme payload (0.5377-0.9235 selon la source, 0.8106 sur conv1) : XENO ne compresse
  pas. Meme constat que M50-opt125m (a) (XENO 1.0007, zstd 0.9189). Seules les sources
  structurees tombent au plancher du codec (0.5103 one-hot, 0.5031 constant), et zstd
  les ecrase (0.0138, 0.0001).
- **FALSE - « le ~2/3 est partout » :** le plancher 0.5031 et l'inflation 1.2991 restent
  visibles. La moyenne toutes dtypes confondus (0.7230) n'est pas une constante : elle
  melange bf16 <- f32 (0.6906), fp16 -> bf16 (0.6219) et fp16 brut (0.8725), sur des
  ensembles de sources differents.

**Le ~0.66 tient-il par dtype ?** Pour un payload bf16 dense, oui : 20 sources bf16 (12
f32->bf16 + 8 fp16->bf16), plage 0.629-0.686, la plage LLM incluse (le plancher
structure 0.5031-0.5103 reste a part). Pour le fp16 brut, non : dense 0.964-1.0005
(aucune compression), structure au plancher.

## Limites (N-01)

- fp16 brut est hors du format de conception : ce test mesure seulement que le codec
  bf16 ne compresse pas du fp16.
- La conversion fp16 -> bf16 passe par f32 (double arrondi) : elle peut differer d'une
  conversion directe dans de rares cas.
- Un seul modele vision, une seule image aleatoire non seedee : les lignes d'activation
  varient a la 3e-4e decimale entre runs (conv1 fp16 brut 0.9651 / 0.9644 / 0.9643 sur
  trois runs locaux) ; les lignes synthetiques, les poids et les agregats sont
  identiques au bit.
- Run local Windows (wall 276.13 s, zstd-19 domine), pas la CI ; seuil de 4096 elements
  conserve (tenseurs plus petits exclus).
