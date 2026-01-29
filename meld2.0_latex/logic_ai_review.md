# 逻辑与行文风格检查

## 行文逻辑/一致性（重点）
- `chapters/07_experiments.tex:86-90` 仍在 RQ1 小节内，但直接写“These results directly answer RQ2”，导致 RQ1/RQ2 叙述混杂；建议把 Time-OOD 总结果与“answer RQ2”移动到 RQ2 小节，或在 RQ1 中只保留层选择结论。
- `chapters/07_experiments.tex:86-88` 句中“prompt-driven alternatives collapse once the dataset grows past dozens of sandbox reports”属于外推性表述，当前实验规模为 6k 报告，并未展示“几十条”情形；需要改为基于当前设置的描述或给出额外实验。
- `chapters/07_experiments.tex:188-199` RQ4 消融基线 F1=0.9790 与前面 Time-OOD 主结果（F1≈0.9952）不同，虽可能来自不同 split/metric，但文本未明确区分，容易被认为不一致；建议在表注或正文标明“Time-OOD 验证折”与“主测试集”差异。
- `chapters/06_dataset.tex:6` 宣称“report both balanced and prevalence-shift evaluations”，但正文与表格未直接出现“prevalence-shift”结果（仅在描述里）；若在附录，请显式指向附录表号。
- `chapters/02_technical_background.tex:26-27` 给出 Nebula 在 Speakeasy 上的具体 TPR 数值与对比模型，建议在文中说明这些值来自原文设置（阈值/评估协议），避免被审稿人认为是跨设置对比。
- `chapters/07_experiments.tex:90` 0.1% FPR 阈值在 ~3.2k benign 上仅 3 个样本支撑，虽有 CI，但逻辑上仍属于弱统计；建议在 Limitations/Appendix 明确其不稳定性。
- `chapters/09_conclusion.tex:7-9` 结论再次引用若干未核对的相关工作（如 `fan2021htgt`, `demirkiran2022ensemble`），若这些引用最后被移除/改写，需同步更新结论段。

## AI 味道/表述（可疑“模板感”句子）
- `chapters/06_dataset.tex:2` 第一段为通用“数据集不足”模板式长句，信息密度低、无具体证据；容易被认为“AI 综述式堆叠”。
- `chapters/01_introduction.tex:8-10` “dramatically reduces maintenance cost”“Collectively, these findings indicate…”等为宣传型总结，建议改为可量化或更谨慎的表述。
- `chapters/01_introduction.tex:21` “offers a practical path toward …”偏愿景化。
- `chapters/07_experiments.tex:86-88` “collapse once the dataset grows past dozens …”为未经支撑的概括性断言。
- `chapters/07_experiments.tex:206-217` Case study 中“embedding dimensions activated by …”类似解释性断言，若无具体可解释性方法说明，易被认为“AI 味道/主观归因”。
- `chapters/09_conclusion.tex:3,9` “addresses …” “viable path …” 属于摘要式总结，建议保留但配合更具体的实验限定语。

## 参考文献真实性（对应总表）
- 详见 `reference_verification_web.md`（已核对/不一致/未核对分表）。其中“不一致/未核对”的条目建议优先处理。
