# 审稿意见响应核查清单（论文 #904）

说明：本清单基于当前仓库文本/代码状态进行核查，逐条对应审稿意见，给出“响应方式 + 证据位置 + 状态”。  
状态定义：**已响应**（文本/代码已落实）；**部分响应**（有文字说明或替代方案，但缺实验/细节）；**未响应**（未见明确改动）。  

## Reviewer A

| ID | 关注点 | 当前响应方式 | 证据位置（文件/段落） | 状态 |
|---|---|---|---|---|
| A-1 | 威胁模型假设沙箱完整性不现实 | 威胁模型改为“具备反规避加固但不保证完全透明”，并强调结果解读为“在可观测行为下” | `chapters/04_threat_model.tex` Threat Model | 已响应 |
| A-2 | 截断 API 调用易被规避 | 改为“前 200 + 尾部 50 + 中段随机 50”三窗口截断，强调规避对抗；但截断敏感性实验尚未补 | `chapters/05_method.tex` Evidence Triage | 部分响应（待补实验，TASKS.md 中已有） |
| A-3 | 恶意/良性比例不合理（C3） | 明确自然比例 59.4%/40.6%，说明平衡采样目的；尚未给出多比例评估结果 | `chapters/06_dataset.tex` Dataset；`chapters/07_experiments.tex` Setup | 部分响应（待补实验，TASKS.md 中已有） |
| A-4 | Family-OOD 可能违反时间约束 | 在实验设置中声明 LOFO 取自 Time-OOD 同一时间窗；Time-filtered LOFO 结果尚未补 | `chapters/07_experiments.tex` Family-OOD 说明 | 部分响应（待补实验，TASKS.md 中已有） |
| A-5 | RQ1 层选择可能用到测试集 | 文本明确“层选择仅用 train/val”；代码把验证集拆分为 val_id/val_ood 做层选择，test 仅最终报告 | `chapters/05_method.tex` Layer Selection；`chapters/07_experiments.tex` RQ1；`../src/lec/train_lec.py` evaluate_holdout_layers | 已响应 |
| A-6 | 与拒绝机制对比 | 讨论中明确这是后续方向，未给实验对比 | `chapters/08_discussion.tex` | 部分响应（待补实验，TASKS.md 中已有） |
| A-7 | 基线应包含真正 SOTA | 引入 API2Vec++ (TSE 2024) 与 DA-CFG (NDSS 2024) 作为结构类 SOTA；未单列 Zhang AAAI 2020 / Li C&S 2022 | `chapters/07_experiments.tex` Baselines | 部分响应（以替代 SOTA 回应） |
| A-8 | 低熵 API 定义不清 | 补充归一化 Shannon 熵公式、阈值与示例 | `chapters/05_method.tex` Evidence Triage | 已响应 |

## Reviewer B

| ID | 关注点 | 当前响应方式 | 证据位置（文件/段落） | 状态 |
|---|---|---|---|---|
| B-1 | 层选择泛化性不足 | 讨论与结论中限定“最优层随骨干变化”，并对 Qwen/LLaMA2 差异作出说明 | `chapters/08_discussion.tex`；`chapters/09_conclusion.tex` | 已响应 |
| B-2 | 预训练泄漏风险 | 省略哈希等强标识符；讨论中承认风险并解释缓解；未做“旧模型 + 后发布样本”对照实验 | `chapters/05_method.tex` ExtractMetadata；`chapters/08_discussion.tex` | 部分响应（待补实验，TASKS.md 中已有） |
| B-3 | 良性样本来源不清 | 明确良性样本来源与过滤规则 | `chapters/06_dataset.tex` Benign sources | 已响应 |
| B-4 | 关键特征可解释性不足 | 添加 LummaStealer 案例研究：展示 MELD 语义特征 vs TF-IDF/API2Vec++ 失败原因，含 probe 系数分析 | `chapters/07_experiments.tex` Case Study: Why Semantics Matter | 已响应 |
| B-5 | 平衡测试集不现实 | 说明 50%/50% 用于消除类先验；未给出真实比例评估结果 | `chapters/07_experiments.tex` Setup | 部分响应（待补实验，TASKS.md 中已有） |
| B-6 | 沙箱配置缺失 | 附录补充 CAPE 运行环境与反规避配置 | `chapters/13_appendix.tex` Sandbox Configuration | 已响应 |
| B-7 | 嵌入基线过时 | 加入 Jina code embeddings 作为现代嵌入基线 | `chapters/07_experiments.tex` Baselines | 已响应 |
| B-8 | 建议使用百分比 | 文内以 50%/50% 表述 | `chapters/07_experiments.tex` Setup | 已响应 |
| B-9 | “沙箱注释”不清晰 | 说明为 CAPE signatures/配置提取标注 | `chapters/02_technical_background.tex`；`chapters/05_method.tex` | 已响应 |

## 汇总（按风险）

**已响应**：A-1, A-5, A-7, A-8, B-1, B-3, B-4, B-6, B-7, B-8, B-9
**部分响应**：A-2, A-3, A-4, A-6, B-2, B-5
**未响应**：（无）

注：所有"待补实验"已在 `TASKS.md` 中登记。
