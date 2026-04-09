# CjC 字体要求梳理与当前稿件核对

更新时间：2026-04-08

## 1. 依据来源

- 模板说明 PDF：
  - `/Users/sky2/pr/boshi/meld/cjc_v2/notes/CjC_template_模版及字体要求.pdf`
- 同目录可检索模板源码（GB18030 解码后更适合逐项核对）：
  - `/Users/sky2/pr/boshi/meld/cjc_v2/notes/legacy_template_assets/CjC_template_tex.tex`
- 当前主稿入口：
  - `/Users/sky2/pr/boshi/meld/cjc_v2/meld_cjc_from_dzxb.tex`
- 当前成品 PDF：
  - `/Users/sky2/pr/boshi/meld/cjc_v2/build/meld_cjc_from_dzxb.pdf`

## 2. 模板里的字体要求

以下要求来自 `CjC_template_tex.tex` 的模板说明文本。

### 2.1 前置页

| 区块 | 模板要求 | 证据 |
| --- | --- | --- |
| 中文题目 | 2号黑体 | `CjC_template_tex.tex:87` |
| 中文作者 | 3号仿宋 | `CjC_template_tex.tex:91-92` |
| 中文单位 | 6号宋体 | `CjC_template_tex.tex:95-107` |
| 中文摘要标题“摘要” | 黑体 | `CjC_template_tex.tex:118` |
| 中文摘要正文 | 小5号宋体 | `CjC_template_tex.tex:118-120` |
| 中文关键词标题“关键词” | 黑体 | `CjC_template_tex.tex:124-126` |
| 中文关键词正文 | 小5号宋体 | `CjC_template_tex.tex:124-126` |
| 中图法分类号标签 | 黑体 | `CjC_template_tex.tex:128-131` |
| DOI号标签 | 黑体 | `CjC_template_tex.tex:130` |
| 英文统一 | 外文统一用 Times New Roman | `CjC_template_tex.tex:87` |
| 英文题目 | 4号 Times New Roman，加粗 | `CjC_template_tex.tex:137` |
| 英文作者 | 5号 Times New Roman | `CjC_template_tex.tex:139-140` |
| 英文单位 | 6号 Times New Roman | `CjC_template_tex.tex:143-148` |
| Abstract | 5号 Times New Roman | `CjC_template_tex.tex:157-158` |
| Keywords | 5号 Times New Roman | `CjC_template_tex.tex:165-166` |

### 2.2 正文与图表

| 区块 | 模板要求 | 证据 |
| --- | --- | --- |
| 一级标题 | 4号黑体 | `CjC_template_tex.tex:185` |
| 二级标题 | 5号黑体 | `CjC_template_tex.tex:204` |
| 三级标题 | 5号宋体 | `CjC_template_tex.tex:205` |
| 正文 | 5号宋体 | `CjC_template_tex.tex:206` |
| 图题/图注 | 小5号 | `CjC_template_tex.tex:259-263` |
| 表题 | 黑体 | `CjC_template_tex.tex:265-266` |
| 算法/过程描述 | 小5号宋体 | `CjC_template_tex.tex:287-299` |
| 伪代码关键词 | `IF`、`THEN` 等大写字母 | `CjC_template_tex.tex:289,299` |

### 2.3 模板附带的相关排版约束

这些不是“字体族”本身，但和字体检查经常一起出现：

- 图应为矢量图：`CjC_template_tex.tex:232`
- 图例说明、坐标说明全部用中文或量符号：`CjC_template_tex.tex:230`
- 表头文字采用中文：`CjC_template_tex.tex:234`
- 正文中的数学变量/函数名用斜体：`CjC_template_tex.tex:216,222`

## 3. 当前稿件的实现映射

### 3.1 主稿入口里的显式字体绑定

当前入口文件已经显式绑定主字体：

- 西文主字体：`Times New Roman`
- 中文正文字体：`Songti SC`
- 中文黑体：`Heiti SC`
- 中文仿宋：`STFangsong`
- 中文楷体：`Kaiti SC`

对应源码：

- `/Users/sky2/pr/boshi/meld/cjc_v2/meld_cjc_from_dzxb.tex:47-72`

### 3.2 关键区块与当前代码

