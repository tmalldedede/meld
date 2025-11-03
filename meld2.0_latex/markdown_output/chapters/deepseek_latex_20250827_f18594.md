To comprehensively evaluate the effectiveness and practicality of MELD, we designed experiments to address the following five core research questions:

- RQ1: Which Transformer layer yields the best robustness at fixed low FPR, and what is the cost--performance trade-off?

- RQ2: How does MELD compare to strong baselines under time-OOD in terms of TPR@FPR and Area Under the Precision-Recall Curve(PR-AUC)?

- RQ3: How robust is MELD under family-OOD, especially at FPR=1% and 0.1%?

- RQ4: Which input components contribute most to performance? (Ablations)

- RQ5: Does the model rely on non-semantic shortcuts such as report complexity?

## Experiment Settings

**1. Hardware Environment and Implementation.** We ran all experiments on NVIDIA RTX 3080/4080 GPUs ($\geq$`<!-- -->`{=html}12GB VRAM). Our stack includes Python 3.9, PyTorch 2.0.1, Transformers 4.30.2, and CUDA 11.8. We fix random seeds (42) and enable deterministic operations where available.

**2. Dataset and Subsets.** We use MELD-DS-448 (44,057 samples; 26,166 malicious, 17,891 benign). **(i) Time-OOD Subset:** Samples were split based on the `first_seen` metadata. The training set spans from November 1, 2024, to April 30, 2025, the validation set from May 1, 2025, to May 31, 2025, and the test set from June 1, 2025, to August 31, 2025. Benign and malicious samples were balanced at a 1:1 ratio. **(ii) Family-OOD Subset:** Built upon the time-OOD subset, we employed a Leave-One-Family-Out (LOFO) protocol for the top 8 most common families (excluding `unknown`). In each round, one family was held out as the OOD test set, while the remaining seven families were used as in-distribution (ID) data, which was further split into training and ID test sets at a 8:2 ratio.

**3. Baseline Settings.** We incorporated two state-of-the-art (SOTA) methods: API2Vec++ [@cui2024api2vecplus] and DA-CFG [@li2024revisiting]. API2Vec++ improves malware detection through optimized API sequence representations, whereas DA-CFG tackles concept drift in Windows malware detection using few-shot adaptation. In addition, we included traditional machine learning, embedding-based, and deep learning baselines. For all baselines, we calibrate thresholds on the validation set to achieve TPR on the test set. We published ranges. Implementations are from official repositories when available. All classifiers employed logistic regression unless stated otherwise.

Baselines include: (i) traditional TF-IDF (word/char) + linear SVM; (ii) embedding models (BERT, BGE) + LR/SVM; (iii) sequence model (LSTM); (iv) graph methods (API2Vec++, DA-CFG); (v) prompt-based LLMs.

**4. Data Preprocessing.** For API2Vec++, binary files were processed in a sandbox to generate CAPE reports, which were then extracted into standardized XLSX API sequences using the authors' tool. For DA-CFG, ASM files obtained via IDA disassembly were converted into graph structures. All other baselines and MELD directly used markdown-formatted sandbox reports without additional processing.

**5. Evaluation Metrics.** Multiple evaluation metrics were employed for each RQ. For detection performance (RQ1, RQ2, RQ3, RQ5), we reported standard classification metrics (e.g., Accuracy, F1, AUC), supplemented with OOD-specific metrics for OOD and robustness scenarios. RQ1 also assessed stability via cross-validation and standard deviation analysis. RQ4 focused on interpretability through feature importance ranking, visualization, and case studies.

## Layer-wise Analysis (RQ1)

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

As shown in Table [1](#tab:layer_performance_comparison){reference-type="ref" reference="tab:layer_performance_comparison"}, both Qwen3-0.6B and LLaMA2-7B exhibit the characteristic inverted U-shaped trend. For Qwen3-0.6B, performance peaks in the middle layers (11--15, best F1 = 99.52%) but declines sharply in deeper layers (down to 92.55% at layers 26--28). In contrast, LLaMA2-7B demonstrates a smoother progression: performance improves from shallow (98.99%) to middle layers (99.64%) and then remains consistently high across deeper layers (99.59--99.63% through layers 21--32) without significant degradation. This comparison reveals a scale-dependent behavior: smaller models achieve optimal discriminative power at intermediate depths but suffer from over-abstraction in later layers, while larger models maintain stable high-quality representations throughout. Consequently, Qwen benefits most from early exiting at its middle layers to improve efficiency, whereas LLaMA2-7B can fully exploit deeper layers when sufficient computational resources are available. The performance comparison between LLaMA and Qwen is provided in the Appendix [$$fig:lla vs qwen$$](#fig:lla vs qwen){reference-type="ref" reference="fig:lla vs qwen"}.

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

## Time-OOD Detection Performance (RQ2)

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

## Family-OOD Detection Performance (RQ3)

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

## Ablation Study on MELD Components (RQ4)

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

## Dependence on Report Complexity (RQ5)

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
