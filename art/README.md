# Animal and food reference drawings

Simple silhouettes for the freehand faces, one per letter: `animals/A.svg` to `Z.svg` and
`food/A.svg` to `Z.svg`. They follow the word list in [`docs/DESIGN.md`](../docs/DESIGN.md).
Use them as a painting reference, or replace them with your own.

![All 52 drawings](preview.png)

## Format

- SVG units are millimeters: `viewBox="0 0 40 40"`, artwork centered and about 38 mm across.
- Only closed, filled black paths. White details (eyes, spots) are holes in the shape.
- Every painted part and every gap is at least 1.6 mm wide, so a drawing could also be
  cut as a stencil. Scale by `DESIGN_MM / 40` to fit the 35 mm design area.

## Rebuild and check

```sh
python art/tools/draw_art.py        # regenerates all 52 SVGs from the editable source
python art/tools/render_preview.py  # rebuilds preview.png (needs rsvg-convert)
python art/tools/check_art.py       # checks sizes, closed paths and minimum widths
```

## Notes

- The food fish is a cooked fish on a platter, so it looks different from the X-ray fish.
- Grapes are a bunch with a stem and leaf; the olive has a pimento; the raspberry is bumpy with a leaf crown.
- The Twix is an unbranded pair of chocolate fingers, with no wrapper, lettering or logo.
- Some words (umbrellabird, vole, platypus) may be new to young kids. That's half the fun.
