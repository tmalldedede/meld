# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a LaTeX research paper repository for "MELD: LLM-based Unknown Malware Detection with Layered Evidence" (USENIX Security 2026 submission). The paper presents a novel malware detection approach using Large Language Models with layered evidence analysis.

## Key Files and Structure

- `main.tex` - Main LaTeX document with paper structure and bibliography
- `chapters/` - Individual chapter files organized by paper sections:
  - `00_abstract.tex` - Abstract
  - `01_introduction.tex` - Introduction
  - `02_related_work.tex` - Related work
  - `03_motivation.tex` - Motivation
  - `04_threat_model.tex` - Threat model
  - `05_method.tex` - MELD methodology
  - `06_dataset.tex` - MELD-DS-448 malware behavior dataset
  - `07_experiments.tex` - Experimental evaluation (current)
  - `07_experiments_legacy.tex` - Previous experiment draft (archive)
  - `08_discussion.tex` - Discussion
  - `09_conclusion.tex` - Conclusion
  - `11_ethics_considerations.tex` - Ethics considerations
  - `12_open_science.tex` - Open science statement
  - `13_appendix.tex` - Appendix
- `styles/` - LaTeX style files:
  - `usenix.sty` - USENIX conference style
  - `latexmkrc` - LaTeX build configuration
- `pdfs/` - Generated PDF figures and visualizations
- `usenixsecurity2026.bib` - Bibliography file

## Build Commands

This is a LaTeX project that requires a LaTeX distribution. Use `latexmk` for compilation:

```bash
# Clean build
latexmk -c

# Build PDF
latexmk -pdf main.tex

# Continuous compilation (watch mode)
latexmk -pvc main.tex

# Clean auxiliary files
latexmk -CA
```

## Architecture Notes

The paper follows a standard USENIX Security conference format:
- Two-column layout
- Uses `subfiles` package for modular chapter organization
- Includes custom LaTeX packages for algorithms, pseudocode, and code listings
- Bibliography managed with BibTeX using `unsrt` style
- All figures and tables should follow USENIX formatting guidelines

## Development Workflow

1. Edit individual chapter files in the `chapters/` directory
2. Ensure all LaTeX commands compile without errors
3. Check that all citations reference entries in `usenixsecurity2026.bib`
4. Verify all figures in `pdfs/` are properly referenced and captioned
5. Use the build commands to generate the final PDF

## Important Considerations

- The paper uses Chinese comments and content in some sections
- Bibliography entries should follow academic standards
- All figures must be properly formatted and cited
- USENIX has specific formatting requirements for abstracts, sections, and references
