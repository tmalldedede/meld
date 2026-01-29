---
title: 严谨科研论文撰写指南
author: Codex 助手
---

## Workspace Context
- 行为数据： 包含 CAPE 沙箱抓取的黑白样本 JSON；对应的 Markdown 版本位于 。
- 文本化工具： 可执行位于 ，用于把 CAPE JSON 转成自然语言 Markdown；所有基于行为日志的描述须通过该工具生成或校对。
- 模型目录：默认 Qwen3-0.6B 模型放在 ，禁止随意移动；若需更新，须记录版本与 commit。
- 旧工程：2024-11-04 起历史 LaTeX 工程归档到 ，仅供取材；主稿一律在  维护，入口 。

## Hard Constraints for Contributors
1. **模板保护**：禁止直接修改官方模板 （即 IEEE S&P 提供的  套件）。章节预览如需单独编译，应另建临时入口，完成后删除。
2. **投稿目标**：除非另行指示，目标 venue 固定为 IEEE Symposium on Security and Privacy (IEEE S&P)。必须遵循其匿名化、页数（13+2 页规则）与 Artifact Evaluation 指南，并使用上条模板。
3. **匿名合规**：正文、脚注、补充材料和代码链接不得包含任何身份信息；自引一律用第三人称描述（如 “Prior work [X] …”），附录亦同。
4. **引用管理**：主文引用集中在 ；章节预览若需裁剪，引用 。每次添加引用必须执行 This is pdfTeX, Version 3.141592653-2.6-1.40.27 (TeX Live 2025) (preloaded format=pdflatex)
 restricted \write18 enabled.
entering extended mode
! I can't find file `→'.
<*> → 
        bibtex → pdflatex ×2
(Press Enter to retry, or Control-D to exit)
Please type another input file name: ! I can't find file `→'.
<*> → 
        bibtex → pdflatex ×2
(Press Enter to retry, or Control-D to exit)
Please type another input file name: 
! Emergency stop.
<*> 
    
!  ==> Fatal error occurred, no output PDF file produced!
Transcript written on texput.log. 并确认无 。
5. **Method 同步**： 为主稿；如在其他入口或 Markdown 导出里编辑方法段落，必须在合入前保持这一文件权威。
6. **文件整洁**：禁止把临时 PDF、日志输出、IDE 目录留在仓库；辅助调试完即删，必要产物统一放在  或 。
7. **实验可复现**：任何表格/图均需在 caption 或正文说明来源日志（例如 ）与随机种子集合 ；若修改数值，须同步更新说明文字。
8. **语言约束**：LaTeX 源中严禁出现中文；如需中文背景说明，放在独立注释文档。
9. **标点与符号**：禁止使用中文破折号或其它全角符号；范围用 en dash（），强调用括号或分号。
10. **英文风格**：所有正文、图表、脚注、附录必须遵循 IEEE Editorial Style Manual——使用正式、客观、技术化且简洁的美式英文；术语拼写以 Merriam-Webster 最新版为准；引用、缩写、数字和单位的写法按 IEEE Reference Guide 执行，若与会议模板冲突则以官方模板说明优先。
11. **术语一致性**：首次出现的缩写需定义（例如 “Time-OOD (time-based out-of-distribution) 评估 …”）；若新增术语，需在文档末尾建词汇表或在 （若存在）同步。
12. **Task 记录**：凡是发现的 TODO/后续事项必须写入 ，标明负责人与截止时间；完成后更新状态。

## Writing Workflow
### 写作前准备
- 明确问题、受众和一句话目标；列出贡献点与可验证证据。
- 整理相关工作：按照主题/方法分类，记录每篇文献的贡献、局限和可复现性。
- 制作复现材料清单：代码、数据、依赖环境、脚本及配置。

### 结构指引（S&P 主线）
1. **Abstract**：动机 + 方法 + 关键结果（含量化指标）+ takeaway。
2. **Introduction**：Problem → Literature gap → Insight → Method preview → Contributions（逐条文字描述，非列表）。
3. **Background/Threat Model/Motivation**：保持符号统一；若威胁模型更新，必须同步方法与实验假设。
4. **Method**：问题定义、模型结构、算法流程、假设、伪代码、复杂度分析；新增参数需说明来源与默认值。
5. **Dataset & Experiments**：数据来源、划分、预处理、指标；对比方法配置；主结果 + Time-OOD + Family-OOD + 消融 + 讨论。
6. **Discussion/Limitations/Ethics/Open Science**：覆盖风险、适用范围、开源计划、伦理声明。