| 区块 | 当前实现 | 结论 | 证据 |
| --- | --- | --- | --- |
| 中文题目 | `\zihao{2}\heiti` | 符合 | `meld_cjc_from_dzxb.tex:136` |
| 中文作者 | `\zihao{3}\cjcfangsong` | 符合 | `meld_cjc_from_dzxb.tex:140-141` |
| 中文单位 | `\zihao{6}\songti` | 符合 | `meld_cjc_from_dzxb.tex:144-149` |
| 中文摘要标题 | `\heiti 摘要` | 符合 | `meld_cjc_from_dzxb.tex:157` |
| 中文摘要正文 | 小5号，默认中文主字体为宋体 | 基本符合 | `meld_cjc_from_dzxb.tex:155-158` |
| 中文关键词标题 | `\heiti 关键词` | 符合 | `meld_cjc_from_dzxb.tex:160-162` |
| 中文关键词正文 | 小5号，默认中文主字体为宋体 | 基本符合 | `meld_cjc_from_dzxb.tex:160-162` |
| 中图法分类号标签 | `\heiti 中图法分类号` | 符合 | `meld_cjc_from_dzxb.tex:164` |
| DOI号标签 | `{\heiti DOI号:}` | 符合 | `meld_cjc_from_dzxb.tex:168-170` |
| 英文题目 | `\zihao{4}\bfseries`，西文主字体为 TNR | 符合 | `meld_cjc_from_dzxb.tex:186` |
| 英文作者 | `\zihao{5}`，西文主字体为 TNR | 符合 | `meld_cjc_from_dzxb.tex:188` |
| 英文单位 | `\zihao{6}`，西文主字体为 TNR | 符合 | `meld_cjc_from_dzxb.tex:190-191` |
| Abstract | `\zihao{5}`，西文主字体为 TNR | 符合 | `meld_cjc_from_dzxb.tex:195-201` |
| Keywords | `\zihao{5}`，西文主字体为 TNR | 符合 | `meld_cjc_from_dzxb.tex:200-201` |
| 一级标题 | `\zihao{4}\heiti` | 符合 | `meld_cjc_from_dzxb.tex:79-82` |
| 二级标题 | `\zihao{5}\heiti` | 符合 | `meld_cjc_from_dzxb.tex:83-86` |
| 三级标题 | `\zihao{5}\songti` | 符合 | `meld_cjc_from_dzxb.tex:87-90` |
| 图注 | `\zihao{5-}\songti` | 符合 | `meld_cjc_from_dzxb.tex:74-77` |
| 表题 | `\zihao{5-}\heiti` | 符合 | `meld_cjc_from_dzxb.tex:75-79` |
| 算法关键词 | `IF/THEN/FOR EACH/RETURN` 大写 | 符合 | `meld_cjc_from_dzxb.tex:98-111` |

## 4. 最终 PDF 的实际嵌入字体

对成品 PDF 执行：

```bash
pdffonts /Users/sky2/pr/boshi/meld/cjc_v2/build/meld_cjc_from_dzxb.pdf
```

当前主字体相关结果为：

- `STSongti-SC-Regular`
- `STSongti-SC-Bold`
- `STHeiti`
- `STFangsong`
- `TimesNewRomanPSMT`
- `TimesNewRomanPS-BoldMT`

同时存在的辅助字体：

- `CMR* / CMMI* / CMSY* / CMEX10 / MSBM10`
  - 这些是数学字体，来源于公式排版，通常可接受
- `STSong`
  - 来源于 CJK 正文字体族的内部切换，仍属于宋体家族
- `TimesNewRomanPS-ItalicMT`
  - 来源于正文中将接口/标识符改为斜体后的西文强调

已经确认不存在：

- `Fandol*`
- `DejaVu*`
- `LMSans*`
- `LMMono*`

可复核命令：

```bash
pdffonts build/meld_cjc_from_dzxb.pdf | rg -i 'fandol|dejavu|lmsans|lmmono'
```

## 5. 当前结论

### 5.1 已符合的部分

当前稿件已经对齐模板要求的主干字体规则：

- 中文题目/作者/单位
- 中英文摘要与关键词
- 中英文标题页
- 一级、二级、三级标题
- 图注与表题
- 算法关键词大写风格
- 流程图和数据图的主字体体系

### 5.2 仍有偏差的部分

按“字体要求”本身复核，目前没有发现阻塞性交叉偏差。

仍需单独说明的边角项：

1. 图内保留了少量实验协议名或模型专名，例如 `Time-OOD`、`Family-OOD`、`Qwen3-0.6B`、`GTE-large`。
   - 这些不是字体问题，而是图中文字语言风格问题。
   - 模板要求“图例说明、坐标说明全部用中文或量符号”，当前坐标轴和图例说明已改为中文，但协议名和模型名仍保留专名写法。

2. 成品 PDF 中仍存在 `STSong`。
   - 这不是额外混入的非模板字体，而是 macOS CJK 宋体家族内部字体。
   - 从“宋体/黑体/仿宋/Times”这一模板约束看，可视为符合。

## 6. 建议的下一步

如果目标是“按字体要求收口”，当前版本已经达到可交付状态。

如果目标是“把模板相关语言风格也全部压到最严格”，下一步建议仅处理一项：

1. 将图标题中的 `Time-OOD`、`Family-OOD` 等协议名改成纯中文表述。

## 7. 复核命令

### 7.1 查看模板说明文本

```bash
iconv -f gb18030 -t utf-8 notes/legacy_template_assets/CjC_template_tex.tex | nl -ba | sed -n '84,320p'
```

### 7.2 查看主稿字体绑定

```bash
nl -ba meld_cjc_from_dzxb.tex | sed -n '40,240p'
```

### 7.3 查看最终 PDF 字体

```bash
pdffonts build/meld_cjc_from_dzxb.pdf
pdffonts build/meld_cjc_from_dzxb.pdf | rg -i 'fandol|dejavu|lmsans|lmmono'
pdftotext -layout build/meld_cjc_from_dzxb.pdf - | rg -n 'DOI号|IF |THEN|FOR EACH|RETURN'
```
