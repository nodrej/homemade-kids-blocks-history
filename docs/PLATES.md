# AD5X stencil plates

Paint one face at a time; touch up the four 4 mm bridge gaps after removing the cap.
The band cap has the same plate-down orientation and socket as the letter caps.
The retired 3D edge mask and its support evidence remain available in git history.

| Plate | Contents | Time | PLA grams | Supports | Bridge paths |
|---|---|---|---|---|---|
| 00a-band-test | 1 band cap, centered | 16m 39s | 5.15 | 0 | 0 |
| 00-band-masks | 9 band caps, 3 × 3 | 2h 22m 35s | 45.79 | 0 | 0 |

All 12 letter/number/dot plates also have untouched native printer packages.
Their editable projects, current STLs, orientations and plate layouts are unchanged.
Native export times, grams and hashes are listed below; per-object slice evidence
remains in `out/checks/plates/summary.json`.

Native `.gcode.3mf` files use installed OrcaSlicer 2.5.2 GUI **Export plate sliced file**
on isolated X display :96, with a sanitized data directory. Archives are untouched.
Audits check CRC, embedded G-code MD5, AD5X model ID, PLA, explicit T0 only,
object inventory, thumbnails, bed bounds, no supports or bridges, and matching
physical motions against the CLI slices bound to current STL hashes.
Both package settings and the exported G-code confirm white PLA, 210 °C nozzle
(215 °C first layer), 60 °C bed and Textured PEI Plate. No PETG substitution is used.

For repeat exports, initialize the isolated GUI with the installed **Flashforge
AD5X** printer from Printer Selection, then reopen the unchanged source project.
Installing the printer can replace the loaded process and filament defaults;
reopen the original project before slicing. A missing printer profile produces
an empty native model ID, which the audit rejects. Do not save altered GUI
defaults back into the source project.

On the 1440 × 1000 display :96, open each original project, confirm its title,
slice, choose **Export plate sliced file** and save to `plates/NAME.gcode.3mf`.
Wait for the native save dialog before entering the full output path. Audit each
file with `python orca/audit_plates.py --only NAME` before committing it.
The audit requires the current CLI comparison from `orca/check_plates.py --only NAME`.

T0 targets physical filament slot 1. Actual loaded slot and printer import are
unverified because this task does not contact the printer. Preview color does not
verify loaded filament. Reopen changed projects in OrcaSlicer before using them.

Previews: `out/preview/plates/band-on-block.png`, `00a-band-test.png`,
`00-band-masks.png`, all 14 `*-native.png` files, and `caps-native-contact.png`.
The native PNGs are extracted unchanged from each package.

Rebuild: `build.py --only band`, `orca/build_plates.py --only NAME`,
`orca/check_plates.py --only NAME`, `orca/check_parts.py --only-band`,
`orca/slice_parts.py --only-band`; then repeat native GUI exports,
`orca/audit_plates.py`, and `orca/render_band.py` before running the tests.

Rollback: restore the baseline git revision b899265 or revert the band-face commits.
A read-only baseline archive is also in ignored `out/checks/tmp/backup-band-face/`.
Shared backlog and .context are outside this worker's allowed write scope.
To undo only the cap exports, revert the cap-export commits after `a3b530b`.
The source projects, STLs and layouts require no rollback because they are unchanged.

Native package inventory (all use PLA / T0, zero supports and bridge paths):

| Native package | Objects | Time | PLA grams | SHA-256 |
|---|---:|---|---:|---|
| 00a-band-test.gcode.3mf | 1 | 16m 39s | 5.15 | `28dd5a9c1e8623ca5151944db23d83a58733bd27c896335ab645f424338b1270` |
| 00-band-masks.gcode.3mf | 9 | 2h 22m 35s | 45.79 | `a48dc52cb3cc828f16d31e8d1038f043144e712b8cbe8bfdb7c4e1bb1e1c941f` |
| 01-upper-A-I.gcode.3mf | 9 | 2h 31m 44s | 55.00 | `00d12b59923856cb1fa6de7d9c22cd92a1874820b8ab0608ac4ae4f97008376f` |
| 02-upper-J-R.gcode.3mf | 9 | 2h 32m 36s | 54.86 | `b54fe7eb504f6e928b5bc3ef268e1ca3fcc22b9296dc4ecfc8bc50f7f0708116` |
| 03-upper-S-Z.gcode.3mf | 8 | 2h 14m 46s | 48.90 | `a2ee19e9d8a0e7bd6cdc3dc7c44b3f7647089b5666dd33b47a2a897622a253cf` |
| 04-lower-a-i.gcode.3mf | 9 | 2h 30m 37s | 55.84 | `3d54c38094ae3ed1a1a97ba35a4edfacea97a6db314e2143cd9068c917dcf4b3` |
| 05-lower-j-r.gcode.3mf | 9 | 2h 30m 22s | 55.89 | `c0e960447028ea60c777e61b295ec4a53288b9d27204e5abd64e21e0eeef1420` |
| 06-lower-s-z.gcode.3mf | 8 | 2h 13m 09s | 49.75 | `67ffa109732ee2f146428cf3d4cf2bdbb1dfda97f227e577fb83797cebd8aa01` |
| 07-number-01-09.gcode.3mf | 9 | 2h 31m 41s | 56.55 | `698f789c6fdb3753acd503210a77623d42a4b6387be8600810a195c8f635970b` |
| 08-number-10-18.gcode.3mf | 9 | 2h 36m 43s | 55.15 | `dd6edde387ca807a96e14123a9d9743e26267853d2c4ab503ac9acf2747a84f1` |
| 09-number-19-26.gcode.3mf | 8 | 2h 22m 34s | 48.09 | `0f74044760862efc24e2f07eb0cc419e7ab43febe7fa6b17f5ea415bd44c1adf` |
| 10-dots-01-09.gcode.3mf | 9 | 2h 38m 33s | 56.98 | `7038c3f56ed46af57706dab3402dee4f47c8a012e1dd9a27e26adc57e87cb568` |
| 11-dots-10-18.gcode.3mf | 9 | 2h 58m 53s | 54.11 | `baabfc82040c896f6fccda31f5d5921529d6d10ee97790b16dd0eb69f0e240e7` |
| 12-dots-19-26.gcode.3mf | 8 | 2h 53m 10s | 47.32 | `e3d5f67022f0e6e6715701ec958741da04e2ad87fe4c93d451964416cfe85456` |
