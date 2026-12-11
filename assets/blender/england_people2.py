import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from england_pack import *

# More pedestrians and animals for the England pack. Same rig as person() in
# england_pack.py (pelvis root, torso, head, upper/lower arm l/r, upper/lower
# leg l/r, origins on the joints) with more options. Builds and child
# proportions are baked into the geometry through Part.M, never object scale.
#
#   python3 assets/blender/england_people2.py <repo>/assets [--render]

CAT = "people2"
I4 = Matrix.Identity(4)
SILVER = mat("#d9dde0", 0.3, 0.6)
HV_Y = mat("#d8f01a", 0.6, emit=0.2)
HV_O = mat("#ff7a1a", 0.6, emit=0.2)


def M8(c, r=0.8):
    return mat(c, r)


# ------------------------------------------------------------ held items
# All take the lower-arm Part and the side sign (l = -1, r = +1). The hand is
# the box x = sx*0.245, y = +-0.045, z = 0.80 .. 0.90 in adult coordinates.

def umbrella(col="#101012"):
    def f(p, sx):
        x = sx * 0.245
        p.zc(M8(col), 0.028, 0.14, 0.78, x, 0.07, 8, 0.012)
        p.zc(M8("#7a5230"), 0.012, 0.78, 0.9, x, 0.07, 6)
        p.zc(CHROME, 0.006, 0.02, 0.14, x, 0.07, 6)
    return f


def bags(col="#f2f2ee", col2=None):
    def f(p, sx):
        x = sx * 0.245
        p.box(M8(col), (x - 0.04, -0.14, 0.42), (x + 0.04, 0.14, 0.74))
        p.box(M8(col2 or col), (x - 0.045, -0.1, 0.5), (x + 0.045, 0.1, 0.62))
        p.box(TRIM, (x - 0.008, -0.03, 0.74), (x + 0.008, 0.03, 0.82))
    return f


def briefcase(col="#3a2416"):
    def f(p, sx):
        x = sx * 0.245
        p.box(M8(col), (x - 0.045, -0.2, 0.47), (x + 0.045, 0.2, 0.76))
        p.box(GOLD, (x - 0.048, -0.03, 0.7), (x + 0.048, 0.03, 0.73))
        p.box(TRIM, (x - 0.01, -0.05, 0.76), (x + 0.01, 0.05, 0.81))
    return f


def phone(p, sx):
    x = sx * 0.245
    p.box(BLACK, (x - 0.03, 0.045, 0.79), (x + 0.03, 0.058, 0.92))
    p.box(mat("#6fb7ff", 0.2, emit=0.6), (x - 0.025, 0.058, 0.8), (x + 0.025, 0.061, 0.91))


def stick(col="#5a3a1e"):
    def f(p, sx):
        x = sx * 0.245
        p.zc(M8(col), 0.012, 0.0, 0.9, x, 0.075, 6)
        p.box(M8(col), (x - 0.012, 0.0, 0.89), (x + 0.012, 0.09, 0.915))
    return f


def lollipop(p, sx):
    x = sx * 0.245
    p.zc(BLACK, 0.016, 0.0, 1.95, x, 0.07, 8)
    p.cyl(mat("#f5cf1b", 0.5), 0.26, 0.03, (x, 0.07, 2.18), "y", 20)
    p.cyl(BLACK, 0.2, 0.034, (x, 0.07, 2.18), "y", 20)
    p.cyl(mat("#f5cf1b", 0.5), 0.185, 0.038, (x, 0.07, 2.18), "y", 20)
    p.box(BLACK, (x - 0.255, 0.048, 2.1), (x + 0.255, 0.092, 2.26))
    p.text(WHITE, "STOP", 0.13, (x, 0.094, 2.18), "+y")


def clipboard(p, sx):
    x = sx * 0.245
    p.box(M8("#7a5230"), (x - 0.02, -0.11, 0.62), (x + sx * 0.0 + 0.02, 0.11, 0.9))
    p.box(WHITE, (x + sx * 0.02, -0.095, 0.63), (x + sx * 0.026, 0.095, 0.86))
    p.box(CHROME, (x + sx * 0.02, -0.04, 0.86), (x + sx * 0.03, 0.04, 0.89))


def pint(p, sx):
    x = sx * 0.245
    p.zc(mat("#c98a1a", 0.15), 0.036, 0.9, 1.02, x, 0.085, 10, 0.042)
    p.zc(mat("#fff3d6", 0.6), 0.042, 1.02, 1.04, x, 0.085, 10)
    p.box(M8("#888888"), (x - 0.03, 0.04, 0.84), (x + 0.03, 0.09, 0.9))


def lead(col="#c8102e"):
    def f(p, sx):
        x = sx * 0.245
        p.box(M8(col), (x - 0.035, 0.045, 0.8), (x + 0.035, 0.085, 0.9))
        p.M = p.M @ Matrix.Translation((x, 0.085, 0.83)) @ Matrix.Rotation(math.radians(-55), 4, "X")
        p.box(M8(col), (-0.008, 0.0, -0.006), (0.008, 0.55, 0.006))
    return f


def skateboard(p, sx):
    x = sx * 0.31
    p.box(M8("#e23a5a"), (x - 0.012, -0.38, 0.84), (x + 0.012, 0.38, 1.04))
    for y in (-0.26, 0.26):
        for z in (0.87, 1.01):
            p.cyl(M8("#f2f2ee"), 0.028, 0.03, (x + sx * 0.03, y, z), "x", 8)


def trolley(col="#7a2030"):
    def f(p, sx):
        x = sx * 0.44
        p.box(M8(col), (x - 0.13, -0.3, 0.12), (x + 0.13, -0.06, 0.72))
        p.box(M8("#2a2a2e"), (x - 0.135, -0.3, 0.6), (x + 0.135, -0.05, 0.64))
        for s in (-1, 1):
            p.cyl(TYRE, 0.07, 0.03, (x + s * 0.14, -0.2, 0.07), "x", 10)
        p.box(GREY, (x - 0.012, -0.31, 0.12), (x + 0.012, -0.29, 0.9))
        p.box(GREY, (min(x, sx * 0.25), -0.31, 0.87), (max(x, sx * 0.25), -0.29, 0.9))
        p.box(GREY, (sx * 0.245 - 0.012, -0.31, 0.87), (sx * 0.245 + 0.012, -0.04, 0.9))
    return f


def bucket(p, sx):
    x = sx * 0.245
    p.zc(M8("#2f6fb0"), 0.11, 0.42, 0.68, x, 0.0, 10, 0.14)
    p.box(GREY, (x - 0.006, -0.006, 0.68), (x + 0.006, 0.006, 0.82))


def rod(p, sx):
    x = sx * 0.245
    p.zc(M8("#2a2a2e"), 0.024, 0.05, 2.5, x, 0.07, 8, 0.01)
    p.box(WHITE, (x - 0.003, 0.068, 1.2), (x + 0.003, 0.072, 2.5))
    p.cyl(CHROME, 0.06, 0.04, (x + sx * 0.04, 0.07, 0.98), "x", 10)


def tartan(c1, c2):
    d = {}
    for side, s in (("l", -1), ("r", 1)):
        a, b = sorted((s * 0.015, s * 0.165))
        mid = (a + b) / 2

        def up(p, a=a, b=b, mid=mid):
            for z in (0.56, 0.7, 0.84):
                p.box(M8(c1), (a - 0.003, -0.088, z), (b + 0.003, 0.088, z + 0.03))
            p.box(M8(c2), (mid - 0.008, -0.089, 0.5), (mid + 0.008, 0.089, 0.92))
            p.box(M8(c1), (a - 0.003, -0.03, 0.5), (b + 0.003, -0.01, 0.92))

        def lo(p, a=a, b=b, mid=mid):
            for z in (0.14, 0.28, 0.42):
                p.box(M8(c1), (a + 0.009, -0.073, z), (b - 0.009, 0.073, z + 0.03))
            p.box(M8(c2), (mid - 0.008, -0.074, 0.08), (mid + 0.008, 0.074, 0.5))
        d[f"upper leg {side}"] = up
        d[f"lower leg {side}"] = lo
    return d


def umbrella_open(col="#101012", col2=None):
    """Open umbrella; pair with OVERHEAD pose on that arm (forearm level)."""
    def f(p, sx):
        x = sx * 0.245
        p.cyl(CHROME, 0.008, 1.1, (x, 0.42, 0.85), "y", 6)
        p.cyl(M8("#7a5230"), 0.014, 0.12, (x, -0.06, 0.85), "y", 6)
        p.cyl(M8(col), 0.03, 0.16, (x, 0.94, 0.85), "y", 10, 0.56)
        if col2:
            p.cyl(M8(col2), 0.03, 0.09, (x, 0.985, 0.85), "y", 10, 0.3)
    return f


def held(fn):
    return fn


def box_item(col, lo, hi, col2=None):
    """generic item: lo/hi relative to hand (x mirrored by side)."""
    def f(p, sx):
        x = sx * 0.245
        xs = sorted((x + sx * lo[0], x + sx * hi[0]))
        p.box(M8(col), (xs[0], lo[1], lo[2]), (xs[1], hi[1], hi[2]))
    return f


def ball(col, r=0.11, sc=(1, 1, 1)):
    def f(p, sx):
        p.sphere(M8(col), r, (sx * 0.245 + sx * (r + 0.02), 0.02, 0.86), sc, u=8, v=6)
    return f


def ladder(p, sx):
    x = sx * 0.33
    for y in (-0.17, 0.17):
        p.box(SILVER, (x - 0.015, y - 0.02, 0.0), (x + 0.015, y + 0.02, 2.4))
    for i in range(8):
        p.box(SILVER, (x - 0.012, -0.17, 0.2 + i * 0.28), (x + 0.012, 0.17, 0.23 + i * 0.28))


def broom(p, sx):
    x = sx * 0.245
    p.zc(M8("#b8742a"), 0.014, 0.08, 1.5, x, 0.075, 6)
    p.box(M8("#c8102e"), (x - 0.18, 0.04, 0.05), (x + 0.18, 0.11, 0.1))
    p.box(M8("#3a2a1a"), (x - 0.18, 0.04, 0.0), (x + 0.18, 0.11, 0.05))


def club(p, sx):
    x = sx * 0.245
    p.zc(CHROME, 0.008, 0.03, 0.9, x, 0.075, 6)
    p.box(DGREY, (x - 0.02, 0.06, 0.0), (x + 0.02, 0.16, 0.04))


def shield(p, sx):
    x = sx * 0.245
    p.box(mat("#bcd6e2", 0.1), (x - 0.27, 0.1, 0.45), (x + 0.27, 0.118, 1.45))
    p.box(BLACK, (x - 0.27, 0.118, 1.05), (x + 0.27, 0.122, 1.17))
    p.text(WHITE, "POLICE", 0.085, (x, 0.123, 1.11), "+y")
    p.box(BLACK, (x - 0.03, 0.045, 0.82), (x + 0.03, 0.1, 0.9))


def surfboard(col="#f2f2ee", col2="#19b5a5"):
    def f(p, sx):
        x = sx * 0.33
        p.sphere(M8(col), 0.3, (x, 0, 1.05), (0.1, 0.85, 3.4), u=10, v=8)
        p.box(M8(col2), (x - 0.034, -0.02, 0.1), (x + 0.034, 0.02, 2.0))
    return f


# ------------------------------------------------------------ the person

