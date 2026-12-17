# Paper 1 Addendum — Information Budget & Data-Processing Inequality (DPI)

> Ready-to-merge theoretical subsection for `docs/PAPER1-DRAFT.md` (Section 2.6 / Theory).

## 2.6 Inference Information Budget and the Data-Processing Inequality

Following the link-budget formulation of information transfer (Shannon, 1948; Cohen, 2026), we decompose the effective representation capacity $A$ preserved across an LLM inference pipeline into multiplicative retention factors bounded in $[0, 1]$:

$$\text{Ceil} = I \cdot \alpha_{\text{quant}} \cdot \alpha_{\text{prune}} \cdot \alpha_{\text{hw}}, \qquad A = \text{Ceil} \cdot \eta_{\text{kernel}}$$

where:
- $I$ is the reference information encoded in the original BF16 checkpoint weights;
- $\alpha_{\text{quant}}$ is the retention factor across weight storage and arithmetic dequantization;
- $\alpha_{\text{prune}}$ is the retention factor of downstream sparse/hierarchical routing (e.g., XPv4);
- $\alpha_{\text{hw}}$ captures hardware-level numerical truncation or bandwidth ceilings;
- $\eta_{\text{kernel}}$ is the execution efficiency of the runtime kernel.

By the **Data-Processing Inequality** (Cover & Thomas, 2006), any lossy quantization stage with $\alpha_{\text{quant}} < 1$ permanently lowers the theoretical ceiling $\text{Ceil}$: no downstream attention mechanism, sampling strategy, or post-hoc calibration can recover bits destroyed before matrix multiplication.

XENO isolates this boundary directly:
1. **Bit-exact storage & bucket-factored arithmetic** guarantee $\alpha_{\text{quant}} = 1$ (zero bit flips on `.safetensors` roundtrip, verified `1T == 8T` associativity, and certified in $\mathbb{F}_{2^{61}-1}$ via Freivalds).
2. **Diagnostic separation (H1-H4):** Because $\alpha_{\text{quant}} = 1$ is mathematically locked, any measured throughput or accuracy gap can be cleanly attributed to hardware memory/L3 ceilings (H1), pruning bounds (H3), or kernel efficiency $\eta_{\text{kernel}}$ (H4) rather than confounded with quantization drift.
