This section details MELD, our frozen-backbone pipeline for drift-robust malware detection. Figure [1](#fig:method_overview){reference-type="ref" reference="fig:method_overview"} summarises the workflow: sandbox evidence is textualised, encoded by Qwen3-0.6B at every layer, scored under drift, and routed to a calibrated linear head.

![MELD workflow overview](pdfs/meld_architecture_v2.pdf){#fig:method_overview width="\\textwidth"}

## Pipeline Overview

1. **Behavioral log textualization.** Normalize CAPE outputs into a hierarchical Markdown report that preserves causal evidence while fitting the LLM context budget.
2. **Hierarchical feature extraction.** Run a frozen Qwen3-0.6B encoder to obtain mean-pooled embeddings for each transformer layer, using sliding windows with caching for long documents.
3. **Adaptive layer selection.** Score layers under temporal and family drift, retaining the representation that maximizes worst-case TPR while penalizing threshold displacement.
4. **Calibrated linear probing.** Train an L2-regularised logistic head on the chosen layer, calibrate the decision threshold at 1% FPR, and monitor score distributions for drift.

The modular layout lets us cache textual reports and layer embeddings so that subsequent experiments only retrain lightweight heads or rescore layers.

## Behavioral Log Textualization

Dynamic malware analysis emits heterogeneous signals—process trees $P$, API traces $A$, file/registry operations $F$, network connections $N$, and sandbox annotations $M$. The textualization operator

$$
T(B)=\text{Header}(B)\oplus T_P(P)\oplus T_A(A)\oplus T_F(F)\oplus T_N(N)\oplus T_M(M)
$$

maps the CAPE report $B=\{P,A,F,N,M\}$ to a Markdown narrative, where $\oplus$ concatenates sections with explicit dividers. We implement $T(\cdot)$ via Algorithm [2](#alg:textualization1){reference-type="ref" reference="alg:textualization1"}:

:::: algorithm
::: algorithmic
CAPE JSON report $R$ Structured Markdown document $D$ Initialize knowledge bases (21 critical APIs, 80+ sensitive patterns) $D \leftarrow \emptyset$ // Extract and append each component $D \leftarrow D \oplus \text{ExtractMetadata}(R.\text{target})$ $D \leftarrow D \oplus \text{BuildProcessTree}(R.\text{behavior.processes})$ $D \leftarrow D \oplus \text{ExtractFileRegistry}(R.\text{behavior}[0:3][0:200])$ $D \leftarrow D \oplus \text{ClassifySensitiveOps}(\text{FileOps} \cup \text{RegOps})$ $D \leftarrow D \oplus \text{FilterNetwork}(R.\text{network}, \text{SandboxIPs})$ $D \leftarrow D \oplus \text{AnalyzeCriticalAPIs}(R.\text{behavior}, \text{APIs})$ **return** $D$ Mark op as (pattern.category, pattern.mitre) **return** marked operations **return** $\{\text{conn} \in \text{network\_data} \mid \text{conn.dst} \notin \text{sandbox\_ranges}\}$
:::
::::

Key design choices:

- **Modal-aware formatting.** Process hierarchies are reconstructed from indentation and timestamps; API traces are segmented into 100 ms windows; network flows exclude sandbox-internal ranges so only outbound activity remains.
- **Evidence triage.** We retain the first 200 API calls per process and the top-$k$ file/registry events, demote low-entropy calls (e.g., `NtQuerySystemInformation`) to footnotes, and highlight rare behaviours. Resulting documents average 3.6 k tokens and fit the 8 K context window after sliding aggregation.
- **Threat knowledge injection.** A curated catalogue of 21 critical APIs and 84 sensitive patterns[@dicoi2022practical] attaches ATT&CK tactics/techniques, while sensitive identifiers are normalised into templates to avoid environment leakage.

Appendix A contains the Markdown template, rendered example, and pattern catalogue.

## Hierarchical Feature Extraction

We encode each textual report with the frozen Qwen3-0.6B encoder (28 transformer blocks, hidden size $H=896$). The forward pass yields token-level representations $f_i(t)\in\mathbb{R}^H$ per layer $i$. Mean pooling produces a fixed-size embedding for each depth:

$$
\label{eq:pooling-md}
h_i = \frac{1}{|D|}\sum_{t=1}^{|D|} f_i(t).
$$

If a document exceeds the context budget, we split it into windows $W=\{w_1,\dots,w_k\}$ of 1 024 tokens with stride 256 and average the pooled features

$$
\label{eq:window-md}
h_i = \frac{1}{k}\sum_{j=1}^k \bar{f}_i(w_j), \qquad \bar{f}_i(w_j)=\frac{1}{|w_j|}\sum_{t\in w_j} f_i(t).
$$

All window embeddings are cached, enabling later experiments to re-score layers without re-running the transformer. Mixed-precision inference and batches of eight reports fit comfortably on a 24 GB GPU.

## Adaptive Layer Selection

For each layer $i$ we train a logistic probe $S^{(i)}(x)$ on $D_{\text{train}}$ and evaluate it on temporal and family-based validation splits. Thresholds $\tau_{\text{id}}^{(i)}$ and $\tau_{\text{ood}}^{(i)}$ are calibrated at FPR $\alpha=1\%$, and the corresponding true-positive rates are measured. To compare layers we normalise thresholds by the score distribution,

$$
z_{\circ}^{(i)} = \frac{\tau_{\circ}^{(i)}-\mu_{\circ}^{(i)}}{\sigma_{\circ}^{(i)}+\varepsilon},\qquad \circ\in\{\text{id},\text{ood}\},
$$

and compute the robustness score

$$
\label{eq:score-md}
s^{(i)} = \min\{ \text{TPR}_{\text{id}}^{(i)}, \text{TPR}_{\text{ood}}^{(i)} \} - \lambda |z_{\text{id}}^{(i)} - z_{\text{ood}}^{(i)}|,
$$

with $\lambda=0.1$. The first term protects worst-case detection power while the penalty discourages large threshold shifts. We sweep $\lambda\in\{0,0.05,0.1,0.2,0.5\}$ and keep $0.1$ unless stated otherwise. Algorithm [3](#alg:layer_selection){reference-type="ref" reference="alg:layer_selection"} outlines the procedure.

:::: algorithm
::: algorithmic
$D_{\text{train}}$, $D_{\text{val}}$, target FPR $\alpha = 0.01$, penalty $\lambda = 0.1$ Optimal layer index $i^*$ Extract features $\{h_i^{(j)}\}$ for all samples $j$ and layers $i$ Partition $D_{\text{val}}$ into $D_{\text{val}}^{\text{id}}$ and $D_{\text{val}}^{\text{ood}}$ based on drift protocol **for** $i = 1$ **to** $L$ **do** Train classifier: $w_i = \text{LogisticRegression.fit}(X_{\text{train}}^{(i)}, y_{\text{train}})$ // Evaluate on ID validation $\text{scores}_{\text{id}} \leftarrow w_i.\texttt{decision\_function}(X_{\text{val}}^{\text{id}(i)})$ $\tau_{\text{id}}^{(i)} \leftarrow \text{FindThreshold}(\text{scores}_{\text{id}}, y_{\text{val}}^{\text{id}}, \text{target\_fpr}=\alpha)$ $\text{TPR}_{\text{id}}^{(i)} \leftarrow \text{ComputeTPR}(\text{scores}_{\text{id}}, y_{\text{val}}^{\text{id}}, \tau_{\text{id}}^{(i)})$ // Evaluate on OOD validation $\text{scores}_{\text{ood}} \leftarrow w_i.\texttt{decision\_function}(X_{\text{val}}^{\text{ood}(i)})$ $\tau_{\text{ood}}^{(i)} \leftarrow \text{FindThreshold}(\text{scores}_{\text{ood}}, y_{\text{val}}^{\text{ood}}, \text{target\_fpr}=\alpha)$ $\text{TPR}_{\text{ood}}^{(i)} \leftarrow \text{ComputeTPR}(\text{scores}_{\text{ood}}, y_{\text{val}}^{\text{ood}}, \tau_{\text{ood}}^{(i)})$ // Compute z-normalized threshold positions $\mu_{\text{id}}^{(i)} \leftarrow \operatorname{mean}(\text{scores}_{\text{id}})$, $\sigma_{\text{id}}^{(i)} \leftarrow \operatorname{std}(\text{scores}_{\text{id}})$ $\mu_{\text{ood}}^{(i)} \leftarrow \operatorname{mean}(\text{scores}_{\text{ood}})$, $\sigma_{\text{ood}}^{(i)} \leftarrow \operatorname{std}(\text{scores}_{\text{ood}})$ $z_{\text{id}}^{(i)} \leftarrow \dfrac{\tau_{\text{id}}^{(i)}-\mu_{\text{id}}^{(i)}}{\sigma_{\text{id}}^{(i)}+\varepsilon}$, $z_{\text{ood}}^{(i)} \leftarrow \dfrac{\tau_{\text{ood}}^{(i)}-\mu_{\text{ood}}^{(i)}}{\sigma_{\text{ood}}^{(i)}+\varepsilon}$ $s(i) \leftarrow \min\{\text{TPR}_{\text{id}}^{(i)}, \text{TPR}_{\text{ood}}^{(i)}\} - \lambda | z_{\text{id}}^{(i)} - z_{\text{ood}}^{(i)} |$ **end for** **return** $i^* = \arg\max_i s(i)$
:::
::::

## Calibrated Linear Probing

With $i^*$ fixed, we train an L2-regularised logistic head

$$
w^* = \arg\min_w \sum_{j=1}^{N} \text{CrossEntropy}\big(y_j, \sigma(w^\top h_{i^*}^{(j)})\big) + \gamma\|w\|_2^2,
$$

where $\gamma\in[0.01,1]$ is chosen via five-fold cross-validation. Logistic probes offer interpretable weights and naturally calibrated probabilities[@zhao2021calibrate; @zhang2024thinking; @mielke2023human].

The deployment threshold is calibrated on a held-out validation split

$$
\tau^* = \inf\{\tau : \text{FPR}_{\text{val}}(\tau) \leq 0.01\},
$$

with 1 000 bootstrap resamples providing 95% confidence intervals. During deployment we monitor the KL divergence between training and live score distributions, $\text{KL}_{\text{score}}(P_{\text{train}}\|P_{\text{deploy}})$; exceeding a learnt threshold triggers an analyst review.

## Computational Complexity Analysis

- **Feature extraction.** Encoding all 28 layers for $N$ documents of length $T$ costs $O(NTLH^2)$ time and peaks at ~4 GB GPU memory. Cached embeddings remove this cost from later experiments.
- **Layer scoring.** Training $L$ logistic probes with $K$-fold cross-validation costs $O(LNHK)$ and runs on CPU once embeddings are cached.
- **Inference.** Only the chosen layer is evaluated, cutting complexity to $O(TH^2)$ (a $\sim$28× reduction) and reducing memory to ~2 GB. The linear head adds $O(H)$ overhead.

On a single NVIDIA H200 GPU MELD processes roughly 50 textualised reports per minute; the transformer forward pass remains the dominant cost. Optional optimisations—INT8 quantisation, caching benign features, and dynamic batching—improve throughput without affecting detection quality.