def ped(name, skin, hair, top, bottom, shoes="#1a1a1a", *, scale=1.0, build=1.0, depth=None, child=None,
        hat=None, hatc=None, hairstyle="short", beard=None, glasses=False, hivis=None, vest=None, coat=None,
        long_coat=True, skirt=None, shorts=False, short_sleeves=False, backpack=None, tie=None, apron=None,
        boots=None, gloves=None, bands=False, hold_r=None, hold_l=None, extras=None, pose=None, drop=0.0, note=""):
    """Rigid jointed humanoid, same rig as person(). `build` widens the body,
    `child` = (height factor, width factor, head factor) bakes child
    proportions into the geometry. `skirt` is the hem height (adult z).
    `extras` maps piece name -> fn(part) drawing in adult coordinates."""
    extras = extras or {}
    S, HR, T, B, SH = (M8(c) for c in (skin, hair, top, bottom, shoes))
    C = M8(coat) if coat else None
    TT = C or T
    kz, kw, kh = child or (1.0, 1.0, 1.0)
    sx, sy = kw * build, kw * (depth if depth else (1 + (build - 1) * 1.6))
    BM = Matrix.Diagonal((sx, sy, kz, 1))
    LM = Matrix.Diagonal((sx, kw * (1 + (build - 1) * 0.5), kz, 1))  # limbs
    HM = Matrix.Translation((0, 0, 1.5 * kz)) @ Matrix.Diagonal((kh, kh, kh, 1)) @ Matrix.Translation((0, 0, -1.5))

    def P(nm, o, m):
        p = Part(nm, m @ Vector(o))
        p.M = m.copy()
        return p

    def ex(key, p, m):
        if key in extras:
            p.M = m.copy()
            extras[key](p)
            p.M = m.copy()

    pel = P(name, (0, 0, 0.92), BM)
    pel.box(B, (-0.17, -0.1, 0.84), (0.17, 0.1, 1.03))
    if skirt is not None:
        fl = 0.17 + (1.0 - skirt) * 0.1
        pel.prism(B, [(-0.12, 1.0), (0.12, 1.0), (fl, skirt), (-fl, skirt)], -0.2 - (1 - skirt) * 0.06, 0.2 + (1 - skirt) * 0.06)
    if C and long_coat:
        pel.box(C, (-0.195, -0.115, 0.6), (0.195, 0.115, 1.03))
    if apron:
        pel.box(M8(apron), (-0.16, 0.1, 0.62), (0.16, 0.118, 1.03))
    ex("pelvis", pel, BM)
    root = pel.finish()
    objs = [root]
    by = {"pelvis": root}

    def add(part, parent, key):
        o = part.finish(parent)
        objs.append(o)
        by[key] = o
        return o

    t = P(name + " torso", (0, 0, 1.02), BM)
    t.box(TT, (-0.19, -0.11, 1.02), (0.19, 0.11, 1.48))
    t.box(TT, (-0.235, -0.085, 1.38), (0.235, 0.085, 1.48))
    if C:
        t.box(T, (-0.06, 0.1, 1.25), (0.06, 0.114, 1.48))
    if tie:
        t.box(M8(tie), (-0.018, 0.112, 1.2), (0.018, 0.12, 1.47))
    if hivis:
        V = HV_O if hivis == "orange" else HV_Y
        t.box(V, (-0.197, -0.117, 1.05), (0.197, 0.117, 1.47))
        for z in (1.12, 1.3):
            t.box(SILVER, (-0.2, -0.12, z), (0.2, 0.12, z + 0.045))
    if vest:
        t.box(M8(vest), (-0.2, -0.122, 1.1), (0.2, 0.122, 1.46))
    if apron:
        t.box(M8(apron), (-0.15, 0.11, 1.02), (0.15, 0.125, 1.36))
        t.box(M8(apron), (-0.2, -0.115, 1.02), (0.2, 0.118, 1.06))
    if backpack:
        t.box(M8(backpack), (-0.14, -0.23, 1.1), (0.14, -0.11, 1.46))
    ex("torso", t, BM)
    torso = add(t, root, "torso")

    h = P(name + " head", (0, 0, 1.5), HM)
    h.box(S, (-0.05, -0.05, 1.47), (0.05, 0.05, 1.53))
    h.box(S, (-0.095, -0.105, 1.52), (0.095, 0.105, 1.76))
    for x in (-0.04, 0.04):
        h.box(BLACK, (x - 0.014, 0.105, 1.655), (x + 0.014, 0.108, 1.675))
    h.box(S, (-0.015, 0.105, 1.6), (0.015, 0.125, 1.65))
    h.box(HR if hairstyle != "bald" else M8("#3a2a1a"), (-0.06, 0.105, 1.688), (-0.02, 0.109, 1.698))
    h.box(HR if hairstyle != "bald" else M8("#3a2a1a"), (0.02, 0.105, 1.688), (0.06, 0.109, 1.698))
    h.box(M8("#7a2f2a"), (-0.028, 0.105, 1.562), (0.028, 0.108, 1.574))
    for x in (-1, 1):
        h.box(S, (x * 0.09, -0.02, 1.615), (x * 0.108, 0.02, 1.675))
    if glasses == "sun":
        for x in (-0.045, 0.045):
            h.box(BLACK, (x - 0.032, 0.108, 1.645), (x + 0.032, 0.115, 1.69))
        h.box(BLACK, (-0.1, -0.02, 1.672), (0.1, 0.112, 1.682))
    elif glasses:
        G = M8("#2a2a2e") if glasses is True else M8(glasses)
        for x in (-0.045, 0.045):
            h.box(G, (x - 0.032, 0.108, 1.688), (x + 0.032, 0.113, 1.694))
            h.box(G, (x - 0.032, 0.108, 1.638), (x + 0.032, 0.113, 1.644))
            h.box(G, (x - 0.032, 0.108, 1.638), (x - 0.026, 0.113, 1.694))
            h.box(G, (x + 0.026, 0.108, 1.638), (x + 0.032, 0.113, 1.694))
        h.box(G, (-0.014, 0.108, 1.668), (0.014, 0.113, 1.674))
        for x in (-1, 1):
            h.box(G, (x * 0.096, -0.02, 1.668), (x * 0.1, 0.11, 1.674))
    if beard:
        Bd = M8(beard)
        h.box(Bd, (-0.098, 0.03, 1.5), (0.098, 0.118, 1.59))
        h.box(Bd, (-0.05, 0.105, 1.585), (0.05, 0.118, 1.6))
    hs = hairstyle
    if hs != "bald":
        h.box(HR, (-0.1, -0.11, 1.71), (0.1, 0.1, 1.785))
        h.box(HR, (-0.1, -0.112, 1.38 if hs == "long" else 1.56), (0.1, -0.04, 1.76))
        if hs in ("long", "bob", "wig"):
            lo = 1.48 if hs != "bob" else 1.55
            for x in (-1, 1):
                h.box(HR, (x * 0.085, -0.1, lo), (x * 0.105, 0.03, 1.74))
        if hs == "wig":
            for z in (1.5, 1.56, 1.62):
                for x in (-1, 1):
                    h.cyl(HR, 0.022, 0.1, (x * 0.105, -0.03, z), "y", 6)
        if hs == "bun":
            h.sphere(HR, 0.06, (0, -0.06, 1.83), u=8, v=6)
        if hs == "ponytail":
            h.box(HR, (-0.03, -0.17, 1.42), (0.03, -0.11, 1.72))
        if hs == "afro":
            h.sphere(HR, 0.165, (0, -0.02, 1.75), (1, 1, 0.95), u=10, v=7)
        if hs == "mohawk":
            h.prism(HR, [(0.1, 1.78), (0.06, 1.93), (-0.02, 1.95), (-0.12, 1.88), (-0.13, 1.6), (-0.11, 1.6), (-0.1, 1.78)], -0.02, 0.02)
        if hs == "pigtails":
            for x in (-1, 1):
                h.sphere(HR, 0.045, (x * 0.13, -0.03, 1.6), (0.8, 0.8, 1.4), u=8, v=5)
    Hc = M8(hatc, 0.7) if hatc else None
    if hat == "bobble":
        Hc = Hc or M8("#b3261e")
        h.sphere(Hc, 0.118, (0, 0, 1.73), (1, 1.05, 0.9), u=10, v=6)
        h.sphere(WHITE, 0.04, (0, 0, 1.86), u=8, v=5)
    elif hat == "cap":
        Hc = Hc or M8("#1d4f9c")
        h.sphere(Hc, 0.115, (0, 0, 1.735), (1, 1.05, 0.75), u=10, v=6)
        h.box(Hc, (-0.085, 0.08, 1.735), (0.085, 0.2, 1.752))
    elif hat == "turban":
        Hc = Hc or M8("#1d4f9c")
        h.sphere(Hc, 0.135, (0, -0.01, 1.775), (1, 1.05, 0.72), u=10, v=6)
        h.box(Hc, (-0.1, -0.115, 1.6), (0.1, -0.03, 1.76))
        h.prism(Hc, [(-0.1, 1.74), (0, 1.69), (0.1, 1.74), (0.08, 1.8), (-0.08, 1.8)], 0.09, 0.115, "y")
    elif hat == "hijab":
        Hc = Hc or M8("#2c5a8a")
        h.box(Hc, (-0.112, -0.125, 1.4), (0.112, 0.02, 1.8))
        h.box(Hc, (-0.112, 0.0, 1.715), (0.112, 0.115, 1.8))
        for x in (-1, 1):
            h.box(Hc, (x * 0.08, 0.0, 1.5), (x * 0.112, 0.115, 1.72))
        h.box(Hc, (-0.112, -0.06, 1.42), (0.112, 0.118, 1.545))
    elif hat == "tophat":
        Hc = Hc or BLACK
        h.zc(Hc, 0.16, 1.765, 1.78, segs=14)
        h.zc(Hc, 0.105, 1.78, 1.97, segs=14)
        h.zc(M8("#555555"), 0.108, 1.78, 1.81, segs=14)
    elif hat == "bowler":
        Hc = Hc or BLACK
        h.zc(Hc, 0.155, 1.76, 1.775, segs=14)
        h.sphere(Hc, 0.112, (0, 0, 1.775), (1, 1.05, 0.95), u=12, v=6)
    elif hat == "bearskin":
        Hc = Hc or BLACK
        h.zc(Hc, 0.125, 1.69, 2.0, y=-0.005, segs=12, r2=0.135)
        h.sphere(Hc, 0.135, (0, -0.005, 2.0), (1, 1, 0.7), u=12, v=6)
        h.box(GOLD, (-0.1, 0.06, 1.52), (0.1, 0.112, 1.535))
    elif hat in ("helmet", "hardhat"):
        Hc = Hc or M8("#f2d21b", 0.4)
        h.sphere(Hc, 0.125, (0, 0, 1.75), (1, 1.05, 0.75), u=10, v=6)
        h.box(Hc, (-0.1, 0.08, 1.74), (0.1, 0.19, 1.76))
        if hat == "helmet":
            h.box(Hc, (-0.12, -0.2, 1.72), (0.12, -0.05, 1.745))
            h.prism(Hc, [(-0.12, 1.75), (0.12, 1.75), (0.1, 1.86), (-0.08, 1.86)], -0.012, 0.012)
    elif hat == "cycle":
        Hc = Hc or M8("#f2f2ee", 0.4)
        h.sphere(Hc, 0.125, (0, -0.015, 1.765), (0.95, 1.25, 0.7), u=10, v=6)
        for x in (-0.05, 0, 0.05):
            h.box(BLACK, (x - 0.01, -0.1, 1.83), (x + 0.01, 0.1, 1.856))
        for x in (-1, 1):
            h.box(BLACK, (x * 0.096, 0.0, 1.5), (x * 0.1, 0.02, 1.74))
    elif hat == "policecap":
        Hc = Hc or M8("#12131c")
        h.zc(Hc, 0.108, 1.75, 1.8, segs=14)
        h.zc(Hc, 0.135, 1.8, 1.83, segs=14, r2=0.125)
        h.zc(WHITE, 0.11, 1.765, 1.79, segs=14)
        h.box(BLACK, (-0.085, 0.08, 1.75), (0.085, 0.185, 1.765))
        h.box(CHROME, (-0.02, 0.105, 1.79), (0.02, 0.118, 1.83))
    elif hat == "chef":
        Hc = WHITE
        h.zc(Hc, 0.105, 1.74, 1.93, segs=12)
        h.sphere(Hc, 0.135, (0, 0, 1.94), (1, 1, 0.5), u=10, v=6)
    elif hat == "sunhat":
        Hc = Hc or M8("#e6d6a8")
        h.zc(Hc, 0.21, 1.755, 1.77, segs=16)
        h.zc(Hc, 0.108, 1.77, 1.85, segs=14, r2=0.1)
        h.zc(M8("#8c1c2c"), 0.11, 1.77, 1.795, segs=14)
    elif hat == "flatcap":
        Hc = Hc or M8("#5b5346", 0.9)
        h.box(Hc, (-0.105, -0.115, 1.74), (0.105, 0.11, 1.8))
        h.box(Hc, (-0.09, 0.1, 1.74), (0.09, 0.18, 1.76))
    elif hat == "hood":
        h.box(Hc or TT, (-0.11, -0.12, 1.5), (0.11, 0.04, 1.8))
    elif hat == "santa":
        h.zc(WHITE, 0.125, 1.73, 1.79, segs=12)
        h.zc(RED, 0.115, 1.79, 2.0, segs=12, r2=0.03)
        h.sphere(WHITE, 0.045, (0, 0, 2.02), u=8, v=5)
    elif hat == "veil":
        h.box(WHITE, (-0.12, -0.14, 1.2), (0.12, -0.11, 1.8))
        h.box(WHITE, (-0.11, -0.12, 1.77), (0.11, 0.05, 1.8))
    elif hat == "souwester":
        Hc = Hc or M8("#f2d21b", 0.4)
        h.sphere(Hc, 0.12, (0, 0, 1.75), (1, 1.05, 0.8), u=10, v=6)
        h.zc(Hc, 0.19, 1.74, 1.755, y=-0.03, segs=14)
    ex("head", h, HM)
    add(h, torso, "head")

    sleeve_lo = S if short_sleeves else TT
    hand = M8(gloves) if gloves else S
    leg_u = S if skirt is not None else B
    leg_l = S if (skirt is not None or shorts) else B
    for side, s in (("l", -1), ("r", 1)):
        x0, x1 = sorted((s * 0.2, s * 0.29))
        ua = P(f"{name} upper arm {side}", (s * 0.245, 0, 1.44), LM)
        ua.box(TT, (x0, -0.05, 1.16), (x1, 0.05, 1.47))
        if bands:
            ua.box(SILVER, (x0 - 0.003, -0.053, 1.22), (x1 + 0.003, 0.053, 1.26))
        ex(f"upper arm {side}", ua, LM)
        uao = add(ua, torso, f"upper arm {side}")
        la = P(f"{name} lower arm {side}", (s * 0.245, 0, 1.16), LM)
        la.box(sleeve_lo, (x0 + 0.005, -0.045, 0.9), (x1 - 0.005, 0.045, 1.16))
        la.box(hand, (x0 + 0.01, -0.045, 0.84), (x1 - 0.01, 0.045, 0.9))
        la.box(hand, (x0 + 0.018, -0.04, 0.795), (x1 - 0.018, 0.03, 0.84))
        la.box(hand, (x0 + 0.02, 0.03, 0.82), (x1 - 0.02, 0.06, 0.875))
        if bands:
            la.box(SILVER, (x0 + 0.002, -0.048, 0.95), (x1 - 0.002, 0.048, 0.99))
        hold = hold_r if s == 1 else hold_l
        if hold:
            hold(la, s)
            la.M = LM.copy()
        ex(f"lower arm {side}", la, LM)
        add(la, uao, f"lower arm {side}")
        lx0, lx1 = sorted((s * 0.015, s * 0.165))
        ul = P(f"{name} upper leg {side}", (s * 0.09, 0, 0.9), LM)
        ul.box(leg_u, (lx0, -0.085, 0.5), (lx1, 0.085, 0.92))
        if shorts:
            ul.box(B, (lx0 - 0.004, -0.089, 0.62), (lx1 + 0.004, 0.089, 0.92))
        ex(f"upper leg {side}", ul, LM)
        ulo = add(ul, root, f"upper leg {side}")
        ll = P(f"{name} lower leg {side}", (s * 0.09, 0, 0.5), LM)
        ll.box(leg_l, (lx0 + 0.012, -0.07, 0.07), (lx1 - 0.012, 0.07, 0.5))
        ll.box(SH, (lx0 + 0.005, -0.09, 0), (lx1 - 0.005, 0.17, 0.08))
        if boots:
            ll.box(M8(boots), (lx0 + 0.006, -0.076, 0.07), (lx1 - 0.006, 0.076, 0.4))
        if bands:
            ll.box(SILVER, (lx0 + 0.008, -0.074, 0.2), (lx1 - 0.008, 0.074, 0.24))
        ex(f"lower leg {side}", ll, LM)
        add(ll, ulo, f"lower leg {side}")
    for key, rot in (pose or {}).items():
        by[key].rotation_euler = [math.radians(a) for a in rot]
    root.scale = (scale, scale, scale)
    root.location.z = (0.92 * kz - drop) * scale
    register(CAT, name, objs, note)
    return by


