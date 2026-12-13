"""The two envoys of Mutual Withdrawal, built on armistice-giant-authored.glb."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
import bmesh
import numpy as np
from performance import V, Q, X, Y, Z, bake
from stride import plant
from portrait import portrait, material, finish
from measured import paint, uv

src, out = map(Path, sys.argv[-2:])
assert (
    src.resolve() != out.resolve()
), "Keep the authored source separate from its review export"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
rig = bpy.data.objects["Armistice Giant"]
body = next(o for o in rig.children if o.type == "MESH")
assert len(body.data.vertices) == 12975
rng = random.Random(552)
brush = portrait(rig)
cloth = paint(
    "Worn olive velvet",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/march-deserters/armistice-giant-v1.png",
)
iron = material("Beaten iron", (0.129, 0.103, 0.084))
iron.metallic = 0.62
rim = material("Polished edging", (0.388, 0.274, 0.142))
rim.metallic = 0.57
leather = material("Oxhide", (0.057, 0.024, 0.014))
rust = material("Clotted seal", (0.153, 0.025, 0.009))
dark = material("Hollow", (0.01, 0.005, 0.003))
gold = material("Dead gold", (0.91, 0.481, 0.172))
gold.use_nodes = True
shader = gold.node_tree.nodes["Principled BSDF"]
shader.inputs["Emission Color"].default_value = (0.885, 0.347, 0.087, 1)
shader.inputs["Emission Strength"].default_value = 1.8


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


# Preserve the original heraldry, sleeve plates, pointed shoes and split hems.
# Pull back the rear lining and curve the two ridgelines around the standard.
# Remove only the ten old rigid ribbons. Keep the mast and crossbar,
# the source material slots and the rest of the authored surface intact.
banner_group = body.vertex_groups["banner"].index
remove = {
    v.index
    for v in body.data.vertices
    if any(g.group == banner_group and g.weight > 0.9999 for g in v.groups)
}
assert len(remove) == 440
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in remove], context="VERTS")
bm.to_mesh(body.data)
bm.free()
new_groups = {}
for v in body.data.vertices:
    n = body.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
    x, y, z = v.co
    if n == "standard":
        v.co.z = (z - 0.06363636) * 1.023
    else:
        index = int(n.split(".")[1])
        s = 2 * index - 1
        if n.startswith("envoy"):
            v.co.y = y * 1.526 - 0.032 + 0.054 * cos(x * 12.9)
            if z < 1.15:
                new_groups.setdefault("Skirt." + str(index), []).append(v.index)
        if n.startswith("mask"):
            v.co.y = (y - 0.009) * 1.675
        if n.startswith("arm"):
            v.co.y = 1.152 * y - 0.032
            if n.endswith(".1") and z < 1.193:
                new_groups.setdefault("Wrist." + str(index), []).append(v.index)
        if n.startswith("leg"):
            v.co.z -= (0.084 if not index else 0.094) * ease((0.641 - z) / 0.326)
            if z < 0.256:
                new_groups.setdefault("Foot." + str(index), []).append(v.index)

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, a, b, parent):
    j = bones.get(n) or bones.new(n)
    j.use_connect = False
    j.head = a
    j.tail = b
    j.parent = bones[parent] if parent else None


joint("Head", (0, 0, 2.144), (0, 0, 2.71), "standard")
joint("Fray", (0, 0, 2.346), (0, 0, 2.13), "banner")
joint("Truce", (0, 0, 0), (0, -1.6, 0), None)
legs = {}
for i in range(2):
    s = 2 * i - 1
    t = str(i)
    top = V((s * 0.257, 0.017, 1.253))
    knee = V((s * 0.452, -0.193, 0.723))
    foot = V((s * 0.538, -0.053 + i * 0.102, 0.138))
    legs[t] = (top, knee, foot, foot + X * s * 0.185)
    joint("leg." + t + ".0", top, knee, "envoy." + t)
    joint("leg." + t + ".1", knee, foot, "leg." + t + ".0")
    joint("Foot." + t, foot, foot + X * s * 0.183, "leg." + t + ".1")
    joint(
        "Skirt." + t, (s * 0.183, 0.06, 1.22), (s * 0.312, 0.116, 0.477), "envoy." + t
    )
    joint(
        "Wrist." + t,
        (s * 0.55, 0.043 * s - 0.031, 1.199),
        (s * 0.558, 0.043 * s - 0.031, 0.999),
        "arm." + t + ".1",
    )
    joint(
        "Knuckles." + t,
        (s * 0.552, 0.043 * s - 0.031, 1.071),
        (s * 0.551, 0.043 * s - 0.031, 0.935),
        "Wrist." + t,
    )
bones["banner"].parent = bones["Head"]
bpy.ops.object.mode_set(mode="OBJECT")
for n, indices in new_groups.items():
    for g in body.vertex_groups:
        g.remove(indices)
    body.vertex_groups.new(name=n).add(indices, 1, "REPLACE")


def ball(c, rad, m):
    return brush.grid(
        "Stud",
        lambda u, v: c
        + V(
            (
                rad[0] * cos(tau * u) * sin(pi * v),
                rad[1] * sin(tau * u) * sin(pi * v),
                -rad[2] * cos(pi * v),
            )
        ),
        14,
        10,
        m,
    )


def tube(line, r, m, k=19):
    brush.tube("Rolled edge", line, lambda u: r, m, k)


def rimline(center, a, b, r, m):
    tube(lambda t: center + a * cos(t * tau) + b * sin(t * tau), r, m, 36)


for i in range(2):
    t = str(i)
    s = 2 * i - 1
    brush.bone = "envoy." + t
    center = V((s * 0.187, 0.003, 1.664))
    ball(center, (0.172, 0.228, 0.311), dark)
    for j in range(1):

        def lapel(u, v):
            return V(
                (
                    s * (0.082 + 0.179 * (1 - v) * u + 0.058 * (1 - v)),
                    -0.249 - 0.055 * v - 0.009 * sin(pi * u),
                    1.927 - 0.442 * v - 0.068 * u,
                )
            )

        flap = brush.grid("Guard lapel", lapel, 12, 13, cloth)
        uv(
            flap,
            lambda q: (0.593 + 0.058 * (q % 13) / 12, 0.621 - 0.124 * (q // 13) / 13),
        )
        for edge in (0, 1):
            tube(lambda v: lapel(edge, v), 0.0045, leather)
        for k in range(13):
            ball(lapel(0.076, 0.062 + k * 0.052), (0.003,) * 3, rim)

    # The coat lining is a second hanging surface, with an overlapping
    # triangular lapel and blind stitches running down its front edge.
    def coat(u, v):
        a = (u - 0.5) * (4.323 - 0.937 * v)
        return V(
            (
                s * (0.199 + (0.196 + 0.093 * v) * cos(a) + 0.103 * v),
                (0.259 + 0.129 * v) * sin(a) + 0.027 * sin(15 * a + 3 * v),
                1.939 - 1.474 * v + 0.05 * v**3 * cos(12 * a) + 0.06 * sin(2 * a),
            )
        )

    for j in range(2):
        brush.bone = ("envoy." if not j else "Skirt.") + t

        def panel(u, v):
            return coat(u, 0.497 * j + v * (0.498 if not j else 0.503))

        g = brush.grid("Split lining", panel, 58, 22, cloth)
        uv(
            g,
            lambda q: (
                0.608
                + 0.064
                * (0.5 + 0.5 * sin(6.21 * (q % 59) / 58 + 1.07 * (j + q // 59 / 22))),
                0.606 - 0.111 * (j + q // 59 / 22),
            ),
        )
        for e in (0, 1):
            tube(lambda v: panel(e, v), 0.006, leather)
            for k in range(23):
                tube(
                    lambda v: panel(e * 0.973 + 0.013, (k + 0.52 * v) / 23),
                    0.0017,
                    rim,
                    3,
                )
    brush.bone = "envoy." + t
    for z in (1.319, 1.369):
        rimline(V((s * 0.207, 0.008, z)), X * 0.243, Y * 0.311, 0.016, leather)
    for j in range(6):
        c = V((s * (0.127 + j * 0.021), -0.303, 1.341))
        ball(c, (0.008, 0.007, 0.008), rim)
    ball(V((s * 0.105, -0.296, 1.343)), (0.043, 0.019, 0.044), rust)
    # Opposed sealed collars. The dark interior sits inside a rolled lip.
    brush.bone = "mask." + t
    c = V((s * 0.229, 0, 2.043))
    tilt = Q(Y, s * 0.314)

    def collar(u, v):
        return c + tilt @ V(
            (
                (0.118 + 0.019 * v) * cos(tau * u),
                (0.164 + 0.032 * v) * sin(tau * u),
                0.246 * v - 0.082,
            )
        )

    g = brush.grid("Gorget", collar, 44, 12, cloth)
    uv(g, lambda q: (0.584 + 0.063 * (q % 45) / 44, 0.734 + 0.026 * (q // 45) / 12))
    for v in (0.04, 0.801, 0.959):
        tube(lambda u: collar(u, v), 0.005, rim if v > 0.9 else iron, 44)
    brush.grid(
        "Sealed hollow",
        lambda u, v: c
        + tilt @ V((0.133 * cos(tau * u) * v, 0.19 * sin(tau * u) * v, 0.151)),
        46,
        5,
        dark,
    )
    for j in range(16):
        ball(collar(j / 16, 0.745), (0.007,) * 3, rim)
    brush.bone = "arm." + t + ".0"
    base = V((s * 0.433, 0.042 * s - 0.03, 1.807))
    for j in range(3):

        def shoulder(u, v):
            angle = tau * u
            arc = 0.045 + (1.462 if j == 0 else 0.593) * v + (0 if j == 0 else 1.07)
            return base + V(
                (
                    s * (0.024 * j + 0.157 * cos(angle) * sin(arc)),
                    0.214 * sin(angle) * sin(arc),
                    0.193 * cos(arc) - 0.078 * j - 0.052 * j * cos(angle),
                )
            )

        g = brush.grid("Pauldron", shoulder, 38, 12, cloth)
        uv(g, lambda q: (0.206 + 0.057 * (q % 39) / 38, 0.681 - 0.031 * (q // 39) / 12))
        tube(lambda u: shoulder(u, 1), 0.007, iron, 38)
        for k in range(12):
            ball(shoulder(k / 12, 0.86), (0.009,) * 3, rim)
    brush.bone = "Wrist." + t
    palm = V((s * 0.553, 0.041 * s - 0.039, 1.123))
    ball(palm, (0.061, 0.069, 0.102), iron)
    for h in (0, 0.034):
        rimline(palm + Z * (0.049 + h), X * 0.077, Y * 0.082, 0.009, rim)
    brush.bone = "Knuckles." + t
    for j in range(4):
        a = palm - Z * 0.046 + Y * (j - 1.5) * 0.033
        for k in range(3):
            d = V((-s * (k - 0.23) * 0.019, 0, -0.052 + 0.004 * abs(j - 1)))
            tube(lambda u: a + d * u, 0.014, iron, 6)
            ball(a, (0.017,) * 3, leather)
            a += d
# Rear knot and pennant ties.
brush.bone = "standard"
ball(V((0, 0.371, 1.622)), (0.174, 0.051, 0.197), leather)
for radius in (0.151, 0.134, 0.079):
    rimline(V((0, 0.410, 1.622)), X * radius, Z * radius, 0.006, rim)
for j in range(18):
    a = tau * j / 18
    ball(V((0.142 * cos(a), 0.414, 1.622 + 0.142 * sin(a))), (0.007,) * 3, rim)
for j in range(7):

    def braid(t):
        angle = tau * t + j * 0.91
        return V(
            (
                0.108 * sin(angle),
                0.432 + 0.012 * cos(2 * angle),
                1.622 + 0.109 * sin(3 * angle + 0.58 * j),
            )
        )

    tube(braid, 0.008, leather if j % 2 else iron, 64)
brush.bone = "Truce"
for s in (-1, 1):
    tube(
        lambda u: V((s * (0.016 + 0.011 * sin(33 * u)), -1.61 * u, 0.007)),
        0.006,
        gold,
        48,
    )
    for j in range(13):
        tube(
            lambda u: V((s * (0.017 + 0.062 * u), -0.12 * j - 0.03 * u, 0.006)),
            0.003,
            gold,
            3,
        )
# Two halves of one field standard. The fixed brass suspension rings follow
# the transverse bar, the hanging centre takes the banner's twist and the
# long ends take Fray's delayed pitch. Each new vertex has a rest-space
# weight based on its distance below the hem, including the pulled threads.
import harbor_mesh as loom

loom.rig = rig
loom.front = cloth
fixed = loom.group("standard")
linen = material("Faded armistice linen", (0.48, 0.356, 0.196))
linen.use_nodes = True
tree = linen.node_tree
principled = tree.nodes["Principled BSDF"]
principled.inputs["Roughness"].default_value = 0.924
# The weave, water stains, tarnished piping and peppering of oxides are
# packed as a texture so that the cloth also holds up when seen from behind.
n = 512
y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
grain = np.random.default_rng(1587)
dye = 0.68 + 0.095 * np.cos(x * 70 + y * 4) + 0.034 * np.sin(y * 107 + x * 17)
dye += 0.066 * np.sin(y * 816 + x * 16) * np.sin(x * 1440) + grain.normal(
    0.0, 0.047, (n, n)
)
dye *= 1 - 0.36 * np.clip(1 - 2.19 * y, 0, 1)
for _ in range(81):
    a, b = grain.uniform(0, 1, 2)
    size = grain.uniform(0.002, 0.056)
    stain = np.exp(-((x - a) ** 2 + ((y - b) * 1.63) ** 2) / size**2)
    dye *= 1 - stain * grain.uniform(0.106, 0.543)
pixels = np.ones((n, n, 4), dtype=np.float32)
pixels[:, :, :3] = dye[:, :, None] * np.array([1, 0.891, 0.717], dtype=np.float32)
selvedge = np.minimum(x, 1 - x)
pixels[(selvedge > 0.042) & (selvedge < 0.06), :3] *= [0.39, 0.256, 0.192]
pixels[(selvedge > 0.078) & (selvedge < 0.087), :3] *= [0.69, 0.46, 0.36]
image = bpy.data.images.new("Unbleached treaty cloth", n, n)
image.pixels.foreach_set(pixels.ravel())
image.pack()
node = tree.nodes.new("ShaderNodeTexImage")
node.image = image
tree.links.new(node.outputs["Color"], principled.inputs["Base Color"])
braid = material("Gilt thread", (0.698, 0.453, 0.205))
braid.metallic = 0.41
braid.roughness = 0.36
ends = material("Untwisted flax", (0.514, 0.378, 0.231))
cord = material("Red binding", (0.225, 0.035, 0.022))
random_edge = random.Random(321)
for side, lengths in [
    (-1, [0.188, 0.114, 0.164, 0.079, 0.123, 0.092]),
    (1, [0.139, 0.207, 0.088, 0.147, 0.062, 0.146]),
]:
    # Extend the ends of the original sloping bar without moving its centre.
    def bar(u):
        return V((side * u, 0, 2.601 - 0.114 * side * u))

    brush.bone = "standard"
    tube(lambda t: bar(0.146 + 0.073 * t), 0.011, iron, 13)
    for x0 in [0.163, 0.194, 0.21]:
        rimline(bar(x0), Y * 0.014, Z * 0.014, 0.0037, braid)
    ball(bar(0.223), (0.016, 0.017, 0.017), rim)

    def upper(u):
        return bar(0.026 + 0.154 * u) - 0.019 * Y - Z * (0.025 + 0.044 * sin(u * pi))

    for x0 in [0, 1]:
        p = bar(0.026 + 0.154 * x0)
        rimline(p - 0.009 * Z, Y * 0.017, Z * 0.021, 0.004, braid)
        ball(upper(x0), (0.009,) * 3, cord)

    def skin(u, v):
        # v is measured in metres below the folded top. Tails splay and
        # alternate in depth instead of occupying the same narrow plane.
        openout = ease((v - 0.135) / 0.196)
        wave = sin(24 * u + v * 8 + side * 0.5)
        roll = (
            0.022 * wave + 0.005 * sin(45 * u + v * 10) + 0.013 * sin(13 * u + v * 15)
        )
        p = upper(u)
        p.x += side * (
            0.022 * v + 0.054 * openout * u + 0.012 * sin(9 * u + v * 15) * openout
        )
        p.y += roll * ease(v / 0.075) + 0.041 * openout * sin(11 * u + side * 8 * v)
        p.z -= v + 0.009 * wave * ease(v / 0.184)
        return p

    def bound(v):
        if v < 0.15:
            return loom.mix("standard", "banner", ease(v / 0.15))
        return loom.mix("banner", "Fray", ease((v - 0.15) / 0.119))

    def field(u, v):
        return skin(u, v), bound(v), (u, 1 - v / 0.458)

    # One uninterrupted upper field divides into six independently cut
    # tails. Match their root sampling exactly, with the overlap hidden
    # inside the joint row of the original sheet.
    join = 0.186
    loom.grid(32, 72, lambda v, u: field(u, join * v), linen)
    loom.tube(upper, 0.0054, fixed, braid, 43, 7)
    for e in (0, 1):
        loom.tube(
            lambda t: skin(e, t * join), 0.0043, lambda t: bound(t * join), braid, 31, 7
        )
    # The paired lozenges echo the bronze rings on the reverse medallion.
    for face in [-1, 1]:
        for i, r in enumerate([0.269, 0.206]):

            def mark(t):
                return 0.5 + r * cos(tau * t), 0.084 + 0.185 * r * sin(tau * t)

            loom.tube(
                lambda t: skin(*mark(t)) + Y * face * 0.0016,
                0.0022 if i else 0.003,
                lambda t: bound(mark(t)[1]),
                braid if i else cord,
                28,
                6,
            )
        for row in range(22):
            a = (row + 0.15) / 22
            loom.tube(
                lambda t: skin(a + t * 0.025, 0.014) + Y * face * 0.0015,
                0.0012,
                fixed,
                ends,
                3,
                4,
            )
    for i, length in enumerate(lengths):

        def rag(u, v):
            pinch = ease(v) * (0.24 + 0.53 * v)
            x = (i + u + (0.5 - u) * pinch + 0.195 * v * sin(i + 3.3 * v)) / 6
            d = (
                join
                + v * length
                + 0.008 * (sin(18 * u + 3 * i) + 0.66 * sin(31 * u)) * v**7
            )
            x += 0.003 * sin(32 * v + i) * v * (1 - v)
            return x, d

        loom.grid(22, 12, lambda v, u: field(*rag(u, v)), linen)
        for e in [0, 1]:
            outer = (i == 0 and e == 0) or (i == 5 and e == 1)
            loom.tube(
                lambda v: skin(*rag(e, v)),
                lambda v: (0.0043 if outer else 0.0017) * (1 - 0.88 * v**2),
                lambda v: bound(rag(e, v)[1]),
                braid if outer else ends,
                29,
                5,
            )
        for j in range(7):
            start = random_edge.uniform(0.53, 0.97)
            u = random_edge.choice([0.016, 0.981])
            p = skin(*rag(u, start))
            fall = random_edge.uniform(0.016, 0.053)

            def thread(t):
                return p + V(
                    (0.007 * sin(5 * t + j), 0.011 * sin(3 * t + i), -fall * t)
                )

            loom.tube(
                lambda t: thread(t) - V((0, 0.011 * sin(i), 0.0)) - X * 0.007 * sin(j),
                lambda t: 0.0013 * (1 - 0.93 * t),
                bound(rag(u, start)[1]),
                ends,
                8,
                4,
            )

    # A loose tie on each end gives a readable silhouette even in profile.
    def tie(t):
        return bar(0.201) + V(
            (
                side * (0.009 * sin(t * 13) + 0.069 * t),
                0.021 * cos(t * 8) - 0.013,
                -(0.193 if side < 0 else 0.139) * t,
            )
        )

    loom.tube(tie, 0.0028, lambda t: bound(0.12 * t), cord, 26, 6)
    loom.bead(tie(1), 0.007, bound(0.12), rim)
finish(body, rig, None)
loom.finish("Twelve torn streamers")

counts = dict(Idle=106, Move=42, Attack=84, Hit=24, Victory=86, Yield=68)


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    move = name == "Move"
    split = beat("Attack", 0.012, 0.273, 0.338, 0.602)
    switch = beat("Attack", 0.339, 0.547, 0.663, 0.959)
    hit = beat("Hit", 0.018, 0.229, 0.319, 0.94)
    salute = beat("Victory", 0.021, 0.495, 0.742, 0.974)
    end = beat("Yield", 0.052, 0.912)
    strike = beat("Attack", 0.434, 0.569, 0.58, 0.786)
    key("standard", Q())
    key(
        "Head",
        Q(
            Y,
            0.041 * idle
            + 0.056 * move * sin(p)
            - 0.146 * hit
            - 0.083 * split
            + 0.117 * switch
            + 0.082 * salute
            + 0.289 * end,
        ),
    )
    key(
        "banner",
        Q(
            Z,
            0.165 * idle
            + 0.3 * move * sin(p)
            + 0.76 * split
            - 0.883 * switch
            - 0.468 * hit
            + 0.216 * salute
            + 0.196 * end,
        ),
    )
    key(
        "Fray",
        Q(
            X,
            0.212 * idle
            + 0.467 * move * sin(p + 0.73)
            - 0.452 * split
            + 0.637 * switch
            + 0.361 * hit
            + 0.233 * salute
            + 0.486 * end,
        ),
    )
    key("Truce")
    line = rig.pose.bones["Truce"]
    line.scale = (strike + 0.0001,) * 3
    line.keyframe_insert("scale", frame=round(t * counts[name]))
    for i in range(2):
        s = i * 2 - 1
        n = str(i)
        step = s * (move * sin(p) * 0.136 + 0.217 * split - 0.273 * switch)
        shift = V(
            (
                s * (0.039 * split + 0.043 * switch),
                step + 0.006 * idle * s + 0.071 * hit,
                -0.025
                - 0.013 * idle * s
                - 0.04 * move * sin(p) ** 2
                - 0.059 * split
                - 0.094 * switch
                - 0.059 * hit
                - 0.245 * end,
            )
        )
        key("envoy." + n, Q(), shift)
        key(
            "mask." + n,
            Q(
                Y,
                s
                * (
                    0.067 * idle
                    + 0.051 * move * sin(p)
                    + 0.169 * hit
                    - 0.176 * split
                    + 0.256 * switch
                    - 0.091 * salute
                    - 0.401 * end
                ),
            )
            @ Q(X, -step),
        )
        key(
            "arm." + n + ".0",
            Q(
                X,
                -1.51 * step
                - 0.071 * idle
                + 0.304 * hit
                - 0.293 * salute
                + 0.225 * end,
            )
            @ Q(
                Y, -s * (0.122 * move + 0.363 * split + 0.484 * switch + 0.834 * salute)
            ),
        )
        key(
            "arm." + n + ".1",
            Q(
                X,
                -0.236 * idle
                - 0.385 * split
                - 0.697 * switch
                - 0.543 * hit
                - 0.772 * salute
                - 0.172 * end,
            ),
        )
        key(
            "Wrist." + n,
            Q(
                Y,
                s
                * (
                    0.041 * idle
                    - 0.229 * split
                    + 0.237 * switch
                    + 0.144 * hit
                    + 0.258 * end
                ),
            ),
        )
        key(
            "Knuckles." + n,
            Q(
                Y,
                s
                * (
                    0.079 * idle
                    + 0.26 * move
                    + 0.558 * split
                    + 0.698 * hit
                    - 0.119 * switch
                    + 0.496 * salute
                    + 0.134 * end
                ),
            ),
        )
        key(
            "Skirt." + n,
            Q(X, 0.592 * step + 0.091 * idle + 0.348 * end + 0.164 * hit)
            @ Q(Y, -s * (0.086 * split + 0.114 * switch + 0.27 * end)),
        )
        phase = p + i * pi
        travel = V(
            (
                0,
                0.166 * move * sin(phase) + 1.11 * step - 0.123 * move * sin(phase),
                0.14 * move * max(0, sin(phase)) ** 2,
            )
        )
        if name == "Attack":
            travel.z = (
                0.089 * beat("Attack", 0.023, 0.134, 0.173, 0.283)
                + 0.146 * beat("Attack", 0.339, 0.421, 0.464, 0.58)
                + 0.072 * beat("Attack", 0.67, 0.778, 0.826, 0.961)
            )
            if (
                (i == 1 and t < 0.32)
                or (i == 0 and 0.32 < t < 0.639)
                or (i == 1 and t > 0.641)
            ):
                travel.z = 0

        def limb(k, q):
            key(
                {
                    "upper": "leg." + n + ".0",
                    "lower": "leg." + n + ".1",
                    "foot": "Foot." + n,
                }["upper" if k == n else "lower" if k.endswith(".Lower") else "foot"],
                q,
            )

        plant(legs, limb, n, travel - shift)


bake(rig, counts.values(), pose)
