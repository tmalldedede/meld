# OWAD (Handongqi) Paper Outline — Bilingual Markdown

## English Outline

- Abstract
  - Open-world i.i.d. mismatch and concept drift; proposes OWAD to detect, explain, and adapt normality shift with low labeling; validated on long-term datasets and an initial deployment.

- I. Introduction
  - Motivates zero-positive anomaly detection; shows vulnerability to normality shift; sets goals: unsupervised detection, actionable explanation, effective adaptation.

- II. Background and Problem Scope
  - A. Deep Learning Approaches for Anomaly Detection
    - Reviews normal-/abnormal-confidence paradigms trained on normal data; typical DL models and limits.
  - B. Representative Security Applications
    - Summarizes NIDS, log anomaly detection, and APT tracing; data traits affecting drift.
  - C. Problem Scope and Definition
    - Formalizes concept drift; defines control vs treatment feature spaces; defines normality shift as change in P(f(x) | x ∈ XN).

- III. Overview and Motivation
  - A. Overview and Simplified Example
    - Online workflow with periodic data collection; control–treatment pairing across windows.
  - Why Output Calibration?
    - Uncalibrated outputs hinder statistical tests; motivates monotonic, non-linear calibration on normal data.
  - Why Shift Explanation?
    - Operators require evidence; identify drift-inducing samples/patterns to support updates.
  - Why Shift Adaptation?
    - Update to new normality while preserving prior valid distribution (avoid forgetting).

- IV. Methodology of OWAD
  - A. Anomaly Detection Calibrator
    - Monotonic non-linear calibration (e.g., isotonic/piece-wise) using only normal samples to produce meaningful confidences.
  - B. Shift Detection
    - Distribution-level tests on calibrated outputs between control and treatment; avoids label dependence.
  - C. Shift Explanation
    - Optimization to locate influential samples/regions causing shift; generates operator-facing evidence.
  - D. Shift Adaptation
    - Regularized updates with parameter-importance constraints to generalize without degrading old normality.

- V. Evaluation and Deployment
  - Datasets/settings across three security apps; baselines (lifelong learning, drift detection); protocols/metrics; improved adaptation with less labeling; initial SCADA deployment.

- VI. Case Studies and Analysis
  - Real shift patterns, FP/FN root causes, and operational recommendations.

- VII. Discussion and Limitations
  - Assumptions, scope boundaries, risks, and future directions.

- VIII. Related Work
  - Concept Drift in Security Applications
    - Supervised vs zero-positive settings; rejection vs adaptation; robust features as orthogonal.
  - Concept Drift in Streaming Data
    - Sliding-window stats/error-rate tests and limits for complex security data.
  - Out-of-Distribution (OOD) Detection
    - Supervised OOD focus vs distribution-level normality shift in zero-positive settings.

- IX. Conclusion
  - Recaps contributions: unsupervised detection, explanation, and adaptation of normality shift; practical impact.

- Appendix
  - Algorithmic details, abnormal-confidence variant, additional figures/derivations, implementation notes.


## 中文大纲

- 摘要
  - 指出开放世界与 i.i.d. 失配、概念漂移；提出 OWAD：无监督检测、解释与自适应正常性漂移，标注成本更低；在长期真实数据与一次部署中验证。

- I. 引言
  - 动机：零正样本异常检测易受正常性漂移影响；目标：无监督检测、可操作解释、有效自适应。

- II. 背景与问题范围
  - A. 深度学习异常检测方法
    - 概述正常置信/异常置信两类范式，仅用正常数据训练；常见模型与局限。
  - B. 代表性安全应用
    - 网络入侵、日志异常、APT 检测流程；与漂移相关的数据特性。
  - C. 问题范围与定义
    - 形式化概念漂移；定义控制/处理特征空间；将正常性漂移定义为 P(f(x) | x ∈ XN) 的变化。

- III. 概览与动机
  - A. 总览与简化示例
    - 在线工作流：周期采集与控制–处理配对。
  - 为什么要输出校准？
    - 未校准分布难以统计检验；提出基于正常数据的单调、非线性校准。
  - 为什么要解释漂移？
    - 运维需要证据；定位诱发漂移的样本/模式以支撑更新。
  - 为什么要自适应？
    - 在不遗忘既有正常性的前提下适配新分布（防遗忘）。

- IV. OWAD 方法
  - A. 异常检测校准器
    - 仅用正常样本进行单调非线性校准（如保序/分段线性），获得可用置信度。
  - B. 漂移检测
    - 基于校准输出在控制与处理间做分布级检验；不依赖异常标签。
  - C. 漂移解释
    - 通过优化寻找关键影响样本/区域；生成面向运维的解释证据。
  - D. 漂移自适应
    - 引入参数重要性与正则约束，在适配新正常性的同时保持旧分布性能。

- V. 实验与部署
  - 三类安全任务的数据与设置；基线（终身学习、漂移检测）；评估协议与指标；更优适配与更低标注；SCADA 初步部署。

- VI. 案例与分析
  - 真实漂移模式、误报/漏报根因与运维建议。

- VII. 讨论与局限
  - 假设、适用边界、风险与未来工作。

- VIII. 相关工作
  - 安全领域的概念漂移
    - 监督 vs 零正样本；拒识 vs 自适应；鲁棒特征工程的互补性。
  - 流式数据的概念漂移
    - 滑窗统计/错误率方法及其在复杂安全数据中的局限。
  - 分布外（OOD）检测
    - 监督 OOD 关注点与零正样本正常性漂移的差异。

- IX. 结论
  - 总结：无监督检测、解释、自适应正常性漂移；强调实践价值。

- 附录
  - 算法细节、异常置信情形、更多图表/推导与实现说明。

