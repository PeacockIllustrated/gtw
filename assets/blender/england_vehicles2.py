import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from england_pack import *

# More vehicles for the England pack. Generic designs, no real brands.
CAT = "vehicles2"
I4 = Matrix.Identity(4)
CREAM = mat("#efe6c8", 0.5)
PINK = mat("#f29ab8", 0.5)
BLUEL = mat("#1a4dff", 0.2, emit=1.5)
HIVIS = mat("#d8e61a", 0.5)
SILVER = mat("#aeb4ba", 0.35, 0.7)
RUST = mat("#8a4a22", 0.9)
SEAT = mat("#2a2420", 0.8)
NAVY = mat("#14264a", 0.5)
DGREEN = mat("#16402a", 0.5)
TAN = mat("#b08a5a", 0.8)


def P_(hexs):
    return mat(hexs, 0.3, 0.4)


def tube(b, m, r, p0, p1, segs=8):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    old = b.M
    b.M = old @ Matrix.Translation((p0 + p1) / 2) @ q
    b.cyl(m, r, d.length, (0, 0, 0), "z", segs)
    b.M = old


def wh(name, tag, r, w, pos, root):
    return wheel(f"{name} wheel {tag}", r, w, pos, root)


def axles(name, root, r, w, hw, ys, tags=None):
    out = []
    tags = tags or ["f", "r", "r2", "r3", "r4", "r5"]
    for t, y in zip(tags, ys):
        out.append(wh(name, t + "l", r, w, (-hw, y, r), root))
        out.append(wh(name, t + "r", r, w, (hw, y, r), root))
    return out


def car2(name, *a, **k):
    car(name, *a, **k)
    ASSETS[-1] = (CAT,) + ASSETS[-1][1:]


def side_text(b, m, txt, size, x, y, z):
    b.text(m, txt, size, (x + 0.008, y, z), "+x")
    b.text(m, txt, size, (-x - 0.008, y, z), "-x")


def plan(b, m, pts, z0, z1):
    """Extrude an (x, y) plan outline from z0 to z1."""
    old = b.M
    b.M = old @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    b.prism(m, pts, z0, z1, "y")
    b.M = old


# ------------------------------------------------------------ lorries
def cab(b, P, yf, clen, W, z0, H, plate=True):
    hw = W / 2
    zs = z0 + 0.95
    b.prism(P, [(yf, z0), (yf, zs), (yf - 0.22, H), (yf - clen, H), (yf - clen, z0)], -hw, hw)
    sl = lambda z: yf - 0.22 * (z - zs) / (H - zs)
    za, zb = zs + 0.06, min(H - 0.12, zs + 1.0)
    b.prism(GLASS, [(sl(za) + 0.012, za), (sl(zb) + 0.012, zb), (sl(zb) - 0.01, zb), (sl(za) - 0.01, za)], -hw + 0.08, hw - 0.08)
    for sx in (-1, 1):
        b.box(GLASS, (sx * hw - 0.006, max(yf - clen + 0.35, yf - 1.5), zs + 0.05), (sx * hw + 0.006, yf - 0.4, min(H - 0.15, zs + 0.95)))
        b.box(TRIM, (sx * hw - 0.003, yf - clen + 0.3, z0 + 0.1), (sx * hw + 0.004, yf - clen + 0.31, H - 0.1))
        b.box(HEAD, (sx * (hw - 0.4), yf - 0.02, z0 + 0.2), (sx * (hw - 0.08), yf + 0.012, z0 + 0.36))
        b.box(AMBER, (sx * (hw - 0.08), yf - 0.02, z0 + 0.2), (sx * (hw - 0.01), yf + 0.012, z0 + 0.36))
        b.box(TRIM, (sx * (hw + 0.02), yf - 0.5, zs + 0.2), (sx * (hw + 0.2), yf - 0.42, zs + 0.6))
    b.box(TRIM, (-hw - 0.01, yf - 0.1, z0 - 0.12), (hw + 0.01, yf + 0.04, z0 + 0.12))
    b.box(TRIM, (-hw + 0.45, yf - 0.02, z0 + 0.45), (hw - 0.45, yf + 0.012, z0 + 0.85))
    if plate:
        b.box(PLATE_W, (-0.26, yf + 0.03, z0 - 0.06), (0.26, yf + 0.046, z0 + 0.05))


def rear_lights(b, hw, yr, z):
    for sx in (-1, 1):
        b.box(TAIL, (sx * (hw - 0.3), yr - 0.012, z), (sx * (hw - 0.05), yr + 0.02, z + 0.14))
        b.box(AMBER, (sx * (hw - 0.3), yr - 0.012, z + 0.14), (sx * (hw - 0.05), yr + 0.02, z + 0.2))
    b.box(PLATE_Y, (-0.26, yr - 0.016, z), (0.26, yr + 0.01, z + 0.11))


def lorry(name, L, W, paint, body, *, cabH=2.6, clen=1.9, r=0.48, rear=(1.3,), note="", z0=0.55):
    b = Part(name)
    P = P_(paint)
    hw = W / 2
    yf, yr = L / 2, -L / 2
    cab(b, P, yf, clen, W, z0, cabH)
    b.box(DGREY, (-0.45, yr + 0.05, z0), (0.45, yf - clen, z0 + 0.35))
    rear_lights(b, hw, yr, z0 + 0.05)
    ys = [yf - 1.0] + [yr + s for s in rear]
    for y in ys[1:]:
        for sx in (-1, 1):
            b.box(TRIM, (sx * (hw - 0.34), y - r - 0.1, 2 * r + 0.04), (sx * hw, y + r + 0.1, 2 * r + 0.09))
    body(b, dict(y0=yr, y1=yf - clen - 0.08, z0=z0 + 0.4, hw=hw, P=P, L=L))
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, r, 0.3, hw - 0.16, ys), note)


def body_box(col, txt=None, tcol=None):
    def f(b, k):
        b.box(col, (-k["hw"], k["y0"], k["z0"]), (k["hw"], k["y1"], 3.5))
        b.box(GREY, (-k["hw"] + 0.05, k["y0"] - 0.01, k["z0"] + 0.1), (k["hw"] - 0.05, k["y0"] + 0.01, 3.4))
        b.box(TRIM, (-0.01, k["y0"] - 0.015, k["z0"] + 0.1), (0.01, k["y0"], 3.4))
        if txt:
            side_text(b, tcol, txt, 0.5, k["hw"], (k["y0"] + k["y1"]) / 2, 2.4)
    return f


def body_flat(b, k):
    hw, y0, y1, z = k["hw"], k["y0"], k["y1"], k["z0"]
    b.box(WOOD, (-hw, y0, z), (hw, y1, z + 0.1))
    b.box(k["P"], (-hw, y1 - 0.06, z), (hw, y1, z + 1.3))
    for sx in (-1, 1):
        b.box(k["P"], (sx * hw - 0.03, y0, z + 0.1), (sx * hw + 0.03, y1, z + 0.45))
    b.box(k["P"], (-hw, y0, z + 0.1), (hw, y0 + 0.05, z + 0.45))
    # load: timber and pallets
    b.box(TAN, (-0.9, y0 + 0.4, z + 0.1), (0.9, y0 + 2.6, z + 0.7))
    b.box(CONC, (-0.6, y0 + 3.0, z + 0.1), (0.6, y0 + 4.0, z + 0.9))


def body_bin(b, k):
    hw, y0, y1, z = k["hw"], k["y0"], k["y1"], k["z0"]
    G = k["P"]
    b.box(G, (-hw, y0 + 1.3, z), (hw, y1, 3.3))
    b.prism(G, [(y0 + 1.3, z), (y0 + 1.3, 3.4), (y0 + 0.5, 3.4), (y0, 2.0), (y0, z - 0.2), (y0 + 0.6, z - 0.2)], -hw, hw)
    b.box(BLACK, (-hw + 0.15, y0 - 0.01, z), (hw - 0.15, y0 + 0.02, 1.9))
    b.box(HIVIS, (-hw, y0 - 0.012, z - 0.2), (hw, y0 + 0.01, z - 0.05))
    for sx in (-1, 1):
        b.box(HIVIS, (sx * hw - 0.005, y0 + 1.3, z + 0.1), (sx * hw + 0.006, y1, z + 0.35))
        b.zc(AMBER, 0.07, 3.4, 3.5, sx * (hw - 0.2), y0 + 0.7, 8)
    side_text(b, WHITE, "RECYCLE", 0.4, hw, (y0 + 1.3 + y1) / 2, 2.4)


def body_fire(b, k):
    hw, y0, y1, z = k["hw"], k["y0"], k["y1"], k["z0"]
    b.box(RED, (-hw, y0, z - 0.3), (hw, y1 + 0.08, 3.0))
    n, y = 0, y0
    while y < y1 - 0.1:
        e = min(y + 0.6, y1 + 0.08)
        for sx in (-1, 1):
            b.box(YELLOW if n % 2 == 0 else RED, (sx * hw - 0.004, y, z - 0.25), (sx * hw + 0.008, e, z + 0.15))
            b.box(SILVER, (sx * hw - 0.004, y + 0.05, z + 0.3), (sx * hw + 0.008, e - 0.05, 2.6))
        y, n = e, n + 1
    # ladder on roof
    for sx in (-1, 1):
        b.box(SILVER, (sx * 0.25 - 0.03, y0 - 0.2, 3.1), (sx * 0.25 + 0.03, y1 + 1.2, 3.18))
        b.box(DGREY, (sx * 0.25 - 0.04, y0 + 0.5, 3.0), (sx * 0.25 + 0.04, y0 + 0.6, 3.1))
    yy = y0 - 0.1
    while yy < y1 + 1.1:
        b.box(SILVER, (-0.25, yy, 3.12), (0.25, yy + 0.04, 3.16))
        yy += 0.3
    b.box(BLUEL, (-0.8, y1 + 1.3, 3.0), (0.8, y1 + 1.6, 3.14))
    b.box(SILVER, (-hw + 0.1, y0 - 0.01, z), (hw - 0.1, y0 + 0.02, 2.7))
    side_text(b, WHITE, "FIRE", 0.3, hw, y1 + 1.0, 1.25)


def body_skip(b, k):
    hw, y0, y1, z = k["hw"], k["y0"], k["y1"], k["z0"]
    b.box(DGREY, (-hw, y0, z), (hw, y1, z + 0.08))
    skip_geo(b, (y0 + y1) / 2 - 0.2, z + 0.08)
    for sx in (-1, 1):
        tube(b, k["P"], 0.07, (sx * (hw - 0.1), y0 + 0.5, z), (sx * (hw - 0.1), (y0 + y1) / 2 - 0.2, z + 2.4))
        tube(b, DGREY, 0.02, (sx * (hw - 0.1), (y0 + y1) / 2 - 0.2, z + 2.4), (sx * 0.7, (y0 + y1) / 2 - 0.2, z + 1.25))
    b.box(k["P"], (-hw + 0.05, (y0 + y1) / 2 - 0.26, z + 2.36), (hw - 0.05, (y0 + y1) / 2 - 0.14, z + 2.46))


def skip_geo(b, yc, z):
    S = mat("#e8b417", 0.7)
    b.prism(S, [(yc - 1.1, z), (yc - 1.75, z + 1.2), (yc + 1.75, z + 1.2), (yc + 1.1, z)], -0.85, 0.85)
    b.box(RUST, (-0.78, yc - 1.6, z + 1.2), (0.78, yc + 1.6, z + 1.23))
    b.box(CONC, (-0.6, yc - 1.0, z + 1.2), (0.5, yc + 0.8, z + 1.38))
    for sx in (-1, 1):
        b.box(DGREY, (sx * 0.85, yc - 0.08, z + 0.95), (sx * 0.93, yc + 0.08, z + 1.1))


def body_sweeper(b, k):
    hw, y0, y1, z = k["hw"], k["y0"], k["y1"], k["z0"]
    b.box(k["P"], (-hw, y0, z), (hw, y1, 2.2))
    b.box(DGREY, (-hw + 0.1, y0 - 0.02, z + 0.1), (hw - 0.1, y0 + 0.01, 2.1))
    b.zc(AMBER, 0.08, 2.2, 2.32, 0, y1 - 0.3, 8)
    for sx in (-1, 1):
        b.zc(mat("#c23a1a", 0.9), 0.32, 0.02, 0.14, sx * (hw - 0.05), y1 + 0.1, 12, 0.2)
        b.box(HIVIS, (sx * hw - 0.004, y0, z + 0.05), (sx * hw + 0.006, y1, z + 0.25))
    b.cyl(DGREY, 0.18, 2 * hw - 0.5, (0, y0 + 0.9, 0.2), "x", 10)


