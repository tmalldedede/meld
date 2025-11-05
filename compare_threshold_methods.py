#!/usr/bin/env python3
"""
对比两种阈值选择方法：
1. 旧版方法：扫描所有阈值，最大化 Macro F1
2. 新版方法：固定 FPR=1%，然后计算性能
"""
import numpy as np
import json
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score, average_precision_score

def predict_proba(pipeline, X):
    """预测概率"""
    if hasattr(pipeline[-1], 'predict_proba'):
        return pipeline.predict_proba(X)[:, 1]
    else:
        scores = pipeline.decision_function(X)
        return (scores - scores.min()) / (scores.max() - scores.min() + 1e-8)

def scan_threshold_max_f1(y_true, y_prob, step=0.01):
    """旧版方法：扫描阈值，最大化 F1"""
    best_f1 = -1.0
    best_th = 0.5
    for th in np.arange(0.0, 1.0 + 1e-9, step):
        y_pred = (y_prob >= th).astype(int)
        f1 = f1_score(y_true, y_pred, average='macro')
        if f1 > best_f1:
            best_f1 = f1
            best_th = float(th)
    
    # 计算该阈值对应的 FPR 和 TPR
    y_pred = (y_prob >= best_th).astype(int)
    mask_neg = y_true == 0
    mask_pos = y_true == 1
    fpr = float(((y_pred == 1) & mask_neg).sum() / mask_neg.sum()) if mask_neg.sum() > 0 else 0.0
    tpr = float(((y_pred == 1) & mask_pos).sum() / mask_pos.sum()) if mask_pos.sum() > 0 else 0.0
    
    return best_th, best_f1, fpr, tpr

def quantile_threshold_fpr(y_true, y_prob, target_fpr=0.01):
    """新版方法：固定 FPR，计算阈值"""
    mask_neg = y_true == 0
    mask_pos = y_true == 1
    if mask_neg.sum() == 0 or mask_pos.sum() == 0:
        raise ValueError("需要包含正负样本")
    
    neg_scores = y_prob[mask_neg]
    tau = float(np.quantile(neg_scores, 1 - target_fpr))
    y_pred = (y_prob >= tau).astype(int)
    fpr = float(((y_pred == 1) & mask_neg).sum() / mask_neg.sum())
    tpr = float(((y_pred == 1) & mask_pos).sum() / mask_pos.sum())
    macro_f1 = float(f1_score(y_true, y_pred, average='macro'))
    
    return tau, macro_f1, fpr, tpr

def main():
    # 加载缓存的特征数据（1000样本）
    cache_file = "/home/user/rko/meld/cache/cf50e73a51421ae1c8fe58b5b13dfb7b_full_layer15_mt128_s96.npy"
    print(f"加载特征数据: {cache_file}")
    X_layers = np.load(cache_file)
    print(f"特征形状: {X_layers.shape}")  # (1000, 15, 1024)
    
    # 加载标签（需要重新加载数据获取标签）
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'lec'))
    from train_lec import load_md_reports
    texts, labels, paths = load_md_reports("./experiments/datasets/cape_md_dir/train", limit=1000)
    y = np.array(labels, dtype=int)
    print(f"标签形状: {y.shape}, 正样本数: {y.sum()}, 负样本数: {(1-y).sum()}")
    
    # 使用第12层（旧版最佳层）和第15层（新版最佳层）
    layers_to_test = [12, 15]  # 1-based -> 0-based: 11, 14
    
    results = {}
    
    for layer_idx_1based in layers_to_test:
        layer_idx_0based = layer_idx_1based - 1
        X = X_layers[:, layer_idx_0based, :]
        
        print(f"\n{'='*60}")
        print(f"测试第 {layer_idx_1based} 层")
        print(f"{'='*60}")
        
        # 使用5折交叉验证（与训练时一致）
        preds = np.zeros_like(y, dtype=float)
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        
        for train_idx, val_idx in skf.split(X, y):
            pipeline = make_pipeline(
                StandardScaler(with_mean=True, with_std=True),
                LogisticRegression(max_iter=2000, class_weight='balanced')
            )
            pipeline.fit(X[train_idx], y[train_idx])
            preds[val_idx] = predict_proba(pipeline, X[val_idx])
        
        # 方法1: 旧版 - 最大化 F1
        th_old, f1_old, fpr_old, tpr_old = scan_threshold_max_f1(y, preds)
        aupr_old = float(average_precision_score(y, preds))
        auroc_old = float(roc_auc_score(y, preds))
        
        # 方法2: 新版 - 固定 FPR=1%
        th_new, f1_new, fpr_new, tpr_new = quantile_threshold_fpr(y, preds, target_fpr=0.01)
        aupr_new = float(average_precision_score(y, preds))
        auroc_new = float(roc_auc_score(y, preds))
        
        results[layer_idx_1based] = {
            "old_method": {
                "threshold": th_old,
                "macro_f1": f1_old,
                "fpr": fpr_old,
                "tpr": tpr_old,
                "aupr": aupr_old,
                "auroc": auroc_old,
            },
            "new_method": {
                "threshold": th_new,
                "macro_f1": f1_new,
                "fpr": fpr_new,
                "tpr": tpr_new,
                "aupr": aupr_new,
                "auroc": auroc_new,
            }
        }
        
        print(f"\n旧版方法（最大化F1）:")
        print(f"  阈值: {th_old:.4f}")
        print(f"  Macro F1: {f1_old:.4f} ({f1_old*100:.2f}%)")
        print(f"  FPR: {fpr_old:.4f} ({fpr_old*100:.2f}%)")
        print(f"  TPR: {tpr_old:.4f} ({tpr_old*100:.2f}%)")
        print(f"  AUPR: {aupr_old:.4f}")
        print(f"  AUROC: {auroc_old:.4f}")
        
        print(f"\n新版方法（固定FPR=1%）:")
        print(f"  阈值: {th_new:.4f}")
        print(f"  Macro F1: {f1_new:.4f} ({f1_new*100:.2f}%)")
        print(f"  FPR: {fpr_new:.4f} ({fpr_new*100:.2f}%)")
        print(f"  TPR: {tpr_new:.4f} ({tpr_new*100:.2f}%)")
        print(f"  AUPR: {aupr_new:.4f}")
        print(f"  AUROC: {auroc_new:.4f}")
        
        print(f"\n差异:")
        print(f"  F1差异: {f1_old - f1_new:.4f} (旧版更高 {f1_old - f1_new:.2%})")
        print(f"  FPR差异: {fpr_old - fpr_new:.4f} (旧版FPR更高 {fpr_old - fpr_new:.2%})")
        print(f"  TPR差异: {tpr_old - tpr_new:.4f} (旧版TPR更高 {tpr_old - tpr_new:.2%})")
    
    # 保存结果
    with open("/home/user/rko/meld/threshold_comparison.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print("结果已保存到: /home/user/rko/meld/threshold_comparison.json")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()

