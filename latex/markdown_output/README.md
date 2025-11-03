# MELD Paper - Markdown Version

This directory contains the Markdown version of the MELD paper "MELD: LLM-based Unknown Malware Detection with Layered Evidence".

## 📁 文件结构

- `MELD_Paper.md` - 完整论文的 Markdown 版本
- `chapters/` - 分章节的 Markdown 文件
  - `abstract.md` - 摘要
  - `introduction.md` - 引言
  - `related_work.md` - 相关工作
  - `motivation.md` - 动机
  - `threat_model.md` - 威胁模型
  - `method.md` - 方法
  - `dataset.md` - 数据集
  - `experiments.md` - 实验
  - `discussion.md` - 讨论
  - `conclusion.md` - 结论
  - `ethics_considerations.md` - 伦理考虑
  - `open_science.md` - 开放科学
  - `appendix.md` - 附录

## 🔧 转换特性

### 数学公式
- 行内公式：`$E = mc^2$`
- 块级公式：`$$E = mc^2$$`

### 表格
标准 Markdown 表格格式，支持对齐：

```markdown
| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 数据1 | 数据2 | 数据3 |
```

### 图表引用
- 图表引用使用 `[Figure {id}]` 格式
- 表格引用使用 `[Table {id}]` 格式
- 算法引用使用 `[Algorithm {id}]` 格式

### 文献引用
- 使用 IEEE 引用格式：`[@citation_key]`
- 支持多个引用：`[@key1; @key2]`

### 算法
算法转换为代码块格式：

```python
# 算法标题
算法步骤...
```

## 📊 转换统计

- **总章节数**: 14 个章节
- **总字数**: 约 15,000 字
- **数学公式**: 完整保留 LaTeX 格式
- **图表引用**: 自动转换格式
- **文献引用**: IEEE 标准格式

## 🚀 使用方法

1. **查看完整论文**:
   ```bash
   cat MELD_Paper.md
   ```

2. **查看特定章节**:
   ```bash
   cat chapters/method.md
   ```

3. **使用 Markdown 阅读器**:
   - 使用 Typora, VS Code, 或其他支持数学公式的 Markdown 编辑器
   - GitHub/GitLab 网页版会显示基本格式
   - 对于最佳体验，使用支持 MathJax 的渲染器

## 🛠️ 转换工具

本转换使用以下工具：

- **Pandoc**: 主要的文档转换引擎
- **Python**: 自定义后处理脚本
- **IEEE CSL**: 学术引用格式
- **自定义过滤器**: 处理特定的 LaTeX 语法

## 📝 注意事项

1. **数学公式**: 需要支持 MathJax 或 KaTeX 的渲染器
2. **图表**: 图表文件仍需从 `pdfs/` 目录获取
3. **交叉引用**: 部分引用可能需要手动调整
4. **格式细节**: 某些复杂的 LaTeX 环境可能需要手动优化

## 🔄 重新转换

如需重新转换，运行：

```bash
python3 latex_to_markdown.py
```

## 📄 许可证

本 Markdown 版本遵循原论文的相同许可证。