# MELD Paper Outline (Handongqi-style) — Bilingual Markdown

## English Outline

- Abstract
  - Problem: Open-world mismatch to i.i.d.; production requires fixed operating point with FPR ≤ 1%, making detectors fragile to temporal and family drift.
  - Insight: Intermediate Transformer layers encode drift-invariant intent features; adaptive layer selection can stabilize performance at low FPR.
  - Method: Textualize sandbox logs → frozen 28-layer Qwen3-0.6B encoder → adaptive layer selection under simulated time-/family-drift → calibrated linear head with threshold transfer.
  - Results: 44,057 samples, 448 families; TPR@1%FPR on unseen families 99.7%, temporal OOD 99.74%; +15–20% over strong baselines under family drift; <2% drop after threshold transfer; interpretable evidence.

- I. Introduction
  - Motivation: Deployment needs low FPR and stability; malware evolution shortens family lifecycle, widening adaptation gap; offline-strong models age online.
  - Gap: Sequence/graph/fusion pipelines rely on shortcut features; random splits cause leakage; end-to-end LLM classification suffers calibration/PPR volatility at low FPR.
  - Key Insight: Hierarchical semantics; mid-layer intent features more drift-invariant; decouple semantic encoding (frozen LLM) from drift adaptation (layer selection) and decision (linear) for stability.
  - Contributions (≤3 bullets):
    - Drift-robust representation via adaptive mid-layer selection under time-/family-OOD at FPR ≤ 1%.
    - Deployment-oriented evaluation: strict temporal/family splits, fixed-threshold testing, cross-dataset threshold transfer; stability metrics (PPR variance, ECE).
    - Strong results and reproducibility: state-of-the-art accuracy at low FPR with interpretable evidence and open scripts/configs.

- II. Background and Problem Scope
  - A. Setting and Threat Model
    - Supervised malware detection with benign+malicious labels; production FPR constraint (≤1%); fixed threshold during deployment; attacker evolves techniques and families.
  - B. Concept Drift Taxonomy for Malware
    - Factorization P(x, y) = P(x)·P(y|x); temporal drift (environment, techniques) and family drift (unseen intent–implementation combos); operational impacts on TPR and PPR under fixed FPR.
  - C. Evaluation Protocols and Metrics
    - Temporal split (no leakage), leave-one-family-out; validation sets operating threshold at FPR=1%, then frozen; threshold transfer across datasets.
    - Metrics: TPR@1%FPR (primary), AUROC/AUPRC, PPR stability, ECE/Brier; CIs via bootstrap; significance tests.
  - D. Brief Related Work (embedded)
    - Dynamic analysis evolution: sequences → graphs → multi-source fusion → LLMs; limitations under low-FPR and drift; contrast to zero-positive anomaly detection (normality shift).

- III. Overview and Motivation
  - A. System Overview
    - Pipeline: CAPE logs → textualization → frozen encoder (28 layers) → layer-wise features → adaptive layer selection → calibrated linear head → fixed-threshold inference.
  - B. Control–Treatment View for Drift Robustness
    - Construct validation pairs: early vs late windows (time-OOD), in-family vs held-out family (family-OOD); select layer maximizing worst-case TPR@1%FPR with minimal threshold shift.
  - C. Why Intermediate Layers
    - Empirical and theoretical support: local→contextual→abstract progression; mid-depth layers (≈12–16) capture intent-level invariants less sensitive to API/name churn.
  - D. Deployment Constraints
    - Latency/memory budget, batch scoring, weekly monitoring cadence; minimal re-labeling; safe re-selection and re-calibration workflows.

- IV. Methodology of MELD
  - A. Behavioral Log Textualization
    - Normalize API/event names; include parameters, file/registry/network actions, process tree anchors; preserve temporal order and multi-process context; remove environment noise; deterministic templates.
  - B. Frozen Semantic Encoder (Qwen3-0.6B)
    - Extract hidden states from all 28 layers; cache embeddings; train logistic-regression/linear-SVM heads per layer; avoid fine-tuning to prevent overfit and keep latency predictable.
  - C. Adaptive Layer Selection under Simulated Drift (Core)
    - Validation splits: time-OOD (t0–t1 vs t2–t3, t1<t2), family-OOD (train families vs held-out family f_held).
    - For each layer i: train head on train set; calibrate threshold τ_id^(i) on ID validation to FPR α (α=1%); compute TPR_id^(i), TPR_ood^(i); compute threshold positions z_id^(i), z_ood^(i) (e.g., quantiles/score anchors).
    - Selection score s^(i) = min{TPR_id^(i), TPR_ood^(i)} − λ·|z_id^(i) − z_ood^(i)|, λ∈[0,0.5]; pick i* = argmax_i s^(i); sensitivity analysis over λ and OOD splits.
    - Optional calibration penalty: subtract |ECE_id − ECE_ood| or |Brier_id − Brier_ood| with small weight.
  - D. Thresholding and Transfer
    - Fix operating threshold at validation for FPR=1%; during test, keep frozen; cross-dataset transfer to measure portability (<2% drop target); optional temperature/quantile scaling using benign slices to stabilize PPR.
  - E. Complexity and Deployment
    - Inference cost: one forward pass, one layer’s linear head; throughput/latency estimates; memory footprint; batch size tuning; fallback strategies.
  - F. Interpretability (Operational)
    - Token/segment attribution on selected layer; global PCA/score-shift plots; top-K event/template drift; present concise dashboard; detailed cases in appendix.

