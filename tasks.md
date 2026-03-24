# 任务追踪

在着手任何任务之前，请先通读最新版 `agents.md` 与 `meld2.0_latex/meld2.0_ieee.pdf`，确保对论文现状与协作契约有完整理解。

## 待办（Active）

- [ ] **收口《计算机学报》严格模板版（Owner: sky2；Due: 2026-03-25）**  
  - 进展（2026-03-24）：`cjc/meld_cjc_from_dzxb.tex` 已切回原模板编译路线：当前使用 `CJKutf8 + cite + pdflatex`，并新增 `cjc/references_numeric.tex` 承接数值型参考文献，最新产物已在 `/tmp/cjc_strict_check/meld_cjc_from_dzxb.pdf` 通过 `pdflatex` 生成。  
  - 进展（2026-03-24，晚）：已继续按三位评审意见修改 `cjc/sections/`：重写引言首段与动机衔接、统一“线性探测分类器 / 主干编码器”术语、补强中间层优势的理论解释、修正文数据与实验条件表述，并重绘 `cjc/figures/meld_architecture_v2.pdf` 使其按线性流程展示“算法1文本化 → 算法2选层 → 选择第 $i^\star$ 层 → 分类判定”。  
  - 当前剩余：首页仍有 `Float too large` 告警，且前言区作者/基金/DOI 等仍为占位信息；正文与参考文献仍有若干 `overfull/underfull` 告警，需要继续做版式压缩与句法拆分。  
  - 当前剩余：`cjc/sections/*` 仍是从《电子学报》版本迁入的 UTF-8 正文，虽然已与 `dzxb` 物理解耦，但中文行文和图表组织仍需按《计算机学报》风格再润一轮。  
  - 关联：`cjc/meld_cjc_from_dzxb.tex`、`cjc/references_numeric.tex`、`cjc/sections/`。

- [x] **固化“一次性全面重跑”实验入口（Owner: sky2；Done: 2026-03-09）**  
  - 进展（2026-03-08）：已补 `src/utils/time_split.py`，修复 `train_lec.py` 中 `time_ood` 依赖缺失的问题；同时为 `text_baselines.py` 增加 `time_ood/dir` 协议支持，避免 TF-IDF 对照落成随机 holdout。  
  - 进展（2026-03-08，晚）：已为 `train_lec.py` 增加 `layer_pooling`、`candidate_layers`、`selection_strategy`，可在同一套 full-cache 特征上对比自适应选层、`\lambda=0`、ID-only 选层、最后层和 `L11--L15` 均值层组。  
  - 进展（2026-03-08，晚2）：已新增 `experiments/suites/time_ood_one_shot.json`，把 Time-OOD 主实验与关键同骨干/同输入对照收敛为单条 `run_suite` 命令。  
  - 进展（2026-03-09，凌晨）：已新增 `src/utils/split_spec.py` 与 `scripts/prepare_family_ood_split.py`，打通 `split_spec` 协议，并生成 `family_ood_lofo_spec.json`；`experiments/suites/family_ood_core.json` 已在 `h200` 完成 dry-run，且已排队在 low-FPR suite 之后自动执行。  
  - 进展（2026-03-09，清晨）：`h200` 上三段后台链路仍在持续推进，当前状态为 `time_ood_lec_only` 运行中，`time_ood_lowfpr_one_shot` 与 `family_ood_core` 保持排队；最新日志显示 LEC 正在重新编码一组 `26,100` 条 train 特征缓存，进度约 `21\%`。  
  - 进展（2026-03-09，下午）：`h200` 上三段后台链路已全部完成，`time_ood_one_shot_lec`（5/5）、`time_ood_lowfpr_one_shot`（7/7）与 `family_ood_core`（32/32）均成功退出；最终结果已落盘并开始回填 IEEE S\&P 主稿。  
  - 收口说明：一键入口、低 FPR 入口与 Family-OOD split-spec 均已打通；后续只剩论文主表汇总与版式清理，不再需要继续补“能否一次跑完”的工程接线。  
  - 关联：`src/lec/train_lec.py`、`src/baselines/text_baselines.py`、`src/utils/time_split.py`、`experiments/suites/time_ood_one_shot.json`、`experiments/README.md`。

