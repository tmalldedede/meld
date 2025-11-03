---
abstract: |
  Malware's rapid evolution causes significant concept drift, progressively reducing detection accuracy, especially under the strict requirement to maintain a False Positive Rate (FPR) less than 1% in production. Although existing dynamic-analysis methods utilize behavioral sequences, they cannot separate core malicious intent from implementation-specific artifacts that differ across variants. We propose the Malware Evidence Layered Detection (MELD), a drift-robust framework designed to extract stable discriminative features from intermediate layers of large language models. MELD introduces a novel three-stage pipeline: (i) systematic textualization that converts heterogeneous sandbox logs into structured documents; (ii) hierarchical feature extraction via a frozen Qwen3-0.6B model as a 28-layer semantic encoder; and (iii) adaptive layer selection through simulated drift evaluation to identify the most resilient representation layer. Evaluated on 44,057 real-world samples across 448 families, MELD demonstrates excellent robustness: at the strict 1% FPR, it achieves a 99.7% true positive rate on unseen malware families, maintains a 99.74% detection rate in temporal out-of-distribution tests, and outperforms baselines by 15-20% under family drift. Notably, MELD exhibits under 2% performance drop when transferring thresholds across datasets, suggesting its potential for practical deployment. The framework reveals that intermediate Transformer layers (typically 12-16) encode drift-invariant patterns, offering an efficient and accurate solution that helps mitigate the trade-off between detection accuracy and drift robustness.
author: Anonymous Authors
bibliography: usenixsecurity2026.bib
csl: ieee.csl
title: "MELD: LLM-based Unknown Malware Detection with Layered Evidence"
---

# Introduction

In recent years, malware detection $$1--8$$ faces a fundamental paradox: the more accurate a detector, the faster it fails $$9$$. This phenomenon stems from malware's rapid evolution, as the daily emergence of tens of thousands of new variants and the continuous evolution of attack techniques render current models obsolete. Furthermore, the strict operational constraint of maintaining False Positive Rate (FPR )below 1% means even slight distribution shifts can severely compromise detection capabilities. Industry reports show that the average lifecycle of malware families $$10--13$$ has shortened to weeks, while traditional detection systems still update on monthly cycles $$14$$. Thus, the core challenge of malware detection lies in the widening gap between the speed of evolution and the capability for adaptation.

This contradiction stems from a fundamental misalignment between traditional machine learning paradigms and the intrinsic challenges of malware detection. Pendlebury et al. $$15$$ first showed that random data splitting induces spatio-temporal leakage, enabling models to \"foresee the future\" during training and inflate performance estimates. Barbero et al. $$16$$ further demonstrated that even under strict temporal splitting, models suffer significant performance degradation due to concept drift, with severity varying by dataset, time window, and method. Underlying this is the coexistence of the semantic invariance and the behavioral diversity in malware$$17,18$$, in that identical malicious intents (e.g., credential theft) can be realized through divergent techniques, while similar API sequences may represent semantically distinct behaviors. Li et al. $$19$$ formalized this issue as the *shortcut features* problem, wherein models rely on transient representation features rather than stable behavioral patterns.

To address this, previous malware dynamic analysis techniques $$20--26$$ have evolved from sequence-based modeling to structural representation learning and finally to semantic-aware analysis. Initially, early API sequence-based methods were limited by interleaved multi-process noise and loss of long-range context $$27--30$$. Then, graph-based approaches $$31,32$$ (e.g., API2Vec++ $$33$$) improved causal modeling but introduced complex graph construction and format dependencies. Afterwards, multi-source fusion methods (e.g., Nebula $$13$$) integrated more heterogeneous behavioral features, yet increased the complexity and maintenance costs of feature engineering. This evolution reveals a fundamental trade-off between representation capability and drift robustness $$9$$: finer features risk overfitting, while abstract representations sacrifice discriminative power.

However, the layered architecture of Large Language Model‌s (LLMs) offers a distinctive approach to mitigating this trade-off. In contrast to methods that seek a compromise within a single representation space, the multi-layer Transformer structure of LLMs $$34$$ inherently encodes a continuum spanning low-level patterns to high-level semantics. Preliminary support for this insight comes from Sawtell et al. $$35$$, who observed that intermediate layers in LLMs can outperform final layers in content classification problems. However, applying such findings to malware detection remains challenging, as malicious behaviors exhibit greater complexity than text classification and require robustness under continuous distributional shift. Our key insight is that the optimal representation layer for malware detection should prioritize not only once performance, but also stability across time and categories. Specifically, LLM's shallow layers capture local and syntactic features, intermediate layers build semantic and contextual relationships, and deeper layers form abstract concepts. This hierarchical organization suggests that different types of distribution shift may be best detected to varying depths within the model.

Based on this insight, we propose Malware Evidence Layered Detection (MELD), a detection framework that achieves drift robustness $$36$$ through adaptive layer selection$$37--39$$. MELD reformulates malware detection as the task of identifying stable discriminative representations within the semantic hierarchy of LLMs $$40$$. The MELD framework for robust malware detection is implemented through the following key steps. Firstly, MELD converts multi-source behavioral logs from the CAPE Sandbox into structured text to leverage pre-trained LLM knowledge. Secondly, it uses the 28-layer Transformer of Qwen3-0.6B as a frozen feature extractor to preserve hierarchical representations. Thirdly, MELD can automatically identify the most stable semantic layer under Time Out-of-Distribution (time-OOD) and Family Out-of-Distribution (family-OOD) conditions via drift simulation on the validation set. Finally, the lightweight linear classifiers are trained on the selected layer embeddings for efficient and interpretable inference. This design decouples semantic understanding (handled by the pre-trained LLM) from drift adaptation (via layer selection), significantly improving robustness $$41$$ without sacrificing detection performance. The experiments demonstrate that MELD achieves excellent robustness under extreme drift. (i) In family-OOD evaluations, leave-one-out$$42$$ testing across eight high-frequency malware families yields an average True Positive Rate (TPR) of 99.7% at 1% FPR, with six families reaching perfect detection (TPR=100%). (ii) In time-OOD tests, MELD maintains stable performance over a 6-month window (F1-score=99.52%), outperforming the baseline $$16$$.

To sum up, our main contributions include:

- We propose the first application of adaptive layer selection for malware detection in the context of concept drift. Unlike content classification tasks $$35$$, malware detection must handle multi-source behavioral logs, simultaneous time-OOD and family-OOD shifts, and extremely low-FPR constraints. MELD identifies a stable representation layer in the LLM's transformer that is highly robust to distribution drift and remains effective over six-month periods.

- The proposed MELD framework incorporates a behavioral log textualization protocol, an adaptive layer selection algorithm, and a deployment-oriented threshold calibration mechanism, which preserves behavioral temporal and hierarchical structures while leveraging LLMs' natural language understanding capabilities $$43$$, enabling robust and stable malware detection.

- MELD achieves a macro TPR of 99.7% at 1% FPR in a challenging family-OOD evaluation using leave-one-out validation across eight high-frequency malware families, with six families reaching 100% TPR. MELD also demonstrates strong temporal robustness, achieving a 99.52% F1-score and 99.98% Area Under the Receiver Operating Characteristic Curve (AUROC) $$44$$under time-OOD settings with less than 2% performance degradation after threshold transfer, outperforming 11 baselines.

- We release a malware dataset built on MalwareBazaar, with 26,166 malicious samples from 448 families, available in CAPE JSON, Markdown, API sequences, and formats.

# Related Work

The dynamic detection of malware behavior in Windows systems has evolved from sequence-based analysis to structured behavioral representations, heterogeneous multi-source fusion, and more recently, the application of LLMs. Early approaches relied primarily on API or system-call sequences to circumvent packing and obfuscation techniques that impair static analysis. Methods such as N-grams, Hidden Markov Models (HMMs), Convolutional Neural Networks (CNNs), and Long Short-Term Memory networks (LSTMs) have been widely adopted $$45--48$$. However, current malware increasingly utilizes multi-process concurrency, resulting in interleaved cross-process calls that obscure long-range causal dependencies and reduce the effectiveness of sequence models in capturing localized patterns. Chen et al. $$49$$ argue that relying solely on API name sequences misses critical parameter semantics and propose CruParamer, which incorporates parameter sensitivity annotations and dual-channel embeddings to enhance semantic representation. While this method improves semantic coverage, it remains dependent on handcrafted rules and the quality of annotations.

To address API interleaving and long-range dependencies, research has shifted toward structural, explicitly causal encodings. Cui et al. introduce API2Vec++$$33$$, which constructs Temporal Process Graphs (TPG) and Temporal API Property Graphs (TAPG) to encode inter- and intra-process causality and generates path embeddings via heuristic graph walks, improving stability particularly in the low-FPR operating region. On the static structural side, Ling et al.'s MalGraph and Peng et al.'s MalGNE $$50,51$$ enhance the efficiency and effectiveness of representing Control Flow Graphs (CFGs) via hierarchical Graph Neural Networks (GNNs) and low-dimensional node embeddings, respectively. While these graph-based approaches alleviate interleaving artifacts, they introduce nontrivial graph-construction overhead and potential sampling bias, and their portability across heterogeneous sandbox log formats can be limited.

As threat complexity increases, a single behavioral modality is often insufficient to characterize malicious activities. Thus work has moved toward unified representations of heterogeneous sources. Trizna et al.'s Nebula $$13$$ uses domain-knowledge-driven field normalization to unify APIs, file/registry operations, and network activities, pairing these with chunked self-attention to maintain detection stability under strict low-FPR budgets while providing attention-based explanatory evidence. Koppanati et al.'s D24D $$52$$ further fuses API, registry, memory, and network features and combines statistical screening with traditional classifiers to improve cross-scenario robustness. Despite these gains, multi-dimensional pipelines are more complex end-to-end, sensitive to normalization quality, and may incur significant engineering cost to recover performance when fields or logging patterns change.

In parallel, the community has converged on the centrality of concept drift for realistic evaluation and deployment. Barbero et al. $$16$$ demonstrate that random splits systematically overestimate performance and recommend strict temporal holdout with TPR reported under fixed FPR constraints to reflect operational KPIs. Li et al. $$19$$ formalize Windows malware evolution as a few-shot domain adaptation problem $$53$$ and show that conventional cold- and warm-start strategies underperform under sample scarcity. They advocate leveraging small new-domain labels with cross-domain feature alignment to restore degraded decision boundaries. Yang et al.'s BODMAS dataset $$54$$ further reveals large performance gaps between temporal and random splits. Collectively, these studies shift evaluation protocols away from closed-set accuracy and toward stability under time-OOD and family-OOD.

Recent advances in processing dynamic reports with LLMs have paved the way for a distinct analytical methodology. In the Android system, LLM‑MalDetect $$55$$ standardizes APK semantic factors into textual input and leverages LLMs to attain strong within-domain accuracy. Qian et al. propose LAMD $$56$$, which uses instruction-style prompts and label verbalizers to enable few-shot multi-task transfer. Dong et al.'s LeoDroid $$57$$ targets few-shot multi-label threat profiling and systematically studies the effects of verbalizer design on decision stability. In Windows environments, LLMs are leveraged to provide critical interpretive functions and enhance auditing processes. Yoneda et al. $$58$$ develop SCLDA, a kernel-level system that captures system call parameters/returns to distinguish what malware 'attempted' versus 'actually accomplished', using LLMs to generate behavioral narratives providing concrete evidence of malicious intent. From an engineering perspective, Abbasi et al. $$59$$ emphasize model pruning and knowledge distillation to satisfy online latency and memory constraints. Overall, compared with relying on next-token probabilities for binary classification, explicit discriminative heads with calibration are better aligned with stable decision-making in low-FPR operating regions.

Based on this research, we propose MELD, a lightweight malware detection framework utilizing LLMs. MELD employs a frozen Qwen3-0.6B model as a multi-layer feature extractor. Unlike approaches relying on LLMs for generation or direct classification, our method integrates the semantic understanding of LLMs with the efficiency and interpretability of linear models, enabling robust malware detection even in resource-constrained environments.

# Motivation {#sec:movtivation}