- V. Evaluation and Deployment
  - A. Datasets and Splits
    - Scale: 44,057 samples, 448 families; time windows; preprocessing; family distribution and holdout strategy.
  - B. Baselines and Ablations
    - Sequence (LSTM/CNN), graph (TPG/TAPG), multi-source fusion (Nebula-like), end-to-end LLM classifier; ablations: no selection, wrong layer, fine-tune vs frozen, different encoders.
  - C. Protocols and Metrics
    - As in II-C; bootstrap CIs; significance tests (e.g., McNemar for paired binary outcomes at fixed threshold).
  - D. Main Results
    - Tables: TPR@1%FPR for time-/family-OOD; relative gains; CIs; significance.
  - E. Ablation Studies
    - Impact of layer index; benefit of selection; stability of threshold position; encoder variants.
  - F. Threshold Transfer and Stability
    - Cross-dataset transfer performance drop; PPR variance; ECE/Brier; robustness under benign-only recalibration.
  - G. Deployment Pilot
    - Runtime, memory, batch throughput; alert stability; incident anecdotes; monitoring cadence.

- VI. Case Studies and Analysis
  - Drift explanation: benign pattern shifts, attack tactic changes; FP/FN diagnostics; operator actions and outcomes.

- VII. Discussion and Limitations
  - Applicability and boundaries (e.g., virtual shift dominance); compute/resource constraints; ethical considerations; future integration with normality-shift monitors (OWAD-style).

- VIII. Related Work
  - Concept drift in security (supervised malware detection vs zero-positive anomaly detection); rejection vs adaptation; robust features as orthogonal.
  - Concept drift in streaming/time-series; limitations for complex security data at low FPR.
  - OOD detection and LLMs for security; calibration issues; why frozen-encoder+linear head at mid-layer.

- IX. Conclusion
  - Restate insight: mid-layer intent features + adaptive selection enable low-FPR, drift-robust detection; summarize evidence and deployment implications.

- Appendix and Open Science
  - Algorithms, hyperparameters, seeds, envs; scripts/configs; result JSONs; plotting pipeline; extended figures and proofs.

- Figure/Table Plan (for discipline)
  - Figures (≤3 main): architecture overview; layer index vs performance curves; drift-strength stratified curves.
  - Tables (≤3 main): main TPR@1%FPR results (time/family OOD); ablations (selection/ layer/ freeze); threshold transfer stability.


## 中文大纲

- 摘要
  - 问题：开放世界与 i.i.d. 失配；生产要求固定工作点 FPR ≤ 1%，使模型对时间/家族漂移极其敏感、易老化。
  - 洞见：Transformer 中间层编码“意图级”稳定特征；自适应挑层可在低 FPR 下稳定性能。
  - 方法：日志文本化 → 冻结 28 层 Qwen3-0.6B 编码器 → 在时间/家族漂移模拟下自适应挑层 → 线性头+阈值迁移。
  - 结果：44,057 样本、448 家族；未见家族 TPR@1%FPR=99.7%，时间 OOD=99.74%；家族漂移较强基线+15–20%；阈值跨域迁移跌落<2%；提供可解释证据。

- I. 引言
  - 动机：低 FPR 与稳定性是部署核心；家族生命周期缩短导致适配缺口；离线强模型在线迅速老化。
  - 差距：序列/图/融合依赖捷径特征；随机划分泄漏；端到端 LLM 二分类在低 FPR 下校准与 PPR 不稳。
  - 核心洞见：层级语义；中间层更稳健；将语义编码（冻结 LLM）、抗漂移（挑层）与决策（线性）解耦以求稳。
  - 贡献（≤3 条）：
    - 自适应挑层得到抗漂移表示，在 FPR ≤ 1% 下对时间/家族 OOD 稳定。
    - 面向部署的评估：严格时间/家族划分、固定阈值测试、跨数据集阈值迁移；稳定性指标（PPR 方差、ECE）。
    - 强实证与复现：低 FPR 高准确且可解释，开放脚本与配置。

- II. 背景与问题范围
  - A. 设定与威胁模型
    - 监督式恶意软件检测（含良性/恶性标签）；生产 FPR 约束（≤1%）；部署期阈值固定；对手持续演化技术与家族。
  - B. 恶意软件的概念漂移分类
    - P(x, y) 分解；时间漂移与家族漂移的定义与运维影响；固定 FPR 下对 TPR 与 PPR 的冲击。
  - C. 评估协议与指标
    - 时间划分（无泄漏）、家族留一；在验证集设定 FPR=1% 的阈值并冻结；跨数据集阈值迁移。
    - 指标：TPR@1%FPR（主）、AUROC/AUPRC、PPR 稳定性、ECE/Brier；自助法区间；显著性检验。
  - D. 精炼相关工作（嵌入式）
    - 动态分析演进：序列→图→多源融合→LLM；低 FPR 与漂移下的局限；与零正样本正常性漂移的设定差异。