def artic():
    name = "articulated lorry"
    b = Part(name)
    P = P_("#1f5fa8")
    W, hw = 2.5, 1.25
    yf = 8.2  # total length 16.4
    cab(b, P, yf, 2.2, W, 0.6, 3.6)
    b.prism(P, [(yf - 0.2, 3.6), (yf - 2.2, 3.95), (yf - 2.2, 3.6)], -hw + 0.1, hw - 0.1)
    b.box(DGREY, (-0.45, yf - 6.0, 0.6), (0.45, yf - 2.2, 0.95))
    b.zc(DGREY, 0.45, 0.95, 1.1, 0, yf - 4.6, 14)
    for sx in (-1, 1):
        b.zc(CHROME, 0.07, 1.0, 3.7, sx * (hw - 0.15), yf - 2.3, 8)
        b.box(SILVER, (sx * 0.5, yf - 3.9, 0.45), (sx * 1.15, yf - 2.6, 0.95))
    root = b.finish()
    objs = [root] + axles(name, root, 0.5, 0.32, hw - 0.17, [yf - 1.3, yf - 4.3, yf - 5.6], ["f", "r", "r2"])
    t = Part(name + " trailer", (0, yf - 4.6, 1.1))
    y1, y0 = yf - 2.6, -yf
    T = mat("#e9e9e4", 0.5)
    t.box(T, (-hw, y0, 1.2), (hw, y1, 4.0))
    t.box(DGREY, (-0.5, y0 + 0.1, 0.95), (0.5, y1 - 2.5, 1.2))
    t.box(GREY, (-hw + 0.05, y0 - 0.012, 1.3), (hw - 0.05, y0 + 0.01, 3.9))
    t.box(TRIM, (-0.012, y0 - 0.016, 1.3), (0.012, y0, 3.9))
    t.box(RED, (-hw, y0 - 0.01, 0.75), (hw, y0 + 0.06, 0.9))
    rear_lights(t, hw, y0, 0.95)
    for sx in (-1, 1):
        t.box(RED, (sx * hw - 0.004, y0, 1.2), (sx * hw + 0.008, y1, 1.5))
        t.box(DGREY, (sx * 0.6 - 0.05, y1 - 3.2, 0.0), (sx * 0.6 + 0.05, y1 - 3.1, 1.2))
        t.box(GREY, (sx * hw - 0.02, y0 + 4.3, 0.5), (sx * hw + 0.02, y1 - 3.5, 0.95))
    side_text(t, NAVY, "HAULAGE", 0.9, hw, (y0 + y1) / 2, 2.7)
    tr = t.finish(root)
    objs.append(tr)
    for i, y in enumerate((y0 + 1.6, y0 + 2.95, y0 + 4.3)):
        for sx, s in ((-1, "l"), (1, "r")):
            objs.append(wh(name, f"t{i + 1}{s}", 0.5, 0.36, (sx * (hw - 0.19), y, 0.5), tr))
    register(CAT, name, objs, "tractor unit 4.5 m plus tri-axle 13.6 m box trailer; trailer is a child node pivoting on the fifth wheel")


# ------------------------------------------------------------ coach / floats
def coach():
    name = "coach"
    L, W, H = 12.0, 2.55, 3.5
    hw, yf = W / 2, L / 2
    b = Part(name)
    P = mat("#f1f1ec", 0.3, 0.3)
    b.prism(P, [(yf - 0.05, 0.35), (yf, 1.4), (yf - 0.5, H), (-yf, H), (-yf, 0.35)], -hw, hw)
    b.prism(GLASS, [(yf + 0.012, 1.45), (yf - 0.46, H - 0.2), (yf - 0.49, H - 0.2), (yf - 0.01, 1.45)], -hw + 0.08, hw - 0.08)
    for sx in (-1, 1):
        b.box(GLASS, (sx * hw - 0.006, -yf + 0.4, 1.9), (sx * hw + 0.006, yf - 0.8, 3.1))
        b.box(mat("#7a1f5a", 0.4), (sx * hw - 0.004, -yf, 0.9), (sx * hw + 0.008, yf - 0.3, 1.25))
        b.box(HEAD, (sx * (hw - 0.5), yf - 0.05, 0.6), (sx * (hw - 0.1), yf + 0.012, 0.8))
        b.box(TRIM, (sx * (hw + 0.02), yf - 0.2, 2.6), (sx * (hw + 0.25), yf - 0.1, 3.1))
        y = -yf + 1.5
        while y < yf - 1.5:
            b.box(P, (sx * hw - 0.008, y, 1.9), (sx * hw + 0.009, y + 0.06, 3.1))
            y += 1.5
    b.box(GLASS, (-hw - 0.006, yf - 1.7, 0.5), (-hw + 0.006, yf - 0.8, 1.9))  # nearside door
    b.box(GLASS, (-hw + 0.2, -yf - 0.008, 2.2), (hw - 0.2, -yf + 0.01, 3.1))
    b.box(TRIM, (-hw - 0.01, yf - 0.15, 0.3), (hw + 0.01, yf + 0.03, 0.55))
    b.box(PLATE_W, (-0.26, yf + 0.02, 0.36), (0.26, yf + 0.04, 0.47))
    rear_lights(b, hw, -yf, 0.8)
    side_text(b, mat("#7a1f5a", 0.4), "COACH TOURS", 0.35, hw, -1.0, 1.55)
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.5, 0.3, hw - 0.17, [yf - 2.6, -yf + 3.4, -yf + 2.0]), "12 m three-axle touring coach, door on the nearside")


def milk_float():
    name = "milk float"
    L, W = 3.6, 1.6
    hw, yf = W / 2, L / 2
    b = Part(name)
    P = mat("#f3efe0", 0.5)
    b.box(DGREY, (-hw, -yf, 0.3), (hw, yf, 0.6))
    b.box(P, (-hw, yf - 1.1, 0.6), (hw, yf, 1.3))
    b.box(P, (-hw, -yf, 2.0), (hw, yf, 2.08))
    for sx in (-1, 1):
        for y in (yf - 0.03, yf - 1.1, -yf + 0.03):
            b.box(P, (sx * hw - 0.03 * (sx + 1), y - 0.03, 0.6), (sx * hw + 0.03 * (1 - sx), y + 0.03, 2.0))
        b.box(HEAD, (sx * 0.55 - 0.1, yf, 0.75), (sx * 0.55 + 0.1, yf + 0.015, 0.92))
        b.box(BLUE, (sx * hw - 0.004, -yf, 0.3), (sx * hw + 0.008, yf, 0.42))
    b.box(GLASS, (-hw + 0.06, yf - 0.01, 1.3), (hw - 0.06, yf + 0.005, 1.95))
    b.box(SEAT, (-0.3, yf - 1.0, 0.6), (0.3, yf - 0.6, 1.0))
    # crates of milk
    for i in range(3):
        for j, x in enumerate((-0.4, 0.4)):
            y = -yf + 0.45 + i * 0.75
            b.box(BLUE if (i + j) % 2 else RED, (x - 0.33, y - 0.3, 0.6), (x + 0.33, y + 0.3, 0.9))
            b.box(WHITE, (x - 0.28, y - 0.25, 0.9), (x + 0.28, y + 0.25, 1.0))
    b.box(PLATE_W, (-0.26, yf, 0.45), (0.26, yf + 0.015, 0.56))
    b.box(PLATE_Y, (-0.26, -yf - 0.015, 0.45), (0.26, -yf, 0.56))
    b.text(BLUE, "DAIRY", 0.22, (0, yf + 0.006, 1.1), "+y")
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.28, 0.16, hw - 0.1, [yf - 0.7, -yf + 0.8]), "electric milk float with open crate deck")


def tractor():
    name = "tractor"
    b = Part(name)
    G = P_("#2a7a2e")
    b.box(G, (-0.4, 0.3, 0.9), (0.4, 2.0, 1.6))
    b.box(TRIM, (-0.36, 2.0, 0.95), (0.36, 2.02, 1.5))
    b.box(DGREY, (-0.3, -1.0, 0.6), (0.3, 1.9, 0.95))
    b.box(G, (-0.75, -1.3, 1.0), (0.75, 0.3, 1.2))
    for sx in (-1, 1):
        for y in (-1.25, 0.25):
            b.box(TRIM, (sx * 0.72 - 0.04, y - 0.04, 1.2), (sx * 0.72 + 0.04, y + 0.04, 2.7))
        b.box(GLASS, (sx * 0.72 - 0.01, -1.2, 1.25), (sx * 0.72 + 0.01, 0.2, 2.6))
        b.prism(G, [(-1.9, 1.3), (-1.5, 1.85), (-0.5, 1.85), (-0.1, 1.3), (-0.1, 1.2), (-1.9, 1.2)], sx * 0.75, sx * 1.15)
        b.box(HEAD, (sx * 0.25 - 0.08, 2.0, 1.3), (sx * 0.25 + 0.08, 2.03, 1.45))
    b.box(GLASS, (-0.7, 0.24, 1.25), (0.7, 0.26, 2.6))
    b.box(GLASS, (-0.7, -1.26, 1.25), (0.7, -1.24, 2.6))
    b.box(G, (-0.8, -1.35, 2.7), (0.8, 0.35, 2.8))
    b.zc(AMBER, 0.07, 2.8, 2.92, -0.55, -1.0, 8)
    b.zc(TRIM, 0.05, 1.6, 2.5, 0.3, 1.2, 8)
    b.box(SEAT, (-0.25, -0.9, 1.2), (0.25, -0.4, 1.35))
    b.box(DGREY, (-0.1, -2.0, 0.5), (0.1, -1.3, 0.6))
    root = b.finish()
    objs = [root]
    for sx, s in ((-1, "l"), (1, "r")):
        objs.append(wh(name, "f" + s, 0.55, 0.36, (sx * 0.8, 1.45, 0.55), root))
        objs.append(wh(name, "r" + s, 0.85, 0.5, (sx * 0.95, -1.0, 0.85), root))
    register(CAT, name, objs, "farm tractor with cab, big rear wheels")


def tractor_trailer():
    name = "tractor trailer"
    b = Part(name)
    R = P_("#a32218")
    b.box(DGREY, (-0.5, -2.4, 0.75), (0.5, 2.2, 0.9))
    b.box(WOOD, (-1.15, -2.5, 0.9), (1.15, 2.2, 0.98))
    for sx in (-1, 1):
        b.box(R, (sx * 1.15 - 0.03, -2.5, 0.9), (sx * 1.15 + 0.03, 2.2, 1.7))
    b.box(R, (-1.15, -2.53, 0.9), (1.15, -2.47, 1.7))
    b.box(R, (-1.15, 2.17, 0.9), (1.15, 2.23, 1.9))
    tube(b, DGREY, 0.05, (-0.4, 2.2, 0.8), (0, 3.6, 0.55))
    tube(b, DGREY, 0.05, (0.4, 2.2, 0.8), (0, 3.6, 0.55))
    b.zc(DGREY, 0.04, 0.0, 0.6, 0, 3.3, 8)
    # hay bales
    HAY = mat("#d8b84a", 0.95)
    for i in range(3):
        b.box(HAY, (-1.0, -2.2 + i * 1.4, 0.98), (1.0, -1.0 + i * 1.4, 1.6))
    b.box(HAY, (-1.0, -1.5, 1.6), (1.0, 0.9, 2.2))
    b.box(PLATE_Y, (-0.26, -2.545, 1.0), (0.26, -2.53, 1.11))
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.45, 0.3, 1.0, [-0.9], ["r"]), "single-axle farm trailer with hay bales, drawbar at +y")


