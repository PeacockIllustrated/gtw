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
    p.box(BLACK, (x - 0.15, 0.048, 2.15), (x + 0.15, 0.092, 2.21))
    p.text(mat("#f5cf1b", 0.5), "STOP", 0.07, (x, 0.094, 2.18), "+y")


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
    p.zc(M8("#2a2a2e"), 0.012, 0.05, 2.3, x, 0.07, 6, 0.004)
    p.cyl(CHROME, 0.035, 0.03, (x + sx * 0.03, 0.07, 0.98), "x", 8)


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
    if glasses:
        G = BLACK if glasses is True else M8(glasses)
        for x in (-0.045, 0.045):
            h.box(G, (x - 0.033, 0.108, 1.64), (x + 0.033, 0.114, 1.69))
        h.box(G, (-0.1, -0.02, 1.665), (0.1, 0.11, 1.675))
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
        la.box(hand, (x0 + 0.01, -0.045, 0.8), (x1 - 0.01, 0.045, 0.9))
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
        boots="#101012", extras={"torso": lambda t: [t.box(CHROME, (x, 0.122, 1.4), (x + 0.02, 0.128, 1.42)) for x in (-0.15, -0.1, 0.08, 0.13)]},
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
        glasses="#101012", extras={"torso": stripes("#101012", 2)}, note="helmet and lycra")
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
         neck=None, note=""):
    """Static low-poly bird standing on the ground, facing +Y."""
    Bc = M8(body, 0.9)
    p = Part(name, (0, 0, 0))
    zc_ = legh + r
    p.sphere(Bc, r, (0, 0, zc_), (0.85, L / (2 * r), 0.9), u=8, v=6)
    Hc = M8(head, 0.9) if head else Bc
    hr = r * 0.55
    hy, hz = L * 0.42, zc_ + r * 0.95
    if neck:
        p.sphere(M8(neck, 0.9), r * 0.6, (0, L * 0.3, zc_ + r * 0.5), (0.9, 0.9, 1.1), u=8, v=5)
    p.sphere(Hc, hr, (0, hy, hz), u=8, v=6)
    p.cyl(M8(beak), hr * 0.35, beak_len, (0, hy + hr + beak_len * 0.4, hz - hr * 0.1), "y", 6, 0.002)
    for s in (-1, 1):
        p.box(BLACK, (s * hr * 0.8 - 0.003, hy + hr * 0.3, hz + hr * 0.1), (s * hr * 0.8 + 0.003, hy + hr * 0.3 + 0.008, hz + hr * 0.1 + 0.008))
        Wc = M8(wing, 0.9) if wing else Bc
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
         tail_r=0.01, legw=0.02, neck=0.9, extra=lambda b: b.box(M8("#c8102e"), (-0.07, -0.25, 0.44 + 0.03), (0.07, 0.25, 0.44 + 0.185)) or
         b.box(M8("#c8102e"), (-0.069, -0.25, 0.47), (0.069, 0.25, 0.625)), note="grey greyhound in a red coat")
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


build_people2()
build_animals()
finish_pack("people2")
