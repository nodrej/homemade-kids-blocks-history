# Design notes

How the blocks and stencils are designed, and why. Most of it is driven by
[`cad/params.py`](../cad/params.py), so you can adapt it to your own blocks.

## The blocks
- Blank wooden cubes sold as 2". The ones used here measure **1 15/16" (49.2 mm)**, so check
  yours with calipers and set `BLOCK_MM` to match. A fit test (on a white-painted block) picks the clearance.
- One set is 26 blocks (A to Z). Make as many sets as you like: the stencils are reusable.
- Paint: white acrylic everywhere first, then the colored details.

## Each block (letter L, alphabet position n = 1..26)
| Face | Content |
|---|---|
| 1 | Uppercase letter |
| 2 | Lowercase letter |
| 3 | Number n (A=1 ... Z=26) |
| 4 | n dots, in rows of five with a wider gap after every ten, so they can be counted |
| 5 | Animal starting with L (painted freehand) |
| 6 | Food starting with L (painted freehand) |

See the README for which faces are opposite each other and which way each one faces.

## Word list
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

The animals and foods are painted **freehand**, not stenciled. Simple reference drawings are in
[`art/`](../art/). Swap in your own words; nothing in the stencils depends on them.

## Colors
- A white base with one accent color per set for the border and the designs.
  If you make several sets, giving each its own color keeps them from getting mixed up.

## Border
- The outer **1/5" (5.08 mm)** of every face is painted in the accent color (`BAND_MM`).
  The face inside the border (about 39 mm square) stays white; designs use a 35 mm area
  (`DESIGN_MM`) so a white margin remains.
- Paint **one face at a time** with the flat border stencil and let it dry before turning the block.
- Order: whole block white, let it dry, then the borders, then the face designs.

## Stencils (3D printed)
- The set: 26 uppercase, 26 lowercase, numbers 1-26, dots 1-26, a border stencil and a fit-test plate.
- **Cap stencils:** each stencil is a thin plate with a short rim that slips over the block, so the
  design lands centered and square with no measuring or tape.
- **Letters and numbers with holes** (A B D O P Q R a b d e g o p q 4 6 8 9, etc.) use 1.6 mm bridges
  to hold the middle pieces. They leave small gaps you touch up by hand after the stencil comes off.
- **Fit:** `CLEARANCE_MM` = 0.8 mm per side. On the blocks used here, the 0.6 mm fit-test ring was snug
  on bare wood; the extra room allows for the white coat and border paint.
- **Letterforms:** Fredoka SemiBold, with a single-story "a" and "g" like school print.
- **Rim labels** (`A`, `a`, `13`, `13 dots`, `BAND`) are engraved on the side facing you when the
  design reads upright, so stencils are easy to sort.
- **Border stencil:** same 1.2 mm plate, 6 mm rim, 1.6 mm wall and 0.8 mm clearance as the other caps.
  Four 4.0 mm bridges, one per side, hold the covered center. The opening runs from 19.52 mm to
  25.4 mm from the center and reaches the rim, so paint goes right to the edge of the wood.
- Openings have a 0.4 mm bevel on the painting side; the side touching the wood stays flat and sharp.
- Everything prints plate-down with **no supports** (0.4 mm nozzle, PLA).

## Painting tips
- Dab (pounce) with a stencil brush or sponge and very little paint. Don't brush strokes under the edge.
- Clean stencils with water before the paint dries.
- Kids may mouth these: use paint labeled non-toxic (AP seal), and finish with a water-based,
  toy-safe clear coat once fully cured.
