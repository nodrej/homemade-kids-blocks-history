#!/usr/bin/env python3
"""Original, deliberately chunky stencil drawings. Requires Shapely (CAD venv).

All coordinates below are hand drawn in a nominal 100-unit sketch space.
Primitive overlaps are united, details are subtracted, then all coordinates are
baked into closed polygon paths in millimeters. No downloaded artwork is used.
"""
from pathlib import Path
import math
from shapely import affinity
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
WORDS = {
    'animals': ['Alligator', 'Bear', 'Cat', 'Dog', 'Elephant', 'Fox', 'Goose',
                'Hippo', 'Iguana', 'Jellyfish', 'Kangaroo', 'Lion', 'Monkey',
                'Narwhal', 'Octopus', 'Platypus', 'Quail', 'Raccoon', 'Snake',
                'Turtle', 'Umbrellabird', 'Vole', 'Whale', 'X-ray fish', 'Yak', 'Zebra'],
    'food': ['Apple', 'Banana', 'Carrot', 'Donut', 'Egg', 'Fish', 'Grapes',
             'Hamburger', 'Ice cream cone', 'Juice box', 'Kiwi', 'Lemon', 'Muffin',
             'Noodles (bowl)', 'Olive', 'Potato', 'Quesadilla', 'Raspberry',
             'Strawberry', 'Tomato', 'Upside-down cake', 'Veggies (broccoli)',
             'Watermelon slice', 'Twix', 'Yogurt', 'Zucchini'],
}


def ellipse(x, y, rx, ry=None, angle=0):
    shape = affinity.scale(Point(x, y).buffer(1, quad_segs=20), rx, ry or rx)
    return affinity.rotate(shape, angle, origin=(x, y))


def poly(*points):
    return Polygon(points).buffer(0)


def line(points, width=7):
    return LineString(points).buffer(width / 2, quad_segs=12)


