# Architecture v2 diagram generator

One model produces the draw.io source, the SVG and the PNG preview of every v2 diagram, so they cannot drift apart.

| File | Purpose |
| --- | --- |
| `model.py` | Page model, label placement, SVG and draw.io writers, palette (presentation standard) |
| `pages.py` | The five data flow diagram pages: L0, L1, L2-AI, L2-UPLOAD, L2-LOG |
| `build.py` | Writes `../dfd-v2.drawio`, `../dfd/*.svg`, `../dfd/*.png` and `../flows-v2.md` |
| `runtime.py` | Writes `../runtime-v2.drawio`, `../runtime-v2.svg` and `../runtime-v2.png` |
| `trace.py` | Checks that every FR, NFR, SR, HD and ADR appears on a v2 artifact and writes section 9 of `../architecture-v2.md` |

```sh
pip install cairosvg
python3 docs/architecture/v2/generator/build.py
python3 docs/architecture/v2/generator/runtime.py
python3 docs/architecture/v2/generator/trace.py   # fails if any ID is missing
```

Every flow must carry a classification; `build.py` stops if one is missing. After editing a diagram in draw.io, copy the change back into `pages.py` or `runtime.py`, or the next build will overwrite it.