- [ ] **修复 dzxb 版本外审高风险项（Owner: sky2；Due: 2026-03-11）**  
  - 进展（2026-03-08）：已完成文稿层修复，包括重写 `method.tex`/`experiments.tex` 中的选层口径，补入独立“相关工作 / 威胁模型 / 讨论”章节，并在正文中加入“同骨干末层对照 + 同输入 TF-IDF 对照”的直接论证。  
  - 进展（2026-03-08，晚）：考虑到当前无法补跑新实验，已进一步将摘要、方法、实验、结论中的相关表述收紧为“现有证据支持”的强度，避免把未完成的同骨干扩展对照写成既成事实。  
  - 进展（2026-03-08，晚2）：已在 `dataset.tex` / `discussion.tex` 中补入精确去重、时间切分、开发/测试隔离与未完成谱系级近重复审计的边界说明，并开始收口中文期刊版式问题（图表前缀与架构图错字）。  
  - 进展（2026-03-08，晚3）：已按“中间层是更好的抗漂移低误报部署点”重写摘要、引言、实验主链、结论与创新性说明，并将文本化、复杂度和案例分析降为补充证据。  
  - 进展（2026-03-09，傍晚）：重新审阅 `meld_ew2026` 当前稿后，确认仍有 5 个会显著影响外审判断的阻断项：`discussion.tex` 与主表数字不一致、正文缺少 API2Vec++/DA-CFG 等领域基线的定量主表、`dataset.tex` 中公开数据链接可能破坏双盲、Time-OOD 仍是“恶意按时间切、良性随机切”的近似协议、以及“FLOPs/时延下降 46.4%/32.4%”缺少可复核实验支撑。  
  - 进展（2026-03-09，傍晚2）：已按外审最敏感的两条质疑收紧主张强度：将《电子学报》稿的标题、摘要、引言、方法、讨论、结论与创新性说明统一改为“面向分布偏移场景的低误报部署表示”口径，并在正文中显式承认 `Time-OOD` 仅为“恶意按时间切、良性按比例随机划分”的不对称压力测试，以及谱系级近重复审计尚未完成；同时删除了无正式加速实验支撑的“46.4\% FLOPs / 32.4\% 时延下降”主结论。  
  - 进展（2026-03-09，傍晚3）：已进一步清理《电子学报》稿中对 API2Vec++ / DA-CFG 的不当暗示：当前主实验和案例分析不再把它们写成“已在统一 one-shot 协议下公平复现并直接可比”的基线；方法和实验部分已明确说明，这两类跨模态结构化方法目前仅保留在相关工作中讨论，待获得与现行 manifest / split / 日志对齐的可复现实验流水线后，再决定是否回填主表。  
  - 进展（2026-03-09，晚）：已将官方 `dtrizna/nebula` 仓库接入 `third_party/nebula`，并新增 `src/utils/json_splits.py` 以把现有 `time_ood / split_spec` 的 Markdown 协议映射回同 stem 的原始 JSON 报告；`src/baselines/nebula_baseline.py` 已重写为可运行的 `holdout / cv / dir / time_ood / split_spec` runner，`src/experiments/train_nebula.py` 也已补上相同协议入口，同时新增 `experiments/suites/nebula_external_core.json` 作为外部动态基线的一键入口。  
  - 进展（2026-03-09，晚2）：已在 `h200` 上完成两类 Nebula 烟雾测试：一是用 `nebula-baseline` 专用 venv 实跑 `time_ood` 预训练推理最小样本，成功落盘 `experiments/results/nebula_smoke_time_ood.json`；二是实跑 `train_nebula.py` 的 `time_ood` 最小微调，成功落盘 `experiments/results/nebula_train_smoke/summary.json` 与模型权重。过程中顺手修复了 3 处真实问题：损坏 `wandb` 依赖导致的 import/summary 崩溃、`train_nebula.py` 的缓存键过宽与 split 校验缺失、以及 Nebula upstream `time_budget` 分支不可用时的 wrapper 回退逻辑。  
  - 进展（2026-03-10，中午）：`nebula_external_core` 已在 `h200` 全量跑完，但结果接近随机，不能作为论文主表里的可信外部基线；当前已切换为 `train_nebula` 微调路线，并继续补了 4 处工程修复：`train_nebula.py` 接入 CAPE-to-Speakeasy 适配、支持显式 `cuda:0`、支持 `seeds` 聚合输出、以及在 `run_suite.py` 中新增 `train_nebula` runner。对应正式入口 `experiments/suites/nebula_finetune_core.json` 已完成本地 dry-run，并在 `h200` 上通过 `cuda:0` 微调 smoke，正式后台任务已启动，日志位于 `/home/user/rko/meld/experiments/results/nebula_finetune_core/runner.log`。  
  - 进展（2026-03-10，下午）：已进一步收紧《电子学报》稿对良性样本时间切分的口径，在 `experiments.tex` 与 `discussion.tex` 中明确写出：当前良性清单缺少可靠时间戳，因此采用“不对称时间压力测试”而不是构造代理时间标签；同时补入理由，说明伪造良性时间戳可能比随机划分引入更强的评测偏差。  
  - 进展（2026-03-13，晚）：已完成当前 `dzxb` 现行源码的图表语言审计。确认 `meld_ew2026/meld_dzxb.tex` 与 `sections/*.tex` 实际仅引用 1 张外链 PDF 图（`figures/meld_architecture_v2.pdf`），其图内字段原为英文，现已在 `source/meld_architecture_v2.tex` 中统一改为中文并重新编译；新版 `meld_dzxb.pdf` 已于 2026-03-13 19:00 CST 重建，当前成品中图 1 与表头语言体系一致。  
  - 进展（2026-03-13，晚1）：已继续完成 `dzxb` 稿件展示层术语统一：`experiments.tex` 中表题、表头与方法标签已改为中文口径（如“宏平均F1”“域外F1”“MELD-第15层/最终层”），`method.tex` 与 `meld_dzxb.tex` 中两个算法块的伪代码函数名、循环/条件关键字也已中文化；最新 `meld_dzxb.pdf` 于 2026-03-13 19:06 CST 重建，成品中已不再出现 `for / if / function / OOD F1` 这类图表与算法展示残留。  
  - 进展（2026-03-13，晚3）：已修复图 2 的版式错误。原 `experiments.tex` 中图 2 caption 位于条形图表格上方且叠加负间距，导致标题压到图体横线上；现已将 caption 移至图下方并重新编译，`meld_dzxb.pdf` 的 2026-03-13 19:11 版中该图显示已恢复正常。  
  - 进展（2026-03-13，晚2）：已完成现行 `dzxb` 稿整体审读并确认 4 个仍会影响外审判断的高风险不一致：`method.tex` 把 Family-OOD 写成“复用 Time-OOD 选出的固定部署层”，但 `experiments.tex` 实际主表报告的是固定 `L15`；`dataset.tex` 仍把 Time-OOD/Family-OOD 笼统写成“平衡设置”，且未解释 `44,057` 条高质量记录与正文 `43,500` 条对齐清单之间的差额；正文仍保留 `https://huggingface.co/datasets/MeldProject/MELD-DS-448` 直链，双盲风险未解除；以及 `src/capejson2md-rs/src/main.rs` 当前仍是 `Hello, world!`，尚不能支撑方法中“21 个关键 API / 84 个敏感模式 / ATT&CK 标注”这套文本化实现口径。  
  - 进展（2026-03-16）：已审阅新增外部修改意见，并将建议拆分为三类执行：可直接吸收的文字层修改（强化“中间层为何更优 / 最终层为何退化”的恶意行为语义解释、统一“线性探测分类器 / 冻结编码器”术语、在图 1 标注算法/章节映射、在结论重申不对称 Time-OOD 边界）；需要新增证据才应保留的增强项（阈值漂移定量、长文本窗口消融、KL 触发示例、高频低熵 API 聚合细节）；以及当前更适合放入讨论/未来工作的扩展项（t-SNE 或注意力可视化、BERT/GNN/传统 ML 额外基线，以及“更严苛协议下惩罚项更关键”的外推性判断）。  
  - 当前剩余：仍需补真正新增的同骨干实验（如均层平均、`\lambda=0` 无惩罚选层）；去重/泄漏边界说明已补入正文，但更严格的谱系级近重复与预训练泄漏审计仍未完成。  
  - 当前剩余：`meld_ew2026/figures/motivation.pdf` 仍为英文版旧资产，当前未被现行 `dzxb` 源码引用；若后续恢复引用，必须先完成中文化重绘，不能直接入稿。  
  - 当前剩余：最新 `dzxb` 编译仍有 1 处 overfull hbox 与 2 处 overfull vbox 版式告警，虽然不影响本轮图表与算法语言统一，但投稿前最好再做一次页面级收口。  
  - 重新审计 `meld_ew2026/sections/method.tex` 与 `meld_ew2026/sections/experiments.tex` 的层选择流程，明确是否使用带标签的 OOD 验证样本参与选层；若有，需改为严格 train/val 方案或在文中降级声明。  
  - 补充能直接支撑“层选择”创新点的对照：至少增加同骨干最后层、均匀层平均、无漂移惩罚选层等基线，避免现有结果只证明 “Qwen 文本嵌入有效” 而非 “自适应层选择有效”。  
  - 补回领域强基线的主结果表，至少给出 API2Vec++、DA-CFG 与当前同骨干/同输入对照之间的统一协议定量结果；若短期无法补跑，就删除 `案例分析` 中对 API2Vec++ 的优劣暗示，并在引言/讨论里明确这是“机制论文”而非全面 SOTA 比较。  
  - 清理正文内部版本漂移：统一 `discussion.tex`、`conclusion.tex` 与 `experiments.tex` 中的 F1 / TPR 数字，删除没有表格或日志支撑的部署开销量化结论，并决定是否保留当前 HuggingFace 数据链接；若保留，需准备匿名镜像或改写为“upon acceptance / supplementary material”。  
  - 补一节独立“相关工作/威胁模型/讨论”或将现有引言与结论中的对应内容前移、展开，降低结构上被审稿人判为“像技术报告而非论文”的风险。  
  - 补充去重与泄漏审计说明：除 SHA-256 精确去重外，交代近重复样本、同源变体与时间穿越风险如何控制；若做不到，需在局限性中明确承认。  
  - 按《电子学报》提交流程补齐匿名 Word 稿、PDF 与授权材料，并核对图表标题/图注语言是否完全符合中文期刊版式。  
  - 关联：`meld_ew2026/meld_dzxb.tex`、`meld_ew2026/sections/method.tex`、`meld_ew2026/sections/experiments.tex`、`meld_ew2026/投稿准备清单_电子学报.md`。

