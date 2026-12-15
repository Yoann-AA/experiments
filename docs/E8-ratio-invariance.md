# E8 - Le ratio XENO bf16 ~2/3 est-il une propriete du format ou des poids de LLM ?

**Date:** 2026-12-15 · **Script:** `bench/e08_ratio_invariance.py` · **Actions:** run `49524679821` · **Preuve:** `docs/bench/actions/e08_ratio_invariance.txt`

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
