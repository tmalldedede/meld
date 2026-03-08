# 任务追踪

在着手任何任务之前，请先通读最新版 `agents.md` 与 `meld2.0_latex/meld2.0_ieee.pdf`，确保对论文现状与协作契约有完整理解。

## 待办（Active）

- [ ] **收口《电子学报》稿件（Owner: sky2；Due: 2026-03-10）**  
  - ~~字数压缩已不再需要。~~
  - 替换所有投稿占位符：作者名、单位、基金号、邮箱，以及文末 `Background` 中的泛化资助语句。  
  - `流行度偏移评估` 目前只在正文中宣称已报告，但文内没有结果表或附录指向；需补实验，或删除该承诺并解释原因。  
  - 文末 `创新性说明` 仍残留“跨18个月”“TPR提升29个百分点”等旧口径数字；需与当前正文和主结果表统一。  
  - 关联：`meld_ew2026/meld_dzxb.tex`、`meld2.0_latex/revision_report.tex`。

- [x] **翻译腔遗留修改（6处，Done: 2026-03-08）**
  - 已修改：数据集末段拆为3段+沙箱配置改短句、数据集首段分号改句号、编码器范式长句拆分、威胁模型假设拆句、方法选型理由拆句、创新性说明编号改自然串联
  - 关联：`meld_ew2026/sections/` 各文件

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

- [x] **收口《电子学报》稿件的 4--8 号问题（Owner: sky2；Done: 2026-03-06）**  
  - 已统一《电子学报》稿件中的基线名单与结果表，仅保留主表实际报告的方法，并明确 Qwen3-0.6B / LLaMA2-7B 只用于层剖面分析。  
  - 已删除无表格支撑的 `家族域外 AUROC=0.9998` 与 `提示式LLM正预测率 0.162--0.913` 表述，改为与现有表格一致的指标描述。  
  - 已澄清“第11--15层组”与“最终采用第15层”的关系，并在表题中说明表1报告的是组内层均值。  
  - 已弱化“天然校准”“彻底消除维护负担”等过强措辞，并补入 MELD-DS-448 研究版本的获取地址。  
  - 已通过新增本地 `ctex-fontset-macnew.def`、移除 `cite` 包、显式设置 `\citestyle{super}` 和修正 `multicols` 配置，打通 `latexmk -xelatex` 编译链，成功生成 `/tmp/meld_dzxb_fixcheck8c/meld_dzxb.pdf`。  
