In accordance with the principles of open science, we commit to making our research fully reproducible. All artifacts are open-sourced at <https://github.com/MeldProject/MELD>, and the dataset is available at <https://huggingface.co/datasets/MeldProject/MELD-DS-448>. For convenient sample management, the complementary sample management system has also been open-sourced, with the code available at <https://github.com/meld-project/SampleFarm>.

Our research artifact includes the following key components:

1.  The MELD-DS-448 dataset and generation tools, which include the complete dataset used in our evaluation in Section 6, comprising 26,166 malicious samples.

2.  The SampleFarm open source sample management system is released under the CC BY-NC-SA 4.0 license, which was built and used for dataset creation and management in Appendix B.

3.  Full source code of the MELD Framework and experimental reproduction package are released under the CC BY-NC-SA 4.0 license, which include not only the complete implementation of the core three-stage MELD pipeline (textualization, feature extraction, layer selection) but also deterministic data partitioning scripts for generating the exact time-OOD and family-OOD splits used, the trained lightweight classifiers and final configurations, and all necessary scripts to reproduce every table and figure presented in this paper, with fixed random seeds (seed=42) and pinned dependencies to ensure full research reproducibility.