CHILD = (0.72, 0.74, 0.9)
TODDLER = (0.5, 0.62, 0.82)
TEEN = (0.93, 0.9, 0.97)

# skin tones
S1, S2, S3, S4, S5, S6, S7 = "#f0cdb4", "#e3b08a", "#c68a5f", "#a86f48", "#8d5a3b", "#6a4228", "#4a2e1c"


# ------------------------------------------------------------ torso extras

def badge(col="#d9dde0"):
    def f(t):
        t.box(M8(col, 0.3), (0.08, 0.122, 1.36), (0.13, 0.128, 1.41))
    return f


def radio(t):
    t.box(BLACK, (-0.15, 0.122, 1.32), (-0.1, 0.15, 1.42))
    t.box(WHITE, (0.06, 0.122, 1.38), (0.16, 0.127, 1.41))


def satchel(col="#c8102e"):
    def f(t):
        t.box(M8(col), (0.19, -0.14, 0.95), (0.3, 0.14, 1.2))
        t.M = t.M @ Matrix.Translation((0, 0, 1.25)) @ Matrix.Rotation(math.radians(-38), 4, "Y")
        t.box(M8(col), (-0.3, -0.118, -0.02), (0.3, 0.118, 0.02))
    return f


def camera(t):
    t.box(BLACK, (-0.06, 0.11, 1.2), (0.06, 0.17, 1.28))
    t.cyl(DGREY, 0.03, 0.05, (0, 0.19, 1.24), "y", 8)
    for x in (-1, 1):
        t.box(TRIM, (x * 0.06 - 0.006, 0.108, 1.28), (x * 0.06 + 0.006, 0.115, 1.48))


def guitar(t):
    Wd = M8("#b8742a")
    t.cyl(Wd, 0.15, 0.07, (0.08, 0.16, 1.1), "y", 12)
    t.cyl(Wd, 0.11, 0.07, (-0.08, 0.16, 1.13), "y", 12)
    t.cyl(BLACK, 0.045, 0.074, (0.02, 0.16, 1.11), "y", 10)
    t.M = t.M @ Matrix.Translation((-0.1, 0.16, 1.14)) @ Matrix.Rotation(math.radians(18), 4, "Y")
    t.box(M8("#3a2416"), (-0.52, -0.015, -0.022), (0, 0.015, 0.022))
    t.box(M8("#3a2416"), (-0.62, -0.02, -0.035), (-0.52, 0.02, 0.035))


def stethoscope(t):
    for x in (-1, 1):
        t.box(DGREY, (x * 0.05 - 0.006, 0.112, 1.3), (x * 0.05 + 0.006, 0.122, 1.48))
    t.box(DGREY, (-0.05, 0.112, 1.29), (0.05, 0.122, 1.3))
    t.cyl(CHROME, 0.022, 0.012, (0, 0.122, 1.27), "y", 8)


def collar(t):
    t.box(WHITE, (-0.03, 0.105, 1.45), (0.03, 0.116, 1.48))


def gown_bands(t):
    t.box(WHITE, (-0.035, 0.112, 1.36), (-0.005, 0.12, 1.48))
    t.box(WHITE, (0.005, 0.112, 1.36), (0.035, 0.12, 1.48))


def belt(col="#101012", buckle=GOLD):
    def f(t):
        t.box(M8(col), (-0.2, -0.12, 1.02), (0.2, 0.12, 1.07))
        t.box(buckle, (-0.035, 0.12, 1.02), (0.035, 0.127, 1.07))
    return f


def stripes(col, n=3):
    def f(t):
        for i in range(n):
            x = -0.14 + i * 0.28 / max(n - 1, 1)
            t.box(M8(col), (x - 0.025, -0.113, 1.02), (x + 0.025, 0.113, 1.48))
    return f


def thermal_bag(col="#19b5a5"):
    def f(t):
        t.box(M8(col), (-0.21, -0.48, 1.04), (0.21, -0.11, 1.52))
        t.box(SILVER, (-0.212, -0.482, 1.25), (0.212, -0.12, 1.29))
    return f


def multi(*fs):
    def f(p):
        m = p.M.copy()
        for g in fs:
            p.M = m.copy()
            g(p)
        p.M = m
    return f


def wheelchair(p):
    d = 0.36
    F = M8("#2a2a2e")
    p.box(F, (-0.23, -0.14, 0.8), (0.23, 0.32, 0.835))
    p.box(F, (-0.23, -0.17, 0.83), (0.23, -0.13, 1.3))
    for s in (-1, 1):
        p.cyl(TYRE, 0.3, 0.035, (s * 0.28, -0.05, 0.3 + d), "x", 18)
        p.cyl(HUB, 0.26, 0.04, (s * 0.28, -0.05, 0.3 + d), "x", 18)
        p.cyl(TYRE, 0.07, 0.03, (s * 0.2, 0.42, 0.07 + d), "x", 10)
        p.box(GREY, (s * 0.2 - 0.012, 0.3, 0.1 + d), (s * 0.2 + 0.012, 0.44, 0.83))
        p.box(GREY, (s * 0.22 - 0.012, -0.26, 1.27), (s * 0.22 + 0.012, -0.13, 1.3))
        p.box(GREY, (s * 0.23 - 0.012, -0.12, 0.83), (s * 0.23 + 0.012, 0.25, 1.02))
    p.box(GREY, (-0.2, 0.36, d + 0.01), (0.2, 0.56, d + 0.03))


