# Technical notes

## Setup

Python 3.11 or newer:

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

The plate scripts in `orca/` also need [OrcaSlicer](https://github.com/SoftFever/OrcaSlicer)
on your PATH (or set `ORCA_SLICER=/path/to/orca-slicer`).

## Customizing

Everything starts in [`cad/params.py`](../cad/params.py). Values are in millimeters.

| Parameter | Default | What it does |
|---|---|---|
| `BLOCK_MM` | 49.2 | Measured size of your blocks (sold as 2", these measured 1 15/16") |
| `CLEARANCE_MM` | 0.8 | Room per side between stencil rim and painted block. Print the fit test to choose |
| `BAND_MM` | 5.08 | Width of the colored border (1/5") |
| `DESIGN_MM` | 35 | Square area the letters, numbers and dots must fit inside |
| `BRIDGE_MM` | 1.6 | Width of the bridges holding the middles of letters like A, B, O |
| `BAND_BRIDGE_MM` | 4.0 | Width of the four bridges on the border stencil |
| `PLATE_MM` / `SKIRT_MM` / `WALL_MM` | 1.2 / 6 / 1.6 | Stencil plate thickness, rim height, rim wall |
| `BEVEL_MM` | 0.4 | Bevel on the painting side of every opening |
| `MIN_WEB_MM` | 1.0 | Thinnest plastic allowed anywhere in a stencil |

The stencil font is set in `cad/geometry.py` (`FONT`). Any TTF works; pick one with thick strokes.

Then rebuild and check:

```sh
python build.py                # every STL, preview and the contact sheet
python -m pytest -q tests      # dimensions, connectivity, labels, plate layouts
```

## How the stencils are built

- `cad/letters.py`, `cad/numbers.py` and `cad/dots.py` make flat 2D outlines (Shapely).
  Letters share one scale per set, so all capitals are the same height and lowercase keeps
  true proportions.
- Every enclosed counter (the middle of an A, B, O ...) gets a full-width bridge strip, so no
  piece can fall out. Tests check every stencil is one connected solid.
- `cad/geometry.py` turns an outline into a cap: beveled plate, rim and engraved rim label.
  The plate is mirrored because the stencil prints face-down and is flipped onto the block.
- `cad/band.py` builds the border stencil: a ring opening with four bridges (`BAND_BRIDGE_MM` wide).
- `cad/fit_test.py` makes five fit rings (0.2-0.6 mm per side) and a bridge-strength strip.

## Outputs

| Path | Contents |
|---|---|
| `out/stl/<id>.stl` | One stencil, centered, sitting on Z=0 in print orientation |
| `out/preview/<id>.png` | Top-down view from the painting side (blue plastic, white opening) |
| `out/preview/contact-sheet.png` | Every design on one sheet |
| `out/manifest.json`, `out/checks/` | Dimensions and slicing results the tests read |
| `orca/fit-test.gcode.3mf` | Printer-ready AD5X fit test (about 24 minutes, 8 g) |
| `plates/` | Plate projects and printer-ready files, see [PLATES.md](PLATES.md) |

## Fit test

Print `orca/fit-test.gcode.3mf` (or slice `orca/fit-test.3mf` for your printer). Paint a block
white, let it dry, then try the five rings. Each tab shows its clearance per side. Pick the
one that slides on without wobbling, add about 0.1-0.2 mm for the border paint, and set
`CLEARANCE_MM`. Never scale the models in the slicer.

## Optional print checks

`orca/check_parts.py`, `orca/check_plates.py`, `orca/slice_parts.py` and `orca/audit_native.py`
use the helper scripts `printcheck.py` and `slicecheck.py` from a separate FDM print-checking
toolkit. Put them in a `.fdm-tools/` folder in the project (or set `FDM_TOOLS=/path/to/scripts`)
if you have them; the stencils build and the main tests run without them.
