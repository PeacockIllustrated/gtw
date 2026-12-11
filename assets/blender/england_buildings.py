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
    p.prism(mat("#9a7f40", .95), [(-.7, 6.0), (0, 6.75), (.7, 6.0)], -4.9, 4.9, "x")
    for x in (-2.2, 2.2):
        p.box(CREAM, (x - .6, 1.2, 3.3), (x + .6, 2.6, 4.45))
        p.prism(THATCH, [(x - .85, 4.35), (x + .85, 4.35), (x, 4.95)], 1.0, 2.8, "y")
        window(p, x, 3.55, .8, .7, 2.6, sill=False)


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

# ---------------------------------------------------------------- landmarks and infrastructure
STEELG = mat("#3f7d5c", 0.5, 0.4)
WATER = mat("#3d6b6a", 0.15)
SOIL = mat("#4a3626", 0.95)
LEAF = mat("#3f7a34", 0.9)
SEAT = mat("#1f4fa8", 0.6)


def beam(p, m, a, b, t, t2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    old = p.M.copy()
    p.M = old @ Matrix.Translation((a + b) / 2) @ d.to_track_quat("X", "Z").to_matrix().to_4x4()
    t2 = t if t2 is None else t2
    p.box(m, (-d.length / 2, -t / 2, -t2 / 2), (d.length / 2, t / 2, t2 / 2))
    p.M = old


def hip(p, m, W, D, z0, rise, o=.3, c=(0, 0)):
    n0 = p._n()
    a, b, r = W / 2 + o, D / 2 + o, max(W / 2 - D / 2, 0)
    P = [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0), (-r, 0, z0 + rise), (r, 0, z0 + rise)]
    V = [p.bm.verts.new(p.M @ Vector((x + c[0], y + c[1], z))) for x, y, z in P]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)):
        p.bm.faces.new([V[i] for i in f])
    p._tag(n0, m)


def wins(p, xs, zs, w, h, d, face="+y", **k):
    with on(p, face):
        for x in xs:
            for z in zs:
                window(p, x, z, w, h, d, **k)


def bands(p, W, D, z0, fh, n, m=GLASS, h=1.3, inset=.6):
    for i in range(n):
        z = z0 + i * fh
        p.box(m, (-W / 2 + inset, -D / 2 - .03, z), (W / 2 - inset, D / 2 + .03, z + h))
        p.box(m, (-W / 2 - .03, -D / 2 + inset, z), (W / 2 + .03, D / 2 - inset, z + h))


def cren(p, m, x0, x1, y0, y1, z, n, h=.8, axis="x"):
    for i in range(n):
        a = x0 + (x1 - x0) * (i * 2) / (2 * n - 1)
        b = x0 + (x1 - x0) * (i * 2 + 1) / (2 * n - 1)
        if axis == "x":
            p.box(m, (a, y0, z), (b, y1, z + h))
        else:
            p.box(m, (y0, a, z), (y1, b, z + h))