- [ ] **收口《电子学报》稿件（Owner: sky2；Due: 2026-03-10）**  
  - 进展（2026-03-09，凌晨）：已修复 `meld_ew2026/meld_dzxb.tex` 在本机 XeLaTeX 下的中文字体兼容问题，成功通过 `latexmk -xelatex` 生成 19 页 PDF，产物已导出到 `outputs/dzxb_20260309/meld_电子学报_20260309.pdf`。  
  - 当前剩余：本机兼容字体方案暂以 `Songti SC / Heiti SC` 回退替代原 `STSong / STHeiti / STFangsong / STKaiti`，仍遗留 1 条小型大写体回退告警和 3 条版面溢出告警；若要提交正式版本，需进一步收口字体映射与末尾参考文献页的版面。  
  - ~~字数压缩已不再需要。~~
  - 替换所有投稿占位符：作者名、单位、基金号、邮箱，以及文末 `Background` 中的泛化资助语句。  
  - ~~`流行度偏移评估` 目前只在正文中宣称已报告，但文内没有结果表或附录指向；需补实验，或删除该承诺并解释原因。~~
  - ~~文末 `创新性说明` 仍残留“跨18个月”“TPR提升29个百分点”等旧口径数字；需与当前正文和主结果表统一。~~
  - 若继续向英文版补厚，优先补每家族细粒度结果或附录级证据，以支撑家族域外分析的完整性。  
  - 为新增的“报告复杂度敏感性分析”补充原始日志、脚本或附录指向，避免正文中只有数值没有出处。  
  - 若外审继续质疑 `TF-IDF` 与 `MELD` 的差距过小，补做“原始字段/JSON + TF-IDF”与“文本化报告 + TF-IDF”的对照实验，以区分文本化收益与中间层表示收益。  
  - 当前仓库现成的 `src/baselines/text_baselines.py` 仅支持 `md_dir` 输入，不支持直接读取 raw JSON；若补上述对照实验，需要先构造公共交集样本并生成 one-off `raw-fields -> md` 临时目录，避免把完整 JSON 结构差异误当作行为语义收益。  
  - 当前本地仓库未保留与稿件一致的完整 Time-OOD 运行清单/逐层低误报率日志；现有可直接复用的真实结果主要是归档中的层组重评分表。若要补单层 `11--15` 表或 `L28` 的精确 TPR@1\% / TPR@0.1\%，需回到 H200 服务器上的完整数据与运行环境重跑。  
  - 补导出第11--15层单层重评分表，以及案例样本的精确分数/阈值关系，作为答辩或下一轮修改的备用证据。  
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