def caravan():
    name = "caravan"
    b = Part(name)
    C = mat("#f4f1e6", 0.4)
    L, hw = 5.0, 1.1
    b.prism(C, [(2.5, 0.75), (2.5, 1.9), (2.1, 2.6), (-2.2, 2.6), (-2.5, 2.0), (-2.5, 0.75), (-2.3, 0.5), (2.3, 0.5)], -hw, hw)
    b.box(GLASS, (-0.75, 2.5 - 0.005, 1.3), (0.75, 2.51, 1.85))
    b.box(GLASS, (-0.7, -2.51, 1.3), (0.7, -2.495, 1.9))
    for sx in (-1, 1):
        b.box(GLASS, (sx * hw - 0.006, 0.9, 1.3), (sx * hw + 0.006, 1.9, 1.9))
        b.box(GLASS, (sx * hw - 0.006, -1.9, 1.3), (sx * hw + 0.006, -1.0, 1.9))
        b.box(mat("#4a7a8c", 0.5), (sx * hw - 0.004, -2.4, 1.0), (sx * hw + 0.008, 2.4, 1.1))
        b.box(TAIL, (sx * 0.85 - 0.1, -2.515, 0.85), (sx * 0.85 + 0.1, -2.5, 1.05))
    b.box(TRIM, (-hw - 0.008, -0.6, 0.6), (-hw, -0.58, 2.3))
    b.box(TRIM, (-hw - 0.008, 0.0, 0.6), (-hw, 0.02, 2.3))
    b.box(GLASS, (-hw - 0.008, -0.5, 1.5), (-hw + 0.002, -0.08, 2.1))
    tube(b, DGREY, 0.04, (-0.5, 2.4, 0.55), (0, 3.6, 0.45))
    tube(b, DGREY, 0.04, (0.5, 2.4, 0.55), (0, 3.6, 0.45))
    b.zc(DGREY, 0.03, 0.0, 0.5, 0, 3.3, 8)
    b.zc(DGREY, 0.07, 0.0, 0.08, 0, 3.3, 8)
    b.box(GREY, (-0.3, 2.5, 0.6), (0.3, 2.9, 1.2))
    b.box(PLATE_Y, (-0.26, -2.515, 0.6), (0.26, -2.5, 0.71))
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.3, 0.2, hw - 0.12, [-0.2], ["r"]), "touring caravan, door on the nearside, towbar at +y")


# ------------------------------------------------------------ two wheelers
def bike_frame(b, F, wb, r, seat_z=0.95, bar_z=1.02):
    yr, yf = -wb / 2, wb / 2
    bb = (0, -0.08, 0.28)
    st = (0, -0.22, seat_z - 0.08)
    hd = (0, yf - 0.2, 0.85)
    tube(b, F, 0.018, bb, st)
    tube(b, F, 0.018, st, hd)
    tube(b, F, 0.02, bb, hd)
    tube(b, F, 0.012, bb, (0, yr, r))
    tube(b, F, 0.012, st, (0, yr, r))
    tube(b, F, 0.016, (0, yf - 0.24, bar_z), (0, yf, r))
    b.box(TRIM, (-0.27, yf - 0.26, bar_z - 0.01), (0.27, yf - 0.23, bar_z + 0.02))
    b.box(SEAT, (-0.07, -0.36, seat_z - 0.03), (0.07, -0.12, seat_z + 0.02))
    b.cyl(SILVER, 0.09, 0.01, (0.05, -0.08, 0.28), "x", 10)
    b.box(TRIM, (0.07, -0.25, 0.27), (0.16, -0.2, 0.29))
    b.box(TRIM, (-0.16, 0.04, 0.27), (-0.07, 0.09, 0.29))


def bicycle():
    name = "bicycle"
    b = Part(name)
    bike_frame(b, P_("#1a6fb0"), 1.05, 0.34)
    b.box(RED, (-0.02, -0.4, 0.78), (0.02, -0.38, 0.82))
    root = b.finish()
    register(CAT, name, [root, wh(name, "f", 0.34, 0.035, (0, 0.525, 0.34), root), wh(name, "r", 0.34, 0.035, (0, -0.525, 0.34), root)], "pedal cycle, 1.75 m long")


def cargo_bike():
    name = "delivery cargo bike"
    b = Part(name)
    F = P_("#e0531c")
    yr, r = -1.0, 0.33
    bb, st, hd = (0, -0.55, 0.28), (0, -0.7, 0.87), (0, -0.1, 0.9)
    tube(b, F, 0.02, bb, st); tube(b, F, 0.02, st, hd); tube(b, F, 0.022, bb, hd)
    tube(b, F, 0.012, bb, (0, yr, r)); tube(b, F, 0.012, st, (0, yr, r))
    tube(b, F, 0.025, (0, -0.1, 1.08), (0, -0.1, 0.3))
    tube(b, F, 0.025, (0, -0.1, 0.3), (0, 1.0, 0.25))
    b.box(TRIM, (-0.28, -0.12, 1.07), (0.28, -0.09, 1.1))
    b.box(SEAT, (-0.07, -0.84, 0.92), (0.07, -0.6, 0.97))
    b.box(mat("#1e9c8a", 0.5), (-0.32, 0.05, 0.3), (0.32, 0.9, 0.85))
    b.box(TRIM, (-0.33, 0.04, 0.85), (0.33, 0.91, 0.88))
    side_text(b, WHITE, "EATS", 0.16, 0.32, 0.47, 0.58)
    b.cyl(SILVER, 0.09, 0.01, (0.05, -0.55, 0.28), "x", 10)
    root = b.finish()
    register(CAT, name, [root, wh(name, "f", 0.26, 0.05, (0, 1.2, 0.26), root), wh(name, "r", r, 0.045, (0, yr, r), root)], "long-john cargo bike with delivery box")


def lplate(b, y, z, facing):
    b.box(WHITE, (-0.09, y - 0.006, z - 0.09), (0.09, y + 0.006, z + 0.09))
    b.text(RED, "L", 0.15, (0, y + (0.008 if facing == "+y" else -0.008), z), facing)


def motorbike():
    name = "motorbike"
    b = Part(name)
    P = P_("#b3121c")
    b.prism(P, [(0.45, 0.75), (0.35, 0.98), (-0.1, 0.9), (-0.15, 0.7), (0.3, 0.6)], -0.16, 0.16)  # tank
    b.box(DGREY, (-0.17, -0.25, 0.3), (0.17, 0.35, 0.68))  # engine
    b.prism(SEAT, [(-0.1, 0.82), (-0.1, 0.9), (-0.75, 0.93), (-0.8, 0.82)], -0.14, 0.14)
    b.prism(P, [(-0.7, 0.82), (-0.95, 0.95), (-0.95, 0.85)], -0.1, 0.1)
    b.prism(P, [(0.5, 0.8), (0.75, 0.95), (0.6, 1.25), (0.45, 1.05)], -0.2, 0.2)  # fairing
    b.box(GLASS, (-0.15, 0.56, 1.1), (0.15, 0.68, 1.3))
    b.box(HEAD, (-0.08, 0.7, 0.9), (0.08, 0.76, 1.02))
    for sx in (-1, 1):
        tube(b, CHROME, 0.022, (sx * 0.1, 0.5, 1.02), (sx * 0.1, 0.72, 0.32))
        tube(b, CHROME, 0.04, (sx * 0.16, -0.1, 0.32), (sx * 0.18, -0.85, 0.5))
        tube(b, TRIM, 0.015, (0, -0.1, 0.4), (sx * 0.06, -0.7, 0.32))
    b.box(TRIM, (-0.32, 0.46, 1.03), (0.32, 0.5, 1.06))
    b.box(TAIL, (-0.06, -0.97, 0.86), (0.06, -0.94, 0.92))
    b.box(PLATE_Y, (-0.1, -1.0, 0.68), (0.1, -0.985, 0.84))
    root = b.finish()
    register(CAT, name, [root, wh(name, "f", 0.31, 0.11, (0, 0.72, 0.31), root), wh(name, "r", 0.32, 0.16, (0, -0.7, 0.32), root)], "sports motorbike 2.05 m long")


def moped():
    name = "moped with l plate"
    b = Part(name)
    P = P_("#3fb6c4")
    b.box(P, (-0.17, -0.2, 0.2), (0.17, 0.4, 0.28))  # footboard
    b.prism(P, [(0.38, 0.2), (0.5, 0.95), (0.4, 0.95), (0.28, 0.28)], -0.2, 0.2)  # leg shield
    b.prism(P, [(-0.2, 0.25), (-0.15, 0.7), (-0.8, 0.72), (-0.85, 0.45), (-0.6, 0.25)], -0.17, 0.17)
    b.box(SEAT, (-0.14, -0.75, 0.72), (0.14, -0.1, 0.8))
    tube(b, P, 0.03, (0, 0.45, 1.05), (0, 0.6, 0.25))
    b.box(TRIM, (-0.3, 0.42, 1.03), (0.3, 0.46, 1.07))
    b.box(HEAD, (-0.07, 0.49, 0.85), (0.07, 0.52, 0.97))
    b.box(TAIL, (-0.06, -0.87, 0.55), (0.06, -0.84, 0.62))
    b.box(PLATE_Y, (-0.1, -0.89, 0.36), (0.1, -0.875, 0.5))
    b.box(mat("#222226", 0.6), (-0.2, -1.05, 0.8), (0.2, -0.7, 1.15))  # top box
    lplate(b, 0.53, 0.68, "+y")
    lplate(b, -1.06, 0.97, "-y")
    root = b.finish()
    register(CAT, name, [root, wh(name, "f", 0.22, 0.1, (0, 0.6, 0.22), root), wh(name, "r", 0.22, 0.11, (0, -0.6, 0.22), root)], "learner scooter with L plates and top box")


def mobility_scooter():
    name = "mobility scooter"
    b = Part(name)
    P = P_("#8a1626")
    b.box(P, (-0.27, -0.55, 0.14), (0.27, 0.55, 0.24))
    b.box(P, (-0.25, -0.6, 0.24), (0.25, -0.1, 0.42))
    b.box(SEAT, (-0.23, -0.5, 0.5), (0.23, -0.05, 0.58))
    b.box(SEAT, (-0.23, -0.55, 0.58), (0.23, -0.46, 1.0))
    b.zc(DGREY, 0.03, 0.42, 0.5, 0, -0.28, 8)
    tube(b, TRIM, 0.03, (0, 0.5, 0.24), (0, 0.38, 0.9))
    b.box(TRIM, (-0.24, 0.35, 0.88), (0.24, 0.4, 0.93))
    b.box(GREY, (-0.18, 0.48, 0.6), (0.18, 0.72, 0.82))  # basket
    b.box(HEAD, (-0.05, 0.55, 0.3), (0.05, 0.57, 0.36))
    for sx in (-1, 1):
        b.box(TRIM, (sx * 0.25 - 0.02, -0.45, 0.72), (sx * 0.25 + 0.02, -0.15, 0.76))
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.13, 0.08, 0.26, [0.45, -0.45]), "four-wheel mobility scooter, 1.3 m long")


def pushchair():
    name = "pushchair"
    b = Part(name)
    F = SILVER
    C = mat("#2f3f6a", 0.8)
    for sx in (-1, 1):
        tube(b, F, 0.012, (sx * 0.22, -0.45, 1.02), (sx * 0.22, 0.35, 0.1))
        tube(b, F, 0.012, (sx * 0.22, -0.3, 0.1), (sx * 0.22, 0.05, 0.6))
    tube(b, TRIM, 0.016, (-0.22, -0.45, 1.02), (0.22, -0.45, 1.02))
    b.box(C, (-0.2, -0.15, 0.42), (0.2, 0.25, 0.47))
    b.prism(C, [(-0.15, 0.45), (-0.3, 0.9), (-0.25, 0.9), (-0.1, 0.45)], -0.2, 0.2)
    b.prism(C, [(-0.3, 0.9), (-0.2, 1.02), (0.05, 0.95), (-0.25, 0.9)], -0.21, 0.21)  # hood
    b.box(C, (-0.2, 0.25, 0.2), (0.2, 0.3, 0.45))
    b.box(TRIM, (-0.18, -0.2, 0.14), (0.18, 0.2, 0.26))  # basket
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.09, 0.04, 0.24, [0.35, -0.3]), "child's pushchair")


def shopping_trolley():
    name = "shopping trolley"
    b = Part(name)
    for sx in (-1, 1):
        tube(b, SILVER, 0.012, (sx * 0.22, -0.4, 0.14), (sx * 0.2, 0.4, 0.14))
        tube(b, SILVER, 0.012, (sx * 0.22, -0.4, 0.14), (sx * 0.25, -0.45, 1.0))
        for i in range(6):
            y = -0.42 + i * 0.16
            b.box(SILVER, (sx * 0.25 - 0.004, y, 0.5), (sx * 0.25 + 0.004, y + 0.012, 0.95))
        for z in (0.5, 0.72, 0.95):
            b.box(SILVER, (sx * 0.25 - 0.005, -0.45, z - 0.007), (sx * 0.25 + 0.005, 0.42, z + 0.007))
    for y in (-0.45, 0.42):
        for i in range(5):
            x = -0.24 + i * 0.12
            b.box(SILVER, (x - 0.004, y - 0.004, 0.5), (x + 0.004, y + 0.004, 0.95))
        b.box(SILVER, (-0.25, y - 0.006, 0.94), (0.25, y + 0.006, 0.955))
    b.box(GREY, (-0.25, -0.45, 0.49), (0.25, 0.42, 0.505))
    b.cyl(RED, 0.018, 0.56, (0, -0.5, 1.02), "x", 8)
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.06, 0.03, 0.22, [0.38, -0.38]), "supermarket trolley")


