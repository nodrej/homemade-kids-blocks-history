# Validation and remaining hands-on checks

The set contains 107 STL files. All are valid, watertight, one connected
component, centered in XY and resting on Z=0. The cap socket is measured from
the CAD cross-section. Planar checks cover every opening, material neck,
bridge width and dot count. See `out/checks/pytest.txt` for the 241 checks.

`out/checks/*-orientation.txt` contains the shared printcheck results for every
part. All caps and the ring pass in their supplied orientation without
warnings. A/B masks have no failure, but their long spans require supports.
Their functional surfaces were preserved; no unsupported floating starts are
being recommended.

`out/checks/part-slices.json` records an actual Orca CLI slice for each STL,
including the per-object extrusion type percentages and slice metadata. All
105 caps/ring slices have zero bridge, overhang-wall and support extrusion.
Both mask slices use normal bed-only supports. Bridge paths at their support
interfaces and small overhang paths at support gaps remain: they need a
physical trial and support-removal check before batch printing. The upward
wood-contact plug face is kept off support interfaces.

The AD5X fit package was exported with OrcaSlicer 2.5.2's GUI **Export plate
sliced file**, unchanged. A temporary isolated X display was used because
the desktop's Wayland input automation cannot operate these custom controls.
No system packages were installed, no printer was contacted, and no print
was started. The temporary virtual-display tools are not build dependencies.

`orca/audit_native.py` checks ZIP CRC, G-code MD5, AD5X model ID, PLA metadata,
bed bounds, ring dimensions, T0-only selection, thumbnails, empty connection
fields and the actual native G-code's extrusion types. It extracts the native
thumbnail separately without modifying the package. See
`out/checks/native-audit.json`: 231 seconds, 1.20 g, no bridge/overhang/support.
It is locally validated, not an actual printer-import test.

The shared `slicecheck.py` succeeds on `orca/fit-test.3mf`. It was also run on
the required `.gcode.3mf`; that attempt fails with "input model ... can not be
parsed" because the native export contains sliced paths rather than a
resliceable model. The failure is preserved in
`out/checks/fit-native-slicecheck.txt`. The direct native G-code audit supplies
the checks that tool cannot perform on this format.

Tool 0 is intended for IFS physical slot 1. Only the tool command and metadata
were verified here; the loaded spool, actual color and physical slot must be
verified at print time. Do not infer them from the white thumbnail.

Remaining checks: print the fit ring and try real painted blocks in both
axes; then trial one bridged letter and both supported band masks. Tune
`CLEARANCE_MM` in CAD if needed. A parameter rebuild refreshes CAD, previews
and the editable project; the native printer package requires a new GUI
export afterward. This manual native-export step is intentional to follow
the AD5X compatibility requirement in the shared FDM skill.
