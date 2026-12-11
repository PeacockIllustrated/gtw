# English buildings for the GTW england pack: houses, shops, civic and
# industrial buildings, and boundary pieces. Generic designs, invented names.
#
#   python3 assets/blender/england_buildings.py <repo>/assets [--render]
#
# Writes assets/england_pack/buildings/*.glb, manifest_buildings.json and
# preview_buildings.jpg. Metres, Z up in Blender, front faces +Y, origin on the
# ground under the centre.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from england_pack import *
from contextlib import contextmanager

BRICK = mat("#9c4a35", 0.9)
BRICK_D = mat("#7a3a2b", 0.9)
BRICK_Y = mat("#c2a56e", 0.9)
STONE = mat("#b9ab8c", 0.9)
STONE_G = mat("#8d8a82", 0.95)
CREAM = mat("#e8e0cc", 0.8)
PEBBLE = mat("#cfc5ad", 0.95)
SLATE = mat("#474d57", 0.7)
TILE = mat("#a0502f", 0.8)
THATCH = mat("#b3944f", 0.95)
FELT = mat("#2c2e30", 0.9)
CLAD = mat("#6f8291", 0.5, 0.4)
CLAD_L = mat("#c9cdd0", 0.5, 0.3)
TIMBER_B = mat("#26221f", 0.9)
RUST = mat("#8a3b2a", 0.8)
GLASS_L = mat("#a9d2d6", 0.1)
NAVY = mat("#1c2c4c", 0.5)
DGREEN = mat("#1e4634", 0.5)
MAROON = mat("#6b1f2a", 0.5)
TEAL = mat("#1f8a8a", 0.5)
PINK = mat("#e88aa6", 0.5)
SKY = mat("#5fb0e0", 0.5)
LAMP_B = mat("#2a5bd8", 0.3, emit=1.2)


def bld(name, fn, note=""):
    p = Part(name)
    fn(p)
    p.M = Matrix.Identity(4)
    register("buildings", name, [p.finish()], note)


@contextmanager
def on(p, f):
    """Local frame whose +y is the outward normal of wall `f`."""
    old = p.M.copy()
    p.M = old @ Matrix.Rotation(FACE[f], 4, "Z")
    yield
    p.M = old


@contextmanager
def at(p, x=0, y=0, z=0):
    old = p.M.copy()
    p.M = old @ Matrix.Translation((x, y, z))
    yield
    p.M = old


def window(p, x, z, w, h, d, bars=True, sill=True, frame=WHITE):
    p.box(frame, (x - w / 2 - .06, d - .02, z - .06), (x + w / 2 + .06, d + .02, z + h + .06))
    p.box(GLASS, (x - w / 2, d, z), (x + w / 2, d + .035, z + h))
    if bars:
        p.box(frame, (x - w / 2, d, z + h / 2 - .025), (x + w / 2, d + .05, z + h / 2 + .025))
    if sill:
        p.box(CONC, (x - w / 2 - .12, d, z - .14), (x + w / 2 + .12, d + .1, z - .06))


def door(p, x, d, col, w=0.9, h=2.05, fan=True, z=0.15, frame=WHITE):
    p.box(CONC, (x - w / 2 - .15, d, 0), (x + w / 2 + .15, d + .35, z))
    top = z + h + (.4 if fan else 0)
    p.box(frame, (x - w / 2 - .08, d - .02, z), (x + w / 2 + .08, d + .02, top + .08))
    p.box(col, (x - w / 2, d, z), (x + w / 2, d + .04, z + h))
    if fan:
        p.box(GLASS, (x - w / 2, d, z + h + .06), (x + w / 2, d + .035, top))
    p.box(GOLD, (x - .12, d + .04, z + 1.0), (x + .12, d + .052, z + 1.06))
    p.box(GOLD, (x + w / 2 - .14, d + .04, z + 1.1), (x + w / 2 - .08, d + .08, z + 1.16))


def gable(p, W, D, z0, rise, rm, wm=None, axis="x", o=0.3, ov=0.2, c=(0, 0), t=0.12):
    """Pitched roof over a W x D footprint. axis = direction of the ridge."""
    cx, cy = c
    if axis == "x":
        hs, cc, a0, a1 = D / 2, cy, cx - W / 2, cx + W / 2
    else:
        hs, cc, a0, a1 = W / 2, cx, cy - D / 2, cy + D / 2
    s = rise / hs
    if wm:
        p.prism(wm, [(cc - hs, z0), (cc + hs, z0), (cc, z0 + rise - .01)], a0, a1, axis)
    e, ze, zr = hs + o, z0 - o * s, z0 + rise
    p.prism(rm, [(cc - e, ze), (cc, zr), (cc, zr + t), (cc - e, ze + t)], a0 - ov, a1 + ov, axis)
    p.prism(rm, [(cc + e, ze), (cc + e, ze + t), (cc, zr + t), (cc, zr)], a0 - ov, a1 + ov, axis)


def chimney(p, x, y, z0, z1, m=BRICK, pots=2, w=0.9, dd=0.55):
    p.box(m, (x - w / 2, y - dd / 2, z0), (x + w / 2, y + dd / 2, z1))
    p.box(CONC, (x - w / 2 - .05, y - dd / 2 - .05, z1), (x + w / 2 + .05, y + dd / 2 + .05, z1 + .08))
    for i in range(pots):
        px = x + (i - (pots - 1) / 2) * 0.4
        p.zc(TILE, .1, z1 + .08, z1 + .45, px, y, 6, .08)


def flat_roof(p, W, D, H, wall, cap=CONC, par=0.4, c=(0, 0)):
    cx, cy = c
    p.box(FELT, (cx - W / 2 + .2, cy - D / 2 + .2, H), (cx + W / 2 - .2, cy + D / 2 - .2, H + .1))
    for (a, b) in (((cx - W / 2, cy - D / 2), (cx + W / 2, cy - D / 2 + .22)), ((cx - W / 2, cy + D / 2 - .22), (cx + W / 2, cy + D / 2)),
                   ((cx - W / 2, cy - D / 2), (cx - W / 2 + .22, cy + D / 2)), ((cx + W / 2 - .22, cy - D / 2), (cx + W / 2, cy + D / 2))):
        p.box(wall, (a[0], a[1], H), (b[0], b[1], H + par))
        p.box(cap, (a[0] - .03, a[1] - .03, H + par), (b[0] + .03, b[1] + .03, H + par + .06))


def gutters(p, W, D, H):
    for s in (1, -1):
        p.box(TRIM, (-W / 2, s * (D / 2 + .22), H - .1), (W / 2, s * (D / 2 + .34), H - .02))
    p.box(TRIM, (W / 2 - .3, D / 2 + .02, 0), (W / 2 - .22, D / 2 + .1, H - .1))


def bay(p, x, d, w, z0, z1, wall, roofm=SLATE, out=0.6):
    p.box(wall, (x - w / 2, d - .1, z0), (x + w / 2, d + out, z1))
    for (a, b) in ((z0 + .8, z1 - .25),):
        p.box(WHITE, (x - w / 2 + .1, d + out, a - .06), (x + w / 2 - .1, d + out + .02, b + .06))
        p.box(GLASS, (x - w / 2 + .16, d + out, a), (x + w / 2 - .16, d + out + .04, b))
        p.box(WHITE, (x - .03, d + out, a), (x + .03, d + out + .055, b))
        for s in (1, -1):
            p.box(GLASS, (x + s * (w / 2 + .03), d + .08, a), (x + s * w / 2, d + out - .08, b))
    p.box(roofm, (x - w / 2 - .08, d - .1, z1), (x + w / 2 + .08, d + out + .08, z1 + .12))


