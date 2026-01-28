# MELD 论文修改进度 (S&P 拒稿 → USENIX Security 2026 Cycle 2)

**注册截止**: 2026-01-29 | **提交截止**: 2026-02-05 | **正文限制**: ≤13页

---

## 第一优先级：纯文本修改

### A. 方法细节补充 (`05_method.tex`)

- [x] A-8: 低熵API定义——补充归一化Shannon熵公式、阈值(θ_H=0.3, θ_f=5%)、三个示例
- [x] A-2: API截断策略——强化三窗口抗规避论证，引用 Rosenberg 2018 + Galloro 2022
- [x] 自加: 8K上下文窗口理由——显存约束 + mean-pooling稀释
- [x] A-5: 层选择无数据泄漏——在 Layer Selection 和 RQ1 段落显式声明 train/val only

### B. 实验设计澄清 (`07_experiments.tex`)

- [x] A-5: RQ1段落补充 hold-out 声明
- [x] A-4: Family-OOD 时间约束——说明 time-filtered LOFO 协议
- [ ] B-5: 测试集平衡——说明平衡设置理由 + 指向 prevalence-shift 评估
- [ ] A-7/B-7: 基线——说明未纳入某些基线的原因（代码不开源/数据格式不兼容）

### C. 讨论/局限性修订 (`08_discussion.tex`)

- [ ] B-1: 层选择泛化性——从"普遍有效"收敛为"模型相关，建议 per-model 验证"
- [ ] B-2: 预训练泄漏风险——加强讨论 + 缓解措施
- [ ] A-6: 拒绝机制——引用 Transcend 等，说明与 MELD 漂移监控的区别

### D. 威胁模型修订 (`04_threat_model.tex`)

- [ ] A-1: 沙箱假设从"完整性"改为"条件假设"

### E. 数据集补充 (`06_dataset.tex` + `13_appendix.tex`)

- [ ] B-3: 良性样本来源、过滤标准、时间覆盖

### F. 格式适配

- [ ] USENIX模板确认
- [ ] Ethical Considerations 附录 (≤1页)
- [ ] Open Science 附录 (≤1页)
- [ ] 正文压缩至≤13页（当前14页，超1页）

---

## 第二优先级：需要跑实验（2月5日前能跑多少算多少）

- [ ] Prevalence-shift 评估 (1:10, 1:50) — A-3, B-5
- [ ] 截断敏感性实验 — A-2
- [ ] Time-filtered Family-OOD — A-4
- [ ] 预训练泄漏控制评估（旧模型 + 后发布样本）— B-2
- [ ] Case studies（仅MELD正确的案例）— B-4
- [ ] 额外SOTA基线 — A-7

---

## 已完成修改记录

| 日期 | 文件 | 修改内容 | 对应审稿意见 |
|------|------|----------|-------------|
| 2026-01-28 | `05_method.tex:73-77` | Evidence Triage 段落重写：三窗口抗规避论证、低熵API公式与阈值、8K理由 | A-2, A-8 |
| 2026-01-28 | `usenixsecurity2026.bib` | 新增 `rosenberg2018generic` (RAID 2018) | A-2 |
| 2026-01-28 | `05_method.tex:121` | Layer Selection 加粗段落：Strict train/val/test separation，引用 Arp 2022 + Pendlebury 2019 | A-5 |
| 2026-01-28 | `07_experiments.tex:30` | RQ1 新增 Data-flow protocol 段落，引用 Arp 2022 | A-5 |
| 2026-01-28 | `usenixsecurity2026.bib` | 新增 `arp2022dosdonts` (USENIX Security 2022) | A-5 |
| 2026-01-28 | `07_experiments.tex:144-148` | RQ3 开头新增段落：承认标准LOFO不强制时间分离，解释设计意图，指向附录 time-filtered LOFO | A-4 |
