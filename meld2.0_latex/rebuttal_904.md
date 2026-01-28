# S\&P 2026 Cycle 2 论文 #904 Rebuttal（中文草案）

说明：本回应按“审稿人/问题—回应—改动与新增实验—定位”逐点组织，定位以文件/小节标注。

| 审稿人/问题ID | 审稿要点 | 回应（摘要） | 改动与新增实验 | 定位（文件/小节） |
|---|---|---|---|---|
| A-1 | 威胁模型假设沙箱完整性不现实 | 认同。我们将把“沙箱完全不可规避”的假设改为“具备常见反规避加固但仍可能被高级规避影响”的条件假设，并将性能解读限定为“在可观测行为下的检测能力”。 | 更新 Threat Model；补充部署建议（多沙箱/随机化/多窗口）。 | `chapters/04_threat_model.tex` Threat Model；`chapters/08_discussion.tex` Limitations |
| A-2 | 截断 API 调用易被规避 | 认同。我们将把前缀截断改为“前缀+尾部+随机窗口”的混合采样，并做截断/窗口化敏感性分析。 | 新增截断敏感性实验与表格。 | `chapters/05_method.tex` Textualization；`chapters/13_appendix.tex` Truncation Sensitivity |
| A-3 | 数据集恶意/良性比例不合理（C3） | 认同。我们会明确自然比例与平衡采样的目的，并补充真实比例/多比例（如 1:10、1:50）评估。 | 新增 prevalence-shift 评估与说明。 | `chapters/06_dataset.tex` Dataset；`chapters/07_experiments.tex` Setup；`chapters/13_appendix.tex` Prevalence-Shift |
| A-4 | Family-OOD 可能违反时间约束 | 认同。我们将增加“时间受限的 LOFO”，确保训练/验证仅使用早期时间窗，测试使用后续时间窗。 | 新增 time-filtered Family-OOD 评估表。 | `chapters/07_experiments.tex` Setup；`chapters/13_appendix.tex` Temporal Family-OOD |
| A-5 | RQ1 层选择可能用到测试集 | 澄清：层选择仅使用训练/验证，不触及测试集；将于文中显式注明，并在附录给出流程图说明。 | 文内明确“训练/验证用于层选择，测试仅用于最终评估”。 | `chapters/05_method.tex` Layer Selection；`chapters/07_experiments.tex` RQ1 |
| A-6 | 与拒绝机制对比有意义 | 认可建议。我们将把拒绝机制作为相关工作与讨论中的对照，并在附录加入对比说明（若实验可行则补充结果）。 | 讨论补充；视算力补充实验。 | `chapters/08_discussion.tex` Discussion；`chapters/13_appendix.tex` Additional Baselines |
| A-7 | 基线应包含真正 SOTA | 认同。将补充 Zhang AAAI 2020 与 Li C\&S 2022 的对比，至少作为附录基线（按可复现性约束）。 | 新增 SOTA/现代嵌入基线。 | `chapters/07_experiments.tex` Baselines；`chapters/13_appendix.tex` Additional Baselines |
| A-8 | 低熵 API 定义不清 | 认同。将补充“低熵”判定标准（高频且参数分布熵低）与示例。 | 方法段补充定义与阈值说明。 | `chapters/05_method.tex` Evidence Triage |
| B-1 | 层选择泛化性不充分 | 认同。我们将把“层选择有效”表述收敛为“在部分模型上成立”，并在讨论中强调模型相关性；同时补充跨模型分析。 | 讨论与附录更新。 | `chapters/08_discussion.tex` Discussion；`chapters/13_appendix.tex` Extra Baselines |
| B-2 | 预训练泄漏风险 | 认同该风险。我们将新增“模型发布日期后样本/家族子集”的评估，并加入更早发布模型的对照。 | 新增 leakage-controlled 评估。 | `chapters/07_experiments.tex` Setup；`chapters/13_appendix.tex` Leakage Control |
| B-3 | 良性样本来源不清楚 | 认同。将明确良性样本来自公开 cleanware 集合、过滤规则与时间覆盖，并在附录列出来源清单与脚本。 | Dataset 与 Appendix 补充。 | `chapters/06_dataset.tex` Dataset；`chapters/13_appendix.tex` Benign Sources |
| B-4 | 关键特征可解释性不足 | 认同。将新增“仅 MELD 正确”的案例研究，展示关键片段/证据来源。 | 新增 qualitative case studies。 | `chapters/13_appendix.tex` Case Studies |
| B-5 | 平衡测试集不现实 | 认同。正文保留平衡设置用于可比性，同时新增真实比例/多比例评估并在讨论中解释影响。 | prevalence-shift 评估与讨论。 | `chapters/07_experiments.tex` Setup；`chapters/08_discussion.tex` Discussion |
| B-6 | 沙箱配置缺失 | 认同。已补充 CAPE 版本、OS 镜像、分析时长、网络策略，并明确反规避配置（CAPE debugger + fake-rdtsc、human 交互、DLL loader 伪装）。 | Appendix 新增配置说明与引用。 | `chapters/13_appendix.tex` Sandbox Configuration |
| B-7 | 嵌入基线过时 | 认同。将新增现代嵌入模型（code-aware embedding）基线。 | Additional baselines。 | `chapters/07_experiments.tex` Baselines；`chapters/13_appendix.tex` Additional Baselines |
| B-8 | 建议使用百分比 | 认同并修订：以“50%/50%”替代“1:1”。 | 文内措辞更新。 | `chapters/07_experiments.tex` Setup |
| B-9 | “沙箱注释”不清晰 | 认同。将说明沙箱注释指 CAPE signatures/IOC 规则匹配与配置提取标注。 | 术语说明补充。 | `chapters/02_technical_background.tex`/`chapters/13_appendix.tex` |
