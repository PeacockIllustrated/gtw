import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from england_pack import *

# More English street, road, rail and town-centre furniture.
#   python3 assets/blender/england_street2.py <repo>/assets [--render]
I4 = Matrix.Identity(4)
BROWN = mat("#6b3f1d", 0.6)
MGREEN = mat("#0f6b45", 0.5)
MBLUE = mat("#1763b5", 0.5)
TARMAC = mat("#2e3033", 0.95)
STONE = mat("#b8ae98", 0.9)
BRICK = mat("#9a4a36", 0.9)
CAB_GREEN = mat("#2f4a35", 0.6)
BUFF = mat("#d9c27a", 0.9)
LEAF = mat("#1d5a2c", 0.9)
PINK = mat("#e0559a", 0.6)
PURPLE = mat("#7a3fa0", 0.6)
LRED = mat("#ff2a1a", 0.3, emit=2.0)
LGREEN = mat("#22e060", 0.3, emit=2.0)
SCREEN = mat("#7fd0ff", 0.2, emit=0.8)
BRONZE = mat("#5a4a2c", 0.4, 0.8)
WATER = mat("#3f8fc0", 0.1)
STEEL = mat("#b0b4b8", 0.35, 0.9)
SLEEPER = mat("#4a3a2c", 0.9)
BALLAST = mat("#6e6a64", 0.95)
HIVIS = mat("#d8e020", 0.5)
CREAM = mat("#efe6cc", 0.7)


def st(name, fn, note=""):
    p = Part(name)
    fn(p)
    p.M = I4
    register("street2", name, [p.finish()], note)


def rot_y(p, pos, deg):
    p.M = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(deg), 4, "Y")


def arrow(p, m, pos, deg, L=0.34, w=0.06, y=0.004):
    """Flat arrow in the xz plane, centred at pos, pointing up when deg=0."""
    rot_y(p, pos, deg)
    p.box(m, (-w / 2, -y, -L / 2), (w / 2, y, L / 2 - 0.1))
    p.prism(m, [(-0.12, L / 2 - 0.12), (0.12, L / 2 - 0.12), (0, L / 2 + 0.02)], -y, y, "y")
    p.M = I4


# ---------------------------------------------------------------- signs
def roundel(txt, size=0.3, ring=RED, note_post=True):
    def f(p):
        sign_post(p)
        p.cyl(ring, 0.3, 0.02, (0, 0, 2.1), "y", 24)
        p.cyl(WHITE, 0.235, 0.006, (0, 0.012, 2.1), "y", 24)
        p.text(BLACK, txt, size, (0, 0.017, 2.1), "+y")
    return f


def sign_stop(p):
    sign_post(p)
    p.M = Matrix.Translation((0, 0, 2.1)) @ Matrix.Rotation(math.radians(22.5), 4, "Y") @ Matrix.Translation((0, 0, -2.1))
    p.cyl(RED, 0.36, 0.02, (0, 0, 2.1), "y", 8)
    p.M = I4
    p.text(WHITE, "STOP", 0.19, (0, 0.012, 2.1), "+y")


def sign_zone20(p):
    sign_post(p, 2.3)
    p.box(WHITE, (-0.32, -0.01, 1.75), (0.32, 0.01, 2.65))
    p.cyl(RED, 0.25, 0.006, (0, 0.012, 2.3), "y", 24)
    p.cyl(WHITE, 0.195, 0.006, (0, 0.016, 2.3), "y", 24)
    p.text(BLACK, "20", 0.25, (0, 0.021, 2.3), "+y")
    p.text(BLACK, "ZONE", 0.15, (0, 0.012, 1.88), "+y")


def sign_one_way(p):
    sign_post(p)
    p.box(BLUE, (-0.38, -0.01, 1.92), (0.38, 0.01, 2.28))
    arrow(p, WHITE, (0, 0.014, 2.1), 90, L=0.5, w=0.09)


def sign_no_parking(waiting):
    def f(p):
        sign_post(p)
        p.cyl(RED, 0.3, 0.02, (0, 0, 2.1), "y", 24)
        p.cyl(BLUE, 0.235, 0.006, (0, 0.012, 2.1), "y", 24)
        for d in ((45, -45) if waiting else (45,)):
            rot_y(p, (0, 0.018, 2.1), d)
            p.box(RED, (-0.035, -0.003, -0.24), (0.035, 0.003, 0.24))
        p.M = I4
    return f


def sign_blue_arrow(deg):
    def f(p):
        sign_post(p)
        p.cyl(BLUE, 0.3, 0.02, (0, 0, 2.1), "y", 24)
        arrow(p, WHITE, (0, 0.014, 2.1), deg, L=0.34, w=0.07)
    return f


def warn(sym, size=0.2, sub=None):
    def f(p):
        sign_post(p)
        p.prism(RED, tri(0.4), 0, 0.02, "y")
        p.prism(WHITE, tri(0.27), 0.02, 0.026, "y")
        if callable(sym):
            sym(p)
        else:
            p.text(BLACK, sym, size, (0, 0.029, 2.05), "+y")
        if sub:
            p.box(WHITE, (-0.3, 0, 1.5), (0.3, 0.02, 1.66))
            p.text(BLACK, sub, 0.09, (0, 0.022, 1.58), "+y")
    return f


def man(p, x, z, s=1.0, m=BLACK, y=0.03):
    p.cyl(m, 0.03 * s, 0.006, (x, y, z + 0.2 * s), "y", 8)
    p.box(m, (x - 0.03 * s, y - 0.003, z + 0.07 * s), (x + 0.03 * s, y + 0.003, z + 0.165 * s))
    for d in (-1, 1):
        rot_y(p, (x + d * 0.012 * s, y, z + 0.075 * s), d * 20)
        p.box(m, (-0.014 * s, -0.003, -0.085 * s), (0.014 * s, 0.003, 0))
    p.M = I4


def sym_ped(p):
    man(p, 0, 1.95)
    for d in (-1, 1):
        p.box(BLACK, (d * 0.1 - 0.01, 0.027, 1.93), (d * 0.1 + 0.01, 0.033, 2.02))


def sym_school(p):
    man(p, -0.05, 1.95)
    man(p, 0.05, 1.95, 0.75)


def sym_works(p):
    man(p, -0.04, 1.95)
    p.prism(BLACK, [(0.02, 1.95), (0.14, 1.95), (0.08, 2.03)], 0.027, 0.033, "y")
    rot_y(p, (0.03, 0.03, 2.07), -40)
    p.box(BLACK, (-0.008, -0.003, -0.07), (0.008, 0.003, 0.07))
    p.M = I4


def sym_slip(p):
    p.box(BLACK, (-0.06, 0.027, 2.07), (0.06, 0.033, 2.14))
    p.box(BLACK, (-0.045, 0.027, 2.14), (0.045, 0.033, 2.19))
    for d in (-1, 1):
        for k in range(3):
            p.box(BLACK, (d * 0.045 - 0.012 + (k % 2) * 0.03 * d, 0.027, 1.94 + k * 0.04), (d * 0.045 + 0.012 + (k % 2) * 0.03 * d, 0.033, 1.97 + k * 0.04))


def sign_low_bridge(p):
    sign_post(p)
    p.prism(RED, tri(0.4), 0, 0.02, "y")
    p.prism(WHITE, tri(0.27), 0.02, 0.026, "y")
    p.text(BLACK, "4.4m", 0.1, (0, 0.029, 2.02), "+y")
    p.prism(BLACK, [(-0.04, 2.1), (0.04, 2.1), (0, 2.15)], 0.027, 0.033, "y")
    p.prism(BLACK, [(-0.04, 1.95), (0.04, 1.95), (0, 1.9)], 0.027, 0.033, "y")
    p.box(WHITE, (-0.3, 0, 1.5), (0.3, 0.02, 1.66))
    p.text(BLACK, "LOW BRIDGE", 0.075, (0, 0.022, 1.58), "+y")


def direction_sign(bg, border, lines, txtm=WHITE, w=2.4, h=1.3, z=2.3, num=None, numbg=None):
    def f(p):
        for x in (-w / 2 + 0.25, w / 2 - 0.25):
            p.zc(GREY, 0.05, 0, z + h, x=x, y=-0.06, segs=8)
        p.box(border, (-w / 2, -0.012, z), (w / 2, 0.012, z + h))
        p.box(bg, (-w / 2 + 0.04, 0.012, z + 0.04), (w / 2 - 0.04, 0.017, z + h - 0.04))
        n = len(lines)
        for i, t in enumerate(lines):
            p.text(txtm, t, min(0.2, h / (n + 1.2) * 0.75), (0.15 if num else 0, 0.02, z + h - (i + 1) * h / (n + 1)), "+y")
        if num:
            p.box(numbg or bg, (-w / 2 + 0.1, 0.017, z + h - 0.4), (-w / 2 + 0.62, 0.021, z + h - 0.12))
            p.text(YELLOW if numbg is None else WHITE, num, 0.17, (-w / 2 + 0.36, 0.024, z + h - 0.26), "+y")
    return f


def fingerpost(p):
    p.zc(WHITE, 0.05, 0, 2.7, segs=10)
    p.zc(BLACK, 0.065, 0, 0.5, segs=10)
    p.sphere(BLACK, 0.08, (0, 0, 2.74))
    for z, d, t in ((2.45, 1, "TOWN CENTRE 1"), (2.2, -1, "STATION ½")):
        x0, x1 = (0.05, 1.0) if d > 0 else (-1.0, -0.05)
        p.box(WHITE, (x0, -0.015, z - 0.09), (x1, 0.015, z + 0.09))
        tip = x1 if d > 0 else x0
        p.prism(WHITE, [(tip, z - 0.09), (tip + d * 0.1, z), (tip, z + 0.09)], -0.015, 0.015, "y")
        for y, fc in ((0.016, "+y"), (-0.016, "-y")):
            p.text(BLACK, t, 0.085, ((x0 + x1) / 2, y, z), fc)