# ------------------------------------------------------------ boats, skip
def narrowboat():
    name = "narrowboat"
    b = Part(name)
    hw = 1.03
    b.box(BLACK, (-hw, -7.0, 0.0), (hw, 6.0, 0.95))
    plan(b, BLACK, [(-hw, 6.0), (hw, 6.0), (0.5, 7.0), (0, 7.6), (-0.5, 7.0)], 0.35, 0.95)
    plan(b, RED, [(-hw - 0.01, 6.0), (hw + 0.01, 6.0), (0.5, 7.02), (0, 7.63), (-0.5, 7.02)], 0.8, 0.95)
    plan(b, BLACK, [(-hw, -7.0), (hw, -7.0), (0.6, -7.5), (0, -7.6), (-0.6, -7.5)], 0.3, 0.95)
    b.box(RED, (-hw - 0.01, -7.0, 0.8), (hw + 0.01, 6.0, 0.95))
    C = P_("#17502f")
    b.box(C, (-0.9, -5.6, 0.95), (0.9, 4.6, 1.95))
    b.box(mat("#7a1a1a", 0.5), (-0.93, -5.65, 1.95), (0.93, 4.65, 2.02))
    for sx in (-1, 1):
        for y in (-3.8, -1.6, 0.6, 2.8):
            b.cyl(CHROME, 0.24, 0.02, (sx * 0.9, y, 1.5), "x", 12)
            b.cyl(GLASS, 0.2, 0.03, (sx * 0.9, y, 1.5), "x", 12)
        b.box(CREAM, (sx * 0.9 - 0.004, -5.4, 1.1), (sx * 0.9 + 0.008, -4.4, 1.8))
    side_text(b, RED, "KINGFISHER", 0.22, 0.9, -4.9, 1.45)
    b.box(GLASS, (-0.3, 4.6, 1.1), (0.3, 4.62, 1.85))
    b.box(WOOD, (-0.3, -5.62, 1.0), (0.3, -5.6, 1.9))
    b.zc(BLACK, 0.07, 2.02, 2.5, -0.5, 3.6, 8)
    b.zc(GOLD, 0.075, 2.3, 2.36, -0.5, 3.6, 8)
    tube(b, WOOD, 0.03, (0, -7.3, 1.0), (0, -6.2, 1.5))  # tiller
    b.box(WOOD, (-0.6, -6.9, 0.95), (0.6, -5.7, 0.98))
    for i, c in enumerate((RED, YELLOW, PINK)):
        b.zc(mat("#b4532a", 0.9), 0.14, 2.02, 2.2, 0.4, 0.5 + i * 0.5, 8, 0.17)
        b.sphere(c, 0.14, (0.4, 0.5 + i * 0.5, 2.3), (1, 1, 0.7), 8, 5)
    root = b.finish()
    register(CAT, name, [root], "canal narrowboat 15.2 m x 2.06 m; hull bottom at z=0, waterline about z=0.55")


def rowing_boat():
    name = "rowing boat"
    b = Part(name)
    H = mat("#2a5d8c", 0.6)
    b.prism(H, [(-0.65, 0.5), (-0.45, 0.0), (0.45, 0.0), (0.65, 0.5), (0.6, 0.5), (0.41, 0.06), (-0.41, 0.06), (-0.6, 0.5)], -1.5, 1.0, "y")
    b.box(H, (-0.62, -1.54, 0.03), (0.62, -1.5, 0.5))
    plan(b, H, [(-0.45, 1.0), (0.45, 1.0), (0, 1.75)], 0.0, 0.06)
    for sx in (-1, 1):
        plan(b, H, [(sx * 0.65, 1.0), (sx * 0.6, 1.0), (0, 1.84), (0, 1.9)], 0.04, 0.52)
    b.box(WOOD, (-0.66, -1.5, 0.5), (-0.58, 1.0, 0.53))
    b.box(WOOD, (0.58, -1.5, 0.5), (0.66, 1.0, 0.53))
    for y in (-1.1, -0.2, 0.7):
        b.box(WOOD, (-0.56, y - 0.12, 0.3), (0.56, y + 0.12, 0.33))
    for sx in (-1, 1):
        tube(b, WOOD, 0.02, (sx * 0.2, 0.3, 0.42), (sx * 1.6, -0.9, 0.5))
        b.box(WOOD, (sx * 1.55, -1.2, 0.47), (sx * 1.7, -0.85, 0.5))
        b.zc(CHROME, 0.02, 0.5, 0.6, sx * 0.62, -0.05, 6)
    root = b.finish()
    register(CAT, name, [root], "small clinker-style rowing boat with oars, 3.4 m; hull bottom at z=0")


def skip_prop():
    name = "builders skip"
    b = Part(name)
    skip_geo(b, 0, 0.0)
    root = b.finish()
    register(CAT, name, [root], "yellow 8-yard builder's skip with rubble")


# ------------------------------------------------------------ car-based
def x_roofsign(txt, col=YELLOW):
    def f(b, k):
        y = k["Y"]((k["ws_top"] + k["roof_end"]) / 2)
        b.box(col, (-0.3, y - 0.07, k["H"]), (0.3, y + 0.07, k["H"] + 0.14))
        b.text(BLACK, txt, 0.1, (0, y + 0.075, k["H"] + 0.07), "+y")
        b.text(BLACK, txt, 0.1, (0, y - 0.075, k["H"] + 0.07), "-y")
    return f


def x_text(txt, col, size=0.3, zf=0.5, sf=0.6):
    def f(b, k):
        side_text(b, col, txt, size, k["hw"], k["Y"](k["L"] * sf), k["g"] + (k["belt"] - k["g"]) * zf + 0.1)
    return f


def x_convertible(b, k):
    Y, hw = k["Y"], k["hw"]
    b.box(SEAT, (-hw + 0.15, Y(3.2), k["belt"] - 0.02), (hw - 0.15, Y(1.75), k["belt"] + 0.005))
    for sx in (-1, 1):
        b.box(TAN, (sx * 0.35 - 0.22, Y(2.5), k["belt"] - 0.05), (sx * 0.35 + 0.22, Y(2.35), k["belt"] + 0.3))
    b.box(TRIM, (-hw + 0.1, Y(3.45), k["belt"]), (hw - 0.1, Y(3.15), k["belt"] + 0.1))


def x_spoiler(b, k):
    Y, hw = k["Y"], k["hw"]
    for sx in (-1, 1):
        b.box(TRIM, (sx * 0.5 - 0.02, Y(k["L"] - 0.1), k["belt"] - 0.03), (sx * 0.5 + 0.02, Y(k["L"] - 0.25), k["belt"] + 0.12))
    b.box(k["P"], (-hw + 0.05, Y(k["L"] - 0.02), k["belt"] + 0.12), (hw - 0.05, Y(k["L"] - 0.32), k["belt"] + 0.15))


def x_pickup(b, k):
    Y, hw = k["Y"], k["hw"]
    b.box(TRIM, (-hw + 0.1, Y(k["L"] - 0.1), k["belt"] - 0.03), (hw - 0.1, Y(3.3), k["belt"] + 0.003))
    for sx in (-1, 1):
        b.box(k["P"], (sx * hw - 0.05 * (sx + 1), Y(k["L"]), k["belt"] - 0.02), (sx * hw + 0.05 * (1 - sx), Y(3.25), k["belt"] + 0.12))
    b.box(k["P"], (-hw, Y(k["L"]), k["belt"] - 0.02), (hw, Y(k["L"] - 0.06), k["belt"] + 0.12))
    b.box(CHROME, (-hw + 0.1, Y(3.3), k["belt"]), (hw - 0.1, Y(3.24), k["belt"] + 0.55))


def x_icecream(b, k):
    Y, hw, H = k["Y"], k["hw"], k["H"]
    b.zc(TAN, 0.02, H, H + 0.5, 0, Y(1.5), 10, 0.2)
    b.sphere(PINK, 0.24, (0, Y(1.5), H + 0.6), (1, 1, 1), 10, 6)
    b.sphere(CREAM, 0.17, (0, Y(1.5), H + 0.85), (1, 1, 1), 10, 6)
    b.box(GLASS, (-hw - 0.01, Y(4.3), k["belt"] + 0.1), (-hw, Y(2.7), H - 0.2))  # nearside hatch
    b.box(PINK, (-hw - 0.5, Y(4.4), H - 0.2), (-hw, Y(2.6), H - 0.14))
    b.box(WHITE, (-hw - 0.15, Y(4.3), k["belt"] + 0.05), (-hw, Y(2.7), k["belt"] + 0.1))
    for sx in (-1, 1):
        b.box(PINK, (sx * hw - 0.004, Y(k["L"] - 0.1), k["g"] + 0.2), (sx * hw + 0.008, Y(0.3), k["g"] + 0.5))
    b.text(RED, "ICES", 0.3, (hw + 0.008, Y(3.5), 1.6), "+x")
    b.text(RED, "ICES", 0.22, (0, Y(k["L"]) - 0.01, 1.5), "-y")


def x_camper(b, k):
    Y, hw, H = k["Y"], k["hw"], k["H"]
    b.box(WHITE, (-hw + 0.12, Y(k["L"] - 0.5), H), (hw - 0.12, Y(1.3), H + 0.22))
    for sx in (-1, 1):
        b.box(WHITE, (sx * hw - 0.003, Y(k["L"] - 0.05), k["belt"] - 0.03), (sx * hw + 0.007, Y(0.15), k["belt"] + 0.04))
    b.cyl(TYRE, 0.3, 0.14, (0, Y(-0.08), 0.75), "y", 14)
    b.cyl(WHITE, 0.2, 0.15, (0, Y(-0.085), 0.75), "y", 12)


def x_police(b, k):
    battenburg(BLUE, YELLOW)(b, k)
    side_text(b, WHITE, "POLICE", 0.3, k["hw"], k["Y"](3.6), 1.75)
    b.text(BLUE, "POLICE", 0.2, (0, k["Y"](0) + 0.005, k["hood"] + 0.02), "+y")


def build_cars():
    car2("sports car", 4.4, 1.85, 1.22, "#d81e1e", g=0.12, belt=0.78, hood=0.62, ws_base=1.75, ws_top=2.35, roof_end=3.2,
         rear_base=4.1, wheel_r=0.33, axle_f=0.85, extras=x_spoiler, note="low two-seat sports coupe with spoiler")
    car2("convertible", 4.2, 1.75, 1.22, "#1e3f8a", g=0.15, belt=0.86, hood=0.72, ws_base=1.45, ws_top=1.75, roof_end=1.79,
         rear_base=1.84, pillars=[], rear_glass=False, extras=x_convertible, note="open-top roadster, hood down")
    car2("classic city car", 3.05, 1.41, 1.35, "#7fb89a", g=0.15, belt=0.84, hood=0.74, ws_base=0.85, ws_top=1.1, roof_end=2.7,
         rear_base=2.98, wheel_r=0.25, axle_f=0.5, axle_r=2.55, note="1960s-style small two-door city car, generic")
    car2("minicab", 4.7, 1.82, 1.47, "#b8bcc2", extras=both(x_roofsign("CABS"), x_text("CITY CARS", NAVY, 0.16, 0.5, 0.55)),
         note="private-hire saloon with roof sign")
    car2("learner car", 3.95, 1.7, 1.48, "#e6e6e2", ws_base=1.1, ws_top=1.65, roof_end=3.6, rear_base=3.9,
         extras=both(x_roofsign("L", WHITE), x_text("DRIVING SCHOOL", RED, 0.14, 0.5, 0.55)), note="driving school hatchback")
    car2("pickup truck", 5.3, 1.86, 1.8, "#3d4a52", g=0.26, belt=1.12, hood=1.02, ws_base=1.4, ws_top=1.9, roof_end=3.1,
         rear_base=3.25, wheel_r=0.38, axle_f=0.95, axle_r=4.2, pillars=[2.5], extras=x_pickup, note="double-cab pickup with open load bed")
    van = dict(g=0.22, belt=1.2, hood=1.05, ws_base=0.75, ws_top=1.4, wheel_r=0.35, axle_f=0.95)
    car2("minibus", 6.0, 2.0, 2.5, "#f0f0ec", roof_end=5.95, rear_base=5.98, axle_r=4.7, pillars=[2.2, 3.1, 4.0, 4.9],
         extras=x_text("COMMUNITY TRANSPORT", GREEN, 0.16, 0.45, 0.55), note="16-seat minibus", **van)
    car2("police van", 5.6, 2.0, 2.5, "#f0f0ec", roof_end=5.55, rear_base=5.58, axle_r=4.4, pillars=[2.3], win_to=2.3,
         extras=x_police, note="police personnel carrier with battenburg and light bar", **van)
    car2("ice cream van", 5.4, 2.0, 2.6, "#fbf3df", roof_end=5.35, rear_base=5.38, axle_r=4.2, pillars=[2.3], win_to=2.3,
         rear_glass=False, extras=x_icecream, note="ice cream van, serving hatch on the nearside, cone on the roof", **van)
    car2("camper van", 4.5, 1.72, 1.95, "#e2783a", g=0.2, belt=1.05, hood=1.0, ws_base=0.12, ws_top=0.45, roof_end=4.45,
         rear_base=4.48, wheel_r=0.32, axle_f=0.75, axle_r=3.6, pillars=[1.4, 2.5, 3.5], extras=x_camper,
         note="1960s-style forward-control camper, two-tone with spare wheel on the nose")


