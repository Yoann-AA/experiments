# Monographe XENO-PHOTON (v8.0/v9.0) vs ce repo - ce qu'on a, ce qu'on n'a pas

**Date:** 2026-12-15 · Verifie contre `docs/feed.json` (88 experiences) et les rapports cites.

## A - Mesure dans ce repo (echelle reduite, CPU)

| claim du monographe | ou | ecart |
|---|---|---|
| Bornes duales XPv4 (UB_box + UB_ball, conjonction, surete int32) | J-04, J-03, M-08 | exact sur donnees synthetiques ; pruning plus lent que la brute (N-05) |
| Verre de spin exact (Emin) jusqu'a 28 qubits | J-33, J33-scaleup | 40 qubits du paper non tenables ici ; 30q en cours (J-52) |
| lnZ a beta fixe par force brute | J-33 | oui, un seul beta ; DOS complet = J-52 |
| Dinkelbach exact (linearisation de ratio) | J-28 acoustique, J-26 FBA, J-27 CRISPR | echelle reduite, 0 faux negatif |
| Plato's Key multi-familles + adjoint | P1-P7, J-51, M-06, plato/c | cos 0.85 inter-familles, 0.99999 sur hidden states reels |
| Biais int8 / malediction du vainqueur | M-02 | analyse + shortlist exacte ; pas plus rapide |
| Heston, MPPI, flow, LID, invariants num. | J-25, J-19, J-12, J-13, J-37 | toys reduits |
| Jauge audio (canonique / O(2)) | J-36, M-46 | jauge incomplete documentee |
| Nombres T4 (GPU) | J-T4-gpu-results.md | colles depuis des runs Colab, non reproductibles en CI |

## B - PAS dans ce repo (aucune mesure)

- **CUDA Turing `__dp4a` 15-bit** (`libxpv4.so`) : ici c'est du C AVX2 uniquement.
- **XPv4 1M vecteurs, 0.908 ms, 4.4x cuBLAS** sur T4.
- **LoopLM / LAST / Mesa-optimization**, dedup KV-cache (146.75 MiB), GC in-context 429.6x,
  self-healing attractor.
- **Demo telepathie** sur KV de 1M tokens (Qwen2.5-1.5B -> SmolLM2-1.7B), 0 rebuild.
- **Pipelines multimodaux** : Kokoro-82M TTS, whisper-small, siglip2, manifold vocal 1M personas.
- **v8.0** : QUBO-40Q, Feynman, Diffusion Cv(beta), Hyperbolique H63, Wasserstein, GWT-Swarm.
- **v9.0** (sauf SHARP-P, en cours) : Koopman Lorenz-96, twin selectivity, holographic crypt,
  dream logic (A - B).

## C - Verdict

Le repo couvre la **mathematique de coeur** du monographe (bornes XPv4, verre de spin exact,
Dinkelbach, Plato adjoint) a echelle reduite sur CPU, avec ses negatifs honnetes. Il ne couvre
pas la **pile GPU/LLM/multimodale** ni la plupart des moteurs v9.0. Une spec pleine echelle
n'est pas une mesure - voir docs/CONSOLIDATION-39-PAPERS.md couche 2.
