[]{#sec:exp label="sec:exp"}

We evaluate MELD along the following research questions (RQs):

- RQ1: How does MELD perform across its internal semantic layers?

- RQ2: How robust is MELD under temporal distribution shifts?

- RQ3: How robust is MELD under family distribution shifts?

- RQ4: How does MELD perform in ablation studies?

## Experiment Settings

### Implementation Environment

All experiments for MELD were conducted on servers equipped with NVIDIA GPUs, each with at least 8GB of VRAM. Our implementation is based on Python 3.9, PyTorch 2.0.1, HuggingFace Transformers 4.30.2, and CUDA 11.8. MELD employs a frozen Qwen3-0.6B model (with 28 layers and a hidden dimension of 896) as its core feature extractor. To ensure the reproducibility of all experimental results, we uniformly set a fixed random seed (seed = 42) and enabled deterministic algorithms.

### Dataset and Evaluation Protocol {#sec:dataset_and evaluation protocol}

We constructed a large-scale Windows malware behavior dataset comprising 44,939 samples (27,048 malicious, from 459 families, and 17,891 benign) spanning from April 2020 to August 2025. time-OOD evaluation employs a chronological split methodology with training on historical samples (2024-11 to 2025-04) and testing on future samples (2025-06 to 2025-08), simulating real-world deployment scenarios. family-OOD evaluation implements systematic Leave-One-Family-Out (LOFO) cross-validation across 8 major families, where each family serves as a held-out test set while the others constitute the training set. The dataset covers a diverse threat landscape including info stealers (e.g., `LummaStealer`, `Stealc`), keyloggers (e.g., `SnakeKeylogger`, `MassLogger`), and RATs (e.g., `AgentTesla`, `AsyncRAT`, `RemcosRAT`) with balanced malicious/benign ratios and comprehensive temporal coverage. Detailed data composition, partitioning strategies, family characteristics, and quality standards are provided in [Appendix D.2]{.mark}. Dataset scale and distribution as shown in Table [$$tab:dataset_distribution$$](#tab:dataset_distribution){reference-type="ref" reference="tab:dataset_distribution"}.

Complete dataset construction details, data flow protocols, and monthly distribution analysis are in [Appendix D.2]{.mark}.

::: tblr
width = , colspec = X$$1, l, m$$ X$$1, c, m$$ X$$1, c, m$$ X$$1.5, c, m$$ , row1 = font=, Split & Malicious & Families & Period\
Training & 17,380 & 451 & 2024-11 to 2025-04\
Gap (Skip) & 3,178 & 166 & 2025-05\
Testing & 6,490 & 356 & 2025-06 to 2025-08\
:::

### Baselines and Metrics

We compare the proposed method with nine approaches covering both traditional and state-of-the-art (SOTA) paradigms, including conventional machine learning methods (e.g., TF-IDF Char, TF-IDF Word)[@thivyananthini2021comparative], embedding-based methods (e.g., Word2Vec, BGE, and BERT)---where BERT and BGE are SOTA embedding frameworks in Natural Language Understanding (NLU). We also include deep learning methods (e.g., LSTM[@su2020convolutional]), as well as graph neural network methods: API2Vec++ [@cui2024api2vecplus], which optimizes API sequence representations, and DA-CFG [@li2024revisiting], a SOTA graph-based code representation method that excels in few-shot drifted malware detection tasks. The source-domain training data for DA-CFG is consistent with other baselines. For its target-domain data, 150 samples are randomly selected from the test set for training, with the remaining samples used for evaluation. The primary evaluation metric is Macro-F1, supplemented by Accuracy, the Area Under the Receiver Operating Characteristic Curve (AUROC), the Area Under the Precision-Recall Curve (AUPR), and the True Positive Rate at a 1% False Positive Rate (TPR@FPR=1%). These metrics [$$tab:metrics_explanation$$](#tab:metrics_explanation){reference-type="ref" reference="tab:metrics_explanation"} are crucial for assessing the practical viability of deployment. All compared methods were re-implemented or fine-tuned under a unified experimental setup, with their hyperparameters[@nguyen2019importance; @bektassova2022machine], training configurations, and computational requirements thoroughly documented in [Appendix A.3]{.mark}. This ensures the reproducibility of the comparative experiments and supports a valid performance comparison between the proposed method and the established SOTA baselines.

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

## Layer Mechanism Analysis (RQ1)

## Time-OOD Detection Analysis (RQ2)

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

## Family-OOD Generalization Analysis (RQ3)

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

## Ablation Experiments Analysis (RQ4)

# Statistical Significance Validation

All key comparisons show large effect sizes (Cohen's d \> 0.8): MELD vs API2Vec++ (d=2.84), MELD vs DA-CFG (d=3.67), MELD vs BERT+LR (d=1.95). Non-overlapping confidence intervals confirm systematic performance differences. Complete statistical analysis, including Wilcoxon tests, Bootstrap sampling, and confidence intervals, is provided in [Appendix D.9]{.mark}.
