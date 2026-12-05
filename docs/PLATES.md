# Print plates

Ready-made plates for a **Flashforge AD5X** (220 mm bed, 0.4 mm nozzle, PLA, textured PEI).
Each stencil is about 54 mm square, so nine fit on a plate. Everything prints plate-down,
exactly as exported, with **no supports and no bridges**.

| Plate | What's on it |
|---|---|
| `00a-band-test` | One border stencil (quick fit check, about 17 minutes) |
| `00-band-masks` | Nine border stencils |
| `01`-`03` | Uppercase A-I, J-R, S-Z |
| `04`-`06` | Lowercase a-i, j-r, s-z |
| `07`-`09` | Numbers 1-9, 10-18, 19-26 |
| `10`-`12` | Dots 1-9, 10-18, 19-26 |

Stencils on each plate run left to right, back row to front row. Eight-stencil plates leave
the front-right spot empty.

## Files

- `plates/NAME.gcode.3mf`: printer-ready AD5X file with thumbnail and time/filament estimate.
  It is set up for white PLA on tool 0 (filament slot 1). Check which filament is loaded before printing.
- `plates/NAME.3mf`: editable OrcaSlicer project. **Using another printer?** Open this,
  switch to your printer profile, and slice. The settings below carry over.
- `plates/manifest.json`: which stencil sits where on each plate.

## Settings used

0.16 mm layers (0.20 mm first layer), three walls, 210 °C nozzle (215 °C first layer), 60 °C bed,
40 mm/s outer walls for clean stencil edges, one skirt, no brim, supports off.

## Times and filament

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

## Rebuilding

After changing `cad/params.py`, run `python build.py`, then `python orca/build_plates.py` to
rebuild the editable projects. Open each project in OrcaSlicer, slice it, and use
**Export plate sliced file** to make a new printer-ready `.gcode.3mf`.
