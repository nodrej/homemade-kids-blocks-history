# AD5X stencil plates

Print **00-band-masks.gcode.3mf first**: 5 BAND A and 4 BAND B v3 masks,
**6 h 33 min 14 sec, 142.35 g PLA**. This is the only printer-ready package.
The other 12 `.3mf` files are editable cap projects awaiting the mask trial
and later native exports. No printer was contacted.

All 113 physical pieces occupy 13 plates: 9 masks and 104 caps. Caps retain
their geometry, orientation and support-free settings. Their mirrored
lettering reads correctly after flipping onto the wood. Sort cap plates
left to right, back row to front row; eight-cap plates leave front-right empty.

## Geometry and painting

Functional coordinates put the wood top at Z=0, with the block below it.
The solid plug is 39.04 mm square and Z=0..4.0. Its wood face and outer edge
are sharp. The closed skirt has a 50.6 mm square opening (0.7 mm per-side
clearance), 1.6 mm walls, and extends from Z=-5.08 to -15.08. Its sharp top
inner edge defines the side-face band. Cap clearance remains 0.8 mm per side.

Arms are 3 mm wide; roofs run from the plug across the band at Z=2.4..4.0.
Straight 2.4 mm radial legs have their inner faces 1.0 mm outside the wood
side and join the skirt at Z=-5.08. Each mask is one solid. Outside skirt
labels BAND A / BAND B are engraved 0.6 mm deep with strokes at least 0.6 mm,
retaining at least 1.0 mm wall.

Manager correction: A has 12 arms at -16, 0, +16 mm on every side; B has
8 arms at -8, +8 mm. Their roof shadows do not overlap, so B exposes the
spots covered by A. The earlier B +/-22 offsets and 12-arm B requirement
were withdrawn. Paint the top, bottom, then two side placements; use both
variants to fill arm shadows. Trial this sequence on a dry white-painted
block before the full set. Paint sealing and the 0.7 mm fit remain physical checks.

## Orientation comparison: actual slices

Both orientations were checked with printcheck and real OrcaSlicer slices.
Comparison projects, section meshes, reports and source hashes live under
`out/checks/band-v3/`; reproduce with `orca/compare_band.py`.
Support percentages below include body and interface, measured by positive
extrusion rather than elapsed time or weighed support mass.

| Variant | Orientation | Time | PLA g | Support % | Bridge % |
|---|---|---:|---:|---:|---:|
| A | Upside down, chosen | 46m 38s | 16.07 | 20.98829 | 0 |
| B | Upside down, chosen | 42m 38s | 15.65 | 19.96066 | 0 |
| A | Right side up | 57m 06s | 20.58 | 42.49493 | 0.90118 |
| B | Right side up | 51m 15s | 19.28 | 40.83314 | 1.00736 |

**Chosen: upside down**, plug top and roofs on the bed. The wood-contact
plug face finishes upward at print Z=4, without supports on it. The skirt
starts at print Z=9.08 and is supported from the bed. Both final orientations
have zero printcheck FAILs. Its geometry-only warnings cover B's long skirt
span and shallow label roofs; the actual supported slices have no bridge
paths. Right side up puts a large supported start beneath the functional
plug face, as printcheck flags, and uses substantially more support.
The geometry was preserved for function throughout.

The skirt's top inner mask edge is on its supported underside in the chosen
orientation. The interface should release cleanly but can leave marks on
that edge: remove supports carefully and inspect/test the band line before
painting. The plug wood face is a flat solid-infill top surface, not a bed
imprint. Neither orientation makes both masking faces bed surfaces.

## Real plate estimates

Times include explicit T0 selection. Support includes interface. Bridge
includes internal bridges. Per-object path heights and counts are recorded
in `out/checks/plates/`.

| Plate | Pieces | Time | PLA grams | Support % | Bridge % | Overhang wall % |
|---|---:|---:|---:|---:|---:|---:|
| 00-band-masks | 9 | 6h 33m 14s | 142.35 | 20.92578 | 0.00 | 0.29934 |
| 01-upper-A-I | 9 | 2h 31m 44s | 55.00 | 0.00 | 0.00 | 0.012 |
| 02-upper-J-R | 9 | 2h 32m 36s | 54.86 | 0.00 | 0.00 | 0.020 |
| 03-upper-S-Z | 8 | 2h 14m 46s | 48.90 | 0.00 | 0.00 | 0.023 |
| 04-lower-a-i | 9 | 2h 30m 37s | 55.84 | 0.00 | 0.00 | 0.058 |
| 05-lower-j-r | 9 | 2h 30m 22s | 55.89 | 0.00 | 0.00 | 0.076 |
| 06-lower-s-z | 8 | 2h 13m 09s | 49.75 | 0.00 | 0.00 | 0.043 |
| 07-number-01-09 | 9 | 2h 31m 41s | 56.55 | 0.00 | 0.00 | 0.147 |
| 08-number-10-18 | 9 | 2h 36m 43s | 55.15 | 0.00 | 0.00 | 0.065 |
| 09-number-19-26 | 8 | 2h 22m 34s | 48.09 | 0.00 | 0.00 | 0.135 |
| 10-dots-01-09 | 9 | 2h 38m 33s | 56.98 | 0.00 | 0.00 | 0.297 |
| 11-dots-10-18 | 9 | 2h 58m 53s | 54.11 | 0.00 | 0.00 | 0.359 |
| 12-dots-19-26 | 8 | 2h 53m 10s | 47.32 | 0.00 | 0.00 | 0.320 |


