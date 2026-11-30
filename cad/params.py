"""All dimensions in mm. Clearance is PER SIDE. Rebuild after editing."""
BLOCK_MM = 49.2
CLEARANCE_MM = 0.8  # owner fit test 2026-11-29: 0.6 snug on bare blocks; +paint
BAND_MM = 5.08  # owner 2026-11-29: 1/5" band at every edge
MIN_WEB_MM = 1.0
BRIDGE_MM = 1.6
DESIGN_MM = 35.0  # white center is 49.2-2*5.08=39 mm; ~2 mm white margin
PLATE_MM = 1.2
SKIRT_MM = 6.0
WALL_MM = 1.6
DOT_GAP_MM = 1.2
ARCH_CLEAR_MM = 2.4
COLLAR_DROP_MM = 6.0  # below the 5.08 mm side band so it never sits on wet band paint
COLLAR_HEIGHT_MM = 4.0

BEVEL_MM = 0.4

# Edge-band masks (independent of cap skirt clearance).
BAND_ARM_MM = 3.0
BAND_LEG_MM = 2.4
BAND_RELIEF_MM = 1.0
BAND_CLEARANCE_MM = 0.7
BAND_PLUG_MM = 4.0
BAND_SKIRT_HEIGHT_MM = 10.0
BAND_OFFSETS = {'A': (-16.0, 0.0, 16.0), 'B': (-8.0, 8.0)}
