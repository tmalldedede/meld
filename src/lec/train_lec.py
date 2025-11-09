#!/usr/bin/env python3
"""
逐层 LEC 训练脚本（不集成 Venn-Abers）
主要改进：
  - 统一的配置加载与日志输出，支持 --config JSON 文件；
  - LayerwiseFeatureExtractor 仅实例化一次，并正确处理 CUDA Tensor -> NumPy；
  - 训练/评估流程模块化，避免 cv/holdout/dir 三处重复代码；
  - 输出目录、安全检查与结果 JSON 管理更加严谨。
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from dataclasses import dataclass, field, asdict, replace
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("TRANSFORMERS_NO_FLAX", "1")

import numpy as np
import statistics
import torch
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, StratifiedShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from tqdm import tqdm

from feature_extractor import LayerwiseFeatureExtractor

# W&B integration (optional)
try:
    import wandb
    WANDB_AVAILABLE = True
except ImportError:
    WANDB_AVAILABLE = False
    wandb = None


LOGGER = logging.getLogger("train_lec")

LOGREG_GAMMAS = (0.01, 0.1, 1.0)


# --------------------------------------------------------------------------- #
# 数据与配置处理
# --------------------------------------------------------------------------- #


@dataclass
class TrainConfig:
    model_dir: str
    split_mode: str = "cv"  # cv / holdout / dir
    md_dir: Optional[str] = None
    train_dir: Optional[str] = None
    val_dir: Optional[str] = None
    test_dir: Optional[str] = None
    val_ratio: float = 0.1
    test_ratio: float = 0.2
    seed: int = 42
    seeds: Optional[List[int]] = None
    limit: Optional[int] = None
    max_tokens: int = 1024
    stride: int = 256
    clf: str = "logreg"  # logreg / ridge
    n_splits: int = 10
    until_layer: Optional[int] = None  # 前向至第几层（1-based）
    out: Optional[str] = None
    gpu: int = 0
    progress: bool = False
    save_raw: bool = False
    run_tag: str = ""
    cache_dir: Optional[str] = None  # 若指定，将特征缓存至该目录
    target_fpr: float = 0.01
    lambda_penalty: float = 0.1
    bootstrap_samples: int = 0

    # W&B 配置
    use_wandb: bool = False  # 是否启用 W&B 记录
    wandb_project: str = "lec-experiments"  # W&B 项目名
    wandb_entity: Optional[str] = None  # W&B 实体名（可选）
    wandb_api_key: Optional[str] = None  # W&B API 密钥

    # 仅 CLI 使用，不进入结果 JSON
    config_path: Optional[str] = field(default=None, repr=False, compare=False)

    def validate(self) -> None:
        if self.split_mode not in {"cv", "holdout", "dir"}:
            raise ValueError(f"split_mode 必须是 cv/holdout/dir 之一，当前为 {self.split_mode}")
        if self.split_mode == "dir":
            missing = [k for k in ("train_dir", "val_dir", "test_dir") if not getattr(self, k)]
            if missing:
                raise ValueError(f"dir 模式需要提供 {missing}")
        elif not self.md_dir:
            raise ValueError("cv/holdout 模式需要指定 --md_dir")
        if self.limit is not None and self.limit < 2:
            raise ValueError("limit 至少为 2 才有意义")
        if self.cache_dir:
            os.makedirs(self.cache_dir, exist_ok=True)
        if not (0.0 < self.target_fpr < 1.0):
            raise ValueError("target_fpr 必须在 (0, 1) 之间")
        if self.lambda_penalty < 0:
            raise ValueError("lambda_penalty 不能为负")
        if self.bootstrap_samples < 0:
            raise ValueError("bootstrap_samples 不能为负")
        if self.seeds:
            if not all(isinstance(seed, int) for seed in self.seeds):
                raise ValueError("seeds 必须是整数列表")
            unique_seeds = sorted(dict.fromkeys(self.seeds))
            if not unique_seeds:
                raise ValueError("seeds 列表不能为空")
            self.seeds = unique_seeds


# --------------------------------------------------------------------------- #
# 工具函数
# --------------------------------------------------------------------------- #


def load_config_file(path: Optional[str]) -> Dict:
    if not path:
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("配置文件需为 JSON 对象")
    return data


def build_parser(defaults: Dict) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, default=None, help="JSON 配置文件路径")
    parser.add_argument("--model_dir", type=str, default=defaults.get("model_dir"))
    parser.add_argument("--md_dir", type=str, default=defaults.get("md_dir"))
    parser.add_argument("--split_mode", choices=["cv", "holdout", "dir"], default=defaults.get("split_mode", "cv"))
    parser.add_argument("--val_ratio", type=float, default=defaults.get("val_ratio", 0.1))
    parser.add_argument("--test_ratio", type=float, default=defaults.get("test_ratio", 0.2))
    parser.add_argument("--train_dir", type=str, default=defaults.get("train_dir"))
    parser.add_argument("--val_dir", type=str, default=defaults.get("val_dir"))
    parser.add_argument("--test_dir", type=str, default=defaults.get("test_dir"))
    parser.add_argument("--seed", type=int, default=defaults.get("seed", 42))
    parser.add_argument("--seeds", type=str, default=None, help="逗号分隔的多随机种子，例如 40,41,42")
    parser.add_argument("--limit", type=int, default=defaults.get("limit"))
    parser.add_argument("--max_tokens", type=int, default=defaults.get("max_tokens", 1024))
    parser.add_argument("--stride", type=int, default=defaults.get("stride", 256))
    parser.add_argument("--clf", choices=["logreg", "ridge"], default=defaults.get("clf", "logreg"))
    parser.add_argument("--n_splits", type=int, default=defaults.get("n_splits", 10))
    parser.add_argument("--until_layer", type=int, default=defaults.get("until_layer"))
    parser.add_argument("--out", type=str, default=defaults.get("out"))
    parser.add_argument("--gpu", type=int, default=defaults.get("gpu", 0))
    parser.add_argument("--progress", action="store_true", default=defaults.get("progress", False))
    parser.add_argument("--save_raw", action="store_true", default=defaults.get("save_raw", False))
    parser.add_argument("--run_tag", type=str, default=defaults.get("run_tag", ""))
    parser.add_argument("--cache_dir", type=str, default=defaults.get("cache_dir"))
    parser.add_argument("--target_fpr", type=float, default=defaults.get("target_fpr", 0.01))
    parser.add_argument("--lambda_penalty", type=float, default=defaults.get("lambda_penalty", 0.1))
    parser.add_argument("--bootstrap_samples", type=int, default=defaults.get("bootstrap_samples", 0))
    parser.add_argument("--use_wandb", action="store_true", default=defaults.get("use_wandb", False))
    parser.add_argument("--wandb_project", type=str, default=defaults.get("wandb_project", "lec-experiments"))
    parser.add_argument("--wandb_entity", type=str, default=defaults.get("wandb_entity"))
    parser.add_argument("--wandb_api_key", type=str, default=defaults.get("wandb_api_key"))
    return parser


def parse_config() -> TrainConfig:
    # 先解析 --config
    base_parser = argparse.ArgumentParser(add_help=False)
    base_parser.add_argument("--config", type=str, default=None)
    base_args, remaining = base_parser.parse_known_args()
    cfg_dict = load_config_file(base_args.config)
    parser = build_parser(cfg_dict)
    args = parser.parse_args(remaining)
    merged = {**cfg_dict, **{k: v for k, v in vars(args).items() if v is not None}}
    merged.pop("th_step", None)
    merged["config_path"] = base_args.config
    seeds_value = merged.pop("seeds", None)
    if seeds_value:
        if isinstance(seeds_value, str):
            parsed = [s.strip() for s in seeds_value.split(",")]
            seed_list = [int(s) for s in parsed if s]
        elif isinstance(seeds_value, list):
            seed_list = [int(s) for s in seeds_value if isinstance(s, (int, str))]
        else:
            raise ValueError("--seeds 参数解析失败")
        if not seed_list:
            raise ValueError("--seeds 至少提供一个整数种子")
        merged["seeds"] = seed_list
        merged.setdefault("seed", seed_list[0])
    config = TrainConfig(**merged)
    config.validate()
    return config


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    )


def init_wandb(cfg: TrainConfig) -> Optional[str]:
    """初始化 W&B，返回 run_id"""
    if not cfg.use_wandb or not WANDB_AVAILABLE:
        LOGGER.info("W&B 未启用或不可用，跳过初始化")
        return None

    try:
        # 设置 API key（如果提供）
        if cfg.wandb_api_key:
            wandb.login(key=cfg.wandb_api_key)

        # 构建运行名称
        run_name = f"lec-{cfg.split_mode}"
        if cfg.run_tag:
            run_name += f"-{cfg.run_tag}"
        if cfg.until_layer:
            run_name += f"-L{cfg.until_layer}"

        # 初始化 W&B
        wandb.init(
            project=cfg.wandb_project,
            entity=cfg.wandb_entity,
            name=run_name,
            config=asdict(cfg),
            tags=[cfg.split_mode, cfg.clf, f"model_{os.path.basename(cfg.model_dir)}"],
            reinit=True,
        )

        LOGGER.info(f"W&B 初始化成功，项目: {cfg.wandb_project}, 运行: {run_name}")
        return wandb.run.id

    except Exception as exc:
        LOGGER.warning(f"W&B 初始化失败: {exc}")
        return None


# --------------------------------------------------------------------------- #
# 数据加载
# --------------------------------------------------------------------------- #


def load_md_reports(md_dir: str, limit: Optional[int] = None) -> Tuple[List[str], List[int], List[str]]:
    """
    读取 Markdown 文本与标签，同时返回对应文件路径，便于缓存与追踪。
    标签优先顺序：
      1) 同名 .label；
      2) 父目录包含 'black/white/malicious/benign'；
      3) 'unknown' 目录跳过。
    """
    md_paths: List[str] = []
    for root, _, fnames in os.walk(md_dir, followlinks=True):
        for fn in fnames:
            if fn.endswith(".md"):
                md_paths.append(os.path.join(root, fn))
    md_paths.sort()

    texts, labels, kept_paths = [], [], []
    skipped_unknown = 0
    for path in md_paths:
        label_path = os.path.splitext(path)[0] + ".label"
        label: Optional[int] = None
        if os.path.exists(label_path):
            try:
                with open(label_path, "r", encoding="utf-8", errors="ignore") as f:
                    label = int(f.read().strip())
            except Exception:
                LOGGER.warning("读取标签失败，改用目录推断：%s", label_path)
                label = None
        if label is None:
            parts_lower = [p.lower() for p in os.path.normpath(path).split(os.sep)]
            if any("black" in p or "malicious" in p for p in parts_lower):
                label = 1
            elif any("white" in p or "benign" in p for p in parts_lower):
                label = 0
            elif "unknown" in parts_lower:
                skipped_unknown += 1
                continue
            else:
                LOGGER.debug("无法确定标签，跳过：%s", path)
                continue
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            texts.append(f.read())
        labels.append(label)
        kept_paths.append(path)

    if skipped_unknown:
        LOGGER.info("跳过 unknown 样本 %d 个。", skipped_unknown)

    if limit is not None and len(labels) > limit:
        LOGGER.info("限制样本数至 %d，进行分层抽样。", limit)
        y_arr = np.array(labels, dtype=int)
        idx_all = np.arange(len(labels))
        sss = StratifiedShuffleSplit(n_splits=1, train_size=limit, random_state=42)
        keep_idx, _ = next(sss.split(idx_all, y_arr))
        texts = [texts[i] for i in keep_idx]
        labels = [labels[i] for i in keep_idx]
        kept_paths = [kept_paths[i] for i in keep_idx]

    return texts, labels, kept_paths


# --------------------------------------------------------------------------- #
# 特征提取与缓存
# --------------------------------------------------------------------------- #


def build_extractor(model_dir: str, gpu: int, dtype: Optional[str] = "float16") -> LayerwiseFeatureExtractor:
    if torch.cuda.is_available():
        device = f"cuda:{gpu}"
    elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"
    LOGGER.info("使用设备 %s 进行特征提取。", device)
    return LayerwiseFeatureExtractor(model_dir=model_dir, device=device, dtype=dtype)


def texts_to_features(
    texts: Sequence[str],
    extractor: LayerwiseFeatureExtractor,
    max_tokens: int,
    stride: int,
    until_layer: Optional[int],
    progress: bool = False,
) -> np.ndarray:
    iterator: Iterable[int] = range(len(texts))
    if progress:
        iterator = tqdm(iterator, total=len(texts), desc="Encoding docs")
    feats: List[np.ndarray] = []
    for idx in iterator:
        tensor = extractor.encode_document_layers(
            text=texts[idx],
            max_tokens=max_tokens,
            stride=stride,
            until_layer=until_layer,
        )
        if tensor.is_cuda:
            tensor = tensor.detach().cpu()
        feat_np = tensor.numpy()
        # 清理 inf 和 nan 值，转换为 float32
        feat_np = np.nan_to_num(feat_np, nan=0.0, posinf=1e6, neginf=-1e6)
        feat_np = feat_np.astype(np.float32)  # 转换为 float32 避免 float16 溢出
        feats.append(feat_np)
        # 每个文档处理完后立即清理GPU内存
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    features = np.stack(feats, axis=0)
    # 最终清理：确保所有特征都是有效的 float32
    features = np.nan_to_num(features, nan=0.0, posinf=1e6, neginf=-1e6)
    features = features.astype(np.float32)
    return features


def maybe_cache_features(
    cache_dir: Optional[str],
    key: str,
    compute_fn,
) -> np.ndarray:
    if not cache_dir:
        return compute_fn()
    cache_path = os.path.join(cache_dir, f"{key}.npy")
    if os.path.exists(cache_path):
        LOGGER.info("命中特征缓存：%s", cache_path)
        return np.load(cache_path)
    features = compute_fn()
    np.save(cache_path, features)
    LOGGER.info("特征已缓存到：%s", cache_path)
    return features


# --------------------------------------------------------------------------- #
# 模型与评估工具
# --------------------------------------------------------------------------- #


def build_classifier(name: str, gamma: Optional[float] = None) -> Pipeline:
    if name == "logreg":
        if gamma is not None and gamma <= 0:
            raise ValueError("gamma must be positive when provided.")
        reg_strength = gamma if gamma is not None else 1.0
        clf = LogisticRegression(
            C=1.0 / reg_strength,
            max_iter=2000,
            class_weight="balanced",
            random_state=42,
        )
    else:
        clf = RidgeClassifier(class_weight="balanced")
    return Pipeline([
        ("scaler", StandardScaler(with_mean=True, with_std=True)),
        ("clf", clf),
    ])


def select_logreg_gamma(
    X: np.ndarray,
    y: np.ndarray,
    gammas: Sequence[float] = LOGREG_GAMMAS,
    cv_splits: int = 5,
) -> float:
    classes, counts = np.unique(y, return_counts=True)
    if len(classes) < 2:
        return float(gammas[-1])
    splits = min(cv_splits, int(counts.min()))
    if splits < 2:
        return float(gammas[-1])

    best_gamma = float(gammas[-1])
    best_score = -np.inf
    for gamma in gammas:
        skf = StratifiedKFold(n_splits=splits, shuffle=True, random_state=42)
        scores: List[float] = []
        for train_idx, val_idx in skf.split(X, y):
            pipeline = build_classifier("logreg", gamma=gamma)
            pipeline.fit(X[train_idx], y[train_idx])
            preds = pipeline.predict(X[val_idx])
            score = f1_score(y[val_idx], preds, average="macro")
            scores.append(score)
        mean_score = float(np.mean(scores)) if scores else -np.inf
        if mean_score > best_score or (np.isclose(mean_score, best_score) and gamma < best_gamma):
            best_score = mean_score
            best_gamma = float(gamma)
    return best_gamma



def normalize_scores(scores: np.ndarray) -> np.ndarray:
    if scores.ndim == 1:
        scores = scores[:, None]
    s = scores.squeeze()
    s_min, s_max = s.min(), s.max()
    if s_max - s_min < 1e-8:
        return np.full_like(s, fill_value=0.5, dtype=float)
    return (s - s_min) / (s_max - s_min)


def predict_proba(pipeline: Pipeline, X: np.ndarray) -> np.ndarray:
    model = pipeline.named_steps["clf"]
    if hasattr(model, "predict_proba"):
        return pipeline.predict_proba(X)[:, 1]
    scores = pipeline.decision_function(X)
    return normalize_scores(scores)


def quantile_threshold(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    target_fpr: float = 0.01,
) -> Dict:
    mask_neg = y_true == 0
    mask_pos = y_true == 1
    if mask_neg.sum() == 0 or mask_pos.sum() == 0:
        raise ValueError("需要包含正负样本才能计算 FPR/TPR。")

    neg_scores = y_prob[mask_neg]
    tau = float(np.quantile(neg_scores, 1 - target_fpr))
    y_pred = (y_prob >= tau).astype(int)
    fpr = float(((y_pred == 1) & mask_neg).sum() / mask_neg.sum())
    tpr = float(((y_pred == 1) & mask_pos).sum() / mask_pos.sum())

    mu_neg, std_neg = float(neg_scores.mean()), float(neg_scores.std(ddof=1) + 1e-8)
    mu_all, std_all = float(y_prob.mean()), float(y_prob.std(ddof=1) + 1e-8)
    z_neg = (tau - mu_neg) / std_neg
    z_all = (tau - mu_all) / std_all

    return {"tau": tau, "fpr": fpr, "tpr": tpr, "z_neg": float(z_neg), "z_all": float(z_all)}


def _evaluate_fixed_threshold(y_true: np.ndarray, y_prob: np.ndarray, tau: float) -> Dict:
    mask_neg = y_true == 0
    mask_pos = y_true == 1
    if mask_neg.sum() == 0 or mask_pos.sum() == 0:
        raise ValueError("需要包含正负样本才能计算 FPR/TPR。")
    preds = (y_prob >= tau).astype(int)
    fpr = float(((preds == 1) & mask_neg).sum() / mask_neg.sum())
    tpr = float(((preds == 1) & mask_pos).sum() / mask_pos.sum())
    mu, std = float(y_prob.mean()), float(y_prob.std(ddof=1) + 1e-8)
    return {"tpr": tpr, "fpr": fpr, "z_all": (tau - mu) / std}


def bootstrap_interval(
    scores: np.ndarray,
    tau: float,
    n_samples: int,
    seed: int,
) -> Tuple[float, float]:
    if n_samples <= 0 or scores.size == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_samples):
        sample = rng.choice(scores, size=scores.size, replace=True)
        draws.append(float((sample >= tau).mean()))
    lower = float(np.quantile(draws, 0.025))
    upper = float(np.quantile(draws, 0.975))
    return lower, upper


def log_metrics_to_wandb(metrics: Dict, prefix: str = "") -> None:
    """将指标记录到 W&B"""
    if not WANDB_AVAILABLE or not wandb.run:
        return

    # 添加前缀
    wandb_metrics = {}
    for key, value in metrics.items():
        wandb_key = f"{prefix}/{key}" if prefix else key
        wandb_metrics[wandb_key] = value

    wandb.log(wandb_metrics)


def log_layer_performance_chart(results: List[Dict], title: str) -> None:
    """记录各层性能图表到 W&B"""
    if not WANDB_AVAILABLE or not wandb.run or not results:
        return

    try:
        import matplotlib.pyplot as plt

        # 提取数据
        layers = [r["layer_index"] for r in results]
        macro_f1 = [r["macro_f1"] for r in results]
        aupr = [r["aupr"] for r in results]
        auroc = [r["auroc"] for r in results]

        # 创建图表
        plt.figure(figsize=(10, 6))
        plt.plot(layers, macro_f1, 'b-o', label='Macro F1', linewidth=2, markersize=6)
        plt.plot(layers, aupr, 'r-s', label='AUPR', linewidth=2, markersize=6)
        plt.plot(layers, auroc, 'g-^', label='AUROC', linewidth=2, markersize=6)

        plt.xlabel('Layer Index')
        plt.ylabel('Performance Score')
        plt.title(title)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        # 记录到 W&B
        wandb.log({"layer_performance": wandb.Image(plt)})
        plt.close()

    except ImportError:
        LOGGER.warning("matplotlib 不可用，跳过图表生成")
    except Exception as exc:
        LOGGER.warning(f"图表生成失败: {exc}")


def log_best_model_summary(summary: Dict) -> None:
    """记录最佳模型摘要到 W&B"""
    if not WANDB_AVAILABLE or not wandb.run:
        return

    best = summary.get("best", {})
    if best:
        # 创建最佳模型摘要表格
        # 注意：W&B表格要求数值列必须是数字类型，不能是字符串
        layer_idx = best.get("layer_index")
        # 将层索引转换为整数，如果为None则使用-1作为占位符
        layer_value = int(layer_idx) if layer_idx is not None else -1
        table_data = [
            ["最佳层", layer_value],
            ["阈值", float(best.get('threshold', 0))],
            ["TPR (ID)", float(best.get('tpr_id', 0))],
            ["TPR (OOD)", float(best.get('tpr_ood', 0))],
            ["Drift Score", float(best.get('drift_score', 0))],
            ["Macro F1", float(best.get('macro_f1', 0))],
            ["AUPR", float(best.get('aupr', 0))],
            ["AUROC", float(best.get('auroc', 0))],
        ]

        table = wandb.Table(
            columns=["指标", "值"],
            data=table_data
        )
        wandb.log({"best_model_summary": table})

        # 记录关键指标作为摘要
        wandb.run.summary["best_layer"] = best.get("layer_index")
        wandb.run.summary["best_macro_f1"] = best.get("macro_f1")
        wandb.run.summary["best_drift_score"] = best.get("drift_score")
        wandb.run.summary["best_threshold"] = best.get("threshold")
        wandb.run.summary["best_aupr"] = best.get("aupr")
        wandb.run.summary["best_auroc"] = best.get("auroc")


def evaluate_cv_layers(
    X_layers: np.ndarray,
    y: np.ndarray,
    clf_name: str,
    n_splits: int,
    target_fpr: float,
    lambda_penalty: float,
    bootstrap_samples: int,
    seed: int,
    progress: bool,
) -> Dict:
    classes, counts = np.unique(y, return_counts=True)
    if len(classes) < 2:
        raise ValueError("数据仅包含单一类别，无法进行训练/评估。")
    splits = max(2, min(n_splits, int(counts.min())))
    LOGGER.info("使用 %d 折交叉验证。", splits)

    results: List[Dict] = []
    best_result: Optional[Dict] = None
    layer_iter: Iterable[int] = range(X_layers.shape[1])
    if progress:
        layer_iter = tqdm(layer_iter, desc="Evaluating layers (CV)")

    for li in layer_iter:
        X = X_layers[:, li, :]
        preds = np.zeros_like(y, dtype=float)
        gamma = None
        if clf_name == "logreg":
            gamma = select_logreg_gamma(X, y)
            LOGGER.debug("Layer %d gamma selected: %s", li + 1, gamma)
        skf = StratifiedKFold(n_splits=splits, shuffle=True, random_state=42)
        for train_idx, val_idx in skf.split(X, y):
            pipeline = build_classifier(clf_name, gamma=gamma)
            pipeline.fit(X[train_idx], y[train_idx])
            preds[val_idx] = predict_proba(pipeline, X[val_idx])

        id_stats = quantile_threshold(y, preds, target_fpr=target_fpr)
        macro_f1 = float(f1_score(y, preds >= id_stats["tau"], average="macro"))
        aupr = float(average_precision_score(y, preds))
        auroc = float(roc_auc_score(y, preds))

        # CV 仅有 ID 数据，视作 OOD 与 ID 一致
        drift_score = id_stats["tpr"] - lambda_penalty * 0.0

        metrics = {
            "layer_index": int(li + 1),
            "threshold": id_stats["tau"],
            "tpr_id": id_stats["tpr"],
            "fpr_id": id_stats["fpr"],
            "z_id": id_stats["z_all"],
            "tpr_ood": id_stats["tpr"],
            "fpr_ood": id_stats["fpr"],
            "z_ood": id_stats["z_all"],
            "macro_f1": macro_f1,
            "aupr": aupr,
            "auroc": auroc,
            "drift_score": drift_score,
            "reg_gamma": float(gamma) if gamma is not None else None,
        }

        if bootstrap_samples > 0:
            rng_seed = seed + li
            pos_scores = preds[y == 1]
            neg_scores = preds[y == 0]
            if pos_scores.size > 0:
                ci = bootstrap_interval(pos_scores, id_stats["tau"], bootstrap_samples, rng_seed)
                metrics["tpr_id_ci"] = [float(ci[0]), float(ci[1])]
            if neg_scores.size > 0:
                ci = bootstrap_interval(neg_scores, id_stats["tau"], bootstrap_samples, rng_seed + 1)
                metrics["fpr_id_ci"] = [float(ci[0]), float(ci[1])]
            metrics["tpr_ood_ci"] = metrics.get("tpr_id_ci")
            metrics["fpr_ood_ci"] = metrics.get("fpr_id_ci")

        log_metrics_to_wandb(metrics, "cv_layers")
        results.append(metrics)

        if best_result is None or metrics["drift_score"] > best_result["drift_score"]:
            best_result = metrics

    assert best_result is not None
    return {
        "mode": "cv",
        "num_samples": int(len(y)),
        "num_layers": int(X_layers.shape[1]),
        "hidden_size": int(X_layers.shape[2]),
        "clf": clf_name,
        "cv_splits": splits,
        "target_fpr": target_fpr,
        "lambda_penalty": lambda_penalty,
        "bootstrap_samples": bootstrap_samples,
        "best": best_result,
        "all_layers": results,
    }


def evaluate_holdout_layers(
    X_tr: np.ndarray,
    y_tr: np.ndarray,
    X_va: np.ndarray,
    y_va: np.ndarray,
    X_te: np.ndarray,
    y_te: np.ndarray,
    clf_name: str,
    target_fpr: float,
    lambda_penalty: float,
    bootstrap_samples: int,
    seed: int,
    progress: bool,
) -> Dict:
    results: List[Dict] = []
    best_result: Optional[Dict] = None
    layer_iter: Iterable[int] = range(X_tr.shape[1])
    if progress:
        layer_iter = tqdm(layer_iter, desc="Evaluating layers (holdout)")

    for li in layer_iter:
        gamma = None
        if clf_name == "logreg":
            gamma = select_logreg_gamma(X_tr[:, li, :], y_tr)
            LOGGER.debug("Holdout layer %d gamma selected: %s", li + 1, gamma)
        pipeline = build_classifier(clf_name, gamma=gamma)
        pipeline.fit(X_tr[:, li, :], y_tr)

        train_prob = predict_proba(pipeline, X_tr[:, li, :])
        val_prob = predict_proba(pipeline, X_va[:, li, :])
        id_stats = quantile_threshold(y_va, val_prob, target_fpr=target_fpr)
        te_prob = predict_proba(pipeline, X_te[:, li, :])
        ood_stats = _evaluate_fixed_threshold(y_te, te_prob, tau=id_stats["tau"])

        te_pred = (te_prob >= id_stats["tau"]).astype(int)
        macro_f1 = float(f1_score(y_te, te_pred, average="macro"))
        aupr = float(average_precision_score(y_te, te_prob))
        auroc = float(roc_auc_score(y_te, te_prob))
        accuracy = float(accuracy_score(y_te, te_pred))

        drift_score = min(id_stats["tpr"], ood_stats["tpr"]) - lambda_penalty * abs(
            id_stats["z_all"] - ood_stats["z_all"]
        )

        metrics = {
            "layer_index": int(li + 1),
            "threshold": float(id_stats["tau"]),
            "tpr_id": float(id_stats["tpr"]),
            "fpr_id": float(id_stats["fpr"]),
            "z_id": float(id_stats["z_all"]),
            "tpr_ood": float(ood_stats["tpr"]),
            "fpr_ood": float(ood_stats["fpr"]),
            "z_ood": float(ood_stats["z_all"]),
            "macro_f1": macro_f1,
            "aupr": aupr,
            "auroc": auroc,
            "accuracy": accuracy,
            "drift_score": float(drift_score),
            "train_score_mean": float(train_prob.mean()),
            "train_score_std": float(train_prob.std()),
            "reg_gamma": float(gamma) if gamma is not None else None,
        }

        hist_counts, hist_edges = np.histogram(train_prob, bins=50, range=(0.0, 1.0), density=False)
        metrics["train_score_hist"] = hist_counts.astype(int).tolist()
        metrics["train_score_bins"] = hist_edges.tolist()

        if bootstrap_samples > 0:
            rng_seed = seed + li * 10
            pos_val = val_prob[y_va == 1]
            neg_val = val_prob[y_va == 0]
            pos_te = te_prob[y_te == 1]
            neg_te = te_prob[y_te == 0]
            if pos_val.size > 0:
                ci = bootstrap_interval(pos_val, id_stats["tau"], bootstrap_samples, rng_seed)
                metrics["tpr_id_ci"] = [float(ci[0]), float(ci[1])]
            if neg_val.size > 0:
                ci = bootstrap_interval(neg_val, id_stats["tau"], bootstrap_samples, rng_seed + 1)
                metrics["fpr_id_ci"] = [float(ci[0]), float(ci[1])]
            if pos_te.size > 0:
                ci = bootstrap_interval(pos_te, id_stats["tau"], bootstrap_samples, rng_seed + 2)
                metrics["tpr_ood_ci"] = [float(ci[0]), float(ci[1])]
            if neg_te.size > 0:
                ci = bootstrap_interval(neg_te, id_stats["tau"], bootstrap_samples, rng_seed + 3)
                metrics["fpr_ood_ci"] = [float(ci[0]), float(ci[1])]

        log_metrics_to_wandb(metrics, "holdout_layers")
        results.append(metrics)

        if best_result is None or metrics["drift_score"] > best_result["drift_score"]:
            best_result = metrics

    assert best_result is not None
    return {
        "mode": "holdout",
        "num_layers": int(X_tr.shape[1]),
        "hidden_size": int(X_tr.shape[2]),
        "clf": clf_name,
        "target_fpr": target_fpr,
        "lambda_penalty": lambda_penalty,
        "bootstrap_samples": bootstrap_samples,
        "best": best_result,
        "all_layers": results,
    }


def stratified_holdout_indices(
    y: np.ndarray,
    val_ratio: float,
    test_ratio: float,
    seed: int,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    idx = np.arange(len(y))
    if len(np.unique(y)) < 2:
        raise ValueError("样本中仅有单一类别，无法划分 holdout。")
    if val_ratio + test_ratio >= 0.95:
        raise ValueError("val_ratio + test_ratio 过大，建议调小。")
    sss1 = StratifiedShuffleSplit(n_splits=1, test_size=test_ratio, random_state=seed)
    train_val_idx, test_idx = next(sss1.split(idx, y))
    val_size_rel = val_ratio / (1 - test_ratio)
    sss2 = StratifiedShuffleSplit(n_splits=1, test_size=val_size_rel, random_state=seed)
    train_idx_rel, val_idx_rel = next(sss2.split(train_val_idx, y[train_val_idx]))
    train_idx = train_val_idx[train_idx_rel]
    val_idx = train_val_idx[val_idx_rel]
    return train_idx, val_idx, test_idx


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #


def ensure_parent_dir(path: Optional[str]) -> None:
    if not path:
        return
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)


def save_summary(summary: Dict, path: Optional[str]) -> None:
    if not path:
        return
    ensure_parent_dir(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    LOGGER.info("结果已保存至 %s", path)


def make_cache_key(paths: Sequence[str], suffix: str) -> str:
    import hashlib

    joined = "\n".join(paths).encode("utf-8")
    digest = hashlib.md5(joined).hexdigest()
    return f"{digest}_{suffix}"


def run_experiment(cfg: TrainConfig) -> Dict:
    # 初始化 W&B
    run_id = init_wandb(cfg)

    extractor = build_extractor(cfg.model_dir, cfg.gpu)

    if cfg.split_mode == "dir":
        datasets = {}
        for name, directory in (("train", cfg.train_dir), ("val", cfg.val_dir), ("test", cfg.test_dir)):
            assert directory is not None
            texts, labels, paths = load_md_reports(directory, cfg.limit)
            if not texts:
                raise RuntimeError(f"{name} 集为空：{directory}")
            # 缓存key包含所有影响特征提取的参数
            cache_suffix = f"{name}_layer{cfg.until_layer or 'all'}_mt{cfg.max_tokens}_s{cfg.stride}"
            cache_key = make_cache_key(paths, cache_suffix)
            features = maybe_cache_features(
                cfg.cache_dir,
                cache_key,
                lambda texts=texts: texts_to_features(
                    texts=texts,
                    extractor=extractor,
                    max_tokens=cfg.max_tokens,
                    stride=cfg.stride,
                    until_layer=cfg.until_layer,
                    progress=cfg.progress,
                ),
            )
            datasets[name] = (features, np.array(labels, dtype=int))

        summary = evaluate_holdout_layers(
            X_tr=datasets["train"][0],
            y_tr=datasets["train"][1],
            X_va=datasets["val"][0],
            y_va=datasets["val"][1],
            X_te=datasets["test"][0],
            y_te=datasets["test"][1],
            clf_name=cfg.clf,
            target_fpr=cfg.target_fpr,
            lambda_penalty=cfg.lambda_penalty,
            bootstrap_samples=cfg.bootstrap_samples,
            seed=cfg.seed,
            progress=cfg.progress,
        )
        summary.update({
            "mode": "holdout-dir",
            "until_layer": int(cfg.until_layer) if cfg.until_layer is not None else None,
            "target_fpr": cfg.target_fpr,
            "lambda_penalty": cfg.lambda_penalty,
            "bootstrap_samples": cfg.bootstrap_samples,
        })

        # 记录图表和摘要
        if "all_layers" in summary:
            log_layer_performance_chart(
                summary["all_layers"],
                f"Holdout - {cfg.clf.upper()} - Dir Mode"
            )
        log_best_model_summary(summary)
    else:
        texts, labels, paths = load_md_reports(cfg.md_dir, cfg.limit)  # type: ignore[arg-type]
        if not texts:
            raise RuntimeError("未读取到有效样本，请检查数据目录。")
        # 缓存key包含所有影响特征提取的参数，确保参数变化时不会使用错误的缓存
        cache_suffix = f"full_layer{cfg.until_layer or 'all'}_mt{cfg.max_tokens}_s{cfg.stride}"
        cache_key = make_cache_key(paths, cache_suffix)
        X_layers = maybe_cache_features(
            cfg.cache_dir,
            cache_key,
            lambda texts=texts: texts_to_features(
                texts=texts,
                extractor=extractor,
                max_tokens=cfg.max_tokens,
                stride=cfg.stride,
                until_layer=cfg.until_layer,
                progress=cfg.progress,
            ),
        )
        y = np.array(labels, dtype=int)
        if cfg.split_mode == "cv":
            summary = evaluate_cv_layers(
                X_layers=X_layers,
                y=y,
                clf_name=cfg.clf,
                n_splits=cfg.n_splits,
                target_fpr=cfg.target_fpr,
                lambda_penalty=cfg.lambda_penalty,
                bootstrap_samples=cfg.bootstrap_samples,
                seed=cfg.seed,
                progress=cfg.progress,
            )

            # 记录图表和摘要
            if "all_layers" in summary:
                log_layer_performance_chart(
                    summary["all_layers"],
                    f"CV - {cfg.clf.upper()} - {cfg.n_splits} Folds"
                )
            log_best_model_summary(summary)
        else:
            train_idx, val_idx, test_idx = stratified_holdout_indices(
                y=y,
                val_ratio=cfg.val_ratio,
                test_ratio=cfg.test_ratio,
                seed=cfg.seed,
            )
            summary = evaluate_holdout_layers(
                X_tr=X_layers[train_idx],
                y_tr=y[train_idx],
                X_va=X_layers[val_idx],
                y_va=y[val_idx],
                X_te=X_layers[test_idx],
                y_te=y[test_idx],
                clf_name=cfg.clf,
                target_fpr=cfg.target_fpr,
                lambda_penalty=cfg.lambda_penalty,
                bootstrap_samples=cfg.bootstrap_samples,
                seed=cfg.seed,
                progress=cfg.progress,
            )
            summary.update({
                "mode": "holdout",
                "num_samples": int(len(y)),
                "val_ratio": cfg.val_ratio,
                "test_ratio": cfg.test_ratio,
                "target_fpr": cfg.target_fpr,
                "lambda_penalty": cfg.lambda_penalty,
                "bootstrap_samples": cfg.bootstrap_samples,
            })

            # 记录图表和摘要
            if "all_layers" in summary:
                log_layer_performance_chart(
                    summary["all_layers"],
                    f"Holdout - {cfg.clf.upper()} - {cfg.val_ratio}/{cfg.test_ratio}"
                )
            log_best_model_summary(summary)

    summary["config"] = {k: v for k, v in asdict(cfg).items() if k not in {"config_path"}}
    if cfg.save_raw:
        summary["save_raw"] = True
    if cfg.run_tag:
        summary["run_tag"] = cfg.run_tag

    # 完成实验，记录最终结果到 W&B
    if WANDB_AVAILABLE and wandb.run:
        wandb.log({
            "experiment_completed": True,
            "final_best_f1": summary.get("best", {}).get("macro_f1", 0),
            "final_best_layer": summary.get("best", {}).get("layer_index", 0),
        })
        LOGGER.info("实验结果已记录到 W&B")
        wandb.finish()

    return summary


# --------------------------------------------------------------------------- #


def aggregate_seed_summaries(cfg: TrainConfig, summaries: List[Dict]) -> Dict:
    seeds = [s["seed"] for s in summaries]
    best_keys = set()
    for summary in summaries:
        best = summary.get("best", {})
        for key, value in best.items():
            if isinstance(value, (int, float)):
                best_keys.add(key)
    best_mean: Dict[str, float] = {}
    best_std: Dict[str, float] = {}
    for key in sorted(best_keys):
        values = [
            float(summary["best"][key])
            for summary in summaries
            if isinstance(summary.get("best", {}).get(key), (int, float))
        ]
        if values:
            best_mean[key] = float(statistics.mean(values))
            best_std[key] = float(statistics.stdev(values)) if len(values) > 1 else 0.0
    aggregated = {
        "mode": summaries[0].get("mode"),
        "seeds": seeds,
        "per_seed": summaries,
        "best_mean": best_mean,
        "best_std": best_std,
        "config": {
            k: v
            for k, v in asdict(cfg).items()
            if k not in {"config_path", "seed"}
        },
    }
    return aggregated


def main() -> None:
    setup_logging()
    cfg = parse_config()
    LOGGER.info("实验配置：%s", cfg)
    if cfg.seeds:
        per_seed: List[Dict] = []
        for seed in cfg.seeds:
            seed_cfg = replace(cfg, seed=seed, seeds=None, out=None if cfg.out else None)
            LOGGER.info("开始运行种子 %d", seed)
            seed_summary = run_experiment(seed_cfg)
            seed_summary["seed"] = seed
            per_seed.append(seed_summary)
        aggregated = aggregate_seed_summaries(cfg, per_seed)
        print(json.dumps(aggregated, ensure_ascii=False, indent=2))
        save_summary(aggregated, cfg.out)
    else:
        summary = run_experiment(cfg)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        save_summary(summary, cfg.out)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        LOGGER.exception("运行失败：%s", exc)
        raise