def village_sign(p):
    for x in (-0.6, 0.6):
        p.zc(GREY, 0.04, 0, 1.9, x=x, y=-0.05, segs=8)
    p.box(BLACK, (-0.8, -0.012, 1.0), (0.8, 0.012, 1.9))
    p.box(WHITE, (-0.77, 0.012, 1.03), (0.77, 0.017, 1.87))
    p.text(BLACK, "LITTLE WICKHAM", 0.15, (0, 0.02, 1.62), "+y")
    p.text(BLACK, "PLEASE DRIVE", 0.1, (0, 0.02, 1.36), "+y")
    p.text(BLACK, "CAREFULLY", 0.1, (0, 0.02, 1.2), "+y")


def bus_lane_sign(p):
    sign_post(p, 2.2)
    p.box(BLUE, (-0.3, -0.01, 1.8), (0.3, 0.01, 2.6))
    p.box(WHITE, (-0.14, 0.01, 2.2), (0.14, 0.015, 2.42))
    p.box(BLUE, (-0.11, 0.015, 2.31), (0.11, 0.018, 2.39))
    for x in (-0.09, 0.09):
        p.cyl(WHITE, 0.03, 0.006, (x, 0.013, 2.2), "y", 8)
    p.text(WHITE, "BUS", 0.13, (0, 0.012, 2.02), "+y")
    p.text(WHITE, "LANE", 0.13, (0, 0.012, 1.89), "+y")


def bike(p, x, z, m, y=0.013, s=1.0):
    for d in (-1, 1):
        p.cyl(m, 0.075 * s, 0.006, (x + d * 0.11 * s, y, z), "y", 12)
    p.box(m, (x - 0.11 * s, y - 0.003, z + 0.07 * s), (x + 0.09 * s, y + 0.003, z + 0.1 * s))
    p.box(m, (x + 0.07 * s, y - 0.003, z + 0.08 * s), (x + 0.1 * s, y + 0.003, z + 0.19 * s))
    p.box(m, (x - 0.1 * s, y - 0.003, z + 0.1 * s), (x - 0.04 * s, y + 0.003, z + 0.15 * s))


def cycle_sign(p):
    sign_post(p)
    p.cyl(BLUE, 0.3, 0.02, (0, 0, 2.1), "y", 24)
    bike(p, 0, 2.04, WHITE, 0.015)
    for d in (-1, 1):
        p.cyl(BLUE, 0.05, 0.006, (d * 0.11, 0.019, 2.04), "y", 12)


def width_sign(p):
    roundel("2.0m", 0.15)(p)
    for d in (-1, 1):
        p.prism(BLACK, [(d * 0.215, 2.1), (d * 0.17, 2.13), (d * 0.17, 2.07)], 0.017, 0.023, "y")


def parking_sign(p):
    sign_post(p)
    p.box(BLUE, (-0.3, -0.01, 1.8), (0.3, 0.01, 2.4))
    p.text(WHITE, "P", 0.5, (0, 0.012, 2.1), "+y")


# ------------------------------------------------------ markings/surfaces
def zebra(p):
    for i in range(6):
        y = -1.5 + i * 0.6 - 0.15 + 0.15
        p.box(WHITE, (-1.2, -1.65 + i * 0.6, 0), (1.2, -1.35 + i * 0.6, 0.01))


def give_way_mark(p):
    for x in (-0.9, -0.3, 0.3, 0.9):
        p.box(WHITE, (x - 0.2, 0.9, 0), (x + 0.2, 1.1, 0.01))
    for d in (-1, 1):
        p.M = Matrix.Rotation(math.radians(d * 14), 4, "Z") @ Matrix.Translation((d * 0.0, 0, 0))
        p.box(WHITE, (d * 0.35 - 0.07, -1.2 + 0.0, 0), (d * 0.35 + 0.07, 0.25, 0.01)) if False else None
    p.M = I4
    # hollow triangle pointing towards -y
    for a, b in (((-0.6, 0.5), (0.6, 0.5)), ((-0.6, 0.5), (0, -1.3)), ((0.6, 0.5), (0, -1.3))):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        L = (b - a).length
        ang = math.atan2(b.y - a.y, b.x - a.x)
        p.M = Matrix.Translation((a + b) / 2) @ Matrix.Rotation(ang, 4, "Z")
        p.box(WHITE, (-L / 2, -0.06, 0), (L / 2, 0.06, 0.01))
    p.M = I4


def double_yellow(p):
    for y in (-0.09, 0.09):
        p.box(YELLOW, (-2, y - 0.05, 0), (2, y + 0.05, 0.01))


def box_junction(p):
    s = 2.0
    for a, b in (((-s, -s), (s, -s)), ((s, -s), (s, s)), ((s, s), (-s, s)), ((-s, s), (-s, -s))):
        lo = (min(a[0], b[0]) - 0.05, min(a[1], b[1]) - 0.05, 0)
        hi = (max(a[0], b[0]) + 0.05, max(a[1], b[1]) + 0.05, 0.01)
        p.box(YELLOW, lo, hi)
    for k in range(-3, 4):
        c = k * 1.0
        half = (2 * s - abs(c)) / math.sqrt(2) - 0.05
        for sg in (1, -1):
            p.M = Matrix.Translation(((c / 2), (-c / 2) * sg, 0)) @ Matrix.Rotation(sg * math.pi / 4, 4, "Z")
            p.box(YELLOW, (-half, -0.04, 0), (half, 0.04, 0.01))
    p.M = I4


