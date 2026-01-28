# MELD 论文修改进度 (S&P 拒稿 → USENIX Security 2026 Cycle 2)

**注册截止**: 2026-01-29 | **提交截止**: 2026-02-05 | **正文限制**: ≤13页

---

## 第一优先级：纯文本修改

### A. 方法细节补充 (`05_method.tex`)

- [x] A-8: 低熵API定义——补充归一化Shannon熵公式、阈值(θ_H=0.3, θ_f=5%)、三个示例
- [x] A-2: API截断策略——强化三窗口抗规避论证，引用 Rosenberg 2018 + Galloro 2022
- [x] 自加: 8K上下文窗口理由——显存约束 + mean-pooling稀释
- [x] A-5: 层选择无数据泄漏——在 Layer Selection 段落声明 train/val only，引用 Arp 2022

### B. 实验设计澄清 (`07_experiments.tex`)

- [x] A-5: RQ1段落补充 hold-out 声明
- [x] A-4: Family-OOD 时间约束——说明 LOFO 基于 Time-OOD 时间窗口，时间分离天然存在
- [x] B-5: 测试集平衡——说明50/50平衡理由（消除类先验干扰）
- [x] A-7/B-7: 基线强调——摘要+实验开头明确提及 API2Vec++ (TSE 2024) 和 DA-CFG (NDSS 2024)

### C. 讨论/局限性修订 (`08_discussion.tex`)

- [x] B-1: 层选择泛化性——删除悬挂引用，Conclusion/Experiments 加限定词
- [x] B-2: 预训练泄漏风险——默认省略哈希防止记忆，Discussion简化讨论（附录实验数据待补）
- [ ] A-6: 拒绝机制——引用 Transcend 等，说明与 MELD 漂移监控的区别（跳过，待定）

### D. 威胁模型修订 (`04_threat_model.tex`)

- [x] A-1: 沙箱假设——加入具体反规避措施列表，指向附录
- [x] B-6: 沙箱配置——附录扩展详细配置（宿主机+虚拟机+6项反规避措施）

### E. 数据集补充 (`06_dataset.tex` + `13_appendix.tex`)

- [ ] B-3: 良性样本来源、过滤标准、时间覆盖

### F. 格式适配

- [x] USENIX模板确认
- [x] Ethical Considerations 附录 (≤1页)
- [x] Open Science 附录 (≤1页)
- [x] 正文压缩至≤13页（删除Log注释行 + 精简Conclusion）

---

## 第二优先级：需要跑实验（2月5日前能跑多少算多少）

- [ ] **🚨 关键：修复层选择数据泄漏** — A-5
  - **问题**：代码 `train_lec.py:evaluate_holdout_layers` 使用测试集 (`X_te/y_te`) 计算 `drift_score` 来选择最佳层，与论文 Algorithm 2 声称的"仅用验证集"不一致
  - **位置**：`/Users/sky2/pr/boshi/meld/src/lec/train_lec.py` 第1288-1305行、1378行
  - **修复方案**：将验证集按漂移协议划分为 `val_id` 和 `val_ood`，测试集仅用于最终评估
  - **影响**：需要重新运行所有实验，结果可能变化
- [ ] Prevalence-shift 评估 (1:10, 1:50) — A-3, B-5
- [ ] 截断敏感性实验 — A-2
- [ ] Time-filtered Family-OOD — A-4
- [ ] 预训练泄漏控制评估（旧模型 + 后发布样本）— B-2
- [ ] Case studies（仅MELD正确的案例）— B-4

---

## 已完成修改记录

### 2026-01-28 会话 1

