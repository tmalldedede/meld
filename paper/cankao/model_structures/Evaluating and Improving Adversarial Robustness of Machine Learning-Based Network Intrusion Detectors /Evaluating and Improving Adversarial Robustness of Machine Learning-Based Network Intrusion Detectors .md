### Evaluating and Improving Adversarial Robustness of Machine Learning-Based Network Intrusion Detectors 

- 主要贡献（原文）:
```
propose an invertible abstract traffic representation called meta- contribution of this work is (by) proposing practical attacks.
info vector. To address the explainability challenge, we explain Evasion attacks on NIDSs. Evasion attacks on (N)IDS itself
the fragility of ML-based NIDSs by quantifying the extent to have been extensively studied [20], [28], [29]. There have
which each feature is manipulated. Based on this, we propose been extensive studies on evading signature-based systems
a defense scheme to improve system robustness against such [21], [22], [30], [31] and traditional anomaly-based systems
attacks by removing most vulnerable features. [32]–[36]. However, such evasion attacks are only useful for
Contributions. Our major contributions involve presenting a signature-based NIDSs without learning models.
noveladversarialattackframeworkandextensivelyevaluatethe Adversarial attacks on (other) ML-based systems. There
robustness of ML-based NIDSs, followed by interpretation and have been several works on adversarial attacks against ML-
improvement of robustness against such attacks. Specifically, based systems in other domains. Adversarial example in the
they are elaborated as follows: domain of computer vision has been widely studied [12], [13],
• We present the first practical traffic-space adversarial attack [37],[38].GradientDescentmethod[16]andGeneticProgram-
on ML-based NIDSs under gray and black box assumptions. ming (GP) [17] were used for evading PDF malware classifier.
Compared with prior adversarial attacks, our threat model GAN-based methods were used to attack ML-based malware
provides a more practical assumption of the attacker’s detection [18] and real-time video classification [14]. PSO-
ability and considers the attacking overhead. Compared based methods were used to attack speech recognition [39],
with traditional means of crafting test-time evasive traffic, textclassification[40]andobjectdetection[41].[15]leveraged
our attacks are not simpl
...
```
- 关键片段:
```
# Highlights for Evaluating and Improving Adversarial Robustness of Machine Learning-Based Network Intrusion Detectors _full_text

====

1 ---
4v91570.5002:viXra
2
Evaluating and Improving Adversarial Robustness
of Machine Learning-Based Network
Intrusion Detectors

====

2 ---
(DL) techniques have been increasingly used in anomaly-based andrecentlydeeplearning(DL)techniques,arereceivingmore
network intrusion detection systems (NIDS). However, ML/DL
and more attention due to the generalization ability to detect
has shown to be extremely vulnerable to adversarial attacks,
new and unknown attacks [2]–[8].

====

3 ---
network intrusion detection systems (NIDS). However, ML/DL
and more attention due to the generalization ability to detect
has shown to be extremely vulnerable to adversarial attacks,
new and unknown attacks [2]–[8].
especially in such security-sensitive systems. Many adversarial

====

4 ---
has shown to be extremely vulnerable to adversarial attacks,
new and unknown attacks [2]–[8].
especially in such security-sensitive systems. Many adversarial
attacks have been proposed to evaluate the robustness of ML- While intrigued by the great promise and performance, ML
based NIDSs. Unfortunately, existing attacks mostly focused on and DL models have shown to be extremely vulnerable to
```
- 与MELD关联: 待结合写作阶段细化（阈值校准/TPR@FPR、time/family‑OOD、选层与效率权衡）。

