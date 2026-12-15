"""Cross-check the original paper specs (Desktop/PROMPTS) against what was delivered.

For each spec file: the science script, the docs report and the feed entry id.
Checks existence on disk and in docs/feed.json. Output: a markdown table.
"""
import glob
import json
import os
import re

PROMPTS = r"C:\Users\Yuri\Desktop\PROMPTS"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# spec filename -> (script in science/ or "" , report(s) under docs/, feed id(s))
MAP = {
    "XPv4.md": ("j03_xpv4_factorized.py", ["I-09-xpv4-real-data.md", "J02-root-cause.md", "J02-int4-vs-int8.md"], ["I-09", "J-02-root", "J-02-int4"]),
    "Exact Bound-Pruned Transfer-Tensor Contraction over .md": ("j07_tt_contraction.py", ["J-batch4-tt-cp-marginal.md"], ["J-07"]),
    "Arbitrary-Subset Marginalization over 1M.md": ("j08_subset_marginalization.py", ["J-batch4-tt-cp-marginal.md"], ["J-08"]),
    "Sub-11 ms Exact Retrieval and Histogram Softmax over 1.074 Billion Residual-Quantized Vectors in 1 GiB RAM.md": ("j10_histogram_softmax.py", ["J-batch12-goal-ideas.md"], ["J-10"]),
    "Greedy Rank-1 Dictionary Pursuit for 3D Tensor CP Factorization over 1M Pre-Indexed Atoms.md": ("j11_cp_tensor.py", ["J-batch4-tt-cp-marginal.md", "J11-scaleup.md"], ["J-11"]),
    "Repulsive Partition-Function Ascent (.md": ("j14_repulsive_ascent.py", ["J-batch-blind-krr-repulsive.md", "J14-scaleup.md"], ["J-14"]),
    "XENO-BLIND-ISOMETRY.md": ("j15_blind_isometry.py", ["J-batch-blind-krr-repulsive.md"], ["J-15"]),
    "RADIANCE.md": ("j16_radiance.py", ["J-batch12-goal-ideas.md", "M33-j16-scale.md"], ["J-16"]),
    "Compact Random-Fourier Neural Networks v.md": ("j17_rff_omp.py", ["J-batch2-rff-synapse.md", "J17-scaleup.md"], ["J-17"]),
    "Zero-Epoch Local Kernel Ridge Regression.md": ("j18_local_krr.py", ["J-batch10-partial-completion.md", "M35-j18-scaleup.md"], ["J-18", "M-35"]),
    "Program-Synth.md": ("j20_program_synth.py", ["J-batch6-fmm-synth.md", "M37-j20-grammar.md"], ["J-20", "M-37"]),
    "XENO-CAUSAL-RUNG3ANMORE.md": ("j21_causal_rung3.py", ["J-batch6-fmm-synth.md", "M38-j21-rung4.md"], ["J-21", "M-38"]),
    "XENO-DP-ORACLE.md": ("j22_dp_oracle.py", ["J-batch5-dp-kessler.md", "J22-scaleup.md"], ["J-22"]),
    "XENO-KESSLER-ORBIT.md": ("j23_kessler_orbit.py", ["J-batch5-dp-kessler.md", "M40-j23-orbits.md"], ["J-23", "M-40"]),
    "XENO-3BODY-CHAOS.md": ("j24_3body_chaos.py", ["J-batch5-dp-kessler.md"], ["J-24"]),
    "XENO-HESTON-COV.md": ("r3_heston.py", ["J-batch9-xpv4-heston.md", "R3-heston.md", "M20-heston-bias.md"], ["J-25", "R-3", "M-20"]),
    "XENO-METABOLIC-FBA.md": ("j26_metabolic_fba.py", ["J-26-result.md"], ["J-26"]),
    "CRISPR.md": ("j27_crispr.py", ["J-27-result.md", "J27-real-guides.md"], ["J-27", "J-27-real"]),
    "XENO-ACOUSTIC-SURGERY.md": ("j28_acoustic_surgery.py", ["J-batch12-goal-ideas.md", "J28-hetero.md"], ["J-28"]),
    "Sub-Millisecond Bayesian Hypocenter Inve.md": ("j29_hypocenter.py", ["J-batch12-goal-ideas.md", "J29-real-stations.md"], ["J-29"]),
    "Zero-MCMC Exoplanet Transmission Retriev.md": ("j30_exoplanet_retrieval.py", ["J-30-result.md", "M22-exoplanet-2nd.md"], ["J-30", "M-22"]),
    "Data-Driven Subgrid-Scale LES Turbulence.md": ("j31_les_turbulence.py", ["J-31-result.md", "M21-les-subgrids.md"], ["J-31", "M-21"]),
    "Anchor-Conditioned 3D Protein Loop Inpai.md": ("j32_protein_loop.py", ["J-32-result.md", "J32-real-pdb.md"], ["J-32", "J-32-pdb"]),
    "Exact 40-Qubit Bounded-Cut Spin-Glass Ground States and Partition Functions.md": ("j33_spinglass.py", ["J-batch11-retrieval-spinglass.md", "J33-scaleup.md"], ["J-33"]),
    "Spectral Heat-Kernel Forensics for Detec.md": ("j34_spectral_forensics.py", ["J-batch12-goal-ideas.md", "J34-real-graphs.md"], ["J-34"]),
    "XENO-KNOT-B3.md": ("j35_knot_b3.py", ["J-batch3-bounds-shannon.md", "J35-scaleup.md"], ["J-35"]),
    "XENO-HEAR-THE-DRUM.md": ("j36_hear_the_drum.py", ["J-36-result.md", "M46-j36-gauges.md"], ["J-36", "M-46"]),
    "# Invariants Numériques, Réduction Drast.txt": ("j37_numerical_invariants.py", ["J-batch7-spear-invariants.md", "J-T4-gpu-results.md"], ["J-37"]),
    "XENO-SYNAPSE-LORA.md": ("j39_synapse_lora.py", ["J-batch8-synapse-lora.md", "M47-j39-ranks.md"], ["J-39", "M-47"]),
    "Exact Continuous-Query Retrieval over 100M.md": ("j09_bitbucket.py", ["J-batch11-retrieval-spinglass.md"], ["J-09"]),
    "Exact Bound-Pruned Transfer-Tensor Contraction over .md ": ("j07_tt_contraction.py", [], []),
    "XENO-FMM-64D.md": ("j06_fmm_64d.py", ["J-batch6-fmm-synth.md"], ["J-06"]),
    "XENO-SHANNON-RD.md": ("j05_shannon_rd.py", ["J-batch3-bounds-shannon.md", "J05-scaleup.md"], ["J-05", "J-05-scaleup"]),
    "XENO-RICCI-DIMENSION.md": ("r1_lid.py", ["J-batch10-partial-completion.md", "R1-lid.md", "M19-lid-2models.md"], ["J-13", "R-1", "M-19"]),
    "XENO-SCHRÖDINGER-FLOW.md": ("r4_flow_matching.py", ["J-batch10-partial-completion.md", "R4-flow-matching.md"], ["J-12", "R-4"]),
    "XENO-MPPI.md": ("r2_mppi_cartpole.py", ["J-batch10-partial-completion.md", "R2-mppi.md", "M36-mppi-12seeds.md"], ["J-19", "R-2"]),
    "XENOTRUEPAPER.md": ("", ["I-02-safetensors-result.md", "I-03-e0-edge-cases.md", "I-04-zipnn-result.md", "I-06-l3-vs-dram-result.md", "G1-zipnn-roundtrip.md", "G2-G4-fair-thread-stats.md", "E8-ratio-invariance.md"], ["I-02", "I-03", "I-04", "I-06", "G1", "G2-G4", "E8"]),
    "BASEFORRESEARCHPROMPT.md": ("", [], []),
    "MIRACULUS.txt": ("", [], []),
    "BEYONDSOTA.txt": ("", [], []),
    "bah vazy fais des folies stp impress me;.txt": ("", [], []),
}