def curve(points, width=7):
    """Catmull-Rom centerline, with round ends and joins baked to polygons."""
    p = [points[0], *points, points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for j in range(16):
            t = j / 16
            out.append(tuple(.5 * ((2*b[k]) + (-a[k]+c[k])*t +
                        (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t +
                        (-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in (0, 1)))
    out.append(points[-1])
    return line(out, width)


def blob(points):
    """Smooth closed outline through hand-placed landmarks."""
    p = [points[-1], *points, points[0], points[1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for j in range(12):
            t = j / 12
            out.append(tuple(.5 * ((2*b[k]) + (-a[k]+c[k])*t +
                        (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t +
                        (-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in (0, 1)))
    return Polygon(out).buffer(0)


def union(*shapes):
    return unary_union(shapes)


def cut(shape, *holes):
    return shape.difference(union(*holes))


def animals():
    a = {}
    # A: low crocodilian profile, long jaws, sawtooth back, splayed legs.
    a['A'] = union(ellipse(45,48,26,11),
                   blob([(62,43),(70,33),(81,33),(98,35),(100,43),
                         (98,53),(80,54),(67,56),(57,56)]),
                   blob([(33,43),(16,48),(0,62),(17,59),(38,55)]),
                   poly((26,42),(30,33),(37,39),(43,31),(49,39),(55,32),(62,41)),
                   line([(36,56),(32,69),(23,70)],8),
                   line([(62,55),(67,68),(76,68)],8), ellipse(75,35,12,13))
    a['A'] = cut(a['A'], line([(84,44),(101,44)],6.5), ellipse(75,33,3.1))
    # B: bear in profile, round ears and blunt muzzle.
    a['B'] = union(ellipse(43,48,29,24), ellipse(71,36,19,19),
                   ellipse(66,18,7), ellipse(82,22,6), ellipse(86,41,13,9),
                   line([(25,59),(23,81),(34,81)],11),
                   line([(61,58),(65,80),(76,80)],11), ellipse(16,40,6))
    a['B'] = cut(a['B'], ellipse(80,34,2.8))
    # C: seated cat, two ears and a tall curling tail.
    a['C'] = union(ellipse(52,65,20,26), ellipse(52,31,17,15),
                   poly((35,29),(35,9),(49,21),(59,21),(70,9),(68,32)),
                   ellipse(58,88,20,6), line([(57,56),(62,87)],9),
                   curve([(36,80),(18,77),(13,58),(18,45)],9))
    a['C'] = cut(a['C'], ellipse(45,31,2.8), ellipse(59,31,2.8))
    # D: dog with floppy ear, protruding muzzle and lifted tail.
    a['D'] = union(ellipse(43,50,27,16), ellipse(73,32,14,16),
                   ellipse(86,36,12,8), ellipse(63,33,7,17,-15),
                   line([(24,58),(22,82),(31,82)],9),
                   line([(61,57),(65,82),(74,82)],9),
                   curve([(22,47),(13,30),(8,22)],8),
                   poly((59,47),(64,27),(81,41),(72,57)))
    a['D'] = cut(a['D'], ellipse(78,29,2.8))
    # E: unmistakable elephant trunk, big ear and pillarlike legs.
    a['E'] = union(ellipse(40,43,28,24), ellipse(69,39,20,21),
                   line([(24,55),(24,83)],12), line([(52,57),(52,83)],12),
                   curve([(81,36),(88,53),(88,73),(81,79),(76,72)],11),
                   curve([(16,38),(7,49),(7,60)],6))
    a['E'] = cut(a['E'], curve([(62,30),(55,35),(56,45),(62,49)],5),
                 ellipse(75,34,2.8))
    # F: fox, pointed ears and muzzle, oversized bushy tail.
    a['F'] = union(ellipse(50,50,23,14),
                   poly((62,48),(63,27),(65,11),(76,27),(85,18),(85,32),(98,39),(81,50)),
                   blob([(34,47),(21,35),(4,37),(10,54),(29,65),(39,57)]),
                   line([(42,58),(39,78),(47,78)],7),
                   line([(67,55),(72,78),(80,78)],7))
    a['F'] = cut(a['F'], ellipse(76,36,3.1))
    # G: goose with long upright neck and projecting bill.
    a['G'] = union(ellipse(39,61,26,18,-8),
                   curve([(55,59),(65,45),(63,23),(69,14),(78,16)],11),
                   ellipse(75,16,10,9), poly((80,14),(98,18),(82,22)),
                   poly((19,52),(4,44),(12,63)),
                   line([(39,75),(39,91),(51,91)],6))
    a['G'] = cut(a['G'], ellipse(75,16,3.1))
    # H: broad hippo, very large low snout, tiny rounded ears.
    a['H'] = union(ellipse(40,45,29,23), ellipse(71,46,21,21),
                   ellipse(83,52,16,14), ellipse(61,26,6), ellipse(79,28,6),
                   line([(25,58),(25,80),(33,80)],11),
                   line([(60,60),(61,80),(69,80)],11),
                   line([(14,42),(5,36)],6))
    a['H'] = cut(a['H'], ellipse(78,39,3.1), ellipse(87,51,3.1))
    # I: iguana, long curling tail and a tall dorsal comb.
    a['I'] = union(ellipse(48,47,25,12), ellipse(76,38,14,11),
                   poly((30,39),(33,25),(42,35),(46,21),(54,35),(60,23),(67,37)),
                   curve([(30,47),(12,52),(7,68),(18,76),(27,70)],7),
                   line([(43,54),(34,69),(44,72)],7),
                   line([(65,48),(74,64),(84,65)],7), ellipse(79,47,8,8))
    a['I'] = cut(a['I'], ellipse(76,39,3.1))
    # J: bell and four separated, rounded waving tentacles.
    a['J'] = union(blob([(14,44),(17,26),(31,13),(50,9),(69,13),(83,26),(86,44),
                        (71,48),(58,43),(44,48),(29,43)]),
                   curve([(23,44),(21,60),(25,75),(22,90)],8),
                   curve([(42,44),(40,60),(44,76),(41,94)],8),
                   curve([(60,44),(62,60),(58,76),(61,92)],8),
                   curve([(78,44),(80,60),(76,75),(79,88)],8))
    # K: kangaroo with tall ears, small arms, huge hind foot and long tail.
    a['K'] = union(ellipse(56,64,17,24,-22),
                   curve([(55,54),(67,34),(68,24)],12), ellipse(73,23,13,9),
                   ellipse(64,8,4,17,-10), ellipse(80,8,4,17,12),
                   ellipse(51,73,16,14), line([(50,80),(76,89)],9),
                   curve([(46,75),(26,86),(6,88)],10),
                   line([(63,46),(78,51),(84,47)],7))
    a['K'] = cut(a['K'], ellipse(73,24,3.2))
    # L: full mane, small head projecting to the right, tail with tuft.
    mane = union(*(ellipse(68+15*math.cos(t),36+15*math.sin(t),8)
                   for t in [i*math.tau/10 for i in range(10)]))
    a['L'] = union(ellipse(39,53,25,15), mane, ellipse(73,37,13),
                   ellipse(85,40,10,7),
                   line([(23,61),(23,83),(32,83)],9),
                   line([(61,57),(64,83),(73,83)],9),
                   curve([(18,50),(6,39),(7,23)],6), ellipse(7,22,7,9))
    a['L'] = cut(a['L'], ellipse(79,33,2.8))
    # M: seated monkey, broad ears, open curled tail.
    a['M'] = union(ellipse(52,60,18,25), ellipse(52,28,18,17),
                   ellipse(32,28,8), ellipse(72,28,8),
                   curve([(39,49),(29,65),(33,79)],8),
                   curve([(64,49),(74,66),(69,79)],8),
                   line([(41,78),(34,91),(45,91)],9),
                   line([(60,79),(66,91),(76,91)],9),
                   curve([(39,75),(15,78),(6,61),(12,47),(23,48),(24,58)],8))
    a['M'] = cut(a['M'], ellipse(45,26,2.8), ellipse(59,26,2.8),
                 line([(47,37),(57,37)],5))
    # N: narwhal with long thick tusk and lower flipper.
    a['N'] = union(ellipse(54,53,29,17,-10),
                   poly((76,44),(96,24),(94,34),(83,52)),
                   poly((31,52),(13,34),(9,47),(18,57),(7,68),(19,72),(33,61)),
                   poly((52,64),(57,82),(69,68)))
    a['N'] = cut(a['N'], ellipse(75,49,2.8))
    # O: octopus dome and eight thick curled arms, no fine suckers.
    a['O'] = union(ellipse(50,32,23,25),
                   curve([(30,43),(17,47),(10,37),(12,30)],8),
                   curve([(30,49),(13,60),(5,55)],8),
                   curve([(34,52),(24,74),(13,88),(6,83),(9,77)],8),
                   curve([(43,53),(37,85),(29,91)],8),
                   curve([(57,53),(63,85),(71,91)],8),
                   curve([(66,52),(76,74),(87,88),(94,83),(91,77)],8),
                   curve([(70,49),(87,60),(95,55)],8),
                   curve([(70,43),(83,47),(90,37),(88,30)],8))
    a['O'] = cut(a['O'], ellipse(41,31,3.4), ellipse(59,31,3.4))
    # P: platypus low oval body, oversized duckbill and flat paddle tail.
    a['P'] = union(ellipse(48,49,24,15), ellipse(73,44,14,11),
                   ellipse(89,48,14,6), ellipse(14,53,20,11,13),
                   poly((34,57),(27,70),(42,67),(47,59)),
                   poly((64,56),(66,70),(80,67),(74,55)))
    a['P'] = cut(a['P'], ellipse(73,44,3.1))
    # Q: round quail with its characteristic comma-shaped crest.
    a['Q'] = union(ellipse(44,57,26,23), ellipse(66,35,14,15),
                   poly((74,32),(91,38),(75,42)), poly((23,49),(6,39),(16,64)),
                   curve([(64,23),(65,10),(76,8)],6), ellipse(78,8,8,5,-20),
                   line([(42,75),(40,89),(48,89)],6),
                   line([(59,74),(61,89),(69,89)],6))
    a['Q'] = cut(a['Q'], ellipse(70,32,2.8))
    # R: raccoon with masked face and three bold negative tail rings.
    tail = ellipse(19,58,24,18,-10)
    tail = cut(tail, line([(6,56),(6,62)],6), line([(18,53),(18,62)],6))
    a['R'] = union(ellipse(51,51,25,17), tail, ellipse(76,39,16,14),
                   ellipse(65,26,6), ellipse(84,25,6), ellipse(87,45,10,7),
                   line([(42,62),(40,81),(49,81)],8),
                   line([(68,58),(73,81),(81,81)],8))
    a['R'] = cut(a['R'], ellipse(76,40,8,3.5,-10))
    # S: tall snake with rounded S body and broad head.
    a['S'] = union(curve([(22,87),(64,87),(78,70),(66,55),(31,52),
                          (20,35),(34,20),(64,20)],14), ellipse(73,21,17,11))
    a['S'] = cut(a['S'], ellipse(74,22,3))
    # T: land turtle with a domed shell, four stout feet, neck and head.
    a['T'] = union(blob([(18,60),(20,39),(36,23),(54,22),(72,39),(76,60)]),
                   ellipse(80,49,14,11), line([(27,59),(24,74)],9),
                   line([(64,59),(68,74)],9), poly((20,54),(5,62),(21,64)))
    a['T'] = cut(a['T'], ellipse(80,49,3.1),
                 curve([(32,48),(39,35),(51,35),(61,48)],5))
    # U: umbrellabird: immense overhanging crest, long throat wattle.
    a['U'] = union(ellipse(43,53,19,26,-20),
                   poly((32,67),(23,91),(40,85),(50,69)),
                   ellipse(66,29,13,13),
                   blob([(46,23),(45,12),(58,5),(78,7),(88,18),(87,23)]),
                   poly((74,26),(93,31),(76,36)),
                   line([(70,39),(73,65)],9), ellipse(73,67,6,9),
                   line([(43,73),(48,87),(59,87)],6))
    a['U'] = cut(a['U'], ellipse(71,28,2.6))
    # V: vole, round squat body, short tail, tiny ears and pointed muzzle.
    a['V'] = union(ellipse(43,53,28,22), ellipse(72,55,18,14),
                   poly((80,45),(99,59),(80,65)), ellipse(66,39,6,7),
                   line([(28,69),(27,79),(37,79)],8),
                   line([(68,65),(73,78),(83,78)],7),
                   curve([(18,58),(7,61),(4,54)],6))
    a['V'] = cut(a['V'], ellipse(79,53,2.8))
    # W: whale: smiling round head, lifted tail/flukes and large flipper.
    a['W'] = union(blob([(6,51),(14,35),(34,31),(61,43),(78,39),(84,24),
                        (91,28),(89,48),(77,64),(50,73),(24,70),(9,61)]),
                   blob([(85,30),(72,20),(68,8),(82,12),(89,19),(95,9),(103,7),(102,22),(94,31)]),
                   poly((39,64),(49,87),(62,69)))
    a['W'] = cut(a['W'], ellipse(19,49,3), curve([(8,59),(19,63),(29,61)],5))
    # X: living fish, ribs and spine revealed as wide negative shapes.
    a['X'] = union(ellipse(48,50,31,21),
                   poly((72,48),(98,25),(96,74),(73,55)),
                   poly((36,33),(47,18),(60,34)),
                   poly((38,66),(51,81),(60,66)))
    a['X'] = cut(a['X'], ellipse(27,46,3), line([(41,50),(68,50)],5),
                 line([(43,39),(43,61)],5), line([(55,38),(55,62)],5),
                 line([(66,42),(66,58)],5))
    # Y: yak, shoulder hump, shaggy skirt, sweeping thick horns.
    a['Y'] = union(blob([(13,40),(22,27),(42,22),(58,28),(66,39),(76,38),
                        (82,60),(72,65),(65,58),(59,71),(51,63),(44,73),
                        (35,65),(28,72),(21,64),(13,63)]),
                   ellipse(78,43,15,16), ellipse(87,54,10,8),
                   poly((60,27),(74,25),(76,41)),
                   curve([(73,32),(63,21),(65,9)],7),
                   curve([(84,31),(94,20),(94,9)],7),
                   line([(26,62),(25,85),(33,85)],10),
                   line([(59,61),(63,85),(71,85)],10),
                   curve([(14,40),(6,53),(7,68)],6), ellipse(7,70,5,8))
    a['Y'] = cut(a['Y'], ellipse(84,43,2.8))
    # Z: zebra in profile; bold short stripes are holes, not fragile cuts.
    a['Z'] = union(ellipse(43,48,27,15),
                   poly((60,49),(60,25),(67,12),(81,19),(80,33),(73,49)),
                   ellipse(81,25,14,9,-20),
                   line([(69,17),(68,5)],6), line([(78,17),(80,7)],6),
                   poly((61,16),(54,22),(55,44),(65,41)),
                   line([(24,56),(21,83),(29,83)],7),
                   line([(39,58),(42,83),(49,83)],7),
                   line([(61,56),(68,83),(76,83)],7),
                   curve([(18,46),(7,51),(6,68)],6))
    a['Z'] = cut(a['Z'], line([(30,44),(29,52)],5.5),
                 line([(44,42),(43,53)],5.5), line([(56,43),(55,53)],5.5),
                 ellipse(80,26,3.1))
    return a


def foods():
    f = {}
    f['A'] = union(blob([(50,26),(31,20),(15,33),(12,54),(23,77),(38,88),
                        (50,84),(63,88),(78,77),(89,54),(85,33),(70,20)]),
                   line([(49,28),(54,9)],7), ellipse(68,13,15,7,-28))
    f['B'] = blob([(16,15),(24,18),(24,37),(34,58),(54,70),(75,70),(91,61),
                   (86,78),(67,88),(43,85),(22,71),(10,50),(9,29)])
    f['B'] = union(f['B'], line([(15,19),(12,10)],7))
    # Carrot is a chunky taper with three leaves; not a needle tip.
    f['C'] = union(blob([(36,30),(66,34),(67,50),(50,75),(27,94),(26,78),(29,51)]),
                   ellipse(40,17,7,19,-32), ellipse(56,13,7,19,10),
                   ellipse(70,22,7,19,48))
    f['C'] = cut(f['C'], line([(34,47),(43,50)],5), line([(46,65),(55,68)],5))
    f['D'] = cut(ellipse(50,50,39), ellipse(50,50,14))
    f['E'] = cut(blob([(50,8),(66,16),(81,39),(86,63),(77,84),(50,93),
                       (23,84),(14,63),(19,39),(34,16)]), ellipse(50,61,15))
    # Food fish is a cooked fillet on a long oval platter, with grill marks.
    plate = cut(ellipse(50,67,47,23), ellipse(50,65,39,15))
    fillet = union(ellipse(42,44,27,15),
                   poly((63,42),(85,27),(85,61),(63,49)))
    fillet = cut(fillet, line([(38,37),(32,49)],5),
                  line([(54,36),(48,50)],5), ellipse(25,42,3))
    f['F'] = union(plate, fillet)
    # Bunch of overlapping grapes with a visible stem and leaf.
    f['G'] = union(*(ellipse(x,y,13) for x,y in
                   [(33,35),(57,35),(22,54),(46,54),(70,54),(34,73),(58,73),(46,89)]),
                   curve([(46,30),(48,13),(60,5)],7), ellipse(69,16,17,8,-12))
    f['G'] = cut(f['G'], ellipse(32,43,4.2), ellipse(60,56,4.2), ellipse(44,78,4.2))
    f['H'] = union(blob([(10,40),(14,25),(31,14),(50,10),(69,14),(86,25),(90,40)]),
                   line([(11,52),(89,52)],9), line([(12,66),(88,66)],10),
                   blob([(10,78),(90,78),(86,90),(71,94),(29,94),(14,90)]))
    # One scoop, scalloped edge, substantial cone tip.
    f['I'] = union(ellipse(50,30,25), ellipse(32,47,12), ellipse(50,49,12),
                   ellipse(68,47,12), poly((26,56),(74,56),(54,96),(46,96)))
    f['J'] = union(poly((20,27),(70,27),(82,36),(82,91),(20,91)),
                   line([(61,35),(65,8),(80,8)],7))
    f['J'] = cut(f['J'], ellipse(50,61,13,15), line([(71,41),(71,80)],5))
    # Kiwi half: generous center and four bold seed holes.
    f['K'] = ellipse(50,50,40,33,-24)
    f['K'] = cut(f['K'], ellipse(50,50,9,13,-24),
                 ellipse(30,43,3.6,5,-24), ellipse(39,68,3.6,5,-24),
                 ellipse(62,32,3.6,5,-24), ellipse(71,57,3.6,5,-24))
    f['L'] = blob([(7,53),(17,39),(33,24),(55,22),(77,35),(94,46),
                  (86,58),(73,74),(50,79),(28,70),(14,60)])
    f['M'] = union(poly((22,51),(78,51),(70,91),(30,91)),
                   ellipse(28,43,16), ellipse(50,31,23), ellipse(73,43,17))
    f['M'] = cut(f['M'], line([(38,64),(40,80)],5), line([(62,64),(60,80)],5))
    bowl = blob([(9,51),(91,51),(84,72),(69,86),(31,86),(16,72)])
    f['N'] = union(bowl, line([(32,87),(68,87)],7),
                   curve([(22,50),(18,36),(29,26),(26,14)],6),
                   curve([(42,50),(36,38),(48,26),(44,12)],6),
                   curve([(62,50),(57,36),(68,25),(64,12)],6),
                   line([(76,55),(91,12)],7))
    f['O'] = cut(ellipse(50,50,31,43,-24), ellipse(49,34,10,12,-24))
    f['P'] = cut(blob([(10,48),(20,25),(45,17),(69,23),(89,44),(88,65),
                       (68,82),(36,86),(15,73)]),
                 ellipse(30,39,3.8), ellipse(63,34,3.8), ellipse(70,62,3.8),
                 ellipse(39,67,3.8))
    # Quesadilla: folded half-round with toasted marks and a crimped edge.
    f['Q'] = blob([(8,63),(15,44),(32,26),(51,19),(71,26),(87,43),(94,63),
                  (86,71),(75,67),(64,72),(52,68),(40,73),(28,68),(17,72)])
    f['Q'] = cut(f['Q'], ellipse(34,48,4.5,7,25), ellipse(54,37,5,6),
                 ellipse(71,51,4.5,7,-25))
    # Raspberry: separate scalloped drupelet masses joined into a berry.
    f['R'] = union(*(ellipse(x,y,r) for x,y,r in
                  [(34,34,13),(55,31,14),(74,38,13),(24,52,13),(46,50,14),
                   (68,55,15),(32,72,14),(54,74,15),(45,88,12)]),
                   poly((28,24),(34,9),(48,19),(59,5),(65,22),(82,18),(74,32)))
    # Strawberry has a continuous taper and exactly four seed holes.
    f['S'] = union(blob([(50,29),(29,23),(12,36),(17,60),(35,83),(50,96),
                        (65,83),(83,60),(88,36),(71,23)]),
                   poly((24,26),(22,12),(42,19),(50,4),(58,19),(78,12),(76,27)))
    f['S'] = cut(f['S'], ellipse(31,43,3.4,4.5,-20), ellipse(66,43,3.4,4.5,20),
                 ellipse(40,64,3.4,4.5,-20), ellipse(60,72,3.4,4.5,20))
    f['T'] = union(ellipse(50,57,41,33),
                   poly((27,29),(25,14),(43,22),(53,7),(59,24),(80,18),(73,34)),
                   line([(53,22),(56,5)],6))
    # Cake slice with flat bottom, pineapple rings on top and on front.
    f['U'] = union(poly((9,35),(67,12),(91,28),(91,91),(9,91)),
                   line([(10,91),(91,91)],6))
    f['U'] = cut(f['U'], cut(ellipse(36,39,12,8), ellipse(36,39,5,3)),
                 cut(ellipse(70,33,12,8), ellipse(70,33,5,3)),
                 line([(22,69),(78,69)],5))
    # Broccoli tree: wide cloud crown and branching stout stem.
    f['V'] = union(poly((42,50),(59,50),(64,94),(37,94)),
                   line([(49,64),(23,43)],11), line([(53,65),(78,42)],11),
                   ellipse(23,38,19), ellipse(41,24,19), ellipse(63,24,19),
                   ellipse(79,39,18), ellipse(52,43,24,16))
    # Watermelon wedge: triangular cut face, bold rind gap and three seeds.
    f['W'] = blob([(50,6),(94,77),(81,89),(50,95),(19,89),(6,77)])
    f['W'] = cut(f['W'], curve([(17,77),(34,84),(66,84),(83,77)],5),
                 ellipse(50,39,3.6,5), ellipse(34,62,3.6,5,-20),
                 ellipse(66,62,3.6,5,20))
    # X: two plain chocolate fingers, separated by a generous gap.
    f['X'] = union(line([(34,14),(20,85)],17), line([(73,14),(59,85)],17))
    f['X'] = cut(f['X'], line([(33,25),(28,49)],5), line([(72,25),(67,49)],5))
    # Yogurt cup with broad sealed lid and spoon next to it.
    f['Y'] = union(poly((12,32),(65,32),(59,88),(21,88)),
                   line([(10,28),(68,28)],8),
                   ellipse(84,20,9,14), line([(84,28),(84,86)],7))
    f['Y'] = cut(f['Y'], ellipse(39,58,11,13))
    # Whole zucchini: long gently bowed body, blunt fruit end, stem cap.
    f['Z'] = union(blob([(21,84),(15,67),(23,45),(42,24),(63,12),(77,14),
                        (82,27),(70,44),(52,58),(40,80),(30,91)]),
                   line([(72,17),(83,6)],9))
    f['Z'] = cut(f['Z'], curve([(28,73),(38,53),(57,34)],5))
    return f


def rings_path(geom):
    parts = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
    result = []
    for p in parts:
        for ring in [p.exterior, *p.interiors]:
            coords = list(ring.coords)[:-1]
            result.append('M ' + ' L '.join(f'{x:.4f},{y:.4f}' for x,y in coords) + ' Z')
    return ' '.join(result)


def prepare(shape):
    # Normalize first. Round outward tips and inward notches with 0.98 mm
    # disks. The final opening prevents narrow joins
    # created by closing neighboring lobes. Rescale once at the end to 38 mm.
    shape = shape.buffer(0)
    x0,y0,x1,y1 = shape.bounds
    scale = 38 / max(x1-x0,y1-y0)
    shape = affinity.scale(shape, scale, scale, origin=(0,0))
    for _ in range(6):
        shape = shape.buffer(-.98, quad_segs=24).buffer(.98, quad_segs=24)
        shape = shape.buffer(.98, quad_segs=24).buffer(-.98, quad_segs=24)
    shape = shape.buffer(-.98, quad_segs=24).buffer(.98, quad_segs=24)
    shape = shape.simplify(.003, preserve_topology=True)
    x0,y0,x1,y1 = shape.bounds
    scale = 38 / max(x1-x0,y1-y0)
    shape = affinity.scale(shape, scale, scale, origin=(0,0))
    x0,y0,x1,y1 = shape.bounds
    return affinity.translate(shape, 20-(x0+x1)/2, 20-(y0+y1)/2)


def main():
    for category, drawings in [('animals',animals()), ('food',foods())]:
        for letter, raw in drawings.items():
            word = WORDS[category][ord(letter)-65]
            geom = prepare(raw)
            svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<svg xmlns="http://www.w3.org/2000/svg" '
                   'width="40mm" height="40mm" viewBox="0 0 40 40">\n'
                   f'  <title>{letter}: {word}</title>\n'
                   f'  <path fill="#000000" fill-rule="evenodd" d="{rings_path(geom)}"/>\n'
                   '</svg>\n')
            (ROOT/category/f'{letter}.svg').write_text(svg)
    print('Wrote 52 original silhouettes.')


if __name__ == '__main__':
    main()