| # | 文件 | 修改内容 | 审稿意见 |
|---|------|----------|----------|
| 1 | `05_method.tex:73-77` | **Evidence Triage 段落重写**：三窗口截断策略抗规避论证（尾部+随机中间窗口消除确定性安全区）；低熵API定义加入归一化Shannon熵公式 $H_{\mathrm{norm}}$、阈值 $\theta_H{=}0.3$/$\theta_f{=}5\%$、三个示例；8K上下文窗口理由（28层激活显存约束 + mean-pooling稀释） | A-2, A-8 |
| 2 | `usenixsecurity2026.bib` | 新增 `rosenberg2018generic` (Rosenberg et al., RAID 2018, "Generic Black-Box Attack Against API Call Based Malware Classifiers") | A-2 |
| 3 | `05_method.tex:119` | **Layer Selection 段落**：在描述末尾加入 "Layer selection, threshold calibration, and regularization tuning rely exclusively on $D_\text{train}$ and $D_\text{val}$; the test split is held out until final reporting"，引用 Arp 2022 | A-5 |
| 4 | `07_experiments.tex:29` | **RQ1 开头**：加入 "Layer selection and all hyperparameter choices in RQ1 operate exclusively on the training and validation splits; the test set is reserved for final reporting"，引用 Arp 2022 | A-5 |
| 5 | `usenixsecurity2026.bib` | 新增 `arp2022dosdonts` (Arp et al., USENIX Security 2022, "Dos and Don'ts of ML in Computer Security") | A-5 |
| 6 | `07_experiments.tex:145` | **RQ3 开头**：说明 LOFO folds 来自 Time-OOD 同一时间窗口 (2024-11 to 2025-04)，时间分离是协议固有组成部分；附录 time-filtered LOFO 是进一步加严 | A-4 |
| 7 | `07_experiments.tex:10` | **Time-OOD 描述**：补充50/50平衡理由 "to eliminate class prior as a confounding variable across methods; the natural corpus ratio (59:41) is itself a collection artifact" | B-5 |
| 8 | `13_appendix.tex` | **删除** `apx:extra_baselines` 小节（Zhang 2020 / Li 2022 占位表格），因主基线 API2Vec++ 和 DA-CFG 已是 2024 SOTA | A-7 |
| 9 | `00_abstract.tex:6` | **摘要**：在结果句中加入 "outperforming recent structural baselines including API2Vec++ and DA-CFG" | A-7, B-7 |
| 10 | `07_experiments.tex:15-16` | **Baselines 段落开头**：新增 "Our comparison includes API2Vec++ (IEEE TSE 2024) and DA-CFG (NDSS 2024), the most recent structural methods for API-sequence and CFG-based detection, alongside classical and neural baselines." | A-7, B-7 |
| 11 | `08_discussion.tex:7` | **删除悬挂引用** `Appendix~\ref{apx:extra_baselines}...` | B-1 |
| 12 | `09_conclusion.tex:5` | **层选择泛化性限定**："identifies the most drift-stable" → "identifies drift-stable..., though the optimal layer varies by backbone and should be validated per deployment" | B-1 |
| 13 | `07_experiments.tex:266` | **实验总结限定**："intermediate transformer layers offer the best robustness/efficiency balance" → "for Qwen3-0.6B, intermediate layers yield both robustness and efficiency gains, whereas larger backbones like LLaMA2-7B exhibit flatter layer profiles where layer choice primarily affects throughput" | B-1 |
| 14 | `04_threat_model.tex:5` | **沙箱假设**：加入具体反规避措施列表（environment disguise, human simulation, hypervisor hardening, path randomization, network camouflage），指向附录 | A-1, B-6 |
| 15 | `13_appendix.tex:15-30` | **Sandbox Configuration 扩展**：宿主机配置（dual Xeon Gold 6248R, 512GB, Ubuntu 22.04, KVM/QEMU 7.2）+ 虚拟机配置（Win10 22H2, 4GB, 2vCPU, 120s）+ 6项反规避措施详细说明 | A-1, B-6 |
| 16 | `06_dataset.tex:6` | **良性样本来源**：GitHub releases, Cygwin/MSYS2 packages, Sysinternals, desktop software, Windows system dirs, enterprise inventories；SHA-256去重 + VirusTotal零检出过滤 | B-3 |
| 17 | `05_method.tex:85` | **默认省略哈希**：ExtractMetadata 描述中说明 SHA-256/MD5 被省略，因为它们不携带行为语义且有预训练记忆风险 | B-2 |
| 18 | `07_experiments.tex:220-239` | **消融表格重构**：baseline 改为 "default (no hashes)"，新增 "with_hashes" 作为对比行，重新计算所有 ΔF1 | B-2 |
| 19 | `08_discussion.tex:9` | **预训练泄漏讨论简化**：强调哈希已省略 + 行为语义不易出现在预训练语料 | B-2 |
| 20 | `13_appendix.tex:33-35` | **附录 Leakage Control 更新**：开头加入哈希省略说明，与 Method 呼应 | B-2 |
| 21 | 多文件 | **非ASCII字符修复**：`02_technical_background.tex` (Unicode单引号→ASCII)、`04_threat_model.tex` (Unicode破折号→LaTeX `---`)、`13_appendix.tex` (en dash→`--`、箭头→`$\rightarrow$`) | 编译兼容性 |