def build_people2():
    # emergency and public services
    ped("paramedic", S3, "#18120e", "#1f6b3a", "#1f6b3a", hairstyle="ponytail", bands=True,
        extras={"torso": multi(radio, belt())}, hold_r=bags("#1f6b3a", "#d9dde0"), scale=0.97, note="green uniform, kit bag")
    ped("firefighter", S2, "#3a2a1a", "#c2a565", "#c2a565", "#101012", hat="helmet", hatc="#f2d21b", bands=True, build=1.08,
        gloves="#2a2a2e", boots="#101012", extras={"torso": stripes("#d8f01a", 2)}, scale=1.03, note="tan fire kit, yellow helmet")
    ped("postal worker", S5, "#111111", "#c8102e", "#20222a", shorts=True, short_sleeves=True, hairstyle="short",
        extras={"torso": satchel("#c8102e")}, note="red polo, shorts, red delivery bag")
    ped("nurse", S6, "#111111", "#4f8fd0", "#1f2a44", "#f0f0f0", short_sleeves=True, hairstyle="bun", scale=0.95,
        extras={"torso": badge()}, hold_r=clipboard, note="blue tunic")
    ped("doctor", S4, "#111111", "#7fb8a8", "#3a3d40", coat="#f2f2ee", hat="turban", hatc="#1f2a44", beard="#111111",
        glasses=True, extras={"torso": stethoscope}, note="white coat, stethoscope, turban")
    ped("chef", S2, "#5a3a1e", "#f2f2ee", "#3a3d40", hat="chef", apron="#f2f2ee", build=1.18, beard="#5a3a1e",
        note="chef whites and hat")
    ped("waiter", S3, "#18120e", "#f2f2ee", "#101012", apron="#101012", tie="#101012", hairstyle="short", scale=0.99,
        hold_r=pint, note="white shirt, black apron, carries a pint")
    ped("bus driver", S6, "#bbbbbb", "#8fb4d8", "#1f2a44", tie="#1f2a44", vest="#1f2a44", build=1.15, glasses=True,
        hairstyle="short", note="blue shirt, navy waistcoat")
    ped("taxi driver", S4, "#333333", "#5a6a4a", "#3a3d40", hat="flatcap", hatc="#2a2a2e", beard="#444444", build=1.1,
        coat="#4a4035", long_coat=False, hold_r=phone, note="cabbie in a short jacket")
    ped("traffic warden", S2, "#7a3b1c", "#f2f2ee", "#101012", hat="policecap", hatc="#101012", hivis="yellow", tie="#101012",
        hairstyle="bob", scale=0.96, hold_r=clipboard, note="civil enforcement officer with ticket pad")
    ped("lollipop patrol", S1, "#c8c8c8", "#d8f01a", "#101012", coat="#d8f01a", hat="policecap", hatc="#101012", bands=True,
        hairstyle="bob", glasses=True, scale=0.95, hold_r=lollipop, note="school crossing patrol with STOP sign")
    ped("police officer cap", S5, "#111111", "#f2f2ee", "#11131c", hat="policecap", vest="#11131c", short_sleeves=True,
        tie="#11131c", extras={"torso": multi(radio, belt())}, scale=1.03, note="flat cap, stab vest")
    ped("pcso", S2, "#c9a227", "#11131c", "#11131c", hat="policecap", hatc="#11131c", hivis="yellow", hairstyle="ponytail",
        extras={"torso": multi(radio, lambda t: t.box(BLUE, (-0.2, -0.123, 1.2), (0.2, 0.123, 1.26)))}, scale=0.97,
        note="community support officer, blue band on hi-vis")
    ped("royal guard", S2, "#3a2a1a", "#c8102e", "#11131c", hat="bearskin", gloves="#f2f2ee", scale=1.05,
        extras={"torso": multi(belt("#f2f2ee"), lambda t: [t.box(GOLD, (-0.012, 0.11, 1.1 + i * 0.075), (0.012, 0.12, 1.125 + i * 0.075)) for i in range(5)],
                               lambda t: t.box(M8("#11131c"), (-0.07, -0.06, 1.47), (0.07, 0.112, 1.5))),
                "upper leg r": lambda p: p.box(RED, (0.166, -0.02, 0.5), (0.169, 0.02, 0.92)),
                "upper leg l": lambda p: p.box(RED, (-0.169, -0.02, 0.5), (-0.166, 0.02, 0.92))},
        note="red tunic, bearskin")
    # city
    ped("city gent", S1, "#888888", "#f2f2ee", "#2a2a2e", coat="#2a2a2e", hat="bowler", tie="#8c1c2c", hold_r=umbrella(),
        hold_l=briefcase("#101012"), note="bowler hat, umbrella, pinstripe suit")
    ped("businesswoman", S6, "#111111", "#f2f2ee", "#3a3f57", coat="#3a3f57", long_coat=False, skirt=0.52, hairstyle="afro",
        hold_r=briefcase(), scale=0.96, note="navy skirt suit, briefcase")
    ped("barrister", S3, "#e8e6dc", "#f2f2ee", "#101012", coat="#101012", hairstyle="wig", extras={"torso": gown_bands},
        hold_l=briefcase("#5a1c1c"), glasses=True, note="wig, gown and bands")
    ped("vicar", S1, "#c8c8c8", "#101012", "#101012", hairstyle="short", glasses=True, extras={"torso": collar},
        skirt=None, coat="#101012", note="clerical collar")
    ped("woman hijab shopper", S4, "#111111", "#7a5a8a", "#3a3d40", hat="hijab", hatc="#c9a0a8", coat="#7a5a8a", scale=0.94,
        hold_r=bags("#f2d21b", "#c8102e"), hold_l=bags("#f2f2ee", "#1d4f9c"), note="shopping bags")
    ped("shopper dad", S7, "#111111", "#d88a2a", "#3a4a6a", "#f0f0f0", hairstyle="short", beard="#111111", build=1.05,
        hold_l=bags("#1f6b3a"), hold_r=phone, note="jumper and jeans, bag and phone")
    ped("tourist sun hat", S1, "#c9a227", "#e85a8a", "#d8cfa8", "#7a5230", hat="sunhat", shorts=True, short_sleeves=True,
        hairstyle="long", glasses="#3a2416", extras={"torso": camera}, backpack="#2c7a7b", scale=0.95, note="camera and sun hat")
    ped("tourist cap", S3, "#18120e", "#f2d21b", "#6a6f78", "#f0f0f0", hat="cap", hatc="#c8102e", short_sleeves=True, build=1.2,
        shorts=True, extras={"torso": camera}, hold_r=phone, note="cap, camera, phone")
    ped("woman sari", S4, "#111111", "#c2185b", "#c2185b", "#c9a227", skirt=0.1, hairstyle="bun", short_sleeves=True, scale=0.93,
        extras={"torso": lambda t: (setattr(t, "M", t.M @ Matrix.Translation((0, 0, 1.26)) @ Matrix.Rotation(math.radians(38), 4, "Y")),
                                   t.box(M8("#e8a020"), (-0.3, -0.12, -0.05), (0.3, 0.12, 0.05)))}, note="pink sari with gold sash")
    ped("big man tracksuit", S2, "#5a3a1e", "#2a2a2e", "#2a2a2e", "#f0f0f0", build=1.32, hairstyle="bald", beard="#5a3a1e",
        extras={"torso": stripes("#f2f2ee", 2)}, scale=1.02, note="heavy build, tracksuit")
    # children and youth
    ped("school boy", S5, "#111111", "#f2f2ee", "#3a3d40", child=CHILD, coat="#1f4a2a", long_coat=False, tie="#c9a227",
        backpack="#1d4f9c", shorts=True, note="green blazer, shorts, child proportions")
    ped("school girl", S1, "#a8501c", "#f2f2ee", "#3a3d40", child=CHILD, coat="#7a1c2c", long_coat=False, tie="#c9a227",
        skirt=0.58, hairstyle="pigtails", backpack="#e85a8a", note="maroon blazer, skirt, child proportions")
    ped("toddler", S3, "#3a2a1a", "#f2d21b", "#2c5a8a", "#c8102e", child=TODDLER, hat="bobble", hatc="#19b5a5",
        note="small child in bobble hat")
    ped("teen skater", S2, "#2b2118", "#4a4f57", "#23324d", "#f0f0f0", child=TEEN, hat="cap", hatc="#101012", hold_r=skateboard,
        coat=None, note="teenager carrying a skateboard")
    ped("punk", S1, "#3adf3a", "#101012", "#b3261e", "#101012", hairstyle="mohawk", vest="#101012", short_sleeves=True,
        boots="#101012", extras={"torso": lambda t: [t.box(CHROME, (x, 0.122, 1.4), (x + 0.02, 0.128, 1.42)) for x in (-0.15, -0.1, 0.08, 0.13)],
                                **tartan("#101012", "#f2d21b")},
        note="green mohawk, tartan trousers, boots")
    ped("goth", S1, "#101012", "#1a1a1e", "#1a1a1e", "#101012", hairstyle="long", coat="#1a1a1e", boots="#101012", scale=0.97,
        extras={"torso": lambda t: t.box(CHROME, (-0.012, 0.115, 1.3), (0.012, 0.122, 1.36))}, note="long black coat")
    ped("football fan red", S2, "#6a4a2a", "#d0202a", "#f2f2ee", "#d8d8d8", short_sleeves=True, shorts=True, build=1.15,
        hairstyle="short", hold_r=pint, extras={"torso": lambda t: t.text(WHITE, "9", 0.2, (0, -0.113, 1.27), "-y")},
        note="generic red kit, pint")
    ped("football fan sky", S6, "#111111", "#6fb7e8", "#1f2a44", "#d8d8d8", short_sleeves=True, hat="bobble", hatc="#6fb7e8",
            extras={"torso": multi(lambda t: t.text(WHITE, "10", 0.18, (0, -0.113, 1.27), "-y"),
                                   lambda t: t.box(WHITE, (-0.1, 0.1, 1.42), (0.1, 0.125, 1.49)))},
            note="generic sky blue kit, scarf, bobble hat")
    # sport and outdoors
    ped("cyclist lycra", S2, "#3a2a1a", "#e8501a", "#101012", "#f2f2ee", hat="cycle", short_sleeves=True, shorts=True,
        glasses="sun", extras={"torso": stripes("#101012", 2)}, note="helmet and lycra")
    ped("runner woman", S7, "#111111", "#19b5a5", "#101012", "#e85a8a", short_sleeves=True, shorts=True, hairstyle="ponytail",
        scale=0.96, extras={"lower arm l": lambda p: p.box(BLACK, (-0.292, -0.05, 0.92), (-0.198, 0.05, 0.96))},
        note="running kit, sports watch")
    ped("dog walker", S1, "#7a3b1c", "#3a6a4a", "#3a4a6a", "#5a3a1e", coat="#3a6a4a", long_coat=False, hat="bobble",
        hatc="#8c1c2c", hairstyle="long", boots="#2f4a2a", hold_r=lead(), scale=0.95, note="wax jacket, wellies, dog lead")
    ped("pensioner trolley", S1, "#d8d8d8", "#b8a0c8", "#6a5a6a", "#3a2a1a", coat="#8a7a9a", skirt=0.45, hairstyle="bun",
        glasses=True, scale=0.9, hold_r=trolley(), note="older woman with tartan shopping trolley")
    ped("man walking stick", S5, "#d8d8d8", "#8a7a5a", "#4a4035", "#3a2a1a", coat="#6b6a4a", long_coat=False, hat="flatcap",
        beard="#d8d8d8", glasses=True, scale=0.94, hold_r=stick(), note="older man with a walking stick")
    ped("wheelchair user", S3, "#18120e", "#2c7a7b", "#23324d", "#f0f0f0", hairstyle="bob", drop=0.36,
        extras={"pelvis": wheelchair}, pose={"upper leg l": (90, 0, 0), "upper leg r": (90, 0, 0), "lower leg l": (-90, 0, 0),
                                              "lower leg r": (-90, 0, 0), "upper arm l": (20, 0, 0), "upper arm r": (20, 0, 0),
                                              "lower arm l": (50, 0, 0), "lower arm r": (50, 0, 0)},
        note="static seated pose in a manual wheelchair (same rig, joints rotated)")
    ped("delivery rider", S4, "#111111", "#19b5a5", "#101012", hat="cycle", hatc="#101012", coat="#19b5a5", long_coat=False,
        extras={"torso": thermal_bag()}, hold_r=phone, note="food courier with thermal backpack")
    # work
    ped("builder orange", S5, "#111111", "#3a3d40", "#3a4a6a", "#5a3a1e", hat="hardhat", hatc="#f2f2ee", hivis="orange",
        short_sleeves=True, build=1.12, beard="#111111", boots="#7a5230", note="white hard hat, orange vest")
    ped("builder woman", S2, "#c9a227", "#2f3b52", "#2f3b52", "#5a3a1e", hat="hardhat", hatc="#1d4f9c", hivis="yellow",
        hairstyle="ponytail", scale=0.96, hold_r=clipboard, gloves="#d88a2a", note="site engineer, blue hard hat")
    ped("road worker", S3, "#3a2a1a", "#ff7a1a", "#ff7a1a", "#101012", hat="hardhat", hatc="#ff7a1a", hivis="orange", bands=True,
        boots="#101012", gloves="#2a2a2e", note="orange hi-vis suit")
    ped("farmer", S2, "#8a6a4a", "#7a8a5a", "#5a4a35", "#2f4a2a", hat="flatcap", hatc="#6a5a3a", vest="#3a4a2a", boots="#2f4a2a",
        build=1.12, beard="#8a6a4a", hold_r=stick("#7a5230"), note="flat cap, gilet, green wellies")
    ped("fisherman", S1, "#d8d8d8", "#f2d21b", "#f2d21b", "#101012", hat="souwester", beard="#d8d8d8", boots="#101012",
        coat="#f2d21b", hold_r=rod, hold_l=bucket, build=1.08, note="yellow oilskins, rod and bucket")
    ped("market trader", S6, "#111111", "#c8502a", "#3a3d40", apron="#1f6b3a", hat="cap", hatc="#1f6b3a", build=1.2,
        short_sleeves=True, hold_r=bags("#8a5a2a"), note="green apron, paper bag")
    ped("busker", S2, "#7a3b1c", "#8a5a3a", "#3a4a6a", "#5a3a1e", hairstyle="long", beard="#7a3b1c", hat="bobble", hatc="#5a6a3a",
        extras={"torso": guitar}, pose={"upper arm r": (-35, 0, 0), "lower arm r": (-70, 0, -25), "upper arm l": (-30, 0, 0),
                                        "lower arm l": (-60, 0, 30)}, note="acoustic guitar")
    # occasions
    ped("bride", S3, "#18120e", "#f8f6f0", "#f8f6f0", "#f8f6f0", skirt=0.03, hat="veil", hairstyle="bun", short_sleeves=True,
        scale=0.95, hold_r=lambda p, s: [p.sphere(M8(c), 0.05, (s * 0.245 + dx, 0.07, 0.86 + dz), u=6, v=4)
                                         for c, dx, dz in (("#e85a8a", 0, 0.03), ("#f2f2ee", 0.04, -0.01), ("#c8102e", -0.04, -0.01))],
        note="white gown, veil, bouquet")
    ped("groom", S6, "#111111", "#f2f2ee", "#3a3d40", coat="#3a3d40", hat="tophat", hatc="#3a3d40", tie="#c9a0a8", vest="#b8b8c0",
        extras={"torso": lambda t: t.sphere(M8("#e85a8a"), 0.025, (0.12, 0.125, 1.4), u=6, v=4)},
        note="morning suit, top hat")
    ped("santa", S1, "#f2f2ee", "#c8102e", "#c8102e", "#101012", hat="santa", beard="#f2f2ee", build=1.3, boots="#101012",
        gloves="#f2f2ee", extras={"torso": multi(belt(), lambda t: t.box(WHITE, (-0.03, 0.11, 1.07), (0.03, 0.124, 1.48))),
                                  "pelvis": lambda p: p.box(WHITE, (-0.18, -0.105, 0.84), (0.18, 0.105, 0.88))},
        hold_l=bags("#8a5a2a"), note="red suit, white beard, sack")


# ------------------------------------------------------------ animals

def quad(name, col, L, lh, bw, bh, *, head=(0.1, 0.14, 0.1), snout=(0.05, 0.08, 0.05), snout_col=None, ears="flop",
         ear_col=None, tail=(0.2, 40), tail_col=None, tail_r=0.015, belly=None, legw=0.035, socks=None, neck=0.6,
         extra=None, head_extra=None, note=""):
    """Jointed quadruped facing +Y: root body, "<name> head", "<name> tail",
    "<name> leg fl/fr/rl/rr" with origins at neck, tail root and hips."""
    Cm = M8(col, 0.9)
    zt = lh + bh
    b = Part(name, (0, 0, lh + bh / 2))
    b.box(Cm, (-bw / 2, -L / 2, lh), (bw / 2, L / 2, zt))
    b.box(Cm, (-bw / 2 * 0.9, -L / 2 - bh * 0.15, lh + bh * 0.25), (bw / 2 * 0.9, -L / 2, zt))
    if belly:
        b.box(M8(belly, 0.9), (-bw / 2 * 0.8, -L / 2 * 0.9, lh - 0.004), (bw / 2 * 0.8, L / 2 + 0.004, lh + bh * 0.3))
    if extra:
        extra(b)
        b.M = I4.copy()
    root = b.finish()
    objs = [root]
    hw, hl, hh = head
    ny, nz = L / 2 - bh * 0.1, zt - bh * 0.25
    hy, hz = ny + hl * 0.5 + bh * neck * 0.5, nz + bh * neck
    h = Part(name + " head", (0, ny, nz))
    # neck
    h.M = Matrix.Translation((0, ny, nz)) @ Matrix.Rotation(math.atan2(hy - ny, hz - nz), 4, "X").inverted()
    ln = math.hypot(hy - ny, hz - nz)
    h.box(Cm, (-bw * 0.32, -bh * 0.3, -0.02), (bw * 0.32, bh * 0.3, ln))
    h.M = I4.copy()
    h.box(Cm, (-hw / 2, hy - hl / 2, hz - hh / 2), (hw / 2, hy + hl / 2, hz + hh / 2))
    sw, sl, sh = snout
    Sc = M8(snout_col, 0.9) if snout_col else Cm
    h.box(Sc, (-sw / 2, hy + hl / 2, hz - hh / 2), (sw / 2, hy + hl / 2 + sl, hz - hh / 2 + sh))
    h.box(BLACK, (-sw * 0.3, hy + hl / 2 + sl, hz - hh / 2 + sh * 0.5), (sw * 0.3, hy + hl / 2 + sl + 0.008, hz - hh / 2 + sh))
    for s in (-1, 1):
        h.box(BLACK, (s * hw * 0.5 - 0.003, hy + hl * 0.2, hz + hh * 0.1), (s * hw * 0.5 + 0.003, hy + hl * 0.4, hz + hh * 0.3))
        Ec = M8(ear_col, 0.9) if ear_col else Cm
        if ears == "flop":
            h.box(Ec, (s * hw * 0.5, hy - hl * 0.4, hz - hh * 0.3), (s * (hw * 0.5 + 0.015), hy - hl * 0.05, hz + hh * 0.5))
        elif ears == "point":
            x = s * hw * 0.3
            h.prism(Ec, [(x - hw * 0.18, hz + hh / 2), (x + hw * 0.18, hz + hh / 2), (x, hz + hh / 2 + hh * 0.55)],
                    hy - hl * 0.35, hy - hl * 0.2, "y")
    if head_extra:
        head_extra(h, hy, hz)
    objs.append(h.finish(root))
    tl, ta = tail
    t = Part(name + " tail", (0, -L / 2 - bh * 0.1, zt - bh * 0.2))
    t.M = Matrix.Translation(t.origin) @ Matrix.Rotation(math.radians(ta), 4, "X")
    Tc = M8(tail_col, 0.9) if tail_col else Cm
    t.box(Cm, (-tail_r, -tl * 0.65, -tail_r), (tail_r, 0, tail_r))
    t.box(Tc, (-tail_r * 0.9, -tl, -tail_r * 0.9), (tail_r * 0.9, -tl * 0.65, tail_r * 0.9))
    objs.append(t.finish(root))
    for nm, sx, y in (("fl", -1, L / 2 - legw * 1.2), ("fr", 1, L / 2 - legw * 1.2), ("rl", -1, -L / 2 + legw * 1.2),
                      ("rr", 1, -L / 2 + legw * 1.2)):
        x = sx * (bw / 2 - legw * 0.9)
        l = Part(f"{name} leg {nm}", (x, y, lh + bh * 0.2))
        l.box(Cm, (x - legw, y - legw, lh * 0.25), (x + legw, y + legw, lh + bh * 0.3))
        l.box(M8(socks, 0.9) if socks else Cm, (x - legw * 0.9, y - legw * 0.9, 0), (x + legw * 0.9, y + legw * 1.3, lh * 0.25))
        objs.append(l.finish(root))
    register(CAT, name, objs, note)


