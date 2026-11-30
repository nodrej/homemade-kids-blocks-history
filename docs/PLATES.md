# AD5X stencil plates: v4

Start with **00a-band-test.gcode.3mf**, one mask centered at X=110, Y=110.
The nine-mask **00-band-masks.gcode.3mf** is the later batch. Both are native
OrcaSlicer GUI “Export plate sliced file” outputs, preserved without repacking.
The other 12 plates are editable cap projects, with their prior support-free slices.
No printer was contacted. Physical slot 1, loaded PLA/color, printer import,
fit, paint sealing, support release and edge straightness remain physical checks.

**Readiness hold:** the latest owner request literally requires zero Bridge and
Overhang-wall paths on the skirt's first layers. Bridges are zero, but Orca labels
113 segments per mask “Overhang wall” there. Measured support coverage passes;
the literal zero-Overhang requirement does not. Do not treat the packages as an
accepted pilot until the owner/manager accepts the coverage evidence or this is
resolved. Overhang detection remains enabled; its labels were not suppressed.

## One design and painting

`out/stl/band.stl` is the only band design: exactly one 3.0 mm wide connector
at offset 0 on each of four edges. The owner touches up the four covered spots
by hand. Use the mask on the top, bottom, then two sides. There is no A/B pair.
There are 105 unique stencil designs (104 caps + band); the fit coupon is separate.
The 14 plates contain 114 physical pieces (pilot + nine masks + 104 caps).

Wood-top coordinates: solid 39.04 mm square plug Z=0..4.0; sharp wood-contact
face and outer edge. Closed skirt: inner opening 50.6 mm, 0.7 mm per-side
clearance, 1.6 mm wall, Z=-5.08..-15.08. Roof underside Z=2.4, top Z=4.0.
Legs are 2.4 mm thick, inner faces 1.0 mm clear of the side paint band.
One solid per mask. Outside label **BAND**, engraved 0.6 mm deep, strokes
>=0.6 mm, retaining >=1.0 mm wall. Cap clearance stays 0.8 mm.

## Orientation and settings

Upside down: plug top and connector roofs on the bed; wood-contact plug face
finishes upward at print Z=4.0. Skirt starts geometrically at print Z=9.08.
The skirt inner paint edge sits above the support interface and needs careful
support removal and a physical straightness/sealing test. Geometry is preserved.
Two real-slice comparisons and printcheck reports are in `out/checks/band-v4/`:

| Orientation | Time | PLA grams | Support + interface % | Bridge % |
|---|---:|---:|---:|---:|
| Upside down, selected | 39m 14s | 15.89 | 23.40338 | 0 |
| Right side up | 51m 50s | 23.35 | 51.43548 | 0.91704 |

AD5X 0.4 mm nozzle, white PLA metadata, textured PEI, T0 only -> intended
physical slot 1. No actual slot/material verification was possible without
contacting the printer. 0.16 mm layers, 0.20 mm first layer, three walls,
100% rectilinear infill for masks, 40 mm/s outer wall, 215/210 C nozzle,
60 C bed. No model brim; one global skirt, 3 mm away.

## Support under the entire skirt

Both mask plates use normal(auto), **grid style**, rectilinear-grid base
pattern at **1.2 mm** spacing, **1.5 mm support expansion**, build-plate only,
40-degree threshold, **0.1 mm XY distance**, **three solid top interface layers
(spacing 0)** and **0.16 mm top Z distance**. All caps retain support OFF.

`orca/audit_supports.py` measures the actual exported G-code, sampling the
whole 1.6 mm skirt width every 0.4 mm and each side every ~0.5 mm, including
corners. Distance includes extrusion width. Existing legs carry the four
connector locations; they correctly replace interface material there.

For every mask in both plates:
- Interface reaches print Z=9.0, with three layers at Z=8.45, 8.725, 9.0.
- Maximum inner-edge gap away from connectors: **0.000 mm** (interface covers it).
- Maximum uncovered distance across the sampled skirt footprint, including
  connector locations carried by the legs: **0.300001 mm**, within 0.5 mm.
- Base radial material span: **at least 7.0 mm** at every checked side section,
  including connector sections where the roof on the bed carries the base.
  Grid and an expanded connected ring provide a broad footprint under the
  ~9 mm tall support; this is geometric stability evidence, not a physical
  adhesion or wobble test.
- Skirt first layers inspected: Z=9.16, 9.32, 9.48. **0 Bridge segments**;
  **113 Overhang-wall segments / 19.50904 mm filament per mask**, all at
  Z=9.32. Nine-mask total: **1017 / 175.58136 mm filament**.
  These are supported by the measured interface below, but the literal
  requested zero-Overhang-path criterion is **not passed**.

The coverage checks do not prove edge straightness after support removal.
The solid interface may grip the thin skirt strongly: remove carefully and
inspect the inner paint edge on the single test before printing nine masks.

## Real plate estimates