def bus_cage(p):
    for i in range(6):
        for y in (-1.4, 1.4):
            p.box(YELLOW, (-5.5 + i * 2, y - 0.05, 0), (-4.5 + i * 2, y + 0.05, 0.01))
    for x in (-5.5, 5.5):
        p.box(YELLOW, (x - 0.05, -1.4, 0), (x + 0.05, 1.4, 0.01))
    p.M = Matrix.Translation((0, 0, 0.005)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    p.text(YELLOW, "BUS STOP", 1.3, (0, 0, 0), "+y", 0.01)
    p.M = I4


def speed_bump(p):
    p.prism(TARMAC, [(-0.5, 0), (-0.3, 0.07), (0.3, 0.07), (0.5, 0)], -1.5, 1.5, "x")
    for x in (-1.0, 0, 1.0):
        p.prism(WHITE, [(-0.5, 0.004), (-0.32, 0.074), (-0.32, 0.004)], x - 0.2, x + 0.2, "x")


def mini_roundabout(p):
    p.zc(WHITE, 1.2, 0, 0.05, segs=24, r2=0.9)
    p.zc(WHITE, 0.9, 0.05, 0.1, segs=24, r2=0.3)


def tactile(p):
    p.box(BUFF, (-0.2, -0.2, 0), (0.2, 0.2, 0.05))
    for i in range(6):
        for j in range(6):
            p.zc(BUFF, 0.0125, 0.05, 0.056, x=-0.167 + i * 0.0667, y=-0.167 + j * 0.0667, segs=6)


def drain(p):
    p.box(DGREY, (-0.22, -0.16, 0), (0.22, 0.16, 0.015))
    for i in range(7):
        p.box(BLACK, (-0.18 + i * 0.055, -0.12, 0.015), (-0.15 + i * 0.055, 0.12, 0.018))


def manhole(p):
    p.zc(DGREY, 0.32, 0, 0.015, segs=20)
    p.zc(TRIM, 0.27, 0.015, 0.02, segs=20)
    for i in range(-2, 3):
        p.box(DGREY, (-0.2, i * 0.09 - 0.015, 0.02), (0.2, i * 0.09 + 0.015, 0.024))


def cats_eyes(p):
    for i in range(5):
        y = -4 + i * 2
        p.box(WHITE, (-0.05, y - 0.06, 0), (0.05, y + 0.06, 0.02))
        p.box(mat("#e8ffe8", 0.1, emit=0.6), (-0.03, y - 0.062, 0.006), (0.03, y + 0.062, 0.016))


def kerb(p):
    p.prism(CONC, [(-0.075, 0), (0.075, 0), (0.075, 0.23), (-0.05, 0.25), (-0.075, 0.25)], -0.45, 0.45, "x")


def dropped_kerb(p):
    pts = [(-1.35, 0), (1.35, 0), (1.35, 0.25), (0.9, 0.25), (0.45, 0.1), (-0.45, 0.1), (-0.9, 0.25), (-1.35, 0.25)]
    p.prism(CONC, pts, -0.075, 0.075, "y")


# ------------------------------------------------------ crossings/control
def ped_head(p, z, y=0.1, x=0):
    p.box(BLACK, (x - 0.13, y - 0.1, z), (x + 0.13, y, z + 0.5))
    p.box(TRIM, (x - 0.1, y, z + 0.27), (x + 0.1, y + 0.004, z + 0.47))
    p.box(TRIM, (x - 0.1, y, z + 0.03), (x + 0.1, y + 0.004, z + 0.23))
    man(p, x, z + 0.25, 0.85, LRED, y + 0.008)
    man(p, x, z + 0.01, 0.85, LGREEN, y + 0.008)


def pelican(p):
    p.zc(GREY, 0.05, 0, 3.4, segs=8)
    p.box(BLACK, (-0.15, 0.05, 2.4), (0.15, 0.2, 3.3))
    for i, c in enumerate((LRED, AMBER, LGREEN)):
        p.cyl(c, 0.09, 0.02, (0, 0.2, 3.15 - i * 0.29), "y", 12)
    ped_head(p, 1.75, 0.15)
    p.box(YELLOW, (-0.08, 0.05, 1.0), (0.08, 0.13, 1.25))
    p.box(BLACK, (-0.06, 0.13, 1.13), (0.06, 0.134, 1.22))
    p.text(WHITE, "WAIT", 0.035, (0, 0.137, 1.175), "+y")
    p.cyl(CHROME, 0.025, 0.02, (0, 0.135, 1.06), "y", 10)


def ped_signal(p):
    p.zc(GREY, 0.045, 0, 2.5, segs=8)
    ped_head(p, 2.0, 0.145)


def speed_camera(p):
    p.zc(GREY, 0.07, 0, 3.0, segs=10)
    p.box(YELLOW, (-0.3, -0.45, 3.0), (0.3, 0.45, 3.6))
    p.box(BLACK, (-0.2, 0.45, 3.15), (0.2, 0.455, 3.5))
    p.cyl(GLASS, 0.08, 0.02, (-0.08, 0.46, 3.33), "y", 12)
    p.cyl(WHITE, 0.05, 0.02, (0.1, 0.46, 3.33), "y", 10)


def cctv(p):
    p.zc(GREY, 0.07, 0, 6.0, segs=10, r2=0.05)
    p.box(GREY, (-0.03, -0.03, 5.9), (0.03, 0.6, 5.96))
    p.sphere(WHITE, 0.14, (0, 0.6, 5.84))
    p.sphere(GLASS, 0.13, (0, 0.6, 5.78))
    p.box(DGREY, (-0.12, -0.12, 0.8), (0.12, 0.0, 1.3))


def height_barrier(p):
    for x in (-2.2, 2.2):
        p.box(YELLOW, (x - 0.06, -0.06, 0), (x + 0.06, 0.06, 2.3))
        p.box(BLACK, (x - 0.065, -0.065, 0), (x + 0.065, 0.065, 0.4))
    p.box(YELLOW, (-2.2, -0.05, 2.1), (2.2, 0.05, 2.3))
    p.box(WHITE, (-0.7, 0.05, 2.12), (0.7, 0.056, 2.28))
    p.text(BLACK, "MAX HEIGHT 2.1m", 0.11, (0, 0.058, 2.2), "+y")


def car_park_barrier(p):
    p.box(YELLOW, (-0.2, -0.2, 0), (0.2, 0.2, 1.05))
    p.box(DGREY, (-0.21, -0.21, 1.05), (0.21, 0.21, 1.1))
    p.box(WHITE, (0.2, 0.05, 0.86), (3.4, 0.09, 0.98))
    for i in range(4):
        p.box(RED, (0.5 + i * 0.75, 0.047, 0.857), (0.85 + i * 0.75, 0.093, 0.983))
    p.zc(GREY, 0.03, 0, 0.86, x=3.3, y=0.07, segs=6)


# ---------------------------------------------------------------- utilities
def telegraph(p):
    p.zc(WOOD, 0.13, 0, 8.0, segs=8, r2=0.09)
    for z in (7.5, 7.1):
        p.box(WOOD, (-0.7, -0.04, z - 0.04), (0.7, 0.04, z + 0.04))
        for x in (-0.6, -0.3, 0.3, 0.6):
            p.zc(WHITE, 0.03, z + 0.04, z + 0.14, x=x, segs=6)
            p.cyl(BLACK, 0.01, 0.8, (x, 0, z + 0.11), "y", 4)
    p.box(DGREY, (-0.1, 0.1, 2.6), (0.1, 0.2, 3.0))


def telecom_cabinet(p):
    p.box(DGREY, (-0.62, -0.2, 0), (0.62, 0.2, 0.1))
    p.box(CAB_GREEN, (-0.6, -0.18, 0.1), (0.6, 0.18, 1.25))
    p.box(CAB_GREEN, (-0.63, -0.21, 1.25), (0.63, 0.21, 1.3))
    p.box(TRIM, (-0.005, 0.18, 0.15), (0.005, 0.184, 1.2))
    for x in (-0.06, 0.06):
        p.box(CHROME, (x - 0.012, 0.18, 0.65), (x + 0.012, 0.2, 0.8))
    for i in range(4):
        p.box(TRIM, (-0.5, 0.18, 1.05 + i * 0.035), (-0.15, 0.183, 1.065 + i * 0.035))


def substation(p):
    p.box(CONC, (-1.1, -0.7, 0), (1.1, 0.7, 0.12))
    p.box(CAB_GREEN, (-1.0, -0.6, 0.12), (1.0, 0.6, 1.9))
    p.box(DGREY, (-1.05, -0.65, 1.9), (1.05, 0.65, 1.98))
    p.box(TRIM, (-0.005, 0.6, 0.2), (0.005, 0.604, 1.85))
    for x in (-0.5, 0.5):
        for i in range(5):
            p.box(TRIM, (x - 0.3, 0.6, 1.45 + i * 0.06), (x + 0.3, 0.604, 1.48 + i * 0.06))
    p.box(YELLOW, (0.2, 0.6, 0.75), (0.8, 0.606, 1.3))
    p.prism(BLACK, [(0.33, 0.95), (0.67, 0.95), (0.5, 1.25)], 0.606, 0.61, "y")
    p.prism(YELLOW, [(0.38, 0.98), (0.62, 0.98), (0.5, 1.19)], 0.61, 0.613, "y")
    p.text(BLACK, "!", 0.15, (0.5, 0.615, 1.05), "+y", 0.004)
    p.text(BLACK, "DANGER", 0.09, (0.5, 0.608, 0.87), "+y")


def ev_charger(p):
    p.box(DGREY, (-0.2, -0.13, 0), (0.2, 0.13, 0.08))
    p.box(WHITE, (-0.17, -0.1, 0.08), (0.17, 0.1, 1.5))
    p.box(mat("#22a05a", 0.5), (-0.17, -0.1, 1.5), (0.17, 0.1, 1.62))
    p.box(SCREEN, (-0.11, 0.1, 1.15), (0.11, 0.105, 1.38))
    p.text(mat("#22a05a", 0.5), "EV", 0.14, (0, 0.103, 0.95), "+y")
    p.cyl(BLACK, 0.05, 0.05, (0, 0.11, 0.7), "y", 10)
    p.box(BLACK, (0.17, -0.02, 0.3), (0.2, 0.02, 0.72))


def wall_post_box(p):
    p.box(BRICK, (-0.5, -0.12, 0), (0.5, 0.0, 1.8))
    p.box(PILLAR_RED, (-0.2, 0.0, 0.85), (0.2, 0.06, 1.5))
    p.box(BLACK, (-0.13, 0.06, 1.36), (0.13, 0.065, 1.4))
    p.box(WHITE, (-0.1, 0.06, 1.2), (0.1, 0.064, 1.3))
    p.box(PILLAR_RED, (-0.16, 0.06, 0.9), (0.16, 0.07, 1.15))
    p.text(GOLD, "POST", 0.06, (0, 0.066, 1.45), "+y")


def lamp_post_box(p):
    p.zc(DGREY, 0.07, 0, 4.5, segs=10)
    p.box(DGREY, (-0.04, -0.04, 4.4), (0.04, 0.7, 4.46))
    p.box(HEAD, (-0.08, 0.45, 4.36), (0.08, 0.72, 4.4))
    p.box(PILLAR_RED, (-0.15, 0.06, 1.0), (0.15, 0.3, 1.5))
    p.box(PILLAR_RED, (-0.17, 0.04, 1.5), (0.17, 0.32, 1.54))
    p.box(BLACK, (-0.1, 0.3, 1.4), (0.1, 0.304, 1.43))
    p.box(WHITE, (-0.08, 0.3, 1.24), (0.08, 0.304, 1.34))


def parcel_locker(p):
    p.box(DGREY, (-1.5, -0.3, 0), (1.5, 0.3, 0.08))
    p.box(YELLOW, (-1.5, -0.3, 0.08), (1.5, 0.3, 2.0))
    p.box(DGREY, (-1.55, -0.33, 2.0), (1.55, 0.4, 2.06))
    for i in range(6):
        for j in range(5):
            if i == 3 and j in (2, 3):
                continue
            x, z = -1.45 + i * 0.49, 0.14 + j * 0.37
            p.box(GREY, (x, 0.3, z), (x + 0.45, 0.305, z + 0.33))
    p.box(BLACK, (0.02, 0.3, 0.88), (0.47, 0.305, 1.58))
    p.box(SCREEN, (0.07, 0.305, 1.25), (0.42, 0.309, 1.52))
    p.text(BLACK, "PARCELS", 0.09, (-0.7, 0.31, 1.93), "+y") if False else None


def cash_machine(p):
    p.box(BRICK, (-0.7, -0.15, 0), (0.7, 0.0, 2.2))
    p.box(BLUE, (-0.45, 0.0, 0.7), (0.45, 0.05, 1.95))
    p.box(WHITE, (-0.4, 0.05, 1.7), (0.4, 0.055, 1.9))
    p.text(BLUE, "CASH", 0.14, (0, 0.058, 1.8), "+y")
    p.box(SCREEN, (-0.2, 0.05, 1.3), (0.2, 0.056, 1.6))
    p.prism(GREY, [(0.05, 0.95), (0.16, 1.0), (0.05, 1.2)], -0.25, 0.25, "x")
    p.box(BLACK, (0.26, 0.05, 1.4), (0.38, 0.056, 1.43))
    p.box(BLACK, (-0.3, 0.05, 0.8), (0.3, 0.056, 0.86))


def toilet_kiosk(p):
    p.zc(DGREY, 1.15, 0, 0.1, segs=16)
    p.zc(mat("#2a3a34", 0.5), 1.1, 0.1, 2.5, segs=16)
    p.zc(DGREY, 1.2, 2.5, 2.6, segs=16)
    p.zc(DGREY, 1.2, 2.6, 2.9, segs=16, r2=0.3)
    p.box(STEEL, (-0.45, 1.0, 0.1), (0.45, 1.11, 2.1))
    p.box(BLUE, (-0.45, 1.0, 2.15), (0.45, 1.115, 2.4))
    p.text(WHITE, "TOILET", 0.14, (0, 1.118, 2.275), "+y")
    p.box(LGREEN, (0.52, 1.0, 1.2), (0.6, 1.02, 1.28))


def bike_rack(p):
    p.box(CONC, (-1.5, -0.4, 0), (1.5, 0.4, 0.02))
    for i in range(4):
        x = -1.2 + i * 0.8
        for y in (-0.3, 0.3):
            p.zc(STEEL, 0.025, 0, 0.8, x=x, y=y, segs=6)
        p.cyl(STEEL, 0.025, 0.65, (x, 0, 0.8), "y", 6)


def cycle_hire(p):
    p.box(DGREY, (-2.0, -0.5, 0), (2.0, 0.5, 0.04))
    for i in range(4):
        x = -1.4 + i * 0.75
        p.box(GREY, (x - 0.08, -0.45, 0.04), (x + 0.08, -0.25, 0.75))
        p.box(LGREEN, (x - 0.03, -0.25, 0.6), (x + 0.03, -0.245, 0.66))
        if i != 2:
            for y in (-0.1, 0.75):
                p.cyl(TRIM, 0.3, 0.04, (x, y + 0.0, 0.34), "x", 12)
            p.box(RED, (x - 0.025, -0.1, 0.45), (x + 0.025, 0.75, 0.55))
            p.box(RED, (x - 0.02, 0.2, 0.5), (x + 0.02, 0.26, 0.85))
            p.box(BLACK, (x - 0.07, 0.12, 0.85), (x + 0.07, 0.36, 0.9))
            p.box(BLACK, (x - 0.22, -0.1, 0.95), (x + 0.22, -0.06, 0.99))
            p.box(RED, (x - 0.02, -0.1, 0.5), (x + 0.02, -0.06, 0.97))
    p.box(BLUE, (1.5, -0.35, 0.04), (1.9, -0.15, 1.8))
    p.box(SCREEN, (1.56, -0.15, 1.1), (1.84, -0.145, 1.4))
    p.text(WHITE, "HIRE", 0.1, (1.7, -0.147, 1.6), "+y")


def ad_totem(p):
    p.box(DGREY, (-0.7, -0.12, 0), (0.7, 0.12, 0.3))
    p.box(BLACK, (-0.65, -0.1, 0.3), (0.65, 0.1, 2.4))
    for y, f, s in ((0.1, "+y", 1), (-0.1, "-y", -1)):
        p.box(mat("#f08a2a", 0.4, emit=0.4), (-0.58, y, 0.4), (0.58, y + s * 0.005, 2.3))
        p.box(WHITE, (-0.45, y + s * 0.005, 1.5), (0.45, y + s * 0.01, 2.05))
        p.text(BLACK, "SALE", 0.3, (0, y + s * 0.012, 1.78), f)
        p.text(WHITE, "NOW ON", 0.18, (0, y + s * 0.007, 1.1), f)


def phone_kiosk(p):
    p.box(DGREY, (-0.5, -0.45, 0), (0.5, 0.45, 0.06))
    p.box(BLACK, (-0.45, -0.4, 0.06), (-0.4, 0.4, 2.3))
    p.box(BLACK, (-0.45, -0.4, 0.06), (0.45, -0.35, 2.3))
    p.box(GLASS, (0.41, -0.35, 0.4), (0.43, 0.4, 2.2))
    p.box(BLACK, (-0.5, -0.45, 2.3), (0.5, 0.45, 2.42))
    p.text(WHITE, "TELEPHONE", 0.08, (0, 0.452, 2.36), "+y")
    p.box(STEEL, (-0.2, -0.35, 1.0), (0.2, -0.25, 1.6))
    p.box(BLACK, (-0.17, -0.25, 1.1), (-0.1, -0.2, 1.5))
    p.box(SCREEN, (-0.03, -0.25, 1.35), (0.15, -0.245, 1.5))


def defib(p):
    p.box(BRICK, (-0.5, -0.12, 0), (0.5, 0.0, 1.9))
    p.box(YELLOW, (-0.22, 0.0, 1.0), (0.22, 0.14, 1.55))
    p.box(GLASS, (-0.15, 0.14, 1.12), (0.15, 0.144, 1.4))
    p.cyl(MGREEN, 0.07, 0.006, (0, 0.147, 1.26), "y", 12)
    p.box(WHITE, (-0.045, 0.15, 1.245), (0.045, 0.153, 1.275))
    p.box(WHITE, (-0.015, 0.15, 1.215), (0.015, 0.153, 1.305))
    p.box(MGREEN, (-0.2, 0.14, 1.44), (0.2, 0.144, 1.53))
    p.text(WHITE, "DEFIBRILLATOR", 0.04, (0, 0.146, 1.485), "+y")


def salt_spreader(p):
    for x in (-0.3, 0.3):
        p.cyl(TYRE, 0.15, 0.06, (x, 0, 0.15), "x", 10)
    p.prism(YELLOW, [(-0.25, 0.25), (0.25, 0.25), (0.35, 0.7), (-0.35, 0.7)], -0.26, 0.26, "y") if False else None
    p.prism(YELLOW, [(-0.2, 0.2), (0.2, 0.2), (0.3, 0.7), (-0.3, 0.7)], -0.26, 0.26, "x")
    p.box(WHITE, (-0.24, -0.28, 0.66), (0.24, 0.28, 0.69))
    for x in (-0.22, 0.22):
        rot_y(p, (0, 0, 0), 0)
        p.M = Matrix.Translation((x, -0.25, 0.45)) @ Matrix.Rotation(math.radians(35), 4, "X")
        p.box(DGREY, (-0.015, -0.015, 0), (0.015, 0.015, 0.75))
        p.M = I4
    p.cyl(DGREY, 0.018, 0.5, (0, -0.68, 1.065), "x", 6)


# -------------------------------------------------------------- town centre
def stall_frame(p, w=2.6, d=1.6):
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2):
            p.zc(STEEL, 0.025, 0, 2.1 if y < 0 else 2.0, x=x, y=y, segs=6)
    p.box(WOOD, (-w / 2, -d / 2 + 0.1, 0.8), (w / 2, d / 2, 0.86))
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        p.box(WOOD, (x - 0.03, -d / 2 + 0.15, 0), (x + 0.03, d / 2 - 0.05, 0.8))


