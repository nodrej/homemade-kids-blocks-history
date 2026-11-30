# v4 edge-band mask and support review (2026-11-29)

One `band` design replaces the A/B pair: four centered 3 mm connectors and
BAND engraving. One centered pilot and nine identical masks are prepared.
Dense grid supports and solid three-layer interfaces preserve the owner’s
shape and support the skirt's inner paint edge. See `PLATES.md` for settings,
actual coverage measurements, estimates, native package audits and rollback.

**Hold:** the literal zero-Overhang-wall-path criterion is not satisfied:
113 segments per mask remain at Z=9.32, despite measured full interface
coverage away from the four structural legs and <=0.300001 mm gap everywhere
sampled. Bridges are zero. Overhang detection has not been disabled.
The files must not be described as unconditionally ready until this is
resolved or the owner accepts measured coverage as the criterion.

Pilot: 39m 14s, 15.89 g, support+interface 23.40338%.
Batch: 5h 40m 42s, 142.38 g, support+interface 23.52406%.
Both native packages passed ZIP/MD5, AD5X/PLA/T0, thumbnails, bed bounds,
current-STL motion and measured skirt coverage audits. CAD-on-block, native
plate thumbnails, support toolpaths and the skirt-region close-up were viewed.
The pilot candidate is committed as b36787a. No PILOT READY marker was issued
because the latest literal zero-Overhang requirement remains unmet.
No printer contact, upload, or physical-slot verification.

---

The following entries are historical and retain their original estimates.

# Edge-band mask v3 validation (supersedes prior band-mask reports)

V3 preserves the owner's functional geometry: a 39.04 mm square solid plug,
4 mm thick; a closed 50.6 mm inner-square skirt, 1.6 mm thick and 10 mm tall,
whose mask edge sits 5.08 mm below the wood top; 3 mm roofs at Z=2.4..4.0;
and straight 2.4 mm legs that clear wet side paint by 1 mm. A has 12 arms
at 0 and +/-16 mm; B has 8 at +/-8 mm, per the manager's correction. Arms
do not overlap across variants. Each mask is one closed solid, with its
BAND A / BAND B skirt engraving and at least 1 mm wall remaining. Cap
clearance stays 0.8 mm; band clearance is independently 0.7 mm.

Independent exported-mesh sections check both sharp mask lines, plug
thickness and dimensions, skirt opening/height, roofs, straight legs,
arm counts and separation, connectedness, and actual engraved IDs.
The masks-on-block render, STL plate silhouette, native thumbnail and
actual native support-path preview were all viewed.

Both orientations were checked with printcheck and real slices. Upside
down keeps supports off the plug wood face and takes less time/material.
It has zero printcheck failures, supported skirt spans, no bridge paths,
and only shallow-label/skirt first-layer overhang paths. Right side up
requires support beneath the plug wood face and has about twice the support.
Full measurements and remaining removal/fit risks are in docs/PLATES.md.
Geometry was never reshaped to remove support requirements.

Plate 00 contains five A and four B masks with normal build-plate-only
supports, three interface layers, 0.16 mm top gap and 0.3 mm XY separation.
It slices to 6 h 33 min 14 sec / 142.35 g, with 17.47195% body support and
3.45383% interface, zero bridges (including internal), and 0.29934%
overhang-wall extrusion. Actual per-mask support starts on the bed and
stops below the skirt; support avoids the plug wood face and skirt inner
vertical face. Individual orientation and STL-slice evidence was refreshed.
All caps retain their prior geometry, slices and support-free settings.

The untouched native OrcaSlicer 2.5.2 GUI export from isolated X display :95
passes the native audit: AD5X model ID, white PLA, T0 only (intended physical
slot 1), ZIP CRC, G-code MD5, current thumbnails, all nine objects, estimates,
actual extrusion-width bed bounds, support placement and empty connection
fields. Every physical motion command matches the current CLI slice.
The printer package is committed before the required final pytest run;
the exact final verification output is provided in the worker handoff.

No printer was contacted. Physical import, actual filament slot/material,
paint sealing, fit and support removal remain untested. Inspect the skirt
mask edge after support removal and trial both variants on a painted block.
Reverting the v3 commit restores pre-v3 baseline 134392c. No shared backlog
or .context files were changed. Older reports below are historical.

---

# Support-free band-mask v2 (supersedes the band-mask results below)

