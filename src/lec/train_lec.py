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
from dataclasses import dataclass, field, asdict
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("TRANSFORMERS_NO_FLAX", "1")

import numpy as np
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
    limit: Optional[int] = None
    max_tokens: int = 1024
    stride: int = 256
    clf: str = "logreg"  # logreg / ridge
    n_splits: int = 10
    th_step: float = 0.01
    until_layer: Optional[int] = None  # 前向至第几层（1-based）
    out: Optional[str] = None
    gpu: int = 0
    progress: bool = False
    save_raw: bool = False
    run_tag: str = ""
    cache_dir: Optional[str] = None  # 若指定，将特征缓存至该目录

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
    parser.add_argument("--limit", type=int, default=defaults.get("limit"))
    parser.add_argument("--max_tokens", type=int, default=defaults.get("max_tokens", 1024))
    parser.add_argument("--stride", type=int, default=defaults.get("stride", 256))
    parser.add_argument("--clf", choices=["logreg", "ridge"], default=defaults.get("clf", "logreg"))
    parser.add_argument("--n_splits", type=int, default=defaults.get("n_splits", 10))
    parser.add_argument("--th_step", type=float, default=defaults.get("th_step", 0.01))
    parser.add_argument("--until_layer", type=int, default=defaults.get("until_layer"))
    parser.add_argument("--out", type=str, default=defaults.get("out"))
    parser.add_argument("--gpu", type=int, default=defaults.get("gpu", 0))
    parser.add_argument("--progress", action="store_true", default=defaults.get("progress", False))
    parser.add_argument("--save_raw", action="store_true", default=defaults.get("save_raw", False))
    parser.add_argument("--run_tag", type=str, default=defaults.get("run_tag", ""))
    parser.add_argument("--cache_dir", type=str, default=defaults.get("cache_dir"))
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
    merged["config_path"] = base_args.config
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


def build_extractor(model_dir: str, gpu: int) -> LayerwiseFeatureExtractor:
    if torch.cuda.is_available():
        device = f"cuda:{gpu}"
    elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"
    LOGGER.info("使用设备 %s 进行特征提取。", device)
    return LayerwiseFeatureExtractor(model_dir=model_dir, device=device)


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
        feats.append(tensor.numpy())
    return np.stack(feats, axis=0)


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