def awning(p, c1, c2, w=2.6, d=1.6, n=8):
    sw = (w + 0.3) / n
    for i in range(n):
        x0 = -w / 2 - 0.15 + i * sw
        m = c1 if i % 2 == 0 else c2
        p.prism(m, [(-d / 2 - 0.1, 2.4), (d / 2 + 0.4, 2.0), (d / 2 + 0.4, 1.82), (d / 2 + 0.38, 1.82), (d / 2 + 0.38, 1.97), (-d / 2 - 0.1, 2.37)], x0, x0 + sw, "x")


def market_stall(c1, goods):
    def f(p):
        stall_frame(p)
        awning(p, c1, WHITE)
        p.box(c1, (-1.3, 0.78, 0.2), (1.3, 0.8, 0.8))
        goods(p)
    return f


def crates(p, cols, z=0.86, tilt=True):
    n = len(cols)
    for i, c in enumerate(cols):
        r, k = divmod(i, 5)
        x, y = -1.0 + k * 0.5, 0.45 - r * 0.5
        p.box(WOOD, (x - 0.22, y - 0.2, z), (x + 0.22, y + 0.2, z + 0.1))
        for a in (-0.11, 0, 0.11):
            for b in (-0.09, 0.09):
                p.sphere(c, 0.07, (x + a, y + b, z + 0.13), u=6, v=4)


def goods_general(p):
    for i, c in enumerate((BLUE, RED, YELLOW, GREEN, ORANGE)):
        x = -1.0 + i * 0.5
        p.box(c, (x - 0.18, 0.1, 0.86), (x + 0.18, 0.5, 0.98 + (i % 2) * 0.1))
        p.box(mat("#d8c8a8", 0.8), (x - 0.15, -0.45, 0.86), (x + 0.15, -0.1, 1.0))


def goods_fruit(p):
    cs = [mat(h, 0.6) for h in ("#d02a1e", "#f08a1a", "#e8d020", "#5aa02a", "#7a2a6a", "#c81e1e", "#3a8a2a", "#e0b040", "#f2a020", "#8a5a2a")]
    crates(p, cs)


def goods_flower(p):
    cs = [mat(h, 0.6) for h in ("#e03a6a", "#f2d21b", "#f2f2ee", "#a040c0", "#ff6a2a")]
    for i, c in enumerate(cs * 2):
        r, k = divmod(i, 5)
        x, y = -1.0 + k * 0.5, 0.45 - r * 0.55
        z = 0.86
        p.zc(DGREY, 0.13, z, z + 0.25, x=x, y=y, segs=8, r2=0.16)
        p.zc(LEAF, 0.15, z + 0.25, z + 0.42, x=x, y=y, segs=8, r2=0.2)
        for a in range(5):
            p.sphere(cs[(i + r) % 5], 0.075, (x + 0.11 * math.cos(a * 1.257), y + 0.11 * math.sin(a * 1.257), z + 0.46), u=6, v=4)
    for k in range(3):
        x = -0.9 + k * 0.9
        p.zc(BLACK, 0.2, 0, 0.35, x=x, y=1.15, segs=8)
        p.zc(LEAF, 0.2, 0.35, 0.55, x=x, y=1.15, segs=8, r2=0.26)
        for a in range(6):
            p.sphere(cs[k], 0.09, (x + 0.15 * math.cos(a * 1.05), 1.15 + 0.15 * math.sin(a * 1.05), 0.6), u=6, v=4)


