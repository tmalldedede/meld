#!/usr/bin/env python3
"""
LaTeX to Markdown Conversion Script for MELD Paper
使用 Pandoc 进行专业的学术论文转换
"""

import subprocess
import os
import re
import sys
from pathlib import Path

class LatexToMarkdownConverter:
    def __init__(self, input_dir=".", output_dir="markdown_output"):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def convert_latex_to_markdown(self):
        """将 LaTeX 主文件转换为 Markdown"""
        print("🔄 开始转换 LaTeX 到 Markdown...")

        # 1. 首先处理主文件
        main_file = self.input_dir / "main.tex"
        if not main_file.exists():
            raise FileNotFoundError(f"找不到主文件: {main_file}")

        # 2. 创建临时处理的主文件（移除复杂的包和设置）
        cleaned_main = self._create_cleaned_main_file(main_file)

        # 3. 使用 Pandoc 转换
        output_file = self.output_dir / "MELD_Paper.md"

        pandoc_cmd = [
            "pandoc",
            str(cleaned_main),
            "-o", str(output_file),
            "--from=latex",
            "--to=markdown+tex_math_dollars",
            "--wrap=none",
            "--standalone",
            "--citeproc",
            "--bibliography=usenixsecurity2026.bib",
            "--csl=ieee.csl",  # 使用 IEEE 引用样式
            "--metadata=title=MELD: LLM-based Unknown Malware Detection with Layered Evidence",
            "--metadata=author=Anonymous Authors",
            "--verbose"
        ]

        try:
            result = subprocess.run(pandoc_cmd, cwd=self.input_dir,
                                  capture_output=True, text=True, check=True)
            print(f"✅ Pandoc 转换成功: {output_file}")

            # 4. 后处理 Markdown 文件
            self._postprocess_markdown(output_file)

            # 5. 清理临时文件
            cleaned_main.unlink()

        except subprocess.CalledProcessError as e:
            print(f"❌ Pandoc 转换失败: {e}")
            print(f"错误输出: {e.stderr}")
            raise

    def _create_cleaned_main_file(self, main_file):
        """创建清理过的 LaTeX 文件，移除可能导致问题的包"""
        with open(main_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 移除或注释掉有问题的包
        problematic_packages = [
            r'\\usepackage\{subfiles\}',
            r'\\usepackage\{styles/usenix\}',
            r'\\usepackage\{tikz\}',
            r'\\usepackage\{algorithm\}',
            r'\\usepackage\{algpseudocode\}',
            r'\\usepackage\{algorithmicx\}',
            r'\\usepackage\{soul\}',
            r'\\usepackage\{xcolor\}',
            r'\\usepackage\{listings\}',
            r'\\usepackage\{fvextra\}',
            r'\\usepackage\{caption\}',
            r'\\lstdefinelanguage.*?\}',
            r'\\lstdefinestyle.*?\}',
            r'\\lstset.*?',
            r'\\definecolor.*?',
            r'\\DeclareMathOperator.*?',
            r'\\newcolumntype.*?',
            r'\\UseTblrLibrary.*?',
            r'\\begin\{filecontents\}.*?\\end\{filecontents\}',
        ]

        for pattern in problematic_packages:
            content = re.sub(pattern, '', content, flags=re.DOTALL)

        # 简化文档类
        content = re.sub(r'\\documentclass\[.*?\]\{.*?\}',
                        r'\\documentclass{article}', content)

        # 处理输入命令
        content = re.sub(r'\\input\{chapters/(.*?)\}',
                        lambda m: self._get_chapter_content(m.group(1)), content)

        # 创建临时文件
        temp_file = self.input_dir / "main_cleaned.tex"
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(content)

        return temp_file

    def _get_chapter_content(self, chapter_name):
        """获取章节内容"""
        chapter_file = self.input_dir / "chapters" / f"{chapter_name}.tex"
        if chapter_file.exists():
            with open(chapter_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # 移除 LaTeX 章节命令
                content = re.sub(r'\\section\*?\{.*?\}', '', content)
                content = re.sub(r'\\subsection\*?\{.*?\}', '', content)
                content = re.sub(r'\\subsubsection\*?\{.*?\}', '', content)
                return content
        return f"% Chapter {chapter_name} not found"

    def _postprocess_markdown(self, markdown_file):
        """后处理 Markdown 文件，改进格式"""
        with open(markdown_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 1. 改进数学公式格式
        content = re.sub(r'\\\((.*?)\\\)', r'$\1$', content, flags=re.DOTALL)
        content = re.sub(r'\\\[(.*?)\\\]', r'$$\1$$', content, flags=re.DOTALL)

        # 2. 处理表格
        content = re.sub(r'\\begin\{tabular\}.*?\\end\{tabular\}',
                        self._convert_table, content, flags=re.DOTALL)

        # 3. 处理算法
        content = re.sub(r'\\begin\{algorithm\}.*?\\end\{algorithm\}',
                        self._convert_algorithm, content, flags=re.DOTALL)

        # 4. 处理图表引用
        content = re.sub(r'Figure~\\ref\{(.*?)\}', r'Figure {\\1}', content)
        content = re.sub(r'Table~\\ref\{(.*?)\}', r'Table {\\1}', content)
        content = re.sub(r'Algorithm~\\ref\{(.*?)\}', r'Algorithm {\\1}', content)

        # 5. 处理文献引用
        content = re.sub(r'\\cite\{(.*?)\}', r'[@\\1]', content)
        content = re.sub(r'\\citep\{(.*?)\}', r'[@\\1]', content)
        content = re.sub(r'\\citet\{(.*?)\}', r'@\\1', content)

        # 6. 清理多余的空行
        content = re.sub(r'\n{3,}', '\n\n', content)

        # 7. 添加元数据
        if not content.startswith('---'):
            title = "MELD: LLM-based Unknown Malware Detection with Layered Evidence"
            metadata = f"""---
title: {title}
author: Anonymous Authors
date: 2025
---

"""
            content = metadata + content

        # 保存处理后的文件
        with open(markdown_file, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"✅ Markdown 后处理完成: {markdown_file}")

    def _convert_table(self, match):
        """转换 LaTeX 表格到 Markdown"""
        table_content = match.group(0)

        # 简单的表格转换逻辑
        if r'\hline' in table_content:
            lines = table_content.split('\n')
            markdown_lines = []

            for line in lines:
                if r'\hline' in line:
                    markdown_lines.append('| ' + ' | '.join(['---'] * 3) + ' |')
                elif '&' in line:
                    cells = [cell.strip() for cell in line.split('&')]
                    # 清理 LaTeX 语法
                    cells = [re.sub(r'\\textbf\{(.*?)\}', r'**\1**', cell) for cell in cells]
                    cells = [re.sub(r'\\textit\{(.*?)\}', r'*\1*', cell) for cell in cells]
                    markdown_lines.append('| ' + ' | '.join(cells) + ' |')

            return '\n'.join(markdown_lines)

        return match.group(0)  # 如果无法转换，返回原内容

    def _convert_algorithm(self, match):
        """转换 LaTeX 算法到 Markdown"""
        algo_content = match.group(0)

        # 提取算法标题
        title_match = re.search(r'\\caption\{(.*?)\}', algo_content)
        title = title_match.group(1) if title_match else "Algorithm"

        # 提取算法内容
        content = re.sub(r'\\begin\{algorithm\}.*?\\caption\{.*?\}', '', algo_content, flags=re.DOTALL)
        content = re.sub(r'\\end\{algorithm\}', '', content)

        # 转换算法步骤
        content = re.sub(r'\\State\s+(.*)', r'1. \1', content)
        content = re.sub(r'\\If\{(.*?)\}\{(.*?)\}\{(.*?)\}', r'如果 \1:\n   \2\n否则:\n   \3', content)
        content = re.sub(r'\\For\{(.*?)\}', r'对于 \1:', content)
        content = re.sub(r'\\While\{(.*?)\}', r'当 \1:', content)

        return f"""## {title}

```python
{content}
```
"""

    def convert_chapters_separately(self):
        """分别转换各个章节"""
        print("🔄 开始分章节转换...")

        chapters_dir = self.input_dir / "chapters"
        chapters_md_dir = self.output_dir / "chapters"
        chapters_md_dir.mkdir(exist_ok=True)

        chapter_files = sorted(chapters_dir.glob("*.tex"))

        for chapter_file in chapter_files:
            if chapter_file.name.startswith("00_"):
                chapter_title = "Abstract"
            elif chapter_file.name.startswith("01_"):
                chapter_title = "Introduction"
            elif chapter_file.name.startswith("02_"):
                chapter_title = "Related Work"
            elif chapter_file.name.startswith("03_"):
                chapter_title = "Motivation"
            elif chapter_file.name.startswith("04_"):
                chapter_title = "Threat Model"
            elif chapter_file.name.startswith("05_"):
                chapter_title = "Method"
            elif chapter_file.name.startswith("06_"):
                chapter_title = "Dataset"
            elif chapter_file.name.startswith("07_"):
                chapter_title = "Experiments"
            elif chapter_file.name.startswith("08_"):
                chapter_title = "Discussion"
            elif chapter_file.name.startswith("09_"):
                chapter_title = "Conclusion"
            elif chapter_file.name.startswith("11_"):
                chapter_title = "Ethics Considerations"
            elif chapter_file.name.startswith("12_"):
                chapter_title = "Open Science"
            elif chapter_file.name.startswith("13_"):
                chapter_title = "Appendix"
            else:
                chapter_title = chapter_file.stem

            output_file = chapters_md_dir / f"{chapter_title.lower().replace(' ', '_')}.md"

            self._convert_single_chapter(chapter_file, output_file, chapter_title)

    def _convert_single_chapter(self, input_file, output_file, title):
        """转换单个章节"""
        cmd = [
            "pandoc",
            str(input_file),
            "-o", str(output_file),
            "--from=latex",
            "--to=markdown+tex_math_dollars",
            "--wrap=none",
            "--metadata=title=" + title
        ]

        try:
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            print(f"✅ 转换完成: {output_file}")

            # 后处理
            self._postprocess_chapter(output_file)

        except subprocess.CalledProcessError as e:
            print(f"❌ 转换失败 {input_file}: {e}")

    def _postprocess_chapter(self, chapter_file):
        """后处理章节文件"""
        with open(chapter_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 清理 LaTeX 语法
        content = re.sub(r'\\section\*?\{.*?\}', '', content)
        content = re.sub(r'\\subsection\*?\{.*?\}', '', content)
        content = re.sub(r'\\cite\{(.*?)\}', r'[@\\1]', content)
        content = re.sub(r'\\textbf\{(.*?)\}', r'**\1**', content)
        content = re.sub(r'\\textit\{(.*?)\}', r'*\1*', content)

        # 数学公式
        content = re.sub(r'\\\((.*?)\\\)', r'$\1$', content)
        content = re.sub(r'\\\[(.*?)\\\]', r'$$\1$$', content)

        with open(chapter_file, 'w', encoding='utf-8') as f:
            f.write(content)

def main():
    """主函数"""
    converter = LatexToMarkdownConverter()

    try:
        # 转换完整论文
        converter.convert_latex_to_markdown()

        # 转换各个章节
        converter.convert_chapters_separately()

        print("\n🎉 转换完成！")
        print(f"📁 输出目录: {converter.output_dir}")
        print("\n生成的文件:")
        print("  - MELD_Paper.md (完整论文)")
        print("  - chapters/ (分章节文件)")

    except Exception as e:
        print(f"❌ 转换过程中出现错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()