# 任务追踪

在着手任何任务之前，请先通读最新版 `agents.md` 与 `meld2.0_latex/meld2.0_ieee.pdf`，确保对论文现状与协作契约有完整理解。

## 待办（Active）

- [ ] **补齐 / 实现文本化知识库逻辑**  
  - 方法章节描述了 21 个关键 API 与 84 个敏感模式、Top-$k$ 取舍等规则，但 `src/capejson2md-rs` 目前仅输出静态汇总。需在 Rust/Python 实现排序、去噪与 ATT\&CK 标注，或调整论文表述。  
  - 关联：`src/capejson2md-rs/src/main.rs`、`chapters/05_method.tex`。

- [ ] **完善漂移监控流程**  
  - 训练脚本现已输出分数直方图与阈值，但尚未提供运行时 KL-score 计算示例。需要补充监控脚本或在附录中给出操作指南。  
  - 关联：`src/lec/train_lec.py`、`experiments/` 目录。

- [ ] **补充 Time-OOD 低 FPR 指标或修订论文文案**  
  - 时间划分目前只给整体 F1/AUC。若要保持“低 FPR 上仍领先”的论述，需要提供 TPR@1\%/0.1\% 等数据；否则需在正文弱化相关表述。  
  - 关联：`chapters/07_experiments.tex`。

- [ ] **说明 LOFO 覆盖范围及样本规模**  
  - 需在实验段或附录中补充被留出家族的数量/覆盖率，并讨论局限，避免评审误解。  
  - 关联：`chapters/07_experiments.tex`。

- [ ] **确认 0.1\% FPR 阈值求法**  
  - 方法描述使用 GPD 外推，但代码当前只支持固定分位。需实现 GPD 版本或调整文本。  
  - 关联：`chapters/05_method.tex`、`src/lec/train_lec.py`。

- [ ] **清理遗留实验稿件**  
  - `meld2.0_latex/chapters/07_experiments_legacy.tex` 是否保留需要决策；若无用，应移入 `archive/` 并更新 `CLAUDE.md`。  
  - 关联：`chapters/07_experiments_legacy.tex`。

- [ ] **处理附录大图的版面空白**  
  - `figure*` 仍导致附录页布局空白，需要改为单栏或手动调整。  
  - 关联：`chapters/13_appendix.tex`。

## 已完成（Done）

- *(空，详见 `done.md`)*
