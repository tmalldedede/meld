# MalwareDrift 实验数据集指南

本目录用于管理概念漂移实验的数据与结果。核心流程分为三步：

1. **准备 Markdown 行为报告**（`yangben/MalwareDrift/behavior_markdown`）  
   由 `capejson2md` 工具从 CAPE JSON 转换而来。
2. **根据官方标签生成实验子集**  
   使用 `scripts/prepare_malware_drift.py` 将 `pre-drift / post-drift` 报告整理到统一结构。
3. **调用 `src/lec/train_lec.py` 进行训练评估**  
   新训练脚本支持配置文件、特征缓存以及 MPS/GPU。

---

## 1. 元信息与目录

```
experiments/
├── data/                         # 原始数据与标签（保持只读）
│   └── MalwareDrift_Labels.csv   # 官方标签文件
├── datasets/                     # 生成的实验子集会放在这里
├── results/                      # 训练输出（需自行创建）
├── lec_config.json               # 训练示例配置
└── README.md                     # 本文件
```

CSV 字段说明：

| 列名              | 含义                     |
|-------------------|--------------------------|
| `Malware SHA-256` | 样本 SHA-256 哈希        |
| `Family`          | 恶意软件家族（字符串）   |
| `Label`           | 二分类标签（1=恶意）     |
| `State`           | 漂移阶段（`pre-drift` / `post-drift`） |

---

## 2. 生成概念漂移数据集

脚本 `scripts/prepare_malware_drift.py` 会读取元信息，将 Markdown 报告按照 `State` 分类到指定目录，并为每个子集生成 `metadata.json`。

```bash
python scripts/prepare_malware_drift.py \
  --meta experiments/data/MalwareDrift_Labels.csv \
  --md-root yangben/MalwareDrift/behavior_markdown \
  --out-dir experiments/datasets/malware_drift_split
```

运行后目录结构示例：

```
experiments/datasets/malware_drift_split/
├── pre_drift/
│   ├── black/*.md
│   ├── white/*.md
│   └── metadata.json
└── post_drift/
    ├── black/*.md
    ├── white/*.md
    └── metadata.json
```

默认使用符号链接节省空间，可添加 `--copy` 改为复制。部分哈希在行为报告目录中缺失会被自动跳过，日志中会显示数量。

常用可选参数：

| 参数               | 说明                                 |
|--------------------|--------------------------------------|
| `--states`         | 指定导出的状态列表，默认 `pre/post` |
| `--metadata-format`| `json` 或 `csv`                      |
| `--copy`           | 使用复制而非符号链接                |
| `--verbose`        | 输出调试级别日志                    |

---

## 3. 训练脚本使用

生成数据后可使用 `src/lec/train_lec.py` 进行层级特征训练。新版脚本特性：

- 支持 `--config` JSON 配置，所有 CLI 参数均可写入文件；
- 自动检测 CUDA/MPS/CPU，支持 Mac M 系列 GPU；
- 统一的特征缓存与阈值搜索逻辑；
- `--cache_dir` 可开启特征缓存；
- 输出 JSON 汇总，附带完整配置快照。

示例：

```bash
python src/lec/train_lec.py \
  --model_dir ./models/qwen3-0.6b \
  --md_dir experiments/datasets/malware_drift_split/pre_drift \
  --split_mode cv \
  --n_splits 5 \
  --max_tokens 1024 \
  --stride 256 \
  --clf logreg \
  --progress \
  --out experiments/results/pre_drift_cv.json
```

在概念漂移实验中，可将 `pre_drift` 作为训练集，`post_drift` 作为外部评估集。`split_mode dir` 支持显式指定 `--train_dir --val_dir --test_dir`。

---

## 4. 常见问题

- **缺失报告**：日志提示 “缺失 X 个样本”，说明 CSV 中部分哈希在 Markdown 目录下不存在，可检查行为转换是否完整；脚本会自动跳过。
- **MPS/CUDA 设备**：若使用 Mac GPU，确保安装支持 MPS 的 PyTorch，脚本会自动选择 `mps`。
- **特征重复编码**：建议指定 `--cache_dir ./cache/features`，在多次实验时显著加速。
- **结果整合**：所有训练输出 JSON 会保存在 `experiments/results/`，可使用 Pandas 或自定义脚本批量分析。

---

## 5. 参考链接

- [MalwareDrift 官方仓库](https://github.com/MHunt-er/Benchmarking-Malware-Family-Classification)
- [CAPE 沙箱](https://github.com/kevoreilly/CAPEv2)
- [Qwen 模型](https://github.com/QwenLM/Qwen)

欢迎根据实验需要扩展字段或添加新的状态切分。***
