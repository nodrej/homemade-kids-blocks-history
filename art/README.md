Reserved inputs, pending the owner's word-list approval:

- `animals/<letter>.svg`
- `food/<letter>.svg`

Use lowercase filenames (`a.svg` through `z.svg`). Use closed paths, a square
40 mm viewBox, and no embedded fonts or raster images. `cad.geometry.svg_stencil`
is the import entry point. It is deliberately excluded from `build.py` until
artwork and its scale/bridges have been checked. Do not drop untested art into
the production stencil set.
