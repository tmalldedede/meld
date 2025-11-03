[]{#sec:movtivation label="sec:movtivation"}

![Overall Architecture of MELD](pdfs/motivation.pdf){#motivation width="\\textwidth"}

The pressure point in production malware defense is not pushing static accuracy higher, but remaining calibrated when adversaries mutate their behavior. Temporal and family drift repeatedly degrade high-capacity detectors in practice [@li2024revisiting; @10711271], so robustness has to be engineered into the workflow rather than patched in afterwards.

Off-the-shelf large language models are not a turnkey remedy. Prompt-only usage leaves thresholds unstable, while tuning backbone parameters embeds sandbox-specific bias and forces continual retraining [@zhao2021calibrate; @li2021prefix; @zaken2022bitfit]. For low-FPR environments, this maintenance burden is difficult to sustain.

Layer-probing research on transformers shows that intermediate depths capture progressively abstract semantics aligned with downstream structure [@tenney2019bert; @jawahar2019does]. Security surveys further indicate that mid-layer features often remain discriminative under distribution shift [@demetrio2021adversarial]. These findings suggest a different strategy: keep the backbone frozen and identify the representation layers that remain stable as behavior evolves.

MELD therefore rests on three hypotheses: (i) **Hierarchical semantics**—different transformer depths correspond to different behavioral abstractions; (ii) **Stable layers exist**—some intermediate layers preserve intent under temporal or family drift; (iii) **Linear separability**—once the right layer is selected, lightweight linear probes are sufficient for calibrated classification. As shown in Figure @motivation, the remainder of this section operationalizes these hypotheses: we textualize heterogeneous CAPE evidence, evaluate all Qwen3-0.6B layers under simulated drift to locate the stable band, and train calibrated linear probes on top. This design choice underpins the robustness and maintainability that MELD aims to deliver.