def cafe_table(p):
    p.zc(DGREY, 0.22, 0, 0.03, segs=10)
    p.zc(DGREY, 0.03, 0, 0.72, segs=6)
    p.zc(STEEL, 0.4, 0.72, 0.75, segs=14)
    p.zc(WOOD, 0.02, 0.75, 2.3, segs=6)
    p.zc(RED, 1.2, 2.0, 2.35, segs=8, r2=0.03)
    for k in range(2):
        p.M = Matrix.Rotation(k * math.pi, 4, "Z")
        for x in (-0.18, 0.18):
            for y in (0.6, 0.95):
                p.zc(STEEL, 0.012, 0, 0.45 if y < 0.9 else 0.9, x=x, y=y, segs=4)
        p.box(WOOD, (-0.2, 0.58, 0.44), (0.2, 0.97, 0.47))
        p.box(WOOD, (-0.2, 0.94, 0.65), (0.2, 0.965, 0.9))
    p.M = I4


def a_board(p):
    for s, fc in ((1, "+y"), (-1, "-y")):
        p.M = Matrix.Rotation(s * math.radians(-14) + (0 if s > 0 else 0), 4, "X") if s > 0 else Matrix.Rotation(math.radians(14), 4, "X")
        y = s * 0.01
        p.box(WOOD, (-0.3, min(y, y + s * 0.03), 0), (0.3, max(y, y + s * 0.03), 1.0))
        p.box(BLACK, (-0.26, min(y + s * 0.03, y + s * 0.034), 0.12), (0.26, max(y + s * 0.03, y + s * 0.034), 0.95))
        p.text(WHITE, "COFFEE", 0.1, (0, y + s * 0.036, 0.75), fc)
        p.text(YELLOW, "& CAKE", 0.09, (0, y + s * 0.036, 0.55), fc)
        p.text(WHITE, "£3", 0.16, (0, y + s * 0.036, 0.3), fc)
    p.M = I4
    # the two leaves lean together at the top; shift so they meet
    return


def news_stand(p):
    p.box(DGREY, (-0.45, -0.25, 0), (0.45, 0.25, 0.05))
    p.prism(RED, [(-0.22, 0.05), (0.22, 0.05), (0.22, 0.5), (-0.1, 1.3), (-0.22, 1.3)], -0.42, 0.42, "x")
    p.M = Matrix.Translation((0, 0.065, 0.9)) @ Matrix.Rotation(math.radians(-21.8), 4, "X")
    p.box(WHITE, (-0.36, 0.0, -0.36), (0.36, 0.006, 0.36))
    p.text(BLACK, "DAILY NEWS", 0.09, (0, 0.008, 0.24), "+y")
    p.box(BLACK, (-0.3, 0.006, -0.05), (0.3, 0.009, 0.12))
    for i in range(4):
        p.box(DGREY, (-0.3, 0.006, -0.3 + i * 0.055), (0.3, 0.009, -0.275 + i * 0.055))
    p.M = I4


def war_memorial(p):
    for i, (s, h) in enumerate(((1.6, 0.2), (1.2, 0.2), (0.8, 0.2))):
        p.box(STONE, (-s, -s, i * 0.2), (s, s, i * 0.2 + h))
    p.box(STONE, (-0.45, -0.45, 0.6), (0.45, 0.45, 1.6))
    p.box(STONE, (-0.52, -0.52, 1.6), (0.52, 0.52, 1.7))
    p.box(DGREY, (-0.3, 0.45, 0.85), (0.3, 0.456, 1.4))
    p.text(STONE, "LEST WE", 0.08, (0, 0.458, 1.22), "+y")
    p.text(STONE, "FORGET", 0.08, (0, 0.458, 1.05), "+y")
    p.zc(STONE, 0.2, 1.7, 4.2, segs=8, r2=0.13)
    p.box(STONE, (-0.6, -0.11, 3.4), (0.6, 0.11, 3.65))
    p.zc(RED, 0.25, 0.6, 0.66, y=0.62, segs=12)
    p.zc(LEAF, 0.1, 0.66, 0.67, y=0.62, segs=8)


def statue(p):
    p.box(STONE, (-0.8, -0.8, 0), (0.8, 0.8, 0.25))
    p.box(STONE, (-0.55, -0.55, 0.25), (0.55, 0.55, 1.7))
    p.box(STONE, (-0.65, -0.65, 1.7), (0.65, 0.65, 1.85))
    p.box(BRONZE, (-0.3, 0.55, 0.8), (0.3, 0.556, 1.2))
    for x in (-0.12, 0.12):
        p.zc(BRONZE, 0.09, 1.85, 2.75, x=x, segs=8)
    p.box(BRONZE, (-0.26, -0.15, 2.7), (0.26, 0.15, 3.4))
    p.prism(BRONZE, [(-0.3, 2.2), (0.3, 2.2), (0.24, 3.3), (-0.24, 3.3)], -0.19, -0.15, "y")
    p.sphere(BRONZE, 0.15, (0, 0, 3.58))
    p.zc(BRONZE, 0.22, 3.68, 3.7, segs=10)
    p.zc(BRONZE, 0.13, 3.7, 3.88, segs=10)
    p.box(BRONZE, (-0.4, -0.07, 2.75), (-0.26, 0.07, 3.38))
    p.M = Matrix.Translation((0.33, 0.05, 3.3)) @ Matrix.Rotation(math.radians(-60), 4, "X")
    p.box(BRONZE, (-0.07, -0.07, -0.6), (0.07, 0.07, 0.05))
    p.M = I4


def clock_tower(p):
    p.box(STONE, (-1.5, -1.5, 0), (1.5, 1.5, 0.3))
    p.box(BRICK, (-1.0, -1.0, 0.3), (1.0, 1.0, 7.0))
    p.box(STONE, (-1.1, -1.1, 7.0), (1.1, 1.1, 7.3))
    p.box(STONE, (-0.95, -0.95, 7.3), (0.95, 0.95, 9.3))
    p.box(STONE, (-1.1, -1.1, 9.3), (1.1, 1.1, 9.5))

    def side(p):
        p.cyl(WHITE, 0.75, 0.04, (0, 0.96, 8.3), "y", 20)
        p.cyl(BLACK, 0.8, 0.02, (0, 0.95, 8.3), "y", 20)
        for k in range(12):
            rot_y(p, (0, 0.982, 8.3), k * 30)
            p.box(BLACK, (-0.02, -0.003, 0.58), (0.02, 0.003, 0.7))
        rot_y(p, (0, 0.986, 8.3), 60)
        p.box(BLACK, (-0.03, -0.003, -0.05), (0.03, 0.003, 0.6))
        rot_y(p, (0, 0.99, 8.3), -60)
        p.box(BLACK, (-0.04, -0.003, -0.05), (0.04, 0.003, 0.4))
        p.M = I4
        p.box(TRIM, (-0.2, 1.0, 4.0), (0.2, 1.01, 5.0))
        p.box(STONE, (-0.3, 1.0, 3.9), (0.3, 1.03, 4.0))

    for k in range(4):
        R = Matrix.Rotation(k * math.pi / 2, 4, "Z")
        # side() resets p.M, so bake rotation by wrapping
        _side_rot(p, side, R)
    p.box(WOOD, (-0.4, 1.0, 0.3), (0.4, 1.02, 2.2))
    p.M = Matrix.Rotation(math.pi / 4, 4, "Z")
    p.zc(DGREY, 1.56, 9.5, 11.5, segs=4, r2=0.02)
    p.M = I4
    p.zc(GOLD, 0.03, 11.4, 12.2, segs=6)
    p.sphere(GOLD, 0.1, (0, 0, 12.2))


def _side_rot(p, fn, R):
    """Run fn with every p.M assignment pre-multiplied by R."""
    class W:
        def __init__(s):
            s.__dict__["_m"] = I4

        def __getattr__(s, k):
            return getattr(p, k)

        def __setattr__(s, k, v):
            if k == "M":
                p.M = R @ v
            else:
                setattr(p, k, v)
    p.M = R
    fn(W())
    p.M = I4


def drinking_fountain(p):
    p.zc(STONE, 0.45, 0, 0.1, segs=8)
    p.zc(STONE, 0.22, 0.1, 0.85, segs=8)
    p.zc(STONE, 0.4, 0.85, 1.0, segs=8, r2=0.45)
    p.zc(WATER, 0.36, 1.0, 1.005, segs=8)
    p.zc(CHROME, 0.02, 1.0, 1.15, y=-0.25, segs=6)
    p.cyl(CHROME, 0.015, 0.12, (0, -0.2, 1.15), "y", 6)


def big_fountain(p):
    p.zc(STONE, 3.0, 0, 0.5, segs=20)
    p.zc(WATER, 2.75, 0.5, 0.505, segs=20)
    p.zc(STONE, 3.1, 0.5, 0.6, segs=20) if False else None
    for k in range(20):
        a = k * math.pi / 10
        p.M = Matrix.Rotation(a, 4, "Z")
        p.box(STONE, (2.75, -0.48, 0.5), (3.05, 0.48, 0.62))
    p.M = I4
    p.zc(STONE, 0.4, 0.5, 1.7, segs=10, r2=0.25)
    p.zc(STONE, 0.3, 1.7, 1.9, segs=14, r2=1.3)
    p.zc(WATER, 1.2, 1.9, 1.905, segs=14)
    p.zc(STONE, 0.2, 1.9, 2.8, segs=10, r2=0.12)
    p.zc(STONE, 0.15, 2.8, 2.95, segs=12, r2=0.6)
    p.zc(WATER, 0.52, 2.95, 2.955, segs=12)
    p.zc(mat("#bfe4f5", 0.1), 0.05, 2.95, 3.6, segs=6, r2=0.02)