def fr(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def arch_bridge(p):
    p.box(CONC, (-36, -5, 7), (36, 5, 8))
    p.box(TRIM, (-36, -4, 8), (36, 4, 8.05))
    az = lambda x: 3 + 24 * (1 - (x / 31) ** 2)
    xs = fr(-31, 31, 15)
    for y in (-5.6, 5.6):
        for a, b in zip(xs, xs[1:]):
            beam(p, STEELG, (a, y, az(a)), (b, y, az(b)), .9, 1.2)
        for x in xs[2:-2]:
            p.box(STEELG, (x - .08, y - .08, 8), (x + .08, y + .08, az(x)))
        p.box(STEELG, (-36, y - .1, 8), (36, y + .1, 9.1))
    for x in xs[4:-4]:
        p.box(STEELG, (x - .2, -5.6, az(x) - .2), (x + .2, 5.6, az(x) + .2))
    for s in (-1, 1):
        p.box(STONE_G, (s * 31, -7, 0), (s * 37, 7, 7))
        for y in (-6, 6):
            p.box(STONE_G, (s * 32, y - 1.2, 7), (s * 35, y + 1.2, 13))
            hip(p, SLATE, 3, 2.4, 13, 1.2, .2, (s * 33.5, y))


def viaduct(p):
    for i in range(3):
        x0 = -15 + i * 10
        pts = [(x0, 17), (x0 + 10, 17), (x0 + 10, 11)] + [(x0 + 5 + 4 * math.cos(t), 11 + 4 * math.sin(t)) for t in fr(0, math.pi, 9)] + [(x0, 11)]
        p.prism(BRICK_D, pts, -2.4, 2.4, "y")
    for x in (-15, -5, 5, 15):
        p.box(BRICK_D, (x - 1, -2.6, 0), (x + 1, 2.6, 11))
        p.box(STONE, (x - 1.15, -2.75, 10.6), (x + 1.15, 2.75, 11))
    for y in (-2.5, 2.2):
        p.box(STONE, (-15, y, 17), (15, y + .3, 18.1))
    p.box(mat("#6b6259", .95), (-15, -2.2, 17), (15, 2.2, 17.15))


def flyover(p):
    p.box(CONC, (-20, -6, 7), (20, 6, 8.2))
    p.box(TRIM, (-20, -5.3, 8.2), (20, 5.3, 8.25))
    p.box(WHITE, (-20, -.08, 8.25), (20, .08, 8.27))
    for y in (-6, 5.6):
        p.box(CONC, (-20, y, 8.2), (20, y + .4, 9.2))
    p.box(GREY, (-20, -.3, 8.25), (20, .3, 8.9))
    for x in (-11, 11):
        p.box(CONC, (x - 1, -5, 6), (x + 1, 5, 7))
        for y in (-3, 3):
            p.zc(CONC, .8, 0, 6, x, y, 10)
    for x in (-15, 0, 15):
        p.zc(GREY, .1, 9.2, 17, x, -5.8, 6)
        p.box(GREY, (x - .1, -5.8, 16.9), (x + .1, -3.5, 17.05))


def underpass(p):
    p.box(CONC, (-6, -1.2, 0), (6, 0, 4))
    p.box(BLACK, (-2, -.05, 0), (2, .03, 2.7))
    p.box(BLUE, (-2, 0, 2.8), (2, .06, 3.3))
    p.text(WHITE, "SUBWAY", .32, (0, .07, 3.05))
    for s in (-1, 1):
        p.prism(CONC, [(0, 0), (6, 0), (0, 4)], s * 2.3, s * 2.7, "x")
        p.box(CONC, (s * 6 - .3 * (s > 0), 0, 0), (s * 6 + .3 * (s < 0), .3, 4))
    for x in fr(-5.9, 5.9, 13):
        p.box(GREY, (x - .03, -.2, 4), (x + .03, -.14, 5.1))
    p.box(GREY, (-6, -.22, 5.05), (6, -.12, 5.15))


def canal_lock(p):
    for s in (-1, 1):
        p.box(STONE_G, (s * 2.2, -14, -3), (s * 4.2, 14, 0.3))
        p.box(STONE, (s * 2.15, -14, .3), (s * 4.25, 14, .4))
        for y in (-11, 11):
            p.zc(BLACK, .15, .4, .9, s * 2.6, y * .5, 8)
            p.box(BLACK, (s * 2.25 - .06, y - .3, -1.3 if y > 0 else -.6), (s * 2.25 + .06, y + .3, .3))
    p.box(STONE_G, (-2.2, -14, -3.2), (2.2, 14, -3))
    p.box(WATER, (-2.2, -11, -3), (2.2, 11, -1.4))
    p.box(WATER, (-2.2, 11, -3), (2.2, 14, -.2))
    p.box(WATER, (-2.2, -14, -3), (2.2, -11, -2.4))
    for y, z in ((11, -3), (-11, -3)):
        for s in (-1, 1):
            beam(p, BLACK, (s * 2.2, y, -1.2), (0, y + .9, -1.2), .25, 3.2)
            beam(p, BLACK, (0, y + .9, .75), (s * 6.5, y - .9, .75), .3, .3)
            beam(p, WHITE, (s * 5.2, y - .5, .76), (s * 6.5, y - .9, .76), .31, .31)


def quay_wall(p):
    p.box(STONE_G, (-10, -3, -4), (10, 0, 0))
    p.box(CONC, (-10, -3, 0), (10, .1, .25))
    for x in fr(-8, 8, 5):
        p.zc(BLACK, .22, .25, .75, x, -.6, 8, .18)
        p.zc(BLACK, .3, .75, .85, x, -.6, 8)
        p.cyl(TYRE, .45, .25, (x + 2, .14, -1.2), "y", 10)
    p.box(RUST, (-5.3, 0, -4), (-5.25, .1, .25))
    p.box(RUST, (-4.75, 0, -4), (-4.7, .1, .25))
    for z in fr(-3.7, 0, 10):
        p.box(RUST, (-5.3, .03, z), (-4.7, .07, z + .04))
    p.box(YELLOW, (-10, -.25, .25), (10, -.1, .26))


def pier(p):
    p.box(WOOD, (-4.5, -15, 5), (4.5, 15, 5.3))
    for y in fr(-13.5, 13.5, 6):
        for x in (-3.8, 3.8):
            p.zc(DGREY, .18, -1, 5, x, y, 6)
        beam(p, DGREY, (-3.8, y, 1), (3.8, y, 4.6), .1)
        beam(p, DGREY, (3.8, y, 1), (-3.8, y, 4.6), .1)
    for s in (-1, 1):
        p.box(WHITE, (s * 4.4 - .04, -15, 6.3), (s * 4.4 + .04, 15, 6.38))
        for y in fr(-15, 15, 16):
            p.box(WHITE, (s * 4.4 - .04, y - .04, 5.3), (s * 4.4 + .04, y + .04, 6.3))
    p.box(WHITE, (-3, -12, 5.3), (3, -3, 8.6))
    p.box(GLASS, (-3.04, -11, 6.2), (3.04, -4, 7.8))
    p.box(GLASS, (-2.2, -3.04, 6.2), (2.2, -2.96, 7.8))
    hip(p, TEAL, 6, 9, 8.6, 1.8, .5, (0, -7.5))
    p.zc(WHITE, 1.1, 10.2, 11.2, 0, -7.5, 8)
    p.sphere(TEAL, 1.2, (0, -7.5, 11.2), (1, 1, .9), 10, 6)
    p.zc(GOLD, .04, 12, 13.5, 0, -7.5, 4)
    for y in (2, 9):
        p.zc(BLACK, .06, 5.3, 9, 4.1, y, 6)
        p.sphere(HEAD, .2, (4.1, y, 9.1), u=6, v=4)


def stadium_stand(p):
    pts = [(-9, 0), (5, 0), (5, 1.2)] + [q for i in range(8) for q in ((5 - i * 1.6, 1.2 + i * 1.3), (5 - (i + 1) * 1.6, 1.2 + i * 1.3))] + [(-9, 10.3)]
    p.prism(SEAT, pts, -30, 30, "x")
    p.box(BRICK, (-30.3, -9.6, 0), (30.3, -8.9, 15))
    for s in (-1, 1):
        p.prism(CLAD_L, [(-9, 0), (5, 0), (5, 1.2), (-9, 15)], s * 30, s * 30.4, "x")
    p.prism(CLAD, [(-9.8, 15.5), (7, 17.8), (7, 18.1), (-9.8, 16.2)], -31, 31, "x")
    for x in fr(-30, 30, 9):
        beam(p, WHITE, (x, -9, 16.5), (x, 7, 18.6), .25, .6)
    p.box(WHITE, (-30, 4.9, 1.2), (30, 5.05, 2.1))
    for x in (-12, 0, 12):
        p.box(BLACK, (x - 1.3, -4.5, 5.6), (x + 1.3, -4.3, 7.8))
    p.text(WHITE, "ROVERS", 2.4, (0, -1.1, 6.9), "+y", .02)


def cricket_pavilion(p):
    p.box(WHITE, (-8, -3.5, 0.6), (8, 3.5, 4.2))
    p.box(BRICK, (-8.1, -3.6, 0), (8.1, 5.6, .6))
    gable(p, 16, 9, 4.2, 2.6, TILE, WHITE, c=(0, 1))
    for x in fr(-7.7, 7.7, 8):
        p.box(WHITE, (x - .07, 5.3, .6), (x + .07, 5.44, 4.2))
    p.box(WHITE, (-7.8, 5.3, 1.5), (7.8, 5.4, 1.56))
    wins(p, (-5.5, -2.5, 2.5, 5.5), (1.6,), 1.6, 1.6, 3.5)
    with on(p, "+y"):
        door(p, 0, 3.5, DGREEN, 1.4, z=.6)
    p.prism(WHITE, [(-1.6, 6.2), (1.6, 6.2), (0, 8.3)], 4.6, 5.9, "y")
    p.cyl(CREAM, .6, .1, (0, 5.92, 7), "y", 12)
    p.box(BLACK, (-.03, 5.97, 7), (.03, 6.0, 7.45))
    p.box(BLACK, (0, 5.97, 6.97), (.3, 6.0, 7.03))
    p.box(BLACK, (9, -1, 0), (13, -.8, 3))
    p.box(WHITE, (9.3, -.8, 1.6), (12.7, -.76, 2.7))
    p.box(CONC, (-1.5, 5.6, 0), (1.5, 6.4, .3))


def windmill(p):
    p.zc(WHITE, 4, 0, 11, segs=12, r2=2.6)
    p.zc(BRICK_D, 4.1, 0, 1, segs=12, r2=3.95)
    p.sphere(BLACK, 2.9, (0, 0, 11), (1, 1, .75), 12, 6)
    with on(p, "+y"):
        door(p, 0, 3.85, DGREEN, fan=False, z=0)
    for z, r in ((4, 3.45), (7.5, 2.95)):
        p.box(GLASS, (-.4, r - .3, z), (.4, r + .05, z + 1))
    p.cyl(BLACK, .25, 1.6, (0, 3, 11.6), "y", 8)
    for k in range(4):
        a = k * math.pi / 2 + .5
        d = Vector((math.cos(a), 0, math.sin(a)))
        c = Vector((0, 3.7, 11.6))
        beam(p, WOOD, c, c + d * 9.5, .15)
        n = Vector((-d.z, 0, d.x))
        beam(p, CREAM, c + d * 2 + n * .9, c + d * 9.5 + n * .9, .05, 1.7)
    beam(p, WOOD, (0, -2.5, 11.5), (0, -6.5, 8), .15)
    p.cyl(WHITE, 1.2, .1, (0, -6.5, 8), "x", 8)


def wind_turbine(p):
    p.zc(WHITE, 2.1, 0, 80, segs=14, r2=1.2)
    p.box(WHITE, (-1.6, -4.5, 79.5), (1.6, 3, 82.7))
    p.sphere(WHITE, 1.7, (0, 3.6, 81.1), (1, 1.5, 1), 10, 6)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        d = Vector((math.cos(a), 0, math.sin(a)))
        c = Vector((0, 4, 81.1))
        beam(p, WHITE, c, c + d * 14, .5, 3)
        beam(p, WHITE, c + d * 14, c + d * 30, .35, 2.2)
        beam(p, WHITE, c + d * 30, c + d * 42, .2, 1.2)
    p.box(DGREY, (-.5, 2, 0), (.5, 2.15, 2.1))


def pylon(p):
    def w(z):
        return 4.5 - 3.6 * min(z / 30, 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(p, GREY, (sx * 4.5, sy * 4.5, 0), (sx * .9, sy * .9, 30), .22)
            p.box(GREY, (sx * .9 - .1, sy * .9 - .1, 30), (sx * .9 + .1, sy * .9 + .1, 46))
    zs = (0, 7, 13, 18.5, 23, 27, 30)
    for a, b in zip(zs, zs[1:]):
        for s in (-1, 1):
            beam(p, GREY, (-w(a), s * w(a), a), (w(b), s * w(b), b), .12)
            beam(p, GREY, (w(a), s * w(a), a), (-w(b), s * w(b), b), .12)
            beam(p, GREY, (s * w(a), -w(a), a), (s * w(b), w(b), b), .12)
            beam(p, GREY, (s * w(a), w(a), a), (s * w(b), -w(b), b), .12)
    for z, L in ((30, 8), (36, 11), (42, 7)):
        for s in (-1, 1):
            beam(p, GREY, (s * .9, 0, z + 2.2), (s * L, 0, z), .16)
            beam(p, GREY, (s * .9, 0, z - .2), (s * L, 0, z), .16)
            p.zc(GLASS_L, .12, z - 2.6, z, s * L, 0, 6)
    p.box(GREY, (-.9, -.9, 45.8), (.9, .9, 46))
    p.zc(GREY, .06, 46, 49, segs=4)


def cooling_tower(p):
    prof = [(0, 42), (20, 36), (45, 29), (70, 25.5), (85, 25), (100, 26.5), (110, 28)]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        p.zc(CONC, r0, z0, z1, segs=24, r2=r1)
    p.zc(DGREY, 27.6, 109.6, 110.05, segs=24)
    for k in range(24):
        a = k * math.pi / 12
        p.box(DGREY, (41.5 * math.cos(a) - 1.2, 41.5 * math.sin(a) - 1.2, 0), (41.5 * math.cos(a) + 1.2, 41.5 * math.sin(a) + 1.2, 7))


def gasholder(p):
    p.zc(mat("#5d7f76", .6, .3), 18, 0, 20, segs=24)
    p.zc(mat("#5d7f76", .6, .3), 18, 20, 23, segs=24, r2=2)
    for k in range(12):
        a = k * math.pi / 6
        b = a + math.pi / 6
        A = Vector((19.5 * math.cos(a), 19.5 * math.sin(a), 0))
        B = Vector((19.5 * math.cos(b), 19.5 * math.sin(b), 0))
        p.box(RUST, (A.x - .3, A.y - .3, 0), (A.x + .3, A.y + .3, 30))
        for z in (10, 20, 29.7):
            beam(p, RUST, A + Vector((0, 0, z)), B + Vector((0, 0, z)), .3)
        beam(p, RUST, A + Vector((0, 0, 20)), B + Vector((0, 0, 29.7)), .12)
        beam(p, RUST, B + Vector((0, 0, 20)), A + Vector((0, 0, 29.7)), .12)


def headframe(p):
    for y in (-2, 2):
        p.box(DGREY, (-1.6, y - .25, 0), (-1.1, y + .25, 25))
        p.box(DGREY, (1.1, y - .25, 0), (1.6, y + .25, 25))
        beam(p, DGREY, (1.4, y, 24), (16, y * 1.6, 0), .5)
        for a, b in ((0, 6), (6, 12), (12, 18), (18, 24)):
            beam(p, DGREY, (-1.35, y, a), (1.35, y, b), .15)
        beam(p, DGREY, (1.35, y, 12), (8.7, y * 1.3, 12), .2)
    p.box(DGREY, (-3, -3, 25), (3, 3, 25.4))
    for y in (-1.1, 1.1):
        p.cyl(RED, 2.6, .25, (0, y, 27.4), "y", 16)
        p.cyl(DGREY, .25, .5, (0, y, 27.4), "y", 6)
    for z in fr(6, 24, 4):
        p.box(DGREY, (-1.6, -2, z), (-1.3, 2, z + .3))
    p.box(BRICK, (17, -5, 0), (27, 5, 7))
    gable(p, 10, 10, 7, 2.5, SLATE, BRICK, c=(22, 0), axis="y")
    p.box(GLASS, (16.96, -3, 3), (17, 3, 5.5))
    p.box(BRICK_D, (-3.5, -3.5, 0), (3.5, 3.5, 1.2))


def shipyard_crane(p):
    Y = mat("#e8b81a", .5, .3)
    for x in (-30, 30):
        for y in (-5, 5):
            beam(p, Y, (x, y, 0), (x, y * .3, 62), 2.2)
        p.box(Y, (x - 1.2, -5.5, 0), (x + 1.2, 5.5, 1.6))
        p.box(Y, (x - 1, -4, 30), (x + 1, 4, 31.5))
    p.box(Y, (-38, -2.2, 62), (38, 2.2, 69))
    p.box(DGREY, (-6, -3.2, 60), (0, 3.2, 62))
    for x in (-4.5, -1.5):
        p.box(TRIM, (x - .05, -.05, 30), (x + .05, .05, 60))
    p.box(DGREY, (-5, -.6, 28), (-1, .6, 30))
    p.text(BLACK, "NORTHSHIP", 4, (0, 2.25, 65.5), "+y", .05)


def containers(p):
    cols = (RUST, BLUE, mat("#1f6f5a", .6), ORANGE, mat("#8f1d1d", .6), GREY, YELLOW)
    lay = ((0, 0, 0), (0, 1, 0), (0, 2, 0), (1, 0, 0), (1, 1, 0), (0, 0, 1), (0, 1, 1), (1, 0, 1), (0, 0, 2))
    for i, (r, c, l) in enumerate(lay):
        x, y, z = (r - .5) * 12.4, (c - 1) * 2.6, l * 2.6
        m = cols[i % 7]
        p.box(m, (x - 6.1, y - 1.22, z), (x + 6.1, y + 1.22, z + 2.59))
        for k in range(12):
            p.box(m, (x - 5.8 + k, 1.22 + y, z + .2), (x - 5.4 + k, y + 1.26, z + 2.4))
        p.box(DGREY, (x + 6.1, y - 1.1, z + .15), (x + 6.13, y + 1.1, z + 2.45))
        for s in (-.5, .5):
            p.box(CHROME, (x + 6.13, y + s - .02, z + .2), (x + 6.16, y + s + .02, z + 2.4))


def lifeboat_station(p):
    p.box(BRICK, (-6, -9, 0), (6, 9, 6))
    gable(p, 12, 18, 6, 3.5, SLATE, BRICK, axis="y")
    p.box(NAVY, (-3.5, 9, 0), (3.5, 9.06, 5))
    for x in fr(-3.5, 3.5, 6):
        p.box(WHITE, (x - .04, 9.06, 0), (x + .04, 9.08, 5))
    p.box(NAVY, (-4, 9, 5.2), (4, 9.08, 6))
    p.text(WHITE, "LIFEBOATS", .55, (0, 9.09, 5.6))
    p.prism(CONC, [(9, 0), (30, -3.2), (30, -3.6), (9, -.4)], -3, 3, "x")
    for x in (-.8, .8):
        p.prism(RUST, [(9, .1), (30, -3.1), (30, -3.2), (9, 0)], x - .06, x + .06, "x")
    wins(p, (-5, 0, 5), (2.5,), 1.2, 1.5, 6, "+x")
    wins(p, (-5, 0, 5), (2.5,), 1.2, 1.5, 6, "-x")
    p.zc(WHITE, .08, 9.5, 14, 0, -8.5, 6)
    p.box(ORANGE, (.08, -8.52, 12.6), (1.6, -8.48, 13.6))


def car_park(p):
    for i in range(5):
        z = i * 2.9
        p.box(CONC, (-18, -16, z + 2.6), (18, 16, z + 2.9))
        for a, b in (((-18.1, -16.1), (18.1, -15.9)), ((-18.1, 15.9), (18.1, 16.1)), ((-18.1, -16), (-17.9, 16)), ((17.9, -16), (18.1, 16))):
            p.box(CLAD_L, (a[0], a[1], z + 2.9), (b[0], b[1], z + 4.0))
    for x in fr(-17.6, 17.6, 6):
        for y in fr(-15.6, 15.6, 4):
            p.box(CONC, (x - .3, y - .3, 0), (x + .3, y + .3, 14.5))
    p.box(DGREY, (-17.5, -15.5, 0), (17.5, 15.5, .05))
    p.box(BRICK_Y, (13, 16, 0), (18.5, 20, 17.5))
    p.box(GLASS, (14.5, 20, 0), (17, 20.05, 16.5))
    p.box(BLUE, (9.5, 16.1, 4.5), (12.5, 16.25, 7.5))
    p.text(WHITE, "P", 2.4, (11, 16.27, 6))
    p.box(BLACK, (-4, 16.02, 0), (4, 16.12, 2.6))
    p.box(YELLOW, (-4, 16.1, 2.2), (4, 16.2, 2.6))


def shopping_centre(p):
    p.box(BRICK_Y, (-16, -8, 0), (16, 6, 11))
    flat_roof(p, 32, 14, 11, BRICK_Y)
    p.box(GLASS_L, (-6, 6, 0), (6, 9, 12.5))
    for x in fr(-6, 6, 7):
        p.box(WHITE, (x - .08, 9, 0), (x + .08, 9.06, 12.5))
    for z in (3.2, 6.4, 9.6, 12.4):
        p.box(WHITE, (-6, 9, z), (6, 9.07, z + .15))
    p.box(WHITE, (-7, 6, 12.5), (7, 10, 12.9))
    p.box(TEAL, (-6, 9.05, 3.4), (6, 9.3, 4.8))
    p.text(WHITE, "KINGSGATE CENTRE", .8, (0, 9.32, 4.1))
    p.box(BLACK, (-2.2, 9.02, 0), (2.2, 9.1, 2.8))
    for s in (-1, 1):
        p.box(GLASS, (s * 11 - 3.5, 6, .6), (s * 11 + 3.5, 6.05, 3.2))
        p.box(DGREY, (s * 11 - 3.5, 6, 3.3), (s * 11 + 3.5, 6.1, 4.1))


def cinema(p):
    p.box(CREAM, (-11, -14, 0), (11, 0, 12))
    flat_roof(p, 22, 14, 12, CREAM, c=(0, -7))
    p.box(CREAM, (-7, 0, 0), (7, 1.5, 14))
    p.box(CREAM, (-1.3, 1.5, 0), (1.3, 2.3, 18))
    p.box(RED, (-.25, 2.3, 8), (.25, 2.45, 17.5))
    p.box(BLACK, (-7.5, 1.5, 3.4), (7.5, 4, 4.3))
    p.box(HEAD, (-7.4, 4, 3.5), (7.4, 4.03, 4.2))
    p.text(RED, "REGENT", 1.5, (-4.2, 1.52, 11), "+y", .05)
    p.text(RED, "CINEMA", 1.5, (4.2, 1.52, 11), "+y", .05)
    for x in (-4.5, 4.5):
        p.box(GLASS, (x - 1.8, 1.5, 0), (x + 1.8, 1.55, 3))
        p.box(GLASS, (x - 1.5, 1.5, 5.5), (x + 1.5, 1.55, 9))
    for x in (-9.5, 9.5):
        p.box(MAROON, (x - 1, 0, 1), (x + 1, .05, 3.2))


def portico(p, x, d, w, z0, z1, n, m=STONE, out=3, ped=2.2):
    for cx in fr(x - w / 2 + .5, x + w / 2 - .5, n):
        p.zc(m, .42, z0, z1, cx, d + out - .6, 10, .36)
    p.box(m, (x - w / 2, d, z1), (x + w / 2, d + out, z1 + .8))
    p.prism(m, [(x - w / 2 - .2, z1 + .8), (x + w / 2 + .2, z1 + .8), (x, z1 + .8 + ped)], d, d + out + .1, "y")
    p.box(m, (x - w / 2 - .3, d, 0), (x + w / 2 + .3, d + out + 1, z0))


def theatre(p):
    p.box(BRICK, (-11, -16, 0), (11, 0, 13))
    flat_roof(p, 22, 16, 13, BRICK, STONE, c=(0, -8))
    p.box(BRICK_D, (-9, -15, 13), (9, -5, 19))
    portico(p, 0, 0, 12, .6, 8.5, 6, CREAM)
    for x in (-3.3, 0, 3.3):
        with on(p, "+y"):
            door(p, x, 0, MAROON, 1.6, 2.4, z=.6)
    wins(p, (-8.5, 8.5), (2, 6.5), 1.4, 2.4, 0)
    p.box(MAROON, (-5.5, 3.1, 7), (5.5, 3.2, 8.3))
    p.text(GOLD, "PLAYHOUSE", .9, (0, 3.22, 7.65))


def town_hall(p):
    p.box(STONE, (-14, -8, 0), (14, 8, 12))
    p.box(STONE_G, (-14.2, -8.2, 0), (14.2, 8.2, 1))
    hip(p, SLATE, 28, 16, 12.5, 4, .2)
    p.box(STONE, (-14.3, -8.3, 12), (14.3, 8.3, 12.5))
    portico(p, 0, 8, 10, 1, 9.5, 6)
    wins(p, (-11.5, -8.5, 8.5, 11.5), (2, 7), 1.5, 2.8, 8)
    wins(p, (-5.5, 0, 5.5), (2, 7), 1.5, 2.8, 8, "+x")
    wins(p, (-5.5, 0, 5.5), (2, 7), 1.5, 2.8, 8, "-x")
    with on(p, "+y"):
        door(p, 0, 8, BLACK, 2, 3, z=1)
    p.box(STONE, (-2.5, -2.5, 12), (2.5, 2.5, 27))
    p.box(STONE, (-2.8, -2.8, 27), (2.8, 2.8, 27.5))
    for f in ("+y", "-y", "+x", "-x"):
        with on(p, f):
            p.cyl(WHITE, 1.6, .1, (0, 2.52, 23.5), "y", 16)
            p.box(BLACK, (-.06, 2.58, 23.5), (.06, 2.62, 24.8))
            p.box(BLACK, (0, 2.58, 23.44), (.9, 2.62, 23.56))
            p.box(TRIM, (-.6, 2.5, 18), (.6, 2.55, 20.5))
    hip(p, mat("#5f8f7c", .6), 5, 5, 27.5, 5, .2)
    p.zc(GOLD, .06, 32, 35, segs=4)


def library(p):
    p.box(BRICK, (-10, -7, 0), (10, 7, 8))
    p.box(STONE, (-10.15, -7.15, 0), (10.15, 7.15, .8))
    p.box(STONE, (-10.15, -7.15, 7.6), (10.15, 7.15, 8.3))
    hip(p, SLATE, 20, 14, 8.3, 3.2, .3)
    p.box(STONE, (-2.6, 7, 0), (2.6, 7.6, 9.6))
    p.prism(STONE, [(-3, 9.6), (3, 9.6), (0, 11.4)], 7, 7.7, "y")
    with on(p, "+y"):
        door(p, 0, 7.6, DGREEN, 1.8, 2.6, z=.8)
    p.text(TRIM, "PUBLIC LIBRARY", .5, (0, 7.62, 5.2), "+y", .03)
    wins(p, (-7.6, -5, 5, 7.6), (1.8,), 1.4, 4.2, 7)
    wins(p, (-4, 0, 4), (1.8,), 1.4, 4.2, 10, "+x")
    wins(p, (-4, 0, 4), (1.8,), 1.4, 4.2, 10, "-x")


def hospital(p):
    p.box(CLAD_L, (-25, -8, 0), (25, 8, 22))
    bands(p, 50, 16, 1.2, 3.6, 6, h=1.7, inset=1)
    flat_roof(p, 50, 16, 22, CLAD_L)
    p.box(GREY, (-6, -4, 22.4), (6, 4, 25))
    p.box(BRICK_Y, (-25, 8, 0), (-5, 18, 7.5))
    flat_roof(p, 20, 10, 7.5, BRICK_Y, c=(-15, 13))
    p.box(GLASS, (-23, 18, 1.2), (-7, 18.05, 2.8))
    p.box(GLASS, (-23, 18, 4.6), (-7, 18.05, 6.2))
    p.box(WHITE, (2, 8, 3.6), (14, 15, 4))
    for x in (3, 13):
        p.zc(GREY, .2, 0, 3.6, x, 14, 8)
    p.box(GLASS, (5, 8, 0), (11, 8.05, 3))
    p.box(BLUE, (2, 15, 3.5), (14, 15.1, 4.5))
    p.text(WHITE, "ST AIDANS HOSPITAL", .6, (8, 15.12, 4))
    p.box(RED, (16, 8.02, 0), (22, 8.2, 3.4))
    p.text(WHITE, "A + E", .9, (19, 8.22, 2.4))


def university(p):
    p.box(BRICK, (-22, -7, 0), (22, 7, 12))
    gable(p, 44, 14, 12, 4, SLATE, BRICK)
    for s in (-1, 1):
        p.box(BRICK, (s * 22 - 5, -9, 0), (s * 22 + 5, 10, 12))
        gable(p, 10, 19, 12, 4.5, SLATE, BRICK, axis="y", c=(s * 22, .5))
        wins(p, (s * 22,), (2, 6.5), 3, 3, 10, frame=STONE)
    p.box(BRICK, (-4, 5, 0), (4, 10, 28))
    p.box(STONE, (-4.2, 4.8, 27), (4.2, 10.2, 28))
    cren(p, STONE, -4.2, 4.2, 9.8, 10.2, 28, 4)
    cren(p, STONE, -4.2, 4.2, 4.8, 5.2, 28, 4)
    hip(p, mat("#5f8f7c", .6), 6, 3, 28, 4, .2, (0, 7.5))
    p.box(STONE, (-2, 10, 0), (2, 10.3, 6))
    p.box(BLACK, (-1.2, 10.3, 0), (1.2, 10.35, 4.4))
    p.cyl(WHITE, 1.5, .1, (0, 10.02, 22), "y", 14)
    p.box(GLASS, (-1, 10, 9), (1, 10.05, 17))
    wins(p, fr(-15, -6.5, 4) + fr(6.5, 15, 4), (1.6, 5.2, 8.8), 1.3, 2.3, 7, frame=STONE)


def cathedral(p):
    p.box(STONE, (-7, -30, 0), (7, 30, 22))
    gable(p, 14, 60, 22, 8, mat("#7d8a86", .6), STONE, axis="y")
    for s in (-1, 1):
        p.box(STONE, (s * 12.5 - 5.5, -30, 0), (s * 12.5 + 5.5, 20, 10))
        p.prism(mat("#7d8a86", .6), [(s * 7, 13), (s * 18.2, 10), (s * 18.2, 10.3), (s * 7, 13.3)] [::s], -30, 20, "y")
        p.box(STONE, (s * 16 - 9, -12, 0), (s * 16 + 9, 0, 22))
        gable(p, 18, 12, 22, 8, mat("#7d8a86", .6), STONE, c=(s * 16, -6))
        p.box(GLASS, (s * 25, -8, 6), (s * 25.06, -4, 19))
        p.box(STONE, (s * 10.5 - 4.5, 21, 0), (s * 10.5 + 4.5, 30.5, 42))
        cren(p, STONE, s * 10.5 - 4.5, s * 10.5 + 4.5, 30.1, 30.5, 42, 4, 1.5)
        cren(p, STONE, s * 10.5 - 4.5, s * 10.5 + 4.5, 21, 21.4, 42, 4, 1.5)
        p.box(TRIM, (s * 10.5 - 1.2, 30.5, 30), (s * 10.5 + 1.2, 30.56, 38))
        for y in fr(-27, 17, 8):
            p.box(GLASS, (s * 18, y - 1, 2.5), (s * 18.06, y + 1, 8))
            p.box(GLASS, (s * 7, y - 1, 14), (s * 7.06, y + 1, 20))
            beam(p, STONE, (s * 18.6, y + 2.75, 0), (s * 18.6, y + 2.75, 12), .9, 1.2)
    p.box(STONE, (-8, -14, 22), (8, 2, 52))
    cren(p, STONE, -8, 8, 1.5, 2, 52, 6, 2)
    cren(p, STONE, -8, 8, -14, -13.5, 52, 6, 2)
    for f in ("+y", "-y", "+x", "-x"):
        with at(p, 0, -6), on(p, f):
            for x in (-3.5, 3.5):
                p.box(TRIM, (x - 1.3, 8, 36), (x + 1.3, 8.06, 47))
    p.box(GLASS, (-3.5, 30, 12), (3.5, 30.06, 24))
    p.box(BLACK, (-2.2, 30, 0), (2.2, 30.08, 6.5))
    p.prism(STONE, [(-3.2, 6.5), (3.2, 6.5), (0, 10)], 30, 30.5, "y")


def gatehouse(p):
    for s in (-1, 1):
        p.zc(STONE_G, 4, 0, 15, s * 6, 2, 12)
        p.zc(STONE_G, 4.4, 15, 15.6, s * 6, 2, 12)
        for k in range(6):
            a = k * math.pi / 3
            x, y = s * 6 + 4.1 * math.cos(a), 2 + 4.1 * math.sin(a)
            p.box(STONE_G, (x - .7, y - .7, 15.6), (x + .7, y + .7, 16.8))
        for z in (5, 10):
            p.box(BLACK, (s * 6 - .12, 5.9, z), (s * 6 + .12, 6.02, z + 1.6))
    p.box(STONE_G, (-6, -4, 0), (6, 3, 12.5))
    p.box(STONE_G, (-6, 2.6, 12.5), (6, 3.2, 13))
    cren(p, STONE_G, -3, 3, 2.7, 3.2, 13, 3, 1.1)
    cren(p, STONE_G, -6, 6, -4, -3.5, 12.5, 6, 1.1)
    pts = [(-2, 0), (2, 0), (2, 3.5)] + [(2 * math.cos(t), 3.5 + 2.2 * math.sin(t)) for t in fr(0, math.pi, 7)][1:-1] + [(-2, 3.5)]
    p.prism(BLACK, pts, 2.9, 3.05, "y")
    for x in fr(-1.7, 1.7, 6):
        p.box(WOOD, (x - .06, 3.05, 3.2), (x + .06, 3.12, 5.6))
    p.box(WOOD, (-1.9, 3.05, 3.3), (1.9, 3.13, 3.45))
    p.box(GLASS, (-.6, 3, 8), (.6, 3.05, 10))
    p.zc(WHITE, .08, 16.8, 21, 6, 2, 5)
    p.box(RED, (6.08, 1.98, 19.4), (8.4, 2.02, 20.9))


def stately_home(p):
    p.box(STONE, (-20, -7, 0), (20, 7, 11.5))
    p.box(STONE, (-20.2, -7.2, 11.5), (20.2, 7.2, 12.6))
    hip(p, SLATE, 38, 12, 12.6, 2.5, 0)
    for s in (-1, 1):
        p.box(STONE, (s * 28 - 8, -5.5, 0), (s * 28 + 8, 5.5, 8))
        p.box(STONE, (s * 28 - 8.15, -5.65, 8), (s * 28 + 8.15, 5.65, 8.8))
        wins(p, [s * 28 + q for q in (-5.5, -2, 2, 5.5)], (1.2, 4.6), 1.3, 2.4, 5.5)
        for x in (s * 12, s * 17):
            chimney(p, x, 0, 13, 16.5, STONE, 3, 1.6)
    portico(p, 0, 7, 12, 1.2, 9.5, 6, out=3.5, ped=2.6)
    wins(p, (-17.5, -14, -10.5, -7.5, 7.5, 10.5, 14, 17.5), (1.4, 5, 8.6), 1.3, 2.3, 7)
    wins(p, (-4, 0, 4), (5, 8.6), 1.3, 2.3, 7)
    with on(p, "+y"):
        door(p, 0, 7, BLACK, 1.8, 2.8, z=1.2)
    p.box(GLASS, (-17, -7.05, 1.5), (17, -7, 4))
    p.box(GLASS, (-17, -7.05, 5.5), (17, -7, 8))


def stone_circle(p):
    M = mat("#8f8c84", .95)
    for k in range(12):
        if k == 7:
            continue
        a = k * math.pi / 6
        with at(p, 9 * math.cos(a), 9 * math.sin(a)):
            old = p.M.copy()
            p.M = old @ Matrix.Rotation(a + math.pi / 2 + .2 * math.sin(k * 3), 4, "Z") @ Matrix.Rotation(.06 * math.sin(k * 5), 4, "Y")
            h = 3.6 + .7 * math.sin(k * 2.3)
            p.box(M, (-1, -.45, -.3), (1, .45, h * .6))
            p.box(M, (-.85, -.4, h * .6), (.8, .38, h))
            p.M = old
    for k in (0, 1, 2):
        a, b = k * math.pi / 6, (k + 1) * math.pi / 6
        beam(p, M, (9 * math.cos(a), 9 * math.sin(a), 4.3), (9 * math.cos(b), 9 * math.sin(b), 4.3), 1, .7)
    old = p.M.copy()
    p.M = old @ Matrix.Rotation(.5, 4, "Z")
    p.box(M, (-2.2, -.9, 0), (2.2, .9, .6))
    p.M = old


def city_wall(p):
    p.box(STONE, (-10, -1.3, 0), (10, 1.3, 6))
    p.box(STONE_G, (-10, -1.5, 0), (10, 1.5, .8))
    p.box(STONE, (-10, .8, 6), (10, 1.3, 7))
    cren(p, STONE, -10, 10, .8, 1.3, 7, 9, .9)
    p.box(STONE, (-10, -1.3, 6), (10, -1.1, 6.9))
    p.zc(STONE, 3, 0, 9, 0, 1.5, 10)
    for k in range(5):
        a = k * math.pi / 4
        p.box(STONE, (3 * math.cos(a) - .5, 1.5 + 3 * math.sin(a) - .5, 9), (3 * math.cos(a) + .5, 1.5 + 3 * math.sin(a) + .5, 10))
    p.box(BLACK, (-.1, 4.4, 4), (.1, 4.52, 5.5))
    p.prism(STONE, [(-1.1, 0), (-5, 0), (-1.1, 6)], -8, -6.8, "x")


def market_hall(p):
    p.box(BRICK, (-12, -18, 0), (12, 18, 7))
    gable(p, 24, 36, 7, 5, SLATE, BRICK, axis="y")
    p.box(GLASS_L, (-2.5, -17, 11.2), (2.5, 17, 12.6))
    gable(p, 5, 34, 12.6, 1, SLATE, axis="y", o=.3)
    pts = [(-3, 0), (3, 0), (3, 4)] + [(3 * math.cos(t), 4 + 3 * math.sin(t)) for t in fr(0, math.pi, 7)][1:-1] + [(-3, 4)]
    p.prism(GLASS, pts, 18, 18.06, "y")
    p.box(STONE, (-3.6, 18, 0), (-3, 18.3, 7.6))
    p.box(STONE, (3, 18, 0), (3.6, 18.3, 7.6))
    p.box(DGREEN, (-5, 18, 7.6), (5, 18.2, 8.8))
    p.text(GOLD, "MARKET HALL", .75, (0, 18.22, 8.2))
    wins(p, (-8.5, 8.5), (2.2,), 2.2, 3.2, 18)
    wins(p, fr(-14, 14, 5), (2.2,), 2.2, 3.2, 12, "+x")
    wins(p, fr(-14, 14, 5), (2.2,), 2.2, 3.2, 12, "-x")


def signal_box(p):
    p.box(BRICK, (-4, -1.8, 0), (4, 1.8, 2.8))
    p.box(CREAM, (-4.05, -1.85, 2.8), (4.05, 1.85, 5.4))
    p.box(GLASS, (-3.8, 1.85, 3.7), (3.8, 1.9, 5.0))
    p.box(GLASS, (-4.1, -1.2, 3.7), (-4.05, 1.6, 5.0))
    p.box(GLASS, (4.05, -1.2, 3.7), (4.1, 1.6, 5.0))
    for x in fr(-3.8, 3.8, 9):
        p.box(MAROON, (x - .04, 1.9, 3.7), (x + .04, 1.93, 5.0))
    p.box(MAROON, (-4.1, 1.85, 3.5), (4.1, 1.95, 3.7))
    gable(p, 8.1, 3.7, 5.4, 1.5, SLATE, CREAM, o=.4, ov=.4)
    for i in range(9):
        p.box(WOOD, (4.1, -1.7 + i * .3, .3 * i), (5, -1.4 + i * .3, .3 * i + .08))
    p.box(WOOD, (4.1, 1, 2.7), (5, 1.8, 2.8))
    p.box(MAROON, (4.05, 1.1, 2.8), (4.1, 1.75, 4.8))
    p.box(WHITE, (-1.6, 1.86, 3.0), (1.6, 1.9, 3.4))
    p.text(BLACK, "MOORFOOT JN", .22, (0, 1.91, 3.2))
    wins(p, (-2, 2), (.9,), .9, 1.0, 1.8)
    chimney(p, -3, -1.2, 5.4, 7.4, pots=1, w=.6)


def bus_station(p):
    p.box(DGREY, (-18, -6, 0), (18, 6, .12))
    p.box(CLAD_L, (-18, -3.5, 4.2), (18, 4.5, 4.5))
    p.box(BLUE, (-18.05, 4.5, 4.0), (18.05, 4.6, 4.7))
    for x in fr(-16, 16, 6):
        p.zc(GREY, .15, .12, 4.2, x, 3.6, 8)
        p.zc(GREY, .15, .12, 4.2, x, -2.6, 8)
        p.box(GLASS, (x - 2, -3.1, .3), (x + 2, -3.05, 2.4))
        p.box(WOOD, (x - 1.4, -2.9, .5), (x + 1.4, -2.5, .58))
    for i, x in enumerate(fr(-13, 13, 5)):
        p.zc(GREY, .05, .12, 3, x, 4.3, 6)
        p.box(YELLOW, (x - .4, 4.3, 2.6), (x + .4, 4.34, 3.3))
        p.text(BLACK, "ABCDE"[i], .5, (x, 4.35, 2.95))
        beam(p, WHITE, (x - 3.2, 4.8, .13), (x - 2, 9, .13), .12, .02)
    p.box(BRICK_Y, (-18, -6, .12), (-12, -3.5, 3.4))
    p.box(GLASS, (-17.3, -3.5, 1.2), (-12.7, -3.45, 2.6))
    p.text(WHITE, "BUS STATION", .45, (0, 4.62, 4.35))


def allotments(p):
    p.box(LEAF, (-10, -7, 0), (10, 7, .04))
    k = 0
    for x in (-7.5, -2.5, 2.5, 7.5):
        for y in (-3.6, 3.6):
            p.box(SOIL, (x - 2.1, y - 2.9, .04), (x + 2.1, y + 2.9, .14))
            for r in range(4):
                if (k + r) % 3 == 0:
                    for q in fr(y - 2.4, y + 2.4, 5):
                        beam(p, WOOD, (x - 1.8 + r * 1.1, q - .3, .1), (x - 1.8 + r * 1.1, q, 1.9), .03)
                        beam(p, WOOD, (x - 1.8 + r * 1.1, q + .3, .1), (x - 1.8 + r * 1.1, q, 1.9), .03)
                else:
                    p.box(LEAF, (x - 1.95 + r * 1.1, y - 2.6, .14), (x - 1.55 + r * 1.1, y + 2.6, .3 + .1 * ((k + r) % 2)))
            k += 1
    for x, y, m in ((-8.6, 6, DGREEN), (3.4, -6, WOOD), (8.4, 6, BLUE)):
        p.box(m, (x - 1, y - .8, 0), (x + 1, y + .8, 1.9))
        p.prism(FELT, [(y - .95, 1.85), (y + .95, 1.85), (y, 2.4)], x - 1.1, x + 1.1, "x")
        p.zc(mat("#2a5a8a", .6), .3, 0, .9, x + 1.4, y, 8)
    p.box(GLASS_L, (-4.6, 5.9, 0), (-1.8, 6.9, 1.6))
    for y in (-7, 7):
        for x in fr(-10, 10, 9):
            p.box(WOOD, (x - .04, y - .04, 0), (x + .04, y + .04, 1.1))
        p.box(GREY, (-10, y - .01, .3), (10, y + .01, 1.0))


def static_caravan(p):
    C = mat("#dfe3d3", .5)
    p.box(C, (-5.5, -1.85, .6), (5.5, 1.85, 2.9))
    p.box(mat("#6f7f5f", .6), (-5.52, -1.87, .6), (5.52, 1.87, 1.1))
    gable(p, 11, 3.7, 2.9, .5, DGREY, C, o=.1, ov=.1, t=.06)
    p.box(DGREY, (-5.3, -1.6, .25), (5.3, 1.6, .6))
    for x in (-.5, .5):
        for y in (-1.5, 1.5):
            p.cyl(TYRE, .3, .2, (x * 1.4, y, .3), "y", 10)
    for x in (-4, 4):
        p.box(CONC, (x - .2, -1.4, 0), (x + .2, 1.4, .25))
    wins(p, (-3.8, -1.6, 3.6), (1.4,), 1.3, 1.0, 1.85, sill=False)
    wins(p, (-3, 3), (1.4,), 1.3, 1.0, 1.85, "-y", sill=False)
    p.box(GLASS, (-5.56, -1.4, 1.3), (-5.5, 1.4, 2.5))
    p.box(WHITE, (.9, 1.85, .6), (1.75, 1.9, 2.6))
    p.box(WOOD, (-.2, 1.85, .45), (3, 3.6, .6))
    for x in (-.2, 3):
        p.box(WOOD, (x - .05, 1.9, 0), (x + .05, 3.6, 1.5))
    p.box(WOOD, (-.2, 3.55, 1.4), (3, 3.6, 1.5))
    p.box(WOOD, (3, 2.2, .2), (3.6, 3.2, .3))
    p.zc(ORANGE, .2, 0, 1.2, -5.9, 1, 8)


def glass_tower(p):
    G = mat("#5f8ea3", .08, .3)
    p.box(G, (-15, -15, 0), (15, 15, 120))
    for z in fr(8, 120, 15):
        p.box(CLAD_L, (-15.06, -15.06, z - .25), (15.06, 15.06, z))
    for x in fr(-15, 15, 7):
        p.box(CLAD_L, (x - .15, -15.1, 0), (x + .15, 15.1, 120))
        p.box(CLAD_L, (-15.1, x - .15, 0), (15.1, x + .15, 120))
    p.box(DGREY, (-9, -9, 120), (9, 9, 125))
    p.box(G, (-12, -12, 120), (12, 0, 132))
    p.zc(GREY, .25, 125, 150, 5, 5, 5)
    p.box(BLACK, (-5, 15.1, 0), (5, 15.25, 5))
    p.box(CLAD_L, (-7, 15, 5), (7, 19, 5.5))


def apartments(p):
    p.box(BRICK_Y, (-13, -7, 0), (13, 7, 19))
    p.box(CLAD, (-13.05, -7.05, 16), (13.05, 7.05, 19))
    flat_roof(p, 26, 14, 19, CLAD)
    p.box(DGREY, (-3, -3, 19.4), (3, 3, 21.5))
    for i in range(6):
        z = .2 + i * 3.15
        for x in (-9.5, -4.2, 4.2, 9.5):
            p.box(GLASS, (x - 1.6, 7, z + .1), (x + 1.6, 7.05, z + 2.3))
            p.box(GLASS, (x - 1.3, -7.05, z + .9), (x + 1.3, -7, z + 2.3))
            if i:
                p.box(CONC, (x - 2, 7, z - .1), (x + 2, 8.5, z + .05))
                p.box(GLASS_L, (x - 2, 8.44, z + .05), (x + 2, 8.5, z + 1.15))
                for s in (-2, 1.94):
                    p.box(GLASS_L, (x + s, 7, z + .05), (x + s + .06, 8.5, z + 1.15))
        p.box(GLASS, (-1.2, 7, z + .3), (1.2, 7.05, z + 2.6))
        for s in (-1, 1):
            p.box(GLASS, (s * 13, -4 - .8, z + .9), (s * 13.05, -4 + .8, z + 2.3))
            p.box(GLASS, (s * 13, 3.2, z + .9), (s * 13.05, 4.8, z + 2.3))
    p.box(WHITE, (-2.2, 7, 2.9), (2.2, 9, 3.1))
    p.box(BLACK, (-1, 7.05, 0), (1, 7.1, 2.3))


def newbuild(wall, roofm, hipped, doorc, garage):
    def f(p):
        W, D, H = 6.4, 7.6, 5.2
        p.box(wall, (-W / 2, -D / 2, 0), (W / 2, D / 2, H))
        if hipped:
            hip(p, roofm, W, D, H, 2.3, .35)
        else:
            gable(p, W, D, H, 2.6, roofm, wall)
        p.box(WHITE, (-W / 2 - .36, -D / 2 - .36, H - .2), (W / 2 + .36, D / 2 + .36, H)) if hipped else None
        wins(p, (-1.6, 1.6), (3.3,), 1.1, 1.2, D / 2)
        wins(p, (1.4,), (.8,), 1.6, 1.4, D / 2)
        wins(p, (-1.6, 1.6), (.8, 3.3), 1.1, 1.2, D / 2, "-y")
        with on(p, "+y"):
            door(p, -1.6, D / 2, doorc, fan=False)
        p.prism(roofm, [(-2.5, 2.5), (-.7, 2.5), (-1.6, 3.05)], D / 2, D / 2 + .9, "y")
        for x in (-2.4, -.8):
            p.box(WHITE, (x - .05, D / 2 + .75, .15), (x + .05, D / 2 + .85, 2.5))
        gutters(p, W, D, H) if not hipped else None
        if garage:
            p.box(wall, (W / 2, -1.5, 0), (W / 2 + 3, 3.3, 2.6))
            gable(p, 3, 4.8, 2.6, 1.1, roofm, wall, axis="y", c=(W / 2 + 1.5, .9), o=.15)
            p.box(WHITE, (W / 2 + .3, 3.3, 0), (W / 2 + 2.7, 3.35, 2.15))
    return f


bld("steel arch road bridge", arch_bridge, "green through-arch river crossing, 72 m, deck at 8 m")
bld("stone railway viaduct section", viaduct, "three 10 m arches, track bed at 17 m; tiles along x")
bld("motorway flyover section", flyover, "40 m concrete deck on piers, tiles along x")
bld("pedestrian underpass portal", underpass)
bld("canal lock", canal_lock, "narrow lock, chamber along y, ground level at z=0")
bld("harbour quay wall", quay_wall, "20 m section with bollards, water side +y")
bld("seaside pier section", pier, "30 m of deck with a pavilion, along y")
bld("football stadium stand", stadium_stand, "60 m stand, pitch side +y")
bld("cricket pavilion", cricket_pavilion)
bld("windmill", windmill, "tower mill with four sails")
bld("wind turbine", wind_turbine, "80 m hub height")
bld("electricity pylon", pylon, "46 m lattice tower, lines run along y")
bld("cooling tower", cooling_tower, "110 m power station cooling tower")
bld("gasholder", gasholder)
bld("colliery headframe", headframe, "winding headframe and winding house")
bld("shipyard gantry crane", shipyard_crane, "70 m gantry crane")
bld("container stack", containers)
bld("lifeboat station", lifeboat_station, "boathouse with slipway on +y")
bld("multi storey car park", car_park)
bld("shopping centre entrance", shopping_centre)
bld("cinema", cinema, "art deco cinema")
bld("theatre", theatre)
bld("town hall", town_hall, "with clock tower")
bld("library", library)
bld("hospital block", hospital)
bld("university building", university, "redbrick with clock tower")
bld("cathedral", cathedral, "simple gothic cathedral, west front +y")
bld("castle gatehouse", gatehouse)
bld("stately home", stately_home)
bld("stone circle", stone_circle)
bld("city wall section", city_wall, "20 m of medieval wall with a tower")
bld("market hall", market_hall)
bld("railway signal box", signal_box)
bld("bus station", bus_station)
bld("allotment plots", allotments)
bld("static caravan", static_caravan)
bld("glass office tower", glass_tower, "120 m")
bld("apartment block balconies", apartments)
bld("new build house hipped", newbuild(BRICK, TILE, True, NAVY, False))
bld("new build house garage", newbuild(BRICK_Y, SLATE, False, DGREEN, True))

finish_pack("buildings")