Support percentages are positive extrusion shares (body + interface), not
support mass percentages. Estimates include explicit T0 selection.

| Plate | Pieces | Time | PLA grams | Support % | Bridge % | Overhang wall % |
|---|---:|---:|---:|---:|---:|---:|
| 00a-band-test | 1 | 0h 39m 14s | 15.89 | 23.40338 | 0.00000 | 0.36733 |
| 00-band-masks | 9 | 5h 40m 42s | 142.38 | 23.52406 | 0.00000 | 0.36857 |
| 01-upper-A-I | 9 | 2h 31m 44s | 55.00 | 0.00000 | 0.00000 | 0.01213 |
| 02-upper-J-R | 9 | 2h 32m 36s | 54.86 | 0.00000 | 0.00000 | 0.02025 |
| 03-upper-S-Z | 8 | 2h 14m 46s | 48.90 | 0.00000 | 0.00000 | 0.02251 |
| 04-lower-a-i | 9 | 2h 30m 37s | 55.84 | 0.00000 | 0.00000 | 0.05767 |
| 05-lower-j-r | 9 | 2h 30m 22s | 55.89 | 0.00000 | 0.00000 | 0.07617 |
| 06-lower-s-z | 8 | 2h 13m 09s | 49.75 | 0.00000 | 0.00000 | 0.04311 |
| 07-number-01-09 | 9 | 2h 31m 41s | 56.55 | 0.00000 | 0.00000 | 0.14708 |
| 08-number-10-18 | 9 | 2h 36m 43s | 55.15 | 0.00000 | 0.00000 | 0.06504 |
| 09-number-19-26 | 8 | 2h 22m 34s | 48.09 | 0.00000 | 0.00000 | 0.13541 |
| 10-dots-01-09 | 9 | 2h 38m 33s | 56.98 | 0.00000 | 0.00000 | 0.29701 |
| 11-dots-10-18 | 9 | 2h 58m 53s | 54.11 | 0.00000 | 0.00000 | 0.35862 |
| 12-dots-19-26 | 8 | 2h 53m 10s | 47.32 | 0.00000 | 0.00000 | 0.32035 |

Mask centers: pilot [110,110]; batch X=46/110/174 and Y=174/110/46 on a
220 mm bed. Actual extrusion-width bounds include expanded support bases
and skirt and stay clear of the reserved startup purge strip at Y=219.6..220.
Caps and their plate numbering remain unchanged.

## Native exports, audits, and previews

Both packages are exported in installed OrcaSlicer 2.5.2 on isolated X
screen :96, using an isolated sanitized data directory. Native ZIP contents
are untouched. `orca/audit_plates.py` validates CRC, G-code MD5, AD5X ID,
PLA, T0 only, object counts, thumbnails, empty connection fields, bed bounds,
support settings, and matching physical motions against the CLI slices of
current STL hashes. `orca/audit_supports.py` records coverage and the
explicit failed literal zero-Overhang condition. Local audits do not prove
printer import or the physical filament slot.

Previews in `out/preview/plates/`:
- `band-v4-on-block.png`: actual CAD fitted to a 49.2 mm block.
- `00a-band-test.png`, `00-band-masks.png`: exact STL plate arrangements.
- `00a-band-test-native.png`, `00-band-masks-native.png`: native package thumbnails.
- `00a-band-test-supports.png`, `00-band-masks-supports.png`: native toolpaths.
- `00a-band-test-skirt-support-detail.png`: actual base and solid interface
  close-up. Orange = inner paint line, blue = outside skirt, green = support;
  cream = existing model material, including the four connector legs.

Contact sheets are refreshed. Superseded A/B STLs, previews and checks are removed.
Historical print-report entries below v4 describe earlier versions only.

Native package SHA-256 values:

- `00a-band-test.gcode.3mf`: `369e7f5aacfd58b1396ed80f3b48769c95e187d58987d12022b3a1888970b6dc`
- `00-band-masks.gcode.3mf`: `1f14da1261f5e525341f15cde6410b1ceba42ad0e7e4bd5109138179d93286ab`

## Rebuild and rollback

Use the existing CAD virtual environment; no dependencies were installed.
Run `build.py --only band`, `orca/build_plates.py --only 00a-band-test`,
`orca/build_plates.py --only 00-band-masks`, `orca/compare_band.py`,
`orca/check_plates.py --only NAME`, `orca/check_parts.py --only-band`, and
`orca/slice_parts.py --only-band`. Native packages must then be re-exported
from the GUI, followed by `orca/audit_plates.py`, `orca/render_band.py`,
`orca/render_supports.py`, and `~/.venvs/cad/bin/python -m pytest -q tests`.

Undo v4 by reverting its commits to baseline **a49284e**. A read-only baseline
archive was also extracted in ignored `out/checks/tmp/v4-backup/` before edits.
Reopen replaced projects in OrcaSlicer. Shared backlog and .context were not
edited because they are outside this bounded worker's allowed files.
