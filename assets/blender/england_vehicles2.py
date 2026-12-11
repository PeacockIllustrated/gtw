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


# ------------------------------------------------------------ lorries
def cab(b, P, yf, clen, W, z0, H, plate=True):
    hw = W / 2
    zs = z0 + 0.95
    b.prism(P, [(yf, z0), (yf, zs), (yf - 0.22, H), (yf - clen, H), (yf - clen, z0)], -hw, hw)
    sl = lambda z: yf - 0.22 * (z - zs) / (H - zs)
    za, zb = zs + 0.06, H - 0.12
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
    b.prism(BLACK, [(6.0, 0.0), (7.6, 0.75), (7.6, 0.95), (6.0, 0.95)], -hw, hw)
    b.prism(BLACK, [(-7.0, 0.0), (-7.6, 0.7), (-7.6, 0.95), (-7.0, 0.95)], -hw, hw)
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
    b.prism(H, [(1.0, 0.0), (1.9, 0.55), (1.0, 0.5)], -0.65, -0.6)
    b.prism(H, [(1.0, 0.0), (1.9, 0.55), (1.0, 0.5)], 0.6, 0.65)
    b.prism(H, [(1.0, 0.0), (1.9, 0.55), (1.9, 0.5), (1.0, 0.06)], -0.6, 0.6)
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

finish_pack("vehicles2")
