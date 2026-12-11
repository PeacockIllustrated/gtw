import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from england_pack import *

I4 = Matrix.Identity(4)
BARK = mat("#5b4632", 0.9); BARK_D = mat("#3f3226", 0.9); BIRCH = mat("#e6e3d8", 0.8)
PLANEB = mat("#a39c84", 0.9); PINEB = mat("#8a5a3c", 0.9); DEADW = mat("#8d8577", 0.9)
L1 = mat("#3f7a2c", 0.9); L2 = mat("#4f8f35", 0.9); L3 = mat("#2f6426", 0.9); L4 = mat("#6aa23f", 0.9)
DARKL = mat("#1f4a26", 0.9); PINEL = mat("#2c5a3a", 0.9); WILLOW = mat("#7fa64a", 0.9)
AUT1 = mat("#c8782a", 0.9); AUT2 = mat("#d9a233", 0.9); AUT3 = mat("#a8481f", 0.9)
BLOSSOM = mat("#f4c6d6", 0.8); BLOSSOM2 = mat("#f9dfe8", 0.8)
STONE = mat("#8e8a7e", 0.95); STONE2 = mat("#a39d8c", 0.95); STONE3 = mat("#777468", 0.95)
STRAW = mat("#d8b860", 0.9); STRAW2 = mat("#c4a04a", 0.9); WATER = mat("#3f6f7f", 0.15)
SOIL = mat("#4a3524", 0.95); GRASS = mat("#5f9a3c", 0.95); GRASSD = mat("#7c8f3f", 0.95)
FENCE = mat("#8a6d4a", 0.85); GALV = mat("#aab0b4", 0.4, 0.7)
PINK = mat("#e2548a", 0.6); PURPLE = mat("#7a5fc0", 0.6); FLRED = mat("#d62a2a", 0.6)
BLUEB = mat("#5a63c8", 0.6); DAFF = mat("#f6d21f", 0.6); FLWHITE = mat("#f6f4ea", 0.6)
WOOL = mat("#ece8dc", 0.95); SKINP = mat("#eeb0a6", 0.8); COWBR = mat("#8a4f2a", 0.8)
HORSE = mat("#6b3f22", 0.7); FOX = mat("#c8601e", 0.8); SQ = mat("#b5521f", 0.8)
BEAK = mat("#e89a1c", 0.5); HEDGEH = mat("#6a5540", 0.9); RABBIT = mat("#9c8468", 0.9)


def nat(name, fn, note=""):
    p = Part(name); fn(p); p.M = I4.copy(); register("nature", name, [p.finish()], note)


def blob(p, m, r, c, s=(1, 1, 0.8), u=7, v=5):
    p.sphere(m, r, c, s, u, v)
    for f in p.bm.faces[-(u * v):]:
        f.smooth = False