- [x] **补充 Time-OOD 低 FPR 指标或修订论文文案（Done: 2026-03-09）**  
  - 进展（2026-03-09，凌晨）：已新增 `experiments/suites/time_ood_lowfpr_one_shot.json`，用于在与 Time-OOD 主矩阵相同的数据协议下补跑 `target_fpr=0.001` 的 LEC / TF-IDF 对照；计划复用 `time_ood_one_shot/cache/qwen3_full`，避免重复抽取层特征。  
  - 进展（2026-03-09，上午）：`time_ood_lowfpr_one_shot` 已在 `h200` 成功完成（7/7），`adaptive/no-penalty/id-only` 在 `TPR@0.1\%` 上约为 `0.9965--0.9966`，`last-layer` 降至 `0.2872`，`TF-IDF Char` 为 `0.5944`，已可直接支撑正文中的低误报部署讨论。  
  - 关联：`chapters/07_experiments.tex`。

- [x] **说明 LOFO 覆盖范围及样本规模（Done: 2026-03-09）**  
  - 进展（2026-03-09，凌晨）：已通过 `scripts/prepare_family_ood_split.py` 固定 top-8 家族和每折 train/val/test 规模，主稿与附录正在改为与 `family_ood_lofo_spec.json` 一致的口径。  
  - 进展（2026-03-09，下午）：`family_ood_core` 已在 `h200` 完成 32/32 个任务，主稿与附录已改为与 `family_ood_lofo_spec.json` 一致的 top-8 fold 定义、样本规模和每折指标口径。  
  - 关联：`chapters/07_experiments.tex`。