def bandstand(p):
    p.zc(BRICK, 3.2, 0, 0.7, segs=8)
    p.zc(WOOD, 3.3, 0.7, 0.78, segs=8)
    for k in range(8):
        a = k * math.pi / 4
        x, y = 3.0 * math.cos(a), 3.0 * math.sin(a)
        p.zc(MGREEN, 0.07, 0.78, 3.6, x=x, y=y, segs=8)
        p.sphere(GOLD, 0.1, (x, y, 3.5))
        if k != 2:  # opening towards +y
            p.M = Matrix.Rotation(a + math.pi / 8, 4, "Z")
            L = 3.0 * math.sin(math.pi / 8)
            p.box(MGREEN, (2.74, -L, 1.6), (2.8, L, 1.66))
            p.box(MGREEN, (2.74, -L, 1.0), (2.8, L, 1.04))
            for j in range(-4, 5):
                p.box(MGREEN, (2.75, j * L / 4.5 - 0.015, 1.04), (2.79, j * L / 4.5 + 0.015, 1.6))
            p.M = I4
    p.M = Matrix.Rotation(math.pi / 8 + math.pi / 4, 4, "Z")
    p.M = I4
    p.zc(MGREEN, 3.5, 3.6, 3.75, segs=8)
    p.zc(DGREY, 3.6, 3.75, 5.2, segs=8, r2=0.3)
    p.zc(GOLD, 0.04, 5.1, 5.9, segs=6)
    p.sphere(GOLD, 0.14, (0, 0, 5.9))
    for i in range(3):
        p.box(STONE, (-0.9, 3.0 + i * 0.3 - 0.3, 0), (0.9, 3.3 + i * 0.3 - 0.3, 0.7 - (i + 1) * 0.175))


def xmas_tree(p):
    p.zc(RED, 0.5, 0, 0.5, segs=10, r2=0.6)
    p.zc(WOOD, 0.15, 0.5, 1.2, segs=8)
    cs = [mat(h, 0.3, emit=2.5) for h in ("#ff3020", "#ffd020", "#30a0ff", "#ff60c0", "#ffffff")]
    n = 0
    for i in range(5):
        z0 = 1.0 + i * 1.1
        r = 2.0 - i * 0.37
        p.zc(LEAF, r, z0, z0 + 1.6, segs=10, r2=0.15)
        for k in range(8 - i):
            a = k * 2 * math.pi / (8 - i) + i * 0.4
            t = 0.25 + 0.4 * (k % 2)
            rr = r + (0.15 - r) * t + 0.03
            p.sphere(cs[n % 5], 0.07, (rr * math.cos(a), rr * math.sin(a), z0 + 1.6 * t), u=6, v=4)
            n += 1
    for k in range(5):
        rot_y(p, (0, 0, 7.15), k * 72)
        p.prism(mat("#ffd84a", 0.3, emit=2.0), [(-0.09, 0), (0.09, 0), (0, 0.32)], -0.03, 0.03, "y")
    p.M = I4
    p.sphere(mat("#ffd84a", 0.3, emit=2.0), 0.11, (0, 0, 7.15), u=6, v=4)


def bunting(p):
    for x in (-3, 3):
        p.zc(WHITE, 0.04, 0, 3.6, x=x, segs=8)
        p.zc(DGREY, 0.2, 0, 0.1, x=x, segs=8)
        p.sphere(GOLD, 0.07, (x, 0, 3.62))
    cs = (RED, WHITE, BLUE)
    n = 15
    zs = lambda x: 3.5 - 0.6 * (1 - (x / 3) ** 2)
    for i in range(n):
        x0, x1 = -3 + i * 6 / n, -3 + (i + 1) * 6 / n
        z0, z1 = zs(x0), zs(x1)
        p.prism(BLACK, [(x0, z0), (x1, z1), (x1, z1 + 0.015), (x0, z0 + 0.015)], -0.006, 0.006, "y")
        p.prism(cs[i % 3], [(x0 + 0.04, z0), (x1 - 0.04, z1), ((x0 + x1) / 2, (z0 + z1) / 2 - 0.35)], -0.004, 0.004, "y")


def lamp_bin(p):
    p.zc(BLACK, 0.09, 0, 1.0, segs=10)
    p.zc(BLACK, 0.06, 1.0, 5.0, segs=10)
    p.box(BLACK, (-0.25, -0.03, 4.9), (0.25, 0.03, 4.96))
    for x in (-0.3, 0.3):
        p.zc(HEAD, 0.12, 4.6, 4.9, x=x, segs=8, r2=0.16)
        p.zc(BLACK, 0.18, 4.9, 4.98, x=x, segs=8)
    p.zc(BLACK, 0.2, 0.75, 1.3, y=0.27, segs=10)
    p.zc(BLACK, 0.22, 1.3, 1.34, y=0.27, segs=10)
    p.box(GOLD, (-0.1, 0.465, 1.0), (0.1, 0.475, 1.1))
    p.text(GOLD, "LITTER", 0.045, (0, 0.472, 1.18), "+y")


def bank(col, label, round_holes):
    def f(p):
        p.box(DGREY, (-0.8, -0.6, 0), (0.8, 0.6, 0.08))
        p.box(col, (-0.75, -0.55, 0.08), (0.75, 0.55, 1.75))
        p.prism(col, [(-0.75, 1.75), (0.75, 1.75), (0.55, 1.95), (-0.55, 1.95)], -0.55, 0.55, "y")
        if round_holes:
            for x in (-0.4, 0, 0.4):
                p.cyl(BLACK, 0.11, 0.01, (x, 0.552, 1.3), "y", 12)
        else:
            p.box(BLACK, (-0.4, 0.55, 1.2), (0.4, 0.556, 1.45))
            p.box(STEEL, (-0.42, 0.55, 1.45), (0.42, 0.6, 1.49))
        p.box(WHITE, (-0.6, 0.55, 0.5), (0.6, 0.555, 1.0))
        for i, t in enumerate(label):
            p.text(col, t, 0.14, (0, 0.558, 0.85 - i * 0.2), "+y")
    return f


# ---------------------------------------------------------------------- rail
def track(p):
    p.prism(BALLAST, [(-1.6, 0), (1.6, 0), (1.25, 0.2), (-1.25, 0.2)], -3, 3, "y")
    for i in range(10):
        y = -2.7 + i * 0.6
        p.box(SLEEPER, (-1.2, y - 0.12, 0.2), (1.2, y + 0.12, 0.27))
    for x in (-0.7175, 0.7175):
        p.box(DGREY, (x - 0.06, -3, 0.27), (x + 0.06, 3, 0.29))
        p.box(DGREY, (x - 0.01, -3, 0.29), (x + 0.01, 3, 0.4))
        p.box(STEEL, (x - 0.035, -3, 0.4), (x + 0.035, 3, 0.43))


def level_crossing(p):
    p.box(DGREY, (-0.25, -0.25, 0), (0.25, 0.25, 1.1))
    p.box(WHITE, (0.25, 0.02, 0.9), (4.6, 0.07, 1.05))
    for i in range(5):
        p.box(RED, (0.6 + i * 0.85, 0.017, 0.897), (1.0 + i * 0.85, 0.073, 1.053))
    for i in range(12):
        p.box(WHITE, (0.5 + i * 0.35, 0.03, 0.45), (0.52 + i * 0.35, 0.06, 0.9))
    p.box(WHITE, (0.4, 0.03, 0.43), (4.5, 0.06, 0.46))
    p.zc(GREY, 0.06, 0, 3.4, x=-0.8, segs=8)
    p.box(BLACK, (-1.3, 0.03, 2.3), (-0.3, 0.09, 3.3))
    p.box(WHITE, (-1.33, 0.02, 2.27), (-0.27, 0.03, 3.33))
    p.cyl(AMBER, 0.11, 0.02, (-0.8, 0.09, 2.55), "y", 12)
    for x in (-1.05, -0.55):
        p.cyl(LRED, 0.11, 0.02, (x, 0.09, 2.95), "y", 12)
    # St Andrew's cross
    for d in (35, -35):
        rot_y(p, (-0.8, 0.07, 3.75), d)
        p.box(WHITE, (-0.6, -0.01, -0.07), (0.6, 0.01, 0.07))
        for x in (-0.6, 0.45):
            p.box(RED, (x, -0.014, -0.074), (x + 0.15, 0.014, 0.074))
    p.M = I4
    p.zc(GREY, 0.06, 3.4, 3.8, x=-0.8, y=-0.02, segs=8)


def station_sign(p):
    for x in (-1.2, 1.2):
        p.zc(DGREY, 0.04, 0, 2.3, x=x, segs=8)
    p.box(DGREY, (-1.35, -0.03, 1.55), (1.35, 0.03, 2.25))
    for y, fc, s in ((0.03, "+y", 1), (-0.03, "-y", -1)):
        p.box(mat("#1a2f5a", 0.5), (-1.3, min(y, y + s * 0.005), 1.6), (1.3, max(y, y + s * 0.005), 2.2))
        p.text(WHITE, "CENTRAL", 0.36, (0, y + s * 0.008, 1.9), fc)


