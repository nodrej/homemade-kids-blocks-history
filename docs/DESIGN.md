# Homemade Kids Blocks: design decisions

Owner decisions from 2026-11-29. Change this file when a decision changes.

## The blocks
- 84 blank wooden cubes, sold as 2" but measured by the owner at 1 15/16" (**49.2 mm**). Everything
  is driven by one parameter `BLOCK_MM` and a fit test (on a white-painted block) decides the clearance.
- 78 get painted: 3 sets of 26 (A to Z), one set per kid. 6 spares for mistakes and test painting.
- Paint: white acrylic everywhere first, then colored details.

## Each block (letter L, alphabet position n = 1..26)
| Face | Content |
|---|---|
| 1 | Uppercase letter |
| 2 | Lowercase letter |
| 3 | Number n (A=1 ... Z=26) |
| 4 | n dots, grouped in fives like dice "five" patterns so they can be counted |
| 5 | Animal starting with L (painted freehand) |
| 6 | Food starting with L (painted freehand) |

## Word list (owner-approved 2026-11-29)
| | Animal | Food |
|---|---|---|
| A | Alligator | Apple |
| B | Bear | Banana |
| C | Cat | Carrot |
| D | Dog | Donut |
| E | Elephant | Egg |
| F | Fox | Fish |
| G | Goose | Grapes |
| H | Hippo | Hamburger |
| I | Iguana | Ice cream cone |
| J | Jellyfish | Juice box |
| K | Kangaroo | Kiwi |
| L | Lion | Lemon |
| M | Monkey | Muffin |
| N | Narwhal | Noodles (bowl) |
| O | Octopus | Olive |
| P | Platypus | Potato |
| Q | Quail | Quesadilla |
| R | Raccoon | Raspberry |
| S | Snake | Strawberry |
| T | Turtle | Tomato |
| U | Umbrellabird | Upside-down cake |
| V | Vole | Veggies (broccoli) |
| W | Whale | Watermelon slice |
| X | X-ray fish | Twix (candy bar, "ends in x"; plain bar shape, no logo) |
| Y | Yak | Yogurt |
| Z | Zebra | Zucchini |

Owner decision 2026-11-29: animals and food are painted **freehand**, not stenciled. The drawings in
`art/` (second draft) stay in the repo as optional reference only.

## Colors
- One color per kid. Every block in a kid's set uses that kid's color for the band and all designs,
  so the three sets never get mixed up.

## Edge band
- The outer **1/5" (5.08 mm)** of every face is painted in the kid's color (owner 2026-11-29,
  parameter `BAND_MM`). The band wraps around each of the 12 cube edges. The face inside the band
  (about 39 mm square) stays white; designs use a 35 mm area (`DESIGN_MM`) so a white margin remains.
- Paint ONE FACE AT A TIME with the flat band cap. Let it dry before turning the block.
- Order: whole block white, let it dry, then the bands, then the face designs.

## Stencils (3D printed)
- Stencil set: 26 uppercase, 26 lowercase, numbers 1-26, dots 1-26, one band cap and a fit-test plate (106 outputs).
- **Cap stencils:** each stencil is a thin plate with a short skirt that slips over the block, so the
  design lands centered and square with no measuring or tape. A stencil is reused for all 3 sets.
- **Letters and numbers with holes** (A B D O P Q R a b d e g o p q 0 4 6 8 9, etc.) use a
  stencil font: thin bridges hold the middle pieces, which leaves small gaps the owner accepts
  (touch up by hand if wanted).
- Fit: `CLEARANCE_MM` = 0.8 per side (owner fit test 2026-11-29: the 0.6 ring was snug on bare
  blocks; extra room for the white coat and band paint). Bridges stay 1.6 mm (owner: sturdier is
  better; the gaps get painted over by hand after the stencil comes off).
- Kid-friendly letterforms: single-story "a" and "g" (school print style).
- **Band cap:** uses the same 1.2 mm plate, 6 mm skirt, 1.6 mm wall, 0.8 mm per-side
  clearance and engraved BAND label as other caps. Four centered 4.0 mm bridges hold the
  covered center; touch up those four gaps by hand. Openings run from 19.52 mm to 25.4 mm
  from the center, extending to the rim so paint reaches the wood edge. The inner paint
  edge has the standard 0.4 mm bevel; outer and bridge boundaries stay straight, preserving
  the full 1.6 mm rim wall and 4 mm bridges. Print plate-down with no supports. The old
  3D edge mask is retired; git history retains it.
- Printer: Flashforge AD5X, 0.4 mm nozzle. Every part goes through the `fdm-print-design` check
  before it is called ready to print.

## Painting method (for the guide)
- Dab (pounce) with a stencil brush or sponge and very little paint. Do not brush strokes under the edge.
- Clean stencils with water before the paint dries.
- Kids will mouth these: use paint labelled non-toxic (AP seal), and finish with a water-based,
  toy-safe clear coat once fully cured.
