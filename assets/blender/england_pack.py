# English street asset pack for GTW, built procedurally in Blender: British
# vehicles, street furniture and pedestrians, all low-poly with flat colours.
#
#   python3 assets/blender/england_pack.py <repo>/assets [--render]
#   (needs `pip install bpy`), or
#   blender -b --factory-startup --python assets/blender/england_pack.py -- <repo>/assets [--render]
#
# Writes assets/england_pack/{vehicles,props,people}/*.glb, manifest.json and
# assets/blender/england_pack.blend. With --render also preview.png.
#
# Conventions (same as src/carmesh.rs once exported): metres, +y up, nose
# towards -z, origin on the ground under the centre. In Blender that is z up
# and nose towards +y. Vehicles keep their wheels as separate child nodes
# ("wheel fl" ...) with the origin on the axle so the game can spin and steer
# them. People are rigid pieces parented at their joints (hip, knee, shoulder,
# elbow, neck), which is what src/avatar.rs animates. Colours are plain
# materials (base colour, roughness, metallic, emission), no textures.
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT_ASSETS = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.abspath("assets")
RENDER = "--render" in argv
PACK = os.path.join(OUT_ASSETS, "england_pack")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
COL = scene.collection


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


_mats = {}


def mat(hexs, rough=0.6, metal=0.0, emit=0.0):
    key = (hexs, rough, metal, emit)
    if key in _mats:
        return _mats[key]
    h = hexs.lstrip("#")
    rgb = [lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m = bpy.data.materials.new("c_" + h + ("_e" if emit else "") + ("_m" if metal else ""))
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    _mats[key] = m
    return m


# shared palette
GLASS = mat("#1b2a33", 0.08)
TYRE = mat("#141414", 0.9)
HUB = mat("#b9bcc0", 0.35, 0.8)
TRIM = mat("#1a1a1c", 0.7)
CHROME = mat("#d5d8dc", 0.2, 1.0)
HEAD = mat("#fff6d8", 0.2, emit=1.5)
TAIL = mat("#c0120f", 0.3, emit=0.8)
AMBER = mat("#ff9a1a", 0.3, emit=1.0)
PLATE_W = mat("#f4f4f0", 0.5)
PLATE_Y = mat("#f5cf1b", 0.5)
WHITE = mat("#f2f2ee", 0.5)
BLACK = mat("#101012", 0.6)
RED = mat("#c8102e", 0.45)
PILLAR_RED = mat("#b90f22", 0.45)
GREY = mat("#8a8f94", 0.6, 0.3)
DGREY = mat("#3a3d40", 0.6, 0.3)
GOLD = mat("#c9a227", 0.35, 0.8)
BLUE = mat("#1d4f9c", 0.5)
YELLOW = mat("#f2d21b", 0.5)
GREEN = mat("#1f6b3a", 0.5)
WOOD = mat("#7a5230", 0.8)
CONC = mat("#a9a79f", 0.9)
ORANGE = mat("#f26a1b", 0.5)

ROT = {"z": Matrix.Identity(4), "x": Matrix.Rotation(math.pi / 2, 4, "Y"), "y": Matrix.Rotation(math.pi / 2, 4, "X")}
FACE = {"+y": 0.0, "-y": math.pi, "+x": -math.pi / 2, "-x": math.pi / 2}
TEXT_BASE = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


class Part:
    """One exported node: geometry in asset space, origin moved to `origin`."""

    def __init__(self, name, origin=(0, 0, 0)):
        self.name, self.origin = name, Vector(origin)
        self.bm = bmesh.new()
        self.mats = []
        self.M = Matrix.Identity(4)

    def _n(self):
        # the faces that exist now; bmesh operators do not keep creation order
        return set(self.bm.faces)

    def _new(self, n0):
        return [f for f in self.bm.faces if f not in n0]

    def _tag(self, n0, m, smooth=False):
        if m not in self.mats:
            self.mats.append(m)
        k = self.mats.index(m)
        for f in self._new(n0):
            f.material_index = k
            f.smooth = smooth

    def box(self, m, lo, hi):
        n0 = self._n()
        lo, hi = Vector(lo), Vector(hi)
        size = Vector([max(abs(hi[i] - lo[i]), 1e-4) for i in range(3)])
        mx = self.M @ Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((*size, 1))
        bmesh.ops.create_cube(self.bm, size=1, matrix=mx)
        self._tag(n0, m)

    def cyl(self, m, r, h, c, axis="z", segs=14, r2=None, smooth=True):
        n0 = self._n()
        mx = self.M @ Matrix.Translation(c) @ ROT[axis]
        bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=mx)
        self._tag(n0, m, False)
        if smooth:
            for f in self._new(n0):
                if len(f.verts) == 4:
                    f.smooth = True

    def zc(self, m, r, z0, z1, x=0, y=0, segs=14, r2=None):
        """Upright cylinder from z0 to z1."""
        self.cyl(m, r, z1 - z0, (x, y, (z0 + z1) / 2), "z", segs, r2)

    def sphere(self, m, r, c, scale=(1, 1, 1), u=12, v=8):
        n0 = self._n()
        mx = self.M @ Matrix.Translation(c) @ Matrix.Diagonal((*scale, 1))
        bmesh.ops.create_uvsphere(self.bm, u_segments=u, v_segments=v, radius=r, matrix=mx)
        self._tag(n0, m, True)

    def prism(self, m, pts, a0, a1, axis="x"):
        """Extrude a 2D outline along x (pts are (y, z)) or y (pts are (x, z))."""
        n0 = self._n()

        def p3(p, a):
            v = Vector((a, p[0], p[1])) if axis == "x" else Vector((p[0], a, p[1]))
            return self.M @ v

        A = [self.bm.verts.new(p3(p, a0)) for p in pts]
        B = [self.bm.verts.new(p3(p, a1)) for p in pts]
        self.bm.faces.new(A)
        self.bm.faces.new(list(reversed(B)))
        k = len(pts)
        for i in range(k):
            j = (i + 1) % k
            self.bm.faces.new((A[j], A[i], B[i], B[j]))
        self._tag(n0, m)

    def text(self, m, body, size, pos, facing="+y", depth=0.006):
        n0 = self._n()
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.extrude = body, size, depth / 2
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        cu.resolution_u = 2
        ob = bpy.data.objects.new("t", cu)
        COL.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(self.M @ Matrix.Translation(pos) @ Matrix.Rotation(FACE[facing], 4, "Z") @ TEXT_BASE)
        self.bm.from_mesh(me)
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        bpy.data.meshes.remove(me)
        self._tag(n0, m)

    def finish(self, parent=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        bmesh.ops.translate(self.bm, verts=self.bm.verts[:], vec=-self.origin)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        COL.objects.link(ob)
        ob["origin_world"] = list(self.origin)
        if parent is not None:
            ob.parent = parent
            ob.location = self.origin - Vector(parent["origin_world"])
        else:
            ob.location = self.origin
        return ob


ASSETS = []  # (category, name, root, [objects], note)


def register(cat, name, objs, note=""):
    objs[0].name = name
    ASSETS.append((cat, name, objs[0], objs, note))


# ---------------------------------------------------------------- vehicles

def wheel(name, r, w, pos, parent):
    p = Part(name, pos)
    x, y, z = pos
    p.cyl(TYRE, r, w, pos, "x", 16)
    p.cyl(HUB, r * 0.62, w + 0.012, pos, "x", 12)
    p.cyl(TRIM, r * 0.2, w + 0.02, pos, "x", 8)
    return p.finish(parent)


def car(name, L, W, H, paint, *, g=0.17, belt=0.92, hood=0.78, ws_base=1.25, ws_top=1.85, roof_end=None,
        rear_base=None, wheel_r=0.31, axle_f=0.82, axle_r=None, pillars=None, win_to=None, gw=None,
        rear_glass=True, extras=None, note=""):
    roof_end = L - 0.55 if roof_end is None else roof_end
    rear_base = L - 0.08 if rear_base is None else rear_base
    axle_r = L - 0.78 if axle_r is None else axle_r
    gw = W - 0.16 if gw is None else gw
    win_to = L if win_to is None else win_to
    if pillars is None:
        mid = ws_top + (roof_end - ws_top) * 0.48
        pillars = [mid]
    P = mat(paint, 0.3, 0.4)
    b = Part(name)
    Y = lambda s: L / 2 - s
    yz = lambda pts: [(Y(s), z) for s, z in pts]
    hw = W / 2
    # lower body
    lower = [(0.1, g), (0.0, g + 0.14), (0.0, hood - 0.1), (0.14, hood), (ws_base, belt), (L, belt - 0.02), (L, g + 0.16), (L - 0.1, g)]
    b.prism(P, yz(lower), -hw, hw)
    # greenhouse
    b.prism(P, yz([(ws_base, belt - 0.01), (ws_top, H), (roof_end, H), (rear_base, belt - 0.01)]), -gw / 2, gw / 2)
    dz = H - belt
    sf = lambda z: ws_base + (ws_top - ws_base) * (z - belt) / dz
    sr = lambda z: rear_base - (rear_base - roof_end) * (z - belt) / dz
    # windscreen and rear glass
    d = 0.015
    za, zb = belt + 0.06, H - 0.07
    b.prism(GLASS, yz([(sf(za), za), (sf(zb), zb), (sf(zb) - d, zb), (sf(za) - d, za)]), -gw / 2 + 0.07, gw / 2 - 0.07)
    if rear_glass:
        b.prism(GLASS, yz([(sr(za), za), (sr(zb), zb), (sr(zb) + d, zb), (sr(za) + d, za)]), -gw / 2 + 0.07, gw / 2 - 0.07)
    # side windows between pillars
    edges = [0.0] + list(pillars) + [L]
    zb0, zt0 = belt + 0.05, H - 0.09
    for i in range(len(edges) - 1):
        sa = edges[i] + (0.035 if i > 0 else 0)
        sb = min(edges[i + 1] - (0.035 if i + 1 < len(edges) - 1 else 0), win_to)
        q = [(max(sa, sf(zb0) + 0.09), zb0), (max(sa, sf(zt0) + 0.09), zt0), (min(sb, sr(zt0) - 0.09), zt0), (min(sb, sr(zb0) - 0.09), zb0)]
        if q[3][0] - q[0][0] < 0.15:
            continue
        for sx in (-1, 1):
            b.prism(GLASS, yz(q), sx * gw / 2 - 0.004, sx * gw / 2 + 0.006)
    # bumpers, grille, lights, plates
    b.box(TRIM, (-hw - 0.01, Y(0.1), g + 0.03), (hw + 0.01, Y(-0.03), g + 0.2))
    b.box(TRIM, (-hw - 0.01, Y(L + 0.03), g + 0.05), (hw + 0.01, Y(L - 0.1), g + 0.22))
    b.box(TRIM, (-hw + 0.48, Y(0.03), hood - 0.22), (hw - 0.48, Y(-0.012), hood - 0.09))
    for sx in (-1, 1):
        b.box(HEAD, (sx * (hw - 0.45), Y(0.05), hood - 0.22), (sx * (hw - 0.06), Y(-0.012), hood - 0.08))
        b.box(TAIL, (sx * (hw - 0.34), Y(L + 0.012), belt - 0.27), (sx * (hw - 0.05), Y(L - 0.04), belt - 0.1))
        b.box(AMBER, (sx * (hw - 0.34), Y(L + 0.012), belt - 0.32), (sx * (hw - 0.05), Y(L - 0.04), belt - 0.28))
        # mirrors, sills, arches
        b.box(P, (sx * (hw - 0.02), Y(ws_base + 0.22), belt + 0.03), (sx * (hw + 0.14), Y(ws_base + 0.12), belt + 0.14))
        b.box(TRIM, (sx * (hw - 0.01), Y(axle_r - wheel_r), g - 0.01), (sx * (hw + 0.012), Y(axle_f + wheel_r), g + 0.07))
        # door seams
        for s in [ws_base + 0.02] + list(pillars):
            if s < win_to + 0.5:
                b.box(TRIM, (sx * hw - 0.002, Y(s + 0.006), g + 0.1), (sx * hw + 0.003, Y(s - 0.006), belt - 0.02))
    b.box(PLATE_W, (-0.26, Y(0.0), g + 0.21), (0.26, Y(-0.036), g + 0.32))
    b.box(PLATE_Y, (-0.26, Y(L + 0.036), g + 0.36), (0.26, Y(L), g + 0.47))
    if extras:
        extras(b, dict(L=L, W=W, H=H, Y=Y, hw=hw, g=g, belt=belt, P=P, ws_top=ws_top, roof_end=roof_end, hood=hood, gw=gw))
    root = b.finish()
    objs = [root]
    for nm, a, sx in (("wheel fl", axle_f, -1), ("wheel fr", axle_f, 1), ("wheel rl", axle_r, -1), ("wheel rr", axle_r, 1)):
        objs.append(wheel(f"{name} {nm}", wheel_r, 0.21, (sx * (hw - 0.1), Y(a), wheel_r), root))
    register("vehicles", name, objs, note)


def battenburg(c1, c2):
    def f(b, k):
        n, s = 0, 0.25
        while s < k["L"] - 0.3:
            e = min(s + 0.55, k["L"] - 0.2)
            for sx in (-1, 1):
                b.box(c1 if n % 2 == 0 else c2, (sx * k["hw"] - 0.001, k["Y"](e), k["g"] + 0.24), (sx * k["hw"] + 0.005, k["Y"](s), k["belt"] - 0.05))
            s, n = e, n + 1
        # light bar
        mid = (k["ws_top"] + k["roof_end"]) / 2 if k["roof_end"] - k["ws_top"] < 3 else k["ws_top"] + 0.4
        b.box(mat("#1848d8", 0.2, emit=2.0), (-0.5, k["Y"](mid + 0.12), k["H"]), (0.5, k["Y"](mid - 0.12), k["H"] + 0.11))
        b.box(TRIM, (-0.12, k["Y"](mid + 0.13), k["H"]), (0.12, k["Y"](mid - 0.13), k["H"] + 0.12))
    return f


def taxi_extras(b, k):
    y = k["Y"](k["ws_top"] + 0.18)
    b.box(AMBER, (-0.22, y - 0.05, k["H"]), (0.22, y + 0.05, k["H"] + 0.12))
    b.text(BLACK, "TAXI", 0.1, (0, y + 0.052, k["H"] + 0.06), "+y")
    b.text(BLACK, "TAXI", 0.1, (0, y - 0.052, k["H"] + 0.06), "-y")
    # upright chrome grille
    b.box(CHROME, (-0.3, k["Y"](0.02), k["hood"] - 0.3), (0.3, k["Y"](-0.02), k["hood"] - 0.04))


def van_text(txt, col):
    def f(b, k):
        for sx, fc in ((-1, "-x"), (1, "+x")):
            b.text(col, txt, 0.26, (sx * (k["gw"] / 2 + 0.008), k["Y"](k["L"] * 0.62), k["belt"] + 0.45), fc)
    return f


def both(*fs):
    def f(b, k):
        for g in fs:
            g(b, k)
    return f


def build_vehicles():
    for nm, colr in (("red", "#b3121d"), ("blue", "#1f4fa3"), ("silver", "#aeb3b8"), ("white", "#eceee9"), ("black", "#17181a")):
        car(f"hatchback {nm}", 4.05, 1.76, 1.47, colr, note="supermini, 5-door")
    for nm, colr in (("green", "#2b5d3a"), ("yellow", "#e9c21a")):
        car(f"city car {nm}", 3.1, 1.6, 1.42, colr, ws_base=0.95, ws_top=1.45, roof_end=2.75, axle_f=0.62, axle_r=2.55, wheel_r=0.28,
            hood=0.82, pillars=[2.05], note="small 3-door city car")
    for nm, colr in (("grey", "#5a5f66"), ("navy", "#1a2a4a")):
        car(f"saloon {nm}", 4.7, 1.82, 1.44, colr, ws_base=1.45, ws_top=2.1, roof_end=3.6, rear_base=4.15, axle_f=0.9, axle_r=3.85,
            pillars=[2.85], hood=0.76, note="4-door saloon with boot")
    car("estate burgundy", 4.75, 1.82, 1.48, "#6a1626", ws_base=1.45, ws_top=2.1, roof_end=4.5, rear_base=4.7, axle_f=0.9, axle_r=3.85,
        pillars=[2.85, 3.75], hood=0.76, note="estate car")
    for nm, colr in (("white", "#e8e9e4"), ("dark green", "#1e3b2b")):
        car(f"suv {nm}", 4.6, 1.92, 1.75, colr, g=0.24, belt=1.08, hood=0.98, ws_base=1.3, ws_top=1.85, roof_end=4.3, rear_base=4.55,
            wheel_r=0.37, axle_f=0.9, axle_r=3.75, pillars=[2.75, 3.65], note="4x4 / SUV")
    car("black cab", 4.6, 1.8, 1.82, "#0c0c0e", belt=1.0, hood=0.95, ws_base=1.25, ws_top=1.6, roof_end=4.2, rear_base=4.5, wheel_r=0.33,
        axle_f=0.85, axle_r=3.75, pillars=[2.5, 3.55], extras=taxi_extras, note="London-style hackney carriage with TAXI light")
    car("police car", 4.4, 1.8, 1.5, "#eeeeea", ws_base=1.35, ws_top=1.95, roof_end=3.9, axle_r=3.6, pillars=[2.75],
        extras=battenburg(BLUE, YELLOW), note="patrol car, blue/yellow battenburg, light bar")
    van = dict(g=0.2, belt=1.05, hood=0.98, ws_base=0.85, ws_top=1.45, wheel_r=0.34, axle_f=0.95, rear_glass=False)
    car("white van", 5.3, 2.0, 2.1, "#eeeeea", roof_end=5.3, rear_base=5.3, axle_r=4.3, pillars=[2.45], win_to=2.45, gw=1.96,
        note="panel van", **van)
    car("post van", 4.6, 1.9, 1.9, "#c8102e", roof_end=4.6, rear_base=4.6, axle_r=3.75, pillars=[2.3], win_to=2.3, gw=1.86,
        extras=van_text("POST", GOLD), note="red delivery van (generic, no real branding)", **van)
    car("ambulance", 5.6, 2.05, 2.5, "#e9d21a", roof_end=5.6, rear_base=5.6, axle_r=4.5, pillars=[2.45], win_to=2.45, gw=2.01,
        extras=both(battenburg(GREEN, YELLOW), van_text("AMBULANCE", GREEN)), note="yellow/green battenburg ambulance", **van)
    car("builder van blue", 5.0, 1.98, 2.0, "#234a86", roof_end=5.0, rear_base=5.0, axle_r=4.1, pillars=[2.45], win_to=2.45, gw=1.94,
        note="tradesman's van", **van)
    bus("double decker bus", "#c8102e", True)
    bus("single decker bus", "#1f6fb5", False)


def bus(name, paint, double):
    L, W, g = 10.9, 2.52, 0.3
    H = 4.38 if double else 3.0
    hw = W / 2
    Y = lambda s: L / 2 - s
    P = mat(paint, 0.35, 0.3)
    b = Part(name)
    b.box(P, (-hw, Y(L), g), (hw, Y(0), H))
    b.box(mat("#e6e2d6", 0.5), (-hw + 0.08, Y(L - 0.1), H), (hw - 0.08, Y(0.1), H + 0.05))
    b.box(TRIM, (-hw - 0.005, Y(L + 0.005), g), (hw + 0.005, Y(-0.005), g + 0.22))
    decks = [(1.2, 2.1)] + ([(2.75, 3.6)] if double else [])
    for z0, z1 in decks:
        s = 1.9 if z0 < 2 else 0.4
        while s < L - 1.0:
            e = min(s + 1.25, L - 0.4)
            for sx in (-1, 1):
                if z0 < 2 and sx == -1 and (s < 1.9 or 4.9 < s < 6.2):
                    continue
                b.box(GLASS, (sx * hw - 0.004, Y(e - 0.05), z0), (sx * hw + 0.008, Y(s + 0.05), z1))
            s = e
        # front and rear glass
        b.box(GLASS, (-hw + 0.12, Y(0.005), z0 - (0.15 if z0 < 2 else 0)), (hw - 0.12, Y(-0.01), z1))
        b.box(GLASS, (-hw + 0.25, Y(L + 0.01), z0 + 0.1), (hw - 0.25, Y(L - 0.005), z1))
    # nearside doors (UK: left, -x)
    for s0 in (0.45, 5.0):
        b.box(GLASS, (-hw - 0.01, Y(s0 + 1.15), g + 0.2), (-hw + 0.004, Y(s0), 2.1))
        b.box(TRIM, (-hw - 0.012, Y(s0 + 0.59), g + 0.2), (-hw + 0.004, Y(s0 + 0.56), 2.1))
    # driver's window (offside)
    b.box(GLASS, (hw - 0.004, Y(1.7), 1.2), (hw + 0.008, Y(0.45), 2.1))
    # destination blind
    zb = 2.2 if double else 2.25
    b.box(BLACK, (-0.95, Y(0.005), zb), (0.95, Y(-0.015), zb + 0.42))
    b.text(AMBER, "73  CITY CENTRE", 0.24, (0, Y(-0.018), zb + 0.21), "+y")
    b.box(BLACK, (-0.4, Y(L + 0.015), zb), (0.4, Y(L - 0.005), zb + 0.4))
    b.text(AMBER, "73", 0.3, (0, Y(L + 0.018), zb + 0.2), "-y")
    for sx in (-1, 1):
        b.box(HEAD, (sx * (hw - 0.55), Y(0.02), 0.6), (sx * (hw - 0.12), Y(-0.015), 0.82))
        b.box(TAIL, (sx * (hw - 0.3), Y(L + 0.015), 0.7), (sx * (hw - 0.08), Y(L - 0.02), 1.25))
        b.box(AMBER, (sx * (hw - 0.3), Y(L + 0.015), 1.27), (sx * (hw - 0.08), Y(L - 0.02), 1.45))
        b.box(TRIM, (sx * (hw + 0.05), Y(0.25), 2.0), (sx * (hw + 0.3), Y(0.15), 2.45))
    b.box(TRIM, (-0.9, Y(L + 0.012), 0.55), (0.9, Y(L - 0.01), 1.4))
    b.box(PLATE_W, (-0.26, Y(0.0), 0.4), (0.26, Y(-0.02), 0.51))
    b.box(PLATE_Y, (-0.26, Y(L + 0.03), 0.36), (0.26, Y(L), 0.47))
    root = b.finish()
    objs = [root]
    for nm, a, sx in (("wheel fl", 2.45, -1), ("wheel fr", 2.45, 1), ("wheel rl", L - 2.9, -1), ("wheel rr", L - 2.9, 1)):
        objs.append(wheel(f"{name} {nm}", 0.5, 0.32, (sx * (hw - 0.15), Y(a), 0.5), root))
    register("vehicles", name, objs, "double-decker city bus, doors on the nearside (left)" if double else "single-decker bus")


# ------------------------------------------------------------------- props

def prop(name, fn, note=""):
    p = Part(name)
    fn(p)
    register("props", name, [p.finish()], note)


def four_sides(p, fn):
    for k in range(4):
        p.M = Matrix.Rotation(k * math.pi / 2, 4, "Z")
        fn(p)
    p.M = Matrix.Identity(4)


def phone_box(p):
    R = PILLAR_RED
    p.box(mat("#7d0b17", 0.6), (-0.47, -0.47, 0), (0.47, 0.47, 0.1))
    p.box(R, (-0.43, -0.43, 0.1), (0.43, 0.43, 2.08))
    p.box(R, (-0.46, -0.46, 2.05), (0.46, 0.46, 2.3))
    p.sphere(R, 0.5, (0, 0, 2.3), (0.9, 0.9, 0.3))

    def side(p):
        y = 0.43
        p.box(GLASS, (-0.31, y - 0.002, 0.36), (0.31, y + 0.008, 1.9))
        for i in range(9):
            z = 0.36 + i * (1.54 / 8)
            p.box(R, (-0.31, y, z - 0.012), (0.31, y + 0.016, z + 0.012))
        for x in (-0.19, 0.19):
            p.box(R, (x - 0.012, y, 0.36), (x + 0.012, y + 0.016, 1.9))
        p.box(WHITE, (-0.3, y + 0.03, 2.11), (0.3, y + 0.04, 2.23))
        p.text(BLACK, "TELEPHONE", 0.085, (0, y + 0.041, 2.17), "+y")
        p.box(GOLD, (-0.05, y + 0.03, 2.245), (0.05, y + 0.04, 2.29))
    four_sides(p, side)
    p.box(CHROME, (0.28, 0.44, 1.0), (0.31, 0.47, 1.25))


def post_box(p):
    p.zc(BLACK, 0.27, 0, 0.22, segs=16)
    p.zc(PILLAR_RED, 0.235, 0.22, 1.36, segs=16)
    p.zc(PILLAR_RED, 0.26, 1.3, 1.4, segs=16)
    p.zc(PILLAR_RED, 0.285, 1.4, 1.45, segs=16)
    p.zc(PILLAR_RED, 0.285, 1.45, 1.56, segs=16, r2=0.06)
    p.box(BLACK, (-0.12, 0.2, 1.17), (0.12, 0.262, 1.22))
    p.box(PILLAR_RED, (-0.15, 0.2, 1.22), (0.15, 0.275, 1.25))
    p.box(WHITE, (-0.08, 0.2, 0.85), (0.08, 0.24, 1.05))
    p.box(GOLD, (-0.05, 0.2, 0.55), (0.05, 0.24, 0.7))


def bollard_iron(p):
    p.zc(BLACK, 0.12, 0, 0.1, segs=10)
    p.zc(BLACK, 0.085, 0.1, 0.9, segs=10, r2=0.065)
    p.zc(GOLD, 0.078, 0.7, 0.74, segs=10)
    p.zc(BLACK, 0.085, 0.9, 0.94, segs=10)
    p.sphere(BLACK, 0.07, (0, 0, 0.97), u=10, v=6)


def bollard_concrete(p):
    p.zc(CONC, 0.13, 0, 0.75, segs=10, r2=0.11)
    p.sphere(CONC, 0.11, (0, 0, 0.75), (1, 1, 0.5), u=10, v=6)


def bollard_keep_left(p):
    p.box(BLACK, (-0.17, -0.17, 0), (0.17, 0.17, 0.12))
    p.box(mat("#f4f4f0", 0.4, emit=0.3), (-0.15, -0.15, 0.12), (0.15, 0.15, 0.95))
    p.zc(WHITE, 0.15, 0.95, 1.0, segs=4)
    for y, fc in ((0.151, 1), (-0.151, -1)):
        p.cyl(BLUE, 0.125, 0.01, (0, y, 0.72), "y", 16)
        p.M = Matrix.Translation((0, y + fc * 0.006, 0.72)) @ Matrix.Rotation(fc * math.radians(45), 4, "Y")
        p.box(WHITE, (-0.015, -0.004, -0.085), (0.015, 0.004, 0.085))
        p.box(WHITE, (-0.06, -0.004, -0.085), (0.015, 0.004, -0.058))
        p.box(WHITE, (-0.015, -0.004, -0.085), (0.015 + 0.0, 0.004, -0.02))
        p.M = Matrix.Identity(4)


def bus_stop(p):
    p.zc(GREY, 0.035, 0, 2.9, segs=8)
    p.box(WHITE, (0.03, -0.015, 2.35), (0.5, 0.015, 2.85))
    for y, f in ((0.016, "+y"), (-0.016, "-y")):
        p.cyl(RED, 0.13, 0.006, (0.265, y, 2.66), "y", 16)
        p.box(WHITE, (0.16, y - 0.004, 2.64), (0.37, y + 0.006 * (1 if y > 0 else -1), 2.68))
        p.text(BLACK, "BUS STOP", 0.07, (0.265, y, 2.45), f)
    p.box(DGREY, (-0.14, -0.04, 1.2), (0.14, 0.04, 1.75))
    p.box(WHITE, (-0.11, 0.04, 1.25), (0.11, 0.045, 1.7))


def bus_shelter(p):
    for x in (-1.8, 1.8):
        for y in (-0.6, 0.6):
            p.box(DGREY, (x - 0.04, y - 0.04, 0), (x + 0.04, y + 0.04, 2.45))
    p.box(DGREY, (-1.95, -0.75, 2.45), (1.95, 0.8, 2.53))
    p.box(mat("#9fb7c4", 0.1), (-1.76, -0.61, 0.25), (1.76, -0.59, 2.3))
    p.box(mat("#9fb7c4", 0.1), (1.79, -0.56, 0.25), (1.81, 0.56, 2.3))
    p.box(RED, (-1.5, -0.55, 0.48), (1.0, -0.3, 0.53))
    for x in (-1.3, 0.8):
        p.box(DGREY, (x - 0.03, -0.5, 0), (x + 0.03, -0.35, 0.48))
    p.box(WHITE, (-1.83, -0.5, 0.5), (-1.77, 0.5, 2.2))
    p.box(DGREY, (-1.84, -0.56, 0.4), (-1.76, 0.56, 0.5))
    p.box(DGREY, (-1.84, -0.56, 2.2), (-1.76, 0.56, 2.3))
    p.text(WHITE, "BUS SHELTER", 0.1, (0, 0.801, 2.49), "+y")


def lamp_victorian(p):
    p.zc(BLACK, 0.16, 0, 0.5, segs=8)
    p.zc(BLACK, 0.11, 0.5, 0.62, segs=8)
    p.zc(BLACK, 0.065, 0.62, 3.2, segs=8, r2=0.045)
    p.zc(BLACK, 0.08, 1.2, 1.26, segs=8)
    p.box(BLACK, (-0.3, -0.015, 3.0), (0.3, 0.015, 3.03))
    p.zc(BLACK, 0.09, 3.2, 3.26, segs=8)
    p.zc(mat("#ffe7a8", 0.2, emit=3.0), 0.12, 3.26, 3.66, segs=4, r2=0.2)
    p.zc(BLACK, 0.24, 3.66, 3.7, segs=4)
    p.zc(BLACK, 0.2, 3.7, 3.86, segs=4, r2=0.03)
    p.sphere(BLACK, 0.035, (0, 0, 3.89), u=8, v=6)


def lamp_modern(p):
    p.zc(GREY, 0.1, 0, 1.2, segs=8)
    p.zc(GREY, 0.07, 1.2, 8.0, segs=8, r2=0.05)
    p.box(GREY, (-0.04, 0, 7.92), (0.04, 1.3, 8.0))
    p.box(DGREY, (-0.14, 1.0, 7.88), (0.14, 1.75, 8.0))
    p.box(mat("#fff3d0", 0.2, emit=4.0), (-0.11, 1.1, 7.865), (0.11, 1.7, 7.88))


def belisha(p):
    for i in range(6):
        p.zc(BLACK if i % 2 == 0 else WHITE, 0.04, i * 0.4, (i + 1) * 0.4, segs=8)
    p.sphere(mat("#ff9a1a", 0.3, emit=3.0), 0.16, (0, 0, 2.55))


def traffic_light(p):
    p.zc(DGREY, 0.055, 0, 2.5, segs=8)
    p.box(BLACK, (-0.16, -0.12, 2.4), (0.16, 0.12, 3.35))
    p.box(WHITE, (-0.22, -0.13, 2.36), (0.22, -0.12, 3.39))
    for z, c in ((3.17, "#ff2a1a"), (2.88, "#ffb000"), (2.59, "#1fd655")):
        p.cyl(mat(c, 0.3, emit=2.0), 0.095, 0.03, (0, 0.125, z), "y", 12)
        p.box(BLACK, (-0.11, 0.12, z + 0.095), (0.11, 0.24, z + 0.115))
    p.box(YELLOW, (-0.07, 0.05, 1.05), (0.07, 0.13, 1.3))
    p.cyl(CHROME, 0.025, 0.02, (0, 0.135, 1.12), "y", 8)


def sign_post(p, h=2.1):
    p.zc(GREY, 0.038, 0, h + 0.35, y=-0.045, segs=8)


def sign_speed(n):
    def f(p):
        sign_post(p)
        p.cyl(RED, 0.3, 0.02, (0, 0, 2.1), "y", 24)
        p.cyl(WHITE, 0.235, 0.006, (0, 0.012, 2.1), "y", 24)
        p.text(BLACK, n, 0.3, (0, 0.016, 2.1), "+y")
    return f


def sign_no_entry(p):
    sign_post(p)
    p.cyl(RED, 0.3, 0.02, (0, 0, 2.1), "y", 24)
    p.box(WHITE, (-0.22, 0.008, 2.055), (0.22, 0.014, 2.145))


def sign_national(p):
    sign_post(p)
    p.cyl(WHITE, 0.3, 0.02, (0, 0, 2.1), "y", 24)
    p.M = Matrix.Translation((0, 0.011, 2.1)) @ Matrix.Rotation(math.radians(45), 4, "Y")
    p.box(BLACK, (-0.045, -0.003, -0.29), (0.045, 0.003, 0.29))
    p.M = Matrix.Identity(4)


def tri(r, up=True, z=2.1):
    s = 1 if up else -1
    return [(-r * 0.866, z - s * r * 0.5), (r * 0.866, z - s * r * 0.5), (0, z + s * r)]


def sign_give_way(p):
    sign_post(p)
    p.prism(RED, tri(0.4, False), 0, 0.02, "y")
    p.prism(WHITE, tri(0.27, False), 0.02, 0.026, "y")
    p.text(BLACK, "GIVE", 0.085, (0, 0.028, 2.2), "+y")
    p.text(BLACK, "WAY", 0.085, (0, 0.028, 2.09), "+y")


def sign_warning(sym):
    def f(p):
        sign_post(p)
        p.prism(RED, tri(0.4), 0, 0.02, "y")
        p.prism(WHITE, tri(0.27), 0.02, 0.026, "y")
        p.text(BLACK, sym, 0.26, (0, 0.028, 2.06), "+y")
    return f


def sign_roundabout(p):
    sign_post(p)
    p.cyl(BLUE, 0.3, 0.02, (0, 0, 2.1), "y", 24)
    for k in range(3):
        p.M = Matrix.Translation((0, 0.012, 2.1)) @ Matrix.Rotation(k * 2 * math.pi / 3, 4, "Y")
        p.box(WHITE, (-0.02, -0.003, 0.11), (0.14, 0.003, 0.15))
        p.box(WHITE, (0.1, -0.003, 0.06), (0.14, 0.003, 0.15))
    p.M = Matrix.Identity(4)


def street_name(txt):
    def f(p):
        for x in (-0.5, 0.5):
            p.box(BLACK, (x - 0.025, -0.045, 0), (x + 0.025, -0.005, 1.0))
        p.box(BLACK, (-0.62, -0.005, 0.76), (0.62, 0.01, 1.0))
        p.box(WHITE, (-0.6, 0.01, 0.78), (0.6, 0.016, 0.98))
        p.text(BLACK, txt, 0.11, (0, 0.018, 0.88), "+y")
    return f


def cone(p):
    p.box(BLACK, (-0.19, -0.19, 0), (0.19, 0.19, 0.03))
    p.zc(ORANGE, 0.14, 0.03, 0.25, segs=12, r2=0.1)
    p.zc(WHITE, 0.1, 0.25, 0.4, segs=12, r2=0.07)
    p.zc(ORANGE, 0.07, 0.4, 0.55, segs=12, r2=0.035)


def wheelie_bin(colr):
    def f(p):
        C = mat(colr, 0.6)
        p.prism(C, [(-0.33, 0.08), (0.3, 0.08), (0.36, 0.98), (-0.36, 0.98)], -0.27, 0.27)
        p.box(C, (-0.3, -0.39, 0.98), (0.3, 0.4, 1.03))
        p.box(C, (-0.24, -0.43, 0.9), (0.24, -0.36, 0.95))
        for x in (-0.25, 0.25):
            p.cyl(TYRE, 0.1, 0.05, (x, -0.3, 0.1), "x", 10)
    return f


def litter_bin(p):
    p.zc(BLACK, 0.25, 0, 0.08, segs=12)
    p.zc(BLACK, 0.23, 0.08, 0.8, segs=12)
    p.zc(GOLD, 0.235, 0.62, 0.66, segs=12)
    p.zc(GOLD, 0.235, 0.2, 0.24, segs=12)
    p.zc(BLACK, 0.06, 0.8, 0.98, segs=6)
    p.zc(BLACK, 0.27, 0.98, 1.04, segs=12)
    p.sphere(BLACK, 0.26, (0, 0, 1.04), (1, 1, 0.45), u=12, v=6)
    p.text(GOLD, "LITTER", 0.07, (0, 0.232, 0.45), "+y")


def bench(p):
    for x in (-0.8, 0.8):
        p.box(BLACK, (x - 0.03, -0.25, 0), (x + 0.03, -0.19, 0.85))
        p.box(BLACK, (x - 0.03, 0.2, 0), (x + 0.03, 0.26, 0.45))
        p.box(BLACK, (x - 0.03, -0.25, 0.4), (x + 0.03, 0.26, 0.45))
        p.box(BLACK, (x - 0.03, -0.25, 0.6), (x + 0.03, 0.26, 0.64))
    for i in range(4):
        y = -0.17 + i * 0.125
        p.box(WOOD, (-0.9, y, 0.45), (0.9, y + 0.1, 0.48))
    for i in range(3):
        z = 0.55 + i * 0.11
        p.box(WOOD, (-0.9, -0.2, z), (0.9, -0.17, z + 0.085))


def grit_bin(p):
    Yl = mat("#f0b70f", 0.6)
    p.box(Yl, (-0.5, -0.32, 0), (0.5, 0.32, 0.5))
    p.prism(Yl, [(-0.34, 0.5), (0.34, 0.5), (0.34, 0.56), (-0.34, 0.75)], -0.52, 0.52)
    p.text(BLACK, "GRIT", 0.16, (0, 0.322, 0.26), "+y")


def pub_sign(name):
    def f(p):
        p.zc(BLACK, 0.06, 0, 3.6, segs=8)
        p.sphere(GOLD, 0.08, (0, 0, 3.64), u=8, v=6)
        p.box(BLACK, (0, -0.02, 3.3), (1.0, 0.02, 3.34))
        p.box(GOLD, (0.15, -0.035, 2.3), (0.95, 0.035, 3.22))
        p.box(mat("#143a2a", 0.6), (0.19, -0.04, 2.34), (0.91, 0.04, 3.18))
        for x in (0.25, 0.85):
            p.box(BLACK, (x - 0.01, -0.01, 3.2), (x + 0.01, 0.01, 3.3))
        words = name.split(" ")
        for y, fc in ((0.041, "+y"), (-0.041, "-y")):
            for i, w in enumerate(words):
                p.text(GOLD, w, 0.15, (0.55, y, 2.98 - i * 0.2), fc)
    return f


def guard_rail(p):
    for x in (-1.0, 1.0):
        p.box(GREY, (x - 0.03, -0.03, 0), (x + 0.03, 0.03, 1.1))
    for z in (0.15, 1.02):
        p.box(GREY, (-1.0, -0.02, z), (1.0, 0.02, z + 0.04))
    for i in range(1, 16):
        x = -1.0 + i * 0.125
        p.box(GREY, (x - 0.01, -0.01, 0.19), (x + 0.01, 0.01, 1.02))


def roadworks_barrier(p):
    for x in (-0.85, 0.85):
        p.box(BLACK, (x - 0.05, -0.25, 0), (x + 0.05, 0.25, 0.06))
        p.box(GREY, (x - 0.02, -0.02, 0.06), (x + 0.02, 0.02, 1.0))
    for i in range(8):
        x = -1.0 + i * 0.25
        p.box(RED if i % 2 == 0 else WHITE, (x, -0.025, 0.75), (x + 0.25, 0.025, 0.98))
        p.box(WHITE if i % 2 == 0 else RED, (x, -0.025, 0.4), (x + 0.25, 0.025, 0.55))


def pay_machine(p):
    p.box(DGREY, (-0.2, -0.15, 0), (0.2, 0.15, 1.45))
    p.box(BLUE, (-0.2, -0.15, 1.45), (0.2, 0.15, 1.75))
    p.text(WHITE, "P", 0.24, (0, 0.152, 1.6), "+y")
    p.box(mat("#bfe3c8", 0.2, emit=0.6), (-0.12, 0.15, 1.15), (0.12, 0.156, 1.3))
    p.box(BLACK, (-0.1, 0.15, 0.85), (0.1, 0.158, 0.9))
    p.box(CHROME, (-0.12, 0.15, 0.55), (0.12, 0.16, 0.7))


def planter(p):
    p.prism(WOOD, [(-0.3, 0), (0.3, 0), (0.36, 0.5), (-0.36, 0.5)], -0.6, 0.6)
    p.box(mat("#3b2a1c", 0.9), (-0.56, -0.32, 0.5), (0.56, 0.32, 0.52))
    for x, r in ((-0.35, 0.22), (0.0, 0.27), (0.35, 0.2)):
        p.sphere(mat("#2e7a36", 0.8), r, (x, 0, 0.62), (1, 1, 0.8), u=8, v=6)
    for x, c in ((-0.4, "#e23a5a"), (-0.1, "#f2d21b"), (0.2, "#e23a5a"), (0.42, "#f4f4f0")):
        p.sphere(mat(c, 0.6), 0.06, (x, 0.12, 0.8), u=6, v=4)


def build_props():
    prop("red phone box", phone_box, "K6-style kiosk")
    prop("pillar post box", post_box)
    prop("bollard cast iron", bollard_iron)
    prop("bollard concrete", bollard_concrete)
    prop("bollard keep left", bollard_keep_left, "illuminated traffic island bollard")
    prop("bus stop", bus_stop, "pole, flag and timetable case")
    prop("bus shelter", bus_shelter)
    prop("lamp post victorian", lamp_victorian)
    prop("lamp post modern", lamp_modern, "8 m column")
    prop("belisha beacon", belisha, "zebra crossing beacon")
    prop("traffic light", traffic_light)
    prop("sign speed 20", sign_speed("20"))
    prop("sign speed 30", sign_speed("30"))
    prop("sign speed 40", sign_speed("40"))
    prop("sign no entry", sign_no_entry)
    prop("sign national speed limit", sign_national)
    prop("sign give way", sign_give_way)
    prop("sign warning", sign_warning("!"))
    prop("sign mini roundabout", sign_roundabout)
    for s in ("HIGH STREET", "STATION ROAD", "CHURCH LANE", "GREY STREET"):
        prop("street name " + s.lower(), street_name(s))
    prop("traffic cone", cone)
    prop("wheelie bin green", wheelie_bin("#2c5a34"))
    prop("wheelie bin blue", wheelie_bin("#274b8a"))
    prop("wheelie bin grey", wheelie_bin("#4a4d50"))
    prop("litter bin", litter_bin)
    prop("park bench", bench)
    prop("grit bin", grit_bin)
    prop("pub sign red lion", pub_sign("THE RED LION"))
    prop("pub sign crown", pub_sign("THE CROWN"))
    prop("guard rail", guard_rail, "pedestrian guard rail panel, 2 m")
    prop("roadworks barrier", roadworks_barrier)
    prop("pay and display machine", pay_machine)
    prop("planter", planter)


# ------------------------------------------------------------------ people

def person(name, skin, hair, top, bottom, shoes="#1a1a1a", *, scale=1.0, hat=None, hivis=False, coat=None, skirt=False,
           short_sleeves=False, backpack=None, long_hair=False, note=""):
    S, HR, T, B, SH = (mat(c, 0.8) for c in (skin, hair, top, bottom, shoes))
    C = mat(coat, 0.8) if coat else None
    TT = C or T
    pel = Part(name, (0, 0, 0.92))
    pel.box(B, (-0.17, -0.1, 0.84), (0.17, 0.1, 1.03))
    if skirt:
        pel.prism(B, [(-0.12, 1.0), (0.12, 1.0), (0.17, 0.52), (-0.17, 0.52)], -0.2, 0.2)
    if C:
        pel.box(C, (-0.195, -0.115, 0.6), (0.195, 0.115, 1.03))
    root = pel.finish()
    objs = [root]

    def add(part, parent):
        o = part.finish(parent)
        objs.append(o)
        return o

    t = Part(name + " torso", (0, 0, 1.02))
    t.box(TT, (-0.19, -0.11, 1.02), (0.19, 0.11, 1.48))
    t.box(TT, (-0.235, -0.085, 1.38), (0.235, 0.085, 1.48))
    if C:
        t.box(T, (-0.06, 0.1, 1.25), (0.06, 0.114, 1.48))
    if hivis:
        V = mat("#d8f01a", 0.6, emit=0.2)
        t.box(V, (-0.197, -0.117, 1.05), (0.197, 0.117, 1.47))
        for z in (1.12, 1.3):
            t.box(mat("#d9dde0", 0.3, 0.6), (-0.2, -0.12, z), (0.2, 0.12, z + 0.045))
    if backpack:
        t.box(mat(backpack, 0.8), (-0.14, -0.23, 1.1), (0.14, -0.11, 1.46))
    torso = add(t, root)

    h = Part(name + " head", (0, 0, 1.5))
    h.box(S, (-0.05, -0.05, 1.47), (0.05, 0.05, 1.53))
    h.box(S, (-0.095, -0.105, 1.52), (0.095, 0.105, 1.76))
    for x in (-0.04, 0.04):
        h.box(BLACK, (x - 0.014, 0.105, 1.655), (x + 0.014, 0.108, 1.675))
    h.box(S, (-0.015, 0.105, 1.6), (0.015, 0.125, 1.65))
    if hat != "bald":
        h.box(HR, (-0.1, -0.11, 1.71), (0.1, 0.1, 1.785))
        h.box(HR, (-0.1, -0.112, 1.56 if not long_hair else 1.38), (0.1, -0.04, 1.76))
        if long_hair:
            for x in (-1, 1):
                h.box(HR, (x * 0.085, -0.1, 1.48), (x * 0.105, 0.03, 1.74))
    if hat == "hardhat":
        Hc = mat("#f2d21b", 0.4)
        h.sphere(Hc, 0.125, (0, 0, 1.75), (1, 1.05, 0.75), u=10, v=6)
        h.box(Hc, (-0.1, 0.08, 1.74), (0.1, 0.19, 1.76))
    elif hat == "custodian":
        Hc = mat("#12131c", 0.5)
        h.sphere(Hc, 0.118, (0, 0, 1.79), (1, 1.05, 1.25), u=10, v=6)
        h.box(Hc, (-0.125, -0.13, 1.74), (0.125, 0.14, 1.765))
        h.box(CHROME, (-0.03, 0.118, 1.8), (0.03, 0.13, 1.87))
    elif hat == "flatcap":
        Hc = mat("#5b5346", 0.9)
        h.box(Hc, (-0.105, -0.115, 1.74), (0.105, 0.11, 1.8))
        h.box(Hc, (-0.09, 0.1, 1.74), (0.09, 0.18, 1.76))
    elif hat == "beanie":
        h.sphere(mat("#b3261e", 0.9), 0.118, (0, 0, 1.73), (1, 1.05, 0.9), u=10, v=6)
    elif hat == "hood":
        h.box(T, (-0.11, -0.12, 1.5), (0.11, 0.04, 1.8))
    add(h, torso)

    sleeve_lo = S if short_sleeves else TT
    for side, sx in (("l", -1), ("r", 1)):
        x0, x1 = sorted((sx * 0.2, sx * 0.29))
        ua = Part(f"{name} upper arm {side}", (sx * 0.245, 0, 1.44))
        ua.box(TT, (x0, -0.05, 1.16), (x1, 0.05, 1.47))
        uao = add(ua, torso)
        la = Part(f"{name} lower arm {side}", (sx * 0.245, 0, 1.16))
        la.box(sleeve_lo, (x0 + 0.005, -0.045, 0.9), (x1 - 0.005, 0.045, 1.16))
        la.box(S, (x0 + 0.01, -0.045, 0.8), (x1 - 0.01, 0.045, 0.9))
        add(la, uao)
        lx0, lx1 = sorted((sx * 0.015, sx * 0.165))
        ul = Part(f"{name} upper leg {side}", (sx * 0.09, 0, 0.9))
        ul.box(S if skirt else B, (lx0, -0.085, 0.5), (lx1, 0.085, 0.92))
        ulo = add(ul, root)
        ll = Part(f"{name} lower leg {side}", (sx * 0.09, 0, 0.5))
        ll.box(S if skirt else B, (lx0 + 0.012, -0.07, 0.07), (lx1 - 0.012, 0.07, 0.5))
        ll.box(SH, (lx0 + 0.005, -0.09, 0), (lx1 - 0.005, 0.17, 0.08))
        add(ll, ulo)
    root.scale = (scale, scale, scale)
    root.location.z *= scale
    register("people", name, objs, note)


def build_people():
    person("commuter suit", "#e0b592", "#2b2118", "#1f2a44", "#1f2a44", coat=None, note="office worker in a navy suit")
    person("commuter coat", "#8d5a3b", "#111111", "#d8d8d8", "#2a2a2e", coat="#3a3f47", scale=1.03, note="long grey overcoat")
    person("woman coat", "#edc3a4", "#7a3b1c", "#d9cdb8", "#20222a", coat="#8c1c2c", scale=0.94, long_hair=True, note="red coat, long hair")
    person("woman dress", "#c68a5f", "#18120e", "#2c7a7b", "#2c7a7b", "#e8e0d0", scale=0.93, skirt=True, short_sleeves=True, long_hair=True)
    person("builder hi-vis", "#e3b08a", "#5a3a1e", "#f26a1b", "#2f3b52", "#5a3a1e", hat="hardhat", hivis=True, scale=1.02,
           note="hi-vis vest and hard hat")
    person("police officer", "#e8c0a0", "#3a2a1a", "#11131c", "#11131c", hat="custodian", hivis=True, scale=1.04,
           note="custodian helmet, hi-vis vest")
    person("teen hoodie", "#b97a50", "#111111", "#4a4f57", "#23324d", "#f0f0f0", hat="hood", backpack="#b3261e", scale=0.92)
    person("pensioner flat cap", "#eecbb2", "#c8c8c8", "#6b6a4a", "#4a4035", "#3a2a1a", hat="flatcap", scale=0.95)
    person("football fan", "#e6b894", "#6a4a2a", "#f2f2ee", "#111111", "#d8d8d8", short_sleeves=True, hat="beanie",
           note="black and white kit colours")
    person("jogger", "#7a4a2e", "#111111", "#e23a5a", "#17181a", "#d8f01a", short_sleeves=True, scale=0.98)
    person("shopkeeper", "#d8a47c", "#222222", "#f2f2ee", "#3a3d40", coat=None, hat="bald", short_sleeves=True, note="white shirt")
    person("student", "#f0c8a8", "#c9a227", "#2c5a8a", "#6a6f78", "#f0f0f0", backpack="#1f6b3a", long_hair=True, scale=0.96)


# ------------------------------------------------------------------ export

def tris(obs):
    n = 0
    for o in obs:
        o.data.calc_loop_triangles()
        n += len(o.data.loop_triangles)
    return n


def bounds(obs):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    bpy.context.view_layer.update()
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def export_all(manifest_name="manifest.json"):
    manifest = []
    for cat, name, root, objs, note in ASSETS:
        d = os.path.join(PACK, cat)
        os.makedirs(d, exist_ok=True)
        fn = name.replace(" ", "_").replace("-", "_") + ".glb"
        for o in bpy.data.objects:
            o.select_set(False)
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = root
        bpy.ops.export_scene.gltf(filepath=os.path.join(d, fn), export_format="GLB", use_selection=True, export_yup=True,
                                  export_apply=False, export_materials="EXPORT", export_cameras=False, export_lights=False)
        lo, hi = bounds(objs)
        manifest.append(dict(name=name, category=cat, file=f"{cat}/{fn}", triangles=tris(objs),
                             size_m=dict(width=round(hi.x - lo.x, 3), length=round(hi.y - lo.y, 3), height=round(hi.z - lo.z, 3)),
                             nodes=[o.name for o in objs], note=note))
    with open(os.path.join(PACK, manifest_name), "w") as f:
        json.dump(dict(units="metres", up="+Y", forward="-Z (vehicle nose, sign and person face)", origin="ground, centre",
                       count=len(manifest), assets=manifest), f, indent=1)
    return manifest


def layout_and_render():
    # lay everything out in rows by category for the .blend and the preview
    rows = {"vehicles": (0, 6.5, 7), "props": (-16, 3.2, 12), "people": (-30, 1.3, 12)}
    idx = {}
    for cat, name, root, objs, note in ASSETS:
        y0, step, per = rows[cat]
        i = idx.get(cat, 0)
        idx[cat] = i + 1
        r, c = divmod(i, per)
        if cat == "vehicles":
            root.location.x += (c - per / 2) * 3.4
            root.location.y += y0 + r * 12.5
        else:
            root.location.x += (c - per / 2) * (2.6 if cat == "props" else 1.3)
            root.location.y += y0 - r * step
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_ASSETS, "blender", "england_pack.blend"))
    if not RENDER:
        return
    gm = bpy.data.meshes.new("ground")
    gb = bmesh.new()
    bmesh.ops.create_grid(gb, x_segments=1, y_segments=1, size=80)
    gb.to_mesh(gm)
    go = bpy.data.objects.new("ground", gm)
    gm.materials.append(mat("#5c6166", 0.9))
    COL.objects.link(go)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.5
    sun.data.angle = 0.1
    sun.rotation_euler = (math.radians(50), 0, math.radians(150))
    COL.objects.link(sun)
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.7, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    scene.world = w
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"

    def shot(fn, target, dist, scale, res=(2000, 1250)):
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = scale
        cam.data.clip_end = 500
        d = Vector((0.75, 1.0, 0.75)).normalized()
        cam.location = Vector(target) + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        COL.objects.link(cam)
        scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.filepath = os.path.join(PACK, fn)
        bpy.ops.render.render(write_still=True)

    shot("preview_vehicles.png", (-1.5, 12, 1), 80, 36)
    shot("preview_props.png", (-1.5, -17.5, 1), 80, 36)
    shot("preview_people.png", (-0.6, -30, 0.9), 60, 17, (2000, 700))