def limb(p, m, a, b, r0, r1, segs=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    p.M = Matrix.Translation(a) @ q
    p.cyl(m, r0, d.length, (0, 0, d.length / 2), "z", segs, r1)
    p.M = I4.copy()


def broadleaf(seed, H=12, R=4.5, trunk=0.45, bark=BARK, leaves=(L1, L2, L3), clear=0.3, nblob=7, flat=0.8, fruit=None, bare=False):
    def f(p):
        rg = random.Random(seed)
        th = H * clear
        limb(p, bark, (0, 0, 0), (0, 0, th), trunk, trunk * 0.7, 8)
        p.zc(bark, trunk * 1.5, 0, 0.35, segs=8, r2=trunk)
        cz = th + (H - th) * 0.5
        tips = []
        for i in range(nblob):
            a = i * 2.4 + rg.uniform(-0.3, 0.3)
            rr = R * rg.uniform(0.3, 0.6) if i else 0
            z = cz + (H - th) * rg.uniform(-0.25, 0.3) if i else H - R * 0.55
            tips.append((Vector((math.cos(a) * rr, math.sin(a) * rr, z)), R * rg.uniform(0.48, 0.66)))
        for c, br in tips:
            limb(p, bark, (0, 0, th - 0.2), c, trunk * 0.5, trunk * (0.1 if bare else 0.22), 5)
            if bare:
                for k in range(3):
                    e = c + Vector((rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(0.3, 1))) * br * 0.9
                    limb(p, bark, c, e, trunk * 0.1, 0.02, 4)
            else:
                blob(p, rg.choice(leaves), br, c, (1, 1, flat))
                if fruit:
                    for k in range(3):
                        a = rg.uniform(0, 6.28); zz = rg.uniform(-0.4, 0.2)
                        e = c + Vector((math.cos(a) * br * 0.95, math.sin(a) * br * 0.95, zz * br))
                        p.sphere(fruit, 0.08, e, (1, 1, 1), 4, 2)
    return f


def conifer(H, R, leaf, bark=BARK, tiers=4, clear=0.12, segs=8):
    def f(p):
        p.zc(bark, R * 0.12 + 0.08, 0, H * 0.6, segs=6, r2=0.05)
        z0 = H * clear; step = (H - z0) / tiers
        for i in range(tiers):
            r = R * (1 - i / tiers * 0.75)
            p.zc(leaf, r, z0 + i * step * 0.85, z0 + i * step * 0.85 + step * 1.5 if i < tiers - 1 else H, segs=segs, r2=r * 0.25 if i < tiers - 1 else 0.02)
    return f


def columnar(H, R, leaf, bark=BARK):
    def f(p):
        p.zc(bark, 0.2, 0, H * 0.3, segs=6)
        p.zc(leaf, R * 0.6, H * 0.08, H * 0.4, segs=8, r2=R)
        p.zc(leaf, R, H * 0.4, H * 0.7, segs=8, r2=R * 0.8)
        p.zc(leaf, R * 0.8, H * 0.7, H, segs=8, r2=0.05)
    return f


def scots_pine(p):
    limb(p, PINEB, (0, 0, 0), (0.4, 0, 10), 0.3, 0.16, 7)
    for c, r in (((0.4, 0, 11.5), 2.6), ((-1.6, 0.8, 10.2), 1.8), ((2.2, -0.6, 10), 1.9), ((0.2, 1.8, 9.4), 1.5)):
        limb(p, PINEB, (0.3, 0, 8.5), c, 0.12, 0.06, 5)
        blob(p, PINEL, r, c, (1, 1, 0.45))
    limb(p, PINEB, (0.2, 0, 5), (-1.2, 0.3, 5.8), 0.07, 0.03, 4)


def willow(p):
    rg = random.Random(5)
    limb(p, BARK, (0, 0, 0), (0.2, 0, 3.5), 0.5, 0.35, 8)
    blob(p, WILLOW, 3.6, (0.2, 0, 6.2), (1, 1, 0.7), 8, 5)
    for i in range(10):
        a = i * 0.628
        x, y = 0.2 + math.cos(a) * 3.3, math.sin(a) * 3.3
        limb(p, BARK, (0.2, 0, 3.4), (x * 0.6, y * 0.6, 5.6), 0.12, 0.05, 4)
        z1 = rg.uniform(0.6, 1.6)
        p.M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z")
        p.cyl(WILLOW if i % 2 else L4, 0.55, 5.8 - z1, (0, 0, (5.8 + z1) / 2), "z", 5, 0.9)
        p.M = I4.copy()


def yew(p):
    limb(p, mat("#6a4030", 0.9), (0, 0, 0), (0, 0, 2), 0.6, 0.45, 8)
    for c, r in (((0, 0, 4.2), 3.2), ((2, 0.5, 3.4), 2.2), ((-2, -0.4, 3.5), 2.3), ((0.3, -1.8, 3.2), 2.0), ((0, 0.4, 6.2), 2.0)):
        blob(p, DARKL, r, c, (1, 1, 0.75))


def street_tree(p):
    p.zc(BARK, 0.05, 0, 2.6, segs=6)
    blob(p, L2, 0.9, (0, 0, 3.2), (1, 1, 1.1)); blob(p, L1, 0.6, (0.3, 0.1, 3.9))
    for s in (-1, 1):
        p.zc(WOOD, 0.04, 0, 1.5, x=s * 0.3, segs=5)
    p.box(BLACK, (-0.3, -0.02, 1.3), (0.3, 0.02, 1.36))
    for i in range(8):
        a = i * math.pi / 4
        p.zc(DGREY, 0.012, 0, 1.2, x=math.cos(a) * 0.2, y=math.sin(a) * 0.2, segs=4)
    for z in (0.3, 1.18):
        p.zc(DGREY, 0.21, z, z + 0.03, segs=8)
    p.box(DGREY, (-0.6, -0.6, 0), (0.6, 0.6, 0.02))


def dead_tree(p):
    limb(p, DEADW, (0, 0, 0), (0.3, 0, 5), 0.4, 0.2, 7)
    for b in ((1.8, 0.4, 7), (-1.5, -0.5, 6.5), (0.2, 1.4, 6), (-0.8, 0.9, 3.8)):
        limb(p, DEADW, (0.25, 0, min(4.8, b[2] - 1.5)), b, 0.14, 0.03, 5)
    limb(p, DEADW, (1.0, 0.2, 6), (2.4, -0.4, 6.4), 0.06, 0.02, 4)


def stump(p):
    p.zc(BARK, 0.5, 0, 0.45, segs=9, r2=0.38)
    p.zc(mat("#c9a878", 0.9), 0.36, 0.45, 0.46, segs=9)
    for a in (0.3, 2.2, 4.3):
        limb(p, BARK, (0, 0, 0.2), (math.cos(a) * 0.8, math.sin(a) * 0.8, 0), 0.16, 0.05, 5)


def log(p):
    p.cyl(BARK, 0.28, 3.2, (0, 0, 0.27), "x", 8, 0.24)
    p.cyl(mat("#c9a878", 0.9), 0.24, 0.02, (1.6, 0, 0.27), "x", 8)
    limb(p, BARK, (-0.4, 0, 0.35), (-0.7, 0.5, 0.9), 0.08, 0.05, 5)
    blob(p, mat("#5e8f3a"), 0.2, (0.5, 0.05, 0.5), (1.6, 0.8, 0.3))


def hedge(leaf, rough=False, flowers=None):
    def f(p):
        rg = random.Random(3)
        if not rough:
            p.box(leaf, (-1, -0.35, 0.05), (1, 0.35, 1.5)); p.box(BARK_D, (-0.9, -0.1, 0), (0.9, 0.1, 0.1))
        else:
            for i in range(5):
                x = -0.8 + i * 0.4
                blob(p, leaf if i % 2 else L3, rg.uniform(0.5, 0.62), (x, rg.uniform(-0.08, 0.08), rg.uniform(0.8, 1.15)), (0.9, 0.85, 1.6))
                if flowers:
                    for k in range(4):
                        p.sphere(flowers, 0.06, (x + rg.uniform(-0.3, 0.3), rg.choice((-0.45, 0.45)), rg.uniform(0.6, 1.5)), (1, 1, 1), 5, 3)
    return f


def bush(leaf, r=0.9, n=4, flowers=None, fr=0.09, seed=1, flat=0.8):
    def f(p):
        rg = random.Random(seed)
        for i in range(n):
            a = i * 6.28 / n
            d = r * 0.45 if n > 1 else 0
            br = r * rg.uniform(0.55, 0.7)
            c = Vector((math.cos(a) * d, math.sin(a) * d, br * flat * 0.85))
            blob(p, leaf, br, c, (1, 1, flat))
            if flowers:
                for k in range(5):
                    b = rg.uniform(0, 6.28); e = rg.uniform(0.2, 1.2)
                    p.sphere(flowers, fr, c + Vector((math.cos(b) * math.cos(e) * br, math.sin(b) * math.cos(e) * br, math.sin(e) * br * flat)), (1, 1, 1), 5, 3)
    return f


def tuft(m, n=9, h=0.7, spread=0.25, tip=None, seed=2, w=0.03):
    def f(p):
        rg = random.Random(seed)
        for i in range(n):
            a = rg.uniform(0, 6.28); d = rg.uniform(0, spread); hh = h * rg.uniform(0.6, 1)
            b = Vector((math.cos(a) * d, math.sin(a) * d, 0))
            e = b + Vector((math.cos(a) * hh * 0.3, math.sin(a) * hh * 0.3, hh))
            limb(p, m, b, e, w, 0.004, 3)
            if tip:
                p.M = Matrix.Translation(e)
                p.zc(tip, 0.022, -0.12, 0.06, segs=4); p.M = I4.copy()
    return f


def patch(flower, n=12, h=0.3, r=0.6, fr=0.045, seed=4):
    def f(p):
        rg = random.Random(seed)
        for i in range(n):
            a = rg.uniform(0, 6.28); d = r * math.sqrt(rg.uniform(0, 1)); x, y = math.cos(a) * d, math.sin(a) * d
            hh = h * rg.uniform(0.7, 1.1)
            limb(p, L2, (x, y, 0), (x + 0.03, y, hh), 0.012, 0.008, 3)
            p.sphere(flower, fr, (x + 0.03, y, hh), (1, 1, 0.8), 5, 3)
            limb(p, L1, (x, y, 0), (x - 0.08, y + 0.05, hh * 0.7), 0.02, 0.003, 3)
    return f


def fern(p):
    for i in range(8):
        a = i * 0.785
        p.M = Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(-0.9, 4, "X")
        p.prism(L2 if i % 2 else L1, [(-0.12, 0.25), (0.12, 0.25), (0, 0.95)], -0.005, 0.005, "y")
        p.box(L3, (-0.012, -0.012, 0), (0.012, 0.012, 0.3))
        p.M = I4.copy()


def topiary_ball(p):
    p.zc(mat("#b5633c", 0.8), 0.2, 0, 0.35, segs=8, r2=0.26); p.zc(BARK, 0.03, 0.3, 0.6, segs=5)
    p.sphere(DARKL, 0.4, (0, 0, 0.85), (1, 1, 1), 8, 6)


def topiary_cone(p):
    p.zc(mat("#b5633c", 0.8), 0.2, 0, 0.35, segs=8, r2=0.26)
    p.zc(DARKL, 0.35, 0.33, 1.6, segs=8, r2=0.03)


def flower_bed(p):
    rg = random.Random(8)
    p.zc(SOIL, 1.2, 0, 0.12, segs=12, r2=1.1)
    for i in range(20):
        a = rg.uniform(0, 6.28); d = math.sqrt(rg.uniform(0, 1)); x, y = math.cos(a) * d, math.sin(a) * d
        blob(p, L2, 0.14, (x, y, 0.2), (1, 1, 0.8), 5, 3)
        p.sphere(rg.choice((FLRED, DAFF, PURPLE, PINK, FLWHITE)), 0.07, (x, y, 0.36), (1, 1, 0.7), 5, 3)


def basket(p):
    p.box(BLACK, (-0.02, 0, 2.5), (0.02, 0.05, 2.9)); p.box(BLACK, (-0.015, -0.5, 2.82), (0.015, 0.03, 2.86))
    for a in (0, 2.09, 4.19):
        limb(p, BLACK, (0, -0.45, 2.82), (math.cos(a) * 0.2, -0.45 + math.sin(a) * 0.2, 2.45), 0.006, 0.006, 3)
    p.zc(mat("#5a4630", 0.9), 0.12, 2.25, 2.45, y=-0.45, segs=8, r2=0.22)
    rg = random.Random(1)
    blob(p, L2, 0.26, (0, -0.45, 2.48), (1, 1, 0.6))
    for i in range(9):
        a = i * 0.7
        p.sphere(rg.choice((FLRED, PURPLE, PINK, FLWHITE)), 0.06, (math.cos(a) * 0.24, -0.45 + math.sin(a) * 0.24, 2.48 + rg.uniform(-0.15, 0.12)), (1, 1, 1), 5, 3)


# ---- countryside
def stone_wall(p):
    rg = random.Random(11)
    for row in range(5):
        x = -1.0; z = row * 0.22
        while x < 1.0:
            w = min(rg.uniform(0.25, 0.5), 1.0 - x)
            t = 0.3 - row * 0.02 + rg.uniform(-0.02, 0.02)
            p.box(rg.choice((STONE, STONE2, STONE3)), (x, -t, z), (x + w, t, z + 0.22))
            x += w
    for i in range(10):
        x = -1 + i * 0.2
        p.M = Matrix.Translation((x + 0.1, 0, 1.1)) @ Matrix.Rotation(rg.uniform(-0.15, 0.15), 4, "Y")
        p.box(rg.choice((STONE, STONE3)), (-0.07, -0.2, 0), (0.07, 0.2, rg.uniform(0.16, 0.24))); p.M = I4.copy()


def farm_gate(p):
    for x in (-1.9, 1.9):
        p.box(FENCE, (x - 0.09, -0.09, 0), (x + 0.09, 0.09, 1.45))
    for i in range(5):
        z = 0.2 + i * 0.25
        p.box(GALV, (-1.78, -0.025, z), (1.78, 0.025, z + 0.07))
    for x in (-1.75, 0, 1.75):
        p.box(GALV, (x - 0.035, -0.03, 0.15), (x + 0.035, 0.03, 1.3))
    limb(p, GALV, (-1.75, 0.03, 0.2), (0, 0.03, 1.25), 0.025, 0.025, 4); limb(p, GALV, (1.75, 0.03, 0.2), (0, 0.03, 1.25), 0.025, 0.025, 4)


def rail_fence(p):
    for x in (-1.2, 0, 1.2):
        p.box(FENCE, (x - 0.06, -0.06, 0), (x + 0.06, 0.06, 1.2))
    for z in (0.35, 0.7, 1.05):
        p.box(FENCE, (-1.3, 0.06, z - 0.05), (1.3, 0.09, z + 0.05))


def stile(p):
    rail_fence(p)
    p.box(WOOD, (-0.45, -0.6, 0.38), (-0.2, 0.6, 0.42)); p.box(WOOD, (0.2, -0.45, 0.68), (0.45, 0.45, 0.72))
    for y in (-0.5, 0.5):
        p.box(FENCE, (-0.36, y - 0.04, 0), (-0.28, y + 0.04, 0.38))
    for y in (-0.35, 0.35):
        p.box(FENCE, (0.28, y - 0.04, 0), (0.36, y + 0.04, 0.68))
    p.box(FENCE, (0.55, -0.05, 0), (0.63, 0.05, 1.7))


def hay_bale(p):
    p.cyl(STRAW, 0.65, 1.2, (0, 0, 0.65), "x", 12)
    for x in (-0.61, 0.61):
        p.cyl(STRAW2, 0.4, 0.01, (x, 0, 0.65), "x", 10)


def bale_stack(p):
    def b(x, y, z, rot=False):
        dx, dy = (0.45, 0.225) if not rot else (0.225, 0.45)
        p.box(STRAW, (x - dx, y - dy, z), (x + dx, y + dy, z + 0.36))
        p.box(STRAW2, (x - dx - 0.003, y - dy - 0.003, z + 0.1), (x + dx + 0.003, y + dy + 0.003, z + 0.12))
    for z in (0, 0.37):
        for y in (-0.47, 0, 0.47):
            for x in (-0.46, 0.46):
                b(x, y, z)
    b(0, -0.24, 0.74); b(0, 0.24, 0.74); b(0.3, 0, 1.11, True)


def trough(p):
    p.box(GALV, (-1, -0.3, 0.15), (1, 0.3, 0.2)); 
    for y in (-0.3, 0.27):
        p.box(GALV, (-1, y, 0.2), (1, y + 0.03, 0.6))
    for x in (-1, 0.97):
        p.box(GALV, (x, -0.3, 0.2), (x + 0.03, 0.3, 0.6))
    p.box(WATER, (-0.97, -0.27, 0.5), (0.97, 0.27, 0.53))
    for x in (-0.8, 0.8):
        p.box(DGREY, (x - 0.04, -0.28, 0), (x + 0.04, 0.28, 0.15))


def scarecrow(p):
    p.zc(WOOD, 0.035, 0, 1.75, segs=5); p.box(WOOD, (-0.8, -0.03, 1.38), (0.8, 0.03, 1.44))
    p.box(mat("#7a3b2a", 0.9), (-0.25, -0.12, 0.85), (0.25, 0.12, 1.5))
    p.box(mat("#7a3b2a", 0.9), (-0.7, -0.07, 1.33), (0.7, 0.07, 1.5))
    p.box(mat("#35486a", 0.9), (-0.22, -0.1, 0.35), (-0.03, 0.1, 0.87)); p.box(mat("#35486a", 0.9), (0.03, -0.1, 0.35), (0.22, 0.1, 0.87))
    p.sphere(mat("#cfae7a", 0.9), 0.15, (0, 0, 1.66), (1, 1, 1.05), 7, 5)
    p.zc(STRAW2, 0.3, 1.74, 1.76, segs=9); p.zc(STRAW2, 0.14, 1.76, 1.92, segs=8, r2=0.1)
    for s in (-1, 1):
        p.zc(STRAW, 0.05, 1.3, 1.45, x=s * 0.78, segs=4, r2=0.02)
        p.sphere(BLACK, 0.02, (s * 0.06, 0.14, 1.69), (1, 1, 1), 4, 3)


def fingerpost(p):
    p.box(FENCE, (-0.05, -0.05, 0), (0.05, 0.05, 2.3)); p.prism(FENCE, [(-0.05, 2.3), (0.05, 2.3), (0, 2.38)], -0.05, 0.05, "y")
    p.prism(FENCE, [(0.05, 2.0), (0.8, 2.0), (0.92, 2.08), (0.8, 2.16), (0.05, 2.16)], -0.02, 0.02, "y")
    p.text(WHITE, "Public Footpath", 0.07, (0.44, 0.022, 2.08), "+y")
    p.prism(FENCE, [(-0.05, 1.76), (-0.7, 1.76), (-0.82, 1.84), (-0.7, 1.92), (-0.05, 1.92)], -0.02, 0.02, "y")


def trig(p):
    p.box(CONC, (-0.35, -0.35, 0), (0.35, 0.35, 0.08))
    p.zc(mat("#c9c7bd", 0.9), 0.3, 0.08, 1.2, segs=4, r2=0.2); p.zc(GOLD, 0.05, 1.2, 1.215, segs=6)


def boulder(seed, r):
    def f(p):
        rg = random.Random(seed)
        blob(p, STONE, r, (0, 0, r * 0.45), (1.2, 0.9, 0.7), 6, 4)
        blob(p, STONE3, r * 0.6, (r * 0.6, rg.uniform(-0.3, 0.3) * r, r * 0.25), (1, 1.1, 0.7), 5, 4)
        if seed > 1:
            blob(p, STONE2, r * 0.5, (-r * 0.5, r * 0.5, r * 0.2), (1, 1, 0.7), 5, 4)
    return f


def outcrop(p):
    rg = random.Random(21)
    for i in range(7):
        a = i * 0.9; d = rg.uniform(0, 2.2); h = rg.uniform(0.8, 2.8) * (1 - d / 3.5)
        p.M = Matrix.Translation((math.cos(a) * d, math.sin(a) * d, 0)) @ Matrix.Rotation(rg.uniform(0, 3), 4, "Z") @ Matrix.Rotation(rg.uniform(-0.2, 0.2), 4, "X")
        w = rg.uniform(0.8, 1.5)
        p.zc(rg.choice((STONE, STONE2, STONE3)), w, -0.2, h, segs=5, r2=w * 0.6); p.M = I4.copy()
    blob(p, GRASS, 0.9, (0.3, 0.2, 2.5), (1.2, 1, 0.25), 6, 4)


def pond(p):
    p.zc(mat("#5a6b3a", 0.95), 3.2, 0, 0.06, segs=14, r2=3.0); p.zc(WATER, 2.8, 0.06, 0.08, segs=14)
    rg = random.Random(6)
    for i in range(7):
        a = rg.uniform(0, 6.28); d = rg.uniform(0.5, 2.3); x, y = math.cos(a) * d, math.sin(a) * d
        p.zc(L2, 0.22, 0.08, 0.095, x=x, y=y, segs=7)
        if i % 2:
            p.sphere(FLWHITE, 0.07, (x, y, 0.13), (1, 1, 0.7), 5, 3)
    for i in range(6):
        a = 2 + i * 0.25
        limb(p, GRASSD, (math.cos(a) * 2.85, math.sin(a) * 2.85, 0), (math.cos(a) * 2.9, math.sin(a) * 2.9, 1.3), 0.03, 0.005, 3)
        p.zc(BARK_D, 0.025, 1.05, 1.22, x=math.cos(a) * 2.895, y=math.sin(a) * 2.895, segs=4)
    for a in (0.3, 4.5):
        blob(p, STONE, 0.35, (math.cos(a) * 3, math.sin(a) * 3, 0.12), (1, 1, 0.6), 5, 4)


def bridge(p):
    pts = [(-3.5, 0), (-3.5, 0.9), (-1.5, 1.55), (1.5, 1.55), (3.5, 0.9), (3.5, 0)]
    arch = [(1.6 * math.cos(math.pi * i / 6), 1.15 * math.sin(math.pi * i / 6)) for i in range(7)]
    for half in (0, 1):
        a = arch[:4] if half == 0 else arch[3:]
        outer = [(3.5, 0), (3.5, 0.9), (1.5, 1.55), (0, 1.55)] if half == 0 else [(0, 1.55), (-1.5, 1.55), (-3.5, 0.9), (-3.5, 0)]
        p.prism(STONE, (outer if half == 0 else outer) + (list(reversed(a))), -1.3, 1.3, "y") if half == 0 else p.prism(STONE, list(reversed(a)) + outer if False else outer + list(reversed(a)), -1.3, 1.3, "y")
    for y in (-1.3, 1.05):
        p.prism(STONE2, [(-3.5, 0.9), (-1.5, 1.55), (1.5, 1.55), (3.5, 0.9), (3.5, 1.7), (1.5, 2.35), (-1.5, 2.35), (-3.5, 1.7)], y, y + 0.25, "y")
        for x in (-3.5, 3.5):
            p.box(STONE3, (x - 0.2, y - 0.03, 0), (x + 0.2, y + 0.28, 1.9))
    p.box(WATER, (-1.6, -2.2, 0), (1.6, 2.2, 0.03))


# ---- park and garden
def swings(p):
    for x in (-1.6, 1.6):
        for s in (-1, 1):
            limb(p, GREEN, (x, s * 0.9, 0), (x, 0, 2.3), 0.035, 0.035, 5)
    p.cyl(GREEN, 0.04, 3.3, (0, 0, 2.3), "x", 6)
    for x in (-0.7, 0.7):
        for s in (-0.22, 0.22):
            p.zc(DGREY, 0.008, 0.5, 2.3, x=x + s, segs=3)
        p.box(BLACK, (x - 0.25, -0.09, 0.47), (x + 0.25, 0.09, 0.5))


def slide(p):
    p.prism(GALV, [(-0.2, 1.7), (-0.2, 1.74), (2.6, 0.24), (3.0, 0.24), (3.0, 0.2), (2.55, 0.2)], -0.25, 0.25, "x")
    for x in (-0.28, 0.25):
        p.prism(RED, [(-0.2, 1.7), (-0.2, 1.88), (2.6, 0.38), (2.6, 0.2)], x, x + 0.03, "x")
        p.box(RED, (x, -0.9, 1.7), (x + 0.03, -0.2, 2.5))
        limb(p, BLUE, (x + 0.015, -0.9, 1.7), (x + 0.015, -1.6, 0), 0.03, 0.03, 4)
        p.zc(BLUE, 0.03, 0, 1.7, x=x + 0.015, y=-0.25, segs=4)
    p.box(GALV, (-0.25, -0.9, 1.68), (0.25, -0.2, 1.72))
    for i in range(6):
        z = 0.25 + i * 0.25; y = -1.6 + 0.7 * z / 1.7
        p.box(GALV, (-0.25, y - 0.05, z), (0.25, y + 0.05, z + 0.02))


def roundabout(p):
    p.zc(DGREY, 0.1, 0, 0.3, segs=8); p.zc(BLUE, 1.2, 0.3, 0.36, segs=12); p.zc(YELLOW, 0.05, 0.36, 1.0, segs=6)
    for i in range(4):
        a = i * math.pi / 2 + 0.4; x, y = math.cos(a), math.sin(a)
        p.zc(YELLOW, 0.02, 0.36, 1.0, x=x * 1.05, y=y * 1.05, segs=4)
        limb(p, YELLOW, (0, 0, 0.98), (x * 1.05, y * 1.05, 0.98), 0.02, 0.02, 4)


def seesaw(p):
    p.prism(BLUE, [(-0.2, 0), (0.2, 0), (0, 0.5)], -0.12, 0.12, "y")
    p.M = Matrix.Translation((0, 0, 0.52)) @ Matrix.Rotation(0.18, 4, "Y")
    p.box(RED, (-1.6, -0.1, -0.03), (1.6, 0.1, 0.03))
    for x in (-1.15, 1.15):
        p.box(YELLOW, (x - 0.015, -0.15, 0.03), (x + 0.015, 0.15, 0.25))
    p.M = I4.copy()


def picnic(p):
    for y in (-0.33, -0.11, 0.11, 0.33):
        p.box(WOOD, (-0.9, y - 0.1, 0.72), (0.9, y + 0.1, 0.76))
    for y in (-0.75, 0.75):
        p.box(WOOD, (-0.9, y - 0.13, 0.42), (0.9, y + 0.13, 0.46))
    for x in (-0.7, 0.7):
        p.box(FENCE, (x - 0.03, -0.88, 0.36), (x + 0.03, 0.88, 0.42))
        for s in (-1, 1):
            limb(p, FENCE, (x, s * 0.6, 0), (x, s * 0.25, 0.72), 0.04, 0.04, 4)


def bandstand(p):
    p.zc(mat("#a8553a", 0.9), 3.6, 0, 0.8, segs=8); p.zc(CONC, 3.7, 0.8, 0.9, segs=8)
    for i in range(8):
        a = i * math.pi / 4; x, y = math.cos(a) * 3.3, math.sin(a) * 3.3
        p.zc(GREEN, 0.07, 0.9, 3.6, x=x, y=y, segs=6); p.zc(GOLD, 0.1, 3.5, 3.6, x=x, y=y, segs=6)
        if i != 2:
            b = (i + 1) * math.pi / 4
            limb(p, GREEN, (x, y, 1.8), (math.cos(b) * 3.3, math.sin(b) * 3.3, 1.8), 0.03, 0.03, 4)
            limb(p, GREEN, (x, y, 1.3), (math.cos(b) * 3.3, math.sin(b) * 3.3, 1.3), 0.02, 0.02, 4)
    p.zc(GREEN, 3.9, 3.6, 3.75, segs=8); p.zc(mat("#4a6b5f", 0.5, 0.4), 3.9, 3.75, 5.0, segs=8, r2=0.6)
    p.zc(mat("#4a6b5f", 0.5, 0.4), 0.6, 5.0, 5.4, segs=8, r2=0.1); p.zc(GOLD, 0.03, 5.4, 6.0, segs=4)
    for i in range(3):
        p.box(CONC, (-0.8, 3.35 + i * 0.3, 0), (0.8, 3.65 + i * 0.3, 0.6 - i * 0.2))


def bird_table(p):
    p.zc(WOOD, 0.035, 0, 1.4, segs=5); p.box(WOOD, (-0.25, -0.03, 0), (0.25, 0.03, 0.05)); p.box(WOOD, (-0.03, -0.25, 0), (0.03, 0.25, 0.05))
    p.box(WOOD, (-0.25, -0.2, 1.4), (0.25, 0.2, 1.43))
    for x in (-0.2, 0.2):
        for y in (-0.15, 0.15):
            p.box(WOOD, (x - 0.012, y - 0.012, 1.43), (x + 0.012, y + 0.012, 1.65))
    p.prism(FENCE, [(-0.3, 1.65), (0.3, 1.65), (0, 1.85)], -0.25, 0.25, "y")


def gnome(p):
    p.zc(mat("#2a4f9c"), 0.1, 0.04, 0.3, segs=7, r2=0.08); p.box(BLACK, (-0.09, -0.06, 0), (0.09, 0.1, 0.05))
    p.sphere(mat("#e8b89a"), 0.075, (0, 0, 0.36), (1, 1, 1), 7, 5)
    p.zc(FLWHITE, 0.07, 0.24, 0.35, y=0.045, segs=5, r2=0.02) 
    p.zc(FLRED, 0.08, 0.4, 0.62, segs=7, r2=0.005)
    for s in (-1, 1):
        p.sphere(mat("#2a4f9c"), 0.035, (s * 0.11, 0, 0.22), (1, 1, 1.6), 5, 3)


def washing_line(p):
    p.zc(GALV, 0.025, 0, 2.0, segs=5)
    for i in range(4):
        a = i * math.pi / 2 + 0.78
        limb(p, GALV, (0, 0, 1.5), (math.cos(a) * 1.2, math.sin(a) * 1.2, 1.9), 0.012, 0.012, 4)
    cols = (WHITE, BLUE, RED, mat("#e8d27a"))
    for i in range(4):
        a, b = i * math.pi / 2 + 0.78, (i + 1) * math.pi / 2 + 0.78
        A = Vector((math.cos(a) * 1.15, math.sin(a) * 1.15, 1.88)); B = Vector((math.cos(b) * 1.15, math.sin(b) * 1.15, 1.88))
        limb(p, WHITE, A, B, 0.004, 0.004, 3)
        d = (B - A)
        p.M = Matrix.Translation(A.lerp(B, 0.5)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
        p.box(cols[i], (-0.5, -0.005, -0.7 + i * 0.1), (0.3, 0.005, 0)); p.M = I4.copy()


def allotment(p):
    sh = mat("#6b7f5a", 0.85)
    p.box(sh, (-2.2, -0.9, 0), (-0.4, 0.9, 1.9))
    p.prism(mat("#3a3a3a", 0.9), [(-1.1, 1.85), (1.1, 1.85), (0, 2.5)], -2.3, -0.3, "x")
    p.box(WOOD, (-1.7, 0.9, 0), (-0.95, 0.93, 1.75)); p.box(GLASS, (-0.39, -0.4, 1.0), (-0.37, 0.4, 1.5))
    rg = random.Random(9)
    for bx in (0.2, 1.6):
        p.box(FENCE, (bx, -1.2, 0), (bx + 1.1, 1.2, 0.25)); p.box(SOIL, (bx + 0.05, -1.15, 0.2), (bx + 1.05, 1.15, 0.27))
        for r in range(3):
            for k in range(6):
                blob(p, (L2, L4, DARKL)[r], 0.11, (bx + 0.25 + r * 0.3, -1 + k * 0.4, 0.33), (1, 1, 0.9 + (bx > 1) * 0.8), 5, 3)
    for i in range(4):
        p.zc(WOOD, 0.012, 0.25, 1.8, x=2.5, y=-0.9 + i * 0.25, segs=3)


def compost(p):
    for i in range(5):
        z = 0.05 + i * 0.18
        for y in (-0.5, 0.47):
            p.box(FENCE, (-0.5, y, z), (0.5, y + 0.03, z + 0.14))
        for x in (-0.5, 0.47):
            p.box(FENCE, (x, -0.5, z), (x + 0.03, 0.5, z + 0.14))
    for x in (-0.5, 0.44):
        for y in (-0.5, 0.44):
            p.box(WOOD, (x, y, 0), (x + 0.06, y + 0.06, 0.95))
    blob(p, SOIL, 0.5, (0, 0, 0.6), (0.85, 0.85, 0.6), 6, 4)


def goal(p):
    w, h = 3.66, 2.44
    for x in (-w, w):
        p.zc(WHITE, 0.06, 0, h, x=x, segs=6)
        limb(p, GALV, (x, 0, h), (x, -1.8, 0), 0.02, 0.02, 4); p.box(GALV, (x - 0.02, -1.8, 0), (x + 0.02, 0, 0.04))
    p.cyl(WHITE, 0.06, 2 * w + 0.12, (0, 0, h), "x", 6); p.box(GALV, (-w, -1.82, 0), (w, -1.78, 0.04))
    for i in range(1, 8):
        x = -w + i * 2 * w / 8
        limb(p, FLWHITE, (x, 0, h), (x, -1.8, 0), 0.008, 0.008, 3)
    for k in (0.33, 0.66):
        limb(p, FLWHITE, (-w, -1.8 * k, h * (1 - k)), (w, -1.8 * k, h * (1 - k)), 0.008, 0.008, 3)


def stumps(p):
    for x in (-0.09, 0, 0.09):
        p.zc(mat("#e0c890", 0.6), 0.019, 0, 0.71, x=x, segs=6)
    for x in (-0.045, 0.045):
        p.cyl(mat("#e0c890", 0.6), 0.012, 0.085, (x, 0, 0.722), "x", 5)


# ---- animals (head towards +y)
def quad(body, L, H, W, legs=None, head=None, hl=0.3, neck=0.3, leg_r=0.05, tail=None, patches=None, ears=None, snout=None, mane=None):
    legs = legs or body; head = head or body
    def f(p):
        bz = H - W * 0.45
        p.sphere(body, 0.5, (0, 0, bz), (W, L, W * 0.95), 8, 5)
        for x in (-W * 0.28, W * 0.28):
            for y in (-L * 0.32, L * 0.32):
                p.zc(legs, leg_r, 0, bz - W * 0.2, x=x, y=y, segs=5, r2=leg_r * 1.3)
        hc = Vector((0, L * 0.5 + hl * 0.3, bz + neck))
        limb(p, mane or body, (0, L * 0.36, bz + W * 0.1), hc, W * 0.26, hl * 0.42, 6)
        p.sphere(head, 0.5, hc + Vector((0, hl * 0.3, -hl * 0.1)), (hl * 0.65, hl * 1.15, hl * 0.7), 6, 4)
        if snout:
            p.sphere(snout, hl * 0.22, hc + Vector((0, hl * 0.82, -hl * 0.18)), (1, 0.8, 0.8), 5, 3)
        for s in (-1, 1):
            p.sphere(BLACK, hl * 0.06, hc + Vector((s * hl * 0.27, hl * 0.5, 0.03 * hl)), (1, 1, 1), 4, 3)
            if ears:
                limb(p, head, hc + Vector((s * hl * 0.22, hl * 0.1, hl * 0.2)), hc + Vector((s * hl * ears[0], 0, hl * ears[1])), hl * 0.12, hl * 0.03, 4)
        if tail:
            limb(p, tail[0], (0, -L * 0.47, bz + W * 0.15), (0, -L * 0.47 - tail[1], bz + tail[2]), tail[3], tail[4], 5)
        if patches:
            rg = random.Random(3)
            for i in range(5):
                a = rg.uniform(0.4, 2.7); y = rg.uniform(-0.3, 0.3) * L; s = rg.choice((-1, 1))
                p.sphere(patches, 0.5, (s * math.cos(a) * W * 0.36, y, bz + math.sin(a) * W * 0.34), (W * 0.45, L * 0.32, W * 0.4), 6, 4)
    return f


def bird(body, L, H, neck=0.0, beak=BEAK, wing=None, legc=BEAK, sit=False, head=None, comb=None, tailup=0.0):
    def f(p):
        bz = H if not sit else L * 0.3
        if not sit:
            for s in (-1, 1):
                p.zc(legc, L * 0.03, 0, bz, x=s * L * 0.12, segs=4)
                p.box(legc, (s * L * 0.12 - L * 0.06, -L * 0.03, 0), (s * L * 0.12 + L * 0.06, L * 0.14, 0.01))
        p.sphere(body, 0.5, (0, 0, bz + L * 0.12), (L * 0.55, L, L * 0.55), 7, 5)
        if wing:
            for s in (-1, 1):
                p.sphere(wing, 0.5, (s * L * 0.24, -L * 0.08, bz + L * 0.17), (L * 0.12, L * 0.8, L * 0.4), 6, 4)
        limb(p, body, (0, -L * 0.35, bz + L * 0.15), (0, -L * 0.7, bz + L * (0.12 + tailup)), L * 0.13, L * 0.03, 4)
        hc = Vector((0, L * 0.42 + neck * 0.25, bz + L * 0.32 + neck))
        if neck:
            limb(p, body, (0, L * 0.33, bz + L * 0.2), hc, L * 0.1, L * 0.075, 5)
        hr = L * 0.17
        p.sphere(head or body, hr, hc, (1, 1.1, 1), 6, 4)
        limb(p, beak, hc + Vector((0, hr * 0.8, -hr * 0.1)), hc + Vector((0, hr * 2.0, -hr * 0.35)), hr * 0.35, hr * 0.08, 4)
        for s in (-1, 1):
            p.sphere(BLACK, hr * 0.16, hc + Vector((s * hr * 0.75, hr * 0.5, hr * 0.25)), (1, 1, 1), 4, 3)
        if comb:
            p.box(comb, (-hr * 0.12, hc.y - hr * 0.5, hc.z + hr * 0.8), (hr * 0.12, hc.y + hr * 0.6, hc.z + hr * 1.4))
    return f


def hedgehog(p):
    p.sphere(HEDGEH, 0.5, (0, 0, 0.07), (0.15, 0.24, 0.14), 7, 5)
    rg = random.Random(1)
    for i in range(14):
        a = rg.uniform(0.3, 2.84); y = rg.uniform(-0.1, 0.06)
        b = Vector((math.cos(a) * 0.06, y, 0.07 + math.sin(a) * 0.06))
        limb(p, BARK_D, b, b + Vector((math.cos(a) * 0.04, -0.02, math.sin(a) * 0.04)), 0.012, 0.001, 3)
    limb(p, mat("#c9ae8c"), (0, 0.08, 0.05), (0, 0.16, 0.035), 0.04, 0.01, 5); p.sphere(BLACK, 0.012, (0, 0.165, 0.035), (1, 1, 1), 4, 3)


def squirrel(p):
    p.sphere(SQ, 0.5, (0, 0, 0.1), (0.1, 0.13, 0.2), 6, 4); p.sphere(FLWHITE, 0.5, (0, 0.03, 0.09), (0.07, 0.09, 0.15), 5, 3)
    p.sphere(SQ, 0.045, (0, 0.05, 0.22), (1, 1.2, 1), 6, 4)
    for s in (-1, 1):
        limb(p, SQ, (s * 0.025, 0.03, 0.25), (s * 0.03, 0.03, 0.3), 0.012, 0.003, 3)
        p.sphere(BLACK, 0.007, (s * 0.035, 0.085, 0.23), (1, 1, 1), 4, 3)
        limb(p, SQ, (s * 0.04, 0.04, 0.14), (s * 0.02, 0.1, 0.15), 0.012, 0.01, 3)
    limb(p, SQ, (0, -0.05, 0.04), (0, -0.14, 0.16), 0.03, 0.05, 5); limb(p, SQ, (0, -0.14, 0.16), (0, -0.1, 0.3), 0.05, 0.015, 5)


def rabbit(p):
    p.sphere(RABBIT, 0.5, (0, 0, 0.11), (0.17, 0.3, 0.2), 7, 5); p.sphere(RABBIT, 0.07, (0, 0.15, 0.2), (0.9, 1.15, 1), 6, 4)
    p.sphere(FLWHITE, 0.035, (0, -0.15, 0.1), (1, 1, 1), 5, 3)
    for s in (-1, 1):
        limb(p, RABBIT, (s * 0.03, 0.13, 0.25), (s * 0.04, 0.1, 0.38), 0.02, 0.008, 4)
        p.sphere(BLACK, 0.01, (s * 0.05, 0.19, 0.22), (1, 1, 1), 4, 3)


def willow2(p):
    rg = random.Random(5)
    limb(p, BARK, (0, 0, 0), (0.2, 0, 3.8), 0.55, 0.38, 8)
    p.zc(BARK, 0.8, 0, 0.35, segs=8, r2=0.55)
    blob(p, WILLOW, 3.4, (0.2, 0, 6.6), (1.15, 1.15, 0.6), 9, 5)
    for i in range(6):
        a = i * 1.047
        limb(p, BARK, (0.2, 0, 3.6), (0.2 + math.cos(a) * 2.4, math.sin(a) * 2.4, 6.2), 0.14, 0.05, 4)
    for ring, (n, R, top) in enumerate(((16, 3.9, 6.3), (11, 2.9, 6.9))):
        for i in range(n):
            a = i * 6.283 / n + ring * 0.2 + rg.uniform(-.08, .08)
            x, y = 0.2 + math.cos(a) * R, math.sin(a) * R
            bot = rg.uniform(0.5, 1.9)
            # curtain strand: wide at the crown, narrowing as it droops outward to the ground
            limb(p, (WILLOW, L4)[i % 2], (x * 0.88, y * 0.88, top), (x * 1.06, y * 1.06, bot), 0.62, 0.16, 4)


OAK = dict(H=12, R=7, trunk=0.7, clear=0.22, nblob=8, flat=0.62)
nat("english oak a", broadleaf(1, **OAK), "Quercus robur, broad crown")
nat("english oak b", broadleaf(2, H=14, R=7.5, trunk=0.8, clear=0.2, nblob=8, flat=0.65))
nat("english oak c", broadleaf(3, H=10, R=5.5, trunk=0.5, clear=0.28, nblob=7, flat=0.65))
nat("autumn oak", broadleaf(1, leaves=(AUT1, AUT2, AUT3), **OAK))
nat("silver birch a", broadleaf(4, H=11, R=2.6, trunk=0.16, bark=BIRCH, leaves=(L4, L2), clear=0.4, nblob=6, flat=1.2))
nat("silver birch b", broadleaf(5, H=8.5, R=2.2, trunk=0.13, bark=BIRCH, leaves=(L4, L2), clear=0.35, nblob=5, flat=1.2))
nat("london plane", broadleaf(6, H=18, R=6, trunk=0.6, bark=PLANEB, leaves=(L2, L4, L1), clear=0.38, nblob=8))
nat("horse chestnut", broadleaf(7, H=14, R=6, trunk=0.6, leaves=(L3, L1), clear=0.2, nblob=7, flat=0.95, fruit=FLWHITE), "with spring candles")
nat("beech", broadleaf(8, H=18, R=5, trunk=0.5, bark=mat("#8f8f88", 0.8), leaves=(L2, L1), clear=0.28, nblob=7, flat=1.45), "tall dome")
nat("autumn beech", broadleaf(8, H=18, R=5, trunk=0.5, bark=mat("#8f8f88", 0.8), leaves=(AUT1, AUT3), clear=0.28, nblob=7, flat=1.45))
nat("ash", broadleaf(9, H=15, R=4.5, trunk=0.4, bark=mat("#7d7a6c", 0.9), leaves=(L4, L2), clear=0.45, nblob=5, flat=0.75), "open airy crown")
nat("weeping willow", willow2)
nat("scots pine", scots_pine)
nat("yew", yew)
nat("lombardy poplar", columnar(20, 1.6, L1))
nat("leyland cypress", columnar(9, 1.7, PINEL))
nat("norway spruce", conifer(12, 2.8, mat("#27503a", 0.9)))
nat("apple tree", broadleaf(10, H=4.5, R=2.4, trunk=0.16, leaves=(L2, L1), clear=0.3, nblob=6, fruit=FLRED))
nat("cherry blossom", broadleaf(11, H=6, R=3, trunk=0.2, bark=BARK_D, leaves=(BLOSSOM, BLOSSOM2), clear=0.3, nblob=7))
nat("winter tree", broadleaf(12, H=11, R=4.5, trunk=0.4, bark=BARK_D, clear=0.3, nblob=8, bare=True), "bare branches")
nat("street tree staked", street_tree, "young tree with stakes, guard and grille")
nat("dead tree", dead_tree)
nat("tree stump", stump)
nat("fallen log", log)
nat("privet hedge", hedge(mat("#35692b", 0.9)), "2 m clipped section")
nat("hawthorn hedge", hedge(L1, True, FLWHITE), "2 m section, tileable along x")
nat("box topiary ball", topiary_ball)
nat("box topiary cone", topiary_cone)
nat("rhododendron", bush(DARKL, 1.6, 5, PINK, 0.14, 2))
nat("gorse", bush(mat("#4a6b2a", 0.9), 1.1, 4, DAFF, 0.07, 3))
nat("bramble", bush(mat("#3a5a2a", 0.9), 1.3, 5, mat("#3a1a3a"), 0.04, 4, 0.5))
nat("rose bush", bush(L1, 0.7, 3, FLRED, 0.07, 5, 1.1))
nat("lavender", tuft(mat("#7f9a6a", 0.9), 14, 0.5, 0.2, PURPLE, 6, 0.012))
nat("fern clump", fern)
nat("long grass tuft", tuft(GRASSD, 12, 0.7, 0.2))
nat("reeds", tuft(mat("#6f8a3a", 0.9), 9, 1.8, 0.35, BARK_D, 7, 0.02))
nat("daffodil patch", patch(DAFF, 12, 0.35))
nat("bluebell patch", patch(BLUEB, 16, 0.25, 0.7, 0.035, 5))
nat("flower bed", flower_bed)
nat("hanging basket", basket, "wall bracket at y=0, basket hangs towards -y")
nat("dry stone wall", stone_wall, "2 m section")
nat("five bar gate", farm_gate)
nat("post and rail fence", rail_fence, "2.4 m section")
nat("stile", stile)
nat("round hay bale", hay_bale)
nat("square bale stack", bale_stack)
nat("water trough", trough)
nat("scarecrow", scarecrow)
nat("footpath fingerpost", fingerpost)
nat("trig point", trig)
nat("boulder small", boulder(1, 0.4))
nat("boulder medium", boulder(2, 0.8))
nat("boulder large", boulder(3, 1.4))
nat("rock outcrop", outcrop)
nat("pond", pond, "with lily pads and reeds")
nat("stone bridge", bridge, "single-arch packhorse bridge, deck along x")
nat("swing set", swings)
nat("playground slide", slide)
nat("playground roundabout", roundabout)
nat("see saw", seesaw)
nat("picnic table", picnic)
nat("bandstand", bandstand)
nat("bird table", bird_table)
nat("garden gnome", gnome)
nat("rotary washing line", washing_line)
nat("allotment shed", allotment, "shed with two raised beds")
nat("compost bin", compost)
nat("football goal", goal)
nat("cricket stumps", stumps)
nat("sheep", quad(WOOL, 1.1, 0.8, 0.6, legs=FLWHITE, head=FLWHITE, hl=0.26, neck=0.12, leg_r=0.035, ears=(0.6, 0.1)))
nat("black faced sheep", quad(WOOL, 1.1, 0.8, 0.6, legs=BLACK, head=BLACK, hl=0.26, neck=0.12, leg_r=0.035, ears=(0.6, 0.1)))
nat("lamb", quad(FLWHITE, 0.6, 0.45, 0.3, hl=0.16, neck=0.1, leg_r=0.022, ears=(0.6, 0.15)))
nat("friesian cow", quad(FLWHITE, 2.2, 1.4, 0.8, head=BLACK, hl=0.48, neck=0.1, leg_r=0.065, tail=(BLACK, 0.1, -0.7, 0.03, 0.02), patches=BLACK, ears=(0.7, 0.15), snout=SKINP))
nat("brown cow", quad(COWBR, 2.2, 1.4, 0.8, hl=0.48, neck=0.1, leg_r=0.065, tail=(COWBR, 0.1, -0.7, 0.03, 0.02), ears=(0.7, 0.15), snout=SKINP))
nat("horse", quad(HORSE, 2.1, 1.6, 0.62, hl=0.55, neck=0.6, leg_r=0.05, tail=(BLACK, 0.25, -0.7, 0.07, 0.03), ears=(0.2, 0.55), mane=HORSE))
nat("pig", quad(SKINP, 1.3, 0.7, 0.55, hl=0.32, neck=0.0, leg_r=0.045, tail=(SKINP, 0.08, 0.3, 0.015, 0.01), ears=(0.4, 0.4), snout=mat("#e09088")))
nat("fox", quad(FOX, 0.75, 0.42, 0.24, legs=BLACK, hl=0.2, neck=0.1, leg_r=0.02, tail=(FOX, 0.4, 0.05, 0.03, 0.07), ears=(0.25, 0.6), snout=FLWHITE))
nat("chicken", bird(mat("#a8552a", 0.9), 0.36, 0.14, neck=0.08, comb=FLRED, tailup=0.35))
nat("mallard duck", bird(mat("#8a7458", 0.9), 0.42, 0.08, neck=0.07, beak=DAFF, head=mat("#1f5a3a", 0.5), wing=mat("#b8b2a4", 0.9)))
nat("swan", bird(FLWHITE, 1.1, 0, neck=0.5, beak=ORANGE, sit=True, wing=WHITE, tailup=0.15), "swimming pose")
nat("pigeon", bird(mat("#7f858c", 0.8), 0.3, 0.05, neck=0.03, beak=DGREY, legc=PINK, wing=mat("#9aa0a8", 0.8)))
nat("seagull", bird(FLWHITE, 0.5, 0.1, neck=0.04, beak=DAFF, wing=mat("#9aa0a8", 0.8)))
nat("hedgehog", hedgehog)
nat("rabbit", rabbit)
nat("red squirrel", squirrel)

# ---------------------------------------------------------------- refinement pass additions
def plus(*fns):
    def f(p):
        for fn in fns:
            fn(p); p.M = I4.copy()
    return f


def comp(*ops):
    def f(p):
        for o in ops:
            k = o[0]
            if k == "b": p.box(o[1], o[2], o[3])
            elif k == "c": p.zc(o[1], o[2], o[3], o[4], x=o[5] if len(o) > 5 else 0, y=o[6] if len(o) > 6 else 0, segs=8, r2=o[7] if len(o) > 7 else None)
            elif k == "s": blob(p, o[1], o[2], o[3], o[4] if len(o) > 4 else (1, 1, 1), 6, 4)
            elif k == "l": limb(p, o[1], o[2], o[3], o[4], o[5] if len(o) > 5 else o[4], 5)
    return f


def scatter(m, n, R, fn, seed=1, ry=None):
    def f(p):
        rg = random.Random(seed)
        for i in range(n):
            fn(p, m[i % len(m)] if isinstance(m, (list, tuple)) else m, rg.uniform(-R, R), rg.uniform(-(ry or R), ry or R), rg)
    return f


def _stalk(h, fr, stem=L1):
    def g(p, m, x, y, rg):
        hh = h * rg.uniform(0.7, 1.2)
        limb(p, stem, (x, y, 0), (x + rg.uniform(-.05, .05), y, hh), 0.012, 0.006, 3)
        if fr: p.sphere(m, fr, (x, y, hh), (1, 1, 1), 4, 2)
    return g


def _blade(h, w):
    def g(p, m, x, y, rg):
        limb(p, m, (x, y, 0), (x + rg.uniform(-.3, .3) * h, y + rg.uniform(-.3, .3) * h, h * rg.uniform(0.6, 1.1)), w, w * 0.2, 3)
    return g


def _rock(r):
    def g(p, m, x, y, rg):
        s = r * rg.uniform(0.6, 1.3)
        blob(p, m, s, (x, y, s * 0.35), (rg.uniform(.8, 1.3), rg.uniform(.8, 1.3), rg.uniform(.5, .8)), 5, 3)
    return g


def _mound(h):
    def g(p, m, x, y, rg):
        s = h * rg.uniform(0.7, 1.3)
        blob(p, m, s, (x, y, s * 0.2), (1.3, 1.3, 0.7), 5, 3)
    return g


def ground(m, sx, sy, h=0.04):
    return comp(("b", m, (-sx, -sy, 0), (sx, sy, h)))


def disc(m, r, h=0.04, r2=None):
    return comp(("c", m, r, 0, h, 0, 0, r2))


def coppice(p):
    rg = random.Random(21)
    p.zc(BARK_D, 0.55, 0, 0.25, segs=7, r2=0.4)
    for i in range(7):
        a = i * 0.9; r = rg.uniform(1.2, 2.2); z = rg.uniform(3.5, 5.2)
        e = (math.cos(a) * r, math.sin(a) * r, z)
        limb(p, BARK, (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.1), e, 0.06, 0.03, 4)
        blob(p, (L2, L4)[i % 2], rg.uniform(0.9, 1.3), e, (1, 1, 0.9), 6, 4)


def monkey_puzzle(p):
    p.zc(BARK_D, 0.35, 0, 13, segs=7, r2=0.12)
    for t in range(5):
        z = 5.5 + t * 1.7; R = 3.4 - t * 0.5
        for i in range(6):
            a = i * 1.047 + t * 0.5
            e = (math.cos(a) * R, math.sin(a) * R, z + (0.6 if t > 2 else -0.5))
            limb(p, DARKL, (0, 0, z), e, 0.16, 0.2, 4)
            limb(p, DARKL, e, (e[0] * 1.08, e[1] * 1.08, e[2] + 0.7), 0.2, 0.05, 4)
    blob(p, DARKL, 1.1, (0, 0, 13.4), (1, 1, 0.8), 6, 4)


def cedar(p):
    limb(p, BARK_D, (0, 0, 0), (0, 0, 13), 0.7, 0.2, 8)
    rg = random.Random(8)
    for t in range(5):
        z = 4.5 + t * 2.1; R = 6.5 - t * 1.2
        for i in range(3):
            a = i * 2.094 + t * 1.1
            c = (math.cos(a) * R * 0.5, math.sin(a) * R * 0.5, z + rg.uniform(-.3, .3))
            limb(p, BARK_D, (0, 0, z - 0.6), c, 0.14, 0.06, 4)
            blob(p, PINEL if (i + t) % 2 else mat("#35614a", 0.9), R * 0.62, c, (1, 1, 0.16), 7, 3)
    blob(p, PINEL, 1.6, (0, 0, 14.3), (1, 1, 0.3), 7, 3)


def sapling(p):
    p.zc(BARK, 0.025, 0, 1.7, segs=5); p.zc(WOOD, 0.03, 0, 1.2, x=0.12, segs=4)
    p.box(BLACK, (0, -0.012, 0.95), (0.13, 0.012, 1.0))
    p.zc(mat("#c8d0c0", 0.4), 0.06, 0, 0.6, segs=6)
    blob(p, L4, 0.38, (0, 0, 1.9), (1, 1, 1.2)); blob(p, L2, 0.25, (0.1, 0.05, 2.3))


def antlers(L, H, W, hl, neck, m, span=0.5, n=3):
    def f(p):
        bz = H - W * 0.45; hc = Vector((0, L * 0.5 + hl * 0.3, bz + neck))
        for s in (-1, 1):
            a = hc + Vector((s * hl * 0.15, hl * 0.05, hl * 0.3)); b = a + Vector((s * span * 0.6, -0.05, span))
            limb(p, m, a, b, 0.022, 0.012, 4)
            for k in range(n):
                q = a.lerp(b, (k + 1) / (n + 0.5))
                limb(p, m, q, q + Vector((s * 0.03, span * 0.3, span * 0.3)), 0.014, 0.004, 3)
    return f


def horns(L, H, W, hl, neck, m, span, up, r=0.03):
    def f(p):
        bz = H - W * 0.45; hc = Vector((0, L * 0.5 + hl * 0.3, bz + neck))
        for s in (-1, 1):
            a = hc + Vector((s * hl * 0.2, 0, hl * 0.25)); b = a + Vector((s * span, 0, up * 0.3))
            limb(p, m, a, b, r, r * 0.7, 4); limb(p, m, b, b + Vector((s * span * 0.3, 0.02, up)), r * 0.7, 0.004, 4)
    return f


def stripe(L, H, W, hl, neck, m, w=0.3):
    def f(p):
        bz = H - W * 0.45; hc = Vector((0, L * 0.5 + hl * 0.3, bz + neck))
        p.sphere(m, 0.5, hc + Vector((0, hl * 0.35, hl * 0.04)), (hl * w, hl * 1.12, hl * 0.66), 5, 3)
    return f


def grey_squirrel(p):
    global SQ
    o = SQ; SQ = mat("#8a8a86", 0.8)
    try: squirrel(p)
    finally: SQ = o


def perch(base, h, post=None):
    def f(p):
        if post: post(p)
        p.M = Matrix.Translation((0, 0, h)); base(p); p.M = I4.copy()
    return f


def owl_body(p, z=0.0):
    br = mat("#a07a4a", 0.9); cr = mat("#e8d8b8", 0.9)
    p.sphere(br, 0.5, (0, 0, z + 0.17), (0.2, 0.18, 0.34), 7, 5); p.sphere(cr, 0.5, (0, 0.04, z + 0.15), (0.15, 0.13, 0.26), 6, 4)
    p.sphere(br, 0.1, (0, 0.01, z + 0.36), (1.1, 1, 0.95), 7, 4); p.sphere(cr, 0.075, (0, 0.05, z + 0.36), (1.2, 0.6, 1), 6, 3)
    for s in (-1, 1):
        p.sphere(BLACK, 0.018, (s * 0.04, 0.095, z + 0.375), (1, 1, 1), 4, 3)
        limb(p, br, (s * 0.06, 0, z + 0.43), (s * 0.09, 0, z + 0.5), 0.025, 0.004, 3)
        p.sphere(br, 0.5, (s * 0.1, -0.02, z + 0.17), (0.06, 0.16, 0.3), 5, 3)
    limb(p, BEAK, (0, 0.09, z + 0.35), (0, 0.115, z + 0.32), 0.014, 0.003, 3)


PT_FILM = mat("#dfe8e4", 0.3); SAND = mat("#dcc890", 0.95); HEATH = mat("#9a4f8a", 0.9); PEAT = mat("#2e2218", 0.95)
SLAB = mat("#b8b0a0", 0.9); CANVAS = mat("#e8e2d0", 0.8); TERRA = mat("#b5562f", 0.8); CHALK = mat("#ece9de", 0.9)
post = lambda h, r=0.05, m=FENCE: comp(("c", m, r, 0, h))

# tree species: distinct crown shapes
for nm, fn, note in (
    ("winter oak", broadleaf(1, bare=True, **OAK), "bare"),
    ("autumn birch", broadleaf(4, H=11, R=2.6, trunk=0.16, bark=BIRCH, leaves=(AUT2, DAFF), clear=0.4, nblob=6, flat=1.2), ""),
    ("sycamore", broadleaf(13, H=16, R=6.5, trunk=0.55, leaves=(L3, L1, L2), clear=0.28, nblob=8, flat=0.95), ""),
    ("rowan", broadleaf(14, H=7, R=2.6, trunk=0.16, bark=mat("#7a7468", 0.9), leaves=(L2, L4), clear=0.35, nblob=6, flat=1.0, fruit=FLRED), "with berries"),
    ("hawthorn tree blossom", broadleaf(15, H=6, R=3.2, trunk=0.25, bark=BARK_D, leaves=(FLWHITE, BLOSSOM2, L1), clear=0.3, nblob=7, flat=0.65), "may blossom"),
    ("holly", broadleaf(16, H=7, R=2.2, trunk=0.18, leaves=(DARKL, mat("#17401f", 0.6)), clear=0.15, nblob=6, flat=1.5, fruit=FLRED), ""),
    ("elder", broadleaf(17, H=5, R=2.6, trunk=0.14, leaves=(L2, L4), clear=0.2, nblob=6, flat=0.8, fruit=FLWHITE), "with flower heads"),
    ("hazel coppice", coppice, "multi-stem stool"), ("monkey puzzle", monkey_puzzle, ""), ("cedar of lebanon", cedar, "flat tiered plates"),
    ("street tree small", broadleaf(18, H=5, R=1.6, trunk=0.1, clear=0.5, nblob=4, flat=1.1, leaves=(L2, L4)), ""),
    ("street tree medium", broadleaf(19, H=8, R=2.6, trunk=0.2, clear=0.45, nblob=5, flat=1.0), ""),
    ("street tree large", broadleaf(20, H=12, R=4, trunk=0.35, clear=0.42, nblob=6, flat=0.95), ""),
    ("sapling", sapling, "with stake and guard"),
    ("hedgerow tree", plus(broadleaf(22, H=9, R=4, trunk=0.35, clear=0.35, nblob=6, flat=0.7), comp(("s", L1, 1.0, (1.2, 0, 0.8), (1.4, 0.8, 0.9)), ("s", L3, 1.0, (-1.2, 0, 0.8), (1.4, 0.8, 0.9)))), "oak standard rising from hedge along x"),
    # woodland floor
    ("mushroom cluster", scatter((FLRED, CANVAS, mat("#a8733a")), 6, 0.2, lambda p, m, x, y, rg: (p.zc(FLWHITE, 0.015, 0, 0.09, x=x, y=y, segs=5), p.sphere(m, 0.05 * rg.uniform(.7, 1.3), (x, y, 0.09), (1, 1, 0.6), 6, 3)), 3), ""),
    ("fallen branch pile", scatter((BARK, BARK_D, DEADW), 9, 0.7, lambda p, m, x, y, rg: limb(p, m, (x, y, rg.uniform(.03, .25)), (-x + rg.uniform(-.5, .5), -y + rg.uniform(-.5, .5), rg.uniform(.05, .45)), 0.05, 0.02, 4), 4), ""),
    ("bluebell carpet large", plus(disc(mat("#3f6a2c", 0.95), 2.6, 0.03, 2.4), scatter((BLUEB, PURPLE), 45, 1.7, _stalk(0.25, 0.04), 5)), "5 m woodland drift"),
    ("ivy covered stump", plus(comp(("c", BARK_D, 0.4, 0, 0.6, 0, 0, 0.33), ("c", mat("#c9a877"), 0.32, 0.6, 0.61)), scatter((DARKL, L3), 9, 0.33, lambda p, m, x, y, rg: blob(p, m, 0.16, (x, y, rg.uniform(.1, .6)), (1, 1, 0.8), 5, 3), 6)), ""),
    ("nettle patch", scatter((L3, L1), 18, 0.6, _blade(0.9, 0.035), 7), ""),
    # water and coast
    ("river bank reeds", plus(comp(("b", mat("#5a4a30", 0.95), (-1.5, -0.4, 0), (1.5, 0.4, 0.12))), scatter((mat("#6f8a3a", 0.9), GRASSD), 24, 1.4, _blade(1.6, 0.025), 8, 0.3)), "3 m strip along x"),
    ("lily pond large", plus(disc(STONE, 4.2, 0.12, 4.0), comp(("c", WATER, 3.9, 0.1, 0.14)), scatter((L2, L1), 16, 2.6, lambda p, m, x, y, rg: (p.zc(m, rg.uniform(.2, .32), 0.14, 0.155, x=x, y=y, segs=7), rg.random() < .4 and p.sphere(BLOSSOM if rg.random() < .5 else FLWHITE, 0.07, (x, y, 0.2), (1, 1, 0.7), 5, 3)), 9)), "8 m"),
    ("stepping stones", comp(*[("c", (STONE, STONE2)[i % 2], 0.3 + (i % 3) * 0.04, 0, 0.18, (-0.12, 0.1, 0)[i % 3], -2.0 + i * 0.8) for i in range(6)]), "six stones along y"),
    ("waterfall rocks", plus(comp(("s", STONE3, 1.4, (-1.3, 0, 1.0), (1, 1.2, 1.5)), ("s", STONE, 1.5, (1.4, 0.1, 1.1), (1, 1.2, 1.5)), ("s", STONE2, 1.3, (0, -0.9, 0.9), (1.6, 0.8, 1.3)), ("b", WATER, (-0.5, -0.1, 0.1), (0.5, 0.05, 2.3)), ("b", WATER, (-0.5, -0.9, 2.2), (0.5, 0.05, 2.32)), ("c", WATER, 1.6, 0, 0.08, 0, 1.4), ("c", FLWHITE, 0.6, 0.05, 0.14, 0, 0.35)), scatter((STONE, STONE3), 5, 1.6, _rock(0.4), 2)), "3 m fall into plunge pool at +y"),
    ("sea cliff chunk", comp(("b", CHALK, (-4, -2, 0), (4, 2, 7)), ("b", mat("#d9d5c6", 0.9), (-4.3, 1.2, 0), (-0.5, 3, 4.5)), ("b", CHALK, (0.5, 1.5, 0), (3.8, 2.8, 5.6)), ("b", mat("#cfcab8", 0.9), (-2, 1.8, 0), (2.4, 3.6, 2)), ("b", GRASS, (-4, -2, 7), (4, 2, 7.2)), ("b", GRASS, (0.5, 1.5, 5.6), (3.8, 2.1, 5.75))), "8 m chalk cliff section, sea side +y"),
    ("beach groyne", plus(comp(*[("b", BARK_D, (-4 + i * 1.0, -0.1, 0), (-3.82 + i * 1.0, 0.1, 1.5 - i * 0.1)) for i in range(9)]), comp(*[("b", mat("#5a4838", 0.9), (-4, -0.04, 0.2 + k * 0.32), (4.2, 0.04, 0.48 + k * 0.32 - 0.04)) for k in range(3)])), "8 m timber groyne along x"),
    ("rock pool", plus(scatter((STONE3, STONE, mat("#4a4a44", 0.9)), 8, 0, lambda p, m, x, y, rg: _rock(0.4)(p, m, math.cos(rg.random() * 6.28) * 0.9, math.sin(rg.random() * 6.28) * 0.9, rg), 3), comp(("c", WATER, 0.8, 0, 0.1), ("s", mat("#3a6a3a"), 0.15, (0.3, 0.2, 0.08), (1.5, 1, 0.3)), ("s", ORANGE, 0.07, (-0.2, -0.3, 0.1), (1, 1, 0.4)))), ""),
    ("sand dune marram", plus(comp(("s", SAND, 2.4, (0, 0, 0), (1.5, 1, 0.55)), ("s", SAND, 1.6, (2.2, 0.6, 0), (1.3, 1, 0.5))), scatter((mat("#a8b06a", 0.9), GRASSD), 20, 1.8, lambda p, m, x, y, rg: limb(p, m, (x, y * .6, 0.8), (x + rg.uniform(-.3, .3), y * .6 + rg.uniform(-.2, .2), 1.3 + rg.uniform(0.2, 0.8)), 0.03, 0.006, 3), 4)), ""),
    ("driftwood", comp(("l", DEADW, (-0.9, 0, 0.1), (0.8, 0.15, 0.16), 0.1, 0.06), ("l", DEADW, (0.2, 0.08, 0.14), (0.7, 0.6, 0.4), 0.05, 0.015), ("l", DEADW, (-0.3, 0, 0.12), (-0.6, -0.4, 0.3), 0.04, 0.012)), ""),
    ("buoy", comp(("s", ORANGE, 0.45, (0, 0, 0.4), (1, 1, 0.9)), ("c", DGREY, 0.03, 0.7, 1.5), ("c", YELLOW, 0.1, 1.5, 1.62), ("c", DGREY, 0.12, 0, 0.1)), "mooring buoy"),
    ("beach deckchair", comp(("l", WOOD, (-0.28, -0.5, 0), (-0.28, 0.35, 1.0), 0.018), ("l", WOOD, (0.28, -0.5, 0), (0.28, 0.35, 1.0), 0.018), ("l", WOOD, (-0.3, 0.5, 0), (-0.3, -0.25, 0.55), 0.018), ("l", WOOD, (0.3, 0.5, 0), (0.3, -0.25, 0.55), 0.018), ("l", WOOD, (-0.3, 0.35, 1.0), (0.3, 0.35, 1.0), 0.018), ("l", WOOD, (-0.3, -0.4, 0.12), (0.3, -0.4, 0.12), 0.018), ("l", RED, (0, 0.33, 0.97), (0, -0.38, 0.14), 0.26, 0.26)), "striped canvas"),
    ("windbreak", comp(*[("c", WOOD, 0.02, 0, 1.3, -1.5 + i * 1.0, 0) for i in range(4)], *[("b", (BLUE, WHITE, RED)[i], (-1.5 + i, -0.008, 0.2), (-0.5 + i, 0.008, 1.2)) for i in range(3)]), "3 m striped beach windbreak"),
    ("sandcastle", comp(("c", SAND, 0.45, 0, 0.2, 0, 0, 0.38), ("c", SAND, 0.2, 0.2, 0.42, 0, 0, 0.16), ("c", SAND, 0.11, 0, 0.3, 0.33, 0.33, 0.09), ("c", SAND, 0.11, 0, 0.3, -0.33, 0.33, 0.09), ("c", SAND, 0.11, 0, 0.3, 0.33, -0.33, 0.09), ("c", SAND, 0.11, 0, 0.3, -0.33, -0.33, 0.09), ("c", WOOD, 0.006, 0.42, 0.62), ("b", RED, (0, -0.003, 0.54), (0.1, 0.003, 0.62))), ""),
    # farmland
    ("ploughed field strip", plus(ground(SOIL, 5, 2, 0.05), comp(*[("l", mat("#5a4230", 0.95), (-5, -1.75 + i * 0.5, 0.05), (5, -1.75 + i * 0.5, 0.05), 0.16) for i in range(8)])), "10 x 4 m, furrows along x"),
    ("wheat field patch", plus(ground(SOIL, 2, 2, 0.03), comp(("b", STRAW, (-1.95, -1.95, 0.03), (1.95, 1.95, 0.75))), scatter((STRAW2, mat("#e4c870", 0.9)), 30, 1.9, _blade(0.95, 0.02), 3)), "4 m tile"),
    ("rapeseed patch", plus(ground(SOIL, 2, 2, 0.03), comp(("b", L2, (-1.95, -1.95, 0.03), (1.95, 1.95, 0.8)), ("b", DAFF, (-1.95, -1.95, 0.8), (1.95, 1.95, 1.05))), scatter(DAFF, 20, 1.9, _mound(0.3), 2)), "4 m tile, in flower"),
    ("cabbage rows", plus(ground(SOIL, 2, 1.2, 0.05), comp(*[("s", (mat("#7fae7a", 0.8), mat("#5f9a6a", 0.8))[(i + j) % 2], 0.2, (-1.7 + i * 0.5, -0.8 + j * 0.8, 0.14), (1, 1, 0.7)) for i in range(8) for j in range(3)])), ""),
    ("polytunnel", plus(comp(("b", SOIL, (-2.5, -6, 0), (2.5, 6, 0.03)), ("b", GREEN, (-0.6, -6.05, 0), (0.6, -6, 2.0))), lambda p: [(setattr(p, "M", Matrix.Translation((0, -6 + i * 1.5, 0)) @ Matrix.Rotation(k * math.pi / 6 - math.pi / 2 + math.pi / 12, 4, "Y")), p.box(PT_FILM, (-0.03, 0, 2.38), (0.03, 1.5, 2.46)), p.box(PT_FILM, (-0.66, 0.02, 2.4), (0.66, 1.48, 2.43))) for i in range(8) for k in range(6)]), "5 x 12 m"),
    ("cattle grid", comp(("b", CONC, (-1.8, -1.4, 0), (1.8, -1.2, 0.12)), ("b", CONC, (-1.8, 1.2, 0), (1.8, 1.4, 0.12)), *[("l", GALV, (-1.75, -1.1 + i * 0.2, 0.08), (1.75, -1.1 + i * 0.2, 0.08), 0.04) for i in range(12)], ("b", BLACK, (-1.8, -1.2, 0), (1.8, 1.2, 0.02))), "3.6 m wide, drive along y"),
    ("sheep pen hurdles", comp(*[o for sx, sy, dx, dy in ((-1.2, -1.2, 1, 0), (-1.2, 1.2, 1, 0), (-1.2, -1.2, 0, 1), (1.2, -1.2, 0, 1)) for o in [("l", GALV, (sx, sy, z), (sx + dx * (2.4 if (dx and sy < 0) or dy else 1.6), sy + dy * 2.4, z), 0.015) for z in (0.2, 0.45, 0.7, 0.95)] + [("c", GALV, 0.02, 0, 1.0, sx + dx * 2.4 * t, sy + dy * 2.4 * t) for t in (0, 0.5, 1)]]), "2.4 m square pen with gap"),
    ("cattle feeding ring", plus(comp(("c", GALV, 1.05, 0, 0.5, 0, 0, 1.0), ("c", STRAW, 0.95, 0.05, 1.0, 0, 0, 0.8)), lambda p: [limb(p, GALV, (math.cos(i * .524) * 1.02, math.sin(i * .524) * 1.02, 0.5), (math.cos(i * .524 + .26) * 1.02, math.sin(i * .524 + .26) * 1.02, 1.15), 0.02, 0.02, 4) for i in range(12)], lambda p: [limb(p, GALV, (math.cos(i * .524) * 1.02, math.sin(i * .524) * 1.02, 1.15), (math.cos(i * .524 + .524) * 1.02, math.sin(i * .524 + .524) * 1.02, 1.15), 0.025, 0.025, 4) for i in range(12)]), "round bale feeder"),
    ("silage bales black", comp(*[("l", mat("#1a1a1c", 0.3), (x, -0.6, z), (x, 0.6, z), 0.6) for x, z in ((-1.25, 0.6), (0, 0.6), (1.25, 0.6), (-0.62, 1.64), (0.62, 1.64))]), "wrapped, stack of five"),
    ("farm muck heap", plus(comp(("s", mat("#4a3a22", 0.95), 2.0, (0, 0, 0), (1.3, 1, 0.6)), ("s", mat("#5a4628", 0.95), 1.3, (1.5, 0.5, 0), (1.2, 1, 0.6))), scatter(STRAW2, 14, 1.4, lambda p, m, x, y, rg: limb(p, m, (x, y * .6, 0.7), (x + .3, y * .6 + .1, 1.0), 0.02, 0.01, 3), 3)), ""),
    ("beehive white", comp(*[("c", WOOD, 0.025, 0, 0.3, sx * 0.2, sy * 0.2) for sx in (-1, 1) for sy in (-1, 1)], ("b", WHITE, (-0.27, -0.27, 0.3), (0.27, 0.27, 0.55)), ("b", FLWHITE, (-0.25, -0.25, 0.55), (0.25, 0.25, 0.75)), ("b", WHITE, (-0.23, -0.23, 0.75), (0.23, 0.23, 0.9)), ("c", GALV, 0.4, 0.9, 1.05, 0, 0, 0.05), ("b", BLACK, (-0.1, 0.27, 0.32), (0.1, 0.275, 0.34))), "WBC hive"),
    ("beehive national", comp(("b", CONC, (-0.3, -0.3, 0), (0.3, 0.3, 0.2)), ("b", mat("#b88a52", 0.8), (-0.23, -0.23, 0.2), (0.23, 0.23, 0.45)), ("b", mat("#a87a44", 0.8), (-0.23, -0.23, 0.46), (0.23, 0.23, 0.62)), ("b", mat("#b88a52", 0.8), (-0.23, -0.23, 0.63), (0.23, 0.23, 0.79)), ("b", GALV, (-0.26, -0.26, 0.79), (0.26, 0.26, 0.88)), ("b", BLACK, (-0.1, 0.23, 0.21), (0.1, 0.235, 0.23))), "stacked brood box and supers"),
    ("bird box", comp(("b", WOOD, (-0.08, -0.14, 1.9), (0.08, 0, 2.15)), ("b", BARK_D, (-0.11, -0.19, 2.15), (0.11, 0.01, 2.18)), ("l", BLACK, (0, -0.145, 2.07), (0, -0.13, 2.07), 0.018), ("c", BARK, 0.14, 0, 2.6, 0, 0.14, 0.12)), "on trunk section, hole faces -y"),
    ("bat box", comp(("b", BARK_D, (-0.1, -0.1, 2.9), (0.1, 0, 3.25)), ("b", BLACK, (-0.12, -0.13, 3.25), (0.12, 0.01, 3.28)), ("b", BLACK, (-0.08, -0.1, 2.88), (0.08, -0.07, 2.9)), ("c", BARK, 0.16, 0, 3.6, 0, 0.16, 0.14)), "slot entry underneath, on trunk section"),
    ("owl on post", lambda p: (p.zc(FENCE, 0.07, 0, 1.3, segs=7), owl_body(p, 1.3)), "tawny owl on fence post"),
    # moorland
    ("heather patch", plus(scatter((mat("#5a5a3a", 0.9), mat("#4a5234", 0.9)), 7, 0.8, _mound(0.45), 2), scatter((HEATH, mat("#b05f9c", 0.9)), 9, 0.8, lambda p, m, x, y, rg: blob(p, m, 0.28, (x, y, 0.32), (1.2, 1.2, 0.45), 5, 3), 2)), ""),
    ("bracken", scatter((mat("#5f8a36", 0.9), mat("#8a7a34", 0.9), L1), 14, 0.5, lambda p, m, x, y, rg: (limb(p, m, (x * .3, y * .3, 0), (x * 1.6, y * 1.6, 0.9), 0.02, 0.01, 3), p.sphere(m, 0.5, (x * 1.9, y * 1.9, 0.95), (0.5, 0.5, 0.08), 5, 2)), 6), "1 m high fronds"),
    ("cairn", comp(*[("s", (STONE, STONE2, STONE3)[(i + k) % 3], 0.24, (math.cos(i * 6.283 / n + k) * rr, math.sin(i * 6.283 / n + k) * rr, 0.12 + k * 0.3), (1.2, 1.0, 0.7)) for k, (n, rr) in enumerate(((7, 0.6), (5, 0.42), (4, 0.26), (2, 0.1), (1, 0.0))) for i in range(n)]), "summit cairn"),
    ("peat hag", comp(("b", PEAT, (-2, -1, 0), (2, 1, 1.0)), ("b", PEAT, (-2.4, -1.3, 0), (1.2, -0.6, 0.5)), ("b", mat("#7a8a3a", 0.95), (-2.1, -1.05, 1.0), (2.1, 1.05, 1.15)), ("s", HEATH, 0.5, (-1, 0.2, 1.2), (1.4, 1, 0.4)), ("s", mat("#5a5a3a", 0.9), 0.5, (0.9, -0.3, 1.2), (1.4, 1, 0.4)), ("c", mat("#1e1a16", 0.2), 1.0, 0, 0.03, -0.6, -1.9)), "eroded peat bank with pool"),
    ("grouse butt", plus(comp(*[("b", (STONE, STONE2, STONE3)[i % 3], (math.cos(a) * 1.2 - 0.3, math.sin(a) * 1.2 - 0.3, 0), (math.cos(a) * 1.2 + 0.3, math.sin(a) * 1.2 + 0.3, 1.1)) for i, a in enumerate([k * 0.524 for k in range(1, 12)])]), comp(*[("s", (mat("#6a7a3a", 0.9), HEATH)[i % 2], 0.36, (math.cos(a) * 1.2, math.sin(a) * 1.2, 1.12), (1, 1, 0.4)) for i, a in enumerate([k * 0.524 for k in range(1, 12)])])), "turf-topped stone shooting butt, entrance at +x"),
    # garden
    ("lawn patch", plus(ground(GRASS, 2, 2, 0.04), comp(*[("b", mat("#6aa844", 0.95), (-2 + i * 1.0, -2, 0.04), (-1.5 + i * 1.0, 2, 0.045)) for i in range(4)])), "4 m striped lawn tile"),
    ("vegetable patch", plus(ground(SOIL, 1.5, 1, 0.08), comp(*[("b", WOOD, lo, hi) for lo, hi in (((-1.55, -1.05, 0), (1.55, -1, 0.16)), ((-1.55, 1, 0), (1.55, 1.05, 0.16)), ((-1.55, -1, 0), (-1.5, 1, 0.16)), ((1.5, -1, 0), (1.55, 1, 0.16)))], *[("s", L2, 0.12, (-1.2 + i * 0.4, -0.6, 0.16), (1, 1, 0.8)) for i in range(7)], *[("s", mat("#7fae7a"), 0.16, (-1.2 + i * 0.6, 0, 0.18), (1, 1, 0.7)) for i in range(5)], *[("c", WOOD, 0.01, 0.08, 1.5, -1.0 + i * 0.5, 0.6) for i in range(5)], *[("s", L1, 0.14, (-1.0 + i * 0.5, 0.6, 0.7), (1, 1, 3)) for i in range(5)])), "with bean canes"),
    ("rockery", plus(comp(("s", SOIL, 1.3, (0, 0, 0), (1.3, 1, 0.45))), scatter((STONE, STONE2, STONE3), 9, 1.0, _rock(0.32), 5), scatter((PINK, PURPLE, DAFF, FLWHITE, L2), 10, 0.9, lambda p, m, x, y, rg: blob(p, m, 0.16, (x, y * .7, 0.5), (1.2, 1.2, 0.6), 5, 3), 6)), ""),
    ("pergola", comp(*[("b", WOOD, (sx * 1.2 - 0.06, sy * 1.5 - 0.06, 0), (sx * 1.2 + 0.06, sy * 1.5 + 0.06, 2.3)) for sx in (-1, 1) for sy in (-1, 1)], *[("b", WOOD, (sx * 1.2 - 0.04, -1.9, 2.3), (sx * 1.2 + 0.04, 1.9, 2.45)) for sx in (-1, 1)], *[("b", WOOD, (-1.6, -1.6 + i * 0.64, 2.45), (1.6, -1.54 + i * 0.64, 2.57)) for i in range(6)], ("s", L1, 0.5, (-1.2, -1.5, 2.3), (1, 1.6, 0.6)), ("s", L2, 0.5, (0, -1.2, 2.6), (2.2, 1, 0.4)), ("s", PURPLE, 0.2, (0.3, -1.2, 2.35), (1, 1, 1.6)), ("s", PURPLE, 0.18, (-0.5, -1.0, 2.35), (1, 1, 1.6)), ("l", BARK, (-1.2, -1.42, 0), (-1.15, -1.4, 2.4), 0.03)), "with wisteria"),
    ("trellis climbing rose", comp(*[("b", WOOD, (-0.9 + i * 0.3, -0.012, 0), (-0.87 + i * 0.3, 0.012, 1.8)) for i in range(7)], *[("b", WOOD, (-0.9, -0.02, 0.2 + i * 0.3), (0.93, 0, 0.23 + i * 0.3)) for i in range(6)], ("l", BARK, (0, 0.05, 0), (-0.3, 0.05, 1.5), 0.02), ("l", BARK, (0, 0.05, 0.3), (0.5, 0.05, 1.3), 0.015), *[("s", L1, 0.22, (x, 0.08, z), (1.3, 0.5, 1)) for x, z in ((-0.4, 0.8), (0.3, 0.7), (-0.2, 1.4), (0.5, 1.3), (0, 1.0), (-0.6, 1.2))], *[("s", FLRED, 0.06, (x, 0.2, z)) for x, z in ((-0.45, 0.85), (0.35, 0.8), (-0.15, 1.45), (0.55, 1.25), (0.05, 1.05), (-0.6, 1.3), (0.2, 0.55), (-0.3, 1.1))]), "1.8 m panel, front +y"),
    ("garden pond", plus(comp(("c", SLAB, 1.25, 0, 0.06), ("c", WATER, 1.0, 0.03, 0.08), ("c", L2, 0.18, 0.08, 0.09, 0.3, 0.2), ("c", L1, 0.14, 0.08, 0.09, -0.4, -0.1), ("s", ORANGE, 0.05, (0, -0.4, 0.07), (0.6, 2, 0.4))), scatter((STONE, STONE2), 6, 0, lambda p, m, x, y, rg: _rock(0.16)(p, m, math.cos(rg.random() * 6.28) * 1.1, math.sin(rg.random() * 6.28) * 1.1, rg), 4)), "small, with goldfish"),
    ("patio set", comp(("c", DGREY, 0.02, 0, 0.72), ("c", DGREY, 0.25, 0, 0.03), ("c", mat("#3a6a5a", 0.4), 0.55, 0.72, 0.75), ("c", WOOD, 0.02, 0.75, 2.2), ("c", CANVAS, 1.2, 2.0, 2.35, 0, 0, 0.03), *[o for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)) for o in (("b", DGREY, (sx * 0.95 - 0.21, sy * 0.95 - 0.21, 0.42), (sx * 0.95 + 0.21, sy * 0.95 + 0.21, 0.46)), ("b", DGREY, (sx * 1.15 - (0.21 if sy else 0.02), sy * 1.15 - (0.21 if sx else 0.02), 0.46), (sx * 1.15 + (0.21 if sy else 0.02), sy * 1.15 + (0.21 if sx else 0.02), 0.9)), ("c", DGREY, 0.015, 0, 0.42, sx * 0.95 - 0.17, sy * 0.95 - 0.17), ("c", DGREY, 0.015, 0, 0.42, sx * 0.95 + 0.17, sy * 0.95 + 0.17))]), "table, parasol, four chairs"),
    ("barbecue", comp(("s", BLACK, 0.3, (0, 0, 0.75), (1, 1, 0.9)), ("c", GALV, 0.29, 0.76, 0.78), ("c", BLACK, 0.03, 1.0, 1.06), ("l", GALV, (0.18, 0.1, 0.55), (0.3, 0.17, 0), 0.012), ("l", GALV, (-0.18, 0.1, 0.55), (-0.3, 0.17, 0), 0.012), ("l", GALV, (0, -0.2, 0.55), (0, -0.34, 0), 0.012)), "kettle barbecue"),
    ("trampoline", plus(comp(("c", BLACK, 1.5, 0.78, 0.8), ("c", BLUE, 1.8, 0.76, 0.82, 0, 0, 1.8), ("c", BLACK, 1.5, 0.8, 0.83)), lambda p: [(p.zc(GALV, 0.025, 0, 0.78, x=math.cos(i * 1.047) * 1.7, y=math.sin(i * 1.047) * 1.7, segs=5), p.zc(GALV, 0.02, 0.8, 2.6, x=math.cos(i * 1.047) * 1.78, y=math.sin(i * 1.047) * 1.78, segs=5), limb(p, DGREY, (math.cos(i * 1.047) * 1.78, math.sin(i * 1.047) * 1.78, 2.6), (math.cos(i * 1.047 + 1.047) * 1.78, math.sin(i * 1.047 + 1.047) * 1.78, 2.6), 0.015, 0.015, 4)) for i in range(6)]), "3.6 m with net poles"),
    ("paddling pool", comp(("c", BLUE, 0.9, 0, 0.3, 0, 0, 0.92), ("c", mat("#6ac0e0", 0.1), 0.86, 0.2, 0.24), ("c", YELLOW, 0.93, 0.28, 0.33, 0, 0, 0.9), ("s", YELLOW, 0.07, (0.3, 0.2, 0.28), (1, 1.3, 1)), ("s", YELLOW, 0.04, (0.3, 0.27, 0.34))), "with rubber duck"),
    ("garden bench", comp(*[("b", WOOD, (-0.75, -0.25 + i * 0.12, 0.42), (0.75, -0.15 + i * 0.12, 0.45)) for i in range(4)], *[("b", WOOD, (-0.75, 0.24, 0.55 + i * 0.13), (0.75, 0.27, 0.65 + i * 0.13)) for i in range(3)], *[o for s in (-1, 1) for o in (("b", WOOD, (s * 0.72 - 0.03, -0.25, 0), (s * 0.72 + 0.03, -0.19, 0.62)), ("b", WOOD, (s * 0.72 - 0.03, 0.22, 0), (s * 0.72 + 0.03, 0.28, 0.95)), ("b", WOOD, (s * 0.72 - 0.035, -0.27, 0.6), (s * 0.72 + 0.035, 0.24, 0.64)))]), "1.5 m timber, faces -y"),
    ("sundial", comp(("c", STONE2, 0.28, 0, 0.1), ("c", STONE2, 0.1, 0.1, 0.85, 0, 0, 0.08), ("c", STONE2, 0.2, 0.85, 0.92), ("c", GOLD, 0.17, 0.92, 0.93), ("l", GOLD, (0, -0.1, 0.93), (0, 0.1, 1.05), 0.01, 0.004)), ""),
    ("bird bath", comp(("c", STONE2, 0.22, 0, 0.08), ("c", STONE2, 0.07, 0.08, 0.65, 0, 0, 0.06), ("c", STONE2, 0.1, 0.65, 0.78, 0, 0, 0.32), ("c", WATER, 0.28, 0.775, 0.785)), ""),
    ("wheelbarrow", comp(("b", GREEN, (-0.3, -0.35, 0.3), (0.3, 0.4, 0.34)), ("b", GREEN, (-0.3, -0.35, 0.34), (-0.27, 0.4, 0.55)), ("b", GREEN, (0.27, -0.35, 0.34), (0.3, 0.4, 0.55)), ("b", GREEN, (-0.3, 0.37, 0.34), (0.3, 0.4, 0.6)), ("b", GREEN, (-0.3, -0.35, 0.34), (0.3, -0.32, 0.5)), ("l", TYRE, (-0.04, 0.6, 0.18), (0.04, 0.6, 0.18), 0.18), ("l", DGREY, (0.22, 0.6, 0.18), (0.25, -0.9, 0.5), 0.015), ("l", DGREY, (-0.22, 0.6, 0.18), (-0.25, -0.9, 0.5), 0.015), ("c", DGREY, 0.015, 0, 0.3, 0.25, -0.3), ("c", DGREY, 0.015, 0, 0.3, -0.25, -0.3), ("b", SOIL, (-0.27, -0.32, 0.34), (0.27, 0.37, 0.48))), ""),
    ("watering can", comp(("c", GALV, 0.1, 0, 0.26), ("l", GALV, (0, 0.08, 0.06), (0, 0.32, 0.3), 0.018, 0.012), ("l", GALV, (0, 0.3, 0.28), (0, 0.35, 0.33), 0.012, 0.035), ("l", GALV, (0, -0.09, 0.22), (0, -0.2, 0.15), 0.01), ("l", GALV, (0, -0.2, 0.15), (0, -0.1, 0.04), 0.01), ("l", GALV, (0, -0.07, 0.28), (0, 0.07, 0.28), 0.008)), ""),
):
    nat(nm, fn, note)