build_cars()
lorry("box lorry", 8.0, 2.5, "#e8e8e4", body_box(mat("#f0f0ea", 0.5), "REMOVALS", GREEN), rear=(2.0,), note="7.5 t box lorry")
lorry("flatbed truck", 8.0, 2.5, "#c98a1a", body_flat, rear=(2.0,), note="flatbed with dropsides and a load")
lorry("bin lorry", 8.5, 2.5, "#2e8f4a", body_bin, rear=(3.3, 1.95), note="refuse truck with rear hopper")
lorry("fire engine", 8.0, 2.5, "#c8102e", body_fire, clen=3.0, cabH=2.9, rear=(1.9,), note="fire appliance, crew cab, ladder, blue lights")
lorry("skip lorry", 6.8, 2.5, "#1c4f8f", body_skip, rear=(1.7,), note="skip loader carrying a skip")
lorry("road sweeper", 4.6, 1.8, "#f0f0ec", body_sweeper, cabH=2.2, clen=1.5, r=0.33, rear=(1.0,), z0=0.4, note="compact street sweeper with brushes")
artic()
coach()
milk_float()
tractor()
tractor_trailer()
caravan()
motorbike()
moped()
bicycle()
cargo_bike()
mobility_scooter()
pushchair()
shopping_trolley()
skip_prop()
narrowboat()
rowing_boat()
# ------------------------------------------------------------ second batch: rail, plant, small, boats
def rail(name, L, W, H, body, stripe, note, nwin=8, doors=(), cab=False, roof=DGREY, txt=None, wz=1.75, wh_h=0.75):
    b = Part(name)
    hw, yf = W / 2, L / 2
    fl = 0.95
    b.box(body, (-hw, -yf, fl), (hw, yf, H - 0.25))
    b.prism(roof, [(-hw, H - 0.25), (-hw + 0.35, H), (hw - 0.35, H), (hw, H - 0.25)], -yf, yf, "y")
    b.box(DGREY, (-hw + 0.25, -yf + 0.6, 0.55), (hw - 0.25, yf - 0.6, fl))
    if stripe:
        for sx in (-1, 1):
            b.box(stripe, (sx * hw - 0.004, -yf, fl + 0.05), (sx * hw + 0.008, yf, fl + 0.5))
    span = L - 2.4
    for i in range(nwin):
        y = -span / 2 + span * (i + 0.5) / nwin
        w = span / nwin * 0.36
        isd = i in doors
        for sx in (-1, 1):
            if isd:
                b.box(stripe or GREY, (sx * hw - 0.006, y - w - 0.12, fl + 0.02), (sx * hw + 0.012, y + w + 0.12, H - 0.35))
                b.box(GLASS, (sx * hw - 0.006, y - w, wz - 0.25), (sx * hw + 0.016, y + w, wz + wh_h - 0.1))
                b.box(TRIM, (sx * hw, y - 0.01, fl + 0.02), (sx * hw + 0.018, y + 0.01, H - 0.35))
            else:
                b.box(GLASS, (sx * hw - 0.006, y - w, wz), (sx * hw + 0.01, y + w, wz + wh_h))
    for sy in (-1, 1):
        if cab:
            b.box(YELLOW if cab is True else cab, (-hw + 0.02, sy * yf - 0.01, fl), (hw - 0.02, sy * yf + 0.012, H - 0.3))
            b.box(GLASS, (-hw + 0.2, sy * yf, wz), (hw - 0.2, sy * yf + 0.02, wz + 0.8))
            for sx in (-1, 1):
                b.box(HEAD if sy > 0 else TAIL, (sx * (hw - 0.45), sy * yf, fl + 0.15), (sx * (hw - 0.2), sy * yf + sy * 0.022, fl + 0.3))
        else:
            b.box(TRIM, (-0.45, sy * yf - 0.01, fl + 0.05), (0.45, sy * yf + sy * 0.12, H - 0.35))
        b.box(DGREY, (-0.15, sy * yf - 0.05, 0.75), (0.15, sy * yf + sy * 0.3, 0.95))
        yb = sy * (yf - L * 0.17)
        b.box(DGREY, (-0.9, yb - 1.5, 0.3), (0.9, yb + 1.5, 0.6))
        for dy in (-1.0, 1.0):
            b.cyl(GREY, 0.45, 1.6, (0, yb + dy, 0.45), "x", 12)
    if txt:
        side_text(b, WHITE, txt, 0.22, hw + 0.008, 0, fl + 0.27)
    return b


def trains():
    b = rail("intercity coach", 23.0, 2.74, 3.8, P_("#1c3a5e"), mat("#d8d8d2", 0.5), "", 10, doors=(0, 9))
    register(CAT, "intercity coach", [b.finish()], "23 m intercity passenger coach, standard gauge, rail top at z=0")
    b = rail("commuter unit car", 20.0, 2.8, 3.75, P_("#e8e8e4"), P_("#7a2a8a"), "", 9, doors=(2, 6), cab=True)
    register(CAT, "commuter unit car", [b.finish()], "20 m commuter multiple-unit driving car, yellow ends")
    b = rail("metro car", 17.6, 2.65, 3.45, P_("#f2c81b"), BLACK, "", 8, doors=(1, 4, 6), cab=True)
    b.zc(DGREY, 0.02, 3.45, 3.9, 0, 5.0, 6)
    b.box(DGREY, (-0.6, 4.4, 3.88), (0.6, 5.6, 3.92))
    register(CAT, "metro car", [b.finish()], "yellow and black light-metro car 17.6 m with pantograph")
    b = rail("tube carriage", 16.5, 2.63, 2.88, WHITE, BLUE, "", 8, doors=(1, 3, 4, 6), cab=RED, roof=GREY, wz=1.6, wh_h=0.6)
    for sx in (-1, 1):
        b.box(RED, (sx * 1.315 - 0.005, -8.25, 1.0), (sx * 1.315 + 0.009, 8.25, 1.12))
    register(CAT, "tube carriage", [b.finish()], "deep-level underground carriage, small profile 2.88 m high, red/white/blue")
    b = rail("tram", 15.0, 2.65, 3.3, P_("#e8e8e4"), P_("#1f8f8a"), "", 8, doors=(1, 4, 6), cab=P_("#1f8f8a"), wz=1.4, wh_h=1.0)
    b.zc(DGREY, 0.03, 3.3, 3.8, 0, 2.0, 6)
    b.box(DGREY, (-0.7, 1.4, 3.78), (0.7, 2.6, 3.82))
    register(CAT, "tram", [b.finish()], "street tram section 15 m with pantograph")
    # freight wagon
    name = "freight wagon"
    b = Part(name)
    b.box(DGREY, (-1.2, -6.5, 0.8), (1.2, 6.5, 1.1))
    for i, c in enumerate((P_("#8a2a1a"), P_("#1c4f8f"))):
        y = -3.15 + i * 6.3
        b.box(c, (-1.22, y - 3.05, 1.1), (1.22, y + 3.05, 3.7))
        for k in range(8):
            for sx in (-1, 1):
                b.box(c, (sx * 1.22, y - 2.8 + k * 0.8, 1.15), (sx * 1.26, y - 2.7 + k * 0.8, 3.65))
    for sy in (-1, 1):
        b.box(DGREY, (-0.9, sy * 4.5 - 1.4, 0.3), (0.9, sy * 4.5 + 1.4, 0.6))
        b.box(DGREY, (-0.15, sy * 6.5, 0.8), (0.15, sy * 6.9, 1.0))
        for dy in (-0.9, 0.9):
            b.cyl(GREY, 0.45, 1.6, (0, sy * 4.5 + dy, 0.45), "x", 12)
    register(CAT, name, [b.finish()], "container flat wagon 13.8 m with two 20 ft boxes")
    # diesel loco
    name = "diesel locomotive"
    b = Part(name)
    G = P_("#1f5a3a")
    b.box(DGREY, (-1.3, -10.5, 0.7), (1.3, 10.5, 1.2))
    b.box(G, (-1.25, -8.6, 1.2), (1.25, 8.6, 3.6))
    b.prism(DGREY, [(-1.25, 3.6), (-0.9, 3.9), (0.9, 3.9), (1.25, 3.6)], -8.6, 8.6, "y")
    for sy in (-1, 1):
        b.prism(G, [(sy * 8.6, 1.2), (sy * 10.4, 1.2), (sy * 10.4, 2.2), (sy * 9.9, 3.75), (sy * 8.6, 3.75)], -1.3, 1.3)
        b.box(YELLOW, (-1.28, sy * 10.4 - 0.01, 1.2), (1.28, sy * 10.4 + sy * 0.02, 2.2))
        b.prism(GLASS, [(sy * 10.38, 2.3), (sy * 10.42, 2.3), (sy * 10.02, 3.5), (sy * 9.98, 3.5)], -1.1, 1.1)
        for sx in (-1, 1):
            b.box(HEAD, (sx * 0.95, sy * 10.4, 1.4), (sx * 0.7, sy * 10.43, 1.6))
            b.box(GLASS, (sx * 1.3 - 0.01, sy * 9.0, 2.5), (sx * 1.3 + 0.01, sy * 9.7, 3.2))
        b.box(DGREY, (-1.0, sy * 6.5 - 2.4, 0.3), (1.0, sy * 6.5 + 2.4, 0.7))
        for dy in (-1.8, 0, 1.8):
            b.cyl(GREY, 0.5, 1.6, (0, sy * 6.5 + dy, 0.5), "x", 12)
    for sx in (-1, 1):
        for k in range(6):
            b.box(DGREY, (sx * 1.25 - 0.01, -6.5 + k * 2.3, 2.2), (sx * 1.25 + 0.012, -5.0 + k * 2.3, 3.2))
        b.box(YELLOW, (sx * 1.25 - 0.005, -8.6, 1.3), (sx * 1.25 + 0.01, 8.6, 1.45))
    b.box(DGREY, (-0.9, -3.0, 0.25), (0.9, 3.0, 0.7))
    register(CAT, name, [b.finish()], "Co-Co diesel freight locomotive 21 m, cab at each end")
    # steam loco
    name = "steam locomotive"
    b = Part(name)
    G = P_("#14422a")
    b.box(BLACK, (-1.0, -4.5, 0.9), (1.0, 5.2, 1.25))
    b.cyl(G, 0.85, 6.0, (0, 1.6, 2.25), "y", 14)
    b.cyl(BLACK, 0.87, 0.9, (0, 4.75, 2.25), "y", 14)
    b.zc(BLACK, 0.22, 3.0, 3.75, 0, 4.6, 10, 0.27)
    b.zc(GOLD, 0.3, 3.0, 3.5, 0, 2.2, 10, 0.2)
    b.box(G, (-1.3, -4.2, 1.25), (1.3, -1.4, 3.3))
    b.box(BLACK, (-1.35, -4.3, 3.3), (1.35, -1.2, 3.4))
    for sx in (-1, 1):
        b.box(GLASS, (sx * 1.3 - 0.01, -3.0, 2.4), (sx * 1.3 + 0.012, -1.8, 3.1))
        b.box(G, (sx * 0.9, -1.4, 1.25), (sx * 1.3, 4.0, 1.45))
        b.box(BLACK, (sx * 1.0, 3.6, 0.9), (sx * 1.35, 4.8, 1.5))
        for y in (-0.6, 1.4, 3.4 - 0.2):
            b.cyl(G, 0.95 if y < 3 else 0.5, 0.14, (sx * 0.78, y if y < 3 else 4.2, 0.95 if y < 3 else 0.5), "x", 16)
        b.cyl(G, 0.95, 0.14, (sx * 0.78, -2.6, 0.95), "x", 16)
        b.box(SILVER, (sx * 0.88, -2.7, 0.88), (sx * 0.93, 3.8, 1.0))
        b.box(RED, (sx * 0.9 - 0.2, 5.2, 1.0), (sx * 0.9 + 0.2, 5.5, 1.2))
    b.box(RED, (-1.3, 5.1, 0.9), (1.3, 5.2, 1.3))
    # tender
    b.box(G, (-1.3, -9.8, 1.0), (1.3, -4.7, 2.9))
    b.box(BLACK, (-1.0, -9.4, 2.9), (1.0, -5.2, 3.05))
    b.box(BLACK, (-0.2, -4.7, 1.0), (0.2, -4.2, 1.15))
    for y in (-8.8, -7.25, -5.7):
        b.cyl(DGREY, 0.55, 1.7, (0, y, 0.55), "x", 12)
    side_text(b, GOLD, "RAILWAY", 0.35, 1.3, -7.25, 2.0)
    register(CAT, name, [b.finish()], "express steam locomotive with tender, 15 m overall")