def platform(p):
    p.box(BRICK, (-4, -1.5, 0), (4, 1.4, 0.85))
    p.box(TARMAC, (-4, -1.5, 0.85), (4, 1.1, 0.9))
    p.box(CONC, (-4, 1.1, 0.85), (4, 1.55, 0.92))
    p.box(BUFF, (-4, 0.65, 0.9), (4, 1.05, 0.91))
    p.box(YELLOW, (-4, 0.45, 0.9), (4, 0.55, 0.91))
    p.box(WHITE, (-4, 1.45, 0.92), (4, 1.55, 0.925))


def platform_shelter(p):
    p.box(CONC, (-2.2, -0.9, 0), (2.2, 0.9, 0.04))
    for x in (-2.0, 0, 2.0):
        p.box(MGREEN, (x - 0.05, -0.8, 0.04), (x + 0.05, -0.7, 2.5))
    p.box(GLASS, (-2.0, -0.77, 0.9), (2.0, -0.75, 2.3))
    p.box(MGREEN, (-2.0, -0.78, 0.04), (2.0, -0.72, 0.9))
    for x in (-2.0, 2.0):
        p.box(GLASS, (x - 0.01, -0.7, 0.9), (x + 0.01, 0.3, 2.3))
        p.box(MGREEN, (x - 0.03, -0.7, 0.04), (x + 0.03, 0.3, 0.9))
        p.box(MGREEN, (x - 0.05, 0.3, 0.04), (x + 0.05, 0.4, 2.4))
    p.prism(MGREEN, [(-0.95, 2.55), (0.95, 2.35), (0.95, 2.43), (-0.95, 2.63)], -2.3, 2.3, "x")
    for x in (-1.5, 1.5):
        p.box(DGREY, (x - 0.03, -0.6, 0.04), (x + 0.03, -0.2, 0.45))
    p.box(WOOD, (-1.7, -0.65, 0.45), (1.7, -0.15, 0.5))
    p.box(WOOD, (-1.7, -0.7, 0.6), (1.7, -0.66, 0.95))


def rail_signal(p):
    p.box(CONC, (-0.3, -0.3, 0), (0.3, 0.3, 0.15))
    p.zc(GREY, 0.07, 0.15, 4.2, segs=8)
    p.box(BLACK, (-0.22, 0.05, 3.0), (0.22, 0.2, 4.4))
    p.box(BLACK, (-0.3, 0.0, 2.9), (0.3, 0.05, 4.5))
    for i, c in enumerate((AMBER, LGREEN, AMBER, LRED)):
        z = 4.2 - i * 0.33
        p.cyl(c if i in (1, 3) else mat("#4a3a10", 0.4), 0.1, 0.02, (0, 0.205, z), "y", 12)
        p.box(BLACK, (-0.12, 0.2, z + 0.1), (0.12, 0.32, z + 0.12))
    p.box(WHITE, (-0.15, 0.07, 2.4), (0.15, 0.09, 2.7))
    p.text(BLACK, "C12", 0.1, (0, 0.092, 2.55), "+y")
    for i in range(8):
        p.box(GREY, (-0.25, -0.12, 0.5 + i * 0.3), (0.0, -0.09, 0.53 + i * 0.3)) if False else None


def footbridge(p):
    col = MGREEN
    W = 5.0
    for x in (-W, W):
        for y in (-0.9, 0.9):
            p.box(col, (x - 0.1, y - 0.1, 0), (x + 0.1, y + 0.1, 5.0))
    p.box(col, (-W - 0.1, -1.0, 5.0), (W + 0.1, 1.0, 5.25))
    p.box(TARMAC, (-W, -0.85, 5.25), (W, 0.85, 5.27))
    for y in (-0.95, 0.95):
        p.box(col, (-W - 0.1, y - 0.04, 5.25), (W + 0.1, y + 0.04, 6.5))
    for s in (-1, 1):
        # stairs running along +y on each side... down towards outside in x
        n = 14
        for i in range(n):
            z = 5.25 - (i + 1) * 5.25 / n
            x0 = s * (W + 0.1 + i * 0.3)
            x1 = s * (W + 0.1 + (i + 1) * 0.3)
            p.box(CONC, (min(x0, x1), -0.85, max(z - 0.15, 0)), (max(x0, x1), 0.85, z + 5.25 / n))
        xa, xb = s * (W + 0.1), s * (W + 0.1 + n * 0.3)
        for y in (-0.9, 0.9):
            p.prism(col, [(xa, 4.9), (xb, -0.35 + 0.0), (xb, 1.0), (xa, 6.5)], y - 0.03, y + 0.03, "y") if False else None
            p.prism(col, [(xa, 6.2), (xb, 0.95), (xb, 1.05), (xa, 6.3)], y - 0.03, y + 0.03, "y")
            for i in range(0, n + 1, 2):
                x = s * (W + 0.1 + i * 0.3)
                z = 5.25 - i * 5.25 / n
                p.box(col, (x - 0.03, y - 0.03, max(z - 0.1, 0)), (x + 0.03, y + 0.03, z + 1.0))


# ------------------------------------------------------------ building site
def skip(p):
    pts = [(-1.2, 0.1), (1.2, 0.1), (1.9, 1.3), (-1.9, 1.3)]
    p.prism(YELLOW, pts, -0.85, 0.85, "y")
    p.prism(mat("#6a6258", 0.95), [(-1.8, 1.2), (1.8, 1.2), (1.2, 1.45), (-0.2, 1.5), (-1.2, 1.4)], -0.78, 0.78, "y")
    for y in (-0.87, 0.87):
        p.box(YELLOW, (-1.95, y - 0.03, 1.25), (1.95, y + 0.03, 1.35))
        for x in (-0.9, 0.9):
            p.box(DGREY, (x - 0.08, y - 0.06, 0.9), (x + 0.08, y + 0.06, 1.05))
    for x in (-0.9, 0.9):
        p.box(DGREY, (x - 0.1, -0.8, 0), (x + 0.1, 0.8, 0.1))
    p.box(WHITE, (-0.7, 0.85, 0.55), (0.7, 0.856, 0.9))
    p.text(BLACK, "SKIP HIRE", 0.17, (0, 0.859, 0.725), "+y")


def scaffold(p):
    for x in (-1.2, 1.2):
        for y in (-0.6, 0.6):
            p.zc(STEEL, 0.025, 0, 6.2, x=x, y=y, segs=6)
            p.box(WOOD, (x - 0.12, y - 0.12, 0), (x + 0.12, y + 0.12, 0.03))
    for z in (2.0, 4.0, 6.0):
        for y in (-0.6, 0.6):
            p.cyl(STEEL, 0.025, 2.6, (0, y, z), "x", 6)
        for x in (-1.2, 1.2):
            p.cyl(STEEL, 0.025, 1.4, (x, 0, z), "y", 6)
    for z in (2.03, 4.03):
        for k in range(5):
            p.box(mat("#c9a26a", 0.9), (-1.3, -0.57 + k * 0.23, z), (1.3, -0.36 + k * 0.23, z + 0.04))
        p.cyl(STEEL, 0.025, 2.6, (0, 0.6, z + 1.0), "x", 6)
        p.cyl(STEEL, 0.025, 2.6, (0, 0.6, z + 0.5), "x", 6)
        p.box(mat("#c9a26a", 0.9), (-1.3, 0.56, z + 0.04), (1.3, 0.59, z + 0.2))
    L = math.hypot(2.4, 2.0)
    p.M = Matrix.Translation((0, 0.63, 1.0)) @ Matrix.Rotation(-math.atan2(2.0, 2.4), 4, "Y")
    p.cyl(STEEL, 0.025, L, (0, 0, 0), "x", 6)
    p.M = I4
    for k in range(7):
        p.cyl(STEEL, 0.02, 0.5, (-0.9, -0.6 + 0.0, 0.3 + k * 0.28), "x", 5) if False else None


def heras(p):
    for x in (-1.7, 1.7):
        p.zc(STEEL, 0.02, 0.1, 2.0, x=x, segs=6)
        p.box(CONC, (x - 0.12, -0.35, 0), (x + 0.12, 0.35, 0.12))
    for z in (0.2, 2.0):
        p.cyl(STEEL, 0.02, 3.4, (0, 0, z), "x", 6)
    for i in range(1, 17):
        x = -1.7 + i * 0.2
        p.box(STEEL, (x - 0.005, -0.005, 0.2), (x + 0.005, 0.005, 2.0))
    for i in range(1, 6):
        p.box(STEEL, (-1.7, -0.005, 0.2 + i * 0.3 - 0.005), (1.7, 0.005, 0.2 + i * 0.3 + 0.005))
    p.box(YELLOW, (-0.4, 0.008, 1.2), (0.4, 0.014, 1.7))
    p.text(BLACK, "DANGER", 0.11, (0, 0.016, 1.55), "+y")
    p.text(BLACK, "KEEP OUT", 0.1, (0, 0.016, 1.35), "+y")


def portaloo(p):
    c = mat("#1f6fb5", 0.5)
    p.box(DGREY, (-0.6, -0.6, 0), (0.6, 0.6, 0.1))
    p.box(c, (-0.55, -0.55, 0.1), (0.55, 0.55, 2.15))
    p.prism(WHITE, [(-0.6, 2.15), (0.6, 2.15), (0.5, 2.3), (-0.5, 2.3)], -0.6, 0.6, "y")
    p.box(WHITE, (-0.4, 0.55, 0.2), (0.4, 0.56, 2.0))
    p.box(BLACK, (0.27, 0.56, 1.0), (0.33, 0.59, 1.15))
    p.box(LGREEN, (0.25, 0.56, 1.2), (0.35, 0.565, 1.26))
    p.text(c, "WC", 0.2, (-0.05, 0.562, 1.65), "+y")
    p.zc(DGREY, 0.05, 2.3, 2.5, x=-0.35, y=-0.35, segs=6)


