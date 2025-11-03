### Nebula: Self-Attention for Dynamic Malware Analysis
- 任务/问题: 动态恶意软件分析中，如何将 Transformer 自注意力用于多源动态遥测（API/系统调用/行为序列）并保持可解释性。
- 方法要点: 定制 Transformer 于动态上下文；与动态检测 SOTA 对比；探索可解释性。
- 数据与协议: 动态沙箱行为数据；对比多方法；讨论对抗攻击为研究约束。
- 主要贡献（原文）:
```792:801:/Users/sky/Downloads/exp2/cankao2/Nebula_Self-Attention_for_Dynamic_Malware_Analysis_full_text.txt
... our contribution on dynamic malware analysis ... the application of
Transformers customized to a dynamic malware context and applicable to variety of telemetries, distinguishes our approach.
Moreover, the comparison with other SotA dynamic malware detectors and our exploration of the model’s explainability
represent additional, distinct contributions with respect to previous work.
```
- 关键摘录:
```854:856:/Users/sky/Downloads/exp2/cankao2/Nebula_Self-Attention_for_Dynamic_Malware_Analysis_full_text.txt
... Studying and implementing attacks against behavioral classifiers would stand as a contribution on its own, and for this
reason we only discuss them as a constraint of our study.
```
- 与MELD关联: 证明行为序列注意力建模价值；MELD 补齐“选层+阈值校准+OOD”。

---

### MalGNE: Enhancing CFG-based Detector by Graph Node Embedding
- 任务/问题: 提升 CFG 基检测器的性能与效率，并兼顾对抗鲁棒（节点插入攻击）。
- 方法要点: 低维图节点嵌入生成与蒸馏，降低开销同时保持精度与鲁棒性。
- 数据与协议: CFG 表示；节点插入攻击 ASR ≈5%（文中）。
- 主要贡献（原文）:
```96:99:/Users/sky/Downloads/exp2/cankao2/MalGNE_Enhancing_the_Performance_and_Efficiency_of_CFG-Based_Malware_Detector_by_Graph_Node_Embedding_in_Low_Dimension_Space_full_text.txt
In conclusion, our contributions can be summarized as follows:
• Novel Node Embedding Method. MalGNE introduces ...
```
- 与MELD关联: 代表“图/CFG”方向在效率与鲁棒性的折中；MELD 提供文本化证据与阈值校准的部署面。

---

### DOMR: Toward Deep Open-World Malware Recognition
- 任务/问题: 开放世界的恶意家族识别（未知类/增量更新/灾难遗忘）。
- 方法要点: 新问题设定+模型设计以支持开放世界与增量。
- 数据与协议: Android 家族识别；讨论增量与代价。
- 主要贡献（原文）:
```88:91:/Users/sky/Downloads/exp2/cankao2/DOMR_Toward_Deep_Open-World_Malware_Recognition_full_text.txt
In summary, this paper makes the following contributions:
• A new problem setting for Android malware family recognition is introduced, namely deep open-world malware recognition, ...
```
- 与MELD关联: 可作为 family-OOD/开放设定的参考；MELD 的阈值迁移与 OOD 评测可对齐其开放场景。

---

### A2‑CLM: Few-Shot Malware Detection via Adversarial Heterogeneous Graph Augmentation
- 任务/问题: 小样本恶意检测，利用对抗式异构图增强提升表征与泛化。
- 方法要点: 异构图对抗增强 + 编码器鲁棒表征；少量未标注样本下也能检测。
- 数据与协议: 少样本设定；对抗增强策略；图表示。
- 主要贡献（原文）:
```111:114:/Users/sky/Downloads/exp2/cankao2/A2-CLM_Few-Shot_Malware_Detection_Based_on_Adversarial_Heterogeneous_Graph_Augmentation_full_text.txt
To conclude, the major contribution of this work can be summarized as follows:
• We present a novel few-shot malware detection framework, termed A2-CLM, to utilize adversarial heterogeneous graph augmentation ...
```
- 与MELD关联: 关注数据稀缺与鲁棒性；MELD 可提供阈值校准与 OOD 评测的补充指标视角。

---

### CruParamer: Learning on Parameter-Augmented API Sequences for Malware Detection
- 任务/问题: 仅凭 API 名字不足以捕获安全语义，需引入运行时参数增强序列。
- 方法要点: 参数增强的 API 序列 + DNN；利用运行时参数辅助检测与对抗鲁棒。
- 数据与协议: 行为序列+参数；对抗逃逸评估。
- 主要贡献（原文）:
```140:143:/Users/sky/Downloads/exp2/cankao2/CruParamer_Learning_on_Parameter-Augmented_API_Sequences_for_Malware_Detection_full_text.txt
To summarize, this paper makes the following contributions.
• First, leveraging the insight that run-time parameters can assist malware detection, a DNN based malware detection method CruParamer is proposed ...
```
- 与MELD关联: 参数增强与 MELD 的“层级表征选择”相辅；MELD 在阈值与 OOD 上提供运营落地性。

---

### PAD: Towards Principled Adversarial Malware Detection Against Evasion Attacks
- 任务/问题: 针对离散域的对抗样本，现有启发式对抗训练缺乏理论保证与收敛性分析。
- 方法要点: 形式化的对抗训练框架，混合多类梯度攻击近似最优攻击，讨论优化收敛与鲁棒间隙。
- 数据与协议: 与商用扫描器对比；评估防御效果与差距。
- 主要贡献（原文）:
```124:127:/Users/sky/Downloads/exp2/cankao2/PAD_Towards_Principled_Adversarial_Malware_Detection_Against_Evasion_Attacks_full_text.txt
Our Contributions. In this paper, we investigate adversarial training methods for malware detection by tackling three limitations ...
To the best of our knowledge, this is the first principled adversarial training framework for malware detection ...
```
- 与MELD关联: 提示在动态/文本证据检测中需考虑对抗鲁棒；MELD 当前以阈值/运营指标为核心，后续可结合此类原则化对抗训练。
