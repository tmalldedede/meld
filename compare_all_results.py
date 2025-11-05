#!/usr/bin/env python3
"""
对比所有训练结果：
1. 旧数据集 + 新版脚本（固定FPR=1%）
2. 新数据集 + 新版脚本（固定FPR=1%）
3. 新数据集 + 旧版脚本（最大化F1）
"""
import json
import sys
import os

def extract_json_from_log(log_file):
    """从日志文件中提取JSON结果"""
    if not os.path.exists(log_file):
        return None
    
    with open(log_file, 'r') as f:
        lines = f.readlines()
    
    json_start = False
    json_lines = []
    for line in lines:
        if line.strip().startswith('{'):
            json_start = True
        if json_start:
            json_lines.append(line)
    
    if json_lines:
        try:
            return json.loads(''.join(json_lines))
        except:
            return None
    return None

def main():
    # 读取所有结果
    results = {}
    
    # 1. 旧数据集 + 新版脚本
    old_data_new_script = extract_json_from_log('/home/user/rko/meld/train.log')
    if old_data_new_script:
        results['旧数据集+新版脚本'] = old_data_new_script
    
    # 2. 新数据集 + 新版脚本
    new_data_new_script = extract_json_from_log('/home/user/rko/meld/train_new_data.log')
    if new_data_new_script:
        results['新数据集+新版脚本'] = new_data_new_script
    
    # 3. 新数据集 + 旧版脚本（如果存在）
    new_data_old_script = extract_json_from_log('/home/user/rko/meld/train_early_new_data.log')
    if new_data_old_script:
        results['新数据集+旧版脚本'] = new_data_old_script
    
    # 4. 旧数据集 + 旧版脚本（如果存在且完整）
    old_data_old_script = extract_json_from_log('/home/user/rko/meld/train_early.log')
    if old_data_old_script and old_data_old_script.get('num_samples', 0) == 1000:
        results['旧数据集+旧版脚本'] = old_data_old_script
    
    if not results:
        print("未找到任何结果文件！")
        return
    
    print("=" * 100)
    print("完整训练结果对比报告")
    print("=" * 100)
    print()
    
    # 显示数据集信息
    print("【数据集信息】")
    if '旧数据集+新版脚本' in results:
        print(f"  旧数据集: ./experiments/datasets/cape_md_dir/train (样本数: {results['旧数据集+新版脚本']['num_samples']})")
    if '新数据集+新版脚本' in results:
        print(f"  新数据集: /home/user/rko/dataset/meld-data (样本数: {results['新数据集+新版脚本']['num_samples']})")
    print()
    
    # 显示最佳模型性能对比
    print("【最佳模型性能对比】")
    print()
    print(f"{'配置':<30} | {'最佳层':<8} | {'阈值':<10} | {'Macro F1':<10} | {'AUPR':<10} | {'AUROC':<10} | {'TPR':<10} | {'FPR':<10}")
    print("-" * 100)
    
    for name, data in results.items():
        best = data.get('best', {})
        # 兼容旧版脚本的输出格式（使用 best_threshold 而不是 threshold）
        threshold = best.get('threshold', best.get('best_threshold', 0))
        macro_f1 = best.get('macro_f1', best.get('best_macro_f1', 0))
        aupr = best.get('aupr', best.get('best_aupr', 0))
        auroc = best.get('auroc', best.get('best_auroc', 0))
        tpr = best.get('tpr_id', best.get('tpr', 'N/A'))
        fpr = best.get('fpr_id', best.get('fpr', 'N/A'))
        
        print(f"{name:<30} | "
              f"{best.get('layer_index', 'N/A'):<8} | "
              f"{threshold:<10.4f} | "
              f"{macro_f1:<10.4f} | "
              f"{aupr:<10.4f} | "
              f"{auroc:<10.4f} | "
              f"{tpr if isinstance(tpr, str) else f'{tpr:<10.4f}':<10} | "
              f"{fpr if isinstance(fpr, str) else f'{fpr:<10.4f}':<10}")
    print()
    
    # 详细对比分析
    print("【详细分析】")
    print()
    
    if '旧数据集+新版脚本' in results and '新数据集+新版脚本' in results:
        old_new = results['旧数据集+新版脚本']
        new_new = results['新数据集+新版脚本']
        
        print("1. 数据集对比（使用新版脚本，固定FPR=1%）：")
        print(f"   - Macro F1: {old_new['best']['macro_f1']:.4f} → {new_new['best']['macro_f1']:.4f} "
              f"({(new_new['best']['macro_f1'] - old_new['best']['macro_f1'])*100:+.2f}%)")
        print(f"   - AUPR:     {old_new['best']['aupr']:.4f} → {new_new['best']['aupr']:.4f} "
              f"({(new_new['best']['aupr'] - old_new['best']['aupr'])*100:+.2f}%)")
        print(f"   - AUROC:    {old_new['best']['auroc']:.4f} → {new_new['best']['auroc']:.4f} "
              f"({(new_new['best']['auroc'] - old_new['best']['auroc'])*100:+.2f}%)")
        print(f"   - TPR:      {old_new['best']['tpr_id']:.4f} → {new_new['best']['tpr_id']:.4f} "
              f"({(new_new['best']['tpr_id'] - old_new['best']['tpr_id'])*100:+.2f}%)")
        print(f"   - FPR:      {old_new['best']['fpr_id']:.4f} → {new_new['best']['fpr_id']:.4f} "
              f"({(new_new['best']['fpr_id'] - old_new['best']['fpr_id'])*100:+.2f}%)")
        print(f"   - 最佳层:   第{old_new['best']['layer_index']}层 → 第{new_new['best']['layer_index']}层")
        print()
    
    if '新数据集+新版脚本' in results and '新数据集+旧版脚本' in results:
        new_new = results['新数据集+新版脚本']
        new_old = results['新数据集+旧版脚本']
        
        print("2. 阈值选择方法对比（使用新数据集）：")
        print(f"   新版脚本（固定FPR=1%）:")
        print(f"     - Macro F1: {new_new['best']['macro_f1']:.4f} ({new_new['best']['macro_f1']*100:.2f}%)")
        print(f"     - FPR:      {new_new['best']['fpr_id']:.4f} ({new_new['best']['fpr_id']*100:.2f}%)")
        print(f"     - TPR:      {new_new['best']['tpr_id']:.4f} ({new_new['best']['tpr_id']*100:.2f}%)")
        print(f"     - 阈值:      {new_new['best']['threshold']:.4f}")
        print()
        print(f"   旧版脚本（最大化F1）:")
        print(f"     - Macro F1: {new_old['best'].get('macro_f1', new_old['best'].get('best_macro_f1', 0)):.4f} "
              f"({new_old['best'].get('macro_f1', new_old['best'].get('best_macro_f1', 0))*100:.2f}%)")
        print(f"     - FPR:      {new_old['best'].get('fpr_id', 'N/A')}")
        print(f"     - TPR:      {new_old['best'].get('tpr_id', 'N/A')}")
        print(f"     - 阈值:      {new_old['best'].get('threshold', new_old['best'].get('best_threshold', 0)):.4f}")
        print()
    
    print("=" * 100)

if __name__ == "__main__":
    main()