def x_ambulance(b, k):
    battenburg(GREEN, YELLOW)(b, k)
    side_text(b, GREEN, "AMBULANCE", 0.13, k["hw"], k["Y"](k["L"] * 0.55), k["belt"] - 0.02)


def x_grille_lights(b, k):
    for sx in (-1, 1):
        b.box(BLUEL, (sx * 0.3 - 0.08, k["Y"](0) - 0.01, k["g"] + 0.3), (sx * 0.3 + 0.08, k["Y"](0) + 0.015, k["g"] + 0.36))
    b.zc(TRIM, 0.008, k["H"], k["H"] + 0.35, 0.3, k["Y"](k["L"] - 1.0), 5)


def x_hearse(b, k):
    Y, hw = k["Y"], k["hw"]
    b.box(WOOD, (-0.33, Y(5.3), k["belt"] + 0.02), (0.33, Y(3.2), k["belt"] + 0.4))
    b.box(CHROME, (-hw + 0.1, Y(5.4), k["H"]), (-hw + 0.13, Y(2.6), k["H"] + 0.05))
    b.box(CHROME, (hw - 0.13, Y(5.4), k["H"]), (hw - 0.1, Y(2.6), k["H"] + 0.05))


def x_tourer(b, k):
    x_convertible(b, k)
    Y, hw = k["Y"], k["hw"]
    for sx in (-1, 1):
        b.cyl(CHROME, 0.13, 0.12, (sx * (hw - 0.22), Y(0.05), k["hood"] - 0.05), "y", 10)
        b.box(BLACK, (sx * hw - 0.02, Y(2.9), k["g"] + 0.02), (sx * hw + 0.16, Y(1.1), k["g"] + 0.06))
    b.box(CHROME, (-0.3, Y(0) - 0.02, k["g"] + 0.15), (0.3, Y(0) + 0.03, k["hood"] + 0.03))
    b.cyl(TYRE, 0.33, 0.14, (0, Y(k["L"]) - 0.08, k["belt"] - 0.15), "y", 14)


def warp(fn, drop_wheels=()):
    cat, name, root, objs, note = ASSETS[-1]
    me = root.data
    for v in me.vertices:
        v.co = Vector(fn(*v.co))
    keep = [root]
    for o in objs[1:]:
        if any(o.name.endswith(t) for t in drop_wheels):
            bpy.data.objects.remove(o)
            continue
        o.location = Vector(fn(*o.location))
        keep.append(o)
    ASSETS[-1] = (cat, name, root, keep, note)


def more_cars():
    car2("ambulance car", 4.6, 1.85, 1.68, "#f2e21b", g=0.2, belt=1.0, hood=0.9, ws_base=1.2, ws_top=1.75, roof_end=4.3, rear_base=4.55,
         wheel_r=0.34, extras=x_ambulance, note="paramedic rapid-response estate, green and yellow battenburg")
    car2("unmarked police car", 4.75, 1.84, 1.45, "#2b3038", extras=x_grille_lights, note="plain dark saloon with covert blue grille lights and aerial")
    car2("limousine", 8.4, 1.9, 1.48, "#101012", ws_base=1.45, ws_top=2.05, roof_end=7.8, rear_base=8.3, axle_f=0.95, axle_r=7.4,
         pillars=[3.0, 4.0, 5.0, 6.0, 7.0], note="stretched limousine 8.4 m")
    car2("hearse", 5.9, 1.9, 1.75, "#0c0c0e", belt=0.95, ws_base=1.4, ws_top=2.0, roof_end=5.8, rear_base=5.88, axle_f=0.95, axle_r=4.7,
         pillars=[3.0], extras=x_hearse, note="funeral hearse with glazed rear deck and coffin")
    car2("vintage tourer", 4.3, 1.65, 1.5, "#6a1420", g=0.28, belt=1.02, hood=0.98, ws_base=1.75, ws_top=1.85, roof_end=1.89,
         rear_base=1.94, wheel_r=0.38, axle_f=0.6, axle_r=3.6, pillars=[], rear_glass=False, extras=x_tourer,
         note="1930s-style open-top tourer with running boards and rear spare")
    car2("burnt-out car", 4.3, 1.75, 1.42, "#3b2a20", g=0.05, belt=0.8, hood=0.66, wheel_r=0.22, note="burnt-out abandoned hatchback shell sitting on its rims, rusty and sagging")
    for m in ASSETS[-1][2].data.materials:
        if m and m.name not in (TYRE.name,):
            pass
    warp(lambda x, y, z: (x, y, z * (0.93 + 0.05 * math.sin(y * 2.1 + x)) if z > 0.5 else z))
    for o in ASSETS[-1][3]:
        for i, m in enumerate(o.data.materials):
            if m in (GLASS, HEAD, TAIL, AMBER, PLATE_W, PLATE_Y, CHROME, HUB):
                o.data.materials[i] = BLACK if m is GLASS else RUST
            elif m is TYRE:
                o.data.materials[i] = RUST
    car2("wrecked car", 4.4, 1.78, 1.45, "#7a8a96", note="crashed saloon, front end crumpled and roof buckled")

    def crush(x, y, z):
        if y > 0.6:
            t = (y - 0.6)
            y = 0.6 + t * 0.6 + 0.08 * math.sin(x * 5)
            z = z * (1 + 0.12 * t * math.cos(x * 4)) if z > 0.45 else z
            x = x * (1 + 0.05 * t)
        elif z > 1.0:
            z -= 0.07 * (1 + math.sin(y * 3 + x * 2))
        return x, y, z
    warp(crush)


def body_mixer(b, k):
    y0, y1, z0 = k["y0"], k["y1"], k["z0"]
    old = b.M
    b.M = old @ Matrix.Translation((0, (y0 + y1) / 2, z0 + 1.35)) @ Matrix.Rotation(math.radians(-12), 4, "X")
    D = mat("#e8e8e2", 0.5)
    b.cyl(D, 1.15, 2.4, (0, 0.3, 0), "y", 14)
    b.cyl(D, 0.6, 1.4, (0, -1.6, 0), "y", 14, r2=1.15)
    b.cyl(D, 1.15, 0.9, (0, 1.95, 0), "y", 14, r2=0.7)
    for y in (-0.5, 0.5, 1.2):
        b.cyl(ORANGE, 1.17, 0.25, (0, y, 0), "y", 14)
    b.M = old
    b.box(DGREY, (-0.5, y0 + 0.1, z0 - 0.05), (0.5, y0 + 0.7, z0 + 2.6))
    tube(b, GREY, 0.18, (0, y0 + 0.5, z0 + 1.9), (0, y0 - 0.3, z0 + 0.7))
    b.box(k["P"], (-0.4, y1 - 0.5, z0), (0.4, y1, z0 + 1.3))


def body_tanker(b, k):
    y0, y1, z0 = k["y0"], k["y1"], k["z0"]
    S = mat("#c9ced2", 0.25, 0.8)
    b.cyl(S, 1.1, y1 - y0 - 0.5, (0, (y0 + y1) / 2, z0 + 1.2), "y", 14)
    for y in (y0 + 0.25, y1 - 0.25):
        b.sphere(S, 1.1, (0, y, z0 + 1.2), (1, 0.3, 1), 14, 6)
    b.box(DGREY, (-0.3, y0 + 0.5, z0 + 2.28), (0.3, y1 - 0.5, z0 + 2.34))
    for y in (y0 + 1.5, (y0 + y1) / 2, y1 - 1.5):
        b.zc(DGREY, 0.28, z0 + 2.3, z0 + 2.45, 0, y, 10)
    for sx in (-1, 1):
        b.box(ORANGE, (sx * 1.05 - 0.2, y0 + 0.6, z0 + 1.1), (sx * 1.05 + 0.07, y1 - 0.6, z0 + 1.3))
    b.box(ORANGE, (-0.2, y0 - 0.012, z0 + 0.3), (0.2, y0 + 0.05, z0 + 0.6))
    side_text(b, RED, "FUEL", 0.5, 1.12, (y0 + y1) / 2, z0 + 1.75)


def body_tipper(b, k):
    y0, y1, z0, hw = k["y0"], k["y1"], k["z0"], k["hw"]
    C = P_("#d8a01a")
    b.box(C, (-hw, y0, z0), (hw, y1, z0 + 0.12))
    for sx in (-1, 1):
        b.box(C, (sx * hw - 0.05 * (sx + 1), y0, z0), (sx * hw + 0.05 * (1 - sx), y1, z0 + 1.3))
        for i in range(5):
            y = y0 + 0.3 + i * (y1 - y0 - 0.6) / 4
            b.box(C, (sx * hw, y - 0.05, z0), (sx * (hw + 0.05), y + 0.05, z0 + 1.3))
    b.box(C, (-hw, y1 - 0.1, z0), (hw, y1, z0 + 1.6))
    b.box(C, (-hw, y1 - 0.1, z0 + 1.55), (hw, y1 + 0.9, z0 + 1.62))
    b.box(C, (-hw, y0, z0 + 0.1), (hw, y0 + 0.08, z0 + 1.3))
    b.prism(mat("#6a5a48", 0.95), [(y0 + 0.2, z0 + 1.1), (y0 + 1.5, z0 + 1.5), (y1 - 1.5, z0 + 1.55), (y1 - 0.2, z0 + 1.1)], -hw + 0.1, hw - 0.1)


def body_recovery(b, k):
    y0, y1, z0, hw = k["y0"], k["y1"], k["z0"], k["hw"]
    b.prism(GREY, [(y0 - 0.3, z0 - 0.15), (y0 - 0.3, z0 - 0.08), (y1, z0 + 0.22), (y1, z0)], -hw, hw)
    for sx in (-1, 1):
        b.box(YELLOW, (sx * hw - 0.06 * (sx + 1), y0, z0 - 0.05), (sx * hw + 0.06 * (1 - sx), y1, z0 + 0.3))
    b.box(DGREY, (-hw, y1 - 0.25, z0), (hw, y1, z0 + 1.3))
    b.box(AMBER, (-0.6, y1 - 0.2, z0 + 1.3), (0.6, y1 - 0.05, z0 + 1.42))
    b.zc(DGREY, 0.15, z0 + 0.2, z0 + 0.5, 0, y1 - 0.5, 10)
    side_text(b, RED, "RECOVERY", 0.2, hw + 0.01, (y0 + y1) / 2, z0 + 0.14)