def collar_dog(col):
    def f(h, hy, hz):
        pass
    return f


def bird(name, body, L, r, *, head=None, beak="#e8a020", beak_len=0.03, wing=None, tail=None, leg="#e8a020", legh=0.05,
         neck=None, fly=None, longneck=None, note=""):
    """Static low-poly bird standing on the ground, facing +Y."""
    Bc = M8(body, 0.9)
    p = Part(name, (0, 0, 0))
    zc_ = legh + r + (1.0 if fly else 0)
    p.sphere(Bc, r, (0, 0, zc_), (0.85, L / (2 * r), 0.9), u=8, v=6)
    Hc = M8(head, 0.9) if head else Bc
    hr = r * 0.55
    hy, hz = L * 0.42, zc_ + r * 0.95
    if fly:
        hy, hz = L * 0.5, zc_ + r * 0.35
    if longneck:
        hy, hz = L * 0.46, hz + longneck
        p.zc(Bc, r * 0.2, zc_ + r * 0.2, hz, 0, L * 0.4, 8)
        p.box(BLACK, (-hr * 0.4, hy + hr * 0.6, hz - hr * 0.1), (hr * 0.4, hy + hr + 0.01, hz + hr * 0.5))
    if neck:
        p.sphere(M8(neck, 0.9), r * 0.6, (0, L * 0.3, zc_ + r * 0.5), (0.9, 0.9, 1.1), u=8, v=5)
    p.sphere(Hc, hr, (0, hy, hz), u=8, v=6)
    p.cyl(M8(beak), hr * 0.35, beak_len, (0, hy + hr + beak_len * 0.4, hz - hr * 0.1), "y", 6, 0.002)
    for s in (-1, 1):
        p.box(BLACK, (s * hr * 0.8 - 0.003, hy + hr * 0.3, hz + hr * 0.1), (s * hr * 0.8 + 0.003, hy + hr * 0.3 + 0.008, hz + hr * 0.1 + 0.008))
        Wc = M8(wing, 0.9) if wing else Bc
        if fly:
            x0 = s * r * 0.6
            p.box(Wc, tuple(sorted((x0, x0 + s * fly * 0.55))[0:1]) + (-L * 0.2, zc_ + r * 0.3),
                  tuple(sorted((x0, x0 + s * fly * 0.55))[1:2]) + (L * 0.22, zc_ + r * 0.3 + 0.015))
            x1 = x0 + s * fly * 0.55
            p.box(Wc, (min(x1, x1 + s * fly * 0.45), -L * 0.22, zc_ + r * 0.3 + 0.015),
                  (max(x1, x1 + s * fly * 0.45), L * 0.08, zc_ + r * 0.3 + 0.03))
            p.box(BLACK, (min(x1 + s * fly * 0.35, x1 + s * fly * 0.45), -L * 0.22, zc_ + r * 0.3 + 0.03),
                  (max(x1 + s * fly * 0.35, x1 + s * fly * 0.45), L * 0.08, zc_ + r * 0.3 + 0.034))
            continue
        p.prism(Wc, [(L * 0.28, zc_ + r * 0.55), (-L * 0.62, zc_ + r * 0.1), (-L * 0.3, zc_ - r * 0.45), (L * 0.2, zc_ - r * 0.3)],
                s * r * 0.78, s * r * 0.9)
        p.box(M8(leg), (s * r * 0.35 - 0.005, -0.005, 0), (s * r * 0.35 + 0.005, 0.005, legh + r * 0.3))
        p.box(M8(leg), (s * r * 0.35 - 0.014, -0.012, 0), (s * r * 0.35 + 0.014, 0.03, 0.006))
    Tc = M8(tail, 0.9) if tail else Bc
    p.prism(Tc, [(-L * 0.3, zc_ + r * 0.25), (-L * 0.78, zc_ + r * 0.05), (-L * 0.78, zc_ - r * 0.05), (-L * 0.3, zc_ - r * 0.2)],
            -r * 0.4, r * 0.4)
    register(CAT, name, [p.finish()], note)


def horse_tack(b):
    L, lh, bh, bw = 1.5, 0.95, 0.52, 0.5
    zt = lh + bh
    b.box(HV_Y, (-bw / 2 - 0.01, -0.62, lh + 0.2), (bw / 2 + 0.01, -0.15, zt + 0.012))
    b.box(SILVER, (-bw / 2 - 0.013, -0.62, lh + 0.26), (bw / 2 + 0.013, -0.15, lh + 0.31))
    b.box(M8("#2a1a10"), (-0.2, -0.15, zt), (0.2, 0.3, zt + 0.06))
    b.box(M8("#2a1a10"), (-0.2, -0.15, zt + 0.06), (0.2, -0.08, zt + 0.12))
    b.box(M8("#2a1a10"), (-bw / 2 - 0.012, 0.0, lh - 0.01), (bw / 2 + 0.012, 0.08, zt + 0.01))
    for s in (-1, 1):
        b.box(M8("#2a1a10"), (s * (bw / 2 + 0.01) - 0.01, 0.03, lh - 0.05), (s * (bw / 2 + 0.01) + 0.01, 0.06, zt))
        b.box(CHROME, (s * (bw / 2 + 0.01) - 0.012, 0.0, lh - 0.1), (s * (bw / 2 + 0.01) + 0.012, 0.09, lh - 0.05))


def horse_head(h, hy, hz):
    Bk = M8("#101012")
    h.box(WHITE, (-0.03, hy + 0.0, hz + 0.02), (0.03, hy + 0.32, hz + 0.114))  # blaze
    h.box(HV_Y, (-0.118, hy + 0.05, hz - 0.04), (0.118, hy + 0.09, hz + 0.116))  # noseband
    h.box(Bk, (-0.03, hy - 0.42, hz - 0.3), (0.03, hy - 0.1, hz + 0.14))  # mane


def build_animals():
    quad("dog labrador", "#d9b46a", 0.62, 0.3, 0.2, 0.22, head=(0.15, 0.16, 0.14), snout=(0.09, 0.1, 0.075), tail=(0.3, 25),
         tail_r=0.02, legw=0.035, note="yellow labrador, jointed legs, head and tail")
    quad("dog terrier", "#f2f2ee", 0.36, 0.14, 0.13, 0.14, head=(0.1, 0.1, 0.09), snout=(0.06, 0.06, 0.05), ears="point",
         ear_col="#8a5a2a", tail=(0.1, -60), legw=0.022, snout_col="#8a5a2a", note="small white and tan terrier")
    quad("dog sausage", "#6a3a1c", 0.5, 0.07, 0.12, 0.12, head=(0.09, 0.1, 0.085), snout=(0.05, 0.09, 0.045), tail=(0.16, 10),
         legw=0.022, tail_r=0.01, note="dachshund")
    quad("dog border collie", "#151515", 0.56, 0.28, 0.17, 0.19, head=(0.13, 0.14, 0.12), snout=(0.065, 0.1, 0.06),
         snout_col="#f2f2ee", belly="#f2f2ee", socks="#f2f2ee", ears="point", tail=(0.3, 35), tail_col="#f2f2ee", tail_r=0.025,
         note="black and white collie")
    quad("dog greyhound", "#8a8f94", 0.66, 0.44, 0.13, 0.18, head=(0.085, 0.13, 0.085), snout=(0.05, 0.13, 0.045), tail=(0.38, 60),
         tail_r=0.01, legw=0.02, neck=0.9, extra=lambda b: b.box(M8("#c8102e"), (-0.069, -0.2, 0.53), (0.069, 0.22, 0.627)) or
         b.box(M8("#c8102e"), (-0.062, -0.2, 0.6), (0.062, 0.22, 0.634)) or
         b.box(M8("#101012"), (-0.071, 0.02, 0.436), (0.071, 0.06, 0.629)), note="grey greyhound in a red coat")
    quad("cat ginger", "#d8842a", 0.3, 0.12, 0.09, 0.1, head=(0.085, 0.075, 0.075), snout=(0.04, 0.015, 0.03), snout_col="#f2f2ee",
         ears="point", tail=(0.26, -50), tail_r=0.012, legw=0.014, neck=0.35, belly="#f0d8b0", note="ginger cat")
    quad("cat black white", "#151515", 0.3, 0.12, 0.09, 0.1, head=(0.085, 0.075, 0.075), snout=(0.04, 0.015, 0.03),
         snout_col="#f2f2ee", ears="point", tail=(0.26, -65), tail_r=0.012, legw=0.014, neck=0.35, belly="#f2f2ee", socks="#f2f2ee",
         note="black and white cat")
    quad("urban fox", "#c8551a", 0.48, 0.2, 0.12, 0.14, head=(0.11, 0.1, 0.09), snout=(0.045, 0.1, 0.04), snout_col="#f2f2ee",
         ears="point", ear_col="#151515", tail=(0.38, 20), tail_col="#f2f2ee", tail_r=0.04, legw=0.018, socks="#151515",
         belly="#f2f2ee", neck=0.4, note="red fox with white tail tip")
    quad("police horse", "#4a2a16", 1.5, 0.95, 0.5, 0.52, head=(0.22, 0.3, 0.22), snout=(0.17, 0.3, 0.17), ears="point",
         tail=(0.75, 78), tail_col="#101012", tail_r=0.05, legw=0.06, socks="#f2f2ee", neck=1.25, extra=horse_tack,
         head_extra=horse_head, note="bay horse with saddle and hi-vis police tack, jointed legs/head/tail (no rider)")
    bird("pigeon", "#8a8f98", 0.3, 0.07, head="#5a606a", neck="#4a7a6a", beak="#3a3d40", wing="#a8adb5", tail="#3a3d40",
         leg="#d0506a", legh=0.035, beak_len=0.022, note="feral pigeon, static")
    bird("seagull", "#f2f2ee", 0.48, 0.105, beak="#f2c21b", wing="#9aa0a8", tail="#151515", leg="#e8a8a0", legh=0.07,
         beak_len=0.055, note="herring gull, static")
    bird("crow", "#111114", 0.4, 0.085, beak="#151515", leg="#151515", legh=0.05, beak_len=0.05, note="carrion crow, static")


# ------------------------------------------------------------ pass 2 additions
OVER_R = {"upper arm r": (0, 0, 0), "lower arm r": (90, 0, 0)}
SEAT = {"upper leg l": (90, 0, 0), "upper leg r": (90, 0, 0), "lower leg l": (-90, 0, 0), "lower leg r": (-90, 0, 0)}
ZOMB = {"upper arm l": (80, 0, 0), "upper arm r": (70, 0, 0), "lower arm l": (10, 0, 0), "lower arm r": (20, 0, 0),
        "head": (0, 18, 0), "torso": (8, 0, 0)}


def balaclava(h):
    h.box(BLACK, (-0.1, -0.11, 1.48), (0.1, 0.11, 1.645))
    h.box(BLACK, (-0.1, -0.11, 1.7), (0.1, 0.11, 1.79))
    h.box(BLACK, (-0.1, -0.11, 1.64), (0.1, 0.02, 1.705))
    for x in (-1, 1):
        h.box(BLACK, (x * 0.07, 0.0, 1.64), (x * 0.1, 0.11, 1.705))


def visor(h):
    h.box(mat("#bcd6e2", 0.1), (-0.105, 0.11, 1.56), (0.105, 0.125, 1.74))