def build_classifier(name: str) -> Pipeline:
    if name == "logreg":
        clf = LogisticRegression(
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


def scan_threshold(y_true: np.ndarray, y_prob: np.ndarray, step: float = 0.01) -> Tuple[float, float, float]:
    best_f1 = -1.0
    best_th = 0.5
    thresholds = np.linspace(0.0, 1.0, int(1 / step) + 1)
    for th in thresholds:
        y_pred = (y_prob >= th).astype(int)
        f1 = f1_score(y_true, y_pred, average="macro")
        if f1 > best_f1:
            best_f1 = float(f1)
            best_th = float(th)
    aupr = float(average_precision_score(y_true, y_prob))
    return best_th, best_f1, aupr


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
        table_data = [
            ["最佳层", best.get("layer_index", "N/A")],
            ["最佳阈值", f"{best.get('best_threshold', 0):.3f}"],
            ["Macro F1", f"{best.get('macro_f1', 0):.4f}"],
            ["AUPR", f"{best.get('aupr', 0):.4f}"],
            ["AUROC", f"{best.get('auroc', 0):.4f}"],
        ]

        table = wandb.Table(
            columns=["指标", "值"],
            data=table_data
        )
        wandb.log({"best_model_summary": table})

        # 记录关键指标作为摘要
        wandb.run.summary["best_layer"] = best.get("layer_index")
        wandb.run.summary["best_macro_f1"] = best.get("macro_f1")
        wandb.run.summary["best_aupr"] = best.get("aupr")
        wandb.run.summary["best_auroc"] = best.get("auroc")


def evaluate_cv_layers(
    X_layers: np.ndarray,
    y: np.ndarray,
    clf_name: str,
    n_splits: int,
    th_step: float,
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
        skf = StratifiedKFold(n_splits=splits, shuffle=True, random_state=42)
        for train_idx, val_idx in skf.split(X, y):
            pipeline = build_classifier(clf_name)
            pipeline.fit(X[train_idx], y[train_idx])
            preds[val_idx] = predict_proba(pipeline, X[val_idx])
        best_th, best_f1, aupr = scan_threshold(y, preds, step=th_step)
        auroc = float(roc_auc_score(y, preds))
        metrics = {
            "layer_index": int(li + 1),
            "best_threshold": best_th,
            "macro_f1": best_f1,
            "aupr": aupr,
            "auroc": auroc,
        }

        # 记录到 W&B
        log_metrics_to_wandb(metrics, "cv_layers")

        results.append(metrics)
        if best_result is None or metrics["macro_f1"] > best_result["macro_f1"]:
            best_result = metrics

    assert best_result is not None
    return {
        "mode": "cv",
        "num_samples": int(len(y)),
        "num_layers": int(X_layers.shape[1]),
        "hidden_size": int(X_layers.shape[2]),
        "clf": clf_name,
        "cv_splits": splits,
        "threshold_step": th_step,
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
    th_step: float,
    progress: bool,
) -> Dict:
    results: List[Dict] = []
    best_result: Optional[Dict] = None
    layer_iter: Iterable[int] = range(X_tr.shape[1])
    if progress:
        layer_iter = tqdm(layer_iter, desc="Evaluating layers (holdout)")

    for li in layer_iter:
        pipeline = build_classifier(clf_name)
        pipeline.fit(X_tr[:, li, :], y_tr)
        val_prob = predict_proba(pipeline, X_va[:, li, :])
        best_th, _, _ = scan_threshold(y_va, val_prob, step=th_step)
        te_prob = predict_proba(pipeline, X_te[:, li, :])
        te_pred = (te_prob >= best_th).astype(int)
        metrics = {
            "layer_index": int(li + 1),
            "best_threshold": float(best_th),
            "macro_f1": float(f1_score(y_te, te_pred, average="macro")),
            "aupr": float(average_precision_score(y_te, te_prob)),
            "auroc": float(roc_auc_score(y_te, te_prob)),
            "accuracy": float(accuracy_score(y_te, te_pred)),
        }

        # 记录到 W&B
        log_metrics_to_wandb(metrics, "holdout_layers")

        results.append(metrics)
        if best_result is None or metrics["macro_f1"] > best_result["macro_f1"]:
            best_result = metrics

    assert best_result is not None
    return {
        "mode": "holdout",
        "num_layers": int(X_tr.shape[1]),
        "hidden_size": int(X_tr.shape[2]),
        "clf": clf_name,
        "threshold_step": th_step,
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
            cache_key = make_cache_key(paths, f"{name}_layer{cfg.until_layer or 'all'}")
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
            th_step=cfg.th_step,
            progress=cfg.progress,
        )
        summary.update({
            "mode": "holdout-dir",
            "until_layer": int(cfg.until_layer) if cfg.until_layer is not None else None,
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
        cache_key = make_cache_key(paths, f"full_layer{cfg.until_layer or 'all'}")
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
                th_step=cfg.th_step,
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
                th_step=cfg.th_step,
                progress=cfg.progress,
            )
            summary.update({
                "mode": "holdout",
                "num_samples": int(len(y)),
                "val_ratio": cfg.val_ratio,
                "test_ratio": cfg.test_ratio,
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


def main() -> None:
    setup_logging()
    cfg = parse_config()
    LOGGER.info("实验配置：%s", cfg)
    summary = run_experiment(cfg)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    save_summary(summary, cfg.out)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        LOGGER.exception("运行失败：%s", exc)
        raise