def bus_body(name, L, W, H, P, *, win_z=(1.0, 2.2), nwin=7, open_top=False):
    b = Part(name)
    hw, yf = W / 2, L / 2
    b.box(P, (-hw, -yf, 0.3), (hw, yf, H))
    b.box(GLASS, (-hw + 0.1, yf - 0.01, win_z[0]), (hw - 0.1, yf + 0.015, win_z[1]))
    b.box(GLASS, (-hw + 0.2, -yf - 0.015, win_z[0] + 0.2), (hw - 0.2, -yf + 0.01, win_z[1]))
    for sx in (-1, 1):
        b.box(GLASS, (sx * hw - 0.008, -yf + 0.3, win_z[0]), (sx * hw + 0.012, yf - 0.3, win_z[1]))
        for i in range(nwin + 1):
            y = -yf + 0.3 + i * (L - 0.6) / nwin
            b.box(P, (sx * hw - 0.01, y - 0.05, win_z[0]), (sx * hw + 0.016, y + 0.05, win_z[1]))
        b.box(HEAD, (sx * (hw - 0.45), yf, 0.5), (sx * (hw - 0.15), yf + 0.02, 0.65))
        b.box(TAIL, (sx * (hw - 0.35), -yf - 0.02, 0.6), (sx * (hw - 0.1), -yf, 0.9))
    b.box(PLATE_W, (-0.26, yf, 0.35), (0.26, yf + 0.02, 0.46))
    b.box(PLATE_Y, (-0.26, -yf - 0.02, 0.35), (0.26, -yf, 0.46))
    return b


def buses():
    name = "airport shuttle bus"
    b = bus_body(name, 12.0, 2.55, 3.0, P_("#eeeeea"), win_z=(0.95, 2.35), nwin=8)
    for y in (-3.0, 0.5, 4.0):
        b.box(DGREY, (-1.275 - 0.014, y - 0.7, 0.35), (-1.275, y + 0.7, 2.4))
        b.box(GLASS, (-1.275 - 0.02, y - 0.6, 0.5), (-1.275, y + 0.6, 2.3))
        b.box(DGREY, (-1.3, y - 0.02, 0.35), (-1.275, y + 0.02, 2.4))
    for sx in (-1, 1):
        b.box(BLUE, (sx * 1.275 - 0.004, -6.0, 2.45), (sx * 1.275 + 0.014, 6.0, 2.8))
    side_text(b, WHITE, "TERMINAL SHUTTLE", 0.22, 1.283, 0, 2.62)
    b.box(BLACK, (-0.8, 6.0, 2.5), (0.8, 6.02, 2.85))
    b.text(AMBER, "TERMINALS", 0.2, (0, 6.025, 2.67), "+y")
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.48, 0.3, 1.1, [3.3, -3.6]), "low-floor airport shuttle bus 12 m, three doors on the nearside")
    name = "open-top tour bus"
    R = P_("#c8102e")
    b = bus_body(name, 10.5, 2.5, 3.0, R, win_z=(1.1, 2.2), nwin=6)
    b.box(DGREY, (-1.2, -5.2, 3.0), (1.2, 5.2, 3.02))
    for sx in (-1, 1):
        b.box(R, (sx * 1.25 - 0.06 * (sx + 1), -5.25, 3.0), (sx * 1.25 + 0.06 * (1 - sx), 5.25, 3.75))
        b.box(CHROME, (sx * 1.2 - 0.02, -5.2, 3.95), (sx * 1.2 + 0.02, 3.4, 3.99))
        for i in range(7):
            b.box(SEAT, (sx * 0.65 - 0.42, -4.6 + i * 1.1, 3.02), (sx * 0.65 + 0.42, -4.5 + i * 1.1, 3.9))
            b.box(SEAT, (sx * 0.65 - 0.42, -4.5 + i * 1.1, 3.02), (sx * 0.65 + 0.42, -4.1 + i * 1.1, 3.45))
    b.box(R, (-1.25, -5.25, 3.0), (1.25, -5.15, 3.75))
    b.box(R, (-1.25, 5.15, 3.0), (1.25, 5.25, 3.75))
    b.box(GLASS, (-1.2, 5.2, 3.75), (1.2, 5.23, 4.3))
    b.box(R, (-1.25, 3.4, 3.0), (1.25, 5.2, 4.35))
    b.box(GLASS, (-1.15, 5.2, 3.3), (1.15, 5.26, 4.2))
    b.box(DGREY, (-1.275, 3.5, 0.35), (-1.25, 4.6, 2.3))
    side_text(b, YELLOW, "CITY SIGHTSEEING TOUR", 0.3, 1.26, -0.8, 3.38)
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.5, 0.3, 1.08, [3.0, -3.2]), "open-top double-deck sightseeing bus, covered front section, door on the nearside")


def trailers():
    name = "horsebox"
    b = Part(name)
    S = mat("#c9ced2", 0.35, 0.6)
    b.box(S, (-0.9, -1.8, 0.5), (0.9, 1.3, 2.5))
    plan(b, S, [(-0.9, 1.3), (0.9, 1.3), (0.35, 2.0), (-0.35, 2.0)], 0.5, 2.5)
    b.box(DGREEN, (-0.92, -1.82, 0.5), (0.92, 1.32, 1.3))
    b.prism(WHITE, [(-0.9, 2.5), (-0.6, 2.7), (0.6, 2.7), (0.9, 2.5)], -1.8, 1.3, "y")
    b.box(DGREEN, (-0.85, -1.84, 0.5), (0.85, -1.8, 2.4))
    for sx in (-1, 1):
        b.box(GLASS, (sx * 0.9 - 0.01, 0.3, 1.8), (sx * 0.9 + 0.012, 1.0, 2.2))
        b.box(TRIM, (sx * 0.9, -1.1, 0.75), (sx * 1.15, 0.1, 0.8))
    rear_lights(b, 0.9, -1.84, 0.55)
    tube(b, DGREY, 0.04, (0, 2.0, 0.55), (0, 3.0, 0.5))
    b.zc(DGREY, 0.03, 0.05, 0.5, 0, 2.6, 6)
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.3, 0.2, 1.02, [0.05, -0.65], ["f", "r"]), "twin-axle two-horse trailer, ramp at rear, towbar at +y")
    name = "car transporter trailer"
    b = Part(name)
    b.box(DGREY, (-0.5, -6.5, 0.85), (0.5, 5.5, 1.05))
    for sx in (-1, 1):
        for z, ya, yb in ((1.1, -6.5, 6.5), (3.0, -6.3, 6.3)):
            b.box(P_("#c8102e"), (sx * 0.85 - 0.3, ya, z), (sx * 0.85 + 0.3, yb, z + 0.06))
        b.box(P_("#c8102e"), (sx * 1.22, -6.3, 1.1), (sx * 1.27, 6.3, 1.25))
        for y in (-6.0, -3.0, 0.0, 3.0, 6.0):
            b.box(P_("#c8102e"), (sx * 1.2, y - 0.05, 1.1), (sx * 1.28, y + 0.05, 3.06))
        b.box(P_("#c8102e"), (sx * 1.22, -6.3, 2.95), (sx * 1.27, 6.3, 3.06))
        tube(b, GREY, 0.04, (sx * 1.24, -6.0, 1.15), (sx * 1.24, -3.0, 3.0))
        tube(b, GREY, 0.04, (sx * 1.24, 3.0, 1.15), (sx * 1.24, 6.0, 3.0))
        b.box(DGREY, (sx * 0.6 - 0.05, 3.4, 0.0), (sx * 0.6 + 0.05, 3.5, 0.9))
        b.prism(GREY, [(-6.5, 1.1), (-6.5, 1.16), (-8.0, 0.1), (-8.0, 0.04)], sx * 0.85 - 0.3, sx * 0.85 + 0.3)
    b.zc(DGREY, 0.3, 0.9, 1.1, 0, 5.0, 10)
    rear_lights(b, 1.25, -6.5, 0.9)
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.4, 0.3, 1.05, [-3.0, -4.0, -5.0], ["t1", "t2", "t3"]), "two-deck car transporter semi-trailer, empty, kingpin at +y, ramps down at rear")


def small():
    name = "forklift"
    b = Part(name)
    b.box(ORANGE, (-0.55, -1.1, 0.2), (0.55, 0.5, 0.9))
    b.box(DGREY, (-0.57, -1.25, 0.25), (0.57, -1.0, 1.0))
    b.box(SEAT, (-0.25, -0.75, 0.9), (0.25, -0.25, 1.0))
    b.box(SEAT, (-0.25, -0.85, 0.9), (0.25, -0.75, 1.45))
    for sx in (-1, 1):
        for y in (-0.95, 0.35):
            tube(b, TRIM, 0.03, (sx * 0.5, y, 0.9), (sx * 0.5, y * 0.8, 2.1))
        b.box(DGREY, (sx * 0.38 - 0.05, 0.55, 0.05), (sx * 0.38 + 0.05, 0.65, 2.2))
        b.box(GREY, (sx * 0.25 - 0.05, 0.7, 0.05), (sx * 0.25 + 0.05, 1.75, 0.1))
        b.box(GREY, (sx * 0.25 - 0.05, 0.66, 0.05), (sx * 0.25 + 0.05, 0.72, 0.6))
    b.box(TRIM, (-0.55, -0.8, 2.08), (0.55, 0.32, 2.12))
    b.box(DGREY, (-0.5, 0.63, 0.35), (0.5, 0.68, 0.55))
    tube(b, TRIM, 0.02, (0, 0.2, 0.9), (0, 0.0, 1.25))
    b.cyl(TRIM, 0.15, 0.03, (0, 0.0, 1.27), "z", 10)
    b.zc(AMBER, 0.06, 2.12, 2.24, 0.3, -0.6, 8)
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.25, 0.18, 0.5, [0.25, -0.85]), "counterbalance forklift truck, forks at +y")
    name = "quad bike"
    b = Part(name)
    R = P_("#c8102e")
    b.box(TRIM, (-0.25, -0.8, 0.3), (0.25, 0.8, 0.55))
    b.box(R, (-0.3, 0.1, 0.55), (0.3, 0.75, 0.8))
    b.box(SEAT, (-0.2, -0.7, 0.55), (0.2, 0.1, 0.82))
    for sx in (-1, 1):
        for y in (0.6, -0.6):
            b.box(R, (sx * 0.25, y - 0.35, 0.62), (sx * 0.58, y + 0.35, 0.68))
        tube(b, TRIM, 0.015, (0, 0.3, 0.85), (sx * 0.38, 0.22, 1.02))
    tube(b, TRIM, 0.025, (0, 0.5, 0.6), (0, 0.3, 0.88))
    b.box(TRIM, (-0.4, -0.95, 0.72), (0.4, -0.55, 0.75))
    b.box(TRIM, (-0.4, 0.75, 0.7), (0.4, 1.0, 0.73))
    b.box(HEAD, (-0.15, 0.75, 0.62), (0.15, 0.77, 0.72))
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.28, 0.22, 0.45, [0.6, -0.6]), "farm quad bike with racks, 2 m long")
    name = "golf buggy"
    b = Part(name)
    b.box(WHITE, (-0.58, -1.15, 0.25), (0.58, 1.15, 0.55))
    b.prism(WHITE, [(1.15, 0.55), (0.6, 0.55), (0.6, 0.9), (1.0, 0.75)], -0.55, 0.55)
    b.box(TAN, (-0.52, -0.45, 0.55), (0.52, 0.05, 0.75))
    b.box(TAN, (-0.52, -0.55, 0.7), (0.52, -0.43, 1.2))
    b.box(WHITE, (-0.55, -1.15, 0.55), (0.55, -0.55, 0.8))
    for sx in (-1, 1):
        tube(b, TRIM, 0.02, (sx * 0.52, 0.75, 0.85), (sx * 0.52, 0.5, 1.85))
        tube(b, TRIM, 0.02, (sx * 0.52, -0.6, 0.8), (sx * 0.52, -0.6, 1.85))
        b.zc(mat("#27405f", 0.8), 0.12, 0.8, 1.55, sx * 0.25, -0.9, 8)
    b.box(GREEN, (-0.62, -0.8, 1.85), (0.62, 0.7, 1.9))
    tube(b, TRIM, 0.015, (-0.25, 0.65, 0.85), (-0.25, 0.4, 1.05))
    b.cyl(TRIM, 0.14, 0.025, (-0.25, 0.39, 1.06), "z", 10)
    root = b.finish()
    register(CAT, name, [root] + axles(name, root, 0.22, 0.18, 0.5, [0.8, -0.8]), "two-seat golf buggy with canopy and bags")
    name = "electric scooter"
    b = Part(name)
    b.box(TRIM, (-0.07, -0.35, 0.1), (0.07, 0.3, 0.14))
    tube(b, P_("#1fb8a0"), 0.02, (0, 0.33, 0.13), (0, 0.42, 1.1))
    tube(b, TRIM, 0.015, (-0.22, 0.42, 1.1), (0.22, 0.42, 1.1))
    b.box(TRIM, (-0.03, -0.55, 0.2), (0.03, -0.3, 0.22))
    root = b.finish()
    register(CAT, name, [root, wh(name, "f", 0.1, 0.04, (0, 0.45, 0.1), root), wh(name, "r", 0.1, 0.04, (0, -0.45, 0.1), root)], "hire-style stand-up electric scooter, 1.1 m")
    name = "skateboard"
    b = Part(name)
    D = mat("#2a2a2c", 0.9)
    b.box(D, (-0.1, -0.3, 0.09), (0.1, 0.3, 0.102))
    for sy in (-1, 1):
        b.prism(D, [(sy * 0.3, 0.09), (sy * 0.4, 0.13), (sy * 0.4, 0.142), (sy * 0.3, 0.102)], -0.1, 0.1)
        b.box(SILVER, (-0.08, sy * 0.22 - 0.02, 0.05), (0.08, sy * 0.22 + 0.02, 0.09))
        for sx in (-1, 1):
            b.cyl(P_("#e84a1a"), 0.027, 0.03, (sx * 0.09, sy * 0.22, 0.027), "x", 8)
    b.box(P_("#e84a1a"), (-0.1, -0.2, 0.085), (0.1, 0.2, 0.09))
    register(CAT, name, [b.finish()], "skateboard 0.8 m")
    name = "wheelchair"
    b = Part(name)
    b.box(NAVY, (-0.22, -0.2, 0.48), (0.22, 0.22, 0.52))
    b.box(NAVY, (-0.22, -0.22, 0.5), (0.22, -0.19, 0.92))
    for sx in (-1, 1):
        tube(b, CHROME, 0.012, (sx * 0.23, -0.22, 0.3), (sx * 0.23, -0.22, 0.95))
        tube(b, CHROME, 0.012, (sx * 0.23, -0.22, 0.95), (sx * 0.23, -0.34, 0.95))
        tube(b, CHROME, 0.012, (sx * 0.23, -0.22, 0.48), (sx * 0.23, 0.25, 0.48))
        tube(b, CHROME, 0.012, (sx * 0.23, 0.25, 0.48), (sx * 0.2, 0.42, 0.12))
        tube(b, CHROME, 0.012, (sx * 0.23, -0.2, 0.68), (sx * 0.23, 0.15, 0.68))
        b.box(TRIM, (sx * 0.16 - 0.06, 0.38, 0.1), (sx * 0.16 + 0.06, 0.52, 0.115))
        b.cyl(TRIM, 0.06, 0.03, (sx * 0.2, 0.3, 0.06), "x", 8)
    root = b.finish()
    objs = [root]
    for sx, s in ((-1, "l"), (1, "r")):
        p = Part(f"{name} wheel r{s}", (sx * 0.28, -0.12, 0.3))
        p.cyl(TYRE, 0.3, 0.025, (sx * 0.28, -0.12, 0.3), "x", 16)
        p.cyl(CHROME, 0.27, 0.027, (sx * 0.28, -0.12, 0.3), "x", 16)
        p.cyl(CHROME, 0.26, 0.012, (sx * 0.305, -0.12, 0.3), "x", 12)
        objs.append(p.finish(root))
    register(CAT, name, objs, "manual self-propelled wheelchair")


