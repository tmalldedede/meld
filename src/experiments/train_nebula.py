#!/usr/bin/env python3
"""
Fine-tune Nebula TransformerEncoderChunks on本地 CAPE JSON 数据。

流程：
 1. 将恶意/良性 JSON 报告编码为 Nebula BPE token 序列；
 2. 按 stratified holdout 划分训练 / 验证 / 测试；
 3. 使用官方 ModelTrainer 进行监督训练，可选 GPU；
 4. 在验证 / 测试集上评估并输出指标与模型权重。

依赖：
  - third_party/nebula 仓库；
  - torch、numpy、sklearn、tqdm、sentencepiece 等。
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from sklearn.model_selection import StratifiedShuffleSplit
from tqdm import tqdm

ROOT_DIR = Path(__file__).resolve().parents[2]
NEBULA_REPO = ROOT_DIR / "third_party" / "nebula"
if not NEBULA_REPO.exists():
    raise RuntimeError(
        "未找到 third_party/nebula。请先执行：\n"
        "  git clone https://github.com/dtrizna/nebula third_party/nebula"
    )

import sys

if str(NEBULA_REPO) not in sys.path:
    sys.path.insert(0, str(NEBULA_REPO))

import torch
from torch.optim import AdamW
from torch.nn import BCEWithLogitsLoss

from nebula import Nebula, ModelTrainer  # type: ignore

LOGGER = logging.getLogger("train_nebula")


# --------------------------------------------------------------------------- #
# 配置
# --------------------------------------------------------------------------- #


@dataclass
class TrainConfig:
    mal_dir: str
    benign_dir: str
    output_dir: str
    model_out: Optional[str] = None
    summary_out: Optional[str] = None
    tokenizer: str = "bpe"  # bpe / whitespace
    seq_len: int = 512
    limit_per_class: Optional[int] = None
    val_ratio: float = 0.1
    test_ratio: float = 0.2
    seed: int = 42
    epochs: int = 5
    batch_size: int = 96
    learning_rate: float = 3e-4
    weight_decay: float = 1e-2
    time_budget_min: Optional[float] = None  # minutes
    device: Optional[str] = None  # cpu / cuda / mps / auto
    cache_npz: Optional[str] = None
    progress: bool = False
    target_fpr: float = 0.01

    config_path: Optional[str] = field(default=None, repr=False, compare=False)

    def validate(self) -> None:
        for name in ("mal_dir", "benign_dir"):
            path = Path(getattr(self, name))
            if not path.exists() or not path.is_dir():
                raise FileNotFoundError(f"{name} 目录不存在：{path}")
        if self.limit_per_class is not None and self.limit_per_class < 1:
            raise ValueError("limit_per_class 至少为 1")
        if not (0 < self.val_ratio < 1) or not (0 < self.test_ratio < 1):
            raise ValueError("val_ratio/test_ratio 必须在 (0,1) 内")
        if self.val_ratio + self.test_ratio >= 0.95:
            raise ValueError("val_ratio + test_ratio 过大")
        if self.seq_len <= 0:
            raise ValueError("seq_len 必须为正")
        if self.epochs <= 0:
            raise ValueError("epochs 必须为正")
        if self.batch_size <= 0:
            raise ValueError("batch_size 必须为正")
        if not (0 < self.target_fpr < 1):
            raise ValueError("target_fpr 必须在 (0,1) 之间")
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        if self.model_out:
            Path(self.model_out).parent.mkdir(parents=True, exist_ok=True)
        if self.summary_out:
            Path(self.summary_out).parent.mkdir(parents=True, exist_ok=True)


def load_config_file(path: Optional[str]) -> Dict:
    if not path:
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("配置文件需为 JSON 对象")
    return data


def build_parser(defaults: Dict) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=str, default=None, help="JSON 配置文件路径")
    parser.add_argument("--mal_dir", type=str, default=defaults.get("mal_dir"))
    parser.add_argument("--benign_dir", type=str, default=defaults.get("benign_dir"))
    parser.add_argument("--output_dir", type=str, default=defaults.get("output_dir", "outputs/nebula_train"))
    parser.add_argument("--model_out", type=str, default=defaults.get("model_out"))
    parser.add_argument("--summary_out", type=str, default=defaults.get("summary_out"))
    parser.add_argument("--tokenizer", choices=["bpe", "whitespace"], default=defaults.get("tokenizer", "bpe"))
    parser.add_argument("--seq_len", type=int, default=defaults.get("seq_len", 512))
    parser.add_argument("--limit_per_class", type=int, default=defaults.get("limit_per_class"))
    parser.add_argument("--val_ratio", type=float, default=defaults.get("val_ratio", 0.1))
    parser.add_argument("--test_ratio", type=float, default=defaults.get("test_ratio", 0.2))
    parser.add_argument("--seed", type=int, default=defaults.get("seed", 42))
    parser.add_argument("--epochs", type=int, default=defaults.get("epochs", 5))
    parser.add_argument("--batch_size", type=int, default=defaults.get("batch_size", 96))
    parser.add_argument("--learning_rate", type=float, default=defaults.get("learning_rate", 3e-4))
    parser.add_argument("--weight_decay", type=float, default=defaults.get("weight_decay", 1e-2))
    parser.add_argument("--time_budget_min", type=float, default=defaults.get("time_budget_min"))
    parser.add_argument("--device", type=str, default=defaults.get("device"))
    parser.add_argument("--cache_npz", type=str, default=defaults.get("cache_npz"))
    parser.add_argument("--progress", action="store_true", default=defaults.get("progress", False))
    parser.add_argument("--target_fpr", type=float, default=defaults.get("target_fpr", 0.01))
    return parser


def parse_config() -> TrainConfig:
    base_parser = argparse.ArgumentParser(add_help=False)
    base_parser.add_argument("--config", type=str, default=None)
    base_args, remaining = base_parser.parse_known_args()
    cfg_dict = load_config_file(base_args.config)
    parser = build_parser(cfg_dict)
    args = parser.parse_args(remaining)
    merged = {**cfg_dict, **{k: v for k, v in vars(args).items() if v is not None}}
    merged["config_path"] = base_args.config
    cfg = TrainConfig(**merged)
    cfg.validate()
    return cfg


# --------------------------------------------------------------------------- #
# 数据准备
# --------------------------------------------------------------------------- #


def list_json_files(directory: str) -> List[Path]:
    return sorted(path for path in Path(directory).glob("*.json") if path.is_file())


def select_subset(paths: List[Path], limit: Optional[int]) -> List[Path]:
    if limit is None or limit >= len(paths):
        return paths
    return paths[:limit]


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        return json.load(f)


def encode_reports(
    nebula_model: Nebula,
    paths: Sequence[Path],
    label: int,
    *,
    progress: bool = False,
) -> Tuple[List[np.ndarray], List[int], List[str]]:
    features: List[np.ndarray] = []
    labels: List[int] = []
    ids: List[str] = []

    iterator = paths
    if progress:
        iterator = tqdm(iterator, desc=f"Encoding label={label}", total=len(paths))

    for path in iterator:
        try:
            report = load_json(path)
            arr = nebula_model.preprocess(report)
            if arr.ndim == 2:
                arr = arr[0]
        except Exception as exc:
            LOGGER.warning("编码失败 %s: %s", path.name, exc)
            continue
        features.append(arr.astype(np.int32, copy=False))
        labels.append(label)
        ids.append(path.stem)
    return features, labels, ids


def load_or_build_dataset(cfg: TrainConfig) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    if cfg.cache_npz:
        cache_path = Path(cfg.cache_npz)
        if cache_path.exists():
            LOGGER.info("从缓存加载特征：%s", cache_path)
            data = np.load(cache_path, allow_pickle=False)
            return data["features"], data["labels"], data["ids"].tolist()

    nebula_model = Nebula(
        vocab_size=50000,
        seq_len=cfg.seq_len,
        tokenizer=cfg.tokenizer,
    )
    nebula_model.model.eval()  # 训练前先编码

    mal_paths = select_subset(list_json_files(cfg.mal_dir), cfg.limit_per_class)
    ben_paths = select_subset(list_json_files(cfg.benign_dir), cfg.limit_per_class)
    LOGGER.info("读取恶意样本 %d 个，良性样本 %d 个。", len(mal_paths), len(ben_paths))

    mal_feat, mal_labels, mal_ids = encode_reports(nebula_model, mal_paths, 1, progress=cfg.progress)
    ben_feat, ben_labels, ben_ids = encode_reports(nebula_model, ben_paths, 0, progress=cfg.progress)

    all_features = mal_feat + ben_feat
    if not all_features:
        raise RuntimeError("未成功编码任何样本，请检查 JSON 结构是否符合 Nebula 预处理要求。")
    if not mal_feat:
        raise RuntimeError("未成功编码恶意样本，请确认 mal_dir 中的 JSON 格式。")
    if not ben_feat:
        raise RuntimeError("未成功编码良性样本，请确认 benign_dir 中的 JSON 格式。")

    features = np.vstack(all_features)
    labels = np.array(mal_labels + ben_labels, dtype=np.int8)
    ids = mal_ids + ben_ids

    if cfg.cache_npz:
        cache_path = Path(cfg.cache_npz)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache_path, features=features, labels=labels, ids=np.array(ids))
        LOGGER.info("特征已缓存至 %s", cache_path)

    return features, labels, ids


def stratified_holdout_indices(y: np.ndarray, val_ratio: float, test_ratio: float, seed: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    idx = np.arange(len(y))
    sss1 = StratifiedShuffleSplit(n_splits=1, test_size=test_ratio, random_state=seed)
    train_val_idx, test_idx = next(sss1.split(idx, y))
    val_rel = val_ratio / (1 - test_ratio)
    sss2 = StratifiedShuffleSplit(n_splits=1, test_size=val_rel, random_state=seed + 1)
    train_idx_rel, val_idx_rel = next(sss2.split(train_val_idx, y[train_val_idx]))
    train_idx = train_val_idx[train_idx_rel]
    val_idx = train_val_idx[val_idx_rel]
    return train_idx, val_idx, test_idx


# --------------------------------------------------------------------------- #
# 训练与评估
# --------------------------------------------------------------------------- #


def pick_metrics(fp_rates: Sequence[float], tprs: Sequence[float], f1s: Sequence[float], target_fpr: float) -> Dict[str, float]:
    idx = min(range(len(fp_rates)), key=lambda i: abs(fp_rates[i] - target_fpr))
    return {
        "target_fpr": float(target_fpr),
        "nearest_fpr": float(fp_rates[idx]),
        "tpr": float(tprs[idx]),
        "f1": float(f1s[idx]),
        "index": idx,
    }


def prepare_device(device: Optional[str]) -> str:
    if device:
        dev = device.lower()
        if dev in {"cpu", "cuda", "mps"}:
            if dev == "cuda" and not torch.cuda.is_available():
                raise RuntimeError("指定使用 CUDA 但当前环境不可用。")
            if dev == "mps" and not torch.backends.mps.is_available():
                raise RuntimeError("指定使用 MPS 但当前环境不可用。")
            return dev
        raise ValueError("device 仅支持 cpu / cuda / mps / auto")
    if torch.cuda.is_available():
        return "cuda"
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():  # type: ignore[attr-defined]
        return "mps"
    return "cpu"


def train_and_evaluate(cfg: TrainConfig) -> Dict:
    features, labels, ids = load_or_build_dataset(cfg)
    LOGGER.info("总样本数：%d", len(labels))

    train_idx, val_idx, test_idx = stratified_holdout_indices(labels, cfg.val_ratio, cfg.test_ratio, cfg.seed)
    X_train = features[train_idx]
    y_train = labels[train_idx].astype(np.float32)
    X_val = features[val_idx]
    y_val = labels[val_idx].astype(np.float32)
    X_test = features[test_idx]
    y_test = labels[test_idx].astype(np.float32)

    LOGGER.info("划分数据 => train: %d, val: %d, test: %d", len(X_train), len(X_val), len(X_test))

    device = prepare_device(cfg.device)
    LOGGER.info("使用设备：%s", device)

    nebula_model = Nebula(
        vocab_size=50000,
        seq_len=cfg.seq_len,
        tokenizer=cfg.tokenizer,
    )
    model = nebula_model.model  # TransformerEncoderChunks

    trainer = ModelTrainer(
        model=model,
        device=torch.device(device),
        loss_function=BCEWithLogitsLoss(),
        optimizer_class=AdamW,
        optimizer_config={"lr": cfg.learning_rate, "weight_decay": cfg.weight_decay},
        optim_scheduler=None,
        batchSize=cfg.batch_size,
        verbosity_n_batches=100,
        outputFolder=cfg.output_dir,
    )

    time_budget = int(cfg.time_budget_min * 60) if cfg.time_budget_min else None
    trainer.train(
        X_train,
        y_train,
        epochs=cfg.epochs,
        time_budget=time_budget,
    )

    val_loss, val_tprs, val_f1s, val_auc = trainer.evaluate(X_val, y_val)
    test_loss, test_tprs, test_f1s, test_auc = trainer.evaluate(X_test, y_test)

    target_val = pick_metrics(trainer.fp_rates, val_tprs, val_f1s, cfg.target_fpr)
    target_test = pick_metrics(trainer.fp_rates, test_tprs, test_f1s, cfg.target_fpr)

    summary = {
        "config": {
            **{k: v for k, v in asdict(cfg).items() if k not in {"config_path"}},
            "device": device,
        },
        "dataset": {
            "total": int(len(labels)),
            "train": int(len(X_train)),
            "val": int(len(X_val)),
            "test": int(len(X_test)),
        },
        "train": {
            "epochs": cfg.epochs,
            "time_budget_sec": time_budget,
            "train_auc_last": float(trainer.auc[-1]) if trainer.auc else None,
            "fp_rates": [float(f) for f in trainer.fp_rates],
            "train_tpr_last": trainer.train_tprs[-1].tolist() if trainer.train_tprs.size else [],
            "train_f1_last": trainer.train_f1s[-1].tolist() if trainer.train_f1s.size else [],
        },
        "validation": {
            "loss_mean": float(np.mean(val_loss)),
            "auc": float(val_auc),
            "tprs": [float(x) for x in val_tprs],
            "f1s": [float(x) for x in val_f1s],
            "target": target_val,
        },
        "test": {
            "loss_mean": float(np.mean(test_loss)),
            "auc": float(test_auc),
            "tprs": [float(x) for x in test_tprs],
            "f1s": [float(x) for x in test_f1s],
            "target": target_test,
        },
    }

    if cfg.summary_out:
        with open(cfg.summary_out, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        LOGGER.info("训练摘要已写入 %s", cfg.summary_out)

    if cfg.model_out:
        torch.save(model.state_dict(), cfg.model_out)
        LOGGER.info("模型权重已保存至 %s", cfg.model_out)

    return summary


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #


def setup_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")


def main() -> None:
    setup_logging()
    cfg = parse_config()
    LOGGER.info("训练配置：%s", cfg)
    summary = train_and_evaluate(cfg)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
