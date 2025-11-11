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

---

## 6. 批量调度实验：`run_suite`

为避免逐个脚本调用的重复工作，可使用 `src/experiments/run_suite.py` 按配置批量运行基线与 LEC 任务。

### 6.1 配置结构

`experiments/suites/sample_meld_suite.json` 提供了示例。核心字段如下：

```jsonc
{
  "output_dir": "../results/auto_runs",
  "summary_path": "../results/auto_runs/summary.json",
  "runs": [
    {
      "name": "tfidf_word_cv_pre_drift",
      "runner": "text_baseline",
      "enabled": false,
      "params": {
        "md_dir": "experiments/datasets/malware_drift_split/pre_drift",
        "split_mode": "cv",
        "encoder": "tfidf_word",
        "n_splits": 5,
        "target_fpr": 0.01,
        "seeds": [40, 41, 42]
      }
    }
  ]
}
```

- `runner` 取值：`lec` / `text_baseline` / `embedding_baseline` / `nebula_baseline`。
- `params` 对应各自脚本的 CLI 参数；相对路径会自动基于配置文件所在目录解析。
- `enabled=false` 的条目会被跳过，可用于暂存尚未准备好的实验。

### 6.2 运行方式

```bash
python -m src.experiments.run_suite \
  --config experiments/suites/sample_meld_suite.json \
  --dry-run
```

- 去掉 `--dry-run` 即可真正执行；默认日志写入标准输出。
- `--out` 可覆盖配置中的 `summary_path`，生成包含所有任务状态与关键指标的汇总 JSON。
- 若希望在首个失败后终止，可加 `--fail-fast`。

### 6.3 注意事项

- 在缺省环境下尚未安装 PyYAML 时，请使用 JSON 配置；若需 YAML，记得 `pip install pyyaml`。
- wrapper 仅负责调度，结果 JSON 仍由各自脚本生成；后续分析可复用 `analyze_results.py` 等工具。
- 新增 runner 类型时需在 `src/experiments/run_suite.py` 中注册。
- 若启用 `nebula_baseline`，需提前 `git clone https://github.com/dtrizna/nebula third_party/nebula` 并安装其依赖（torch、sentencepiece、speakeasy-emulator 可选等）。

---

## 7. Nebula 训练脚本：`train_nebula.py`

若需在本地 CAPE 数据上细调 Nebula Transformer，可使用 `src/experiments/train_nebula.py`。脚本会：

1. 将恶意/良性 JSON 报告编码成 Nebula 预训练 BPE 序列；
2. 按 stratifed holdout 划分 train/val/test；
3. 调用 Nebula 官方 `ModelTrainer` 训练 TransformerEncoderChunks；
4. 在验证与测试集上评估并导出模型权重与指标。

示例：

```bash
python3 src/experiments/train_nebula.py \
  --mal_dir data/cape_json/cape_report_malware \
  --benign_dir data/cape_json/cape_reports_benign \
  --output_dir experiments/results/nebula_finetune \
  --model_out experiments/results/nebula_finetune/meld_nebula.torch \
  --summary_out experiments/results/nebula_finetune/summary.json \
  --epochs 5 \
  --batch_size 96 \
  --progress
```

可选参数：

| 参数 | 说明 |
|------|------|
| `--limit_per_class` | 限制每类样本数量，便于快速调试 |
| `--cache_npz` | 将编码后的特征缓存为 `.npz`，重复运行可直接加载 |
| `--time_budget_min` | 设置训练时间上限（分钟），到点自动停止 |
| `--device` | 指定 `cpu`/`cuda`/`mps`，默认自动检测 |
| `--target_fpr` | 评估时报告最接近该 FPR 的 TPR/F1 |

注意事项：

- 仍采用 Nebula 默认的 50k BPE tokenizer 与预训练权重作为初始化；脚本会在训练完成后保存新的 `state_dict`。
- 输入 JSON 需包含足够的行为字段（理想情况下接近 Speakeasy 格式）；若字段缺失，编码阶段可能被跳过并写入日志。
- 训练过程会在 `output_dir` 的 `training_files/` 下输出中间指标，可直接复用 Nebula 原始分析脚本查看。

欢迎根据实验需要扩展字段或添加新的状态切分。***