def house(p, W, D, fl, wall, roofm, doorc, doorx=0.0, xs=(-1.5, 1.5), ww=1.1, wh=1.4, rise=2.4, axis="x", fh=2.8,
          chim=(), back=True, ov=0.2, o=0.3, t=0.12, bars=True, wall_up=None, chm=None):
    H = fl * fh
    p.box(wall, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    if wall_up:
        p.box(wall_up, (-W / 2 - .015, -D / 2 - .015, fh), (W / 2 + .015, D / 2 + .015, H))
    gable(p, W, D, H, rise, roofm, wall_up or wall, axis, o, ov, t=t)
    dp = 0.02 if wall_up else 0.0
    for f_, has_door in (("+y", True), ("-y", False)):
        if f_ == "-y" and not back:
            break
        with on(p, f_):
            if has_door and doorc:
                door(p, doorx, D / 2, doorc)
            for f in range(fl):
                for x in xs:
                    if has_door and doorc and f == 0 and abs(x - doorx) < ww / 2 + .6:
                        continue
                    window(p, x, f * fh + (1.0 if fh > 2.5 else .85), ww, wh, D / 2 + (dp if f else 0), bars)
    if axis == "x":
        gutters(p, W, D, H)
    for cx in chim:
        if axis == "x":
            chimney(p, cx, 0, H + rise - .7, H + rise + 1.0, chm or wall)
        else:
            chimney(p, 0, cx, H + rise - .7, H + rise + 1.0, chm or wall)
    return H


def shopfront(p, x0, x1, d, name, fascia, txt=WHITE, doorx=None, top=3.3, riser=None):
    riser = riser or fascia
    w = x1 - x0
    p.box(riser, (x0 + .1, d, 0), (x1 - .1, d + .06, .55))
    p.box(WHITE, (x0 + .1, d, .55), (x1 - .1, d + .03, top - .7))
    p.box(GLASS, (x0 + .2, d, .62), (x1 - .2, d + .045, top - .78))
    if doorx is None:
        doorx = x1 - .95
    p.box(fascia, (doorx - .55, d, 0), (doorx + .55, d + .07, top - .72))
    p.box(GLASS, (doorx - .4, d, .3), (doorx + .4, d + .085, 2.0))
    p.box(CHROME, (doorx + .3, d + .085, 1.0), (doorx + .34, d + .12, 1.4))
    p.box(CONC, (doorx - .6, d, 0), (doorx + .6, d + .3, .06))
    p.box(fascia, (x0 + .03, d, top - .7), (x1 - .03, d + .14, top))
    p.box(TRIM, (x0, d, top), (x1, d + .2, top + .06))
    if name:
        size = min(.42, (w - .5) / (.62 * max(len(name), 1)))
        p.text(txt, name, size, ((x0 + x1) / 2, d + .145, top - .36), "+y")


def sign_band(p, name, d, z, w, col, txt=WHITE, size=.5, h=.8):
    p.box(col, (-w / 2, d, z - h / 2), (w / 2, d + .08, z + h / 2))
    p.text(txt, name, size, (0, d + .085, z - .02), "+y")


def roller(p, x, d, w, h, col):
    p.box(DGREY, (x - w / 2 - .1, d, 0), (x + w / 2 + .1, d + .03, h + .15))
    p.box(col, (x - w / 2, d, 0), (x + w / 2, d + .06, h))
    for i in range(1, 4):
        p.box(DGREY, (x - w / 2, d + .06, h * i / 4 - .02), (x + w / 2, d + .07, h * i / 4 + .02))


# ------------------------------------------------------------------ houses

def terraced(wall, doorc, bayw=False, roofm=SLATE, sills=True):
    def f(p, W=5.0, D=8.0):
        H, rise = 5.6, 2.3
        p.box(wall, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
        gable(p, W, D, H, rise, roofm, wall, "x", .3, 0.0)
        with on(p, "+y"):
            door(p, -1.5, D / 2, doorc)
            if bayw:
                bay(p, .9, D / 2, 2.2, 0, 2.9, wall)
            else:
                window(p, .9, 1.0, 1.3, 1.6, D / 2)
            window(p, .9, 3.7, 1.2, 1.5, D / 2)
            window(p, -1.5, 3.7, .9, 1.5, D / 2)
            p.box(CREAM, (-W / 2, D / 2, 2.95), (W / 2, D / 2 + .03, 3.1))
        with on(p, "-y"):
            door(p, 1.4, D / 2, doorc, fan=False)
            window(p, -.9, 1.0, 1.1, 1.3, D / 2)
            window(p, -.9, 3.7, 1.0, 1.3, D / 2)
            window(p, 1.4, 3.7, .9, 1.3, D / 2)
        gutters(p, W, D, H)
        chimney(p, W / 2 - .5, 0, H + rise - .8, H + rise + 1.0, wall)
    return f


def terrace_row(p):
    cols = [(BRICK, RED, False), (BRICK, NAVY, True), (BRICK, DGREEN, False), (BRICK, BLACK, True)]
    for i, (w, d, b) in enumerate(cols):
        with at(p, (i - 1.5) * 5.0):
            terraced(w, d, b)(p)


def semi_pair(p):
    W, D, H, rise = 14.0, 8.0, 5.6, 2.6
    p.box(BRICK, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    p.box(PEBBLE, (-W / 2 - .015, -D / 2 - .015, 2.9), (W / 2 + .015, D / 2 + .015, H))
    gable(p, W, D, H, rise, TILE, PEBBLE, "x")
    for s in (1, -1):
        with on(p, "+y"):
            bx = s * 2.2
            bay(p, bx, D / 2, 2.6, 0, 5.4, BRICK, TILE)
            p.box(GLASS, (bx - 1.14, D / 2 + .6, 3.6), (bx + 1.14, D / 2 + .64, 5.1))
            p.box(WHITE, (bx - 1.2, D / 2 + .6, 3.54), (bx + 1.2, D / 2 + .62, 5.16))
            p.prism(TILE, [(bx - 1.6, 5.4), (bx + 1.6, 5.4), (bx, 6.7)], D / 2 - .5, D / 2 + .75, "y")
            door(p, s * 5.4, D / 2, RED if s > 0 else NAVY)
            p.box(TILE, (s * 5.4 - .9, D / 2, 2.75), (s * 5.4 + .9, D / 2 + .7, 2.85))
            window(p, s * 5.4, 3.8, 1.0, 1.3, D / 2 + .02)
        with on(p, "-y"):
            for z in (1.0, 3.8):
                window(p, s * 2.2, z, 1.6, 1.3, D / 2 + (.02 if z > 3 else 0))
                window(p, s * 5.4, z, 1.0, 1.3, D / 2 + (.02 if z > 3 else 0))
    gutters(p, W, D, H)
    chimney(p, 0, 0, H + rise - .8, H + rise + 1.1, BRICK, 4, 1.6)


def detached(p):
    H = house(p, 10, 8, 2, BRICK_D, TILE, DGREEN, 0, (-3.2, 0, 3.2), 1.5, 1.4, 2.7, chim=(-4.2,))
    # porch and attached garage
    p.prism(TILE, [(-1.1, 2.75), (1.1, 2.75), (0, 3.4)], 4.0, 5.0, "y")
    for s in (1, -1):
        p.box(WHITE, (s * .9 - .06, 4.85, .15), (s * .9 + .06, 4.97, 2.75))
    p.box(BRICK_D, (5, -3, 0), (8.2, 3.2, 2.6))
    p.box(FELT, (4.98, -3.1, 2.6), (8.3, 3.3, 2.72))
    p.box(WHITE, (5.3, 3.2, 0), (7.9, 3.26, 2.2))
    for i in range(1, 4):
        p.box(GREY, (5.3, 3.26, i * .55 - .01), (7.9, 3.27, i * .55 + .01))


def bungalow(p):
    house(p, 12, 8, 1, PEBBLE, TILE, BLUE, 1.2, (-3.6, -1.2, 4.2), 1.6, 1.3, 2.2, chim=(-3,), chm=BRICK)
    with on(p, "+y"):
        bay(p, -3.6, 4, 2.6, 0, 2.6, PEBBLE, TILE)


def stone_cottage(p):
    house(p, 8.5, 6, 2, STONE, SLATE, DGREEN, 0, (-2.6, 0, 2.6), .9, 1.0, 2.4, fh=2.4, chim=(-3.7, 3.7))
    p.prism(SLATE, [(-.9, 2.3), (.9, 2.3), (0, 2.9)], 3.0, 3.8, "y")


def thatched_cottage(p):
    house(p, 9, 6, 1, CREAM, THATCH, BLACK, -1, (-3.2, 1.2, 3.2), .9, 1.0, 3.6, fh=2.5, chim=(3.6,), chm=BRICK, o=.55, ov=.4, t=.4)
    # timber framing and a ridge cap
    for x in (-4.4, -2.1, 0.2, 2.2, 4.4):
        p.box(TIMBER_B, (x - .07, 3.0, 0), (x + .07, 3.025, 2.5))
    p.box(TIMBER_B, (-4.5, 3.0, 2.3), (4.5, 3.03, 2.45))
    p.prism(mat("#9a7f40", .95), [(-.7, 6.0), (0, 6.75), (.7, 6.0), (0, 6.3)][:3], -4.9, 4.9, "x")
    for s in (-1, 1):
        with on(p, "+y"):
            window(p, s * 2.2, 3.6, .8, .7, 2.2 if False else 3.0 - 1.2, sill=False)


def georgian(p):
    W, D, fh = 7.0, 10.0, 3.2
    H = 3 * fh + .4
    p.box(BRICK_Y, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    p.box(CREAM, (-W / 2 - .02, D / 2 - .5, 0), (W / 2 + .02, D / 2 + .02, fh + .2))
    p.box(CREAM, (-W / 2 - .06, D / 2, H - .7), (W / 2 + .06, D / 2 + .12, H - .5))
    flat_roof(p, W, D, H, BRICK_Y, CREAM, .5)
    with on(p, "+y"):
        d = D / 2
        door(p, -2.1, d + .02, BLACK, 1.0, 2.2)
        for s in (-1, 1):
            p.zc(WHITE, .1, .15, 2.9, -2.1 + s * .75, d + .2, 8)
        p.box(WHITE, (-3.05, d, 2.9), (-1.15, d + .4, 3.05))
        for f in range(3):
            for x in (-2.1, 0.1, 2.3):
                if f == 0 and x < -1:
                    continue
                window(p, x, f * fh + (1.0 if f < 2 else .9), 1.1, 1.9 if f < 2 else 1.4, d + (.02 if f == 0 else 0))
        # area railings
        p.box(TRIM, (-1.0, d + 1.0, .95), (3.5, d + 1.04, 1.0))
        for i in range(10):
            p.box(TRIM, (-1.0 + i * .5, d + 1.0, 0), (-.97 + i * .5, d + 1.03, 1.0))
    with on(p, "-y"):
        for f in range(3):
            for x in (-2, 2):
                window(p, x, f * fh + 1.0, 1.1, 1.6, D / 2)
    chimney(p, W / 2 - .5, 1, H, H + 1.6, BRICK_Y, 4, .7, 1.8)


def farmhouse(p):
    house(p, 13, 7.5, 2, STONE_G, SLATE, MAROON, 0, (-4.8, -2.4, 0, 2.4, 4.8), 1.0, 1.5, 2.6, chim=(-5.9, 5.9))
    p.prism(SLATE, [(-1.2, 2.5), (1.2, 2.5), (0, 3.3)], 3.75, 4.9, "y")
    for s in (1, -1):
        p.box(STONE_G, (s * 1.0 - .12, 3.75, 0), (s * 1.0 + .12, 4.8, 2.5))


# ------------------------------------------------------------------- flats

def tower_block(p):
    W, D, fh, n = 20.0, 14.0, 2.8, 10
    H = n * fh + .6
    p.box(CONC, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    p.box(DGREY, (-W / 2 - .02, -D / 2 - .02, 0), (W / 2 + .02, D / 2 + .02, .6))
    PAN = mat("#d9d3c2", .8)
    for f_ in ("+y", "-y"):
        with on(p, f_):
            for i in range(n):
                z = .6 + i * fh
                p.box(GLASS, (-W / 2 + .5, D / 2, z + 1.0), (W / 2 - .5, D / 2 + .03, z + 2.3))
                p.box(PAN, (-W / 2 + .5, D / 2, z + .1), (W / 2 - .5, D / 2 + .05, z + .95))
            for k in range(-4, 5):
                p.box(CONC, (k * 2.3 - .2, D / 2, .6), (k * 2.3 + .2, D / 2 + .12, H))
    for f_ in ("+x", "-x"):
        with on(p, f_):
            for i in range(n):
                window(p, 0, .6 + i * fh + 1.0, 1.4, 1.3, W / 2, False, False)
    with on(p, "+y"):
        p.box(BLUE, (-2.5, D / 2, 0), (2.5, D / 2 + 1.6, 3.0))
        p.box(GLASS, (-1.6, D / 2 + 1.6, .1), (1.6, D / 2 + 1.63, 2.4))
        p.text(WHITE, "ASHDOWN HOUSE", .3, (0, D / 2 + 1.61, 2.7), "+y")
    p.box(CONC, (-W / 2 - .1, -D / 2 - .1, H), (W / 2 + .1, D / 2 + .1, H + .3))
    p.box(CONC, (-3, -2.5, H + .3), (3, 2.5, H + 3.0))
    p.zc(DGREY, .04, H + 3, H + 7, 2, 0, 5)


def low_rise_flats(p):
    W, D, fh = 18.0, 9.0, 2.8
    H = 3 * fh
    p.box(BRICK_Y, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    flat_roof(p, W, D, H, BRICK_Y)
    for f_ in ("+y", "-y"):
        with on(p, f_):
            for f in range(3):
                for x in (-7, -4.2, 4.2, 7):
                    window(p, x, f * fh + 1.0, 1.6, 1.3, D / 2, False)
                if f and f_ == "+y":
                    for s in (-1, 1):
                        p.box(WHITE, (s * 5.6 - 2.6, D / 2, f * fh - .05), (s * 5.6 + 2.6, D / 2 + 1.0, f * fh + .08))
                        p.box(DGREY, (s * 5.6 - 2.6, D / 2 + .95, f * fh + .08), (s * 5.6 + 2.6, D / 2 + 1.0, f * fh + 1.0))
    with on(p, "+y"):
        p.box(CREAM, (-1.8, D / 2, 0), (1.8, D / 2 + .3, H + .4))
        p.box(GLASS, (-1.0, D / 2 + .3, 2.8), (1.0, D / 2 + .33, H - .4))
        door(p, 0, D / 2 + .3, BLUE, 1.2, 2.1, False)


# ------------------------------------------------------------- pubs, shops

def pub(p):
    W, D, H, rise = 13.0, 9.0, 6.2, 2.6
    p.box(CREAM, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    p.box(DGREEN, (-W / 2 - .02, -D / 2 - .02, 0), (W / 2 + .02, D / 2 + .02, 1.0))
    gable(p, W, D, H, rise, SLATE, CREAM, "x")
    with on(p, "+y"):
        d = D / 2
        door(p, 0, d + .02, DGREEN, 1.3, 2.1)
        for x in (-4.6, -2.3, 2.3, 4.6):
            window(p, x, 1.15, 1.5, 1.5, d)
            window(p, x, 4.1, 1.2, 1.4, d)
        window(p, 0, 4.1, 1.2, 1.4, d)
        sign_band(p, "THE KINGS ARMS", d, 3.3, 9.0, DGREEN, GOLD, .45, .7)
        # hanging sign
        p.box(TRIM, (5.9, d, 5.2), (5.96, d + 1.3, 5.26))
        p.box(DGREEN, (5.88, d + .3, 4.0), (5.98, d + 1.2, 5.1))
        for s in (-1, 1):
            p.box(GOLD, (5.93 + s * .05, d + .42, 4.25), (5.93 + s * .062, d + 1.08, 4.85))
            p.box(RED, (5.93 + s * .062, d + .6, 4.4), (5.93 + s * .07, d + .9, 4.7))
        # lamps
        for x in (-1.2, 1.2):
            p.box(HEAD, (x - .1, d + .02, 2.6), (x + .1, d + .2, 2.9))
    with on(p, "-y"):
        for x in (-4, 0, 4):
            window(p, x, 4.1, 1.2, 1.4, D / 2)
        door(p, 3, D / 2 + .02, DGREEN, fan=False)
    gutters(p, W, D, H)
    chimney(p, -5.6, 0, H + rise - .8, H + rise + 1.1, BRICK)
    chimney(p, 5.6, 0, H + rise - .8, H + rise + 1.1, BRICK)


def shop_unit(p, name, fascia, wall=BRICK, W=6.0, D=9.0, txt=WHITE, roof="gable", ov=0.0, extra=None):
    H = 6.3
    p.box(wall, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    if roof == "gable":
        gable(p, W, D, H, 2.2, SLATE, wall, "x", .3, ov)
        chimney(p, W / 2 - .5, 0, H + 1.5, H + 3.2, wall)
    else:
        flat_roof(p, W, D, H, wall)
    with on(p, "+y"):
        shopfront(p, -W / 2, W / 2, D / 2, name, fascia, txt)
        for x in (-W / 4, W / 4):
            window(p, x, 4.0, 1.1, 1.5, D / 2)
        if extra:
            extra(p, D / 2)
    with on(p, "-y"):
        door(p, -W / 4, D / 2, DGREY, fan=False)
        window(p, W / 4, 1.0, 1.0, 1.2, D / 2)
        window(p, W / 4, 4.0, 1.0, 1.2, D / 2)


def shop(name, fascia, wall=BRICK, txt=WHITE, roof="gable", extra=None, W=6.0):
    return lambda p: shop_unit(p, name, fascia, wall, W, txt=txt, roof=roof, ov=.15, extra=extra)


def awning(col):
    def f(p, d):
        p.prism(col, [(d, 2.75), (d + 1.2, 2.3), (d + 1.2, 2.22), (d, 2.6)], -2.8, 2.8, "x")
    return f


def corner_shop(p):
    W, D, H = 7.0, 9.0, 6.3
    p.box(BRICK, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    gable(p, W, D, H, 2.3, SLATE, BRICK, "x")
    chimney(p, -W / 2 + .6, 0, H + 1.5, H + 3.3)
    with on(p, "+y"):
        shopfront(p, -W / 2, W / 2, D / 2, "PATEL & SONS NEWS", RED, WHITE, doorx=0)
        for x in (-1.8, 1.8):
            window(p, x, 4.0, 1.1, 1.5, D / 2)
    with on(p, "+x"):
        shopfront(p, -D / 2, 0, W / 2, "OFF LICENCE", RED, WHITE, doorx=-.9)
        for x in (-2.5, 2.5):
            window(p, x, 4.0, 1.1, 1.5, W / 2)
    with on(p, "-y"):
        door(p, 0, D / 2, DGREY, fan=False)
        window(p, 2, 4.0, 1.0, 1.2, D / 2)


def bank(p):
    W, D, H = 10.0, 11.0, 8.0
    p.box(STONE, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    flat_roof(p, W, D, H, STONE, STONE, .6)
    with on(p, "+y"):
        d = D / 2
        p.box(STONE_G, (-W / 2 - .05, d, 0), (W / 2 + .05, d + .08, .7))
        p.box(STONE, (-W / 2 - .1, d, H - 1.4), (W / 2 + .1, d + .35, H - 1.0))
        for x in (-4.2, -1.5, 1.5, 4.2):
            p.zc(STONE, .28, .7, H - 1.4, x, d + .2, 8)
        door(p, 0, d, mat("#3a2a1c", .6), 1.6, 2.5, True, .3, STONE)
        for x in (-2.9, 2.9):
            window(p, x, 1.4, 1.4, 2.3, d, frame=STONE)
            window(p, x, 4.6, 1.3, 1.6, d, frame=STONE)
        window(p, 0, 4.6, 1.3, 1.6, d, frame=STONE)
        p.text(TRIM, "COUNTY BANK", .42, (0, d + .36, H - 1.2), "+y")
    with on(p, "-y"):
        for x in (-3, 0, 3):
            window(p, x, 4.6, 1.2, 1.5, D / 2, False)


def shop_row(p):
    units = [("BAKERS OVEN", mat("#b9722e", .5)), ("BARGAIN BOX", YELLOW), ("TOP CUTS", NAVY), ("GOLDEN WOK", RED), ("PAGE ONE BOOKS", DGREEN)]
    W, D, H = 5.5, 10.0, 9.0
    n = len(units)
    T = n * W
    p.box(BRICK_Y, (-T / 2, -D / 2, 0), (T / 2, D / 2, H))
    flat_roof(p, T, D, H, BRICK_Y)
    with on(p, "+y"):
        for i, (nm, col) in enumerate(units):
            x0 = -T / 2 + i * W
            shopfront(p, x0, x0 + W, D / 2, nm, col, TRIM if col is YELLOW else WHITE)
            for z in (4.2, 6.9):
                for dx in (1.4, 4.1):
                    window(p, x0 + dx, z, 1.1, 1.4, D / 2, False)
            p.box(CREAM, (x0 - .08, D / 2, 3.36), (x0 + .08, D / 2 + .05, H))
        p.box(CREAM, (T / 2 - .08, D / 2, 3.36), (T / 2 + .08, D / 2 + .05, H))
    with on(p, "-y"):
        for i in range(n):
            x0 = -T / 2 + i * W + W / 2
            door(p, x0 - 1, D / 2, DGREY, fan=False)
            for z in (4.2, 6.9):
                window(p, x0, z, 1.2, 1.3, D / 2, False, False)


def supermarket(p):
    W, D, H = 32.0, 22.0, 6.5
    p.box(CLAD_L, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    p.box(BRICK_Y, (-W / 2 - .03, -D / 2 - .03, 0), (W / 2 + .03, D / 2 + .03, 1.2))
    gable(p, W, D, H, 1.2, mat("#9aa0a4", .5, .4), CLAD_L, "y", .3, .3)
    with on(p, "+y"):
        d = D / 2
        p.box(DGREEN, (-W / 2 - .05, d, 4.4), (W / 2 + .05, d + .15, 6.0))
        p.text(WHITE, "FRESHWAY", 1.1, (0, d + .16, 5.2), "+y")
        p.box(GLASS, (-13, d, .3), (13, d + .05, 3.6))
        for i in range(-6, 7):
            p.box(WHITE, (i * 2.15 - .05, d, .3), (i * 2.15 + .05, d + .07, 3.6))
        p.box(DGREEN, (-3.5, d, 3.6), (3.5, d + 2.5, 4.0))
        for s in (-1, 1):
            p.zc(GREY, .1, 0, 3.6, s * 3.3, d + 2.3, 6)
    with on(p, "-y"):
        roller(p, -8, D / 2, 4, 4.2, GREY)
        door(p, 0, D / 2, DGREEN, fan=False)


# ------------------------------------------------------------------- civic

def church(p):
    W, L, H, rise = 8.0, 16.0, 6.0, 4.5
    with at(p, 0, -3):
        p.box(STONE, (-W / 2, -L / 2, 0), (W / 2, L / 2, H))
        gable(p, W, L, H, rise, SLATE, STONE, "y", .3, .2)
        for f_ in ("+x", "-x"):
            with on(p, f_):
                for x in (-5.5, -2, 1.5, 5):
                    window(p, x, 1.8, .9, 3.0, W / 2, frame=STONE_G, sill=False)
                    p.box(STONE_G, (x + 1.55, W / 2, 0), (x + 1.95, W / 2 + .6, 4.5))
        with on(p, "-y"):
            window(p, 0, 2.5, 2.0, 4.5, L / 2, frame=STONE_G, sill=False)
        # chancel
        p.box(STONE, (-3, -L / 2 - 5, 0), (3, -L / 2, 4.5))
        gable(p, 6, 5, 4.5, 3.2, SLATE, STONE, "y", .25, .2, c=(0, -L / 2 - 2.5))
    # west tower at the front
    ty, tw, th = 7.5, 5.0, 17.0
    p.box(STONE, (-tw / 2, ty - tw / 2, 0), (tw / 2, ty + tw / 2, th))
    p.box(FELT, (-tw / 2 + .3, ty - tw / 2 + .3, th), (tw / 2 - .3, ty + tw / 2 - .3, th + .05))
    for i in range(4):
        for j in range(4):
            if i in (0, 3) or j in (0, 3):
                x, y = -tw / 2 + .45 + i * 1.37, ty - tw / 2 + .45 + j * 1.37
                p.box(STONE, (x - .45, y - .45, th), (x + .45, y + .45, th + (1.3 if (i in (0, 3) and j in (0, 3)) else .9 if (i + j) % 2 else .45)))
    with at(p, 0, ty):
        for f_ in ("+y", "-x", "+x"):
            with on(p, f_):
                window(p, 0, 12.5, 1.0, 2.6, tw / 2, frame=STONE_G, sill=False)
                p.zc(mat("#20304a", .5), .8, 0, .06, 0, 0, 12) if False else None
        with on(p, "+y"):
            door(p, 0, tw / 2, mat("#4a3020", .7), 1.6, 2.6, False, .15, STONE_G)
            p.prism(STONE_G, [(-1.0, 2.85), (1.0, 2.85), (0, 3.9)], tw / 2, tw / 2 + .06, "y")
            p.cyl(WHITE, .75, .06, (0, tw / 2 + .03, 9.5), "y", 12)
            p.cyl(GOLD, .07, .1, (0, tw / 2 + .04, 9.5), "y", 6)
            p.box(TRIM, (-.03, tw / 2 + .06, 9.5), (.03, tw / 2 + .08, 10.05))
            p.box(TRIM, (0, tw / 2 + .06, 9.47), (.4, tw / 2 + .08, 9.53))
    p.zc(DGREY, .04, th, th + 3.5, 0, ty, 5)
    p.box(WHITE, (0, ty - .01, th + 2.6), (1.2, ty + .01, th + 3.4))
    p.box(RED, (0, ty - .015, th + 2.92), (1.2, ty + .015, th + 3.08))
    p.box(RED, (.52, ty - .015, th + 2.6), (.68, ty + .015, th + 3.4))


def village_hall(p):
    W, L, H = 10.0, 16.0, 3.6
    p.box(CREAM, (-W / 2, -L / 2, 0), (W / 2, L / 2, H))
    p.box(BRICK, (-W / 2 - .02, -L / 2 - .02, 0), (W / 2 + .02, L / 2 + .02, .8))
    gable(p, W, L, H, 3.2, TILE, CREAM, "y")
    for f_ in ("+x", "-x"):
        with on(p, f_):
            for x in (-5.5, -2, 1.5, 5):
                window(p, x, 1.2, 1.6, 1.8, W / 2)
    with on(p, "+y"):
        d = L / 2
        p.box(BRICK, (-2, d, 0), (2, d + 1.6, 2.7))
        p.prism(TILE, [(-2.4, 2.7), (2.4, 2.7), (0, 4.0)], d, d + 1.8, "y")
        door(p, 0, d + 1.6, DGREEN, 1.6, 2.1, False)
        for x in (-3.5, 3.5):
            window(p, x, 1.2, 1.3, 1.6, d)
        sign_band(p, "VILLAGE HALL", d, 4.9, 5.0, DGREEN, WHITE, .42, .7)


def primary_school(p):
    W, D, H = 26.0, 9.0, 3.8
    p.box(BRICK, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    gable(p, W, D, H, 2.8, SLATE, BRICK, "x")
    for f_ in ("+y", "-y"):
        with on(p, f_):
            for x in (-10.5, -7, 7, 10.5) + ((-3.5, 0, 3.5) if f_ == "-y" else ()):
                window(p, x, 1.0, 2.4, 2.2, D / 2)
    with on(p, "+y"):
        d = D / 2
        p.box(BRICK, (-3.2, d, 0), (3.2, d + 2, 5.2))
        p.prism(BRICK, [(-3.2, 5.2), (3.2, 5.2), (0, 7.6)], d - 1, d + 2, "y")
        p.prism(SLATE, [(-3.6, 5.0), (0, 7.6), (0, 7.75), (-3.6, 5.15)], d - 1, d + 2.2, "y")
        p.prism(SLATE, [(3.6, 5.0), (3.6, 5.15), (0, 7.75), (0, 7.6)], d - 1, d + 2.2, "y")
        door(p, 0, d + 2, BLUE, 1.8, 2.1)
        for x in (-2.2, 2.2):
            window(p, x, 1.0, 1.0, 1.8, d + 2)
        sign_band(p, "PRIMARY SCHOOL", d + 2, 3.9, 5.6, BLUE, WHITE, .4, .7)
        window(p, 0, 5.0, 1.0, 1.0, d + 2, sill=False)
    # bell cote
    p.box(WHITE, (-.5, -.5, 6.4), (.5, .5, 7.6))
    p.zc(SLATE, .9, 7.6, 8.6, 0, 0, 4, .02)
    gutters(p, W, D, H)


def fire_station(p):
    W, D, H = 18.0, 13.0, 7.0
    p.box(BRICK, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    flat_roof(p, W, D, H, BRICK)
    with on(p, "+y"):
        d = D / 2
        for x in (-6, -1.5, 3):
            roller(p, x, d, 3.8, 4.3, RED)
            p.box(GLASS, (x - 1.6, d + .06, 2.6), (x + 1.6, d + .075, 3.3))
        door(p, 7.2, d, RED, fan=False)
        sign_band(p, "FIRE STATION", d, 5.5, 8.0, WHITE, RED, .6, .9)
        for x in (-7.5, -4.5, 4.5, 7.5):
            window(p, x, 5.0, 1.0, 1.2, d, False)
    with on(p, "-y"):
        for x in (-6, -2, 2, 6):
            window(p, x, 4.6, 1.4, 1.3, D / 2, False)
    # drill tower
    with at(p, W / 2 + 2, -D / 2 + 2):
        p.box(BRICK, (-1.8, -1.8, 0), (1.8, 1.8, 13))
        p.box(CONC, (-1.9, -1.9, 13), (1.9, 1.9, 13.2))
        with on(p, "+y"):
            for z in (2.5, 5.5, 8.5, 11):
                p.box(TRIM, (-.7, 1.8, z), (.7, 1.83, z + 1.6))
                p.box(RED, (-.9, 1.8, z - .1), (.9, 2.0, z))


def police_station(p):
    W, D, H = 14.0, 10.0, 6.4
    p.box(BRICK_D, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    p.box(STONE, (-W / 2 - .03, -D / 2 - .03, 0), (W / 2 + .03, D / 2 + .03, .7))
    flat_roof(p, W, D, H, BRICK_D, STONE)
    with on(p, "+y"):
        d = D / 2
        p.box(STONE, (-1.6, d, 0), (1.6, d + .4, 3.4))
        door(p, 0, d + .4, NAVY, 1.5, 2.2, True, .3)
        p.box(NAVY, (-1.5, d + .4, 2.95), (1.5, d + .43, 3.35))
        p.text(WHITE, "POLICE", .28, (0, d + .435, 3.14), "+y")
        for s in (-1, 1):
            p.box(TRIM, (s * 2.0 - .03, d, 2.7), (s * 2.0 + .03, d + .5, 2.76))
            p.box(LAMP_B, (s * 2.0 - .14, d + .36, 2.3), (s * 2.0 + .14, d + .64, 2.7))
        for x in (-5.2, -3, 3, 5.2):
            window(p, x, 1.2, 1.2, 1.5, d + .03 if False else d)
        for x in (-5.2, -3, 0, 3, 5.2):
            window(p, x, 4.2, 1.2, 1.5, d)
    with on(p, "-y"):
        for x in (-4, 0, 4):
            window(p, x, 4.2, 1.2, 1.3, D / 2, False)
        roller(p, 3.5, D / 2, 3, 2.6, NAVY)
    p.zc(DGREY, .05, H, H + 5, -W / 2 + 1, 0, 5)


def railway_station(p):
    W, D, H = 20.0, 7.0, 3.8
    CR, MR = mat("#efe6c8", .6), MAROON
    p.box(BRICK_Y, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    gable(p, W, D, H, 2.4, SLATE, BRICK_Y, "x")
    with on(p, "+y"):
        d = D / 2
        door(p, 0, d, MR, 1.6, 2.1)
        for x in (-7.5, -4.5, 4.5, 7.5):
            window(p, x, 1.0, 1.2, 1.8, d, frame=CR)
        sign_band(p, "WESTBURY ROAD", d, 3.2, 4.6, NAVY, WHITE, .32, .5)
    with on(p, "-y"):
        d = D / 2
        for x in (-6, 6):
            door(p, x, d, MR, 1.2, 2.1)
        for x in (-8.5, -3, 0, 3, 8.5):
            window(p, x, 1.0, 1.1, 1.7, d, frame=CR)
        # platform canopy with valance
        p.box(CR, (-W / 2, d, 3.3), (W / 2, d + 3.2, 3.42))
        p.box(MR, (-W / 2, d + 3.14, 2.95), (W / 2, d + 3.2, 3.3))
        for x in (-8, -4, 0, 4, 8):
            p.zc(MR, .08, 0, 3.3, x, d + 2.9, 6)
    for x in (-6, 6):
        chimney(p, x, 0, H + 1.7, H + 3.5, BRICK_Y)


def petrol_station(p):
    GR = mat("#2f8f4a", .4)
    p.box(WHITE, (-8, 0, 4.6), (8, 9, 5.3))
    p.box(GR, (-8.03, -.03, 4.75), (8.03, 9.03, 5.0))
    p.text(WHITE, "OAKWAY FUEL", .2, (0, 9.04, 4.87), "+y")
    for x in (-5, 5):
        for y in (2, 7):
            p.box(WHITE, (x - .2, y - .2, 0), (x + .2, y + .2, 4.6))
        p.box(CONC, (x - .7, 1.2, 0), (x + .7, 7.8, .15))
        for y in (3.4, 5.6):
            p.box(GR, (x - .3, y - .45, .15), (x + .3, y + .45, 1.7))
            p.box(WHITE, (x - .31, y - .35, 1.0), (x + .31, y + .35, 1.5))
            p.box(TRIM, (x - .32, y - .25, 1.1), (x + .32, y + .25, 1.4))
    # kiosk
    p.box(CLAD_L, (-6, -7, 0), (6, -1.5, 3.2))
    p.box(FELT, (-6.2, -7.2, 3.2), (6.2, -1.3, 3.35))
    p.box(GR, (-6.05, -1.5, 2.5), (6.05, -1.42, 3.2))
    p.box(GLASS, (-5.5, -1.5, .5), (3, -1.46, 2.4))
    p.box(GLASS, (3.6, -1.5, .05), (5, -1.45, 2.2))
    p.text(WHITE, "SHOP", .4, (0, -1.41, 2.85), "+y")
    # price totem
    p.box(GR, (9.5, 8, 0), (10.9, 8.3, 5))
    for z in (2.2, 3.1, 4.0):
        p.box(WHITE, (9.65, 8.3, z), (10.75, 8.32, z + .6))
        p.box(WHITE, (9.65, 7.98, z), (10.75, 8.0, z + .6))


# -------------------------------------------------------------- industrial

def warehouse(p):
    W, L, H = 18.0, 26.0, 7.0
    p.box(CLAD, (-W / 2, -L / 2, 0), (W / 2, L / 2, H))
    p.box(BRICK, (-W / 2 - .03, -L / 2 - .03, 0), (W / 2 + .03, L / 2 + .03, 2.0))
    gable(p, W, L, H, 1.6, CLAD_L, CLAD, "y", .2, .2)
    with on(p, "+y"):
        d = L / 2 + .03
        roller(p, -4, d, 4.5, 5.0, CLAD_L)
        roller(p, 3, d, 4.5, 5.0, CLAD_L)
        door(p, 7.4, d, BLUE, fan=False)
        p.text(WHITE, "UNIT 4", .7, (0, d, 6.3), "+y")
    for f_ in ("+x", "-x"):
        with on(p, f_):
            p.box(GLASS, (-11, W / 2, 5.2), (11, W / 2 + .03, 6.0))


def mill(p):
    W, D, fh, n = 32.0, 12.0, 4.0, 4
    H = n * fh
    p.box(BRICK, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    flat_roof(p, W, D, H, BRICK, STONE, .7)
    for f_ in ("+y", "-y"):
        with on(p, f_):
            for f in range(n):
                p.box(STONE, (-W / 2, D / 2, f * fh + 1.1), (W / 2, D / 2 + .06, f * fh + 1.2))
                for i in range(9):
                    x = -14 + i * 3.5
                    if f == 0 and i == 4 and f_ == "+y":
                        continue
                    p.box(GLASS, (x - .9, D / 2, f * fh + 1.2), (x + .9, D / 2 + .03, f * fh + 3.3))
                    p.box(WHITE, (x - .9, D / 2, f * fh + 2.2), (x + .9, D / 2 + .045, f * fh + 2.26))
    with on(p, "+y"):
        door(p, 0, D / 2, DGREEN, 2.0, 2.6, True, .15, STONE)
    # stair tower and chimney
    p.box(BRICK, (W / 2 - 5, D / 2, 0), (W / 2, D / 2 + 4, H + 4))
    p.zc(SLATE, 3.6, H + 4, H + 6.5, W / 2 - 2.5, D / 2 + 2, 4, .05)
    p.text(CREAM, "ALBION MILL", .9, (W / 2 - 2.5, D / 2 + 4.01, H + 2), "+y")
    cx, cy = -W / 2 - 4, -2
    p.box(BRICK, (cx - 2, cy - 2, 0), (cx + 2, cy + 2, 4))
    p.zc(BRICK, 1.7, 4, 36, cx, cy, 10, 1.0)
    p.zc(BRICK_D, 1.15, 36, 36.8, cx, cy, 10)


def garage_block(p):
    n, w, D, H = 5, 2.8, 5.4, 2.4
    T = n * w
    p.box(BRICK_D, (-T / 2, -D / 2, 0), (T / 2, D / 2, H))
    p.prism(FELT, [(-D / 2 - .1, H), (D / 2 + .25, H + .25), (D / 2 + .25, H + .37), (-D / 2 - .1, H + .12)], -T / 2 - .1, T / 2 + .1, "x")
    p.box(BRICK_D, (-T / 2, D / 2 - .2, H), (T / 2, D / 2, H + .24))
    cols = [mat("#6a7f8f", .5), WHITE, DGREEN, mat("#6a7f8f", .5), MAROON]
    with on(p, "+y"):
        for i in range(n):
            x = -T / 2 + (i + .5) * w
            p.box(cols[i], (x - 1.15, D / 2, 0), (x + 1.15, D / 2 + .04, 2.05))
            p.box(TRIM, (x - .08, D / 2 + .04, .9), (x + .08, D / 2 + .06, .96))
            for k in (.5, 1.5):
                p.box(DGREY, (x - 1.15, D / 2 + .04, k), (x + 1.15, D / 2 + .05, k + .02))


def shed(p):
    W, D, H = 2.4, 1.8, 1.8
    SH = mat("#8a6238", .85)
    p.box(SH, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    gable(p, W, D, H, .5, FELT, SH, "x", .12, .12, t=.05)
    with on(p, "+y"):
        p.box(WOOD, (-1.0, D / 2, .05), (-.2, D / 2 + .03, 1.75))
        p.box(TRIM, (-.32, D / 2 + .03, .9), (-.26, D / 2 + .06, 1.0))
        p.box(WHITE, (.2, D / 2, .9), (1.0, D / 2 + .02, 1.5))
        p.box(GLASS, (.26, D / 2, .96), (.94, D / 2 + .035, 1.44))
        for i in range(1, 6):
            p.box(WOOD, (-W / 2, D / 2 - .005, i * .3), (W / 2, D / 2 + .008, i * .3 + .02))


def greenhouse(p):
    W, L, H = 2.5, 3.6, 1.6
    AL = mat("#dfe3e4", .4, .6)
    p.box(BRICK, (-W / 2, -L / 2, 0), (W / 2, L / 2, .35))
    p.box(GLASS_L, (-W / 2 + .03, -L / 2 + .03, .35), (W / 2 - .03, L / 2 - .03, H))
    p.prism(GLASS_L, [(-W / 2 + .03, H), (W / 2 - .03, H), (0, H + .8)], -L / 2 + .03, L / 2 - .03, "y")
    for i in range(5):
        y = -L / 2 + i * L / 4
        for s in (-1, 1):
            p.box(AL, (s * W / 2 - .03, y - .03, .35), (s * W / 2 + .03, y + .03, H))
            p.prism(AL, [(s * W / 2, H), (0, H + .83), (0, H + .88), (s * (W / 2 + .05), H)], y - .03, y + .03, "y")
    for s in (-1, 1):
        p.box(AL, (s * W / 2 - .03, -L / 2, H - .03), (s * W / 2 + .03, L / 2, H + .03))
        p.box(AL, (-W / 2, s * L / 2 - .03, H - .03), (W / 2, s * L / 2 + .03, H + .03))
    p.box(AL, (-.03, -L / 2, H + .8), (.03, L / 2, H + .88))
    p.box(AL, (-.4, L / 2, .35), (-.36, L / 2 + .03, H))
    p.box(AL, (.36, L / 2, .35), (.4, L / 2 + .03, H))


def bus_depot(p):
    W, D, H = 32.0, 22.0, 7.5
    p.box(BRICK, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    for k in range(2):
        gable(p, W / 2, D, H, 2.2, CLAD_L, BRICK, "y", .15, .2, c=(-W / 4 + k * W / 2, 0))
    with on(p, "+y"):
        d = D / 2
        for x in (-12, -6.5, 6.5, 12):
            p.box(BLACK, (x - 2.2, d, 0), (x + 2.2, d + .03, 5.0))
            p.box(CONC, (x - 2.4, d, 5.0), (x + 2.4, d + .1, 5.3))
        roller(p, 0, d, 4.4, 5.0, RED)
        sign_band(p, "CITY BUSES DEPOT", d, 6.4, 12.0, RED, WHITE, .7, 1.1)
    with on(p, "-y"):
        for x in range(-12, 13, 6):
            window(p, x, 3.5, 2.4, 1.6, D / 2, False, False)


def barn(p):
    W, D, H = 15.0, 9.0, 5.0
    p.box(TIMBER_B, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    p.box(BRICK, (-W / 2 - .03, -D / 2 - .03, 0), (W / 2 + .03, D / 2 + .03, 1.0))
    gable(p, W, D, H, 3.6, RUST, TIMBER_B, "x", .4, .3)
    with on(p, "+y"):
        d = D / 2 + .03
        p.box(WOOD, (-2.2, d, 0), (2.2, d + .05, 4.4))
        p.box(TIMBER_B, (-.04, d + .05, 0), (.04, d + .06, 4.4))
        for s in (-1, 1):
            for z in (.6, 3.8):
                p.box(TRIM, (s * 2.2 - (.9 if s > 0 else 0), d + .05, z), (s * 2.2 + (.9 if s < 0 else 0), d + .065, z + .08))
        p.box(TIMBER_B, (4.5, d, 1.0), (5.5, d + .04, 3.0)) if False else None
        p.box(WOOD, (4.6, d, 0), (5.6, d + .04, 2.1))
    with on(p, "+x"):
        p.box(BLACK, (-.6, W / 2, 5.6), (.6, W / 2 + .03, 6.8))


def lighthouse(p):
    hs = [0, 5, 10, 15, 20]
    rs = [3.4, 3.05, 2.7, 2.35, 2.0]
    for i in range(4):
        p.zc(WHITE if i % 2 == 0 else RED, rs[i], hs[i], hs[i + 1], 0, 0, 14, rs[i + 1])
    p.zc(DGREY, 2.7, 20, 20.25, 0, 0, 14)
    for k in range(14):
        a = k * math.tau / 14
        p.zc(TRIM, .03, 20.25, 21.3, 2.6 * math.cos(a), 2.6 * math.sin(a), 4)
    p.cyl(TRIM, 2.63, .05, (0, 0, 21.3), "z", 14, smooth=False)
    p.zc(WHITE, 1.7, 20.25, 21.0, 0, 0, 12)
    p.zc(GLASS_L, 1.5, 21.0, 23.2, 0, 0, 12)
    p.zc(HEAD, .5, 21.4, 22.8, 0, 0, 8)
    p.zc(RED, 1.8, 23.2, 24.8, 0, 0, 12, .15)
    p.sphere(GOLD, .2, (0, 0, 24.9), u=6, v=4)
    p.box(WHITE, (-.9, 3.0, 0), (.9, 3.7, 2.6))
    with on(p, "+y"):
        door(p, 0, 3.7, RED, 1.0, 2.0, False)
        for z, r in ((7, 2.95), (12, 2.6), (17, 2.25)):
            p.box(GLASS, (-.3, r - .15, z), (.3, r + .06, z + .9))
    # keeper's cottage
    with at(p, 6.5, 0):
        p.box(WHITE, (-3.5, -3, 0), (3.5, 3, 2.8))
        gable(p, 7, 6, 2.8, 2.0, SLATE, WHITE, "x")
        with on(p, "+y"):
            door(p, 0, 3, RED)
            for x in (-2.2, 2.2):
                window(p, x, 1.0, 1.0, 1.2, 3)
        chimney(p, 2.8, 0, 4.2, 5.8, WHITE)


def beach_huts(p):
    cols = [SKY, YELLOW, PINK, TEAL, RED, mat("#9be0b0", .5)]
    for i, c in enumerate(cols):
        with at(p, (i - 2.5) * 2.5):
            W, D, H = 2.1, 2.8, 2.1
            for sx in (-.9, .9):
                for sy in (-1.2, 1.2):
                    p.box(WOOD, (sx - .06, sy - .06, 0), (sx + .06, sy + .06, .3))
            p.box(WOOD, (-W / 2, -D / 2, .3), (W / 2, D / 2 + .9, .38))
            p.box(c, (-W / 2, -D / 2, .38), (W / 2, D / 2, H + .38))
            gable(p, W, D, H + .38, .75, WHITE if i % 2 else FELT, c, "y", .12, .15, t=.06)
            with on(p, "+y"):
                d = D / 2
                p.box(WHITE, (-.75, d, .38), (.75, d + .03, 2.2))
                for s in (-1, 1):
                    p.box(c, (s * .36 - .32, d + .03, .44), (s * .36 + .32, d + .05, 2.14))
                    p.box(GLASS, (s * .36 - .2, d + .05, 1.5), (s * .36 + .2, d + .06, 1.95))
                p.box(WHITE, (-W / 2, d, .38), (-W / 2 + .08, d + .03, H + .38))
                p.box(WHITE, (W / 2 - .08, d, .38), (W / 2, d + .03, H + .38))
                p.box(WOOD, (-.6, d + .9, 0), (.6, d + 1.15, .19))


def castle_keep(p):
    S, T = 14.0, 2.2
    hs = {"+y": 13, "-y": 11, "+x": 12, "-x": 7}
    for f_, h in hs.items():
        with on(p, f_):
            if f_ == "-x":
                # collapsed wall, stepped
                for k, (a, b, hh) in enumerate(((-7, -3.5, 10), (-3.5, -1, 6.5), (-1, 2.5, 3.5), (2.5, 7, 8))):
                    p.box(STONE_G, (a, S / 2 - T, 0), (b, S / 2, hh))
                continue
            p.box(STONE_G, (-S / 2, S / 2 - T, 0), (S / 2, S / 2, h))
            for k in range(-3, 4):
                if k % 2 == 0 and not (f_ == "-y" and k > 0):
                    p.box(STONE_G, (k * 1.6 - .8, S / 2 - .7, h), (k * 1.6 + .8, S / 2, h + 1.1))
            for x in (-3.5, 3.5):
                for z in (4, 8.5):
                    if z + 1.6 < h:
                        p.box(BLACK, (x - .12, S / 2, z), (x + .12, S / 2 + .02, z + 1.6))
    for sx, sy, h in ((1, 1, 15.5), (-1, 1, 14), (1, -1, 13.5), (-1, -1, 9)):
        x, y = sx * (S / 2 - .6), sy * (S / 2 - .6)
        p.box(STONE_G, (x - 1.6, y - 1.6, 0), (x + 1.6, y + 1.6, h))
        if h > 10:
            for a in (-1, 1):
                for b in (-1, 1):
                    p.box(STONE_G, (x + a * 1.15 - .45, y + b * 1.15 - .45, h), (x + a * 1.15 + .45, y + b * 1.15 + .45, h + .9))
    with on(p, "+y"):
        p.box(BLACK, (-1.2, S / 2, 0), (1.2, S / 2 + .02, 3.0))
        p.prism(BLACK, [(-1.2, 3.0), (1.2, 3.0), (0, 4.0)], S / 2, S / 2 + .02, "y")
        p.box(STONE_G, (-2.2, S / 2, 0), (2.2, S / 2 + 3, .5))
    p.box(mat("#5d6b45", .95), (-S / 2 + T, -S / 2 + T, 0), (S / 2 - T, S / 2 - T, .3))
    for (x, y, s) in ((-9.5, 2, 1.0), (-9, -1.5, .7), (-10.5, -.3, .5)):
        p.box(STONE_G, (x - s, y - s, 0), (x + s, y + s, s * .9))


# -------------------------------------------------------------- boundaries

def brick_wall(p):
    p.box(BRICK, (-2, -.11, 0), (2, .11, 1.7))
    p.box(CONC, (-2, -.15, 1.7), (2, .15, 1.78))
    for x in (-2, 2):
        p.box(BRICK, (x - .17, -.17, 0), (x + .17, .17, 1.9))
        p.box(CONC, (x - .21, -.21, 1.9), (x + .21, .21, 1.98))


def fence_panel(p):
    FW = mat("#a06a3c", .85)
    for x in (-.96, .96):
        p.box(CONC, (x - .05, -.05, 0), (x + .05, .05, 1.95))
    p.box(CONC, (-.91, -.025, 0), (.91, .025, .15))
    for i in range(9):
        z = .15 + i * .19
        p.prism(FW, [(-.012 - .0, z), (.006, z), (.03, z + .2), (.012, z + .2)], -.91, .91, "x")
    for x in (-.5, 0, .5):
        p.box(WOOD, (x - .03, -.035, .15), (x + .03, .04, 1.86))
    p.box(WOOD, (-.91, -.03, 1.86), (.91, .04, 1.9))


def railings(p):
    p.box(STONE, (-1.5, -.15, 0), (1.5, .15, .35))
    for z in (.5, 1.35):
        p.box(TRIM, (-1.5, -.02, z), (1.5, .02, z + .04))
    for i in range(21):
        x = -1.4 + i * .14
        p.box(TRIM, (x - .011, -.011, .35), (x + .011, .011, 1.45))
        p.zc(TRIM, .03, 1.45, 1.58, x, 0, 4, .002)
    for x in (-1.5, 1.5):
        p.box(TRIM, (x - .04, -.04, .35), (x + .04, .04, 1.6))
        p.sphere(TRIM, .06, (x, 0, 1.65), u=6, v=4)


def farm_gate(p):
    L = 3.6
    for x in (-L / 2 - .1, L / 2 + .1):
        p.box(WOOD, (x - .1, -.1, 0), (x + .1, .1, 1.5))
    G = mat("#8f7a5c", .85)
    for z in (.25, .5, .75, 1.0, 1.25):
        p.box(G, (-L / 2, -.02, z - .04), (L / 2, .02, z + .04))
    for x in (-L / 2 + .04, 0, L / 2 - .04):
        p.box(G, (x - .04, -.03, .2), (x + .04, .03, 1.3))
    for s in (-1, 1):
        old = p.M.copy()
        ang = math.atan2(1.0, L / 2)
        p.M = old @ Matrix.Translation((s * L / 4, .03, .75)) @ Matrix.Rotation(-s * ang, 4, "Y")
        ln = math.hypot(L / 2, 1.0)
        p.box(G, (-ln / 2, -.015, -.035), (ln / 2, .015, .035))
        p.M = old


def garden_gate(p):
    for x in (-.55, .55):
        p.box(BRICK, (x - .17 * (1), -.17, 0), (x + .17, .17, 1.3))
        p.box(CONC, (x - .2, -.2, 1.3), (x + .2, .2, 1.37))
    for z in (.15, 1.0):
        p.box(TRIM, (-.38, -.015, z), (.38, .015, z + .04))
    for i in range(7):
        x = -.36 + i * .12
        p.box(TRIM, (x - .01, -.01, .1), (x + .01, .01, 1.1 + .1 * math.cos(x * 4)))


# ---------------------------------------------------------------- register

bld("terraced house red door", terraced(BRICK, RED), "Victorian red-brick mid-terrace, 5 m frontage")
bld("terraced house green door bay", terraced(BRICK, DGREEN, True), "Victorian terrace with a ground-floor bay")
bld("terraced house blue door", terraced(BRICK_D, BLUE), "dark-brick terrace")
bld("terraced house painted", terraced(CREAM, BLACK, True), "painted render terrace with bay")
bld("terraced house yellow brick", terraced(BRICK_Y, MAROON), "London stock brick terrace")
bld("terrace row", terrace_row, "four terraced houses, 20 m")
bld("semi detached pair", semi_pair, "1930s semi-detached pair with two-storey bays")
bld("detached house", detached, "detached house with porch and attached garage")
bld("bungalow", bungalow)
bld("stone cottage", stone_cottage)
bld("thatched cottage", thatched_cottage)
bld("georgian townhouse", georgian)
bld("farmhouse", farmhouse)
bld("tower block", tower_block, "10-storey council block")
bld("low rise flats", low_rise_flats, "three-storey flats with balconies")
bld("pub", pub, "generic pub with hanging sign")
bld("corner shop", corner_shop, "newsagent with a second frontage on +x")
bld("fish and chip shop", shop("THE CODFATHER", BLUE, CREAM))
bld("bakery", shop("CRUMBS BAKERY", mat("#b9722e", .5), BRICK, extra=awning(CREAM)))
bld("charity shop", shop("HELPING HANDS", mat("#7a2d8a", .5), BRICK_Y, roof="flat"))
bld("post office", shop("POST OFFICE", RED, BRICK_D, txt=YELLOW, W=7.0))
bld("bank", bank)
bld("high street shop row", shop_row, "five shops with two floors of flats above")
bld("supermarket", supermarket)
bld("parish church", church, "nave, chancel and west tower")
bld("village hall", village_hall)
bld("primary school", primary_school)
bld("fire station", fire_station, "three bays and a drill tower")
bld("police station", police_station)
bld("railway station", railway_station, "street side +y, platform canopy -y")
bld("petrol station", petrol_station, "canopy, pumps, kiosk and price totem")
bld("warehouse unit", warehouse)
bld("brick mill", mill, "four-storey mill with a 36 m chimney")
bld("garage block", garage_block)
bld("garden shed", shed)
bld("greenhouse", greenhouse)
bld("bus depot", bus_depot)
bld("barn", barn)
bld("lighthouse", lighthouse, "with keeper's cottage")
bld("beach hut row", beach_huts)
bld("castle keep ruin", castle_keep)
bld("brick garden wall", brick_wall, "4 m section with piers")
bld("wooden fence panel", fence_panel, "1.83 m panel with concrete posts")
bld("iron railings", railings, "3 m section on a stone plinth")
bld("farm gate", farm_gate)
bld("garden gate", garden_gate)

finish_pack("buildings")