### 实验与数据规范
- 统一随机种子 ；若需更多种子，写明原因。
- Time-OOD、Family-OOD、Ablation 三类实验为最低要求；删除任何一类需在  记录理由。
- 表格使用 SI 单位，最佳成绩可加粗；图表需轴标签、图例、误差条及数据来源说明。
- 统计显著性：报告均值 ± 标准差或置信区间；必要时加显著性检验。

### 复现与开放科学
- 所有代码仓库、运行脚本、环境配置需在 Open Science/附录列出链接或可下载信息。
- 若存在商业/安全限制，提供等价的开放数据或仿真方案。

## Submission Checklist（IEEE S&P）
1. 页数：正文 ≤ 13 页，参考文献 ≤ 2 页；附录另计但需标注 “Supplementary (Not for review)” 如模板要求。
2. 匿名：移除作者、机构、致谢、资助、Git 仓库可识别信息；自引改为第三人称。
3. 模板：使用 （oakland20XX.cls 套件），禁止改 CLS。
4. 语言：检查是否符合 IEEE Editorial Style（语态、拼写、缩写）；引用格式无误。
5. 贡献与威胁模型：Introduction 必须清晰列出贡献，并在 Threat Model 中描述攻击者能力、假设与范围。
6. 实验覆盖：Time-OOD、Family-OOD、Ablations、Calibration 四块缺一不可；若暂缺，提交前需补齐或写明原因。
7. Artifact 准备：若计划参加 AE，提前冻结代码/数据、编写 README、列出依赖。
8. 伦理与开源：在 Ethics/Open Science 节交代数据来源、潜在风险、合规承诺、开源计划。
9. 最终检查：Rc files read:
  NONE
Latexmk: This is Latexmk, John Collins, 27 Dec. 2024. Version 4.86a.

Latexmk: No file name(s) specified on command line, and no files match the
patterns in the default list.
Use
   latexmk -help
to get usage information 清理后重新构建，确保无 、、（若不可避免需注释说明）。

## USENIX Security 2026 CFP 要求（仅在明确指示切换投稿目标时适用）
- **注册与作者**：必须在投稿截止前一周完成注册；注册后作者列表不可更改（以 CFP 为准）。
- **匿名合规**：文中不得包含作者身份信息、致谢、资助、机构或可识别的仓库链接；自引用第三人称描述。
- **模板与排版**：必须使用官方 USENIX Security 模板，禁止修改模板或进行“挤压版式”；Letter、双栏、10pt Times、12pt leading、版心 7"×9"。
- **页数限制**：主文 ≤ 13 页；必须包含两个必需附录，每个最多 1 页。
- **必需附录名称与位置**：必须包含标题为 **“Ethical Considerations”** 和 **“Open Science”** 的附录，且两者需紧跟主文、置于参考文献和任何可选附录之前。
- **开放科学**：Open Science 附录需给出 artifacts 位置；投稿时 artifacts 必须可访问，若不可访问需说明原因；提交链接必须匿名。
- **参考文献与附录**：初稿参考文献与可选附录页数不限（审稿人可忽略可选附录）；最终 Camera-ready 总页数受限（以 CFP 为准）。

## 自检清单
- [ ] 研究问题、威胁模型、贡献是否清晰可辨，且在 Introduction 中逐一落地？
- [ ] 方法描述是否足够让同行实现（定义、伪代码、复杂度、默认参数）？
- [ ] 实验是否覆盖时间/家族分布偏移、消融、鲁棒性、校准、限制？
- [ ] 数据、指标、表格与文字是否一一对应，数值来源是否可追溯？
- [ ] 结论是否与证据匹配，并明确限制/未来工作？
- [ ] 复现材料（代码、日志、脚本、环境说明）是否完整，链接可访问？
- [ ] 匿名化、模板、页数、语言、引用、伦理声明、artifact 信息是否全部符合 IEEE S&P 要求？

---
若需新增约束或修改流程，请先在  提出，确保所有贡献者共享同一写作契约。