Whole-set estimate: **37 h 8 min 2 sec, 780.79 g PLA**. Actual warm-up and
adhesion can differ.

## Settings and bed bounds

AD5X, 0.4 mm nozzle, white PLA metadata, textured PEI. T0 explicitly selects
intended physical slot 1. Actual loaded material, color and slot were not
read or confirmed because contacting the printer is forbidden for this task.
Confirm physical slot 1 and the material before extrusion.

0.16 mm layers, 0.20 mm first layer, three walls, 215 C first-layer / 210 C
later nozzle temperature, 60 C bed, 40 mm/s outer walls, no brim and a single
skirt 3 mm away. Plate 00 uses 100% rectilinear infill. Supports are ON only
for masks: normal(auto), build-plate only, 40-degree threshold, 0.3 mm XY
separation, three interface layers with 0.3 mm spacing, 0.16 mm top Z gap.
No support blockers or altered functional geometry were needed. All cap
plates retain supports OFF and their prior slices.

Centers are X=46/110/174 mm and Y=174/110/46 mm on the 220 mm bed. Masks
span 56 mm, leaving 8 mm between body boxes. Normal-support bases flare
outside the skirt; actual extrusion-width bounds, including those bases
and the global skirt, are audited against the bed and reserved purge strip.
The startup purge line is X=50..200, Y=219.6..220; no prime tower.

Actual support starts on the bed at Z=0.2 and its interface ends at Z=9.0,
below the skirt. Support stays clear of the plug wood face and never runs
alongside the skirt inner face. Every mask has support and interface paths.
There are no unsupported floating starts in the supplied orientation and
no external or internal bridge paths in the final plate. The remaining
0.29934% overhang-wall extrusion is confined to skirt first layers and the
shallow label roofs, at print Z=9.32..16.20; every object's counts and heights
are retained. The shared slicecheck WARNs are expected support usage, not
slice failure. All caps remain below 0.5% overhang-wall extrusion.

## Native pilot audit and previews

The pilot was sliced in OrcaSlicer 2.5.2 on isolated X display :95 and saved
with **Export plate sliced file**. The resulting ZIP is untouched. A fresh
isolated data directory enables the installed Flashforge AD5X model and PLA
preset. The distinct printer name `Flashforge AD5X 0.4 nozzle - Slot 1`
preserves the explicit T0 command, and the process compatibility list
includes that name.

`orca/audit_plates.py` verifies ZIP CRC, embedded G-code MD5, AD5X model ID,
white PLA material, T0-only selection, nine unskipped objects (5 A, 4 B),
native thumbnails, estimates, PEI bed, support settings, empty connection
fields and actual extrusion-width bounds. Every physical motion command
matches the CLI slice of the current STLs. Support contact heights are
checked per mask. Local validation does not prove physical printer import,
loaded filament selection, fit, sealing or support removal.

Native SHA-256: `adf3a6a662ce136d4e9bfa6f2852119b09fdb1751307dab4c111bfa8b067ff4a`.

Viewed previews:
- `out/preview/plates/band-v3-on-block.png`: actual CAD on 49.2 mm blocks;
  orange marks both exposed paint bands, blue is the mask.
- `out/preview/plates/00-band-masks.png`: exact arranged STL silhouettes.
- `out/preview/plates/00-band-masks-native.png`: unchanged native thumbnail,
  also embedded in the printer package for browsing and reprints.
- `out/preview/plates/00-band-masks-supports.png`: actual native toolpaths,
  full-height projection and Z=9.0 mm support interface. Green is support.

Both established contact sheets were refreshed with the current v3 mask
tiles. Cap preview tiles retain their current geometry.

## Rebuild, checks and undo

Run from the project root:

```sh
~/.venvs/cad/bin/python build.py --only band-A
~/.venvs/cad/bin/python build.py --only band-B
~/.venvs/cad/bin/python orca/build_plates.py --only 00-band-masks
~/.venvs/cad/bin/python orca/compare_band.py
~/.venvs/cad/bin/python orca/check_plates.py --only 00-band-masks
~/.venvs/cad/bin/python orca/check_parts.py --only-band
~/.venvs/cad/bin/python orca/slice_parts.py --only-band
# Export plate 00 with the native Orca GUI; never assemble the printer ZIP.
~/.venvs/cad/bin/python orca/audit_plates.py
~/.venvs/cad/bin/python orca/render_band.py
~/.venvs/cad/bin/python orca/render_supports.py
~/.venvs/cad/bin/python -m pytest -q tests
```

New orchestration uses the Python standard library around the existing CAD,
mesh and preview dependencies and installed shared FDM tools. No packages
were installed. The package was not uploaded. Shared backlog and .context
are outside this worker's allowed paths and were not changed.

Undo: revert the v3 commit to restore the v2 geometry, plate, native package
and evidence. The clean pre-v3 baseline is commit `134392c`. Reopen the
project in Orca after replacing an older copy.
