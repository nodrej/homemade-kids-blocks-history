# AD5X stencil plates

Print **00-band-masks.gcode.3mf first**: 5 band-A and 4 band-B masks, 3 h 50 min 39 sec, 85.06 g. This is the only printer-ready package. The other 12 `.3mf` files are editable projects awaiting the band-mask trial and later native exports. No printer was contacted.

All 113 physical pieces are arranged on 13 plates: 9 masks and 104 caps. Caps remain plate-down exactly as exported; their mirrored lettering is intentional and reads correctly when flipped onto the wood. Sort each cap plate left to right, back row to front row. Eight-cap plates leave the front-right position empty.

## Estimates from the real slices

Times include the explicit T0 slot selection. Support includes support interfaces. Percentages use the shared slicecheck positive-extrusion accounting by line type, rather than percentages of elapsed time or weighed support mass. Bridge includes internal bridges (zero on these plates).

| Plate | Pieces | Time | PLA grams | Support % | Bridge % | Overhang wall % |
|---|---:|---:|---:|---:|---:|---:|
| 00-band-masks | 9 | 3h 50m 39s | 85.06 | 48.02 | 2.05 | 1.006 |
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

Whole-set estimate: **34 h 25 min, 723.50 g PLA**. Actual warm-up, adhesion and support removal can differ.

## Settings and fit on the bed

AD5X, 0.4 mm nozzle, white PLA, textured PEI; tool 0 explicitly selects intended physical slot 1. Actual loaded material, color and physical slot were not read or confirmed because this task forbids contacting the printer. Confirm slot 1 on the printer before extrusion.

The inherited PLA fit settings use 0.16 mm layers (0.20 mm first layer), three walls, 215 C first-layer / 210 C later nozzle temperatures and a 60 C bed. Outer walls run at 40 mm/s for the fine labels and stencil edges. Broad, low parts use no brim and one skirt 3 mm away; neither part CAD nor STL orientation was changed.

Centers are X=46/110/174 mm and Y=174/110/46 mm on the 220 mm bed. Nominal 54 mm masks leave 10 mm between bodies. Tests reserve 4.5 mm around each body for skirt/support feet and still find no overlap or bed collision. Actual G-code footprints, including support and skirt widths, are separately bounded in each metrics file. The supplied startup purge line at X=50..200, Y=219.6..220 stays above all arranged parts and skirts. There is no prime tower.

## Supports and remaining warnings

Caps have supports disabled in every project, no support or bridge paths in their real slices, and less than 0.5% overhang-wall extrusion. Remaining tiny overhang paths are the bed-side bevels and shallow engraved ID roofs; per-object path heights and counts are recorded in the metrics files.

Band masks use normal automatic supports from the bed only, 40-degree threshold, 0.30 mm XY clearance, 0.16 mm top gap and three top interface layers. Supports reach only the hidden plug/collar undersides; the upward wood-contact faces remain untouched. Actual support interfaces finish at Z=9.8 mm, below the hidden collar spans. Supported center bridges occur at Z=2.92 mm. Overhang paths occur at the support gap and shallow label roofs, up to Z=13.64 mm.

**The pilot intentionally retains a slicecheck warning:** about 48.02% support/interface extrusion and 1.006% overhang-wall extrusion, above the general 0.5% guideline. The shared tool returns status 1 for these warnings; it successfully slices the plate. The acceptance script checks that supports exist only on the pilot, maps every special path to a mask, and audits the native motion against the checked slice. All orientation checks report zero FAIL; bridge warnings for the masks are resolved by these supports.

The nine-mask pilot is the requested trial rather than a proven support-removal result. Let it cool, remove all supports, then check the hidden surfaces, intact arches and painted-block fit before printing the caps. Do not change CAD merely to hide this warning. Existing older README dimensions and fit guidance predate the current 0.8 mm per-side clearance; these plates copy the current exported meshes unchanged.

## Native pilot audit and previews

The pilot was sliced in OrcaSlicer 2.5.2 on isolated X display :94, then saved with **Export plate sliced file**. The resulting ZIP is untouched. The isolated GUI needs the installed Flashforge model definition so its native metadata contains `Flashforge-AD5X`. A distinct printer preset name, `Flashforge AD5X 0.4 nozzle - Slot 1`, preserves the explicit T0 startup command when the GUI reloads the project; its process compatibility list includes that name.

`orca/audit_plates.py` verifies ZIP CRC, embedded G-code MD5, AD5X model ID, a single white PLA material, T0-only selection, all nine unskipped mask objects, native PNG thumbnails, estimates, textured PEI and empty connection fields. Every physical movement/extrusion command matches the CLI slice of the current unchanged STL geometry. It also checks extrusion-width bed bounds and per-mask support/bridge heights. Local validation does not prove physical printer import or slot loading.

Native SHA-256: `8555058fb9f7fae04599caeb92b6bd14fa351cf62d7a26c87b3ee00727575d0d`.

`out/preview/plates/NN-*.png` are accurate top-down model silhouettes of each arranged STL plate: white is plastic, dark is bed/openings and the orange strip marks the reserved startup purge area. They do not depict generated supports. Mirrored lettering shows the actual print orientation. All 13 were viewed in `contact-sheet.png`; the native pilot thumbnail was extracted unchanged as `00-band-masks-native.png` and viewed separately.

## Rebuild, checks and undo

Run from the project root:

```sh
~/.venvs/cad/bin/python orca/build_plates.py
~/.venvs/cad/bin/python orca/check_plates.py
# Export plate 00 with the native Orca GUI; never assemble its printer ZIP.
~/.venvs/cad/bin/python orca/audit_plates.py
~/.venvs/cad/bin/python -m pytest -q tests
```

The generator/check/audit code uses Python standard-library orchestration and the existing shared FDM tools. Check logs, per-object path evidence and measured estimates live under `out/checks/plates/`; bulky CLI sliced copies and isolated GUI settings are ignored by git and are never printer deliverables. `tests/test_plates.py` checks the actual archived meshes against the unchanged STLs, inventory, ordering, support policy, spacing, bed margins, slice provenance and native audit.

Undo: revert the plate commits to remove these added projects, scripts, evidence and previews and restore `.gitignore`. The pre-task snapshot is commit `8af339e`; no CAD, existing STLs, fit packages, shared backlog or printer state was changed. Preserve the native pilot before rebuilding or removing these additions if you want to keep it for reprints.
