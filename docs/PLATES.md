# Support-free one-face band caps

Paint one face at a time; touch up the four 4 mm bridge gaps after removing the cap.
The band cap has the same plate-down orientation and socket as the letter caps.
The retired 3D edge mask and its support evidence remain available in git history.

| Plate | Contents | Time | PLA grams | Supports | Bridge paths |
|---|---|---|---|---|---|
| 00a-band-test | 1 band cap, centered | 16m 39s | 5.15 | 0 | 0 |
| 00-band-masks | 9 band caps, 3 × 3 | 2h 22m 35s | 45.79 | 0 | 0 |

The other 12 letter/number/dot plates retain their existing inventory and checks.
Their times and grams are recorded in `out/checks/plates/summary.json`.

Native `.gcode.3mf` files use installed OrcaSlicer 2.5.2 GUI **Export plate sliced file**
on isolated X display :96, with a sanitized data directory. Archives are untouched.
Audits check CRC, embedded G-code MD5, AD5X model ID, PLA, explicit T0 only,
object inventory, thumbnails, bed bounds, no supports or bridges, and matching
physical motions against the CLI slices bound to current STL hashes.

T0 targets physical filament slot 1. Actual loaded slot and printer import are
unverified because this task does not contact the printer. Preview color does not
verify loaded filament. Reopen changed projects in OrcaSlicer before using them.

Previews: `out/preview/plates/band-on-block.png`, `00a-band-test.png`,
`00-band-masks.png`, both `*-native.png` files, and refreshed contact sheets.

Rebuild: `build.py --only band`, `orca/build_plates.py --only NAME`,
`orca/check_plates.py --only NAME`, `orca/check_parts.py --only-band`,
`orca/slice_parts.py --only-band`; then repeat native GUI exports,
`orca/audit_plates.py`, and `orca/render_band.py` before running the tests.

Rollback: restore the baseline git revision b899265 or revert the band-face commits.
A read-only baseline archive is also in ignored `out/checks/tmp/backup-band-face/`.
Shared backlog and .context are outside this worker's allowed write scope.

Native package SHA-256:

- `00a-band-test.gcode.3mf`: `28dd5a9c1e8623ca5151944db23d83a58733bd27c896335ab645f424338b1270`
- `00-band-masks.gcode.3mf`: `a48dc52cb3cc828f16d31e8d1038f043144e712b8cbe8bfdb7c4e1bb1e1c941f`