def site_cabin(p):
    c = mat("#3e6a52", 0.6)
    for x in (-2.6, 2.6):
        p.box(DGREY, (x - 0.1, -1.1, 0), (x + 0.1, 1.1, 0.2))
    p.box(c, (-3, -1.2, 0.2), (3, 1.2, 2.7))
    p.box(DGREY, (-3.05, -1.25, 2.7), (3.05, 1.25, 2.78))
    for i in range(29):
        p.box(mat("#35594a", 0.6), (-2.95 + i * 0.2, 1.2, 0.25), (-2.9 + i * 0.2, 1.21, 2.65))
    p.box(WHITE, (-2.5, 1.21, 0.25), (-1.6, 1.225, 2.3))
    p.box(BLACK, (-1.75, 1.225, 1.2), (-1.7, 1.26, 1.35))
    for x in (0.3, 1.9):
        p.box(WHITE, (x - 0.6, 1.21, 1.2), (x + 0.6, 1.225, 2.2))
        p.box(GLASS, (x - 0.52, 1.225, 1.28), (x + 0.52, 1.23, 2.12))
        for k in range(5):
            p.box(STEEL, (x - 0.5 + k * 0.25, 1.23, 1.28), (x - 0.48 + k * 0.25, 1.24, 2.12))
    p.box(WHITE, (-1.2, 1.21, 1.6), (-0.5, 1.225, 2.1))
    p.text(BLACK, "SITE", 0.14, (-0.85, 1.228, 1.95), "+y")
    p.text(BLACK, "OFFICE", 0.12, (-0.85, 1.228, 1.75), "+y")
    p.box(DGREY, (-2.5, 1.2, 0), (-1.6, 1.6, 0.2))


def digger(p):
    for x in (-0.9, 0.9):
        p.box(TRIM, (x - 0.22, -1.4, 0.1), (x + 0.22, 1.4, 0.6))
        for y in (-1.4, 1.4):
            p.cyl(TRIM, 0.3, 0.44, (x, y, 0.35), "x", 10)
        for y in (-0.9, -0.3, 0.3, 0.9):
            p.cyl(DGREY, 0.14, 0.46, (x, y, 0.3), "x", 8)
    p.box(DGREY, (-0.7, -0.9, 0.3), (0.7, 0.9, 0.7))
    p.zc(DGREY, 0.6, 0.7, 0.85, segs=12)
    p.box(YELLOW, (-1.15, -1.6, 0.85), (1.15, 1.1, 1.5))
    p.box(DGREY, (-1.1, -1.7, 0.9), (1.1, -1.6, 1.45))
    p.box(YELLOW, (0.2, -1.5, 1.5), (1.15, 0.3, 1.95))
    p.box(YELLOW, (-1.1, -0.5, 1.5), (-0.2, 1.05, 2.75))
    p.box(GLASS, (-1.06, 1.05, 1.6), (-0.24, 1.06, 2.65))
    p.box(GLASS, (-1.11, -0.4, 1.9), (-1.1, 0.95, 2.65))
    p.box(GLASS, (-0.2, -0.4, 1.9), (-0.19, 0.95, 2.65))
    p.box(DGREY, (-1.15, -0.55, 2.75), (-0.15, 1.1, 2.82))
    p.cyl(AMBER, 0.08, 0.12, (-0.65, 0, 2.88), "z", 8)

    def seg(a, b, w, m):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        ang = math.atan2(b.z - a.z, b.y - a.y)
        p.M = Matrix.Translation((a + b) / 2) @ Matrix.Rotation(ang, 4, "X")
        p.box(m, (-0.16, -L / 2, -w / 2), (0.16, L / 2, w / 2))
        p.M = I4

    A, B, C, D = (0.45, 0.6, 1.3), (0.45, 2.6, 3.6), (0.45, 4.6, 3.0), (0.45, 4.9, 0.9)
    seg(A, B, 0.4, YELLOW)
    seg(B, C, 0.4, YELLOW)
    seg(C, D, 0.3, YELLOW)
    seg((0.45, 1.6, 2.9), (0.45, 3.4, 3.75), 0.12, CHROME)
    seg((0.45, 4.5, 3.4), (0.45, 4.95, 2.2), 0.12, CHROME)
    for q in (B, C):
        p.cyl(DGREY, 0.22, 0.4, q, "x", 10)
    p.prism(DGREY, [(4.9, 1.0), (5.1, 0.6), (4.9, 0.1), (4.2, 0.05), (4.3, 0.25), (4.7, 0.4), (4.6, 0.9)], 0.1, 0.8, "x")


# ----------------------------------------------------------------- build all
def build():
    st("sign stop", sign_stop, "octagon")
    st("sign speed 50", roundel("50"))
    st("sign speed 60", roundel("60"))
    st("sign speed 70", roundel("70"))
    st("sign 20 zone", sign_zone20)
    st("sign one way", sign_one_way)
    st("sign no parking", sign_no_parking(False), "no waiting roundel, single bar")
    st("sign no stopping", sign_no_parking(True), "clearway, crossed bars")
    st("sign keep left", sign_blue_arrow(135))
    st("sign turn left ahead", sign_blue_arrow(90))
    st("sign ahead only", sign_blue_arrow(0))
    st("sign pedestrian crossing", warn(sym_ped))
    st("sign school", warn(sym_school, sub="School"))
    st("sign roadworks", warn(sym_works))
    st("sign slippery road", warn(sym_slip))
    st("sign low bridge", sign_low_bridge)
    st("sign width restriction", width_sign)
    st("sign motorway direction", direction_sign(MBLUE, WHITE, ["The NORTH", "Leeds", "Sheffield"], num="M1", w=2.8, h=1.6, z=2.4))
    st("sign primary route direction", direction_sign(MGREEN, WHITE, ["Oxford", "Reading"], num="A34", w=2.4, h=1.2))
    st("sign local direction", direction_sign(WHITE, BLACK, ["Town centre", "Station"], txtm=BLACK, w=2.0, h=0.9, z=2.1))
    st("sign tourist brown", direction_sign(BROWN, WHITE, ["Castle", "& Gardens"], w=1.8, h=0.8, z=2.1))
    st("fingerpost", fingerpost, "white local direction fingerpost")
    st("village name sign", village_sign)
    st("sign bus lane", bus_lane_sign)
    st("sign cycle route", cycle_sign)
    st("sign parking", parking_sign)
    st("zebra crossing marking", zebra, "2.4 m wide, lay across the road")
    st("give way marking", give_way_mark)
    st("double yellow line", double_yellow, "4 m section")
    st("box junction marking", box_junction, "4 m patch")
    st("bus stop cage marking", bus_cage)
    st("speed bump", speed_bump)
    st("mini roundabout dome", mini_roundabout)
    st("tactile paving slab", tactile)
    st("drain grate", drain)
    st("manhole cover", manhole)
    st("cats eyes strip", cats_eyes, "5 studs at 2 m spacing")
    st("kerb section", kerb)
    st("dropped kerb", dropped_kerb)
    st("pelican crossing signal", pelican)
    st("pedestrian signal", ped_signal)
    st("speed camera", speed_camera)
    st("cctv pole", cctv)
    st("height barrier", height_barrier)
    st("car park barrier", car_park_barrier)
    st("telegraph pole", telegraph)
    st("telecom street cabinet", telecom_cabinet)
    st("electricity substation", substation)
    st("ev charging point", ev_charger)
    st("wall post box", wall_post_box)
    st("lamp post box", lamp_post_box)
    st("parcel locker", parcel_locker)
    st("cash machine", cash_machine)
    st("public toilet kiosk", toilet_kiosk)
    st("bike rack", bike_rack, "Sheffield stands")
    st("cycle hire dock", cycle_hire)
    st("advertising totem", ad_totem)
    st("phone kiosk modern", phone_kiosk)
    st("defibrillator cabinet", defib)
    st("salt spreader", salt_spreader)
    st("market stall red", market_stall(RED, goods_general))
    st("market stall blue", market_stall(BLUE, goods_general))
    st("market stall green", market_stall(GREEN, goods_general))
    st("fruit and veg stall", market_stall(mat("#2c7a3a", 0.5), goods_fruit))
    st("flower stall", market_stall(PINK, goods_flower))
    st("cafe table set", cafe_table)
    st("a board sign", a_board)
    st("newspaper stand", news_stand)
    st("war memorial cross", war_memorial)
    st("statue on plinth", statue)
    st("town clock tower", clock_tower)
    st("drinking fountain", drinking_fountain)
    st("large fountain", big_fountain)
    st("bandstand", bandstand)
    st("christmas tree", xmas_tree)
    st("bunting", bunting)
    st("lamp post with bin", lamp_bin)
    st("clothing bank", bank(mat("#6a2a8a", 0.5), ["CLOTHES", "& SHOES"], False))
    st("bottle bank", bank(mat("#1f6b3a", 0.5), ["GLASS", "BOTTLES"], True))
    st("railway track", track, "6 m straight")
    st("level crossing barrier", level_crossing)
    st("station name sign", station_sign)
    st("platform section", platform, "8 m, track side is +y")
    st("platform shelter", platform_shelter)
    st("railway signal", rail_signal)
    st("railway footbridge", footbridge)
    st("skip", skip)
    st("scaffolding bay", scaffold)
    st("heras fence panel", heras)
    st("portable toilet", portaloo)
    st("site cabin", site_cabin)
    st("digger", digger)


build()
finish_pack("street2")
