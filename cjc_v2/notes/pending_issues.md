# CJC v2 待处理问题

> 创建日期：2026-03-31

## 图表未同步

1. **fig_method_comparison.pdf** 柱状图尚未包含 GTE-large，需要在 H200 上重新生成
2. 如需保持图表一致，Family-OOD 相关图表也应包含 GTE-large

## 实验设置说明

3. GTE-large 的 Family-OOD 数据是每折独立选层的结果（各折选的层不同：L10-L22），论文中标为"选层"是准确的，但可能需要在实验设置中补一句说明 GTE-large 也遵循相同的验证集选层协议