def hull(b, m, L, B, D, z0=0.0, stern=0.8, bow=0.35):
    """Pointed-bow hull: plan outline, stacked in two tapered layers."""
    yf, hb = L / 2, B / 2
    for i, (f, za, zb) in enumerate(((0.7, z0, z0 + D * 0.45), (1.0, z0 + D * 0.45, z0 + D))):
        w = hb * f
        plan(b, m, [(-w * stern, -yf + (0.25 if i == 0 else 0)), (w * stern, -yf + (0.25 if i == 0 else 0)), (w, -yf * 0.3), (w, yf * bow), (w * 0.6, yf * 0.75),
                    (0, yf - (0.5 if i == 0 else 0)), (-w * 0.6, yf * 0.75), (-w, yf * bow), (-w, -yf * 0.3)], za, zb)


def boats():
    name = "lifeboat"
    b = Part(name)
    hull(b, NAVY, 13.6, 4.5, 1.6)
    hull(b, ORANGE, 13.2, 4.3, 0.7, 1.6)
    b.box(ORANGE, (-1.5, -2.5, 2.3), (1.5, 2.2, 3.7))
    b.prism(ORANGE, [(2.2, 2.3), (3.6, 2.3), (2.6, 3.7), (2.2, 3.7)], -1.5, 1.5)
    b.prism(GLASS, [(3.4, 2.75), (3.44, 2.75), (2.72, 3.6), (2.68, 3.6)], -1.3, 1.3)
    for sx in (-1, 1):
        b.box(GLASS, (sx * 1.5 - 0.01, -1.8, 2.9), (sx * 1.5 + 0.012, 2.0, 3.5))
        b.box(GREY, (sx * 2.0, -5.5, 2.3), (sx * 2.05, 3.0, 3.1 - 0.75))
        b.box(GREY, (sx * 2.0, -5.5, 2.95), (sx * 2.05, 3.0, 3.0))
        for y in (-5.4, -3.4, -1.4, 0.6, 2.6):
            b.zc(GREY, 0.025, 2.3, 3.0, sx * 2.02, y, 6)
    b.box(WHITE, (-1.2, -2.0, 3.7), (1.2, 1.2, 3.9))
    b.zc(WHITE, 0.05, 3.9, 5.6, 0, -1.0, 6)
    b.box(WHITE, (-0.6, -1.05, 5.0), (0.6, -0.95, 5.06))
    b.zc(BLUEL, 0.07, 3.9, 4.05, 0.6, 0.6, 8)
    side_text(b, WHITE, "LIFEBOAT", 0.5, 1.51, -0.3, 2.6)
    register(CAT, name, [b.finish()], "all-weather lifeboat 13.6 m, orange superstructure on navy hull; keel at z=0, waterline about z=1.0")
    name = "fishing trawler"
    b = Part(name)
    H = P_("#1c5f8a")
    hull(b, mat("#7a1a1a", 0.7), 15.0, 5.0, 1.2)
    hull(b, H, 15.0, 5.2, 1.6, 1.2)
    b.box(WOOD, (-2.2, -6.5, 2.3), (2.2, 3.5, 2.82))
    b.box(WHITE, (-1.5, 0.5, 2.8), (1.5, 3.6, 5.0))
    b.box(WHITE, (-1.7, 0.3, 5.0), (1.7, 3.8, 5.1))
    b.box(GLASS, (-1.3, 3.6, 4.0), (1.3, 3.62, 4.7))
    for sx in (-1, 1):
        b.box(GLASS, (sx * 1.5 - 0.01, 1.0, 4.0), (sx * 1.5 + 0.012, 3.2, 4.7))
        tube(b, DGREY, 0.07, (sx * 1.2, -1.0, 2.8), (sx * 3.2, -3.5, 7.0))
        b.sphere(ORANGE, 0.3, (sx * 2.3, -5.0, 3.0), (1, 1, 1), 8, 5)
    b.zc(DGREY, 0.1, 5.1, 8.0, 0, 1.0, 8)
    tube(b, DGREY, 0.07, (0, 1.0, 6.0), (0, -5.5, 4.5))
    b.box(DGREY, (-1.0, -3.0, 2.8), (1.0, -2.0, 3.5))
    b.cyl(GREY, 0.5, 1.6, (0, -5.8, 3.3), "x", 10)
    b.box(mat("#2e8f6a", 0.9), (-1.2, -5.2, 2.8), (1.2, -3.5, 3.3))
    side_text(b, WHITE, "GY 214", 0.4, 2.31, 4.2, 2.3)
    register(CAT, name, [b.finish()], "inshore fishing trawler 15 m with wheelhouse, derricks and net drum")
    name = "jet ski"
    b = Part(name)
    hull(b, WHITE, 3.2, 1.15, 0.45, 0.0, 0.8, 0.2)
    plan(b, P_("#1fb8d8"), [(-0.4, -1.2), (0.4, -1.2), (0.42, 0.5), (0, 1.3), (-0.42, 0.5)], 0.45, 0.62)
    b.box(SEAT, (-0.2, -1.1, 0.62), (0.2, 0.1, 0.85))
    b.prism(P_("#1fb8d8"), [(0.1, 0.62), (0.9, 0.62), (0.55, 1.0), (0.25, 1.0)], -0.22, 0.22)
    tube(b, TRIM, 0.02, (-0.35, 0.35, 1.05), (0.35, 0.35, 1.05))
    register(CAT, name, [b.finish()], "sit-down personal watercraft 3.2 m; hull bottom at z=0")
    name = "canal dinghy"
    b = Part(name)
    G = mat("#e8e2d0", 0.6)
    hull(b, G, 2.6, 1.3, 0.1, 0.0, 0.85)
    yf, w = 1.3, 0.65
    pts = [(-w * 0.85, -yf), (w * 0.85, -yf), (w, -yf * 0.3), (w, yf * 0.35), (w * 0.6, yf * 0.75), (0, yf), (-w * 0.6, yf * 0.75), (-w, yf * 0.35), (-w, -yf * 0.3)]
    for i in range(len(pts)):
        p, q = Vector((*pts[i], 0)), Vector((*pts[(i + 1) % len(pts)], 0))
        d = (q - p).normalized() * 0.02
        nrm = Vector((-d.y, d.x, 0))
        plan(b, G, [tuple((p - d)[:2]), tuple((q + d)[:2]), tuple((q + d - nrm * 1.5)[:2]), tuple((p - d - nrm * 1.5)[:2])], 0.08, 0.45)
    plan(b, DGREEN, [(x * 1.03, y * 1.02) for x, y in pts], 0.43, 0.46)
    plan(b, mat("#5a4632", 0.9), [(x * 0.95, y * 0.96) for x, y in pts], 0.1, 0.13)
    for y in (-0.7, 0.2):
        b.box(WOOD, (-0.62, y - 0.1, 0.3), (0.62, y + 0.1, 0.33))
    b.box(DGREY, (-0.1, -1.5, 0.3), (0.1, -1.3, 0.7))
    tube(b, DGREY, 0.025, (0, -1.4, 0.3), (0, -1.45, -0.15))
    tube(b, DGREY, 0.015, (0, -1.3, 0.6), (0, -0.9, 0.65))
    register(CAT, name, [b.finish()], "small tender dinghy with outboard, 2.6 m")
    name = "hot air balloon"
    b = Part(name)
    b.sphere(RED, 8.5, (0, 0, 15.5), (1, 1, 1.08), 16, 10)
    b.cyl(RED, 2.0, 5.5, (0, 0, 6.0), "z", 16, r2=5.2)
    for i in range(8):
        a = i * math.pi / 4
        col = YELLOW if i % 2 == 0 else BLUE
        old = b.M
        b.M = old @ Matrix.Rotation(a, 4, "Z")
        b.sphere(col, 8.5, (0.12, 0, 15.5), (0.999, 0.19, 1.079), 8, 10)
        b.M = old
    b.cyl(BLACK, 2.02, 0.3, (0, 0, 3.3), "z", 16)
    b.box(TAN, (-0.75, -0.6, 0.0), (0.75, 0.6, 1.15))
    b.box(WOOD, (-0.78, -0.63, 1.1), (0.78, 0.63, 1.18))
    b.box(SILVER, (-0.25, -0.2, 2.2), (0.25, 0.2, 2.5))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(b, TRIM, 0.02, (sx * 0.72, sy * 0.57, 1.1), (sx * 0.25, sy * 0.2, 2.3), 5)
            tube(b, TRIM, 0.012, (sx * 0.25, sy * 0.2, 2.4), (sx * 1.4, sy * 1.4, 3.3), 5)
    register(CAT, name, [b.finish()], "hot air balloon, envelope 17 m across, 25 m tall, wicker basket at ground level (z=0)")


trains()
more_cars()
lorry("cement mixer lorry", 8.4, 2.5, "#e8e8e4", body_mixer, rear=(2.7, 1.35), note="concrete mixer truck with inclined drum and rear chute")
lorry("tanker lorry", 9.6, 2.5, "#c8102e", body_tanker, rear=(2.8, 1.45), note="rigid fuel tanker, three axles")
lorry("tipper truck", 8.2, 2.5, "#d8a01a", body_tipper, rear=(2.8, 1.45), note="eight-yard tipper with aggregate load")
lorry("recovery truck", 7.5, 2.4, "#f2d21b", body_recovery, rear=(2.0,), note="slide-bed vehicle recovery truck with amber beacon bar")
buses()
trailers()
small()
boats()


finish_pack("vehicles2")
