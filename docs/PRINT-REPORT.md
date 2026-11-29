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