- III. 概览与动机
  - A. 系统总览
    - 流水线：CAPE 日志 → 文本化 → 冻结编码器（28 层）→ 分层特征 → 自适应挑层 → 线性头与固定阈值推断。
  - B. 控制–处理视角的鲁棒性选择
    - 验证集构造时间/家族 OOD 对；在 FPR=1% 下最大化最差 TPR 并最小化阈值位置漂移以选层。
  - C. 为什么中间层
    - 语义由局部→上下文→抽象的层级递进；中层（≈12–16）对 API/名称变化更不敏感，捕获“意图级”不变性。
  - D. 部署约束
    - 延迟/内存预算、批量推断、周级监测；低标注成本；安全的重选层/再校准流程。

- IV. MELD 方法
  - A. 行为日志文本化
    - 统一 API/事件命名；包含参数、文件/注册表/网络操作、进程树锚点；保留时间顺序与多进程上下文；去除环境噪声；可复现实模板。
  - B. 冻结语义编码器（Qwen3-0.6B）
    - 提取 28 层隐状态；缓存嵌入；为每层训练逻辑回归/线性 SVM；不微调以控过拟合与时延。
  - C. 漂移下自适应挑层（核心）
    - 验证划分：时间 OOD（t0–t1 vs t2–t3）、家族 OOD（训练家族 vs 留一家族）。
    - 每层流程：训练线性头；在 ID 验证集校准阈值至 FPR α（α=1%）；计算 TPR_id/TPR_ood 与阈值位置 z_id/z_ood（分位/分数锚点）。
    - 选择打分：s^(i) = min{TPR_id^(i), TPR_ood^(i)} − λ·|z_id^(i) − z_ood^(i)|，λ∈[0,0.5]；选 i* 最大者；对 λ 与 OOD 划分做灵敏度分析。
    - 可选校准罚项：加入 |ECE_id − ECE_ood| 或 |Brier_id − Brier_ood| 的小权重惩罚。
  - D. 阈值标定与迁移
    - 在验证集固定工作阈值（FPR=1%），测试冻结；跨数据集迁移评估可移植性（目标跌落<2%）；可用良性切片做温度/分位标定稳定 PPR。
  - E. 复杂度与部署
    - 推理一次前向+单层线性头；吞吐/延迟与内存；批量大小调优；回退策略。
  - F. 可解释性（运维向）
    - 选定层上的 token/片段归因；全局 PCA/分数分布位移；Top-K 事件/模板漂移；提供简明仪表盘，细例入附录。

- V. 实验与部署
  - A. 数据与划分
    - 规模：44,057/448；时间窗；预处理；家族分布与留一策略。
  - B. 基线与消融
    - 序列（LSTM/CNN）、图（TPG/TAPG）、多源融合（类 Nebula）、端到端 LLM；消融：不挑层/错层/微调 vs 冻结/不同编码器。
  - C. 协议与指标
    - 同 II-C；自助区间；显著性检验（如固定阈值的配对二项检验/McNemar）。
  - D. 主结果
    - 表：time-/family-OOD 的 TPR@1%FPR；相对提升；区间与显著性。
  - E. 消融实验
    - 层号影响；挑层收益；阈值位置稳定性；编码器变体。
  - F. 阈值迁移与稳定性
    - 跨数据集迁移跌落；PPR 方差；ECE/Brier；良性校准的鲁棒性。
  - G. 部署试点
    - 运行时与内存、批量吞吐；告警稳定性；事件案例；监测节奏。

- VI. 案例与分析
  - 漂移解释：良性模式位移、攻击战术变化；误报/漏报诊断；运维处置及效果。

- VII. 讨论与局限
  - 适用范围与边界（如虚拟迁移占主导）；算力/资源约束；伦理与安全；未来与正常性漂移监控（OWAD 风格）的结合。

- VIII. 相关工作
  - 安全领域的概念漂移（监督恶意检测 vs 零正样本异常检测）；拒识 vs 自适应；鲁棒特征工程的正交性。
  - 流式/时序的概念漂移；在低 FPR 与复杂安全数据中的局限。
  - OOD 检测与安全中的 LLM；校准问题；为何选择“冻结编码+中层+线性头”。

- IX. 结论
  - 重申洞见：中层意图特征+自适应挑层实现低 FPR 抗漂移检测；总结证据与部署启示。

- 附录与开放科学
  - 算法、超参、随机种子与环境；脚本/配置；结果 JSON；制图流水线；扩展图表与证明。

- 图表规划（自律）
  - 图（≤3）：架构；层号–性能曲线；漂移强度分层曲线。
  - 表（≤3）：主结果（time/family OOD 的 TPR@1%FPR）；消融（挑层/层号/冻结）；阈值迁移稳定性。

