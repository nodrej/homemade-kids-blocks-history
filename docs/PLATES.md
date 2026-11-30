# AD5X stencil plates

Print **00-band-masks.gcode.3mf first**: 5 band-A and 4 band-B masks, 3 h 20 min 23 sec, 79.24 g. This is the only printer-ready package. The other 12 `.3mf` files are editable projects awaiting the band-mask trial and later native exports. No printer was contacted.

All 113 physical pieces are arranged on 13 plates: 9 masks and 104 caps. Caps remain plate-down exactly as exported; their mirrored lettering is intentional and reads correctly when flipped onto the wood. Sort each cap plate left to right, back row to front row. Eight-cap plates leave the front-right position empty.

## Estimates from the real slices

Times include the explicit T0 slot selection. Support includes support interfaces. Percentages use the shared slicecheck positive-extrusion accounting by line type, rather than percentages of elapsed time or weighed support mass. Bridge includes internal bridges (zero on these plates).

| Plate | Pieces | Time | PLA grams | Support % | Bridge % | Overhang wall % |
|---|---:|---:|---:|---:|---:|---:|
| 00-band-masks | 9 | 3h 20m 23s | 79.24 | 0.00 | 0.00 | 0.000 |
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

Whole-set estimate: **33 h 55 min, 717.68 g PLA**. Actual warm-up and adhesion can differ.

## Settings and fit on the bed

AD5X, 0.4 mm nozzle, white PLA, textured PEI; tool 0 explicitly selects intended physical slot 1. Actual loaded material, color and physical slot were not read or confirmed because this task forbids contacting the printer. Confirm slot 1 on the printer before extrusion.

The inherited PLA fit settings use 0.16 mm layers (0.20 mm first layer), three walls, 215 C first-layer / 210 C later nozzle temperatures and a 60 C bed. Outer walls run at 40 mm/s for the fine labels and stencil edges. Broad, low parts use no brim and one skirt 3 mm away; caps retain their prior CAD and orientation. V2 masks have a solid 4 mm plug and eight 3 mm arms with individual 2.4 mm legs. The 1 mm side-paint relief transitions over 1 mm in height on both leg faces, keeping the legs 2.4 mm thick. Roofs and plug tops lie on the bed; the wood-contact face finishes facing up. Plate 00 uses 100% rectilinear infill to eliminate internal bridges.

Centers are X=46/110/174 mm and Y=174/110/46 mm on the 220 mm bed. V2 masks span 57.6 mm and leave 6.4 mm between bounding boxes. Tests reserve 3.1 mm around each body for separation; actual global skirt paths and line widths are separately audited for bed bounds. Actual G-code footprints, including skirt widths, are separately bounded in each metrics file. The supplied startup purge line at X=50..200, Y=219.6..220 stays above all arranged parts and skirts. There is no prime tower.

## Supports and remaining warnings

Caps have supports disabled in every project, no support or bridge paths in their real slices, and less than 0.5% overhang-wall extrusion. Remaining tiny overhang paths are the bed-side bevels and shallow engraved ID roofs; per-object path heights and counts are recorded in the metrics files.

V2 band masks have supports OFF. The real plate slice has no support, external bridge, internal bridge, or overhang-wall paths, and slicecheck exits successfully. Every mask orientation check reports zero FAIL and zero WARN. Independent mesh sections check the plug, eight legs, 45-degree relief transition and support beneath successive 0.2 mm layers. A and B arm shadows do not overlap outside the plug. Labels are omitted because the 3 mm legs cannot carry a legible wall ID without introducing bridge roofs; identify A by its arms at +/-9 mm and B by +/-16 mm.

The cancelled supported v1 package is superseded. Trial the new masks on a dry white-painted block before painting the full set. The gripping inner faces retain 0.8 mm per-side clearance; actual grip and paint sealing remain physical checks.

## Native pilot audit and previews

The pilot was sliced in OrcaSlicer 2.5.2 on isolated X display :94, then saved with **Export plate sliced file**. The resulting ZIP is untouched. The isolated GUI needs the installed Flashforge model definition and the matching Flashforge PLA Basic preset enabled so its native metadata contains `Flashforge-AD5X`. A distinct printer preset name, `Flashforge AD5X 0.4 nozzle - Slot 1`, preserves the explicit T0 startup command when the GUI reloads the project; its process compatibility list includes that name.

`orca/audit_plates.py` verifies ZIP CRC, embedded G-code MD5, AD5X model ID, a single white PLA material, T0-only selection, all nine unskipped mask objects, native PNG thumbnails, estimates, textured PEI and empty connection fields. Every physical movement/extrusion command matches the CLI slice of the current v2 STL geometry. It also checks extrusion-width bed bounds and zero support/bridge extrusion in every mask. Local validation does not prove physical printer import or slot loading.

Native SHA-256: `643bac02c6039a12b527f2d47b23ec4c71b9d35ee758dc0b66c0f6bb116cad6d`.

`out/preview/plates/NN-*.png` are accurate top-down model silhouettes of each arranged STL plate: white is plastic, dark is bed/openings and the orange strip marks the reserved startup purge area. They do not depict generated supports. Mirrored lettering shows the actual print orientation. All 13 were viewed in `contact-sheet.png`; the native pilot thumbnail was extracted unchanged as `00-band-masks-native.png` and viewed separately.

## Rebuild, checks and undo

Run from the project root:

```sh
~/.venvs/cad/bin/python build.py --only band-A
~/.venvs/cad/bin/python build.py --only band-B
~/.venvs/cad/bin/python orca/build_plates.py --only 00-band-masks
~/.venvs/cad/bin/python orca/check_plates.py --only 00-band-masks
# Export plate 00 with the native Orca GUI; never assemble its printer ZIP.
~/.venvs/cad/bin/python orca/audit_plates.py
~/.venvs/cad/bin/python -m pytest -q tests
```

The generator/check/audit code uses Python standard-library orchestration and the existing shared FDM tools. Check logs, per-object path evidence and measured estimates live under `out/checks/plates/`; bulky CLI sliced copies and isolated GUI settings are ignored by git and are never printer deliverables. `tests/test_plates.py` checks the actual archived meshes against the unchanged STLs, inventory, ordering, support policy, spacing, bed margins, slice provenance and native audit.

Undo: revert the v2 commit to restore the supported v1 geometry, plate, native package and evidence. The pre-v2 snapshot is commit `d77e50d14fe32cb9024f0a6808ad905320fc3c28`. No printer, shared backlog or .context files were changed.
