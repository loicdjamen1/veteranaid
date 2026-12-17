# DFD generator

The DFDs are drawn from one model so the draw.io file, the SVG images and the flow catalog always match.

- `pages.py`: the diagrams (nodes, trust boundaries, flows). Edit this file to change a DFD.
- `model.py`: renders draw.io and SVG.
- `build.py`: writes `../../dfd.drawio`, `../*.svg` and `../flows.md`.

Run from the repo root: `python3 docs/architecture/dfd/generator/build.py docs/architecture/dfd`

Docs tooling only. No application code. Python 3 standard library; `cairosvg` is optional (PNG previews).
