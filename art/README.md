# Alphabet block silhouette art

`animals/A.svg` through `Z.svg` and `food/A.svg` through `Z.svg` follow the
approved list in `docs/DESIGN.md`. All SVG coordinates are millimeters, with
`viewBox="0 0 40 40"`, explicit 40 mm dimensions, centered 38 mm artwork, and
only closed black polygon paths. White details are even-odd holes. Components
and holes can be extracted directly from the polygon paths without a curve
flattening or transform step.

## Rebuild and check

Run from the project root:

```sh
~/.venvs/cad/bin/python art/tools/draw_art.py
~/.venvs/cad/bin/python art/tools/render_preview.py
~/.venvs/cad/bin/python art/tools/check_art.py
```

Python dependencies: standard library and the explicitly authorized Shapely
already in the CAD venv. Preview rendering uses the already installed system
`rsvg-convert` executable. Nothing is downloaded or installed. `draw_art.py` is
the editable source; rerunning it replaces all 52 SVGs. The preview script reads
the actual exported SVG paths, including their negative-space details.

The checker uses 0.8 mm erosion/dilation in both directions to screen for
painted features and gaps narrower than 1.6 mm. It rejects lost or split painted
regions, merged islands, changed hole topology, more than 0.25 mm² of buffer
change, and boundary displacement over 0.12 mm. The small area/distance
allowances accommodate polygon approximations of round corners. Such a buffer
test is a geometric screen, not an exact local-width proof at every point.

## Design notes

- The food fish is a cooked whole fish with grill marks on an oval platter;
  the animal X-ray fish has fins and a bold negative spine/rib pattern.
- Grapes have a stem, side leaf, clustered round outline, and round gaps;
  the single olive has an enclosed pimento; the raspberry has a scalloped
  berry outline with a pointed leaf crown.
- The upside-down cake has two pineapple-ring gaps with painted centers.
  The raccoon has an enclosed face mask and tail-band gaps. The umbrellabird
  has an overhanging crest and a hanging wattle. These are intentional cues.
- The contact sheet was visually inspected after refinement. The vocabulary
  remains owner-approved; a child's ability to name uncommon species such as
  umbrellabird, vole, or platypus has not been tested. Some exact identities,
  especially X-ray fish and pineapple cake, need the permitted interior gaps.

This is the art handoff. The stencil builder is responsible for adding bridges
to islands and validating the eventual plastic plate and print package.

## Undo

This change is confined to `art/` in an art-only git commit. Revert that commit
with `git revert <art-commit>` to remove the artwork and tools; revert the revert
to restore them. No existing project files or home-lab files are changed.