def scarf(col):
    def f(h):
        h.box(M8(col), (-0.105, -0.115, 1.47), (0.105, 0.118, 1.6))
    return f


def tricorne(h):
    h.zc(BLACK, 0.19, 1.765, 1.785, segs=3)
    h.zc(BLACK, 0.1, 1.785, 1.85, segs=10)
    h.box(GOLD, (-0.1, 0.09, 1.785), (0.1, 0.1, 1.8))


def sash(col, txt=False):
    def f(t):
        t.M = t.M @ Matrix.Translation((0, 0, 1.25)) @ Matrix.Rotation(math.radians(38), 4, "Y")
        t.box(M8(col), (-0.3, -0.118, -0.035), (0.3, 0.118, 0.035))
    return f


def bump(col):
    def f(t):
        t.sphere(M8(col), 0.15, (0, 0.085, 1.16), (1.05, 0.95, 1.15), u=10, v=7)
    return f


def dots(t):
    for i in range(5):
        for j in range(6):
            x, z = -0.16 + i * 0.08, 1.06 + j * 0.075
            if abs(x) > 0.07:
                t.box(WHITE, (x - 0.012, 0.11, z), (x + 0.012, 0.118, z + 0.024))
                t.box(WHITE, (x - 0.012, -0.118, z), (x + 0.012, -0.11, z + 0.024))


def carbine(t):
    t.box(BLACK, (-0.2, 0.122, 1.16), (0.24, 0.165, 1.22))
    t.box(BLACK, (-0.02, 0.122, 1.06), (0.03, 0.16, 1.17))
    t.box(BLACK, (-0.26, 0.13, 1.12), (-0.2, 0.16, 1.22))


def word(txt, size=0.07, z=1.36, back=True):
    def f(t):
        if back:
            t.text(WHITE, txt, size, (0, -0.124, z), "-y")
        else:
            t.text(WHITE, txt, size, (0, 0.124, z), "+y")
    return f


def rucksack(col):
    def f(t):
        t.box(M8(col), (-0.17, -0.3, 1.02), (0.17, -0.11, 1.56))
        t.box(M8("#2a2a2e"), (-0.14, -0.33, 1.1), (0.14, -0.3, 1.3))
        t.cyl(M8("#5a6a3a"), 0.06, 0.34, (0, -0.2, 1.62), "x", 8)
    return f


def pram(p):
    N = M8("#23324d")
    p.box(N, (-0.2, 0.45, 0.5), (0.2, 1.05, 0.8))
    p.box(N, (-0.205, 0.45, 0.8), (0.205, 0.72, 1.02))
    p.box(M8("#f0cdb4"), (-0.07, 0.78, 0.8), (0.07, 0.92, 0.86))
    p.box(M8("#f2f2ee"), (-0.17, 0.74, 0.78), (0.17, 1.02, 0.81))
    for sx in (-1, 1):
        for y in (0.52, 0.98):
            p.cyl(TYRE, 0.11, 0.03, (sx * 0.23, y, 0.11), "x", 12)
            p.box(GREY, (sx * 0.2 - 0.01, y - 0.01, 0.11), (sx * 0.2 + 0.01, y + 0.01, 0.5))
        p.M = p.M @ Matrix.Translation((sx * 0.2, 0.45, 0.78)) @ Matrix.Rotation(math.radians(-50), 4, "X")
        p.box(GREY, (-0.01, -0.3, -0.01), (0.01, 0, 0.01))
        p.M = Matrix.Diagonal((1, 1, 1, 1)) @ p.M @ Matrix.Rotation(math.radians(50), 4, "X") @ Matrix.Translation((-sx * 0.2, -0.45, -0.78))
    p.box(GREY, (-0.21, 0.24, 0.99), (0.21, 0.27, 1.02))


def scooter(p):
    d = 0.36
    R = M8("#8c1c2c")
    p.box(R, (-0.24, -0.35, d + 0.12), (0.24, 0.75, d + 0.2))
    p.box(BLACK, (-0.22, -0.16, 0.78), (0.22, 0.3, 0.84))
    p.box(BLACK, (-0.22, -0.2, 0.84), (0.22, -0.13, 1.35))
    p.box(DGREY, (-0.03, -0.05, d + 0.2), (0.03, 0.05, 0.78))
    p.box(R, (-0.2, 0.62, d + 0.2), (0.2, 0.75, d + 0.45))
    p.box(DGREY, (-0.025, 0.6, d + 0.4), (0.025, 0.66, 1.3))
    p.box(BLACK, (-0.26, 0.6, 1.27), (0.26, 0.65, 1.31))
    p.box(M8("#3a3d40"), (-0.15, 0.7, 1.0), (0.15, 0.92, 1.2))
    for s in (-1, 1):
        p.cyl(TYRE, 0.13, 0.07, (s * 0.24, -0.25, d + 0.13), "x", 12)
        p.cyl(TYRE, 0.13, 0.07, (s * 0.2, 0.68, d + 0.13), "x", 12)
        p.box(BLACK, (s * 0.24 - 0.02, -0.13, 1.0), (s * 0.24 + 0.02, 0.2, 1.03))


def sleeping_bag(col):
    def f(p):
        p.box(M8(col), (-0.24, -0.02, 0.82), (0.24, 1.0, 1.02))
        p.box(M8("#8a6a3a"), (-0.35, -0.3, 0.83), (0.35, 1.05, 0.845))
        p.box(M8("#3a4a2a"), (0.28, -0.1, 0.845), (0.55, 0.2, 1.15))
        p.zc(WHITE, 0.035, 0.845, 0.94, -0.42, 0.35, 8)
    return f


def kid_on_arm(skin, top, hair):
    def f(t):
        t.box(M8(top), (0.08, 0.1, 1.1), (0.27, 0.27, 1.36))
        t.box(M8(skin), (0.1, 0.1, 1.36), (0.25, 0.26, 1.52))
        t.box(M8(hair), (0.095, 0.095, 1.49), (0.255, 0.265, 1.535))
        t.box(BLACK, (0.13, 0.26, 1.44), (0.15, 0.263, 1.455))
        t.box(BLACK, (0.2, 0.26, 1.44), (0.22, 0.263, 1.455))
        for x in (0.1, 0.2):
            t.box(M8("#2c5a8a"), (x, 0.12, 0.92), (x + 0.06, 0.2, 1.12))
    return f


def float_can(p, sx):
    x = sx * 0.3
    p.box(M8("#e8301a"), (x - 0.05, -0.2, 0.75), (x + 0.05, 0.25, 0.92))


def bat(p, sx):
    x = sx * 0.245
    p.box(M8("#d8c08a"), (x - 0.015, 0.05, 0.1), (x + 0.015, 0.14, 0.68))
    p.zc(BLACK, 0.014, 0.68, 0.92, x, 0.09, 6)


def bell(p, sx):
    x = sx * 0.245
    p.zc(GOLD, 0.02, 0.6, 0.78, x, 0.08, 10, 0.08)
    p.zc(M8("#5a3a1e"), 0.014, 0.78, 0.92, x, 0.08, 6)


def hanky(p, sx):
    x = sx * 0.245
    p.box(WHITE, (x - 0.06, 0.04, 0.62), (x + 0.06, 0.05, 0.82))


def litter_picker(p, sx):
    x = sx * 0.245
    p.zc(GREY, 0.01, 0.05, 0.9, x, 0.075, 6)
    p.box(ORANGE, (x - 0.03, 0.06, 0.0), (x + 0.03, 0.09, 0.07))


def wheelie(p, sx):
    x = sx * 0.5
    G = M8("#2f5a3a")
    p.box(G, (x - 0.2, -0.2, 0.08), (x + 0.2, 0.25, 0.95))
    p.box(M8("#23422a"), (x - 0.21, -0.22, 0.95), (x + 0.21, 0.27, 1.0))
    for s in (-1, 1):
        p.cyl(TYRE, 0.08, 0.03, (x + s * 0.2, -0.2, 0.08), "x", 10)


def kit(num, col="#f2f2ee"):
    return lambda t: t.text(M8(col), num, 0.2, (0, -0.113, 1.27), "-y")