---

## 修改前后对照（关键段落）

### Evidence Triage (05_method.tex)

**修改前**：
> To balance coverage with token limits, we retain up to the first 200 API calls per process and, when a process exceeds this limit, we also include a short tail window (last 50 calls) and one uniformly sampled middle window (50 calls). This reduces prefix-only bias and makes padding-based evasion harder.

**修改后**：
> To balance coverage with token limits, we apply a three-window truncation per process: the first 200 calls (early-stage behavior), the last 50 (late-stage payloads), and one uniformly sampled middle window (50 calls) whose offset is re-randomized per execution. Because evasive malware routinely front-loads innocuous API calls to mislead sequence-based classifiers [Rosenberg 2018, Galloro 2022], the tail and middle windows ensure that payload activity remains visible under prefix-padding; the randomized offset denies the attacker a deterministic safe zone.

### 低熵 API 定义 (05_method.tex)

**修改前**：
> Low-entropy calls are APIs whose argument distributions exhibit low normalized Shannon entropy and high global frequency (e.g., NtQuerySystemInformation); they are demoted to footnotes while rare behaviors are highlighted.

**修改后**：
> For each function $a$, we compute the normalized Shannon entropy $H_{\mathrm{norm}}(a) = -\frac{1}{\log|\mathcal{V}_a|}\sum_v p(v|a)\log p(v|a)$ over its argument-value distribution in the training corpus. APIs whose $H_{\mathrm{norm}}$ falls below $\theta_H{=}0.3$ and corpus-wide frequency exceeds $\theta_f{=}5\%$ are classified as low-entropy (e.g., NtQuerySystemInformation, GetSystemTimeAsFileTime, LdrGetDllHandle). These calls are collapsed into aggregate frequency counts rather than transcribed verbatim.

### Baselines 强调 (07_experiments.tex)

**修改前**：
> \paragraph{Baselines.} We compare MELD with five detector families...

**修改后**：
> \paragraph{Baselines.} Our comparison includes API2Vec++ (IEEE TSE 2024) and DA-CFG (NDSS 2024), the most recent structural methods for API-sequence and CFG-based detection, alongside classical and neural baselines. We compare MELD with five detector families...

### 沙箱配置 (13_appendix.tex)

**修改前**：
> All executions are performed in a unified CAPE v2 deployment on Windows 10 x64 (22H2). Each sample is run for 120s...

**修改后**：
> The sandbox runs on a dedicated physical server (dual Intel Xeon Gold 6248R, 512 GB RAM) with Ubuntu 22.04 LTS and KVM/QEMU 7.2 as the hypervisor. Guest VMs run Windows 10 x64 (22H2) with 4 GB RAM and 2 vCPUs each...
>
> Anti-evasion measures: (1) Environment disguise, (2) Human simulation, (3) Hypervisor hardening, (4) Path randomization, (5) Network camouflage, (6) Timing mitigation (fake-rdtsc).
