# Homemade Kids Blocks: design decisions

Owner decisions from 2026-11-29. Change this file when a decision changes.

## The blocks
- 84 blank wooden cubes, nominally 2" (50.8 mm). Real size varies, so everything is driven by one
  parameter `BLOCK_MM` and a fit test decides the clearance.
- 78 get painted: 3 sets of 26 (A to Z), one set per kid. 6 spares for mistakes and test painting.
- Paint: white acrylic everywhere first, then colored details.

## Each block (letter L, alphabet position n = 1..26)
| Face | Content |
|---|---|
| 1 | Uppercase letter |
| 2 | Lowercase letter |
| 3 | Number n (A=1 ... Z=26) |
| 4 | n dots, grouped in fives like dice "five" patterns so they can be counted |
| 5 | Animal starting with L (silhouette) |
| 6 | Food starting with L (silhouette) |

## Colors
- One color per kid. Every block in a kid's set uses that kid's color for the band and all designs,
  so the three sets never get mixed up.

## Edge band
- The outer ~1.5 mm of every face is painted in the kid's color (range 1-2 mm, parameter `BAND_MM`).
  The band wraps around each of the 12 cube edges. The face inside the band stays white.
- Order: whole block white, let it dry, then the bands, then the face designs.

## Stencils (3D printed)
- **Cap stencils:** each stencil is a thin plate with a short skirt that slips over the block, so the
  design lands centered and square with no measuring or tape. A stencil is reused for all 3 sets.
- **Letters and numbers with holes** (A B D O P Q R a b d e g o p q 0 4 6 8 9, etc.) use a
  stencil font: thin bridges hold the middle pieces, which leaves small gaps the owner accepts
  (touch up by hand if wanted).
- Kid-friendly letterforms: single-story "a" and "g" (school print style).
- **Band mask:** covers the center of the face and leaves the outer band (plus the top strip of
  the side faces) open so the paint wraps the edge.
- Printer: Flashforge AD5X, 0.4 mm nozzle. Every part goes through the `fdm-print-design` check
  before it is called ready to print.

## Painting method (for the guide)
- Dab (pounce) with a stencil brush or sponge and very little paint. Do not brush strokes under the edge.
- Clean stencils with water before the paint dries.
- Kids will mouth these: use paint labelled non-toxic (AP seal), and finish with a water-based,
  toy-safe clear coat once fully cured.
