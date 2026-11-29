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
- The upside-down cake is a short round cake with three staggered pineapple
  rings on its top and cherries along the top edge. It has no face or mouth.
  The raccoon is a frontal black mask with round ears and eye gaps. The
  umbrellabird has an overhanging crest, hanging wattle and perch.
- Repair round 1 redraws animal B/D/F/H/I/L/N/P/R/U/Y and food C/G/Q/R/U.
  The bear uses the approved teddy-style pose. The lion's oversized scalloped
  mane surrounds a circular face island; the narwhal has a straight thick
  tusk longer than half its plump body. Grapes form a six-fruit inverted
  triangle; raspberry drupelets have a denser grid of twelve round gaps.
  The quesadilla's wavy cheese edge is on its upper straight side.
- The contact sheet was visually inspected after refinement. The vocabulary
  remains owner-approved; a child's ability to name uncommon species such as
  umbrellabird, vole, or platypus has not been tested. Some exact identities,
  especially X-ray fish and pineapple cake, need the permitted interior gaps.

This is the art handoff. The stencil builder is responsible for adding bridges
to islands and validating the eventual plastic plate and print package.

## Undo

Changes are confined to `art/` in art-only git commits. Use
`git revert <repair-commit>` to restore the previous drawings and preview.
The original artwork is preserved in commit `641d767`. No existing project
files or home-lab files are changed.

## Stencil integration (not yet built)

The art is drawn on a 40 mm square, but stencil designs now use a 35 mm area
(`DESIGN_MM`, after the 1/5" band). Scale each SVG by DESIGN_MM/40 when it is
turned into a cap stencil. `cad.geometry.svg_stencil` is the import entry point;
it stays out of `build.py` until the owner approves the drawings.