def build_more():
    A = dict(short_sleeves=True)
    # variants on request
    ped("woman open umbrella", S2, "#3a2a1a", "#c8102e", "#23324d", coat="#c8502a", hairstyle="bob", scale=0.96,
        hold_r=umbrella_open("#1d4f9c", "#f2d21b"), pose=OVER_R, note="open umbrella held overhead (forearm posed level)")
    ped("man open umbrella", S6, "#111111", "#f2f2ee", "#2a2a2e", coat="#3a3d40", tie="#1d4f9c", hold_r=umbrella_open(),
        hold_l=briefcase("#101012"), pose=OVER_R, note="commuter with open black umbrella")
    ped("woman sunglasses", S4, "#18120e", "#f2f2ee", "#d8cfa8", "#c9a227", hairstyle="long", glasses="sun", skirt=0.6,
        short_sleeves=True, scale=0.96, hold_l=bags("#e85a8a"), note="sunglasses option")
    # player characters
    ped("player man leather jacket", S2, "#2b2118", "#f2f2ee", "#23324d", "#3a2a1a", coat="#2a1c14", long_coat=False,
        beard="#2b2118", extras={"torso": belt("#101012", CHROME)}, scale=1.01, note="protagonist: leather jacket, jeans")
    ped("player man tracksuit", S6, "#111111", "#1f2a44", "#1f2a44", "#f0f0f0", hairstyle="short", hat="cap", hatc="#101012",
        extras={"torso": stripes("#f2f2ee", 2), **{}}, scale=1.02, build=1.05, note="protagonist: navy tracksuit, cap")
    ped("player woman parka", S5, "#111111", "#d8cfa8", "#101012", "#f0f0f0", coat="#4a5a3a", hairstyle="afro", scale=0.97,
        extras={"torso": lambda t: t.box(M8("#c8a070"), (-0.14, -0.13, 1.42), (0.14, 0.12, 1.5))},
        note="protagonist: olive parka with fur hood trim")
    ped("player woman casual", S1, "#b8421c", "#e8c21b", "#3a4a6a", "#c8102e", hairstyle="ponytail", coat="#2a2a2e",
        long_coat=False, backpack="#5a3a1e", scale=0.96, note="protagonist: bomber jacket, jeans, red trainers")
    # crime
    ped("robber balaclava", S2, "#101012", "#1a1a1e", "#1a1a1e", "#101012", gloves="#101012", hairstyle="bald",
        extras={"head": balaclava}, hold_r=bags("#101012", "#3a3d40"), build=1.08, note="balaclava, black kit, duffel bag")
    ped("hoodie scarf", S5, "#111111", "#3a3d40", "#2a2a2e", "#f0f0f0", hat="hood", extras={"head": scarf("#8c1c2c")},
        note="hood up, scarf over lower face")
    ped("bouncer", S7, "#111111", "#101012", "#101012", coat="#101012", hairstyle="bald", build=1.3, scale=1.06, beard="#111111",
        extras={"torso": lambda t: t.box(HV_Y, (0.07, 0.116, 1.3), (0.15, 0.124, 1.42)),
                "upper arm l": lambda p: p.box(HV_Y, (-0.293, -0.053, 1.25), (-0.197, 0.053, 1.33))},
        note="door supervisor, black coat, licence armband")
    ped("loan shark", S1, "#8a8f94", "#5a1c1c", "#3a3d40", "#3a2a1a", coat="#b8864a", build=1.2, glasses="sun",
        extras={"torso": lambda t: t.box(M8("#f0e6d0"), (-0.2, -0.12, 1.4), (0.2, 0.123, 1.49))}, hold_r=phone,
        note="sheepskin coat with cream collar")
    ped("getaway driver", S3, "#18120e", "#2a2a2e", "#23324d", gloves="#3a2a1a", hat="cap", hatc="#3a3d40", glasses="sun",
        coat="#3a3d40", long_coat=False, note="driving gloves, cap, shades")
    # law
    ped("firearms officer", S2, "#3a2a1a", "#11131c", "#11131c", "#101012", hat="hardhat", hatc="#11131c", vest="#1a1c26",
        gloves="#101012", boots="#101012", build=1.1, scale=1.03, extras={"torso": multi(carbine, word("POLICE", 0.075))},
        note="armed police, dark kit, ballistic helmet, carbine slung on chest")
    ped("riot police", S4, "#111111", "#11131c", "#11131c", "#101012", hat="hardhat", hatc="#11131c", vest="#1a1c26",
        gloves="#101012", boots="#101012", build=1.12, scale=1.03, hold_l=shield, hold_r=stick("#101012"),
        extras={"head": visor, "torso": word("POLICE", 0.075)}, note="public order kit, visor, clear shield, baton")
    ped("detective", S5, "#111111", "#f2f2ee", "#3a3d40", coat="#b89a6a", tie="#23324d", hat="bowler", hatc="#5a4a35",
        extras={"torso": belt("#8a7248")}, hold_r=clipboard, note="trench coat and hat")
    ped("security guard", S6, "#111111", "#f2f2ee", "#101012", hat="policecap", hatc="#101012", tie="#101012", build=1.15,
        vest="#101012", extras={"torso": multi(radio, word("SECURITY", 0.055))}, note="white shirt, black vest")
    cam = {"torso": multi(belt("#5a4a2a"), lambda t: [t.box(M8(c), (x, -0.113, z), (x + 0.12, 0.113, z + 0.09))
                                                       for c, x, z in (("#5a4a2a", -0.19, 1.1), ("#2a3a1c", 0.02, 1.2),
                                                                       ("#5a4a2a", -0.1, 1.32), ("#2a3a1c", -0.19, 1.38))])}
    for side, sg in (("l", -1), ("r", 1)):
        a, b = sorted((sg * 0.015, sg * 0.165))
        cam[f"upper leg {side}"] = lambda p, a=a, b=b: [p.box(M8(c), (a - 0.002, -0.087, z), (b + 0.002, 0.087, z + 0.1))
                                                        for c, z in (("#5a4a2a", 0.55), ("#2a3a1c", 0.75))]
    ped("soldier", S3, "#18120e", "#4a5a35", "#4a5a35", "#3a2a1a", hat="hardhat", hatc="#4a5a35", boots="#3a2a1a",
        extras=cam, backpack="#3a4a2a", build=1.08, note="camouflage fatigues, helmet (unarmed)")
    ped("prison officer", S2, "#7a3b1c", "#f2f2ee", "#101012", tie="#101012", hairstyle="bun", **A, scale=0.97,
        extras={"torso": multi(belt(), radio, lambda t: t.box(BLACK, (-0.235, -0.086, 1.44), (0.235, 0.086, 1.485)))},
        note="white shirt, epaulettes, key belt")
    ped("judge", S6, "#e8e6dc", "#f2f2ee", "#101012", coat="#a01c2c", hairstyle="wig", glasses=True, scale=0.97,
        extras={"torso": multi(gown_bands, lambda t: t.box(WHITE, (-0.2, -0.12, 1.4), (0.2, 0.1, 1.49)))},
        note="red robe, wig")
    # trades
    ped("mechanic", S4, "#111111", "#23324d", "#23324d", "#101012", boots="#101012", **A,
        extras={"torso": lambda t: t.box(M8("#888888"), (-0.15, 0.11, 1.3), (-0.05, 0.118, 1.36))},
        hold_r=box_item("#8a8f94", (-0.01, 0.05, 0.6), (0.01, 0.08, 0.9)), note="navy overalls, spanner")
    ped("plumber", S1, "#8a6a4a", "#1d4f9c", "#3a3d40", "#5a3a1e", build=1.2, beard="#8a6a4a", **A,
        hold_r=box_item("#c8102e", (-0.05, -0.18, 0.5), (0.05, 0.18, 0.76)), extras={"torso": belt("#5a3a1e")},
        note="blue polo, toolbox")
    ped("electrician", S5, "#111111", "#3a3d40", "#2a2a2e", "#5a3a1e", hat="hardhat", hatc="#f2f2ee", hivis="yellow",
        hairstyle="ponytail", scale=0.96, hold_r=box_item("#f2d21b", (-0.05, -0.16, 0.52), (0.05, 0.16, 0.76)),
        extras={"torso": belt("#5a3a1e")}, note="hi-vis, yellow tool case")
    ped("window cleaner", S2, "#c9a227", "#2c7a7b", "#3a4a6a", "#f0f0f0", **A, hold_r=ladder, hold_l=bucket,
        note="ladder and bucket")
    ped("bin collector", S6, "#111111", "#ff7a1a", "#3a3d40", "#101012", hivis="orange", bands=True, gloves="#2a2a2e",
        boots="#101012", build=1.1, hold_r=wheelie, note="refuse collector with wheelie bin")
    ped("street sweeper", S3, "#bbbbbb", "#d8f01a", "#3a3d40", "#101012", hivis="yellow", hat="cap", hatc="#3a3d40",
        hold_r=broom, hold_l=litter_picker, note="broom and litter picker")
    ped("gardener", S1, "#d8d8d8", "#7a9a6a", "#5a4a35", "#2f4a2a", hat="sunhat", hairstyle="bob", apron="#3a5a3a",
        boots="#2f4a2a", gloves="#c8a040", scale=0.93, hold_r=box_item("#3a3d40", (-0.01, 0.05, 0.5), (0.01, 0.09, 0.82)),
        hold_l=bucket, note="older woman, sun hat, trowel")
    ped("shop assistant", S5, "#111111", "#1f6b3a", "#101012", hat="hijab", hatc="#101012", scale=0.95,
        extras={"torso": badge("#f2f2ee")}, vest="#2a8a4a", note="green uniform tabard, name badge")
    ped("barista", S3, "#3a2a1a", "#101012", "#3a3d40", apron="#5a3a1e", hairstyle="bun", beard="#3a2a1a", **A,
        hold_r=lambda p, s: p.zc(WHITE, 0.035, 0.9, 1.02, s * 0.245, 0.085, 8), note="brown apron, takeaway cup")
    ped("bartender", S1, "#111111", "#101012", "#101012", hairstyle="bob", **A, scale=0.96, apron="#3a3d40", hold_r=pint,
        extras={"upper arm r": lambda p: p.box(M8("#1d4f9c"), (0.197, -0.053, 1.25), (0.293, 0.053, 1.33))},
        note="black tee, tattoo sleeve band, pint")
    ped("hairdresser", S6, "#c2185b", "#101012", "#101012", hairstyle="afro", apron="#101012", **A, scale=0.95,
        hold_r=box_item("#d5d8dc", (-0.006, 0.05, 0.9), (0.006, 0.09, 1.02)), note="pink hair, scissors")
    ped("estate agent", S2, "#6a4a2a", "#f2f2ee", "#23324d", "#5a3a1e", coat="#23324d", long_coat=False, tie="#e85a8a",
        hold_r=clipboard, hold_l=phone, note="sharp navy suit, clipboard")
    ped("teacher", S7, "#111111", "#8a5a8a", "#3a3d40", skirt=0.4, hairstyle="bun", glasses=True, scale=0.95,
        coat="#6a7a8a", long_coat=False, hold_l=bags("#5a3a1e"), extras={"torso": badge("#c8102e")}, note="cardigan, lanyard, book bag")
    # sport and leisure
    ped("lifeguard", S3, "#c9a227", "#f2d21b", "#c8102e", S3, shorts=True, **A, hairstyle="ponytail", hold_r=float_can,
        extras={"torso": word("LIFEGUARD", 0.05)}, scale=0.97, note="yellow top, red shorts, rescue float, barefoot")
    ped("swimmer", S6, "#111111", S6, "#1d4f9c", S6, shorts=True, **A, hairstyle="bald", glasses="sun", build=1.05,
        extras={"head": lambda h: h.sphere(M8("#f2f2ee"), 0.108, (0, 0, 1.72), (1, 1.05, 0.8), u=10, v=6)},
        note="swim cap, goggles, trunks, barefoot")
    ped("surfer", S2, "#d8b46a", "#101012", "#101012", S2, hairstyle="long", extras={"torso": stripes("#19b5a5", 2)},
        hold_r=surfboard(), note="wetsuit, surfboard under arm")
    ped("hiker", S4, "#3a2a1a", "#e8501a", "#5a5a4a", "#5a3a1e", hat="bobble", hatc="#1d4f9c", boots="#5a3a1e", shorts=True,
        coat="#e8501a", long_coat=False, extras={"torso": rucksack("#2c5a8a")}, hold_r=stick("#8a8f94"), hold_l=stick("#8a8f94"),
        note="rucksack with bedroll, two trekking poles")
    ped("angler", S5, "#bbbbbb", "#5a6a4a", "#5a5a4a", "#2f4a2a", hat="sunhat", hatc="#6a7a4a", vest="#7a7a5a", boots="#2f4a2a",
        beard="#bbbbbb", hold_r=rod, hold_l=box_item("#3a5a3a", (-0.05, -0.15, 0.55), (0.05, 0.15, 0.76)), note="coarse angler, tackle box")
    ped("golfer", S1, "#d8d8d8", "#e85a8a", "#d8cfa8", "#f2f2ee", hat="flatcap", hatc="#f2f2ee", **A, build=1.15, hold_r=club,
        gloves=None, extras=tartan("#b8a878", "#c8102e"), note="polo, check trousers, club")
    ped("cricketer", S4, "#111111", "#f4f2e6", "#f4f2e6", "#f2f2ee", hat="cap", hatc="#1f4a2a", hold_r=bat,
        extras={"torso": lambda t: t.box(M8("#1f4a2a"), (-0.07, 0.108, 1.4), (0.07, 0.115, 1.43)),
                "lower leg l": lambda p: p.box(WHITE, (-0.16, 0.0, 0.07), (-0.02, 0.09, 0.56)),
                "lower leg r": lambda p: p.box(WHITE, (0.02, 0.0, 0.07), (0.16, 0.09, 0.56))}, note="whites, pads, bat")
    ped("rugby player", S2, "#6a4a2a", "#1f6b3a", "#101012", "#101012", shorts=True, **A, build=1.3, scale=1.04,
        hold_r=ball("#f2f2ee", 0.09, (1, 1.6, 1)), extras={"torso": multi(kit("8"), lambda t: [t.box(WHITE, (-0.193, -0.113, z), (0.193, 0.113, z + 0.05)) for z in (1.1, 1.25)])},
        boots="#f2f2ee", note="hooped green shirt, ball")
    ped("footballer red", S6, "#111111", "#d0202a", "#f2f2ee", "#101012", shorts=True, **A, boots="#d0202a",
        extras={"torso": kit("7")}, hold_r=ball("#f2f2ee", 0.1), note="generic red and white kit, ball")
    ped("footballer blue", S1, "#c9a227", "#1d4f9c", "#1d4f9c", "#f2d21b", shorts=True, **A, boots="#f2f2ee",
        hairstyle="ponytail", scale=0.96, extras={"torso": kit("11", "#f2d21b")}, note="generic blue kit, women's game")
    ped("referee", S3, "#18120e", "#101012", "#101012", "#101012", shorts=True, **A, boots="#101012",
        extras={"torso": badge("#f2d21b")}, hold_r=box_item("#f2d21b", (-0.005, 0.045, 0.82), (0.005, 0.11, 0.96)),
        note="black kit, yellow card")
    ped("morris dancer", S1, "#8a6a4a", "#f2f2ee", "#f2f2ee", "#101012", hat="sunhat", hatc="#e6d6a8", beard="#8a6a4a",
        hold_r=hanky, hold_l=hanky, build=1.1,
        extras={"torso": multi(sash("#c8102e"), lambda t: (setattr(t, "M", t.M @ Matrix.Translation((0, 0, 1.25)) @ Matrix.Rotation(math.radians(-38), 4, "Y")),
                                                          t.box(M8("#1f6b3a"), (-0.3, -0.119, -0.035), (0.3, 0.119, 0.035)))),
                "lower leg l": lambda p: p.box(GOLD, (-0.158, -0.076, 0.4), (-0.022, 0.076, 0.45)),
                "lower leg r": lambda p: p.box(GOLD, (0.022, -0.076, 0.4), (0.158, 0.076, 0.45))},
        note="whites, crossed baldrics, bell pads, hankies")
    ped("town crier", S2, "#d8d8d8", "#f2f2ee", "#101012", coat="#c8102e", build=1.25, beard="#d8d8d8", hold_r=bell,
        extras={"head": tricorne, "torso": lambda t: [t.box(GOLD, (x, 0.115, 1.03), (x + 0.02, 0.122, 1.48)) for x in (-0.09, 0.07)]},
        hold_l=box_item("#f0e6c8", (-0.01, 0.045, 0.6), (0.01, 0.12, 0.9)), note="red coat, tricorne, bell and scroll")
    ped("pearly king", S5, "#bbbbbb", "#101012", "#101012", coat="#101012", long_coat=False, hat="flatcap", hatc="#101012",
        extras={"torso": dots, "head": lambda h: [h.box(WHITE, (x, 0.11, 1.76), (x + 0.02, 0.114, 1.78)) for x in (-0.08, -0.03, 0.02, 0.07)]},
        note="generic pearly suit covered in buttons")
    ped("yeoman warder", S1, "#8a8f94", "#a01c2c", "#a01c2c", "#101012", coat="#a01c2c", hat="bowler", hatc="#11131c",
        beard="#8a8f94", build=1.15, hold_r=stick("#101012"),
        extras={"torso": multi(belt("#101012"), lambda t: [t.box(GOLD, (-0.197, -0.117, z), (0.197, 0.117, z + 0.02)) for z in (1.12, 1.44)]),
                "pelvis": lambda p: p.box(GOLD, (-0.197, -0.117, 0.6), (0.197, 0.117, 0.63))},
        note="generic beefeater-style red and gold tunic")
    ped("victorian lady", S3, "#3a2a1a", "#5a2a5a", "#5a2a5a", "#101012", skirt=0.04, hat="sunhat", hatc="#5a2a5a",
        hairstyle="bun", scale=0.95, extras={"torso": lambda t: t.box(M8("#f0e6d0"), (-0.06, 0.108, 1.36), (0.06, 0.118, 1.48))},
        hold_r=umbrella("#f0e6d0"), note="re-enactor in crinoline gown with parasol")
    ped("festival goer", S2, "#e85a8a", "#f2d21b", "#3a6ab0", "#c8102e", shorts=True, **A, boots="#c8102e", hairstyle="pigtails",
        glasses="sun", backpack="#7a5a8a", scale=0.95, extras={"lower arm r": lambda p: p.box(M8("#19b5a5"), (0.203, -0.047, 0.92), (0.287, 0.047, 0.95))},
        note="wellies, shorts, wristband")
    ped("clubber", S6, "#111111", "#c2185b", "#101012", "#f2f2ee", skirt=0.62, **A, hairstyle="long", scale=0.96,
        extras={"torso": lambda t: [t.box(SILVER, (-0.193, -0.113, z), (0.193, 0.113, z + 0.02)) for z in (1.1, 1.2, 1.3)]},
        hold_r=phone, note="night out, sparkly top")
    ped("hen party", S1, "#c9a227", "#f2f2ee", "#e85a8a", "#e85a8a", skirt=0.6, **A, hairstyle="long", hat="veil", scale=0.95,
        extras={"torso": sash("#e85a8a")}, hold_r=pint, note="pink sash and veil")
    ped("stag do", S3, "#3a2a1a", "#f2d21b", "#f2d21b", "#101012", build=1.15, hat="hood", hatc="#f2d21b", hold_r=pint,
        extras={"torso": lambda t: t.box(M8("#f0e6c8"), (-0.1, 0.11, 1.08), (0.1, 0.118, 1.4)),
                "head": lambda h: [h.sphere(M8("#f2d21b"), 0.035, (x * 0.08, 0, 1.82), u=6, v=4) for x in (-1, 1)]},
        note="fancy-dress onesie with ears")
    # families and later life
    ped("mum with pram", S5, "#111111", "#c8502a", "#23324d", "#f0f0f0", hairstyle="bun", coat="#6a7a8a", long_coat=False,
        scale=0.96, extras={"pelvis": pram}, pose={"upper arm l": (25, 0, 0), "upper arm r": (25, 0, 0),
                                                  "lower arm l": (45, 0, 0), "lower arm r": (45, 0, 0)},
        note="pushing a pram (pram is part of the root mesh)")
    ped("dad with toddler", S2, "#3a2a1a", "#3a6a4a", "#3a4a6a", "#5a3a1e", beard="#3a2a1a", glasses=True,
        extras={"torso": kid_on_arm(S2, "#f2d21b", "#6a4a2a")}, pose={"upper arm r": (25, 0, 0), "lower arm r": (75, 0, 0)},
        backpack="#3a3d40", note="carrying a toddler on one arm")
    ped("pregnant woman", S4, "#18120e", "#7fb8a8", "#23324d", "#f0f0f0", hairstyle="long", scale=0.95,
        extras={"torso": bump("#7fb8a8")}, hold_l=bags("#f2f2ee"), note="expectant mother")
    ped("elderly woman", S6, "#d8d8d8", "#8a5a8a", "#5a4a5a", "#3a2a1a", coat="#a03a5a", skirt=0.4, hairstyle="bun",
        hat="bowler", hatc="#a03a5a", glasses=True, scale=0.9, hold_l=bags("#101012"), note="elderly couple 1/2: Sunday best coat and hat")
    ped("elderly man", S6, "#d8d8d8", "#f2f2ee", "#5a5346", "#3a2a1a", coat="#5a5346", long_coat=False, tie="#8c1c2c",
        hat="flatcap", hatc="#3a3d40", glasses=True, scale=0.93, hold_r=stick(), note="elderly couple 2/2: suit, cap, stick")
    ped("mobility scooter user", S1, "#d8d8d8", "#3a6a8a", "#5a5346", "#3a2a1a", hat="flatcap", glasses=True, build=1.15,
        drop=0.36, extras={"pelvis": scooter}, pose={**SEAT, "upper arm l": (40, 0, 0), "upper arm r": (40, 0, 0),
                                                    "lower arm l": (40, 0, 0), "lower arm r": (40, 0, 0)},
        note="static seated on a mobility scooter (scooter in root mesh)")
    ped("rough sleeper", S2, "#5a4a3a", "#5a5a4a", "#3a3d40", "#3a2a1a", hat="bobble", hatc="#3a4a6a", beard="#5a4a3a",
        coat="#4a4a3a", long_coat=False, drop=0.8, extras={"pelvis": sleeping_bag("#2c5a8a")},
        pose={"upper leg l": (90, 0, 0), "upper leg r": (90, 0, 0), "lower arm l": (30, 0, 0), "lower arm r": (30, 0, 0)},
        note="static, sitting up in a sleeping bag on cardboard with rucksack and cup")
    St = "#b8bcc2"
    ped("living statue", St, St, St, St, St, coat=St, hat="tophat", hatc=St, gloves=St, hold_r=stick(St),
        extras={"pelvis": lambda p: p.box(M8("#3a3d40"), (-0.3, -0.25, -0.25), (0.3, 0.25, 0.0))}, drop=-0.25,
        pose={"upper arm l": (0, 0, -35), "lower arm l": (60, 0, 0)}, note="street performer painted silver on a plinth")
    ped("charity collector", S5, "#111111", "#19b5a5", "#3a3d40", "#f0f0f0", hairstyle="afro", vest="#e8301a", scale=0.96,
        hold_r=bucket, hold_l=clipboard, extras={"torso": sash("#f2f2ee")}, note="tabard, collection bucket")
    Z = {"torso": lambda t: [t.box(M8("#5a1414"), (x, 0.11, z), (x + 0.09, 0.118, z + 0.12)) for x, z in ((-0.15, 1.1), (0.04, 1.28))]}
    ped("zombie man", "#8fa88a", "#3a3a30", "#6a6f78", "#3a3d40", "#3a2a1a", **A, extras=Z, pose=ZOMB, tie="#5a1414",
        note="game mode: shambling pose, torn office clothes")
    ped("zombie woman", "#9ab0a0", "#5a5a50", "#7a8a9a", "#4a4a5a", "#2a2a2e", hairstyle="long", skirt=0.5, extras=Z,
        pose={**ZOMB, "head": (0, -15, 0)}, scale=0.95, note="game mode: shambling pose")


