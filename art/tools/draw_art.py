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
    # B: front-facing teddy bear: round ears, broad head, paws and belly.
    a['B'] = union(ellipse(50,30,25,22), ellipse(29,12,10), ellipse(71,12,10),
                   ellipse(50,67,22,25), ellipse(24,59,10,20,22),
                   ellipse(76,59,10,20,-22), ellipse(31,89,14,10),
                   ellipse(69,89,14,10), ellipse(29,78,6), ellipse(71,78,6))
    a['B'] = cut(a['B'], ellipse(41,28,3.5), ellipse(59,28,3.5),
                 ellipse(50,40,5,3.5))
    # C: seated cat, two ears and a tall curling tail.
    a['C'] = union(ellipse(52,65,20,26), ellipse(52,31,17,15),
                   poly((35,29),(35,9),(49,21),(59,21),(70,9),(68,32)),
                   ellipse(58,88,20,6), line([(57,56),(62,87)],9),
                   curve([(36,80),(18,77),(13,58),(18,45)],9))
    a['C'] = cut(a['C'], ellipse(45,31,2.8), ellipse(59,31,2.8))
    # D: four-legged hound, raised curling tail and a long drooping ear.
    a['D'] = union(ellipse(49,51,29,14),
                   blob([(65,52),(65,34),(71,19),(85,15),(94,25),
                         (103,29),(104,39),(90,43),(82,57)]),
                   ellipse(69,36,8,18,12), ellipse(84,31,16),
                   line([(28,56),(24,86),(31,86)],8),
                   line([(42,60),(43,81),(49,81)],7),
                   line([(63,60),(62,86),(70,86)],8),
                   line([(76,53),(81,80),(88,80)],7),
                   curve([(23,48),(11,35),(10,18),(17,12)],8))
    a['D'] = cut(a['D'], ellipse(89,32,3.2),
                 curve([(76,28),(74,36),(76,43)],5.5))
    # E: unmistakable elephant trunk, big ear and pillarlike legs.
    a['E'] = union(ellipse(40,43,28,24), ellipse(69,39,20,21),
                   line([(24,55),(24,83)],12), line([(52,57),(52,83)],12),
                   curve([(81,36),(88,53),(88,73),(81,79),(76,72)],11),
                   curve([(16,38),(7,49),(7,60)],6))
    a['E'] = cut(a['E'], curve([(62,30),(55,35),(56,45),(62,49)],5),
                 ellipse(75,34,2.8))
    # F: the swept bushy tail is as large as the fox's entire torso.
    a['F'] = union(ellipse(64,54,22,13,-8),
                   blob([(48,56),(36,39),(16,26),(3,28),(12,54),
                         (27,71),(46,72),(57,63)]),
                   poly((76,55),(74,32),(76,9),(88,28),(97,13),
                        (97,34),(111,43),(95,51),(85,59)),
                   line([(52,62),(48,84),(56,84)],8),
                   line([(77,60),(81,84),(90,84)],8))
    a['F'] = cut(a['F'], ellipse(86,40,3.5))
    # G: goose with long upright neck and projecting bill.
    a['G'] = union(ellipse(39,61,26,18,-8),
                   curve([(55,59),(65,45),(63,23),(69,14),(78,16)],11),
                   ellipse(75,16,10,9), poly((80,14),(98,18),(82,22)),
                   poly((19,52),(4,44),(12,63)),
                   line([(39,75),(39,91),(51,91)],6))
    a['G'] = cut(a['G'], ellipse(75,16,3.1))
    # H: low barrel and huge flat-ended muzzle, with very short feet.
    a['H'] = union(ellipse(39,44,32,23),
                   blob([(62,40),(72,35),(85,38),(88,46),(105,48),
                         (109,54),(109,65),(103,70),(77,70),(66,61)]),
                   ellipse(71,36,5), ellipse(84,39,5),
                   line([(19,59),(19,75),(26,75)],11),
                   line([(38,61),(38,73)],9),
                   line([(57,59),(57,75),(64,75)],11),
                   line([(77,62),(77,73)],9), line([(10,44),(4,40)],6))
    a['H'] = cut(a['H'], ellipse(77,48,3.3), ellipse(98,60,3.3))
    # I: long lizard with four splayed limbs, curling tail and dorsal spikes.
    a['I'] = union(ellipse(66,45,23,9), ellipse(92,41,13,12),
                   blob([(44,43),(29,48),(14,58),(6,72),(9,85),(19,90),
                         (31,85),(34,77),(28,77),(23,83),(16,81),
                         (15,73),(23,64),(37,58),(51,52)]),
                   poly((45,40),(48,27),(56,38),(62,23),(69,36),
                        (77,25),(83,37),(90,32),(93,41)),
                   line([(54,44),(43,25),(33,23)],7.5),
                   line([(76,41),(80,21),(91,18)],7.5),
                   line([(55,50),(47,68),(57,73)],7.5),
                   line([(80,48),(89,63),(101,62)],7.5))
    a['I'] = cut(a['I'], ellipse(93,41,3.4))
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
    # L: front-facing head in a huge scalloped mane above a seated body.
    mane = union(ellipse(50,34,25),
                 *(ellipse(50+22*math.cos(t),34+22*math.sin(t),10)
                   for t in [i*math.tau/12 for i in range(12)]))
    a['L'] = union(mane, ellipse(50,75,22,22),
                   line([(40,65),(37,95),(46,95)],9),
                   line([(60,65),(63,95),(72,95)],9),
                   curve([(30,85),(6,83),(0,66),(2,54)],7),
                   ellipse(2,53,7,9,-15))
    a['L'] = cut(a['L'], cut(ellipse(50,34,23), ellipse(50,34,17)),
                 ellipse(43,29,3), ellipse(57,29,3), ellipse(50,42,3.5))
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
    # N: plump whale, raised flukes and a horizontal tusk > half its body.
    a['N'] = union(blob([(25,46),(38,32),(63,30),(82,37),(87,48),
                         (82,60),(66,68),(44,65),(29,56)]),
                   curve([(31,51),(20,43),(16,29)],9),
                   blob([(17,33),(5,28),(0,16),(11,17),(17,23),
                         (23,14),(34,12),(32,24),(23,33)]),
                   line([(80,44),(125,44)],9),
                   blob([(52,61),(58,78),(67,82),(70,73),(67,63)]))
    a['N'] = cut(a['N'], ellipse(72,47,4))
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
    # P: low body, broad beaver paddle, long duck bill and webbed feet.
    a['P'] = union(ellipse(56,48,26,13),
                   blob([(38,49),(20,36),(4,38),(0,47),(5,59),(22,64),(39,56)]),
                   ellipse(82,43,13,14),
                   blob([(89,43),(112,43),(118,48),(113,55),(91,55),(86,50)]),
                   poly((44,55),(36,68),(39,75),(48,71),(53,74),(59,68),(52,55)),
                   poly((73,53),(73,66),(82,74),(87,70),(94,70),(96,64),(84,54)))
    a['P'] = cut(a['P'], ellipse(82,43,3.4))
    # Q: round quail with its characteristic comma-shaped crest.
    a['Q'] = union(ellipse(44,57,26,23), ellipse(66,35,14,15),
                   poly((74,32),(91,38),(75,42)), poly((23,49),(6,39),(16,64)),
                   curve([(64,23),(65,10),(76,8)],6), ellipse(78,8,8,5,-20),
                   line([(42,75),(40,89),(48,89)],6),
                   line([(59,74),(61,89),(69,89)],6))
    a['Q'] = cut(a['Q'], ellipse(70,32,2.8))
    # R: only the dark raccoon mask is painted, with round ears and eye gaps.
    a['R'] = union(blob([(50,27),(29,22),(13,29),(4,41),(9,57),(24,64),
                         (38,55),(45,68),(50,72),(55,68),(62,55),(76,64),
                         (91,57),(96,41),(87,29),(71,22)]),
                   ellipse(23,17,11), ellipse(77,17,11))
    a['R'] = cut(a['R'], ellipse(25,43,6,4.5,-12), ellipse(75,43,6,4.5,12),
                 line([(50,24),(50,38)],6))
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
    # U: perched bird, broad umbrella crest and separate long throat wattle.
    a['U'] = union(ellipse(39,55,18,24,14),
                   poly((27,67),(12,94),(31,90),(46,70)),
                   blob([(43,50),(47,27),(62,24),(70,33),(64,50),(52,64)]),
                   ellipse(60,35,13,14),
                   blob([(34,23),(38,11),(53,4),(69,5),(82,13),(91,25),
                         (77,25),(65,23),(52,26)]),
                   poly((65,31),(87,35),(69,42)),
                   curve([(65,43),(72,56),(73,73)],8), ellipse(73,77,6,10),
                   line([(38,74),(42,90)],7), line([(51,73),(55,90)],7),
                   line([(31,93),(67,93)],6))
    a['U'] = cut(a['U'], ellipse(61,35,3.3))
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
    # Y: low shaggy yak with a shoulder hump and outward-curving horns.
    a['Y'] = union(blob([(12,42),(20,30),(43,24),(59,20),(72,27),(79,42),
                         (78,66),(70,70),(65,64),(58,72),(51,66),(44,73),
                         (37,66),(30,72),(23,66),(17,71),(11,61)]),
                   ellipse(84,53,13,17,-18), ellipse(94,65,13,8),
                   curve([(86,47),(84,29),(91,15)],8),
                   curve([(98,48),(113,37),(114,22)],8),
                   line([(25,63),(24,84),(31,84)],9),
                   line([(63,64),(66,84),(73,84)],9),
                   curve([(13,42),(4,52),(4,70)],8), ellipse(4,72,5,8))
    a['Y'] = cut(a['Y'], ellipse(87,54,3.4))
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
    # Straight tapered carrot, short leafy crown, horizontal ridge gaps.
    f['C'] = union(blob([(31,29),(50,25),(69,29),(67,45),(59,72),
                         (52,97),(48,97),(40,72),(33,46)]),
                   ellipse(37,18,6,14,-35), ellipse(50,12,6,17),
                   ellipse(64,18,6,14,35))
    f['C'] = cut(f['C'], line([(43,41),(55,41)],5.5),
                 line([(48,58),(53,58)],5.5))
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
    # Inverted triangle of six large round grapes, plus stem and one leaf.
    f['G'] = union(*(ellipse(x,y,15) for x,y in
                   [(24,33),(50,33),(76,33),(37,57),(63,57),(50,81)]),
                   curve([(49,29),(48,12),(54,1)],7), ellipse(69,11,16,7,-20))
    f['G'] = cut(f['G'], *(ellipse(x,y,3.5) for x,y in
                  [(37,40),(63,40),(50,64)]))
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
    # Folded half-circle, straight side uppermost with exposed wavy cheese.
    f['Q'] = union(blob([(6,29),(94,29),(88,49),(72,66),(50,72),
                         (28,66),(12,49)]),
                   blob([(7,30),(13,19),(23,24),(33,18),(44,24),
                         (55,18),(66,24),(77,18),(88,24),(94,30)]))
    f['Q'] = cut(f['Q'], ellipse(28,40,6,3.5,-25),
                 ellipse(60,38,7,3.5,12), ellipse(49,56,7,3.5,-15))
    # Thimble-shaped raspberry with scalloped drupelets and a grid of gaps.
    f['R'] = union(*(ellipse(x,y,12.5) for x,y in
                  [(30,32),(50,32),(70,32),(23,50),(42,50),(61,50),(80,50),
                   (31,68),(50,68),(69,68),(40,84),(60,84),(50,92)]),
                   poly((26,26),(30,10),(43,21),(50,6),(58,21),
                        (73,11),(76,28)))
    f['R'] = cut(f['R'], *(ellipse(x,y,3.5) for x,y in
                  [(30,34),(50,34),(70,34),(23,52),(42,52),(61,52),(80,52),
                   (32,70),(51,70),(70,70),(42,87),(60,87)]))
    # Strawberry has a continuous taper and exactly four seed holes.
    f['S'] = union(blob([(50,29),(29,23),(12,36),(17,60),(35,83),(50,96),
                        (65,83),(83,60),(88,36),(71,23)]),
                   poly((24,26),(22,12),(42,19),(50,4),(58,19),(78,12),(76,27)))
    f['S'] = cut(f['S'], ellipse(31,43,3.4,4.5,-20), ellipse(66,43,3.4,4.5,20),
                 ellipse(40,64,3.4,4.5,-20), ellipse(60,72,3.4,4.5,20))
    f['T'] = union(ellipse(50,57,41,33),
                   poly((27,29),(25,14),(43,22),(53,7),(59,24),(80,18),(73,34)),
                   line([(53,22),(56,5)],6))
    # Short round cake: pineapple rings on a shallow top, no face-like marks.
    f['U'] = union(poly((5,37),(95,37),(95,66),(5,66)),
                   ellipse(50,37,45,24), ellipse(50,66,45,13),
                   ellipse(21,17,5), ellipse(81,23,5), ellipse(53,11,5))
    f['U'] = cut(f['U'],
                 cut(ellipse(25,38,13,10), ellipse(25,38,5,3.5)),
                 cut(ellipse(56,29,12,10), ellipse(56,29,4.5,3.5)),
                 cut(ellipse(79,46,11,9), ellipse(79,46,4,3.3)))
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