def finish_pack(tag, render=True):
    """For add-on scripts: export everything registered, write
    manifest_<tag>.json, lay the assets out in a grid, save
    blender/england_pack_<tag>.blend and render preview_<tag>.jpg."""
    global ASSETS
    man = export_all("manifest_%s.json" % tag)
    print("exported", len(man), "assets,", sum(a["triangles"] for a in man), "triangles")
    sizes = []
    for cat, name, root, objs, note in ASSETS:
        lo, hi = bounds(objs)
        sizes.append((lo, hi))
    total = sum((hi.x - lo.x + 1.0) * (hi.y - lo.y + 1.0) for lo, hi in sizes)
    roww = max(8.0, math.sqrt(total) * 1.5)
    x = y = rowd = 0.0
    maxx = 0.0
    for (cat, name, root, objs, note), (lo, hi) in zip(ASSETS, sizes):
        w, d = hi.x - lo.x + 1.0, hi.y - lo.y + 1.0
        if x + w > roww and x > 0:
            x, y, rowd = 0.0, y - rowd, 0.0
        root.location.x += x - lo.x + 0.5
        root.location.y += y - hi.y - 0.5
        x += w
        rowd = max(rowd, d)
        maxx = max(maxx, x)
    depth = -(y - rowd)
    os.makedirs(os.path.join(OUT_ASSETS, "blender"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_ASSETS, "blender", "england_pack_%s.blend" % tag))
    if not render:
        return man
    gm = bpy.data.meshes.new("ground")
    gb = bmesh.new()
    bmesh.ops.create_grid(gb, x_segments=1, y_segments=1, size=300)
    gb.to_mesh(gm)
    go = bpy.data.objects.new("ground", gm)
    gm.materials.append(mat("#5c6166", 0.9))
    COL.objects.link(go)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(150))
    COL.objects.link(sun)
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.7, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    scene.world = w
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 85
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = (maxx + depth) * 0.8 + 4
    cam.data.clip_end = 2000
    d = Vector((0.75, 1.0, 0.75)).normalized()
    cam.location = Vector((maxx / 2, -depth / 2, 1.0)) + d * 400
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    COL.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    scene.render.filepath = os.path.join(PACK, "preview_%s.jpg" % tag)
    bpy.ops.render.render(write_still=True)
    # GTW_PAGES=<n>: also render close-up pages of n assets each to /tmp/pages/<tag>_pNN.jpg
    n = int(os.environ.get("GTW_PAGES", "0") or 0)
    only = os.environ.get("GTW_ONLY", "")
    if n:
        os.makedirs("/tmp/pages", exist_ok=True)
        scene.render.resolution_x, scene.render.resolution_y = 1500, 1000
        scene.cycles.samples = 8
        for k in range(0, len(ASSETS), n):
            if only and str(k // n) not in only.split(","):
                continue
            obs = [o for a in ASSETS[k:k + n] for o in a[3]]
            lo, hi = bounds(obs)
            cam.data.ortho_scale = ((hi.x - lo.x) + (hi.y - lo.y)) * 0.75 + (hi.z - lo.z) * 0.6 + 1
            cam.location = (lo + hi) / 2 + d * 400
            scene.render.filepath = "/tmp/pages/%s_p%02d.jpg" % (tag, k // n)
            bpy.ops.render.render(write_still=True)
    return man


if __name__ == "__main__":
    build_vehicles()
    build_props()
    build_people()
    m = export_all()
    print("exported", len(m), "assets,", sum(a["triangles"] for a in m), "triangles")
    layout_and_render()