The cancelled v1 mask is replaced by a 39.04 mm square solid plug, 4 mm thick,
eight 3 mm arms and eight independent 2.4 mm radial legs. A uses offsets
+/-9 mm and B uses +/-16 mm. Their arm shadows do not overlap outside the plug.
The roofs and plug top print flat on the bed; the wood-contact face finishes
facing upward. Legs clear the first 6 mm of side paint by an additional 1 mm,
then transition inward at 45 degrees across the next 1 mm. Both leg faces
transition together, retaining 2.4 mm thickness. Grip inner faces retain the
specified 0.8 mm clearance below that transition. No collar ring remains.
Labels are deliberately omitted: the narrow legs cannot fit a legible ID
without engraving roofs that introduce bridging.

Plate 00 has five A and four B masks, supports OFF and 100% rectilinear infill.
Solid infill removes the internal bridges that otherwise close sparse infill
inside the plug. Its real slice has 0% support, 0% bridge (including internal
bridges) and 0% overhang-wall extrusion. All nine supplied orientations have
zero printcheck failures or warnings. Independent exported-mesh sections check
the plug, eight legs, clearance and chamfer, and successive 0.2 mm layers
within a 45-degree expansion of the preceding layer; no floating starts.
Separate A/B STL slices and orientation records were also refreshed.

The untouched OrcaSlicer 2.5.2 GUI export from isolated X display :94 passes
orca/audit_plates.py: Flashforge-AD5X, white PLA, T0 only (intended physical
slot 1), valid ZIP/MD5, matching native thumbnails, all nine objects, bed
bounds, and no support or bridge paths. Every motion command matches the
current checked CLI slice. Estimate: 3 h 20 min 23 sec, 79.24 g.
The individual mask render, exact arranged plate silhouette and extracted
native thumbnail were viewed. The native package was committed as c93d3a2
before the PILOT READY handoff. The required final full test output follows
in the worker handoff.

Actual painted-block fit, sealing, printer import and physical filament slot
are untested. No printer was contacted. Reopen the project in Orca after
replacing an older copy. Reverting the v2 commits restores the pre-task
snapshot d77e50d14fe32cb9024f0a6808ad905320fc3c28, including the cancelled v1
package. Shared backlog and .context are outside this worker's allowed files.

---

# Repair round 2 validation

All 107 STLs were rebuilt. Cap openings have a 0.4 mm painter/bed-side bevel;
the wood-contact face remains sharp and flat. Counter bridges are 2.4 mm at
the wood face, preserving BRIDGE_MM=1.6 at the wider openings on the bed face.
Dot spacing reserves the same 0.8 mm loss, retaining MIN_WEB_MM=1.0. Acute
font corners use an explicit triangulated planar bevel shell, avoiding CAD
chamfer/loft failures. Checks on both actual STL faces found no discrepancies
above 0.08 mm², no missing openings, and no broken meshes.

All 104 caps and both band masks have engraved outer-wall IDs, 0.6 mm deep,
at least 0.6 mm stroke, leaving 1.0 mm wall. Exported side sections are compared
with each specific ID, so blank or substituted IDs cannot pass. Coupon text
is enlarged from 0.65 to 0.90 scale, raising strokes from about 0.35 to 0.48 mm.
The 7/12/17/22 dot remainders now have adjacent pairs at normal in-group spacing;
2 alone keeps the diagonal dice face. The contact sheet was viewed directly.

All 107 supplied print orientations pass printcheck with no FAIL. The checker
now explicitly validates the supplied orientation: the ranking heuristic
otherwise chose an upside-down dots-05 due to many tiny 45-degree facet warnings,
despite that inverted candidate having a cantilever FAIL. All 107 parts also
sliced successfully. Caps have no Bridge or Support paths and under 0.5%
overhang-wall extrusion. Sample upper-A, upper-R and dots-22 overhang shares:
0.0013%, 0.0025%, 0.3371%. These are confined to the 45-degree bevel facets
and shallow 0.6 mm label roofs. Band masks retain supports under hidden spans;
their support-removal trial is still required. The updated band labels are
upright in the supplied print orientation.

The editable AD5X project passes the PLA fit settings check. slicecheck.py
with ORCA_SLICER=/usr/bin/orca-slicer reports 24 min, 8 g rounded, and 1.26%
internal bridge extrusion. The untouched GUI native export has current
thumbnails and an estimate of 24 min 9 sec / 8.43 g. The native thumbnail was
viewed. audit_native.py compares reconstructed G-code extrusion footprints
with CURRENT CAD collar bodies, labels, coupon geometry and part heights.
It allows rounded slicer text corners within 0.12 mm and independently checks
each coupon web to 0.18 mm²; stored hashes record provenance only.