# more wildlife
DEER = mat("#a8683a", 0.85); ROE = mat("#b07a4a", 0.85); BADG = mat("#6a6a68", 0.9); OTTER = mat("#5a3e2a", 0.6); HIGHL = mat("#b0642a", 0.95)
DONK = mat("#8a8078", 0.9); ANTL = mat("#d8c8a0", 0.7)
_stag = dict(L=1.7, H=1.35, W=0.5, hl=0.4, neck=0.55)
for nm, fn, note in (
    ("red deer stag", plus(quad(DEER, 1.7, 1.35, 0.5, legs=mat("#7a4a2a", 0.85), hl=0.4, neck=0.55, leg_r=0.035, tail=(CANVAS, 0.06, 0.0, 0.04, 0.02), ears=(0.6, 0.35), snout=BLACK), antlers(m=ANTL, span=0.55, n=4, **_stag)), "with antlers"),
    ("roe doe", quad(ROE, 1.15, 0.9, 0.34, hl=0.28, neck=0.38, leg_r=0.022, tail=(FLWHITE, 0.04, 0.0, 0.04, 0.02), ears=(0.45, 0.6), snout=BLACK), ""),
    ("badger", plus(quad(BADG, 0.75, 0.3, 0.3, legs=BLACK, head=FLWHITE, hl=0.2, neck=-0.02, leg_r=0.035, tail=(BADG, 0.1, -0.05, 0.04, 0.02), ears=(0.3, 0.3), snout=BLACK), lambda p: [p.sphere(BLACK, 0.5, (s * 0.045, 0.75 * 0.5 + 0.2 * 0.62, 0.3 - 0.135 - 0.02 + 0.012), (0.04, 0.22, 0.1), 5, 3) for s in (-1, 1)]), "black eye stripes"),
    ("otter", quad(OTTER, 0.8, 0.26, 0.2, hl=0.16, neck=0.06, leg_r=0.025, tail=(OTTER, 0.45, -0.1, 0.06, 0.015), ears=(0.3, 0.2), snout=mat("#c8b090")), "long tapering tail"),
    ("highland cow", plus(quad(HIGHL, 2.0, 1.25, 0.85, hl=0.46, neck=0.05, leg_r=0.07, tail=(HIGHL, 0.1, -0.6, 0.04, 0.03), ears=(0.7, 0.05), snout=SKINP), horns(2.0, 1.25, 0.85, 0.46, 0.05, ANTL, 0.32, 0.3, 0.035), lambda p: blob(p, mat("#c0742e", 0.95), 0.2, (0, 1.19, 1.0), (1.2, 0.9, 0.7), 5, 3)), "shaggy with long horns"),
    ("shire horse", plus(quad(mat("#2a2420", 0.7), 2.5, 1.9, 0.8, legs=mat("#2a2420", 0.7), hl=0.65, neck=0.65, leg_r=0.075, tail=(BLACK, 0.3, -0.9, 0.09, 0.04), ears=(0.2, 0.55), snout=FLWHITE), lambda p: [p.zc(FLWHITE, 0.11, 0, 0.3, x=x, y=y, segs=6, r2=0.09) for x in (-0.224, 0.224) for y in (-0.8, 0.8)]), "white feathered feet"),
    ("donkey", quad(DONK, 1.5, 1.1, 0.48, hl=0.42, neck=0.35, leg_r=0.035, tail=(DONK, 0.12, -0.5, 0.03, 0.04), ears=(0.25, 0.95), snout=FLWHITE), "long ears"),
    ("goat", plus(quad(FLWHITE, 1.0, 0.7, 0.36, hl=0.24, neck=0.25, leg_r=0.025, tail=(FLWHITE, 0.05, 0.25, 0.025, 0.01), ears=(0.6, 0.0), snout=SKINP, patches=mat("#8a6a4a")), horns(1.0, 0.7, 0.36, 0.24, 0.25, DGREY, 0.03, 0.16, 0.015), lambda p: limb(p, FLWHITE, (0, 0.68, 0.72), (0, 0.69, 0.6), 0.02, 0.004, 4)), "with beard and horns"),
    ("sheepdog", plus(quad(BLACK, 0.85, 0.52, 0.26, legs=FLWHITE, hl=0.2, neck=0.14, leg_r=0.025, tail=(BLACK, 0.3, -0.1, 0.035, 0.03), ears=(0.3, 0.45), snout=FLWHITE), lambda p: p.sphere(FLWHITE, 0.5, (0, 0.3, 0.37), (0.2, 0.22, 0.24), 5, 3)), "border collie, white chest"),
    ("cat on wall", plus(comp(("b", mat("#9a4a36", 0.9), (-0.8, -0.11, 0), (0.8, 0.11, 1.2)), ("b", STONE2, (-0.82, -0.14, 1.2), (0.82, 0.14, 1.26))), lambda p: (setattr(p, "M", Matrix.Translation((0, 0, 1.26)) @ Matrix.Rotation(math.pi / 2, 4, "Z")), quad(ORANGE, 0.42, 0.25, 0.15, hl=0.11, neck=0.07, leg_r=0.014, tail=(ORANGE, 0.1, 0.22, 0.016, 0.012), ears=(0.3, 0.55), legs=FLWHITE)(p))), "ginger cat on brick garden wall"),
    ("grey heron", bird(mat("#9aa2aa", 0.8), 0.7, 0.5, neck=0.38, beak=DAFF, legc=mat("#8a8a5a"), wing=mat("#6a727a", 0.8), head=FLWHITE), "tall, long neck and legs"),
    ("robin", plus(bird(mat("#7a6248", 0.9), 0.13, 0.03, neck=0.0, beak=DGREY, legc=DGREY), lambda p: p.sphere(mat("#e0561e", 0.7), 0.5, (0, 0.035, 0.05), (0.06, 0.09, 0.06), 5, 3)), "red breast"),
    ("blackbird", bird(BLACK, 0.24, 0.05, neck=0.0, beak=BEAK, legc=DGREY, tailup=0.1), "orange beak"),
    ("magpie", plus(bird(BLACK, 0.3, 0.06, neck=0.0, beak=BLACK, legc=BLACK, wing=mat("#1d3a6a", 0.3)), lambda p: (p.sphere(FLWHITE, 0.5, (0, 0.0, 0.085), (0.15, 0.2, 0.12), 5, 3), limb(p, BLACK, (0, -0.15, 0.1), (0, -0.42, 0.09), 0.025, 0.008, 4))), "white belly, long tail"),
    ("tawny owl", lambda p: owl_body(p, 0), "perched pose"),
    ("pheasant", plus(bird(mat("#a8552a", 0.6), 0.5, 0.15, neck=0.1, beak=CANVAS, legc=DGREY, head=mat("#1f4a3a", 0.3), wing=mat("#c8843a", 0.7)), lambda p: (limb(p, mat("#b88a4a"), (0, -0.25, 0.22), (0, -0.85, 0.2), 0.03, 0.006, 4), p.zc(FLWHITE, 0.045, 0.335, 0.35, y=0.225, segs=6))), "cock, long tail and white collar"),
    ("canada goose", bird(mat("#8a7a62", 0.9), 0.8, 0.22, neck=0.32, beak=BLACK, legc=BLACK, head=BLACK, wing=mat("#6a5a48", 0.9)), ""),
    ("grey squirrel", grey_squirrel, ""),
):
    nat(nm, fn, note)

finish_pack("nature")
