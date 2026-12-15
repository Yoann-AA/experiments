# XENO vs ZipNN sur LFM3-1.7B - la généralité du codec sur un 3e modèle (#16 / M-23)

**Date:** 2026-12-15 · **Issues:** #16 · **Item:** M-23 (substitution documentée) · **Actions:** runs `49507948277` (compress), `49514683767` (zipnn)

## Substitution documentée

M-23 visait Llama-3 (8B). L'accès aux fichiers HF de Llama-3.2-1B est refusé au compte
`ichibanm` tant que la licence Meta n'est pas acceptée, et 8B ne tient pas sur ce laptop.
Substitut : **LiquidAI/LFM3-1.7B** (public, bf16, 3.4 GB) - un 3e modèle réel de taille
intermédiaire après Qwen2.5-0.5B et opt-125m. Le test Llama-3 reste possible plus tard sur
un checkpoint autorisé, sans changer le protocole.

## Protocole

Même checkpoint, même sélection de tenseurs (>= 4096 éléments, bf16) :
- XENO / zstd-19 / lzma-9 : `compress.yml` (e07, codec XENO cloné de `bahira/xenocodec`), roundtrip vérifié.
- ZipNN : `zipnn.yml` (i04) avec le wheel officiel **zipnn 0.1.1** (`--only-binary`), config
  `method=zstd, bg_partitions=4, delta=None` - la seule API du wheel bit-exact vérifié
  (`G1-zipnn-roundtrip.md`). La config 0.5.4 `AUTO` d'I-04 n'existe pas dans ce wheel.

## Résultats mesurés (stdout des runs Actions)

| codec | compressé (MB) | ratio | vitesse |
|---|---|---|---|
| **XENO** | **2299.2** | **0.6651** | 566.7 MB/s |
| lzma-9 | 2435.0 | 0.7043 | 1.5 MB/s |
| ZipNN 0.1.1 | 2463.1 | 0.7125 | 274.2 MB/s |
| zstd-19 | 2668.8 | 0.7720 | 2.4 MB/s |

Raw 3457.2 MB (167-169 tenseurs). XENO roundtrip : bit-exact sur chaque tenseur.

## Lecture

- **TRUE (mesuré) :** XENO compresse le mieux des quatre sur ce modèle (0.6651), devant
  lzma (0.7043), ZipNN (0.7125) et zstd-19 (0.7720), et ~2x plus vite que ZipNN.
- **TRUE (mesuré) :** le ratio XENO est stable sur les trois modèles testés - 0.6664
  (Qwen2.5-0.5B), 0.6673 (opt-125m bf16), 0.6651 (LFM3-1.7B) - la généralité du codec se
  lit dans cet écart < 0.4 %.
- **Caveat :** le ratio ZipNN dépend de la version/config (0.6661 en 0.5.4 avec delta à
  I-04, 0.7099 en zstd+bg4 sur Qwen2.5-0.5B mesuré aujourd'hui) ; seul le chiffre LFM3
  ci-dessus est comparable au run XENO du même checkpoint.

Risque résiduel : un seul checkpoint par modèle, tenseurs bf16 seulement ; ZipNN 0.1.1 ne
fournit pas le mode delta de la version source.