Executed negative CAD controls rejected a widened 1.6-to-2.4 mm coupon web,
a 70 mm block size, and every collar falsely labeled 0.6, with the native
package unchanged. Regression tests additionally reject a blank cap, absent
bevel, shifted opening geometry, a 0.5 mm plastic web inside a nominally wide
bridge box, a blank skirt, and shifted hand-written dot/baseline references.
Hand-written A/B/12 opening counts and areas bind three exports independently
of design-generation formulas. The required full pytest verification follows
the commit; its exact output is supplied in the worker handoff.

No physical print, printer import, or filament-slot check was performed.
Tool 0 is intended for physical slot 1, which must be confirmed on the printer.
Use the fit plate before printing the set. The previous 1.2 mm full-font
overshoot tolerance is retained; this dispatch did not authorize changing it.

Undo: revert this round-2 commit to restore all earlier CAD, tests, STLs,
previews and native packages. The pre-change snapshot is git commit
77897a45e171558a54b09628756476fa21e0c317. No shared backlog or .context files
were changed because they are outside this worker's allowed paths.

---

# Repair round 1 validation

The owner measured the blocks at 49.2 mm (1 15/16 inch). All 107 STL exports,
previews, manifest and the AD5X fit project were rebuilt at BLOCK_MM=49.2,
CLEARANCE_MM=0.35, DESIGN_MM=40 and BAND_MM=1.5. Stencils and masks are each
one connected solid. The fit-test STL intentionally contains six independent
bed-contact parts: five collars and the bridge coupon.

Capitals share one scale; lowercase uses the same scale with its entire
ascender/descender envelope centered on one baseline. The widest capital W
limits the nominal 32 mm target, and lowercase's total envelope imposes a
small further reduction: flat cap height is about 27.5 mm. Numbers share a
single scale, including the same digit size in single- and two-digit labels.
The owner approved preserving Andika's natural outline overshoot: tests allow
1.2 mm across rounded/terminal forms, and check flat groups within 0.3 mm.
They also verify identical scale and baseline transforms for every glyph.
The development verification passed all 283 tests (14 third-party lib3mf
deprecation warnings); the required final run follows the commit.

Dots now occupy fixed dice-group cells: up to two groups in one row, three or
four in a 2x2 grid, five or six in a 3x2 grid. Remainders keep the next cell.
The whole grid is centered, including any unused cell. Diameter is solved
against the available square; group gaps are at least 2.5x nearest dot gaps,
with MIN_WEB_MM retained. The regenerated contact sheet was viewed directly.

Five collars have clearances 0.2/0.3/0.4/0.5/0.6 mm per side, 4 mm walls in
height and 1.2 mm wall thickness. Labels are embossed 0.6 mm on bed-supported
tabs. Inner sizes are 49.6/49.8/50.0/50.2/50.4 mm. Use dry white-painted
blocks for the actual fit decision. The 30 mm strip has labeled 0.8/1.0/1.2/
1.6 mm planar bridges across through-slots, matching stencil web printing.
The 0.8 mm web is deliberately below the production minimum as a test.

All 107 orientation reports were refreshed: no orientation-check failures.
Caps need no support. Masks retain the supported print orientation and their
functional surfaces. The separate per-STL CLI checks in part-slices.json
were refreshed; caps have no Bridge, Overhang wall or Support extrusion.
The fit plate has no external bridges, overhang walls or supports. Its small
Internal Bridge share closes sparse infill in label tabs, rather than spanning
the block sockets. Band-mask support-interface paths remain and require the
previously documented support-removal trial.

The editable fit project passes printsettings.py's PLA fit preset check and
slicecheck.py (24 min, 8 g rounded; 1.27% internal bridge extrusion). The native
fit-test.gcode.3mf was exported unchanged using OrcaSlicer 2.5.2 GUI **Export
plate sliced file** on isolated X display :93. Native estimate: 24 min 2 sec,
8.43 g. audit_native.py validates CRC, MD5, AD5X/PLA metadata, every collar's
inner-wall paths, overall bounds, T0-only tool selection, empty connection
fields and embedded thumbnails. It extracts fit-plate.png without modifying
the package. The native thumbnail and revised contact sheet were viewed.

Native sliced packages have no resliceable mesh: slicecheck.py is also run on
the native file, but cannot parse it; the direct audit checks its actual G-code.
This is local validation, not a physical printer-import test. No printer was
contacted or print started. Tool 0 intends physical slot 1; actual loaded PLA,
color and physical slot still need confirmation before printing.

Remaining hands-on checks: print the fit plate, test painted blocks in both
axes, then trial one bridged letter and both supported masks. The current
0.35 mm cap clearance is provisional. Rebuilding changes the editable project;
the native package always needs a fresh GUI slice/export afterward.

Undo: revert this repair commit to restore the prior outputs and parameters.
