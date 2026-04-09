# CJC LaTeX Workspace

This directory contains the Chinese Journal of Computers manuscript workspace for MELD.

## Build

The default entry file is `meld_cjc_from_dzxb.tex`.

```bash
make
```

The generated PDF and auxiliary files are written to `build/`.

Useful targets:

```bash
make clean
make distclean
```

## Layout

- `meld_cjc_from_dzxb.tex`: main manuscript entry.
- `sections/`: section bodies included by the main entry.
- `figures/`: committed figure assets used by the manuscript.
- `source/`: editable figure source files.
- `references_numeric.tex`: manually maintained bibliography list for the CJC version.
- `notes/`: review notes and venue guidance that do not participate in compilation.
- `notes/legacy_template_assets/`: archived historical sample-template assets that are not used by the main manuscript build.

## Notes

- `CjC.cls`, `captionhack.sty`, and `picins.sty` stay at the repository root because the current build depends on them.
- Historical sample-template assets have been moved under `notes/legacy_template_assets/`; they are kept only for reference and do not participate in the main manuscript build.
- The nested directory `figures_v2/figures_v2/` is redundant; the main manuscript only uses files directly under `figures_v2/`.