- [ ] **收口 IEEE S\&P 主稿提交风险（Owner: sky2；Due: 2026-03-10）**
  - 进展（2026-03-09，清晨）：`latex/main.tex` 已在本机通过 `latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=/tmp/meld_latex_check main.tex` 成功编译，当前 `undefined citation = 0`、`undefined references = 0`。
  - 进展（2026-03-09，下午）：夜间重跑结果已回填 `07_experiments.tex` 与 `13_appendix.tex`，最新一次本机构建仍成功，且保持 `undefined citation = 0`、`undefined references = 0`。  
  - 当前剩余：附录仍有 4 处 duplicate destination 告警，最新编译还存在 `44` 处 overfull hbox、`21` 处 underfull hbox、`2` 处 overfull vbox 和 `5` 处 underfull vbox；这些属于最终投稿前必须再清一轮的版式问题。  
  - 关联：`latex/main.tex`、`latex/chapters/01_introduction.tex`、`latex/chapters/02_related_work.tex`、`latex/chapters/05_method.tex`、`latex/chapters/07_experiments.tex`、`latex/chapters/13_appendix.tex`、`latex/usenixsecurity2026.bib`。

- [ ] **确认 0.1\% FPR 阈值求法**  
  - 方法描述使用 GPD 外推，但代码当前只支持固定分位。需实现 GPD 版本或调整文本。  
  - 《电子学报》稿实验设置已改为分位数口径；英文主稿相关表述仍需与实现保持一致。  
  - 关联：`chapters/05_method.tex`、`meld2.0_latex/chapters/07_experiments.tex`、`src/lec/train_lec.py`。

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
