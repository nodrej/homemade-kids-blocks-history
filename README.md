# 🧱 Homemade Alphabet Blocks

Hand-painted 2" wooden alphabet blocks, made with **3D-printed paint stencils**.
Every letter, number and counting-dot face is stenciled; the animals and foods are painted freehand.
Print the stencils once and paint as many sets as you like.

![The finished A block from three sides](docs/readme/finished-block-A.jpg)

<p align="center"><i>Block A: uppercase, lowercase, number, dots, Alligator and Apple, with a yellow 1/5" border on every face.</i></p>

---

## 📦 At a glance

| Item | Details |
|---|---|
| **Blocks** | 26 per set (A–Z); the stencils are reusable, so make as many sets as you want |
| **Block size** | 49.2 mm (sold as 2", measured 1 15/16"). [Where to get them](#-getting-the-blocks) |
| **Faces per block** | Uppercase · Lowercase · Number · Dots · Animal · Food |
| **Colors** | White base plus one accent color for the border and designs (a different color per set keeps sets apart) |
| **Stencils** | 104 letter / number / dot stencils + 18 border stencils |
| **Font** | [Fredoka](https://fonts.google.com/specimen/Fredoka) SemiBold (SIL Open Font License) |
| **Printer** | Any FDM printer, PLA, no supports (ready-made files for the Flashforge AD5X) |

---

## 🪵 Getting the blocks

The blocks used here are plain, unfinished 2" hardwood cubes:
**[wooden blocks on Amazon](https://a.co/d/0gONm27T)**, or cut your own.

Blocks sold as 2" are often a little smaller. These measure **1 15/16" (49.2 mm)**, and the
stencils are sized for exactly that. If yours are different, measure one with calipers and change
`BLOCK_MM` in [`cad/params.py`](cad/params.py) (see "Make it your own" below).

---

## 🎲 How each block is laid out

Every block uses the same layout. Swap in that block's letter, number, dots, animal and food.

<table>
<tr>
<td width="55%"><img src="docs/readme/face-layout.png" alt="Unfolded cube showing where each face goes"></td>
<td>

**Opposite faces**

| Face | Opposite |
|---|---|
| Uppercase | Dots |
| Number | Animal |
| Lowercase | Food |

**Which way is up**

- Uppercase and lowercase → top toward the **number**
- Number and dots → top toward the **food**
- Food and animal → top toward the **uppercase**

**Corners (three faces meet)**

- Uppercase · Food · Animal
- Number · Uppercase · Lowercase
- Food · Number · Dots

</td>
</tr>
</table>

---

## 🔤 What goes on every block

Number and dots both match the letter's place in the alphabet (A = 1 … Z = 26).

![All 26 blocks: uppercase, lowercase, number and dots](docs/readme/painted-alphabet.png)

| # | Upper | Lower | Animal | Food | | # | Upper | Lower | Animal | Food |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **A** | a | Alligator | Apple | | 14 | **N** | n | Narwhal | Noodles |
| 2 | **B** | b | Bear | Banana | | 15 | **O** | o | Octopus | Olive |
| 3 | **C** | c | Cat | Carrot | | 16 | **P** | p | Platypus | Potato |
| 4 | **D** | d | Dog | Donut | | 17 | **Q** | q | Quail | Quesadilla |
| 5 | **E** | e | Elephant | Egg | | 18 | **R** | r | Raccoon | Raspberry |
| 6 | **F** | f | Fox | Fish | | 19 | **S** | s | Snake | Strawberry |
| 7 | **G** | g | Goose | Grapes | | 20 | **T** | t | Turtle | Tomato |
| 8 | **H** | h | Hippo | Hamburger | | 21 | **U** | u | Umbrellabird | Upside-down cake |
| 9 | **I** | i | Iguana | Ice cream cone | | 22 | **V** | v | Vole | Veggies (broccoli) |
| 10 | **J** | j | Jellyfish | Juice box | | 23 | **W** | w | Whale | Watermelon slice |
| 11 | **K** | k | Kangaroo | Kiwi | | 24 | **X** | x | X-ray fish | Twix |
| 12 | **L** | l | Lion | Lemon | | 25 | **Y** | y | Yak | Yogurt |
| 13 | **M** | m | Monkey | Muffin | | 26 | **Z** | z | Zebra | Zucchini |

**Dots** are laid out in rows of five, with a bigger gap after every ten, so kids can count by fives and tens.

📄 **Printable checklist + fold-up layout:** [`docs/print/block-matrix.pdf`](docs/print/block-matrix.pdf)

<img src="docs/readme/checklist-page.png" width="320" alt="Printable checklist page">

---

## 🖌️ The stencils

Each stencil is a thin plate with a rim that drops over the block, so the design lands centered
and square every time. Openings are beveled on the painting side so the brush reaches the edge,
and the side that touches the wood stays flat and sharp so paint doesn't creep under.

![A letter stencil and the border stencil on a block](docs/readme/stencils-on-block.jpg)

- **Letters, numbers, dots:** one stencil each, labeled on the rim (`A`, `a`, `13`, `13 dots`).
  Letters with holes (A, B, O, 8 …) use 1.6 mm bridges; the small gaps get touched up by hand.
- **Border:** a flat stencil with a square ring opening, 1/5" wide out to the edge.
  Paint one face at a time; touch up the four small bridge spots afterwards.
- **Fit:** 0.8 mm of room per side, chosen with a printed fit test on a white-painted block.

<details>
<summary><b>See all 105 stencil designs</b></summary>

![Every stencil design](docs/readme/all-stencils.png)

</details>

---

## 🖨️ Printing

All stencils print flat, face down, with **no supports**. Nine fit on one AD5X plate.

![The twelve letter, number and dot plates](docs/readme/print-plates.png)

| Plate | Stencils | Time | PLA |
|---|---|---|---|
| 00 Border | 9 | 2 h 23 m | 46 g |
| 01–03 Uppercase A–Z | 9 · 9 · 8 | 2 h 32 m · 2 h 33 m · 2 h 15 m | 159 g |
| 04–06 Lowercase a–z | 9 · 9 · 8 | 2 h 31 m · 2 h 30 m · 2 h 13 m | 161 g |
| 07–09 Numbers 1–26 | 9 · 9 · 8 | 2 h 32 m · 2 h 37 m · 2 h 23 m | 160 g |
| 10–12 Dots 1–26 | 9 · 9 · 8 | 2 h 39 m · 2 h 59 m · 2 h 53 m | 158 g |

Printer-ready files are in [`plates/`](plates/) (`*.gcode.3mf`, with thumbnails); editable
OrcaSlicer projects sit next to them. Details: [`docs/PLATES.md`](docs/PLATES.md).

---

## 🎨 Painting order

1. Paint every block white and let it dry fully.
2. **Borders:** border stencil on, dab the accent color, one face at a time. Let each face dry before turning the block.
3. **Letters, numbers, dots:** matching stencil on, dab with a stencil brush and very little paint.
4. Touch up the bridge gaps by hand, and outline in black if you like.
5. Paint the animal and food freehand (reference shapes in [`art/`](art/)).
6. Seal with a water-based, toy-safe clear coat once fully cured.

---

## 🛠️ Make it your own

Everything is generated from [`cad/params.py`](cad/params.py): block size, fit, border width,
bridges and the design area. The font is set in [`cad/geometry.py`](cad/geometry.py).

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python build.py              # rebuild every stencil STL and preview
python -m pytest -q tests    # dimension and printability checks
python orca/build_plates.py  # rebuild the OrcaSlicer plate projects (needs OrcaSlicer)
```

Different blocks? Print the fit test first ([`orca/fit-test.gcode.3mf`](orca/fit-test.gcode.3mf),
or slice `orca/fit-test.3mf` for your printer) on a white-painted block, then set `CLEARANCE_MM`.
Full details: [`docs/TECHNICAL.md`](docs/TECHNICAL.md).

| Folder | What's inside |
|---|---|
| `cad/` | Stencil geometry (letters, numbers, dots, border, rim labels) |
| `out/stl/` | One STL per stencil, ready to slice |
| `plates/` | Plate projects and printer-ready AD5X files |
| `docs/` | Design notes, plate details, printable checklist, technical notes |
| `art/` | Reference drawings for the freehand animals and foods |
| `fonts/` | Fredoka (stencils) and Andika (labels), with their licenses |

---

## 📜 License

Code is [MIT](LICENSE). Stencil models, drawings, photos and docs are
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): use and remix them freely, just give credit.
Fonts keep their own [SIL Open Font License](fonts/OFL-Fredoka.txt). See [`LICENSE`](LICENSE).
