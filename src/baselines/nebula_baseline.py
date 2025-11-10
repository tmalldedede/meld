"""Run Nebula BPE inference on the MELD CAPE JSON corpus."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    roc_auc_score,
    roc_curve,
)

# W&B integration (optional)
try:
    import wandb
    WANDB_AVAILABLE = True
except ImportError:
    WANDB_AVAILABLE = False
    wandb = None

# --------------------------------------------------------------------------- #
# 依赖检查与路径配置
# --------------------------------------------------------------------------- #

ROOT_DIR = Path(__file__).resolve().parents[2]
NEBULA_REPO = ROOT_DIR / "third_party" / "nebula"
if not NEBULA_REPO.exists():
    raise RuntimeError(
        f"未找到 {NEBULA_REPO}。请先克隆 upstream 仓库："
        " git clone https://github.com/dtrizna/nebula third_party/nebula"
    )

if str(NEBULA_REPO) not in sys.path:
    sys.path.insert(0, str(NEBULA_REPO))

try:
    import orjson
except ImportError:  # pragma: no cover
    orjson = None

from nebula import Nebula

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")


def load_report(path: Path) -> dict:
    """Load a CAPE JSON report from disk."""
    data = path.read_bytes()
    if orjson is not None:
        return orjson.loads(data)
    return json.loads(data)


<<<<<<< HEAD
@dataclass
class TrainConfig:
    mal_dir: str
    benign_dir: str
    split_mode: str = "holdout"  # holdout / cv
    val_ratio: float = 0.1
    test_ratio: float = 0.2
    seed: int = 42
    seeds: Optional[List[int]] = None
    limit_per_class: Optional[int] = None
    n_splits: int = 5
    target_fpr: float = 0.01
    tokenizer: str = "bpe"
    seq_len: int = 512
    cache_scores: bool = True
    progress: bool = False
    out: Optional[str] = None
    save_raw: bool = False

    # W&B 配置
    use_wandb: bool = False  # 是否启用 W&B 记录
    wandb_project: str = "lec-experiments"  # W&B 项目名
    wandb_entity: Optional[str] = None  # W&B 实体名（可选）
    wandb_api_key: Optional[str] = None  # W&B API 密钥
    run_tag: str = ""  # 运行标签

    config_path: Optional[str] = field(default=None, repr=False, compare=False)

    def validate(self) -> None:
        if self.split_mode not in {"holdout", "cv"}:
            raise ValueError("split_mode 必须是 holdout 或 cv")
        for key, name in [(self.mal_dir, "mal_dir"), (self.benign_dir, "benign_dir")]:
            if not key:
                raise ValueError(f"{name} 必须指定 JSON 目录")
            path = Path(key)
            if not path.exists() or not path.is_dir():
                raise FileNotFoundError(f"{name} 目录不存在：{path}")
        if self.split_mode == "holdout":
            if not (0 < self.val_ratio < 1) or not (0 < self.test_ratio < 1):
                raise ValueError("val_ratio/test_ratio 必须在 (0,1) 内")
            if self.val_ratio + self.test_ratio >= 0.95:
                raise ValueError("val_ratio + test_ratio 过大")
        if self.limit_per_class is not None and self.limit_per_class < 1:
            raise ValueError("limit_per_class 至少为 1")
        if not (0 < self.target_fpr < 1):
            raise ValueError("target_fpr 必须在 (0,1) 之间")
        if self.seeds:
            cleaned = sorted(dict.fromkeys(int(s) for s in self.seeds))
            if not cleaned:
                raise ValueError("seeds 不能为空")
            self.seeds = cleaned
=======
def collect_files(data_root: Path, limit_per_class: int | None = None) -> list[tuple[Path, int]]:
    """Collect JSON paths and labels under the CAPE folders."""
    candidates: list[tuple[Path, int]] = []
    for subdir, label in (("cape_report_malware", 1), ("cape_reports_benign", 0)):
        folder = data_root / subdir
        if not folder.exists():
            logging.warning("Missing folder %s", folder)
            continue
        paths = sorted(folder.glob("*.json"))
        if limit_per_class:
            paths = paths[:limit_per_class]
        candidates.extend((p, label) for p in paths)
    return candidates
>>>>>>> 62c986e (更新 src 目录：优化 nebula baseline 和 LEC 训练)


def tpr_at_fpr(y_true: Iterable[int], scores: Iterable[float], target_fpr: float) -> float:
    fpr, tpr, _ = roc_curve(y_true, scores)
    indices = np.where(fpr <= target_fpr)[0]
    if len(indices) == 0:
        return 0.0
    return float(tpr[indices[-1]])


<<<<<<< HEAD
def build_parser(defaults: Dict) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, default=None, help="JSON 配置文件路径")
    parser.add_argument("--mal_dir", type=str, default=defaults.get("mal_dir"))
    parser.add_argument("--benign_dir", type=str, default=defaults.get("benign_dir"))
    parser.add_argument("--split_mode", choices=["holdout", "cv"], default=defaults.get("split_mode", "holdout"))
    parser.add_argument("--val_ratio", type=float, default=defaults.get("val_ratio", 0.1))
    parser.add_argument("--test_ratio", type=float, default=defaults.get("test_ratio", 0.2))
    parser.add_argument("--seed", type=int, default=defaults.get("seed", 42))
    parser.add_argument("--seeds", type=str, default=None, help="逗号分隔的随机种子，例如 40,41,42")
    parser.add_argument("--limit_per_class", type=int, default=defaults.get("limit_per_class"))
    parser.add_argument("--n_splits", type=int, default=defaults.get("n_splits", 5))
    parser.add_argument("--target_fpr", type=float, default=defaults.get("target_fpr", 0.01))
    parser.add_argument("--tokenizer", choices=["bpe", "whitespace"], default=defaults.get("tokenizer", "bpe"))
    parser.add_argument("--seq_len", type=int, default=defaults.get("seq_len", 512))
    parser.add_argument("--cache_scores", action="store_true", default=defaults.get("cache_scores", True))
    parser.add_argument("--no-cache_scores", action="store_false", dest="cache_scores")
    parser.add_argument("--progress", action="store_true", default=defaults.get("progress", False))
    parser.add_argument("--out", type=str, default=defaults.get("out"))
    parser.add_argument("--save_raw", action="store_true", default=defaults.get("save_raw", False))
    parser.add_argument("--use_wandb", action="store_true", default=defaults.get("use_wandb", False))
    parser.add_argument("--wandb_project", type=str, default=defaults.get("wandb_project", "lec-experiments"))
    parser.add_argument("--wandb_entity", type=str, default=defaults.get("wandb_entity"))
    parser.add_argument("--wandb_api_key", type=str, default=defaults.get("wandb_api_key"))
    parser.add_argument("--run_tag", type=str, default=defaults.get("run_tag", ""))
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
    seeds_value = merged.pop("seeds", None)
    if seeds_value:
        if isinstance(seeds_value, str):
            parsed = [s.strip() for s in seeds_value.split(",")]
            seed_list = [int(s) for s in parsed if s]
        elif isinstance(seeds_value, list):
            seed_list = [int(s) for s in seeds_value]
        else:
            raise ValueError("--seeds 参数解析失败")
        merged["seeds"] = seed_list
        merged.setdefault("seed", seed_list[0])
    config = TrainConfig(**merged)
    config.validate()
    return config


# --------------------------------------------------------------------------- #
# 数据加载与 Nebula 推理
# --------------------------------------------------------------------------- #

_SCORE_CACHE: Dict[Tuple[str, str, Optional[int], str, int], Tuple[np.ndarray, np.ndarray, List[str]]] = {}


def list_json_files(directory: str) -> List[Path]:
    paths = sorted(Path(directory).glob("*.json"))
    return [p for p in paths if p.is_file()]


def select_subset(paths: List[Path], limit: Optional[int]) -> List[Path]:
    if limit is None or limit >= len(paths):
        return paths
    return paths[:limit]


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        return json.load(f)


def compute_nebula_scores(
    mal_dir: str,
    benign_dir: str,
    *,
    limit_per_class: Optional[int],
    tokenizer: str,
    seq_len: int,
    progress: bool = False,
    use_cache: bool = True,
) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    cache_key = (mal_dir, benign_dir, limit_per_class, tokenizer, seq_len)
    if use_cache and cache_key in _SCORE_CACHE:
        return _SCORE_CACHE[cache_key]

    nebula_model = Nebula(
        vocab_size=50000,
        seq_len=seq_len,
        tokenizer=tokenizer,
    )
    nebula_model.model.eval()

    mal_paths = select_subset(list_json_files(mal_dir), limit_per_class)
    ben_paths = select_subset(list_json_files(benign_dir), limit_per_class)
    all_paths = [(path, 1) for path in mal_paths] + [(path, 0) for path in ben_paths]

    scores: List[float] = []
    labels: List[int] = []
    ids: List[str] = []

    iterator = all_paths
    if progress:
        iterator = tqdm(iterator, desc="Nebula Inference", total=len(all_paths))

    for path, label in iterator:
        try:
            report = load_json(path)
            features = nebula_model.preprocess(report)
            prob = float(nebula_model.predict_proba(features))
        except Exception as exc:  # pragma: no cover - 推理失败时记录
            LOGGER.warning("处理失败 %s: %s", path.name, exc)
            continue
        scores.append(prob)
        labels.append(label)
        ids.append(path.stem)

    if not scores:
        raise RuntimeError("未成功生成任何 Nebula 评分，请检查 JSON 格式或依赖。")

    scores_arr = np.array(scores, dtype=float)
    labels_arr = np.array(labels, dtype=int)
    if cache_key[2] is not None:
        LOGGER.info(
            "已加载每类 %d / %d 个样本，最终 %d 个样本进入评估。",
            limit_per_class,
            max(len(mal_paths), len(ben_paths)),
            len(scores_arr),
        )

    if use_cache:
        _SCORE_CACHE[cache_key] = (scores_arr, labels_arr, ids)
    return scores_arr, labels_arr, ids


# --------------------------------------------------------------------------- #
# 阈值与评估工具
# --------------------------------------------------------------------------- #


def quantile_threshold(y_true: np.ndarray, y_score: np.ndarray, target_fpr: float) -> Dict[str, float]:
    mask_neg = y_true == 0
    mask_pos = y_true == 1
    if mask_neg.sum() == 0 or mask_pos.sum() == 0:
        raise ValueError("正负样本数量不足，无法计算阈值。")
    neg_scores = y_score[mask_neg]
    tau = float(np.quantile(neg_scores, 1 - target_fpr))
    preds = (y_score >= tau).astype(int)
    fpr = float(((preds == 1) & mask_neg).sum() / mask_neg.sum())
    tpr = float(((preds == 1) & mask_pos).sum() / mask_pos.sum())

    def _safe_stats(arr: np.ndarray) -> Tuple[float, float]:
        if arr.size == 0:
            return 0.0, 1.0
        std = float(arr.std(ddof=1)) if arr.size > 1 else 0.0
        if std == 0:
            std = 1.0
        return float(arr.mean()), std

    mu_neg, std_neg = _safe_stats(neg_scores)
    mu_all, std_all = _safe_stats(y_score)
    z_neg = (tau - mu_neg) / std_neg
    z_all = (tau - mu_all) / std_all

    return {"tau": tau, "fpr": fpr, "tpr": tpr, "z_neg": float(z_neg), "z_all": float(z_all)}


def evaluate_at_threshold(y_true: np.ndarray, y_score: np.ndarray, tau: float) -> Dict[str, float]:
    preds = (y_score >= tau).astype(int)
    macro_f1 = float(f1_score(y_true, preds, average="macro"))
    auroc = float(roc_auc_score(y_true, y_score))
    aupr = float(average_precision_score(y_true, y_score))
    accuracy = float(accuracy_score(y_true, preds))
    mask_neg = y_true == 0
    mask_pos = y_true == 1
    fpr = float(((preds == 1) & mask_neg).sum() / max(mask_neg.sum(), 1))
    tpr = float(((preds == 1) & mask_pos).sum() / max(mask_pos.sum(), 1))
    return {
        "macro_f1": macro_f1,
        "auroc": auroc,
        "aupr": aupr,
        "accuracy": accuracy,
        "fpr": fpr,
        "tpr": tpr,
    }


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
# 评估流程
# --------------------------------------------------------------------------- #


def evaluate_holdout(scores: np.ndarray, labels: np.ndarray, cfg: TrainConfig) -> Dict:
    train_idx, val_idx, test_idx = stratified_holdout_indices(labels, cfg.val_ratio, cfg.test_ratio, cfg.seed)
    tau_info = quantile_threshold(labels[val_idx], scores[val_idx], cfg.target_fpr)
    val_metrics = evaluate_at_threshold(labels[val_idx], scores[val_idx], tau_info["tau"])
    test_metrics = evaluate_at_threshold(labels[test_idx], scores[test_idx], tau_info["tau"])

    summary = {
        "mode": "holdout",
        "target_fpr": cfg.target_fpr,
        "val_ratio": cfg.val_ratio,
        "test_ratio": cfg.test_ratio,
        "best": {
            "threshold": tau_info["tau"],
            "tpr_id": tau_info["tpr"],
            "fpr_id": tau_info["fpr"],
            "z_id": tau_info["z_all"],
            "macro_f1": test_metrics["macro_f1"],
            "auroc": test_metrics["auroc"],
            "aupr": test_metrics["aupr"],
            "accuracy": test_metrics["accuracy"],
            "tpr_ood": test_metrics["tpr"],
            "fpr_ood": test_metrics["fpr"],
        },
        "val_metrics": val_metrics,
        "test_metrics": test_metrics,
        "indices": {
            "train": train_idx.tolist(),
            "val": val_idx.tolist(),
            "test": test_idx.tolist(),
        },
    }
    return summary


def evaluate_cv(scores: np.ndarray, labels: np.ndarray, cfg: TrainConfig) -> Dict:
    splits = max(2, min(cfg.n_splits, int(np.bincount(labels).min())))
    skf = StratifiedKFold(n_splits=splits, shuffle=True, random_state=cfg.seed)
    fold_summaries: List[Dict] = []

    for fold_idx, (train_idx, val_idx) in enumerate(skf.split(scores, labels)):
        tau_info = quantile_threshold(labels[train_idx], scores[train_idx], cfg.target_fpr)
        val_metrics = evaluate_at_threshold(labels[val_idx], scores[val_idx], tau_info["tau"])
        fold_entry = {
            "fold": fold_idx,
            "threshold": tau_info["tau"],
            "tpr_id": tau_info["tpr"],
            "fpr_id": tau_info["fpr"],
            "z_id": tau_info["z_all"],
            "macro_f1": val_metrics["macro_f1"],
            "auroc": val_metrics["auroc"],
            "aupr": val_metrics["aupr"],
            "accuracy": val_metrics["accuracy"],
            "tpr_val": val_metrics["tpr"],
            "fpr_val": val_metrics["fpr"],
        }
        fold_summaries.append(fold_entry)

    metric_candidates = []
    for fold in fold_summaries:
        metric_candidates.extend(
            k for k, v in fold.items()
            if k != "fold" and isinstance(v, (int, float))
        )
    metrics_keys = set(metric_candidates)
    best_mean: Dict[str, float] = {}
    best_std: Dict[str, float] = {}
    for key in sorted(metrics_keys):
        values = [float(fold[key]) for fold in fold_summaries if isinstance(fold.get(key), (int, float))]
        if not values:
            continue
        best_mean[key] = float(statistics.mean(values))
        best_std[key] = float(statistics.stdev(values)) if len(values) > 1 else 0.0

    summary = {
        "mode": "cv",
        "target_fpr": cfg.target_fpr,
        "cv_splits": splits,
        "folds": fold_summaries,
        "best": best_mean,
        "best_std": best_std,
    }
    return summary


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
        run_name = f"nebula-{cfg.split_mode}"
        if cfg.run_tag:
            run_name += f"-{cfg.run_tag}"

        # 初始化 W&B
        wandb.init(
            project=cfg.wandb_project,
            entity=cfg.wandb_entity,
            name=run_name,
            config=asdict(cfg),
            tags=[cfg.split_mode, "nebula_baseline"],
            reinit=True,
        )

        LOGGER.info(f"W&B 初始化成功，项目: {cfg.wandb_project}, 运行: {run_name}")
        return wandb.run.id

    except Exception as exc:
        LOGGER.warning(f"W&B 初始化失败: {exc}")
        return None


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


def run_experiment(cfg: TrainConfig) -> Dict:
    # 初始化 W&B
    run_id = init_wandb(cfg)

    scores, labels, ids = compute_nebula_scores(
        cfg.mal_dir,
        cfg.benign_dir,
        limit_per_class=cfg.limit_per_class,
        tokenizer=cfg.tokenizer,
        seq_len=cfg.seq_len,
        progress=cfg.progress,
        use_cache=cfg.cache_scores,
    )

    if cfg.split_mode == "holdout":
        summary = evaluate_holdout(scores, labels, cfg)
    else:
        summary = evaluate_cv(scores, labels, cfg)

    # 记录指标到 W&B
    if "best" in summary:
        log_metrics_to_wandb(summary["best"], prefix=cfg.split_mode)
        # 记录摘要
        if WANDB_AVAILABLE and wandb.run:
            wandb.run.summary.update({
                "best_macro_f1": summary["best"].get("macro_f1", 0),
                "best_auroc": summary["best"].get("auroc", 0),
                "best_aupr": summary["best"].get("aupr", 0),
                "best_threshold": summary["best"].get("threshold", 0),
            })
            wandb.finish()
            LOGGER.info("实验结果已记录到 W&B")

    if cfg.save_raw:
        summary["raw_scores"] = {
            "ids": ids,
            "scores": scores.tolist(),
            "labels": labels.tolist(),
        }

    summary["config_digest"] = {
        "mal_dir": str(Path(cfg.mal_dir).resolve()),
        "benign_dir": str(Path(cfg.benign_dir).resolve()),
        "limit_per_class": cfg.limit_per_class,
        "tokenizer": cfg.tokenizer,
        "seq_len": cfg.seq_len,
    }
    return summary


# --------------------------------------------------------------------------- #
# 输出管理
# --------------------------------------------------------------------------- #


def save_summary(summary: Dict, path: Optional[str]) -> None:
    if not path:
        return
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    LOGGER.info("结果已保存至 %s", out_path)


def setup_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")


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
        "config": {k: v for k, v in asdict(cfg).items() if k not in {"config_path", "seed"}},
    }
    return aggregated


=======
def run_inference(
    report_paths: list[tuple[Path, int]],
    nebula: Nebula,
) -> pd.DataFrame:
    results = []
    for file_path, label in report_paths:
        try:
            report = load_report(file_path)
            features = nebula.preprocess(report)
            prob = nebula.predict_proba(features)
        except Exception as exc:  # pragma: no cover
            logging.warning("Skipping %s (%s)", file_path.name, exc)
            continue
        results.append({"path": str(file_path), "label": label, "score": prob})
    return pd.DataFrame(results)


def summarize(df: pd.DataFrame) -> dict[str, float]:
    y = df["label"].to_numpy()
    scores = df["score"].to_numpy()
    preds = (scores >= 0.5).astype(int)
    return {
        "macro_f1": float(f1_score(y, preds, average="macro")),
        "auroc": float(roc_auc_score(y, scores)) if len(np.unique(y)) > 1 else float("nan"),
        "aupr": float(average_precision_score(y, scores)) if len(np.unique(y)) > 1 else float("nan"),
        "accuracy": float(accuracy_score(y, preds)),
        "tpr_at_1pct": tpr_at_fpr(y, scores, 0.01),
        "tpr_at_0.1pct": tpr_at_fpr(y, scores, 0.001),
        "fpr": float((preds & ~y.astype(bool)).sum() / max(1, (y == 0).sum())),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run Nebula BPE inference on MELD CAPE JSON corpus."
    )
    parser.add_argument(
        "--data-root",
        type=Path,
        default=ROOT / "data" / "cape_json",
        help="Base folder containing cape_report_malware/ and cape_reports_benign/.",
    )
    parser.add_argument("--limit", type=int, default=None, help="Max samples per class.")
    parser.add_argument(
        "--tokenizer",
        choices=["bpe", "whitespace"],
        default="bpe",
        help="Tokenization strategy used by Nebula.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "experiments" / "results" / "nebula_inference.csv",
        help="Path to write per-sample predictions.",
    )
    return parser


>>>>>>> 62c986e (更新 src 目录：优化 nebula baseline 和 LEC 训练)
def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config_path = NEBULA_ROOT / "nebula" / "objects" / "speakeasy_config.json"
    nebula = Nebula(tokenizer=args.tokenizer, speakeasy_config=str(config_path))

    samples = collect_files(args.data_root, limit_per_class=args.limit)
    df = run_inference(samples, nebula)
    if df.empty:
        logging.error("No samples were processed.")
        return
    metrics = summarize(df)
    logging.info("Metrics: %s", metrics)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    logging.info("Saved predictions to %s", args.output)


if __name__ == "__main__":
    main()