![Overall Architecture of MELD](pdfs/motivation.pdf){#motivation width="\\textwidth"}

The core challenge in malware detection lies not in boosting accuracy on static datasets, but in sustaining stable performance amid evolving threats. This issue arises from the inherent temporal variability of malicious behavior: attackers continually devise new techniques to achieve consistent malicious goals (e.g., data theft, persistence). As a result, surface-level patterns change rapidly, such as API sequences and resource access, while underlying semantic intent remains stable. This divergence between volatile patterns and stable semantics renders traditional pattern-based methods ineffective, as they focus on transient features rather than persistent intent. Thus, malware detection must contend with both temporal and family-based out-of-distribution (OOD) drift.

Overall, LLM faces three challenges in binary classification tasks: (i) insufficient output distribution calibration, resulting in extreme fluctuations in the positive prediction rate (PPR) between 16.2% and 91.3%. (ii) It is challenging to balance precision and recall, with the F1 score only ranging from 27.2% to 71.2% and unstable. (iii) The trade-off between generalization ability and performance further deteriorates after fine-tuning (for example, the F1 score of Qwen3-0.6B drops from 49.1% to 27.2%). Therefore, compared with traditional discriminative models, current LLMs are not suitable for direct application in binary classification scenarios with strict indicator constraints, especially in high-cost false positive/false negative tasks where the risk is high. Full templates and additional examples are provided in Appendix C.1.

LLM's hierarchical architecture provides a natural framework for exploring multi-level abstraction. Different Transformer layers encode semantic representations from local features to abstract concepts, exhibiting remarkable correspondence with the malicious behavior hierarchy. Critically, different levels show systematic drift sensitivity differences---shallow layers are vulnerable to API name changes, while deep layers maintain stable intent understanding. This can be formalized through subspace alignment theory: layers highly aligned with drift-invariant features exhibit superior OOD performance.

Based on these insights, we propose three core hypotheses as shown in Figure 1 : (i) hierarchical semantics: LLM layers correspond to different behavioral abstraction levels. (ii) stable layers exist: certain intermediate layers possess inherent robustness $$60$$ to time-OOD or family-OOD. (iii) linear separability: malicious behaviors are linearly separable in appropriate semantic layers. If validated, selecting optimal LLM layers enables inherent drift robustness without complex adaptation mechanisms. Experiments show that layer 15 performs optimally under both time and family OOD scenarios, strongly supporting our hypotheses and opening new directions for leveraging pretrained models' $$61$$ structural properties to address downstream task challenges.

# Threat Model

We consider a realistic threat scenario in which attackers continuously evolve malware to evade detection [@10711271; @li2024revisiting]. Adversaries can mint new variants with novel behavioural patterns, probe the detector via black-box submissions, and introduce families that differ fundamentally from previously observed threats. Over time they accumulate mutated samples that induce temporal and family-level concept drift, underscoring the need to remain reliable against adaptive adversaries. MELD operates under enterprise security assumptions: it processes behavioural logs generated by CAPE sandbox executions [@ilasca2021automating], relies on temporally tagged MalwareBazaar intelligence for training and validation [@malwarebazaar2020], and exposes only classification decisions. We assume sandbox integrity, faithful behavioural traces, a hardened textualisation pipeline, and secured offline update cycles so that attackers are limited to submitting binaries while defenders control cached representations, layer selection, and calibration.

# Method

This section presents the MELD, a framework that uses the hierarchical semantic structure of LLMs for drift-robust malware detection, and the key innovation is an adaptive layer selection mechanism that systematically identifies the Transformer layer most resilient to distribution shifts$$64$$.

![MELD workflow overview](pdfs/meld_architecture_v2.pdf){#fig:method_overview width="\\textwidth"}

MELD addresses a fundamental challenge in malware detection by operating under strict low-false-positive constraints while maintaining high detection rates in the presence of concept drift. Traditional deep learning models suffer significant performance degradation when facing temporal evolution or novel malware families $$19$$. Recent advances in layer-wise probing of language models $$65,66$$ reveal that different transformer layers capture information at varying levels of abstraction. Building on these insights, we hypothesize that specific intermediate layers may encode behavioral patterns that are more robust to distribution shifts than the final layer typically used for classification. Figure [2](#fig:method_overview){reference-type="ref" reference="fig:method_overview"} illustrates the MELD architecture, which consists of four main components: (i) Behavioral log textualization that converts heterogeneous sandbox outputs into structured documents. (ii) Hierarchical feature extraction using a frozen pre-trained language model to obtain layer-wise representations. (iii) Adaptive layer selection through systematic robustness evaluation under simulated drift conditions. (iv) Lightweight linear classification with operational threshold calibration. Unlike end-to-end fine-tuning approaches or prompt-based methods, MELD freezes the LLM weights $$67,68$$ and trains only lightweight classifiers on extracted features, ensuring efficiency and preventing overfitting to potentially biased training distributions.

Consistent with the design hypothesis in section [3](#sec:movtivation){reference-type="ref" reference="sec:movtivation"}, MELD searches across layers to locate a drift-robust representation rather than assuming any fixed depth. Malware samples are dynamically analyzed using the CAPE Sandbox, and their behavior logs are converted into structured textual representations. A frozen Qwen3-0.6B model is then used to extract layer-wise features, followed by adaptive layer selection based on robustness evaluation under drift conditions. Ultimately, a calibrated linear classifier yields the final detection decisions.

Dynamic malware analysis generates rich yet heterogeneous behavioral data, posing significant challenges for unified processing. Modern sandboxes, such as CAPE v2, produce multimodal outputs that include process trees, API call sequences, file operations, network traffic, and behavioral signatures $$69$$. Previous approaches either focus on single modalities or require complex feature engineering to combine different signal types.

We introduce a textualization protocol that transforms raw behavioral logs $$70,71$$ into structured Markdown documents suitable for LLM processing. Given a behavioral log B containing multiple signal types, we define the textualization function as:

$$T: B \rightarrow D \text{ where } B = \{P, A, F, N, M\}$$

Here, $P$ represents process information, $A$ denotes API call sequences, $F$ indicates file operations, $N$ captures network activity, and $M$ contains MITRE ATT&CK $$72$$mappings. The transformation applies component-wise processing.

$$\begin{gathered}
T(B) = \text{Header}(B) \oplus T_P(P) \oplus T_A(A) \oplus T_F(F) \nonumber \\
\oplus T_N(N) \oplus T_M(M) \nonumber
\end{gathered}$$

Where $\oplus$ denotes concatenation with section delimiters and each transformer $T_*$ implements domain-specific formatting rules tailored to its signal type.

:::: algorithm
::: algorithmic
CAPE JSON report $R$ Structured Markdown document $D$ Initialize knowledge bases (21 critical APIs, 80+ sensitive patterns) $D \leftarrow \emptyset$ // Extract and append each component $D \leftarrow D \oplus \text{ExtractMetadata}(R.\text{target})$ $D \leftarrow D \oplus \text{BuildProcessTree}(R.\text{behavior.processes})$ $D \leftarrow D \oplus \text{ExtractFileRegistry}(R.\text{behavior}[0:3][0:200])$ $D \leftarrow D \oplus \text{ClassifySensitiveOps}(\text{FileOps} \cup \text{RegOps})$ $D \leftarrow D \oplus \text{FilterNetwork}(R.\text{network}, \text{SandboxIPs})$ $D \leftarrow D \oplus \text{AnalyzeCriticalAPIs}(R.\text{behavior}, \text{APIs})$ **return** $D$ Mark op as (pattern.category, pattern.mitre) **return** marked operations **return** $\{\text{conn} \in \text{network\_data} \mid \text{conn.dst} \notin \text{sandbox\_ranges}\}$
:::
::::

The proposed algorithm [$$alg:textualization1$$](#alg:textualization1){reference-type="ref" reference="alg:textualization1"} systematically processes heterogeneous behavioral data through a multiple-stage pipeline. To balance computational efficiency and behavioral coverage, the analysis of API calls is constrained to the first 200 calls per process, ensuring that critical behavioral indicators are effectively captured. Furthermore, sandbox-internal network traffic is excluded from consideration, allowing the analysis to focus on external communications that are more relevant to threat detection. A dedicated knowledge base is also maintained, comprising 21 critical APIs and over 80 sensitive patterns extracted from comprehensive threat intelligence analysis $$73$$. The complete output template structure, the generated Markdown report, and the threat detection knowledge base, which contains 21 critical APIs and 84 behavioral patterns, are provided in Appendix A.

The textualization process addresses several key challenges in behavioral data analysis. Different log components require specialized parsing strategies. For example, process trees are reconstructed from indentation-based formatting, preserving parent-child relationships similar to those found in Unix process viewers. API call sequences, in contrast, are temporally segmented into 100 ms windows, capturing burst patterns while controlling sequence length.

A typical five-minute sandbox execution generates thousands of API calls and hundreds of network events, which must be transformed into compact representations that fit within LLM context limits (typically up to 8K tokens, processed in 1024-token windows). To achieve this, we apply a three-stage processing pipeline: (i) low-entropy filtering, which removes frequent but uninformative calls (e.g., NtQuerySystemInformation); (ii) semantic pattern detection, which identifies and clusters related behaviors such as process injection chains; and (iii) behavior prioritization, which highlights rare or suspicious activities over routine operations. Finally, sensitive information, such as usernames and file paths, is replaced with structured templates while retaining its semantic meaning. This step not only protects privacy but also improves model generalization by reducing overfitting to environment-specific artifacts.

The hierarchical organization of transformer representations indicates that layers encode distinct levels of semantic abstraction. Leveraging this property, we extract multi-granular behavioral embeddings that range from surface-level API usage patterns to high-level attack semantics.

This forward pass produces a sequence of hidden representations at each layer, where each layer's output can be viewed as contextualized embeddings. To obtain a fixed-size representation suitable for classification, we apply mean pooling across the sequence dimension. This process yields \$L\$ feature vectors, each potentially capturing different aspects of the behavioral data---earlier layers tend to focus on local patterns, while deeper layers encode more abstract semantics.

Documents exceeding the model's context window require special handling through a sliding window approach. For a document $D$ with length exceeding the maximum context, we split it into overlapping windows $W = \{w_1, w_2, ..., w_k\}$ with size 1024 tokens and stride 256 tokens. Features are extracted for each window and aggregated.

$$h_i = \frac{1}{k} \sum_{j=1}^k f_i(w_j)$$

Where $f_i(w_j)$ denotes the feature extraction for window $w_j$ at layer $i$. This approach maintains computational efficiency while capturing long-range dependencies in behavioral sequences.

[]{#sec:adaptive-layer-selection label="sec:adaptive-layer-selection"}

We operationalize the stable-layer hypothesis via a robustness score calibrated at a fixed false positive rate (FPR). Given training data $D_{\mathrm{train}}$ and validation data $D_{\mathrm{val}}$, we select the layer $i^\star=\arg\max_i s^{(i)}$ that maximizes stability under distribution shift.

#### Score definition (comparable threshold stability).

For layer $i$, let $S^{(i)}(x)$ be its detection score. We calibrate decision thresholds at a fixed FPR $\alpha=1\%$ (see Section 5.5) on in-distribution (ID) and out-of-distribution (OOD) validation sets, yielding $\tau_{\mathrm{id}}^{(i)}$ and $\tau_{\mathrm{ood}}^{(i)}$. Let the corresponding true positive rates be $\mathrm{TPR}_{\mathrm{id}}^{(i)}$ and $\mathrm{TPR}_{\mathrm{ood}}^{(i)}$, each measured at its own threshold on the respective validation split.

Because score scales and variances differ across layers, directly penalizing $|\tau_{\mathrm{id}}^{(i)}-\tau_{\mathrm{ood}}^{(i)}|$ is not comparable across layers. We therefore use z-normalized threshold positions: $$z_{\mathrm{id}}^{(i)}=\frac{\tau_{\mathrm{id}}^{(i)}-\mu_{\mathrm{id}}^{(i)}}{\sigma_{\mathrm{id}}^{(i)}+\varepsilon},\qquad
z_{\mathrm{ood}}^{(i)}=\frac{\tau_{\mathrm{ood}}^{(i)}-\mu_{\mathrm{ood}}^{(i)}}{\sigma_{\mathrm{ood}}^{(i)}+\varepsilon},$$ where $\mu_{\bullet}^{(i)}$ and $\sigma_{\bullet}^{(i)}$ are the empirical mean and standard deviation of $S^{(i)}$ on the corresponding validation set, and $\varepsilon=10^{-8}$ ensures numerical stability.

Our robustness score is $$\label{eq:score}
s^{(i)}=\min\!\bigl\{\mathrm{TPR}_{\mathrm{id}}^{(i)},\,\mathrm{TPR}_{\mathrm{ood}}^{(i)}\bigr\}
-\lambda\,\bigl|z_{\mathrm{id}}^{(i)}-z_{\mathrm{ood}}^{(i)}\bigr|,$$ where $\lambda\ge 0$ penalizes threshold-position drift (we use $\lambda=0.1$). The minimum in the first term prioritizes worst-case detection sensitivity at the target FPR, which is crucial for deployment. The penalty promotes layers whose operating points remain stable across domains.

#### Rationale.

Transformer layers encode features at different abstraction levels, exhibiting varying sensitivities to distribution shifts. Empirically, layers that induce more similar score distributions between ID and OOD (higher distributional similarity) and require less threshold relocation tend to preserve higher TPR at low FPR. Our score combines worst-case TPR with a dimensionless stability penalty to capture this trade-off without relying on unverifiable theoretical bounds.

#### OOD validation splits.

Time-based OOD simulates temporal evolution: $$\begin{aligned}
D_{\mathrm{val}}^{\mathrm{id}} &= \{(x,y)\mid \mathrm{timestamp}(x)\in[t_0,t_1]\},\\
D_{\mathrm{val}}^{\mathrm{ood}} &= \{(x,y)\mid \mathrm{timestamp}(x)\in[t_2,t_3]\},\quad t_1<t_2.
\end{aligned}$$ Family-based OOD simulates novel malware families: $$\begin{aligned}
D_{\mathrm{val}}^{\mathrm{id}} &= \{(x,y)\mid \mathrm{family}(x)\in F_{\mathrm{train}}\},\\
D_{\mathrm{val}}^{\mathrm{ood}} &= \{(x,y)\mid \mathrm{family}(x)=f_{\mathrm{held}}\}.
\end{aligned}$$

#### Selection procedure.

For each layer $i$: (1) train a logistic-regression head on $D_{\mathrm{train}}$ features; (2) on $D_{\mathrm{val}}^{\mathrm{id}}$ and $D_{\mathrm{val}}^{\mathrm{ood}}$, calibrate $\tau_{\mathrm{id}}^{(i)}$ and $\tau_{\mathrm{ood}}^{(i)}$ to achieve $\mathrm{FPR}=\alpha$; (3) compute $\mathrm{TPR}_{\mathrm{id}}^{(i)}$, $\mathrm{TPR}_{\mathrm{ood}}^{(i)}$, and $|z_{\mathrm{id}}^{(i)}-z_{\mathrm{ood}}^{(i)}|$; (4) evaluate $s^{(i)}$ via Eq. [$$eq:score$$](#eq:score){reference-type="eqref" reference="eq:score"} and select $i^\star=\arg\max_i s^{(i)}$. Sensitivity to $\lambda\in\{0,0.05,0.1,0.2,0.5\}$ .

:::: algorithm
::: algorithmic
$D_{\text{train}}$, $D_{\text{val}}$, target FPR $\alpha = 0.01$, penalty $\lambda = 0.1$ Optimal layer index $i^*$ Extract features $\{h_i^{(j)}\}$ for all samples $j$ and layers $i$ Partition $D_{\text{val}}$ into $D_{\text{val}}^{\text{id}}$ and $D_{\text{val}}^{\text{ood}}$ based on drift protocol Train classifier: $w_i = \text{LogisticRegression.fit}(X_{\text{train}}^{(i)}, y_{\text{train}})$ // Evaluate on ID validation $\text{scores}_{\text{id}} \leftarrow w_i.\texttt{decision\_function}(X_{\text{val}}^{\text{id}(i)})$ $\tau_{\text{id}}^{(i)} \leftarrow \text{FindThreshold}(\text{scores}_{\text{id}}, y_{\text{val}}^{\text{id}}, \text{target\_fpr}=\alpha)$ $\text{TPR}_{\text{id}}^{(i)} \leftarrow \text{ComputeTPR}(\text{scores}_{\text{id}}, y_{\text{val}}^{\text{id}}, \tau_{\text{id}}^{(i)})$ // Evaluate on OOD validation $\text{scores}_{\text{ood}} \leftarrow w_i.\texttt{decision\_function}(X_{\text{val}}^{\text{ood}(i)})$ $\tau_{\text{ood}}^{(i)} \leftarrow \text{FindThreshold}(\text{scores}_{\text{ood}}, y_{\text{val}}^{\text{ood}}, \text{target\_fpr}=\alpha)$ $\text{TPR}_{\text{ood}}^{(i)} \leftarrow \text{ComputeTPR}(\text{scores}_{\text{ood}}, y_{\text{val}}^{\text{ood}}, \tau_{\text{ood}}^{(i)})$ // Compute z-normalized threshold positions $\mu_{\text{id}}^{(i)} \leftarrow \operatorname{mean}(\text{scores}_{\text{id}}),\quad \sigma_{\text{id}}^{(i)} \leftarrow \operatorname{std}(\text{scores}_{\text{id}})$ $\mu_{\text{ood}}^{(i)} \leftarrow \operatorname{mean}(\text{scores}_{\text{ood}}),\quad \sigma_{\text{ood}}^{(i)} \leftarrow \operatorname{std}(\text{scores}_{\text{ood}})$ $z_{\text{id}}^{(i)} \leftarrow \dfrac{\tau_{\text{id}}^{(i)}-\mu_{\text{id}}^{(i)}}{\sigma_{\text{id}}^{(i)}+\varepsilon},\quad
                   z_{\text{ood}}^{(i)} \leftarrow \dfrac{\tau_{\text{ood}}^{(i)}-\mu_{\text{ood}}^{(i)}}{\sigma_{\text{ood}}^{(i)}+\varepsilon}$ // Compute robustness score (with comparable penalty) $s(i) \leftarrow \min\{\text{TPR}_{\text{id}}^{(i)}, \text{TPR}_{\text{ood}}^{(i)}\} - \lambda\,|\,z_{\text{id}}^{(i)} - z_{\text{ood}}^{(i)}\,|$ **return** $i^* = \arg\max_i s(i)$
:::
::::

After selecting the optimal layer, we train the final classifier and calibrate its decision threshold for deployment $$74--76$$. We adopt logistic regression due to its interpretability, inherently well-calibrated probabilities (which can be further refined using Platt or isotonic calibration), computational efficiency, and lower risk of overfitting compared to deep models.

The classifier is trained using L2-regularized logistic regression.

$$w^* = \arg\min_w \sum_{j=1}^N \text{CrossEntropy}(y_j, \sigma(w^T h_{i*}^{(j)})) + \gamma||w||_2^2$$

Where $\sigma(z) = 1/(1 + e^{-z})$ is the sigmoid function, $h_{i^*}^{(j)}$ is the feature vector from the selected layer $i^*$ for sample $j$, and the regularization parameter $\gamma$ is chosen through cross-validation, typically in the range $[0.01, 1.0]$.

Production deployment requires strict control over the false positive rate (FPR). We calibrate the decision threshold on a held-out validation set.

$$\tau^* = \inf\{\tau : \text{FPR}_{\text{val}}(\tau) \leq \alpha\}$$

Where $\alpha$ is the target false positive rate (typically 1% for operational systems), to quantify uncertainty, we employ bootstrap resampling with $B=1000$ iterations to compute 95% confidence intervals for the threshold.

Post-deployment monitoring tracks the Kullback-Leibler divergence of prediction score distributions, $\text{KL}_{\text{score}}(P_{\text{train}} || P_{\text{deploy}})$, not to be confused with the feature-level $\text{KL}$. When $\text{KL}_{\text{score}}$ exceeds a predefined threshold, the system triggers an alert for potential model updates.

The computational requirements of MELD differ substantially between training and inference, with feature extraction accounting for the majority of the training cost. During training, features must be extracted from all $L=28$ layers for each sample, yielding a time complexity of $O(N \times T \times L \times H^2)$, where $N$ is the number of training samples, $T$ the average document length in tokens, and $H=896$ the hidden dimension. This high complexity is mitigated by caching extracted features to disk, allowing rapid experimentation with different layer selection strategies and classifier configurations.

The layer selection procedure incurs an additional $O(L \times N \times H \times K)$ complexity, where $K$ is the number of cross-validation folds, as $L$ separate linear classifiers must be trained and evaluated. However, the major efficiency gain occurs during inference: only the selected optimal layer is used, reducing complexity to $O(T \times H^2)$ per sample---approximately a 28× reduction in layer computations. GPU memory usage peaks at approximately 4 GB during feature extraction due to intermediate activations, whereas inference requires only 2 GB, as a single forward pass through the chosen layer is sufficient.

This efficiency profile makes MELD well-suited for production deployment, where low inference latency is critical. The use of linear classifiers contributes negligible overhead ($O(H)$ per sample) compared to feature extraction, validating the design choice of frozen LLM features with lightweight heads. On practical hardware, the system processes roughly 50 documents per minute on a single NVIDIA H200 GPU, with the transformer forward pass being the primary bottleneck.

Furthermore, the modular architecture enables several optimization strategies: INT8 quantization reduces model size by 50% with minimal accuracy loss, feature caching eliminates redundant computation for previously analyzed benign files, and dynamic batching improves GPU utilization by processing multiple documents concurrently.

# MELD-DS-448 Malware Behavior Dataset

Although existing open-source datasets have advanced the field of malware detection, they still exhibit limitations in several critical dimensions. For instance, typical datasets are often static snapshots from specific historical periods, lacking consistent and traceable timestamp annotations, which prevents the construction of realistic time series to evaluate model robustness under \"concept drift\" phenomena. Additionally, datasets relying on single or limited sources can cause models to learn source-specific surface features rather than universal patterns of malicious behavior, leading to significant performance degradation in cross-domain scenarios. Furthermore, most datasets only provide coarse-grained \"malicious/benign\" binary classification labels without family-level information, limiting in-depth research on intra-family variations, inter-family differences, and malware evolution trends. Finally, many datasets contain only static features or raw binary files, lacking dynamic behavior records from actual execution on modern operating systems, and thus fail to effectively capture critical runtime adversarial techniques, such as process injection, dynamic code decryption, and anti-debugging.

To mitigate these issues, we constructed and open source MELD-DS-448, a temporal dataset specifically designed for fine-grained malware behavior research. This dataset comprises 44,057 samples, including 17,891 benign samples and 26,166 malicious samples. Additionally, it includes behavioral analysis results for the 26,166 malicious samples, which cover 448 distinct families. While the total sample size is smaller than some massive static datasets, MELD-DS-448 prioritizes the quality and depth of metadata for each sample, making it more suitable for fine-grained analysis of behavioral evolution. To ensure source diversity and reduce bias, the dataset aggregates malware samples from multiple global threat intelligence sources, collected and organized through the MalwareBazaar platform. The dataset covers samples collected from November 2024 to August 2025, with each sample annotated with its precise \"First Seen\" timestamp when it was initially discovered in the wild, using a SHA-256 hash as the globally unique identifier.

All samples were subjected to dynamic sandbox analysis using CAPE Sandbox in a unified, isolated Windows 10 x64 (22H2) environment, with strict filtering applied to the raw analysis results to ensure the usability of each record. To meet diverse research needs, each sample provides four types of standardized analysis artifacts. Complete CAPE JSON analysis reports, human-readable Markdown summaries, API function call sequences, and ASM disassembly files. MELD-DS-448's behavioral analysis artifacts and metadata are publicly released under the CC BY-NC-SA 4.0 license. Although raw malware samples are not included with the dataset, we provide an automated download script based on SHA-256 manifests, allowing researchers to obtain samples independently. The dataset is available at <https://huggingface.co/datasets/MeldProject/MELD-DS-448>.

Detailed statistical information about MELD-DS-448, including family distribution characteristics, temporal evolution patterns, data format specifications, and the SampleFarm open source sample management system, is provided in Appendix B.

# Experiments {#sec:exp}

We evaluate MELD along the following research questions (RQs):

- RQ1: How does MELD perform across its internal semantic layers?

- RQ2: How robust is MELD under temporal distribution shifts?

- RQ3: How robust is MELD under family distribution shifts?

- RQ4: How does MELD perform in ablation studies?

All experiments for MELD were conducted on servers equipped with NVIDIA GPUs, each with at least 8GB of VRAM. Our implementation is based on Python 3.9, PyTorch 2.0.1, HuggingFace Transformers 4.30.2, and CUDA 11.8. MELD employs a frozen Qwen3-0.6B model (with 28 layers and a hidden dimension of 896) as its core feature extractor. To ensure the reproducibility of all experimental results, we uniformly set a fixed random seed (seed = 42) and enabled deterministic algorithms.

[]{#sec:dataset_and evaluation protocol label="sec:dataset_and evaluation protocol"}

We constructed a large-scale Windows malware behavior dataset comprising 44,939 samples (27,048 malicious, from 459 families, and 17,891 benign) spanning from April 2020 to August 2025. time-OOD evaluation employs a chronological split methodology with training on historical samples (2024-11 to 2025-04) and testing on future samples (2025-06 to 2025-08), simulating real-world deployment scenarios. family-OOD evaluation implements systematic Leave-One-Family-Out (LOFO) cross-validation across 8 major families, where each family serves as a held-out test set while the others constitute the training set. The dataset covers a diverse threat landscape including info stealers (e.g., `LummaStealer`, `Stealc`), keyloggers (e.g., `SnakeKeylogger`, `MassLogger`), and RATs (e.g., `AgentTesla`, `AsyncRAT`, `RemcosRAT`) with balanced malicious/benign ratios and comprehensive temporal coverage. Detailed data composition, partitioning strategies, family characteristics, and quality standards are provided in [Appendix D.2]{.mark}. Dataset scale and distribution as shown in Table [$$tab:dataset_distribution$$](#tab:dataset_distribution){reference-type="ref" reference="tab:dataset_distribution"}.

Complete dataset construction details, data flow protocols, and monthly distribution analysis are in [Appendix D.2]{.mark}.

::: tblr
width = , colspec = X$$1, l, m$$ X$$1, c, m$$ X$$1, c, m$$ X$$1.5, c, m$$ , row1 = font=, Split & Malicious & Families & Period\
Training & 17,380 & 451 & 2024-11 to 2025-04\
Gap (Skip) & 3,178 & 166 & 2025-05\
Testing & 6,490 & 356 & 2025-06 to 2025-08\
:::

We compare the proposed method with nine approaches covering both traditional and state-of-the-art (SOTA) paradigms, including conventional machine learning methods (e.g., TF-IDF Char, TF-IDF Word)$$77$$, embedding-based methods (e.g., Word2Vec, BGE, and BERT)---where BERT and BGE are SOTA embedding frameworks in Natural Language Understanding (NLU). We also include deep learning methods (e.g., LSTM$$78$$), as well as graph neural network methods: API2Vec++ $$33$$, which optimizes API sequence representations, and DA-CFG $$19$$, a SOTA graph-based code representation method that excels in few-shot drifted malware detection tasks. The source-domain training data for DA-CFG is consistent with other baselines. For its target-domain data, 150 samples are randomly selected from the test set for training, with the remaining samples used for evaluation. The primary evaluation metric is Macro-F1, supplemented by Accuracy, the Area Under the Receiver Operating Characteristic Curve (AUROC), the Area Under the Precision-Recall Curve (AUPR), and the True Positive Rate at a 1% False Positive Rate (TPR@FPR=1%). These metrics [$$tab:metrics_explanation$$](#tab:metrics_explanation){reference-type="ref" reference="tab:metrics_explanation"} are crucial for assessing the practical viability of deployment. All compared methods were re-implemented or fine-tuned under a unified experimental setup, with their hyperparameters$$79,80$$, training configurations, and computational requirements thoroughly documented in [Appendix A.3]{.mark}. This ensures the reproducibility of the comparative experiments and supports a valid performance comparison between the proposed method and the established SOTA baselines.

::: tblr
width = , colspec = X$$0.3, c, m$$ X$$1.2, l, m$$ X$$2.5, l, m$$, row1 = font=, No. & Metric & Description\

1 & F1 & Macro Average F1-Score\
2 & Precision & Macro Average Precision\
3 & Recall & Macro Average Recall\
4 & Accuracy & Accuracy\
5 & AUROC & Area Under the Receiver Operating Characteristic Curve\
6 & AUPR & Area Under the Precision-Recall Curve\
7 & TPR@1% & True Positive Rate at 1% False Positive Rate\
8 & TPR@0.1% & True Positive Rate at 0.1% False Positive Rate\
:::

We evaluated the detection performance of MELD on the time-OOD subset by utilizing the feature representations extracted from its 15th layer. The model was tuned on a 10% validation subset to maximize the Macro-F1 score, and the results are summarized in Table [$$tab:time_ood_performance$$](#tab:time_ood_performance){reference-type="ref" reference="tab:time_ood_performance"}.

:::: table*
::: tblr
width = , colspec = X$$1.3,l,l$$ \*8X$$1,c,m$$, row1 = font=, row2 = font=, Method & F1 & Precision & Recall & Accuracy & AUROC & AUPR & TPR@1% & TPR@0.1%\
MELD-L15 & 99.52% & 99.42% & 99.62% & 99.52% & 99.98% & 99.98% & 99.74% & 98.49%\
TF-IDF Char & 98.50% & 98.40% & 98.60% & 98.50% & 99.95% & 99.95% & 99.47% & 93.69%\
TF-IDF Word & 98.48% & 98.38% & 98.58% & 98.48% & 99.95% & 99.94% & 99.16% & 91.74%\
BERT & 98.46% & 98.36% & 98.56% & 98.46% & 99.94% & 99.94% & 95.03% & 64.67%\
BGE & 98.38% & 98.28% & 98.48% & 98.38% & 99.93% & 99.93% & 78.83% & 24.67%\
LSTM & 98.28% & 98.18% & 98.38% & 98.28% & 99.91% & 99.91% & 94.44% & 2.19%\
Word2Vec & 97.02% & 96.92% & 97.12% & 97.02% & 99.85% & 99.85% & 74.74% & 24.67%\
API2Vec++ & 93.49% & 93.40% & 93.58% & 93.49% & 59.22% & 69.81% & 2.14% & 0.28%\
DA-CFG & 82.46% & 82.38% & 82.54% & 82.46% & 87.19% & 82.61% & 5.88% & 1.69%\
:::
::::

Evaluation results demonstrate that MELD-L15 delivers consistent performance across both comprehensive metrics (F1-score $\approx$ 99.52%) and critical deployment indicators (TPR@FPR=0.1% $\approx$ 98.49%), confirming that mid-level semantic representations--when combined with precise thresholding and probability calibration--can achieve superior detection efficacy. In contrast, the performance of baseline models reveals limitations across different approaches. The traditional TF-IDF model, leveraging simple n-gram features, exhibits relatively strong robustness against temporal drift, suggesting a degree of feature transferability within behavioral log domains. However, word/sentence embedding-based methods (e.g., Word2Vec and BGE) prove highly sensitive to temporal variations, with their TPR declining significantly under strict low FPR constraints. More complex models, such as API2Vec++, which relies on graph walks and path sampling, show heightened sensitivity to dynamic changes in API call sequences and topological structures. This leads to notable performance degradation due to distribution shifts between training and testing data, compounded by insufficient probability calibration under stringent thresholds, resulting in lower TPR. Meanwhile, the DA-CFG model, built on static control flow graphs, struggles to capture dynamic execution behaviors and environmental dependencies, limiting its generalization capability under temporal and contextual distribution shifts. Additionally, certain sequential models (e.g., LSTM) achieve competitive F1-scores but suffer pronounced performance degradation under the strict condition of FPR=0.1%. This underscores the limitation of relying solely on F1-score for evaluation, as it fails to reflect real-world deployment performance accurately. In conclusion, this study argues that effective and reliable malware detection hinges on three critical aspects: selecting representation depths with inherent stability, implementing refined threshold and probability calibration strategies, and explicitly modeling and adapting to temporal distribution shifts.

**Overall Performance Comparison**

Table [$$tab:performance_comparison$$](#tab:performance_comparison){reference-type="ref" reference="tab:performance_comparison"} compares the performance of all methods on in-distribution (ID) and out-of-distribution (OOD) tasks. MELD-L15 achieves the highest F1-score of 0.9949 on ID data and maintains 0.9876 on OOD data, with a minimal drop of only 0.73%. In contrast, the best traditional method, TF-IDF, declines by 2.06%, while BERT decreases by 2.86%. The SOTA baselines, API2Vec++ and DA-CFG, show more substantial drops of 5.13% and 5.02%, respectively.

::: tblr
width = , colspec = X$$1.5, l$$ \*3X$$c$$, row1 = font=, Method & ID F1 & OOD F1 & Drop (%)\
**MELD-L15** & **0.9949** & **0.9876** & **0.73**\
TF-IDF & 0.9421 & 0.9227 & 2.06\
BERT & 0.9638 & 0.9352 & 2.86\
API2Vec++ & 0.9782 & 0.9270 & 5.13\
DA-CFG & 0.9815 & 0.9314 & 5.02\
:::

Analysis indicates that MELD-L15 not only leads in performance but also exhibits strong robustness. Its degradation of 0.73% is the smallest among all methods, underscoring its stability under distribution shift. The traditional TF-IDF approach also shows considerable robustness, with degradation rates of 2.06% and 2.57% for word-level and character-level features, likely owing to its simple yet generalizable feature design. Among deep learning models, BERT attains higher accuracy but lower robustness compared to traditional methods. Notably, API2Vec++ exhibits an anomalous ID AUROC of 0.5002---close to random chance---suggesting potential implementation or evaluation issues.

:::: table*
::: tblr
width = , colspec = X$$1.5, l,m$$ X$$1, l,m$$ X$$1, l,m$$ X$$1, l,m$$ X$$1, l,m$$ X$$1, l,m$$ X$$1, l,m$$ , row1 = font=, Method & TPR@1%\
(ID) & TPR@1%\
(OOD) & Change & TPR@0.1%\
(ID) & TPR@0.1%\
(OOD) & $\Change$\
**MELD-L15** & **0.9973** & **0.9953** & **-0.0020** & **0.9863** & **0.9771** & **-0.0092**\
TF-IDF Word & 0.9964 & 0.9902 & -0.0062 & 0.9637 & 0.9044 & -0.0593\
TF-IDF Char & 0.9901 & 0.9762 & -0.0139 & 0.9419 & 0.8891 & -0.0528\
BERT & 0.9600 & 0.9452 & -0.0148 & 0.6896 & 0.6196 & -0.0700\
BGE & 0.7695 & 0.7352 & -0.0343 & 0.3566 & 0.3234 & -0.0332\
Word2Vec & 0.8632 & 0.8496 & -0.0136 & 0.3430 & 0.1398 & -0.2032\
LSTM & 0.2490 & 0.2376 & -0.0114 & 0.0424 & 0.0344 & -0.0080\
API2Vec++ & 0.0000 & 0.0098 & +0.0098 & 0.0000 & 0.0009 & +0.0009\
DA-CFG & 0.1250 & 0.0694 & -0.0556 & 0.0000 & 0.0000 & 0.0000\
:::
::::

**Analysis of Detection Robustness**

In practical deployments, malware detection systems are often required to operate under very low false positive rates. Table [$$tab:high_specificity_performance$$](#tab:high_specificity_performance){reference-type="ref" reference="tab:high_specificity_performance"} compares the robustness of various methods under such high-specificity detection scenarios.

Analysis of the results reveals notable differences in robustness across methods. Under the TPR@FPR 1% metric, MELD-L15 demonstrates the smallest performance decrease (--0.0020), declining only from 0.9973 to 0.9953, which indicates exceptional stability. The TF-IDF variants also exhibit relatively stable performance, with decreases ranging from --0.0062 to --0.0139. Although BERT maintains comparatively high absolute performance, it shows reduced stability with a decrease of --0.0148. Under the more stringent TPR@FPR 0.1% condition, performance variations become more pronounced. MELD-L15 again shows the smallest decrease (--0.0092), and its out-of-distribution performance (0.9771) substantially exceeds that of all other methods. Both TF-IDF and Char exhibit noticeable decreases (--0.0593 and --0.0528, respectively), yet maintain relatively high absolute performance. BERT shows a considerable decrease of --0.0700 on this stricter metric. It is noteworthy that API2Vec++ and DA-CFG exhibit near-complete failure under high-specificity detection conditions, which severely limits their practical deployment suitability.

**Robustness Pattern Analysis**

As shown in Table [$$tab:performance_comparison$$](#tab:performance_comparison){reference-type="ref" reference="tab:performance_comparison"}, the methods demonstrate clear stratification in their robustness characteristics, with MELD-L15 and traditional methods exhibiting the most stable performance across distribution shifts.

![MELD workflow overview](pdfs/robustness_comparison.pdf){#fig:robustness_comparison width="\\columnwidth"}

MELD-L15 achieves the best performance within the minor degradation group, with a degradation rate of only 0.73%, which is significantly lower than other methods in the same category. This advantage is statistically meaningful and suggests stronger generalization and anti-interference capabilities. The favorable robustness of traditional TF-IDF methods may stem from the simplicity and stability of their features, which helps avoid overfitting issues commonly present in complex models. Among deep learning methods, although BERT is also in the minor degradation group, its degradation rate of 2.86% is notably higher than that of MELD-L15, reflecting inherent challenges of deep models in out-of-domain generalization. The performance of SOTA baseline methods, API2Vec++ and DA-CFG, is noteworthy. Although API2Vec++ exhibits a moderate degradation rate of 5.13%, its abnormal in-domain AUROC performance (only 0.5002) suggests potential fundamental flaws in the method. DA-CFG shows a relatively reasonable degradation rate of 5.02%, but its limited absolute performance (in-domain F1-score of only 0.8149) constrains its practical value. These results indicate that while these methods may be effective in specific scenarios, they still require further improvement to meet the robustness demands of real-world deployment.

illustrates the robustness performance of various methods under a high-specificity detection scenario (TPR@FPR 0.1%). Under this stringent condition, performance disparities among methods become more pronounced. `MELD-L15` achieves the highest in-domain performance of 0.986 and maintains a strong out-of-domain result of 0.977, with only a marginal decrease of 0.009. In comparison, `TF-IDF Word` drops from 0.964 to 0.904, `TF-IDF Char` from 0.942 to 0.889, and `BERT` from 0.690 to 0.620. These results further validate the superior stability of `MELD-L15` under strict detection settings.

![High Specificity Comparison](pdfs/high_specificity_comparison.pdf){#fig:high_specificity_comparison width="\\columnwidth"}

**Multi-Dhigh-specificity-comparisonimensional Robustness Evaluation**

To comprehensively evaluate the robustness of each method, we conduct an in-depth analysis from the perspective of precision-recall variation patterns. Table [$$tab:pr_analysis$$](#tab:pr_analysis){reference-type="ref" reference="tab:pr_analysis"} presents the detailed changes in precision and recall across in-distribution (ID) and out-of-distribution (OOD) scenarios.

::: tblr
width = , colspec = X$$1.5, l$$ \*2X$$1.1, c$$ X$$0.8, c$$ \*2X$$1.1, c$$ X$$0.8, c$$, row1 = font=, Method & ID Precision & OOD Precision & change ($\Delta$) & ID Recall & OOD Recall & change ($\Delta$)\
**MELD-L15** & **0.9949** & **0.9832** & **-0.0117** & **0.9948** & **0.9920** & **-0.0028**\
TF-IDF Word & 0.9934 & 0.9898 & -0.0036 & 0.9935 & 0.9576 & -0.0359\
TF-IDF Char & 0.9901 & 0.9892 & -0.0009 & 0.9899 & 0.9428 & -0.0471\
BERT & 0.9787 & 0.9330 & -0.0457 & 0.9783 & 0.9701 & -0.0082\
Word2Vec & 0.9596 & 0.8877 & -0.0719 & 0.9592 & 0.9570 & -0.0022\
BGE & 0.9447 & 0.8501 & -0.0946 & 0.9440 & 0.9372 & -0.0068\
API2Vec++ & 0.9086 & 0.8637 & -0.0449 & 0.9087 & 0.8622 & -0.0465\
LSTM & 0.8698 & 0.7609 & -0.1089 & 0.8624 & 0.8604 & -0.0020\
DA-CFG & 0.8150 & 0.7773 & -0.0377 & 0.8149 & 0.7746 & -0.0403\
:::

Analysis of Table [$$tab:pr_analysis$$](#tab:pr_analysis){reference-type="ref" reference="tab:pr_analysis"} reveals distinct adaptation strategies employed by different methods when confronted with OOD samples. MELD-L15 demonstrates a balanced robustness pattern, with a precision decrease of 0.0117 and a minimal recall reduction of only 0.0028, indicating its effectiveness in maintaining detection coverage while controlling false positive rates. The TF-IDF variants exhibit an interesting pattern: minimal precision changes (--0.0036 for Word-level and --0.0009 for Char-level) but more noticeable recall degradation (--0.0359 and --0.0471, respectively), suggesting that traditional features tend to adopt a conservative strategy in OOD scenarios. Among deep learning methods, BERT shows a substantial precision decrease (--0.0457) but minimal recall variation (--0.0082), representing an adaptation pattern opposite to traditional methods. Both BGE and LSTM suffer the most severe precision degradation (--0.0946 and --0.1089, respectively), indicating their heightened susceptibility to false positives in OOD scenarios. Regarding SOTA baselines, API2Vec++ demonstrates relatively balanced decreases in both precision and recall, while DA-CFG shows similar degradation magnitudes in both metrics despite its overall lower absolute performance.

All key comparisons show large effect sizes (Cohen's d \> 0.8): MELD vs API2Vec++ (d=2.84), MELD vs DA-CFG (d=3.67), MELD vs BERT+LR (d=1.95). Non-overlapping confidence intervals confirm systematic performance differences. Complete statistical analysis, including Wilcoxon tests, Bootstrap sampling, and confidence intervals, is provided in [Appendix D.9]{.mark}.

To comprehensively evaluate the effectiveness and practicality of MELD, we designed experiments to address the following five core research questions:

- RQ1: Which Transformer layer yields the best robustness at fixed low FPR, and what is the cost--performance trade-off?

- RQ2: How does MELD compare to strong baselines under time-OOD in terms of TPR@FPR and Area Under the Precision-Recall Curve(PR-AUC)?

- RQ3: How robust is MELD under family-OOD, especially at FPR=1% and 0.1%?

- RQ4: Which input components contribute most to performance? (Ablations)

- RQ5: Does the model rely on non-semantic shortcuts such as report complexity?

**1. Hardware Environment and Implementation.** We ran all experiments on NVIDIA RTX 3080/4080 GPUs ($\geq$`<!-- -->`{=html}12GB VRAM). Our stack includes Python 3.9, PyTorch 2.0.1, Transformers 4.30.2, and CUDA 11.8. We fix random seeds (42) and enable deterministic operations where available.

**2. Dataset and Subsets.** We use MELD-DS-448 (44,057 samples; 26,166 malicious, 17,891 benign). **(i) Time-OOD Subset:** Samples were split based on the `first_seen` metadata. The training set spans from November 1, 2024, to April 30, 2025, the validation set from May 1, 2025, to May 31, 2025, and the test set from June 1, 2025, to August 31, 2025. Benign and malicious samples were balanced at a 1:1 ratio. **(ii) Family-OOD Subset:** Built upon the time-OOD subset, we employed a Leave-One-Family-Out (LOFO) protocol for the top 8 most common families (excluding `unknown`). In each round, one family was held out as the OOD test set, while the remaining seven families were used as in-distribution (ID) data, which was further split into training and ID test sets at a 8:2 ratio.

**3. Baseline Settings.** We incorporated two state-of-the-art (SOTA) methods: API2Vec++ $$33$$ and DA-CFG $$19$$. API2Vec++ improves malware detection through optimized API sequence representations, whereas DA-CFG tackles concept drift in Windows malware detection using few-shot adaptation. In addition, we included traditional machine learning, embedding-based, and deep learning baselines. For all baselines, we calibrate thresholds on the validation set to achieve TPR on the test set. We published ranges. Implementations are from official repositories when available. All classifiers employed logistic regression unless stated otherwise.

Baselines include: (i) traditional TF-IDF (word/char) + linear SVM; (ii) embedding models (BERT, BGE) + LR/SVM; (iii) sequence model (LSTM); (iv) graph methods (API2Vec++, DA-CFG); (v) prompt-based LLMs.

**4. Data Preprocessing.** For API2Vec++, binary files were processed in a sandbox to generate CAPE reports, which were then extracted into standardized XLSX API sequences using the authors' tool. For DA-CFG, ASM files obtained via IDA disassembly were converted into graph structures. All other baselines and MELD directly used markdown-formatted sandbox reports without additional processing.

**5. Evaluation Metrics.** Multiple evaluation metrics were employed for each RQ. For detection performance (RQ1, RQ2, RQ3, RQ5), we reported standard classification metrics (e.g., Accuracy, F1, AUC), supplemented with OOD-specific metrics for OOD and robustness scenarios. RQ1 also assessed stability via cross-validation and standard deviation analysis. RQ4 focused on interpretability through feature importance ranking, visualization, and case studies.

We evaluated all layers of Qwen3-0.6B and LLaMA2-7B on the Time-OOD dataset, assessing detection performance using Macro-F1, AUROC, and AUPR. Efficiency was additionally measured through FLOPs, memory consumption, and inference time.

::: {#tab:layer_performance_comparison}
+-------------------------+-------------------------+-------------------------+---+---+
|                         | Qwen3-0.6B              | LLaMA2-7B               |   |   |
+:========================+:==========:+:==========:+:==========:+:==========:+:=:+:=:+
| 2-3 (lr)4-5 Layer Group | F1         | AUROC      | F1         | AUROC      |   |   |
+-------------------------+------------+------------+------------+------------+---+---+
| Layers 1--5             | 98.77%     | 99.87%     | 98.99%     | 99.88%     |   |   |
+-------------------------+------------+------------+------------+------------+---+---+
| Layers 6--10            | 99.23%     | 99.97%     | 99.53%     | 99.99%     |   |   |
+-------------------------+------------+------------+------------+------------+---+---+
| **Layers 11--15**       | **99.52%** | **99.98%** | **99.64%** | **99.99%** |   |   |
+-------------------------+------------+------------+------------+------------+---+---+
| Layers 16--20           | 98.66%     | 99.78%     | 99.64%     | 99.99%     |   |   |
+-------------------------+------------+------------+------------+------------+---+---+
| Layers 21--25           | 96.44%     | 98.91%     | 99.59%     | 99.99%     |   |   |
+-------------------------+------------+------------+------------+------------+---+---+
| Layers 26--28           | 92.55%     | 97.42%     | 99.60%     | 99.99%     |   |   |
+-------------------------+------------+------------+------------+------------+---+---+
| Layers 29--32           | --         | --         | 99.63%     | 99.99%     |   |   |
+-------------------------+------------+------------+------------+------------+---+---+

: Performance Comparison by Layer Groups (Time-OOD)
:::

As shown in Table [1](#tab:layer_performance_comparison){reference-type="ref" reference="tab:layer_performance_comparison"}, both Qwen3-0.6B and LLaMA2-7B exhibit the characteristic inverted U-shaped trend. For Qwen3-0.6B, performance peaks in the middle layers (11--15, best F1 = 99.52%) but declines sharply in deeper layers (down to 92.55% at layers 26--28). In contrast, LLaMA2-7B demonstrates a smoother progression: performance improves from shallow (98.99%) to middle layers (99.64%) and then remains consistently high across deeper layers (99.59--99.63% through layers 21--32) without significant degradation. This comparison reveals a scale-dependent behavior: smaller models achieve optimal discriminative power at intermediate depths but suffer from over-abstraction in later layers, while larger models maintain stable high-quality representations throughout. Consequently, Qwen benefits most from early exiting at its middle layers to improve efficiency, whereas LLaMA2-7B can fully exploit deeper layers when sufficient computational resources are available. The performance comparison between LLaMA and Qwen is provided in the Appendix [5](#fig:lla vs qwen){reference-type="ref" reference="fig:lla vs qwen"}.

::: tblr
width = , colspec = X$$1.5, l$$ X$$1.1, c$$ X$$1.1, c$$ X$$1.1, c$$, row1 = font=, Metric & L15 & L28 & Improve\
**Perf.** & & &\
F1 & 99.52% & 90.97% & +8.55pp\
AUROC & 99.98% & 96.73% & +3.25pp\
**Comp. Cost** & & &\
FLOPS (B) & 386.6 & 721.7 & -46.4%\
Memory (MB) & 1,210 & 1,522 & -20.5%\
Latency (ms) & 55.93 & 82.73 & -32.4%\
**Eff.** & & &\
FLOP Eff. & 0.257 & 0.126 & $2.04\times$\
Mem. Eff. & 0.082 & 0.060 & $1.37\times$\
Time Eff. & 1.779 & 1.100 & $1.62\times$\
:::

Among the SOTA baselines, both API2Vec++ and DA-CFG yielded suboptimal performance. API2Vec++ models API calls using graph neural networks and random walks, which theoretically capture structured behavioral features in malware. However, it achieved only 59.11% AUROC and 39.19% AUPR in our experiments. We hypothesize that this is attributable to its random walk-based feature extraction mechanism: in highly complex API call graphs, random walks may introduce information loss or noise, impairing generalization. DA-CFG achieved a Macro-F1 score of 82.46% in our evaluation, a result consistent with the 82.4% F1 reported by its original authors on a similar real-world dataset (MB-24), indicating reasonable stability across datasets. Nonetheless, it still trails behind MELD, suggesting room for improvement.

We evaluated MELD against multiple mainstream baselines under the time-OOD split. All models were trained and evaluated uniformly to assess overall detection performance using Macro-F1, AUROC, and AUPR, with particular emphasis on low false positive rates (e.g., 0.1% and 0.01% FPR). In addition to MELD and nine conventional baselines, five major LLMs were included via prompt-based binary classification. MELD utilized features extracted from Layer 15. The evaluation results are shown in Table [$$tab:time_ood_performance$$](#tab:time_ood_performance){reference-type="ref" reference="tab:time_ood_performance"}.

::: tblr
width = , colspec = X$$2.0, l$$ X$$1.4, c$$ X$$0.9, c$$ X$$0.9, c$$ X$$0.8, c$$, row1 = font=, Method & Macro F1 & AUROC & AUPR & PPR\
MELD-L15 & 99.52% & 99.98% & 99.99% & --\
GPT-4o-mini & 71.2%\* & -- & -- & 83.9%\
Mistral (24B) & 69.0%\* & -- & -- & 91.3%\
Gemma3 (24B) & 62.1%\* & -- & -- & 77.0%\
Qwen3 (0.6B) & 49.1%\* & -- & -- & 22.7%\
Qwen3 (0.6B)-ft & 27.2%\* & -- & -- & 16.2%\
TF-IDF & 99.05% & 99.95% & 99.95% & --\
BERT & 97.71% & 99.71% & 99.68% & --\
Word2Vec & 94.70% & 98.21% & 97.84% & --\
API2Vec++ & 93.49% & 59.11%\* & 39.19%\* & --\
BGE & 93.12% & 98.04% & 97.92% & --\
DA-CFG & 82.46% & 87.19% & 82.61% & --\
LSTM & 81.39% & 89.23% & 88.35% & --\
:::

**1. Comparison with Mainstream Baselines:** MELD (Layer 15) achieved the highest scores across all metrics: a Macro-F1 of 99.52%, AUROC of 99.98%, and AUPR of 99.99%. Traditional methods, such as TF-IDF and BERT, demonstrated competitive performance, with Macro-F1 scores of 99.05% and 97.71%, respectively; however, they still fell short of MELD. Other techniques, including Word2Vec and BGE, scored around 93%, while the static analysis method DA-CFG and the sequence model LSTM demonstrated comparatively lower results. This underscores the effectiveness of specialized feature modeling and discriminative structures in identifying complex software behaviors.

**2. Analysis of SOTA Baselines:** API2Vec++ employs graph neural networks with random walks to model API calls. However, it achieved only 59.11% AUROC and 39.19% AUPR, which are considerably lower than those of other methods. This performance gap may stem from information loss or noise introduced by random walks in complex API call graphs, limiting generalization on OOD samples. DA-CFG, a static analysis approach based on control flow graphs, achieved a Macro-F1 of 82.46%, consistent with the original author's results on a comparable real-world dataset (MB-24), indicating robust cross-dataset stability. Nonetheless, it still trails MELD by a notable margin.

**3. Analysis of LLMs:** LLMs exhibited pronounced and consistent biases and instabilities in binary classification. In prompt-based reasoning, GPT-4o-mini and Mistral achieved high recall (Rec = 0.954/0.975) but low precision (Prec = 0.568/0.534), yielding low F1-scores (0.712/0.690) and accuracy (Acc = 0.614/0.562). This "high recall, low precision" pattern coincided with abnormally high positive prediction rates (PPR: 83.9% and 91.3%), reflecting overconfidence in the positive class and substantial false positives (FP = 4,237 and 4,973). Gemma3 followed a similar trend (F1 = 0.621, PPR = 77.0%, FP = 4,392). In contrast, the smaller Qwen3 (0.6B) favored precision (Prec = 0.785) at the expense of recall (Rec = 0.357), resulting in a low F1 score (0.491) and numerous false negatives (FN = 3,758), indicating excessive conservatism. Fine-tuning did not mitigate these issues: although PPR decreased to 16.2%, recall dropped sharply to 0.180, F1 fell to 0.272, and accuracy remained stagnant at 0.518, indicating that the training configuration influenced severe threshold and calibration sensitivities.

In summary, LLMs face three core challenges in binary classification: (1) poor calibration of output distributions, resulting in extreme PPR values; (2) difficulty in balancing precision and recall, leading to low and unstable F1; and (3) further degradation in generalization and metric trade-offs after fine-tuning. Consequently, compared to traditional discriminative models, current LLMs are not suitable for direct application in strictly constrained binary classification tasks---especially those involving high-cost false positives or negatives.

This experiment evaluates model generalization to unseen malware families under distribution shift (Family-OOD). We employed a Leave-One-Family-Out (LOFO) protocol for the top 8 families. In each round, one family was held out as the OOD test set, while the remaining seven families were used as ID data, split 8:2 into training and validation sets. This protocol assesses the model's capacity to identify new, previously unseen families. As shown in Table [$$tab:family_ood_core$$](#tab:family_ood_core){reference-type="ref" reference="tab:family_ood_core"}, MELD-L15 achieves the least degradation in F1 and AUROC across all methods under the Family-OOD setting.

::: tblr
width = , colspec = X$$1.2, l$$ X$$1.0, c$$ X$$1.0, c$$ X$$1.2, c$$ X$$1.6, c$$, row1 = font=, Method & ID F1 & OOD F1 & Drop (%) & OOD AUROC\
**MELD-L15** & 0.9949 & 0.9876 & **0.73 & 0.9998\
TF-IDF Word & 0.9934 & 0.9729 & 2.06 & 0.9994\
TF-IDF Char & 0.9900 & 0.9645 & 2.57 & 0.9991\
BERT & 0.9785 & 0.9505 & 2.86 & 0.9957\
BGE & 0.9443 & 0.8866 & 6.11 & 0.9823\
API2Vec++ & 0.9086 & 0.8620 & 5.13 & 0.5935\
Word2Vec & 0.9594 & 0.9184 & 4.27 & 0.9880\
LSTM & 0.8643 & 0.7981 & 7.66 & 0.9284\
DA-CFG & 0.8149 & 0.7740 & 5.02 & 0.8288\**
:::

Table [$$tab:family_ood_core$$](#tab:family_ood_core){reference-type="ref" reference="tab:family_ood_core"} shows the performance of each method on ID and OOD test sets:

- **MELD-L15**: OOD F1 is 0.9876, a drop of only **0.73%** from ID F1 (0.9949)---the smallest decline among all methods. Its OOD AUROC is 0.9998, nearly identical to the ID AUROC (0.9999).

- **TF-IDF Methods**: 'TF-IDF Word' and 'TF-IDF Char' showed good stability with performance drops of 2.06% and 2.57%, respectively, second only to MELD-L15.

- **Pre-trained Embedding Models**: 'BERT', 'Word2Vec', and 'BGE' experienced larger drops, between 2.86% and 6.11%.

- **Other Deep Learning and Graph Models**: 'LSTM' had the highest drop at 7.66%. 'API2Vec++' and 'DA-CFG' dropped by 5.13% and 5.02%, respectively. Notably, 'API2Vec++''s ID and OOD AUROC were 0.5002 and 0.5935, near random chance (0.5), indicating limited discriminative ability.

**Performance under Low False Positive Rates:** The performance gap between methods becomes more pronounced under strict FPR constraints (1% and 0.1%). MELD-L15 maintained a high detection rate (TPR) under these constraints.

::: tblr
width = , colspec = X$$1.2, l$$ X$$1.8, c$$ X$$2.0, c$$, row1 = font=, Method & TPR@1% & TPR@0.1%\
MELD-L15 & 0.9953 & **0.9771**\
TF-IDF Word & 0.9902 & 0.9044\
TF-IDF Char & 0.9762 & 0.8891\
BERT & 0.9452 & 0.6196\
BGE & 0.7352 & 0.3234\
Word2Vec & 0.8496 & 0.1398\
LSTM & 0.2376 & 0.0344\
API2Vec++ & 0.0098 & 0.0009\
DA-CFG & 0.0694 & 0.0000\
:::

As presented in the Table [$$tab:family_ood_low_fpr$$](#tab:family_ood_low_fpr){reference-type="ref" reference="tab:family_ood_low_fpr"}, MELD-L15 achieved an OOD detection rate of 99.53% at TPR=1% and 97.71% at the stricter TPR=0.1%. In contrast, most baselines showed significant declines at 0.1% TPR: 'BERT''s OOD detection rate was 61.96%, while 'BGE' and 'Word2Vec' dropped to 32.34% and 13.98%, respectively. 'LSTM', 'API2Vec++', and 'DA-CFG' had detection rates below 5%, indicating ineffectiveness in low TPR scenarios. Although methods like 'BERT' achieved relatively high OOD F1 (\>0.95), their TPR at 0.1% TPR was substantially reduced, suggesting that their score distributions are unsuitable for effective classification under strict low TPR thresholds.

**Performance Across Different Held-Out Families:** As presented in the Table [$$tab:meld_family_f1$$](#tab:meld_family_f1){reference-type="ref" reference="tab:meld_family_f1"}, MELD-L15's OOD F1 scores across the eight held-out families ranged from 0.9773 to 0.9915, with an average of 0.9845 and a slight standard deviation, indicating low dependence on specific family types and stable detection performance.

::: tblr
width = , colspec = X$$1.5, l$$ X$$1.2, c$$, row1 = font=, row9 = font=, Family & OOD F1\
AgentTesla & 0.9883\
AsyncRAT & 0.9758\
Formbook & 0.9911\
LummaStealer & 0.9868\
MassLogger & 0.9774\
RemcosRAT & 0.9915\
SnakeKeylogger & 0.9877\
Stealc & **0.9773\
Average & **0.9845\****
:::

In summary, MELD-L15 exhibits the smallest performance drop in F1 and AUROC under Family-OOD shift, maintains high detection rates under low FPR constraints (especially 0.1% FPR), and demonstrates stable performance across diverse unseen malware families. These results indicate that MELD exhibits strong robustness in generalizing to unseen malware families.

To deconstruct the performance sources of MELD, we conducted a series of systematic ablation experiments on the time-OOD dataset using Layer 15. By systematically removing or modifying specific information elements in the input text, we quantified the contribution of each component. The variants are summarized into three core themes: the importance of semantic content, the value of structural information, and the identification of noise elements. As presented in Table [$$tab:variant_ablation_f1$$](#tab:variant_ablation_f1){reference-type="ref" reference="tab:variant_ablation_f1"}, MELD's performance primarily stems from understanding the core semantic content of behavioral logs, while structural information plays a crucial auxiliary role. In contrast, most metadata and formatting details have minor effects, and some even constitute negligible noise.

::: tblr
width = , colspec = X$$1.0, l$$ X$$2.5, l$$ X$$0.9, c$$ X$$1.2, c$$, row1 = font=, Category & Variant & F1 Score & $\Delta$F1 (vs. Baseline)\
**Baseline** & `baseline` (full model) & **0.981** & **--**\
**Semantic Content** & `minimal_structure` (remove most content) & 0.737 & **-24.4%**\
& `content_only` (keep raw text only) & 0.854 & **-12.7%**\
**Structural Information** & `no_process_tree` (remove process tree) & 0.970 & -1.1%\
& `flatten` (remove hierarchy/indentation) & 0.970 & -1.1%\
& `plain` (remove Markdown formatting) & 0.976 & -0.5%\
**Noise / Metadata** & `no_numbers` (remove all numbers) & **0.986** & **+0.5%**\
& `no_timestamps` (remove timestamps) & 0.984 & +0.3%\
& `no_hashes` (remove hashes) & 0.979 & -0.2%\
:::

**1. Critical Role of Semantic Content:** As shown in Table [$$tab:variant_ablation_f1$$](#tab:variant_ablation_f1){reference-type="ref" reference="tab:variant_ablation_f1"}, removing core semantic content severely degraded performance. When input was reduced to `minimal_structure` with very little structure and content, F1 plummeted to 0.737, a drop of **24.4 percentage points** from the baseline. Similarly, keeping only raw text content while removing all designed structural markers (`content_only`) also caused a significant drop to 0.854 (**-12.7%**). These experiments strongly confirm that the foundation of MELD's performance is the provided, context-rich, structured behavioral logs, not simple keyword matching.

**2. Auxiliary Value of Structural Information:** Although semantic content is core, structural information plays an indispensable auxiliary role. Removing the process tree representing process hierarchy (`no_process_tree`) or text indentation (`flatten`) each caused a performance drop of approximately **1.1%**. Even just removing Markdown formatting (e.g., `###` headers, list markers) resulted in a 0.5% performance loss. This more accurate judgments.

**3. Identifying and Removing Noise:** A key finding is that removing specific information can enhance performance. The `no_numbers` variant (removing all numbers) achieved an F1 score of **0.986**, **0.5% higher** than the baseline. This suggests that numbers in reports (e.g., PIDs, handle values, memory addresses) act as random noise for the model; removing them helps the model focus on more generalizable behavioral patterns. Similarly, eliminating instance-specific information like timestamps (`no_timestamps`) and hashes (`no_hashes`) had a negligible impact on performance. This demonstrates MELD's robustness---it does not overfit to these details that vary easily between samples.

We also tested whether the model learned the simplistic shortcut \"more complex reports are more likely malicious.\" By training on a perfectly complexity-balanced dataset, the model's F1 score showed only a **minor improvement of 0.2%** (from 0.981 to 0.983). This indicates that MELD has very low dependence on superficial features, such as report complexity; its decisions are primarily based on a deep understanding of behavioral semantics.

In summary, our ablation study systematically reveals the intrinsic drivers of MELD's performance. Its detection capability is mainly attributed to the **deep understanding of core behavioral semantics within structured text**. Structural information plays a key auxiliary role, while the model is insensitive to instance-specific noise (e.g., numbers) and exhibits high robustness to potential \"shortcut features\" (e.g., report complexity). These findings collectively validate the rationality and effectiveness of our method design.

To assess the model's dependence on the non-semantic feature of report complexity, we designed three experiments. These aim to quantify the likelihood of the model using complexity as a \"shortcut feature\" and test its robustness in this regard. Experimental data show that the model's predictions are primarily based on the semantic content of reports. Although slight sensitivity to complexity exists, it does not lead to significant performance degradation in adversarial tests. We support this conclusion through complexity evasion attacks, cross-complexity testing, and complexity-balanced training. Key data is summarized in Table [$$tab:complexity_impact$$](#tab:complexity_impact){reference-type="ref" reference="tab:complexity_impact"}.

::: tblr
width = , colspec = X$$2, l$$ X$$1.2, c$$ X$$1, c$$, row1 = font=, Scenario & Metric & Result\
**Baseline (Orig. Training)** & Macro F1 & 0.9810\
**1. Evasion Attack** & Post-Attack F1 & 0.9810\
& Evasion Success & 2.4%\
**2. Cross-Complexity** & Accuracy (Mal.+Simple) & 96.8%\
& Accuracy (Ben.+Complex) & 94.8%\
**3. Balanced Training** & Macro F1 (after) & 0.9830\
& $\Delta$ F1 & +0.0020\
:::

- **Resistance to Evasion Attacks:** In complexity evasion attacks, we simplified the report format of malicious samples to test if the model would misclassify them as benign. The model's Macro F1 score **remained unchanged** post-attack (stable at 0.9810). At the individual sample level, only **2.4%** of malicious samples successfully evaded detection this way. This indicates that merely reducing report complexity is insufficient to evade the model's detection effectively.

- **Content-Format Decoupling Analysis:** Cross-complexity testing directly measures the respective influence of content and format.

  - When malicious content was presented in a simple format, the model still achieved an identification accuracy of **96.8%**. This shows that even without complex structural signals, the model can effectively recognize malicious behavior from semantic content.

  - When benign content was presented in a complex format, accuracy decreased to **94.8%**. This means 5.2% of benign samples were misclassified as malicious due to their complex format, quantitatively confirming the model's slight sensitivity to report complexity.

- **Effect of Balanced Training:** By retraining the model on a dataset where the complexity distribution of benign and malicious samples was balanced, the Macro F1 score increased from 0.9810 to 0.9830, a **gain of 0.0020**. This minor performance improvement further corroborates the existence of a slight complexity bias in the original model, but also indicates that this bias has a limited impact on overall performance.

Integrating the above experiments, the following objective conclusion can be drawn: MELD's predictive capability primarily stems from analyzing behavioral semantics in reports. Experimental data confirm a slight sensitivity to report complexity, resulting in a small increase in false positives when processing benign samples wrapped in complex formats. However, this sensitivity does not constitute a significant weakness, as targeted evasion attacks have a low success rate (2.4%), and the model's overall performance remains unaffected. Therefore, the model can be considered reasonably robust against such non-semantic shortcut features.

# Discussion

This study evaluates the approach on Windows PE samples and corresponding dynamic behavior reports. Since MELD operates on semantic text, the method can in principle be extended to other security tasks, such as phishing detection, malicious URL/domain identification, and AIGC content analysis.

The results indicate that intermediate layers of dense Transformers often achieve a favorable balance between performance and efficiency. However, the optimal layer may vary depending on the model architecture, vocabulary, or training corpus. The applicability of this observation to architectures such as Llama and Gemma requires further validation. For sparse architectures (e.g., MoE), the quality of representation may depend on routing mechanisms, and future work could investigate whether a subset of experts consistently captures security-relevant semantics.

This study adopts the strategy of freezing the backbone and training a linear probe. Fine-tuning an independent lightweight feature extractor may yield better results, but this direction has not yet been explored in this work.

# Conclusion

This work presents MELD, a framework that combines log textualization, frozen LLM-based hierarchical feature extraction, and adaptive layer selection to achieve robust malware detection under temporal and family drift. Experiments show that intermediate layers, particularly Layer 15, provide the best balance between discriminative power and stability, sustaining strong performance under strict low false positive constraints. While challenges remain regarding inference latency, platform scope, and binary-only evaluation, our findings demonstrate that intermediate representations can effectively mitigate concept drift, delivering stable and reliable detection for security operations in evolving threat environments. We thank the anonymous reviewers for their helpful feedback and suggestions. This work benefited from discussions with several colleagues and community members. To preserve anonymity, we will acknowledge them in the camera-ready version. We also appreciate access to computational resources and publicly available datasets. Details and citations will be added after the review process is complete. Ethical approvals, coordinated disclosure timelines, and funding acknowledgments will be provided in the camera-ready version to avoid deanonymization. This work was supported by funding from the relevant research projects.

# Ethics Considerations {#ethics-considerations .unnumbered}

Our research adheres to established ethical guidelines for cybersecurity research. All 26,166 malware samples were obtained from MalwareBazaar, a public threat intelligence platform, and analyzed exclusively within isolated CAPE Sandbox environments to prevent propagation. We utilize Qwen3-0.6B as a frozen feature extractor, acknowledging potential biases while emphasizing our focus on behavioral analysis rather than content generation. Our open-source dataset releases only behavioral logs and metadata (excluding executable binaries), accompanied by clear defensive-use guidelines. While our layer-selection methodology could theoretically inform evasion attempts, we believe the defensive benefits significantly outweigh risks, as MELD focuses on high-level semantic behaviors rather than exploitable patterns. Our work directly addresses concept drift in malware detection, providing practical guidance for building resilient security systems that benefit organizations facing evolving threats. We affirm compliance with institutional guidelines and established principles for responsible cybersecurity research.

# Open Science {#open-science .unnumbered}

In accordance with the principles of open science, we commit to making our research fully reproducible. All artifacts are open-sourced at <https://github.com/MeldProject/MELD>, and the dataset is available at <https://huggingface.co/datasets/MeldProject/MELD-DS-448>. For convenient sample management, the complementary sample management system has also been open-sourced, with the code available at <https://github.com/meld-project/SampleFarm>.

Our research artifact includes the following key components:

1.  The MELD-DS-448 dataset and generation tools, which include the complete dataset used in our evaluation in Section 6, comprising 26,166 malicious samples.

2.  The SampleFarm open source sample management system is released under the CC BY-NC-SA 4.0 license, which was built and used for dataset creation and management in Appendix B.

3.  Full source code of the MELD Framework and experimental reproduction package are released under the CC BY-NC-SA 4.0 license, which include not only the complete implementation of the core three-stage MELD pipeline (textualization, feature extraction, layer selection) but also deterministic data partitioning scripts for generating the exact time-OOD and family-OOD splits used, the trained lightweight classifiers and final configurations, and all necessary scripts to reproduce every table and figure presented in this paper, with fixed random seeds (seed=42) and pinned dependencies to ensure full research reproducibility.

[]{#apx:bltd label="apx:bltd"}

This appendix describes the protocol for converting CAPE Sandbox JSON behavioral reports into structured Markdown text format, a critical component of the MELD system's data preprocessing pipeline. This transformation of raw dynamic analysis results into standardized textual representations enables machine learning-based malware analysis by integrating threat detection mechanisms leveraging 21 critical Windows APIs and 84 sensitive behavioral patterns, providing semantically rich input for downstream family classification and out-of-distribution detection tasks.

The standardized output consists of seven mandatory sections:

**1. Sample Information** presents static properties including cryptographic hashes (SHA256, MD5, SHA1), file size, type classification, and compilation timestamp. For self-extracting or embedded files, this section enumerates components with their properties and aggregated statistics.

**2. Process Behavior Analysis** visualizes execution hierarchies through ASCII-rendered process trees, displaying parent-child relationships, process identifiers, truncated command-line arguments, and API call statistics. The tree depth metric provides insight into process spawning complexity.

**3. File and Registry Details** categorizes file system and registry interactions by operation type (create, read, write, delete, open). File paths and registry keys are grouped with occurrence counts, using intelligent truncation to preserve filename visibility while managing path length. Registry value modifications include both key paths and associated data, with binary content appropriately encoded.

**4. Classified System Operations** represents the core analytical value, categorizing detected behaviors as \"Potentially Suspicious Behaviors\" or \"Notable Benign Behaviors\" based on pattern matching. Each identified pattern includes MITRE ATT&CK classification, detailed description, affected resources, source process attribution, and triggering API calls.

**5. Network Activity Analysis** presents communication behaviors in tabular format, including DNS queries (server addresses and resolved domains), TCP connections (port-service mappings), and HTTP requests (methods, hosts, URIs, and user agents). Internal sandbox communications are filtered to focus on external network interactions.

**6. Static API Analysis** filters the import table to highlight security-relevant APIs, providing module associations and functional descriptions. This static view complements dynamic behavioral observations from runtime monitoring.

**7. Selected API Behavior Analysis** focuses on runtime invocations of the 21 predefined critical APIs, presenting call frequencies, process associations, and threat assessments based on API categories and combinations.

To illustrate the complexity and value of the conversion process, we provide a specific input--output comparison. A typical sample entry from the original CAPE JSON is as follows:

``` {.bash language="bash"}
{
        "target": {
            "file": {
                "sha256": "d6df64c5e75dc8615436
                6f68d15966d7a344531b963cb53fb5e
                aa5f43c88a317",
                "size": 2764,
                "type": "PE32+ executable(DLL)",
                "pe": {"timestamp": "1970-01-01 00:00:00"}
            }
        },
        "behavior": {
            "processes": [{
                "process_name": "rundll32.exe",
                "process_id": 3464,
                "calls": [{"api": "CreateFileW", "arguments": [...]}]
            }]
        }
    }
```

After being processed by the converter, the generated Markdown report snippet is presented in a structured text format as follows.:

``` {.bash language="bash"}
Sample ID: d6df64c5e75dc86154366f68d15966d7a
    344531b963cb53fb5eaa5f43c88a317
    
    ## Sample Information
    - SHA256 Hash: `d6df64c5e75dc86154366f68d159
    66d7a344531b963cb53fb5eaa5f43c88a317`
    - File Size: 2.7KB
    - File Type: PE32+ executable (DLL)
    - Compile time: 1970-01-01 00:00:00
    
    ## Process Behavior Analysis
    Process Count: 1 Tree Depth: 2
    
    ### Process Execution Tree (ASCII)
    *rundll32.exe [PID=3464]
        CMD: "C:\Windows\sysnative\rundll32.exe" 
        "C:\Users\admin\AppData\Local\Temp..."
        INFO: API calls=68
```

This conversion not only achieves format standardization, but more importantly, through intelligent parsing and semantic understanding, transforms the original technical data into analysis-friendly structured text, providing high-quality input features for machine learning models.

The integrated threat detection capability relies on two complementary knowledge sources: a curated set of critical APIs and an extensive pattern library for behavioral classification.

The 21 critical APIs were selected based on their prevalence in malicious software and potential for system manipulation (Table [$$tab:critical-apis$$](#tab:critical-apis){reference-type="ref" reference="tab:critical-apis"}).

::: table*
  **API Function**     **Category**      **Risk**   **MITRE**     **Score** **Description**
  -------------------- ----------------- ---------- ----------- ----------- ------------------------------------
  CreateProcessW       Process Control   High       T1059               8.5 Create new process
  VirtualAllocEx       Memory Mgmt       High       T1055               9.0 Allocate memory in other processes
  WriteProcessMemory   Memory Mgmt       High       T1055               9.2 Write to other process memory
  CreateRemoteThread   Thread Control    High       T1055               9.1 Create thread in other processes
  SetWindowsHookExW    System Hook       High       T1055.001           8.7 Install system hook
  LoadLibraryW         Module Loading    Medium     T1055.001           7.5 Dynamically load DLL
  GetProcAddress       Module Mgmt       Medium     T1027.007           7.0 Get function address
  RegSetValueExW       Registry Op       Medium     T1547.001           7.8 Set registry value
  CreateFileW          File Operation    Medium     T1005               6.5 Create or open file
  WriteFile            File Operation    Medium     T1005               6.8 Write file data
  CryptEncrypt         Encryption        High       T1486               8.9 Encrypt data
  InternetOpenW        Network Comm      Medium     T1071.001           7.2 Initialize WinINet
  InternetOpenUrlW     Network Comm      Medium     T1071.001           7.6 Open network URL
  HttpSendRequestW     Network Comm      Medium     T1071.001           7.4 Send HTTP request
  WSAStartup           Network Comm      Medium     T1071               6.8 Initialize Winsock
  socket               Network Comm      Medium     T1071               6.9 Create socket
  connect              Network Comm      Medium     T1071               7.1 Establish connection
  ShellExecuteW        Process Control   High       T1059               8.3 Execute program
  WinExec              Process Control   High       T1059               8.1 Execute program
  GetTempPathW         File Operation    Low        T1005               5.5 Get temp directory
  CreateMutexW         Synchronization   Low        T1497               5.8 Create mutex object
:::

The 84 behavioral patterns are organized according to MITRE ATT&CK tactics. Table [$$tab:pattern-distribution$$](#tab:pattern-distribution){reference-type="ref" reference="tab:pattern-distribution"} summarizes the pattern distribution across threat categories and operation types.

::: table*
  **MITRE Tactic**    **Registry**   **File**   **Total**                 **Key Detection Targets** 
  ------------------- -------------- ---------- ----------- --------------------------------------- --
  Persistence         15             8          23                Run keys, services, COM hijacking 
  Defense Evasion     12             10         22                   Log deletion, policy tampering 
  Credential Access   3              4          7                 SAM/SECURITY hives, LSA injection 
  Discovery           8              6          14            Service enumeration, system profiling 
  Execution           0              8          8                    Script creation, payload drops 
  Lateral Movement    0              1          1                   Shared directory file placement 
  **Total**           **38**         **37**     **75**                   **Six primary categories** 
:::

Table [$$tab:pattern-examples-p$$](#tab:pattern-examples-p){reference-type="ref" reference="tab:pattern-examples-p"} provides representative examples of high-priority detection patterns.

::: table*
  **Type**         **Target**   **Regular Expression**                                    **Category**      **Description**
  ---------------- ------------ --------------------------------------------------------- ----------------- ----------------------
  Registry Write   Run Keys     `\\Software\\Microsoft\\Windo- ws\\CurrentVersion\\Run`   Persistence       Startup entry
  Registry Write   Services     `\\System\\CurrentControlSet \\Services\\`                Persistence       Service registration
  File Write       Startup      `\\StartMenu\\Programs\\Start- up\\`                      Persistence       Startup deployment
  File Write       Hosts        `\\drivers\\etc\\hosts$`                                  Defense Evasion   DNS redirection
  File Delete      Logs         `\\.(log|evtx)$`                                          Defense Evasion   Evidence destruction
:::

The dataset manifest file contains the following fields:

- `sha256`: SHA-256 hash value of the sample (unique identifier)

- `label`: Sample label (all marked as 'malicious')

- `size_bytes`: File size in bytes

- `first_seen`: First discovery timestamp

- `family`: Malware family name

- `family_id`: Family ID number

MELD-DS-448 contains 26,166 malicious samples from 448 malware families (with an additional 4,673 unclassified samples), exhibiting typical long-tail distribution characteristics, as shown in Table [$$tab:MELD-DS$$](#tab:MELD-DS){reference-type="ref" reference="tab:MELD-DS"}.

::: table*
  Family Size                 Family Count   Sample Coverage           Representative Families
  --------------------------- -------------- ----------------- ----------------------------------------
  Singleton ($n=1$)           160 (35.7%)    0.6%                                 \-
  Small ($n \leq 5$)          290 (64.7%)    2.1%                                 \-
  Medium ($6 \leq n < 100$)   122 (27.2%)    12.3%                       AsyncRAT, MassLogger
  Large ($n \geq 100$)        36 (8.0%)      67.8%              LummaStealer (2,966), Formbook (2,091)
:::

Detailed distribution of top 10 families: LummaStealer (11.3%), Formbook (8.0%), SnakeKeylogger (4.0%), AgentTesla (3.8%), AsyncRAT (2.9%), MassLogger (2.7%), RemcosRAT (2.5%), DCRat (2.2%), GuLoader (2.0%), Amadey (1.9%).

::: table*
  Period      Sample Count     New Families   Extinct Families   Activity Indicator
  ----------- ---------------- -------------- ------------------ ------------------------
  2020-2023   834 (3.2%)       4              0                  Early Collection Phase
  2024        5,146 (19.7%)    178            1                  Rapid Growth Phase
  2025        20,186 (77.1%)   266            43                 Main Collection Phase
:::

Temporal evolution characteristics is shown in Table [$$tab:tec$$](#tab:tec){reference-type="ref" reference="tab:tec"}.

Our data processing pipeline work as: Sample Collection $\to$ SHA-256 Deduplication $\to$ CAPE Sandbox Analysis (120s) $\to$ Data Validation $\to$ Format Conversion $\to$ Quality Control.

**CAPE JSON Report Structure**:

- `behavior`: Process behavior analysis

  - `processes`: Process list containing API call sequences, file activities, environment variables

  - `processtree`: Process tree structure

  - `summary`: Behavior summary and anomaly detection

- `network`: Network communication analysis

  - `dns`: DNS query records

  - `http`: HTTP requests and responses

  - `tcp/udp`: TCP/UDP connection information

  - `hosts/domains`: Accessed hosts and domains

- `signatures`: Malicious behavior signature matching results

- `CAPE`: Configuration extraction and payload analysis

- `info`: Basic sample information (file type, size, hash, etc.)

- `target`: Analysis target information

- `procmemory`: Process memory dumps and string extraction

**Structured Markdown Analysis Report Format** :

``` {.bash language="bash"}
Sample ID: [sha256_hash]

## Sample Information
### File Information
- **SHA256 Hash**: `[hash]`
- **File Size**: [size]
- **File Type**: [type]
- **Compile time**: [timestamp]

## Process Behavior Analysis
Process Count: [count] Tree Depth: [depth]

### Process Execution Tree (ASCII)
[Process tree visualization showing PID, command line, API call counts]

## File and Registry Details
[File operations and registry modification details]
```

**API Sequence Format** (Excel/XLSX):

- `apicall`: API function name

- `pid`: Process ID

- `category`: API category (system, threading, network, etc.)

- `args`: Parameter list (JSON format)

- `return`: Return value

- `timestamp`: Call timestamp

**Backend Services (Rust)**:

- Asynchronous Task Scheduler: High-concurrency task management based on Tokio

- Storage Abstraction Layer: Dual-layer architecture with MinIO object storage and PostgreSQL metadata

- API Gateway: RESTful interfaces with WebSocket real-time messaging

**Analysis Engine Integration**:

- CAPE Interface: Batch submission, status polling, report retrieval

- CFG Service: IDA Pro automated disassembly with Palmtree semantic embedding

**SampleFarm follows modern microservices architecture with clear separation of module responsibilities**:

``` {.bash language="bash"}
SampleFarm/
|-- backend/           # Rust backend API server
|-- frontend/          # Next.js Web interface
|-- client/            # Python batch upload tool
|-- cfg/               # CFG extraction and embedding service
`-- database/          # PostgreSQL database scripts
```

**1. Prerequisites**

- Docker and Docker Compose

- PostgreSQL 14+

- MinIO or S3-compatible storage

- **CFG Analysis Features** (Optional):

  - NVIDIA GPU with CUDA support

  - IDA Pro Linux license (commercial software)

  - At least 4GB GPU memory

**2. Clone Repository**

``` {.bash language="bash"}
git clone https://github.com/meld-project/SampleFarm.git
cd samplefarm
```

**3. Environment Configuration**

``` {.bash language="bash"}
# Copy configuration templates
cp backend/config.example.toml backend/config.toml
cp frontend/env.example frontend/.env.local

# Edit configuration files
```

**4. Database Initialization**

``` {.bash language="bash"}
# Run database initialization script
psql -h localhost -U samplefarm_user -d samplefarm -f database/deploy.sql
```

**5. Service Launch**

``` {.bash language="bash"}
# Launch all services using Docker Compose
docker-compose up -d

# Or launch services individually for development
cd backend && cargo run
cd frontend && npm run dev
```

**6. Application Access**

- Web Interface: <http://localhost:3000>

- API Documentation: <http://localhost:8080/swagger-ui/>

- Health Check: <http://localhost:8080/health>

- CFG Service: <http://localhost:17777>

[]{#sec:appendix_a label="sec:appendix_a"}

This appendix reports an empirical analysis of LLMs used directly for malware binary classification on 11,690 dynamic-behavior samples (balanced: 5,845 malicious / 5,845 benign), converted from CAPE Sandbox reports to markdown. We evaluate prompt-based and fine-tuned variants of GPT-4o-mini, Mistral (24B), Gemma3 (24B), and Qwen3 (0.6B), and measure F1/Precision/Recall/Accuracy and the positive prediction rate (PPR).

:::: table*
::: tblr
width = , colspec = X$$1.3,l$$ X$$1.1,l$$ X$$0.7,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.9,c$$, row1 = font= Model & Method & F1 & Prec & Rec & Acc & FP & FN & PPR\
GPT-4o-mini & Prompt & 0.712 & 0.568 & 0.954 & 0.614 & 4237 & 270 & 83.9%\
Mistral (24B) & Prompt & 0.690 & 0.534 & 0.975 & 0.562 & 4973 & 145 & 91.3%\
Gemma3 (24B) & Prompt & 0.621 & 0.512 & 0.789 & 0.519 & 4392 & 1233 & 77.0%\
Qwen3 (0.6B) & Prompt & 0.491 & 0.785 & 0.357 & 0.630 & 570 & 3758 & 22.7%\
Qwen3 (0.6B) & Fine-tuned & 0.272 & 0.557 & 0.180 & 0.518 & 836 & 4793 & 16.2%\
:::
::::

Findings: (1) Despite moderate F1 scores, LLMs exhibit extreme PPR variance from 16.2% to 91.3% on a perfectly balanced set (ideal 50%), indicating unstable decision boundaries. (2) Fine-tuning Qwen3 degrades both recall (35.7% $\rightarrow$ 18.0%) and F1 (0.491 $\rightarrow$ 0.272), consistent with decision-threshold drift and prototype/canonical-cluster mismatch. These results suggest that generative LLMs are better suited for feature engineering and interpretation rather than direct binary classification under strict deployment constraints.

This appendix presents a concise summary of extended experimental results in a note-style format. Tables are simplified and accompanied by brief interpretations.

Table [$$tab:time_ood_split$$](#tab:time_ood_split){reference-type="ref" reference="tab:time_ood_split"} shown time-OOD evaluates temporal generalization, while Family-OOD assesses generalization to unseen families using Leave-One-Family-Out (LOFO).

[]{#tab:time_ood_split label="tab:time_ood_split"}

::: tblr
width = , colspec = X$$l,m$$ X$$c,m$$ X$$c,m$$ X$$c,m$$ X$$l,m$$, row1 = font=, Subset & Mal & Ben & Total & Usage\
Train & 12,602 & 12,602 & 25,204 & Training\
Gap & 2,464 & 0 & 2,464 & Skipped\
Test & 5,369 & 5,369 & 10,738 & OOD Evaluation\
:::

Note: A balanced 1:1 sampling strategy is employed. A one-month gap is withheld to prevent temporal leakage.

[]{#tab:family_ood_split label="tab:family_ood_split"}

::: tblr
width = , colspec = X$$0.6,l$$ X$$1.2,l$$ X$$1,l$$ X$$1,c$$ X$$1,c$$ X$$1,c$$, row1 = font=, Fold & OOD Family & Train & Val & OOD Test & Ben Test\
& Lumma & 6,876 & 1,712 & 1,814 & 2,540\
2 & Form & 7,632 & 1,900 & 1,342 & 1,897\
3 & Snake & 8,828 & 2,198 & 595 & 892\
4 & Tesla & 8,860 & 2,206 & 575 & 861\
5 & Async & 8,940 & 2,228 & 524 & 652\
6 & Mass & 9,028 & 2,250 & 469 & 605\
7 & Stealc & 9,126 & 2,274 & 408 & 462\
8 & Remcos & 9,170 & 2,284 & 381 & 571\
:::

Note: Each fold excludes the target family from in-distribution data. Dataset scales are comparable across folds.

Key configurations for each baseline method under a unified experimental setup are summarized below.

[]{#tab:baseline_configs label="tab:baseline_configs"}

::: tblr
width = , colspec = X$$l$$ X$$l$$ X$$l$$, row1 = font=, Method & Core Parameters & Configuration\
MELD & Qwen3-0.6B, L15 & AdamW, LR=5e-5, B=16\
TFIDF-W & maxf=50k, ngram 1--3 & C=1.0\
TFIDF-C & maxf=50k, ngram 3--5 & C=1.0\
BERT & base-uncased, len=512, frozen & LR=2e-5, epochs=3\
BGE & bge-base, len=512, frozen & LR=1e-3, B=32\
W2V & dim=300, window 5, CBOW & epochs=10, C=1.0\
LSTM & hidden=128, layers=2, dropout=0.5 & LR=1e-3, epochs=5\
API2V & dim=128, walk=80, n=10 & window=10, epochs=5\
DA-CFG & hidden=256, GCN, mean & epochs=5\
:::

Note: All methods use the same data splits. No external data is utilized.

[]{#tab:layer_performance11 label="tab:layer_performance11"}

::: tblr
width = , colspec = X$$1, l$$ X$$3, l$$ , Aspect & Finding\
Best Layer & Layer L15 achieves the highest Macro-F1 (approx. 99.5%) with lower computational cost compared to full-depth models.\
Early Exit & Mid-layer early exit reduces FLOPs (approx. 46%) and inference time (approx. 32%) while maintaining near-peak accuracy.\
:::

Interpretation: Middle layers provide an optimal balance between performance and efficiency. The deepest layers may over-abstract features for this task.

:::: table*
[]{#tab:per_family_detailed_metrics label="tab:per_family_detailed_metrics"}

::: tblr
width = , colspec = X$$l$$ X$$c$$ X$$c$$ X$$c$$ X$$c$$ X$$c$$ X$$c$$ row1 = font=, Family & & &\
& ID & OOD & ID & OOD & ID & OOD\
AgentTesla & 0.9939 & 0.9954 & 0.9998 & 1.0000 & 0.9957 & 1.0000\
AsyncRAT & 0.9954 & 0.9952 & 0.9999 & 0.9990 & 0.9978 & 0.9844\
Formbook & 0.9918 & 0.9945 & 0.9998 & 1.0000 & 0.9972 & 1.0000\
LummaStealer & 0.9972 & 0.9906 & 1.0000 & 0.9996 & 0.9988 & 0.9917\
:::
::::

[]{#tab:per_family_f1_tpr label="tab:per_family_f1_tpr"}

::: tblr
width = , colspec = X$$1.3,l$$ X$$0.9,l$$ X$$0.9,c$$ X$$1.1,c$$ X$$1.1,c$$, row1 = font=, Family & ID F1 & OOD F1 & ID TPR@0.1% & OOD TPR@0.1%\
AgentTesla & 0.9939 & 0.9883 & 0.9725 & 0.9929\
AsyncRAT & 0.9954 & 0.9758 & 0.9834 & 0.9531\
Formbook & 0.9917 & 0.9911 & 0.9762 & 0.9945\
LummaStealer & 0.9971 & 0.9868 & 0.9951 & 0.9587\
:::

Interpretation: OOD F1 scores show only minor degradation. TPR@0.1% remains high for most families, with larger drops observed in more challenging cases such as AsyncRAT and LummaStealer.

::: tblr
width = , colspec = X$$1.3,l$$ X$$0.9,l$$ X$$0.9,c$$ X$$0.9,c$$ X$$0.9,c$$, row1 = font= Family & ID Precision & OOD Precision & ID Recall & OOD Recall\
AgentTesla & 0.9939 & 0.9810 & 0.9938 & 0.9959\
AsyncRAT & 0.9954 & 0.9658 & 0.9954 & 0.9864\
Formbook & 0.9917 & 0.9858 & 0.9916 & 0.9966\
LummaStealer & 0.9972 & 0.9914 & 0.9971 & 0.9824\
:::

Interpretation: OOD precision tends to decrease slightly, while recall remains high or increases, indicating a marginally more aggressive decision boundary on unseen families.

Interpretation: Accuracy, AUROC, and AUPR are saturated across families. TPR@1% is near perfect for most, confirming robust low-FPR performance, with minor degradation observed in a few families.

**Access Methods**: The code repository is [meld-release](https://github.com/meld-project/meld-release), the dataset is [MELD-DS-448](https://huggingface.co/datasets/MeldProject/MELD-DS-448), and the pre-trained model Qwen3-0.6B is automatically downloaded by the code.

**Hardware Dependencies**: CPU recommendation: Intel(R) Xeon(R) Silver 4210R @2.40GHz or equivalent performance; GPU recommendation: NVIDIA RTX 3080/4080 (12GB+, CUDA compatible); Memory: 32GB (64GB recommended for large-scale experiments); Storage: at least 700GB to accommodate data and models.

**Software Dependencies**: Tested on Ubuntu 22.04 LTS with Python 3.13+ (Ubuntu 24.04 LTS and higher stable versions, as well as macOS, are also compatible). Main components include:

- Python 3.13+

- PyTorch 2.8.0 (CUDA 12.8+)

- Transformers 4.55.4

- HuggingFace Hub 0.34.4

- Tokenizers 0.21.4

- SentencePiece 0.2.1

- UV (latest version)

- Scientific computing libraries: NumPy 2.3.2, Pandas 2.3.2, Scikit-learn 1.7.1, SciPy 1.16.1

- DuckDB 1.3.2

``` {.bash language="bash"}
# 1. Install UV package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clone repository and sync dependencies
git clone https://github.com/meld-project/meld-release
cd meld-release
uv sync

# 3. Verify environment configuration
uv run python -c "import torch, transformers; print('Environment configured successfully')"
```

After completing the environment setup, execute in the following order:

1.  **Model Preparation**: Automatically download Qwen3-0.6B, approximately 1.2GB

2.  **Data Preprocessing**: Obtain from HuggingFace and convert to required format

3.  **System Verification**: Run integrity check scripts

4.  **Experiment Execution**: Run Time-OOD and Family-OOD detection sequentially

5.  **Results Analysis**: Generate metrics and visualizations

Detailed commands and parameters are available in `Experiment.md`.

![LLama2-7B vs Qwen3-0.6B](pdfs/11111111111111111111111.png){#fig:lla vs qwen width="\\textwidth"}

- **(C1)** The system can extract semantic features from malware behavior reports and generate high-quality representation vectors using Qwen3-0.6B (verified by E1, E2)

- **(C2)** Traditional methods show significant performance degradation in OOD scenarios, while MELD can effectively detect temporal out-of-distribution and family out-of-distribution samples (verified by E3, E4)

- **(C3)** The code can reproduce the complete workflow described in the paper, training and evaluating OOD detection models and generating the metrics reported in the paper (verified by E5, E6)

- **(C4)** The system possesses scalability and robustness, capable of processing large-scale data and outputting detailed analysis reports (verified by E7)

Please verify the above claims through the following experiments. Specific commands should follow `Experiment.md`.

**Objective**: Verify environment and Qwen3-0.6B loading

**Operation**: Run environment detection scripts to confirm PyTorch/CUDA and model files

**Verification Points**: Dependencies correctly installed, model can be properly initialized

**Objective**: Verify the complete pipeline from CAPE reports to vector representations

**Operation**: Run system verification scripts covering the extraction pipeline

**Verification Points**: Can process CAPE reports and generate valid high-dimensional vectors

**Objective**: Evaluate generalization across temporal periods

**Operation**: Run time-OOD with temporal train/test splits

**Verification Points**: Report AUROC, AUPR, F1, and other temporal OOD metrics

**Objective**: Evaluate detection capability on unseen families

**Operation**: Run Family-OOD using single families as test sets

**Verification Points**: Detection effectiveness and robustness on completely new families

**Objective**: Generate comprehensive comparison across 8 major families

**Operation**: Run batch Family-OOD and aggregate statistics

**Verification Points**: Obtain metrics and statistics consistent with paper tables/figures

**Objective**: Optimize OOD detection based on hierarchical feature selection and layer ensemble

**Operation**: Run `src/meld/ood_eval.py`, first automatically select the best intermediate layer (LEC+PLR) based on Macro-F1 on ID train/val sets, then compute MSP/Energy/Mahalanobis scores (including PCA and layer ensemble within specified layer ranges), and perform threshold calibration using TPR@95% or maximum F1 on validation sets

**Verification Points**: Report AUROC, AUPR, FPR@95TPR, F1, and other metrics on test sets

**Objective**: Verify stability under different data scales and configurations

**Operation**: Compare results by changing sample sizes and other settings

**Verification Points**: Result consistency and reliability across different scale scenarios

Quick verification: approximately 2 hours (E1/E2/E4 single family); Complete reproduction: approximately 6--8 hours (including all batch experiments); Minimal verification: approximately 1 hour (system functionality only).

The data pipeline follows \"CAPE JSON → Structured Markdown → Semantic Vectors\". Feature extraction employs Qwen3-0.6B, OOD detection covers temporal and family dimensions, and evaluation integrates multiple metrics including AUROC, AUPR, and F1.

#### Data Preparation

The repository includes sample data for quick experiments (approximately 25GB when extracted); CAPE JSON files need to be extracted according to specified directory structure; malicious samples are grouped by family, benign samples are placed flat; data conversion stage requires approximately 700GB disk space.

#### Model Configuration

Qwen3-0.6B is automatically downloaded on first run (approximately 1.2GB); CUDA 12.8+ is recommended for optimal performance.

#### Experiment Execution

GPU is recommended for batch experiments; `--max_samples` is convenient for quick verification; complete experiments should be executed in stages (6--8 hours).

#### Result Verification

JSON contains detailed numerical values, Markdown provides visualizations, and summary reports support multi-family comparisons.

::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::: {#refs .references .csl-bib-body entry-spacing="0"}
::: {#ref-cozzi2023sok .csl-entry}
[1. ]{.csl-left-margin}[A. Cozzi, M. Nisi, and A. Continella, [SoK: A critical assessment of endpoint security](https://www.ndss-symposium.org/wp-content/uploads/2023/02/ndss2023_sok32_paper.pdf), *Network and distributed system security symposium (NDSS)*, 2023]{.csl-right-inline}
:::

::: {#ref-cho2024dtime .csl-entry}
[2. ]{.csl-left-margin}[K.-R. Cho, H.-K. Lee, D.-H. Kim, and E.-S. Cho, [D-TIME: Distributed threadless independent malware execution for runtime obfuscation](https://www.ndss-symposium.org/ndss2024/papers/ndss2024_f1068_paper.pdf), *Proceedings of the 2024 network and distributed system security symposium (NDSS)*, Internet Society, 2024]{.csl-right-inline}
:::

::: {#ref-kolbitsch2022barecloud .csl-entry}
[3. ]{.csl-left-margin}[C. Kolbitsch, and D. Plohmann, BareCloud: Bare-metal analysis-based evasive malware detection, *Proceedings of the 25th international symposium on research in attacks, intrusions and defenses (RAID)*, pp. 441--455, Association for Computing Machinery, 2022]{.csl-right-inline}
:::

::: {#ref-10.1145/3658644.3690208 .csl-entry}
[4. ]{.csl-left-margin}[K. Lucas, W. Lin, L. Bauer, M. K. Reiter, and M. Sharif, [Training robust ML-based raw-binary malware detectors in hours, not months](https://doi.org/10.1145/3658644.3690208), *Proceedings of the 2024 on ACM SIGSAC conference on computer and communications security*, pp. 124--138, Association for Computing Machinery, New York, NY, USA, 2024]{.csl-right-inline}
:::

::: {#ref-10.1145/3576915.3616589 .csl-entry}
[5. ]{.csl-left-margin}[S. Dambra, Y. Han, S. Aonzo, P. Kotzias, A. Vitale, J. Caballero, D. Balzarotti, and L. Bilge, [Decoding the secrets of machine learning in malware classification: A deep dive into datasets, feature extraction, and model performance](https://doi.org/10.1145/3576915.3616589), *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security*, pp. 60--74, Association for Computing Machinery, New York, NY, USA, 2023]{.csl-right-inline}
:::

::: {#ref-10887112 .csl-entry}
[6. ]{.csl-left-margin}[A. Rashid, and J. Such, [Effectiveness of moving target defenses for adversarial attacks in ML-based malware detection](https://doi.org/10.1109/TDSC.2025.3542237), *IEEE Transactions on Dependable and Secure Computing*, 22, 3885--3900, 2025]{.csl-right-inline}
:::

::: {#ref-10388400 .csl-entry}
[7. ]{.csl-left-margin}[Y. Xie, X. Luo, and J. Sun, [Toward enhancing sequence-optimized malware representation with context-separated bi-directional long short-term memory and proximal policy optimization](https://doi.org/10.1109/TDSC.2024.3352604), *IEEE Transactions on Dependable and Secure Computing*, 21, 4376--4387, 2024]{.csl-right-inline}
:::

::: {#ref-10145856 .csl-entry}
[8. ]{.csl-left-margin}[Y.-H. Chen, S.-C. Lin, S.-C. Huang, C.-L. Lei, and C.-Y. Huang, [Guided malware sample analysis based on graph neural networks](https://doi.org/10.1109/TIFS.2023.3283913), *IEEE Transactions on Information Forensics and Security*, 18, 4128--4143, 2023]{.csl-right-inline}
:::

::: {#ref-chen2024automated .csl-entry}
[9. ]{.csl-left-margin}[Z. Chen, B. Li, W. Li, X. Li, J. Pan, and P. Wang, [Automated mass malware factory: The convergence of piggybacking and adversarial example in android malicious software generation](https://doi.org/10.1016/j.cose.2023.103681), *Computers & Security*, 138, 103681, 2024]{.csl-right-inline}
:::

::: {#ref-10.1145/3460120.3485355 .csl-entry}
[10. ]{.csl-left-margin}[E. Kim, S.-J. Park, S. Choi, D.-K. Chae, and S.-W. Kim, [MANIAC: A man-machine collaborative system for classifying malware author groups](https://doi.org/10.1145/3460120.3485355), *Proceedings of the 2021 ACM SIGSAC conference on computer and communications security*, pp. 2441--2443, Association for Computing Machinery, New York, NY, USA, 2021]{.csl-right-inline}
:::

::: {#ref-10589361 .csl-entry}
[11. ]{.csl-left-margin}[Y. Sun, S. Chen, S. Lin, A. Sun, S. Long, and Z. Li, [$MGAP^{3}$MGAP3: Malware group attribution based on PerceiverIO and polytype pre-training](https://doi.org/10.1109/TDSC.2024.3418958), *IEEE Transactions on Dependable and Secure Computing*, 22, 1024--1039, 2025]{.csl-right-inline}
:::

::: {#ref-10609414 .csl-entry}
[12. ]{.csl-left-margin}[F. Zhong, Q. Hu, Y. Jiang, J. Huang, C. Zhang, and D. Wu, [Enhancing malware classification via self-similarity techniques](https://doi.org/10.1109/TIFS.2024.3433372), *IEEE Transactions on Information Forensics and Security*, 19, 7232--7244, 2024]{.csl-right-inline}
:::

::: {#ref-10551436 .csl-entry}
[13. ]{.csl-left-margin}[D. Trizna, L. Demetrio, B. Biggio, and F. Roli, [Nebula: Self-attention for dynamic malware analysis](https://doi.org/10.1109/TIFS.2024.3409083), *IEEE Transactions on Information Forensics and Security*, 19, 6155--6167, 2024]{.csl-right-inline}
:::

::: {#ref-checkpoint2024cybersecurity .csl-entry}
[14. ]{.csl-left-margin}[Check Point Software, *[Cyber security report 2024](https://www.checkpoint.com/resources/report-3854/report--cyber-security-report-2024)*, Check Point Software, 2024]{.csl-right-inline}
:::

::: {#ref-pendlebury2019tesseract .csl-entry}
[15. ]{.csl-left-margin}[F. Pendlebury, F. Pierazzi, and L. Cavallaro, [TESSERACT: Eliminating Experimental Bias in Malware Classification under Real-World Resource Constraints]{.nocase}, *28th USENIX security symposium (USENIX security 19)*, pp. 1395--1412, 2019]{.csl-right-inline}
:::

::: {#ref-9833659 .csl-entry}
[16. ]{.csl-left-margin}[F. Barbero, F. Pendlebury, F. Pierazzi, and L. Cavallaro, [Transcending TRANSCEND: Revisiting malware classification in the presence of concept drift](https://doi.org/10.1109/SP46214.2022.9833659), *2022 IEEE symposium on security and privacy (SP)*, pp. 805--823, 2022]{.csl-right-inline}
:::

::: {#ref-zheng2024donapi .csl-entry}
[17. ]{.csl-left-margin}[J. Zheng, Y. Ye, P. Wang, Y. Xue, and G. Wang, DONAPI: Malicious NPM packages detector using behavior sequence knowledge mapping, *Proceedings of the 2024 ACM SIGSAC conference on computer and communications security*, Association for Computing Machinery, New York, NY, USA, 2024]{.csl-right-inline}
:::

::: {#ref-doriguzzi2022advanced .csl-entry}
[18. ]{.csl-left-margin}[R. Doriguzzi-Corin, and D. Siracusa, [Advanced network intrusion detection with TabTransformer](https://doi.org/10.1109/MILCOM55135.2022.10017724), *2022 IEEE military communications conference (MILCOM)*, pp. 406--411, IEEE, 2022]{.csl-right-inline}
:::

::: {#ref-li2024revisiting .csl-entry}
[19. ]{.csl-left-margin}[A. S. Li, A. Iyengar, A. Kundu, and E. Bertino, Revisiting concept drift in windows malware detection: Adaptation to real drifted malware with minimal samples, *arXiv preprint arXiv:2407.13918*, 2024]{.csl-right-inline}
:::

::: {#ref-dorn2023survivalism .csl-entry}
[20. ]{.csl-left-margin}[D. Dorn, P. Kotzias, I. Gkunia, M. Rashed, M. Garg, A. Davanian, A. Datta, M. Polychronakis, H. Bos, and A. Razaghpanah, Survivalism: Systematic analysis of windows malware living-off-the-land, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 2685--2699, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-zheng2023exploring .csl-entry}
[21. ]{.csl-left-margin}[J. Zheng, Y. Ye, Z. Lin, and G. Wang, Exploring large language models for semantic analysis and categorization of android malware, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 1565--1579, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-wang2024enhancing .csl-entry}
[22. ]{.csl-left-margin}[W. Wang, P. Wang, Y. Xue, and G. Wang, Enhancing android malware detection: The influence of ChatGPT on decision-centric task, *Proceedings of the 18th USENIX workshop on offensive technologies (WOOT)*, USENIX Association, 2024]{.csl-right-inline}
:::

::: {#ref-zhao2023malguard .csl-entry}
[23. ]{.csl-left-margin}[Z. Zhao, P. Deng, P. Wang, Y. Xue, and G. Wang, MalGuard: Towards real-time, accurate, and actionable detection of malicious packages in PyPI ecosystem, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 1549--1563, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-li2023understanding .csl-entry}
[24. ]{.csl-left-margin}[Z. Li, Z. Lin, S. Zhang, X. Xie, L. Wu, T. Wu, G. Wang, and K. Liu, Understanding miniapp malware: Identification, dissection, and characterization, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 1533--1547, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-wang2023improving .csl-entry}
[25. ]{.csl-left-margin}[X. Wang, Z. Zhou, W. Chen, Z. Ma, N. Li, X. Ding, Z. M. Mao, and W. Xu, Improving robustness in IoT malware detection through execution order analysis, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 2701--2715, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-chen2022dynamic .csl-entry}
[26. ]{.csl-left-margin}[T. Chen, M. Lin, Y. Hsieh, and J. Chen, [Dynamic malware analysis using machine learning-based detection algorithms](https://doi.org/10.1155/2022/6895521), *Security and Communication Networks*, 2022, 1--16, 2022]{.csl-right-inline}
:::

::: {#ref-trizna2022quo .csl-entry}
[27. ]{.csl-left-margin}[D. Trizna, [[Quo Vadis: Hybrid Machine Learning Meta-Model Based on Contextual and Behavioral Malware Representations]{.nocase}](https://doi.org/10.1145/3560830.3563721), *Proceedings of the 15th ACM workshop on artificial intelligence and security*, pp. 127--136, Association for Computing Machinery, New York, NY, USA, 2022]{.csl-right-inline}
:::

::: {#ref-chen2022cruparamer .csl-entry}
[28. ]{.csl-left-margin}[X. Chen, Z. Hao, L. Li, L. Cui, Y. Zhu, Z. Ding, and Y. Liu, [[CruParamer: Learning on Parameter-Augmented API Sequences for Malware Detection]{.nocase}](https://doi.org/10.1109/TIFS.2022.3151862), *IEEE Transactions on Information Forensics and Security*, 17, 788--803, 2022]{.csl-right-inline}
:::

::: {#ref-zhang2020dynamic .csl-entry}
[29. ]{.csl-left-margin}[Z. Zhang, P. Qi, and W. Wang, [[Dynamic Malware Analysis with Feature Engineering and Feature Learning]{.nocase}](https://doi.org/10.1609/aaai.v34i01.5478), *Proceedings of the AAAI conference on artificial intelligence*, pp. 1210--1217, 2020]{.csl-right-inline}
:::

::: {#ref-10542167 .csl-entry}
[30. ]{.csl-left-margin}[C. Jing, C. Cui, and Y. Wu, [SIa-CBc: Sensitive intent-assisted and crucial behavior-cognized malware detection based on human brain cognitive theory](https://doi.org/10.1109/TIFS.2024.3407655), *IEEE Transactions on Information Forensics and Security*, 19, 6128--6143, 2024]{.csl-right-inline}
:::

::: {#ref-hou2022graphmae .csl-entry}
[31. ]{.csl-left-margin}[Z. Hou, X. Liu, Y. Cen, Y. Dong, H. Yang, and J. Tang, GraphMAE: Self-supervised masked graph autoencoders, *Proceedings of the 28th ACM SIGKDD conference on knowledge discovery and data mining*, pp. 594--604, 2022]{.csl-right-inline}
:::

::: {#ref-rampavsek2022recipe .csl-entry}
[32. ]{.csl-left-margin}[L. Rampášek, M. Galkin, V. P. Dwivedi, A. T. Luu, G. Wolf, and D. Duguay, [Recipe for a general, powerful, scalable graph transformer](https://proceedings.neurips.cc/paper_files/paper/2022/file/49c9adb1a269048a176829a21ce91934-Paper-Conference.pdf), *Advances in neural information processing systems*, S. Koyejo, S. Mohamed, A. Agarwal, D. Belgrave, K. Cho, and A. Oh, eds., pp. 11490--11502, Curran Associates, Inc., 2022]{.csl-right-inline}
:::

::: {#ref-cui2024api2vecplus .csl-entry}
[33. ]{.csl-left-margin}[L. Cui, J. Yin, J. Cui, Y. Ji, P. Liu, Z. Hao, and X. Yun, Api2vec++: Boosting api sequence representation for malware detection and classification, *IEEE Transactions on Software Engineering*, 2024]{.csl-right-inline}
:::

::: {#ref-xiong2020on .csl-entry}
[34. ]{.csl-left-margin}[R. Xiong, Y. Yang, D. He, K. Zheng, S. Zheng, C. Xing, H. Zhang, Y. Ge, L. Dai, and T.-Y. Liu, [On layer normalization in the transformer architecture](https://proceedings.mlr.press/v119/xiong20a.html), *Proceedings of the 37th international conference on machine learning*, H. Daumé III, and A. Singh, eds., pp. 10525--10536, PMLR, 2020]{.csl-right-inline}
:::

::: {#ref-sawtell2024lec .csl-entry}
[35. ]{.csl-left-margin}[B. Sawtell, J.-J. Zhao, Y.-A. Cheng, and P.-Y. Chen, Layer enhanced classification (LEC): Improving the classification performance of LLMs, *arXiv preprint arXiv:2412.13435*, 2024]{.csl-right-inline}
:::

::: {#ref-ye2021cade .csl-entry}
[36. ]{.csl-left-margin}[Y. Ye, W. Li, B. Li, Y. Xue, and G. Wang, CADE: Detecting and explaining concept drift samples for security applications, *Proceedings of the 2021 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 1339--1353, Association for Computing Machinery, 2021]{.csl-right-inline}
:::

::: {#ref-choi2024adaptive .csl-entry}
[37. ]{.csl-left-margin}[J. Choi, J.-H. Lee, H.-J. Lee, and W. Byeon, Adaptive layer selection for efficient vision transformer fine-tuning, *Proceedings of the IEEE/CVF winter conference on applications of computer vision (WACV)*, pp. 4064--4073, 2024]{.csl-right-inline}
:::

::: {#ref-malaviya2024inference .csl-entry}
[38. ]{.csl-left-margin}[C. Malaviya, Y. Du, I. Gur, M. Artetxe, O. Levy, L. Zettlemoyer, and M. Lewis, Inference-time policy adapters (IPA): Tailoring extreme-scale LMs without fine-tuning, *Proceedings of the 41st international conference on machine learning (ICML)*, pp. 33990--34007, PMLR, 2024]{.csl-right-inline}
:::

::: {#ref-dennler2024budgeted .csl-entry}
[39. ]{.csl-left-margin}[D. Dennler, L. Tuggener, M. Coto-Jimenez, J. Anumula, and T. Stadelmann, Budgeted online continual learning by adaptive layer freezing and frequency-based memory, *Proceedings of the IEEE/CVF winter conference on applications of computer vision (WACV)*, pp. 4074--4084, 2024]{.csl-right-inline}
:::

::: {#ref-vulic2020probing .csl-entry}
[40. ]{.csl-left-margin}[I. Vulić, E. M. Ponti, R. Litschko, G. Glavaš, and A. Korhonen, [Probing pretrained language models for lexical semantics](https://openreview.net/forum?id=S1x2j1BFPB), *International conference on learning representations*, 2020]{.csl-right-inline}
:::

::: {#ref-sadeghi2023watch .csl-entry}
[41. ]{.csl-left-margin}[A. Sadeghi, F. Li, T. Cui, T.-H. H. Chen, and R. Jia, Watch the watchers! On the security risks of robustness-enhancing diffusion models, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 277--291, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-zhang2024efficient .csl-entry}
[42. ]{.csl-left-margin}[Z. Zhang, W. Liu, C.-Y. Li, Y. Qin, W. He, H.-Y. Zhou, J.-F. Hu, and W.-S. Zheng, [Efficient leave-one-out approximation in LLM multi-agent debate based on introspection](https://arxiv.org/abs/2408.11306), 2024]{.csl-right-inline}
:::

::: {#ref-cheng2024zeroshot .csl-entry}
[43. ]{.csl-left-margin}[S. Cheng, and P.-F. Liu, [Zero-shot learners for natural language understanding via a unified multiple choice perspective](https://arxiv.org/abs/2408.01974), 2024]{.csl-right-inline}
:::

::: {#ref-zhang2024navigating .csl-entry}
[44. ]{.csl-left-margin}[Z. Zhang, W. Liu, C.-Y. Li, Y. Qin, W. He, H.-Y. Zhou, J.-F. Hu, and W.-S. Zheng, [Navigating conflicting views: Harnessing trust for multi-view AUROC enhancement](https://arxiv.org/abs/2407.16431), 2024]{.csl-right-inline}
:::

::: {#ref-nikolentzos2021combining .csl-entry}
[45. ]{.csl-left-margin}[G. Nikolentzos, P. Meladianos, S.-H. Lim, and M. Vazirgiannis, [[Combining N-grams and graph convolution for text classification]{.nocase}](https://doi.org/10.1109/IJCNN52387.2021.9533722), *2021 international joint conference on neural networks (IJCNN)*, pp. 1--8, IEEE, 2021]{.csl-right-inline}
:::

::: {#ref-zhao2025privacy .csl-entry}
[46. ]{.csl-left-margin}[Y. Zhao, and X. Wang, [Privacy-Aware Detection for Large Language Models Using a Hybrid BiLSTM-HMM Approach]{.nocase}, *2025 IEEE conference on computer communications workshops (INFOCOM WKSHPS)*, IEEE, 2025]{.csl-right-inline}
:::

::: {#ref-chen2023deep .csl-entry}
[47. ]{.csl-left-margin}[L. Chen, W. Zhang, and X. Liu, [Deep hashing image retrieval based on CNN and visual transformer network](https://doi.org/10.1007/s11042-023-15798-z), *Multimedia Tools and Applications*, 82, 43689--43706, 2023]{.csl-right-inline}
:::

::: {#ref-zhao2024detection .csl-entry}
[48. ]{.csl-left-margin}[Y. Zhao, and X. Wang, [Detection of AI-Generated Texts: A Bi-LSTM and Attention-Based Approach]{.nocase}, *2024 IEEE international conference on big data (big data)*, IEEE, 2024]{.csl-right-inline}
:::

::: {#ref-9715123 .csl-entry}
[49. ]{.csl-left-margin}[X. Chen, Z. Hao, L. Li, L. Cui, Y. Zhu, Z. Ding, and Y. Liu, [CruParamer: Learning on parameter-augmented API sequences for malware detection](https://doi.org/10.1109/TIFS.2022.3152360), *IEEE Transactions on Information Forensics and Security*, 17, 788--803, 2022]{.csl-right-inline}
:::

::: {#ref-9796786 .csl-entry}
[50. ]{.csl-left-margin}[X. Ling, L. Wu, W. Deng, Z. Qu, J. Zhang, S. Zhang, T. Ma, B. Wang, C. Wu, and S. Ji, [MalGraph: Hierarchical graph neural networks for robust windows malware detection](https://doi.org/10.1109/INFOCOM48880.2022.9796786), *IEEE INFOCOM 2022 - IEEE conference on computer communications*, pp. 1998--2007, 2022]{.csl-right-inline}
:::

::: {#ref-10500474 .csl-entry}
[51. ]{.csl-left-margin}[H. Peng, J. Yang, D. Zhao, X. Xu, Y. Pu, J. Han, X. Yang, M. Zhong, and S. Ji, [MalGNE: Enhancing the performance and efficiency of CFG-based malware detector by graph node embedding in low dimension space](https://doi.org/10.1109/TIFS.2024.3389614), *IEEE Transactions on Information Forensics and Security*, 19, 4881--4896, 2024]{.csl-right-inline}
:::

::: {#ref-10844891 .csl-entry}
[52. ]{.csl-left-margin}[R. K. Koppanati, M. Santra, and S. Kumar Peddoju, [D24D: Dynamic deep 4-dimensional analysis for malware detection](https://doi.org/10.1109/TIFS.2025.3531230), *IEEE Transactions on Information Forensics and Security*, 20, 2083--2095, 2025]{.csl-right-inline}
:::

::: {#ref-zhang2024unraveling .csl-entry}
[53. ]{.csl-left-margin}[Z. Zhang, W. Liu, C.-Y. Li, Y. Qin, W. He, H.-Y. Zhou, J.-F. Hu, and W.-S. Zheng, [Unraveling the mysteries of label noise in source-free domain adaptation: Theory and practice](https://arxiv.org/abs/2406.18485), 2024]{.csl-right-inline}
:::

::: {#ref-9474321 .csl-entry}
[54. ]{.csl-left-margin}[L. Yang, A. Ciptadi, I. Laziuk, A. Ahmadzadeh, and G. Wang, [BODMAS: An open dataset for learning based temporal analysis of PE malware](https://doi.org/10.1109/SPW53761.2021.00020), *2021 IEEE security and privacy workshops (SPW)*, pp. 78--84, 2021]{.csl-right-inline}
:::

::: {#ref-11050830 .csl-entry}
[55. ]{.csl-left-margin}[X. Qian, X. Zheng, Y. He, S. Yang, and L. Cavallaro, [LAMD: Context-driven android malware detection and classification with LLMs](https://doi.org/10.1109/SPW67851.2025.00017), *2025 IEEE security and privacy workshops (SPW)*, pp. 126--136, 2025]{.csl-right-inline}
:::

::: {#ref-qian2025lamd .csl-entry}
[56. ]{.csl-left-margin}[X. Qian, X. Zheng, Y. He, S. Yang, and L. Cavallaro, [LAMD: Context-driven android malware detection and classification with llms]{.nocase}, *2025 IEEE security and privacy workshops (SPW)*, pp. 126--136, IEEE, 2025]{.csl-right-inline}
:::

::: {#ref-11050827 .csl-entry}
[57. ]{.csl-left-margin}[M. Dong, L. Liu, Q. Guo, H. Bai, R. Gong, Y. Bai, W. He, Z. Wang, G. Xu, and J. Zhang, [LeoDroid: An LLM-based few-shot multi-label detection for android malware](https://doi.org/10.1109/SPW67851.2025.00042), *2025 IEEE security and privacy workshops (SPW)*, pp. 294--306, 2025]{.csl-right-inline}
:::

::: {#ref-yoneda2024discerning .csl-entry}
[58. ]{.csl-left-margin}[T. Yoneda, Y. Shen, K. Yoshioka, A. Otsuka, M. Akiyama, and T. Matsumoto, [[Discerning Malware's True Intent: A Causal Look into In-Memory Behaviors]{.nocase}](https://www.usenix.org/conference/usenixsecurity24/presentation/yoneda), *Proceedings of the 33rd USENIX security symposium (USENIX security '24)*, USENIX Association, Philadelphia, PA, 2024]{.csl-right-inline}
:::

::: {#ref-abbasi2024lightweight .csl-entry}
[59. ]{.csl-left-margin}[S. Abbasi, O. Abdar, and B. Majidi, [Lightweight safety classification using pruned language models](https://doi.org/10.1145/3630106.3658908), *Proceedings of the 2024 ACM conference on fairness, accountability, and transparency (FAccT '24)*, pp. 2330--2340, Association for Computing Machinery, New York, NY, USA, 2024]{.csl-right-inline}
:::

::: {#ref-demetrio2021adversarial .csl-entry}
[60. ]{.csl-left-margin}[L. Demetrio, S. E. Coull, B. Biggio, G. Lagorio, A. Armando, and F. Roli, [Adversarial examples: A survey and experimental evaluation of practical attacks on machine learning for windows malware detection](https://doi.org/10.1145/3473039), *ACM Transactions on Privacy and Security (TOPS)*, 24, 1--31, Sep. 2021]{.csl-right-inline}
:::

::: {#ref-zhu2024towards .csl-entry}
[61. ]{.csl-left-margin}[T. Zhu, F.-Q. Zhang, Y. Zhou, and S. Guo, Towards label-only membership inference attack against pre-trained large language models, *Proceedings of the 2024 ACM SIGSAC conference on computer and communications security*, Association for Computing Machinery, New York, NY, USA, 2024]{.csl-right-inline}
:::

::: {#ref-10711271 .csl-entry}
[62. ]{.csl-left-margin}[R. Ebrahimi, J. Pacheco, J. Hu, and H. Chen, [Learning contextualized action representations in sequential decision making for adversarial malware optimization](https://doi.org/10.1109/TDSC.2024.3477272), *IEEE Transactions on Dependable and Secure Computing*, 22, 2086--2102, 2025]{.csl-right-inline}
:::

::: {#ref-ilasca2021automating .csl-entry}
[63. ]{.csl-left-margin}[M. A. Ilasca, and S. Banescu, [Automating malware configuration extraction with ROPInjector](https://doi.org/10.1145/3460120.3484551), *Proceedings of the 2021 ACM SIGSAC conference on computer and communications security*, pp. 3177--3194, Association for Computing Machinery, New York, NY, USA, 2021]{.csl-right-inline}
:::

::: {#ref-lin2023mitigating .csl-entry}
[64. ]{.csl-left-margin}[Z. Lin, J. Zheng, L. Wu, T. Wu, and G. Wang, Mitigating distribution shift in graph-based android malware classification, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 2717--2731, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-tenney2019bert .csl-entry}
[65. ]{.csl-left-margin}[I. Tenney, D. Das, and E. Pavlick, BERT rediscovers the classical NLP pipeline, *Proceedings of the 57th annual meeting of the association for computational linguistics*, pp. 4593--4601, 2019]{.csl-right-inline}
:::

::: {#ref-jawahar2019does .csl-entry}
[66. ]{.csl-left-margin}[G. Jawahar, B. Sagot, and D. Seddah, [What does BERT learn about the structure of language?](https://doi.org/10.18653/v1/P19-1356), *Proceedings of the 57th annual meeting of the association for computational linguistics*, pp. 3651--3661, Association for Computational Linguistics, 2019]{.csl-right-inline}
:::

::: {#ref-li2021prefix .csl-entry}
[67. ]{.csl-left-margin}[X. L. Li, and P. Liang, [Prefix-tuning: Optimizing continuous prompts for generation](https://doi.org/10.18653/v1/2021.acl-long.353), *Proceedings of the 59th annual meeting of the association for computational linguistics and the 11th international joint conference on natural language processing (ACL-IJCNLP 2021)*, pp. 4582--4597, Association for Computational Linguistics, 2021]{.csl-right-inline}
:::

::: {#ref-zaken2022bitfit .csl-entry}
[68. ]{.csl-left-margin}[E. B. Zaken, S. Ravfogel, and Y. Goldberg, [BitFit: Simple parameter-efficient fine-tuning for transformer-based masked language-models](https://doi.org/10.18653/v1/2022.acl-short.44), *Proceedings of the 60th annual meeting of the association for computational linguistics (volume 2: Short papers)*, pp. 386--397, Association for Computational Linguistics, 2022]{.csl-right-inline}
:::

::: {#ref-wang2019malhunter .csl-entry}
[69. ]{.csl-left-margin}[W. Wang, J. Zhang, D.-S. Wang, and X.-S. Wang, [[MalHunter: Automatic generation of multiple behavioral signatures for polymorphic malware detection]{.nocase}](https://doi.org/10.1145/3288599.3295589), *Proceedings of the 20th international conference on distributed computing and networking*, pp. 302--311, Association for Computing Machinery, New York, NY, USA, 2019]{.csl-right-inline}
:::

::: {#ref-le2023semparser .csl-entry}
[70. ]{.csl-left-margin}[V.-A. Le, Z. Zhang, D. Loghin, T. Liu, R. Khondoker, J. Zhou, S. Wang, and W. Shang, SemParser: A semantic parser for log analytics, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 109--123, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-zhang2023brain .csl-entry}
[71. ]{.csl-left-margin}[Z. Zhang, V.-A. Le, T. Liu, R. Khondoker, J. Zhou, D. Loghin, S. Wang, and W. Shang, Brain: Log parsing with bidirectional parallel tree, *Proceedings of the 2023 ACM SIGSAC conference on computer and communications security (CCS)*, pp. 125--139, Association for Computing Machinery, 2023]{.csl-right-inline}
:::

::: {#ref-zhao2023aptgen_arxiv .csl-entry}
[72. ]{.csl-left-margin}[J. Zhao, Z. Wang, S. Ma, J. Wang, D. Pei, D. Li, and H. Hu, [[APTGen: An Approach towards Generating Practical Dataset Labelled with Targeted Attack Sequences]{.nocase}](https://arxiv.org/abs/2312.11210), *arXiv preprint arXiv:2312.11210*, 2023]{.csl-right-inline}
:::

::: {#ref-dicoi2022practical .csl-entry}
[73. ]{.csl-left-margin}[V. DiCòi, *Practical threat intelligence and data-driven threat hunting: A hands-on guide to threat hunting with the ATT&CK™ framework and open source tools*, Packt Publishing, 2022]{.csl-right-inline}
:::

::: {#ref-zhao2021calibrate .csl-entry}
[74. ]{.csl-left-margin}[Z. Zhao, E. Wallace, S. Feng, D. Klein, and S. Singh, Calibrate before use: Improving few-shot performance of language models, *Proceedings of the 38th international conference on machine learning (ICML)*, pp. 12697--12706, PMLR, 2021]{.csl-right-inline}
:::

::: {#ref-zhang2024thinking .csl-entry}
[75. ]{.csl-left-margin}[J. Zhang, Z. Zhang, Z. Niu, and B. Zhao, [Thinking with nothinking calibration: A new in-context learning paradigm in reasoning large language models](https://arxiv.org/abs/2407.03362), *arXiv preprint arXiv:2407.03362*, 2024]{.csl-right-inline}
:::

::: {#ref-mielke2023human .csl-entry}
[76. ]{.csl-left-margin}[L. Mielke, R. Vidal, R. Zecchina, and F. Caltagirone, [Human-alignment and calibration of inference-time uncertainty in large language models](https://proceedings.neurips.cc/paper_files/paper/2023/file/3397645b376241a766dfd5464a938804-Paper-Conference.pdf), *Advances in neural information processing systems*, Curran Associates, Inc., 2023]{.csl-right-inline}
:::

::: {#ref-thivyananthini2021comparative .csl-entry}
[77. ]{.csl-left-margin}[N. C. H. Thivyananthini, K. Thabotharan, and S. S. Suthaharan, [A comparative study on TF-IDF feature weighting method and its analysis using unstructured dataset](https://doi.org/10.1109/ICAC353642.2021.9697228), *2021 international conference on advances in computing, communication, and control (ICAC3)*, pp. 1--6, 2021]{.csl-right-inline}
:::

::: {#ref-su2020convolutional .csl-entry}
[78. ]{.csl-left-margin}[J. Su, W.-S. Kim, H. Lee, M. Cho, and K. M. Lee, [Convolutional Tensor-Train LSTM for Spatio-Temporal learning](https://proceedings.neurips.cc/paper/2020/file/c055c27972c0f24c3cba0135b39967a5-Paper.pdf), *Advances in neural information processing systems*, H. Larochelle, M. Ranzato, R. Hadsell, M. F. Balcan, and H. Lin, eds., pp. 19493--19503, Curran Associates, Inc., 2020]{.csl-right-inline}
:::

::: {#ref-nguyen2019importance .csl-entry}
[79. ]{.csl-left-margin}[B.-G. L. Nguyen, M. T. H. Nguyen, T. M. H. Nguyen, and Q.-C. Pham, On the importance of hyperparameter optimization for model-based reinforcement learning, *Proceedings of the 22nd international conference on artificial intelligence and statistics*, K. Chaudhuri, and M. Sugiyama, eds., pp. 2337--2346, PMLR, 2019]{.csl-right-inline}
:::

::: {#ref-bektassova2022machine .csl-entry}
[80. ]{.csl-left-margin}[N. Bektassova, D. Sharipov, A. Tleuberdiyeva, D. Akhmetov, and M. Z. Alom, [Machine learning-based test case prioritization using hyperparameter optimization](https://doi.org/10.1109/SIST54437.2022.9847587), *2022 IEEE international conference on smart information systems and technologies (SIST)*, pp. 1--5, 2022]{.csl-right-inline}
:::
:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
