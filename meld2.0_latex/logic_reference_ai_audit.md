# 行文逻辑与参考文献真实性核查（含 AI 痕迹提示）

说明：本文件基于当前仓库文本与公开检索结果进行核查，重点覆盖“行文逻辑、参考文献真实性、AI 味道”。  
状态标记：**已核验** / **不一致** / **待核验**。

---

## 1) 行文逻辑核查（结构与论证链）

### 优点
- **问题-证据-方法链条清晰**：Introduction 的“问题—文献缺口—洞见—方法预览—贡献”结构完整，便于审稿人快速定位主张。
- **方法动机有可见证据支撑**：Method 中对截断策略、层选择与低熵 API 处理给出可操作定义，减少“空泛描述”。
- **讨论与结论对“层选择泛化性”给出限定**：避免过度概括。

### 需要收紧的逻辑点
1) **跨领域引用过多，叙述密度偏高**  
   Introduction 中一段集中过多跨领域 citation（安全、LLM probing、distillation 等），对审稿人来说“堆证据但不够聚焦”。建议拆分为 2–3 句，每句只服务一个结论。

2) **“Qwen3 技术报告 → 层稳定性”的跳跃较大**  
   “knowledge distillation” 并不直接等价于“层稳定性/漂移鲁棒”。建议把“层稳定性”更多地锚定到本文实证结果（RQ1/RQ2）或 probing 相关工作，再把 Qwen3 作为模型背景信息。

3) **“沙箱注释/知识注入/行为证据”三者关系未显式连接**  
   建议在 Method 里明确：哪些字段来自 CAPE annotations、如何进入文本化、在消融里对应哪个组件。

4) **“真实比例/平衡比例”的实验逻辑尚不闭合**  
   文内解释了 50/50 的动机，但尚未给出 prevalence-shift 结果。审稿人会认为“承认问题但未验证”。

---

## 2) 参考文献真实性核查（代表性条目）

### 已核验
- **Qwen3 Technical Report**：arXiv 2505.09388 存在。  
  状态：已核验
- **API2Vec++（TSE 2024）**：IEEE Xplore 有条目，作者亦公开源码仓库。  
  状态：已核验
- **A Lean Transformer Model for Dynamic Malware Analysis and Detection**：arXiv 2408.02313 存在。  
  状态：已核验
- **InfoRidge 相关工作**：arXiv 2507.05387 论文标题为 *The Generalization Ridge: Information Flow in Natural Language Generation*，其中提出 InfoRidge 作为方法框架。  
  状态：**不一致**（bib 条目标题/作者需对齐）
- **“Transformer 冗余层”工作**：arXiv 2409.16302 存在；ICASSP 2025 有正式出版记录与 DOI。  
  状态：**不一致**（bib 年份与会议信息需对齐）
- **CAPE Sandbox 文档**：官方文档为 CAPE Sandbox Book (ReadTheDocs, 当前版本 2.5)。  
  状态：**不一致**（bib 中 “v2.1 Book + GitHub 链接”不准确）
- **Quo Vadis**：arXiv 2208.12248 存在。  
  状态：已核验
- **Neurlux**：arXiv 1910.11376 存在。  
  状态：已核验
- **AV-TEST 恶意样本日增 45 万**：AV-TEST 官方统计页明确写明“每日 >450,000”。  
  状态：已核验
- **Kaspersky 2024 日均 467,000**：Kaspersky 2024 公告与 KSB 说明。  
  状态：已核验
- **ANY.RUN Q4 2024 比例**：官方 Q4 2024 报告给出 19.4% → 22.6% 变化。  
  状态：已核验

### 待核验（建议补官方来源）
- **DA-CFG (NDSS 2024)**：bib 无 DOI/URL，建议补 NDSS 程序页或论文链接。  
  状态：待核验
- **告警疲劳数据来源（Alahmadi 2022 / Layman 2023 / Tariq 2025）**：未见官方条目或 DOI/URL。  
  状态：待核验
- **Radhakrishnan2025LLM / Akinsowon2024LLM / Balan2025LLMcomp**：建议补 arXiv/出版链接核验。

---

## 3) AI 味道检查（可读性与“人写”痕迹）

### 可能被认为“AI 味道重”的位置
1) **长句 + 多重引语 + 多重引用堆叠**  
   例如 Introduction 的 Literature/Insight 段落，多条引用堆在同一句，逻辑信息密度过高、语气偏“综述式输出”。

2) **过多“collectively / together / therefore”式推导**  
   这类“总括式过渡”会让审稿人感觉像模型自动总结。

3) **跨领域泛化表述过多**  
   例如从 LLM probing、语音模型层冗余、漏洞检测 distillation 直接推到“层稳定性与漂移鲁棒”，容易被认为“泛化用力过猛”。

### 建议（非改动）
- 把高密度引用段拆成多句，句末只挂 1–2 个核心引用。  
- 论证要更“本论文内部证据驱动”，外部引用作为补充而非主要支撑。  
- 引入 1–2 个具体的“实验观察句”替代“综述式总结句”。

---

## 4) 下一步建议（最小改动优先级）

1) **修 bib 不一致项**：InfoRidge / Dorszewski / CAPE Book 条目对齐官方标题与年份。  
2) **补齐 DA-CFG 官方链接或替换为可核验 CFG 适配/域适应工作**。  
3) **补“告警疲劳”来源的可核验链接**，或用更稳定的行业报告替换。  
4) **压缩引言与背景长句**，减少 AI 感。  