def main():
    feed = json.load(open(os.path.join(REPO, "docs", "feed.json"), encoding="utf-8"))
    ids = {e["id"] for e in feed["experiments"]}
    rows = []
    for spec, (script, reports, fids) in MAP.items():
        sp = os.path.exists(os.path.join(PROMPTS, spec))
        sc = os.path.exists(os.path.join(REPO, "science", script)) if script else None
        rp = [os.path.exists(os.path.join(REPO, "docs", r)) for r in reports]
        fe = [i in ids for i in fids]
        rows.append((spec, sp, script or "-", sc, len(reports), sum(rp), fids, sum(fe), len(fids)))
    print("| spec | spec? | script | script? | rapports trouves | feed ids trouves |")
    print("|---|---|---|---|---|---|")
    bad = 0
    for spec, sp, script, sc, nr, nro, fids, nfe, nf in rows:
        ok = sp and (sc is not False) and nro == nr and nfe == nf
        if not ok:
            bad += 1
        print(f"| {spec[:60]} | {'ok' if sp else 'MANQUANT'} | {script} | {'-' if sc is None else ('ok' if sc else 'MANQUANT')} | {nro}/{nr} | {nfe}/{nf} {' '.join(fids)} |")
    print(f"\n{bad} spec(s) incomplete(s) sur {len(rows)}")


if __name__ == "__main__":
    main()