def rider(top, bottom, skin, helm, hv=False):
    def f(b):
        zt = 1.47
        T, B_, S_ = M8(top), M8(bottom), M8(skin)
        b.box(B_, (-0.18, -0.1, zt + 0.05), (0.18, 0.14, zt + 0.25))
        for s in (-1, 1):
            a, c = sorted((s * 0.17, s * 0.32))
            b.box(B_, (a, -0.02, zt - 0.08), (c, 0.3, zt + 0.2))
            a, c = sorted((s * 0.25, s * 0.37))
            b.box(B_, (a, 0.12, zt - 0.5), (c, 0.27, zt - 0.05))
            b.box(BLACK, (a - 0.005, 0.1, zt - 0.62), (c + 0.005, 0.36, zt - 0.3))
            a, c = sorted((s * 0.2, s * 0.29))
            b.box(T, (a, -0.05, zt + 0.42), (c, 0.06, zt + 0.7))
            b.box(T, (a, 0.0, zt + 0.36), (c, 0.32, zt + 0.46))
            b.box(BLACK, (a + 0.01, 0.32, zt + 0.36), (c - 0.01, 0.4, zt + 0.45))
            b.box(M8("#2a1a10"), (s * 0.24 - 0.006, 0.4, zt + 0.3), (s * 0.24 + 0.006, 0.95, zt + 0.42))
        b.box(T, (-0.19, -0.11, zt + 0.22), (0.19, 0.11, zt + 0.72))
        if hv:
            b.box(HV_Y, (-0.197, -0.117, zt + 0.26), (0.197, 0.117, zt + 0.7))
            b.box(SILVER, (-0.2, -0.12, zt + 0.4), (0.2, 0.12, zt + 0.445))
            b.text(BLACK, "POLICE", 0.07, (0, -0.121, zt + 0.56), "-y")
        b.box(S_, (-0.05, -0.05, zt + 0.7), (0.05, 0.05, zt + 0.76))
        b.box(S_, (-0.095, -0.105, zt + 0.75), (0.095, 0.105, zt + 0.99))
        for x in (-0.04, 0.04):
            b.box(BLACK, (x - 0.014, 0.105, zt + 0.885), (x + 0.014, 0.108, zt + 0.905))
        b.sphere(M8(helm, 0.4), 0.125, (0, 0, zt + 0.98), (1, 1.05, 0.75), u=10, v=6)
        b.box(M8(helm, 0.4), (-0.1, 0.08, zt + 0.97), (0.1, 0.19, zt + 0.99))
    return f


def pom(col, r):
    def f(h, hy, hz):
        h.sphere(M8(col, 0.9), r, (0, hy - 0.01, hz + r * 0.9), u=8, v=6)
    return f


def build_more_animals():
    HK = dict(head=(0.22, 0.3, 0.22), snout=(0.17, 0.3, 0.17), ears="point", tail_r=0.05, legw=0.06, neck=1.25)
    quad("police horse mounted", "#4a2a16", 1.5, 0.95, 0.5, 0.52, tail=(0.75, 78), tail_col="#101012", socks="#f2f2ee",
         extra=multi(horse_tack, rider("#11131c", "#11131c", S2, "#11131c", hv=True)), head_extra=horse_head, **HK,
         note="static extra: police horse with mounted officer in hi-vis (rider in root mesh)")
    quad("horse with rider", "#8a8f94", 1.5, 0.95, 0.5, 0.52, tail=(0.75, 78), tail_col="#d8d8d8",
         extra=multi(lambda b: b.box(M8("#2a1a10"), (-0.2, -0.15, 1.47), (0.2, 0.3, 1.53)), rider("#8c1c2c", "#d8cfa8", S5, "#101012")),
         **HK, note="grey horse with leisure rider in riding hat (rider in root mesh)")
    quad("dog bulldog", "#e8dcc8", 0.42, 0.14, 0.24, 0.2, head=(0.19, 0.14, 0.16), snout=(0.13, 0.04, 0.09), snout_col="#b88a5a",
         tail=(0.05, 20), legw=0.035, neck=0.3, belly="#f2f2ee", extra=lambda b: b.box(M8("#b88a5a", 0.9), (-0.121, -0.1, 0.25), (0.121, 0.08, 0.342)),
         note="white and fawn bulldog, stocky")
    quad("dog poodle", "#f4f0e6", 0.42, 0.3, 0.13, 0.16, head=(0.1, 0.11, 0.1), snout=(0.045, 0.09, 0.04), tail=(0.12, -60),
         tail_r=0.012, legw=0.02, neck=0.8, head_extra=pom("#f4f0e6", 0.07),
         extra=lambda b: [b.sphere(M8("#f4f0e6", 0.9), 0.11, (0, 0.1, 0.4), (1, 1.5, 1), u=8, v=6)] +
         [b.sphere(M8("#f4f0e6", 0.9), 0.04, (sx * 0.045, y, 0.07), u=6, v=4) for sx in (-1, 1) for y in (-0.185, 0.185)],
         note="white poodle with pom-poms")
    quad("dog husky", "#6a7078", 0.6, 0.3, 0.19, 0.21, head=(0.14, 0.14, 0.13), snout=(0.07, 0.1, 0.065), snout_col="#f2f2ee",
         belly="#f2f2ee", socks="#f2f2ee", ears="point", tail=(0.3, -50), tail_col="#f2f2ee", tail_r=0.035, note="grey and white husky")
    quad("dog pug", "#d8b888", 0.3, 0.11, 0.15, 0.14, head=(0.12, 0.1, 0.11), snout=(0.08, 0.025, 0.06), snout_col="#1a1a1a",
         ear_col="#1a1a1a", tail=(0.06, -70), legw=0.022, neck=0.35, note="fawn pug with black mask")
    quad("dog corgi", "#d88a3a", 0.44, 0.08, 0.15, 0.15, head=(0.11, 0.1, 0.1), snout=(0.055, 0.08, 0.05), snout_col="#f2f2ee",
         belly="#f2f2ee", socks="#f2f2ee", ears="point", tail=(0.05, 10), legw=0.024, neck=0.5, note="corgi, short legs, big ears")
    quad("kitten", "#8a8f94", 0.17, 0.06, 0.06, 0.065, head=(0.07, 0.06, 0.06), snout=(0.03, 0.01, 0.022), snout_col="#f2f2ee",
         ears="point", tail=(0.13, -70), tail_r=0.008, legw=0.01, neck=0.35, socks="#f2f2ee", note="grey kitten")
    quad("rat", "#5a5048", 0.14, 0.02, 0.05, 0.05, head=(0.04, 0.04, 0.04), snout=(0.022, 0.03, 0.022), snout_col="#d8a0a0",
         ears="point", ear_col="#d8a0a0", tail=(0.16, 5), tail_col="#d8a0a0", tail_r=0.005, legw=0.007, neck=0.1, note="brown rat")
    bird("seagull flying", "#f2f2ee", 0.48, 0.105, beak="#f2c21b", wing="#9aa0a8", tail="#151515", beak_len=0.055, fly=0.62,
         note="herring gull, wings spread (origin on ground, body 1 m up: place by root)")
    bird("pigeon flying", "#8a8f98", 0.3, 0.07, head="#5a606a", neck="#4a7a6a", beak="#3a3d40", wing="#a8adb5", tail="#3a3d40",
         beak_len=0.022, fly=0.32, note="feral pigeon, wings spread")
    bird("swan", "#f6f6f2", 1.0, 0.24, beak="#e8701a", leg="#2a2a2e", legh=0.03, beak_len=0.09, longneck=0.42,
         note="mute swan, static")



build_people2()
build_more()
build_animals()
build_more_animals()
finish_pack("people2")
