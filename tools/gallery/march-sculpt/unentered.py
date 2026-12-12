"""The Unentered. Import the original catalog GLB and rebuild the ash habit
around the seven clay records. Run Blender with -- original.glb model.glb.
"""

import sys, bpy, bmesh, random
from pathlib import Path
from math import sin, cos, tau, pi, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import uv

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-2])
rig = bpy.data.objects["The Unentered"]
body = next(
    o
    for o in bpy.context.scene.objects
    if o.type == "MESH" and o.find_armature() == rig
)
assert len(body.data.vertices) == 26390
front, back, clay, seams = body.data.materials
for m in front, back:
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.899
    shader.inputs["Specular IOR Level"].default_value = 0.136
brush = portrait(rig)
rng = random.Random(807)
toward = -Y
right = X


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 640,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 960,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    brush.tube("Binding", fn, r if callable(r) else lambda t: r, mat, n)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


black = material("Vacancy", (0.0014, 0.0011, 0.001))
black.roughness = 1
black.use_nodes = True
shader = black.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value = (0.00009, 0.000067, 0.00006, 1)
shader.inputs["Specular IOR Level"].default_value = 0
coal = material("Charcoal", (0.013, 0.011, 0.01))
ash = material("Ash", (0.058, 0.047, 0.042))
ochre = material("Orange clay", (0.321, 0.105, 0.025))
bone = material("Broken edge", (0.207, 0.151, 0.106))
bronze = material("Verdigris", (0.117, 0.075, 0.049))
bronze.metallic = 0.683
pale = material("Dust", (0.542, 0.395, 0.26))
fire = material("Cinder", (0.931, 0.287, 0.031))
fibers = [coal, ash, bronze, bone]
# Extract the native painted tablets, their bevels and cracks. The previous
# hood and sleeves were nearly two-dimensional scans, rebuilt below.
bm = bmesh.new()
bm.from_mesh(body.data)
weights = bm.verts.layers.deform.active
bmesh.ops.delete(
    bm,
    geom=[
        v
        for v in bm.verts
        if not any(
            body.vertex_groups[g].name.startswith("tablet.") for g in v[weights].keys()
        )
    ],
    context="VERTS",
)
bm.to_mesh(body.data)
bm.free()
assert len(body.data.vertices) == 364
plates = [rig.data.bones["tablet." + str(i)].head_local.copy() for i in range(7)]
twist = [-0.119, 0.979, 0.478, -0.119, -0.478, -0.97, 0.219]
for v in body.data.vertices:
    i = int(body.vertex_groups[v.groups[0].group].name.split(".")[1])
    v.co.y += plates[i].y * 0.721
for p in plates:
    p.y *= 1.721
rig.data.bones["head"].name = "Head"
hip = pt(0, 0, 1.422)
chest = pt(0, 0, 1.538)
void = pt(0, 0.032, 1.971)
halo = pt(0, 0, 2.188)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, a, b, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = a
    j.tail = b
    if parent:
        j.parent = bones[parent]


for j in bones:
    j.use_connect = False
joint("pelvis", hip, chest)
joint("spine", chest, void, "pelvis")
joint("Head", void, void + Z * 0.412, "spine")
joint("orbit", halo, halo + Z * 0.193, "spine")
for i, c in enumerate(plates):
    joint("tablet." + str(i), c, c + Z * 0.13, "orbit")
limbs = {}
legs = {}
names = ("Index", "Middle", "Ring", "Little")
for i in (0, 1):
    s = 2 * i - 1
    k = str(i)
    a = pt(0.239 * s, 0, 1.921 + 0.019 * s)
    e = pt(0.342 * s, 0.095, 1.571)
    w = pt(0.397 * s, 0.224, 1.292 - 0.027 * s)
    h = w + pt(-0.023 * s, 0.019, -0.124)
    limbs[k] = (a, e, w, h)
    joint("arm." + k + ".0", a, e, "spine")
    joint("arm." + k + ".1", e, w, "arm." + k + ".0")
    joint("hand." + k, w, h, "arm." + k + ".1")
    joint("sleeve." + k, e, e - Z * 0.722, "arm." + k + ".0")
    for j, n in enumerate(names):
        base = h + pt((j - 1.5) * 0.016 * s, (1.5 - j) * 0.023, 0)
        joint(n + "." + k, base, base - Z * 0.084, "hand." + k)
    joint("Thumb." + k, w - Z * 0.027, h + X * (-s * 0.017), "hand." + k)
    top = hip + X * 0.128 * s
    ankle = pt(0.234 * s, 0.065 * s, 0.136)
    knee = top.lerp(ankle, 0.502) + toward * 0.097
    legs[k] = (top, knee, ankle)
    joint("leg." + k + ".0", top, knee, "pelvis")
    joint("leg." + k + ".1", knee, ankle, "leg." + k + ".0")
    joint("foot." + k, ankle, ankle + pt(0, 0.184, -0.072), "leg." + k + ".1")
    joint(
        "stole." + k, pt(0.132 * s, 0.231, 1.47), pt(0.212 * s, 0.289, 0.643), "pelvis"
    )
for j in range(9):
    a = tau * j / 9
    c = pt(0.192 * sin(a), 0.154 * cos(a), 1.416)
    joint("habit." + str(j), c, c - Z * 1.147, "pelvis")
for j in range(21):
    c = pt(0, 0, 1.814)
    joint("ash." + str(j), c, c + X * 0.094, "pelvis")
bpy.ops.object.mode_set(mode="OBJECT")

# A deeply recessed black opening stays empty from any viewing angle.
# Sweep the two torn edges down to a narrow V at the sternum.
brush.bone = "Head"


def hood(u, v, r=0):
    z, w, d, slit = at(
        v,
        [
            (1.815, 0.141, 0.167, 0.086),
            (1.97, 0.176, 0.214, 0.426),
            (2.113, 0.207, 0.219, 0.559),
            (2.233, 0.224, 0.213, 0.643),
            (2.336, 0.208, 0.198, 0.648),
            (2.401, 0.141, 0.149, 0.943),
        ],
    )
    a = slit + (tau - 2 * slit) * u
    w += r + 0.007 * cos(9 * a + 3 * v)
    d += r + 0.009 * sin(11 * a + 6 * v)
    return pt(
        w * sin(a),
        d * cos(a) - 0.078 * v,
        0.983 * z + 0.032 + 0.026 * cos(a) * v + 0.014 * sin(7 * a + 4 * v),
    )


patch(
    "Ash cowl",
    hood,
    91,
    32,
    front,
    lambda u, v: (379 + 27 * sin(tau * u * 3), 472 + 189 * (1 - v)),
)
# Upright fluting flares out around a narrow, empty recess. The visible
# backing is cut from the original reverse linen.
for j in range(13):

    def ridge(u, v):
        base = (j + u * 1.083) / 13.1
        t = 0.048 + 0.919 * v + 0.019 * sin(6 * u + j * 3) + 0.011 * cos(12 * u + 7 * j)
        return hood(base, t, 0.009 + 0.011 * sin(u * pi) + 0.002 * cos(t * 11 + j))

    if j in (5, 6, 7):
        patch(
            "Split cowl lining",
            ridge,
            11,
            27,
            back,
            lambda u, v: (123 + 211 * u, 181 + 592 * v),
        )
    else:
        patch(
            "Cracked basalt",
            ridge,
            11,
            27,
            front,
            lambda u, v: (250 + 31 * u, 465 + 235 * v),
        )
    tube(lambda t: ridge(0.04, t), 0.0047, coal, 26)
    for i in range(3):
        v = 0.178 + 0.285 * i + 0.051 * sin(3 * j + i)
        tube(
            lambda t: ridge(0.106 + 0.61 * t, v + 0.05 * t + 0.011 * sin(9 * t + j)),
            0.0027,
            coal,
            10,
        )
    if j in (1, 4, 6, 8, 11):
        for v in (0.128, 0.206, 0.765):
            bead(ridge(0.5, v), 0.0071, bronze)
# Broad, black inside to avoid a bright cap seen through the mouth.
brush.grid("Inner void", lambda u, v: hood(u, v, -0.017), 84, 29, black)
for u in (0, 1):
    brush.grid("Rim", lambda t, v: hood(u, t, -0.017 * v), 32, 5, coal)
    tube(lambda t: hood(u, t), 0.0071, bone, 35)
    tube(lambda t: hood(u, t, -0.012), 0.0051, bronze, 35)
    for j in range(9):
        p = hood(u, (j + 0.431) / 10)
        bead(p, 0.0059, ochre)
brush.grid("Hood top", lambda u, v: hood(u, 1, -0.017 * v), 84, 4, black)


# The far wall of the hood recedes well behind the lips.
def hollow(u, v):
    return hood(0.006, v, -0.022).lerp(hood(0.994, v, -0.022), u) + Y * (
        0.109 + 0.129 * sin(u * pi)
    )


brush.grid("Unentered", hollow, 41, 27, black)
brush.grid(
    "Deep lip", lambda u, v: hollow(u, 0).lerp(pt(0, 0.211, 1.779), v), 28, 6, black
)
for u in (0, 1):
    brush.grid(
        "Lining return",
        lambda t, v: hollow(u, t).lerp(hood(u, t, -0.016), v),
        27,
        6,
        black,
    )
for s in (-1, 1):

    def peeled(u, v):
        p = hood(0.013 if s == 1 else 0.987, 0.107 + 0.817 * v)
        return p + pt(
            s * (0.027 + 0.073 * sin(v * pi)) * u,
            0.022 * cos(pi * u),
            0.061 * u * v - 0.03 * sin(pi * v),
        )

    patch(
        "Flaked jaw",
        peeled,
        14,
        26,
        front,
        lambda u, v: (348 + 16 * u + 11 * v, 301 - 96 * v),
    )
    tube(lambda t: peeled(0.974, t), 0.0052, ash, 23)
brush.bone = "spine"


def habit(u, v, add=0):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.212, 0.181, 1.334),
            (0.172, 0.169, 1.506),
            (0.243, 0.198, 1.771),
            (0.272, 0.173, 1.897),
            (0.167, 0.161, 1.993),
        ],
    )
    r = add + 0.014 * sin(14 * a + 6 * v) + 0.009 * sin(9 * a - 8 * v)
    return pt((w + r) * sin(a), (d + r) * cos(a), z + 0.018 * cos(4 * a) * sin(pi * v))


patch(
    "Burnt linen",
    habit,
    91,
    34,
    front,
    lambda u, v: (303 + 28 * sin(tau * u), 445 - 87 * v),
)
oval(pt(0, 0.016, 1.856), 0.176 * X, 0.175 * Y, 0.086 * Z, black, 32)
for j in range(4):

    def collar(u, v):
        a = u * tau
        w = 0.134 + 0.04 * j + 0.048 * v + 0.01 * cos(6 * a + 3 * v)
        return pt(
            w * sin(a),
            w * cos(a) * 0.838,
            1.987
            - 0.026 * j
            - 0.092 * v
            - 0.11 * cos(a)
            + 0.041 * sin(a) ** 2
            - 0.048 * abs(cos(a)) ** 19
            + 0.013 * cos(9 * a + v),
        )

    patch(
        "Beaten neck guard",
        collar,
        81,
        11,
        front,
        lambda u, v: (290 + 16 * sin(tau * u), 408 + 27 * v),
    )
    tube(lambda t: collar(t, 0.989), 0.0042, bone if j == 3 else coal, 61)
    for i in range(13):
        u = (i + 0.07) / 13
        tube(
            lambda t: collar(u + 0.007 * sin(7 * t + i), 0.78 + 0.217 * t),
            0.0021,
            coal,
            6,
        )
# Broad, overlapping breastplates leave a notch at the centre.
for side in (-1, 1):

    def breast(u, v):
        x = side * (0.004 + 0.189 * u + 0.064 * u * v)
        return pt(
            x,
            0.269 - 0.092 * u * u + 0.027 * sin(pi * v) + 0.009 * side,
            1.641 + 0.207 * u + 0.21 * v + 0.029 * cos(3 * u) + 0.008 * sin(12 * u + v),
        )

    patch(
        "Broken gorget",
        breast,
        29,
        13,
        front,
        lambda u, v: (286 + 42 * u, 376 - 32 * v - 49 * u),
    )
    tube(lambda t: breast(t, 0), 0.0048, bronze, 21)
    tube(lambda t: breast(t, 1), 0.0061, coal, 21)
    tube(lambda t: breast(t, 0.061), 0.0037, bone, 25)
    for i in range(8):
        bead(breast(0.093 + 0.118 * i, 0.078), 0.0043, bronze)
    for j in range(6):
        u = 0.064 + j * 0.143
        tube(
            lambda t: breast(u + 0.027 * sin(7 * t + j), t * (0.367 + 0.203 * cos(j))),
            0.0024,
            ash,
            9,
        )
# Rows of narrow, cracked plates over the upper spine.
for j in range(7):
    w = 0.089 - 0.006 * j
    c = pt(0, -0.239 + 0.006 * j, 1.904 - 0.057 * j)

    def ridge(u, v):
        return c + pt(
            (2 * u - 1) * w,
            -0.028 * sin(pi * u) + 0.016 * v,
            0.027 * (2 * v - 1) - 0.046 * sin(pi * u),
        )

    patch("Fragment", ridge, 17, 9, front, lambda u, v: (262 + 19 * u, 531 + 49 * v))
    tube(lambda t: ridge(t, 0.01), 0.005, bronze, 19)
    for i in (0.124, 0.876):
        bead(ridge(i, 0.53), 0.0077, bone)
brush.bone = "pelvis"
for j in range(5):

    def wrap(u, v):
        a = u * tau
        r = 0.23 + 0.018 * sin(v * pi) + 0.01 * sin(5 * a + v * 2)
        return pt(
            r * sin(a),
            r * 0.891 * cos(a),
            1.413
            + 0.029 * j
            - 0.05 * v
            - 0.033 * abs(cos(a)) ** 9
            + 0.013 * sin(5 * a + j),
        )

    patch(
        "Cremation bindings",
        wrap,
        82,
        9,
        front,
        lambda u, v: (298 + 34 * sin(tau * u), 404 + 31 * v),
    )
    tube(lambda t: wrap(t, 0.894), 0.0054, coal, 53)


def skirt(u, v, add=0):
    a = tau * u
    flare = v**8
    r = (
        0.218
        + 0.221 * v
        + 0.152 * flare
        + 0.017 * sin(15 * a + 4 * v)
        + 0.019 * sin(9 * a - 5 * v)
        + add
    )
    return pt(
        r * sin(a),
        r * (0.812 + 0.071 * flare) * cos(a) - 0.127 * v**2,
        1.427 - 1.303 * v + 0.013 * cos(5 * a) + 0.013 * sin(28 * a) * v,
    )


patch(
    "Underskirt",
    lambda u, v: skirt(u, v * 0.917),
    98,
    33,
    front,
    lambda u, v: (328 + 11 * sin(tau * u), 473 + 269 * v),
)


def fringe(fn, count, base=0.028):
    for j in range(count):
        p = fn((j + 0.29) / count)
        drop = rng.uniform(0.009, base)
        tube(
            lambda t: p + pt(0.006 * sin(t * 6 + j), 0.007 * sin(t * 9 + j), -drop * t),
            lambda t: 0.0034 * (1 - t) + 0.00043,
            rng.choice(fibers[:3]),
            5,
        )


for j in range(9):
    brush.bone = "habit." + str(j)
    for layer in range(2):
        drop = (0.973 if j != 0 else 0.915) - layer * rng.uniform(0.039, 0.139)

        def panel(u, v):
            return skirt(
                (j + (0.5 - u) * 1.286) / 9 + 0.014 * sin(v * 3 + j),
                v * (drop + 0.014 * cos(8 * u + j) + 0.009 * sin(35 * u)),
                0.011 + 0.032 * layer + 0.011 * sin(9 * u + v * 6),
            )

        patch(
            "Ripped train",
            panel,
            24,
            28,
            front,
            lambda u, v: ((312 if not layer else 385) + 27 * u, 476 + 289 * v),
        )
        fringe(lambda t: panel(t, 1), 12, 0.043)
        tube(lambda t: panel(0.971, t), 0.005, coal, 23)
        if j in (2, 3, 4, 5, 6, 7):
            for k in range(4):
                tube(
                    lambda t: panel(0.067 + 0.009 * sin(13 * t), k * 0.193 + 0.181 * t),
                    0.0028,
                    ash,
                    14,
                )
    if j in (1, 8):

        def lapel(u, v):
            return skirt(
                (0.099 if j == 1 else -0.099) + 0.061 * (u - 0.5) + 0.021 * sin(v * pi),
                v * 0.927,
                0.069 + 0.012 * sin(8 * u + 6 * v),
            )

        patch(
            "Split lining",
            lapel,
            15,
            29,
            front,
            lambda u, v: (342 + 24 * u, 468 + 178 * v),
        )
brush.bone = "habit.0"


def stole(u, v):
    c = skirt(0, v * 0.772, 0.055)
    return c + pt(
        (u - 0.5) * (0.198 - 0.044 * v),
        0.013 * sin(9 * u + v * 11),
        -0.012 * sin(u * 36) * v,
    )


patch(
    "Blank register", stole, 29, 56, front, lambda u, v: (255 + 49 * u, 468 + 297 * v)
)
for i in (0.06, 0.94):
    tube(lambda t: stole(i, t), 0.0036, bronze, 32)
fringe(lambda t: stole(t, 1), 15)
for j in range(16):
    p = stole(0.117, 0.116 + 0.046 * j)
    tube(
        lambda t: p + pt(0.008 + 0.009 * t, 0.004, 0.006 * sin(t * pi)), 0.0028, ash, 5
    )
for k, (a, e, w, h) in limbs.items():
    s = int(k) * 2 - 1
    brush.bone = "stole." + k

    def sash(u, v):
        return pt(
            s * (0.169 + 0.117 * v + 0.053 * (2 * u - 1)),
            0.214 + 0.069 * v + 0.013 * cos(7 * u + v * 9),
            1.476 - v * (0.793 + 0.051 * sin(9 * u) + 0.019 * sin(29 * u)),
        )

    patch("Faded tabs", sash, 16, 27, front, lambda u, v: (339 + 23 * u, 445 + 192 * v))
    fringe(lambda t: sash(t, 1), 13, 0.062)
    brush.bone = "arm." + k + ".0"

    def sleeve(t, v):
        return (
            0.095
            + 0.026 * t
            + 0.011 * sin(tau * 8 * v + 5 * t)
            + 0.008 * cos(tau * 6 * v + 2 * t)
        )

    patch(
        "Ash shoulders",
        arc(a + Z * 0.043, e - Z * 0.052, sleeve),
        28,
        49,
        front,
        lambda t, v: (406 + 14 * sin(v * tau), 334 + 54 * t),
    )
    oval(a, 0.118 * X, 0.123 * Y, 0.093 * Z, coal, 19)

    # A tall triangular mantle shields the shoulder socket in profile.
    def mantle(u, v):
        q = tau * u
        r = 0.056 + 0.091 * v + 0.011 * cos(7 * q + v * 3)
        return a + pt(
            s * (0.061 * v + r * sin(q)),
            r * cos(q),
            0.158 - 0.208 * v + 0.087 * sin(q) + 0.026 * cos(4 * q) * v,
        )

    patch(
        "Scorched mantle",
        mantle,
        52,
        18,
        front,
        lambda u, v: (364 + 14 * sin(tau * u), 268 + 37 * v),
    )
    patch(
        "Mantle tip",
        lambda u, v: mantle(u, 0).lerp(a + pt(0.039 * s, 0, 0.157), v),
        52,
        6,
        front,
        lambda u, v: (385 + 9 * sin(tau * u), 255 + 28 * v),
    )
    tube(lambda t: mantle(t, 1), 0.0056, bronze, 43)
    tube(lambda t: mantle(t, 0.061), 0.0042, ash, 44)
    for j in range(11):

        def crack(t):
            return mantle(
                (j + 0.15 * sin(6 * t + j) + 0.073 * sin(t * 17)) / 11,
                1 - t * (0.268 + 0.192 * cos(j * 11)),
            )

        tube(crack, lambda t: 0.0031 * (1 - t) + 0.00036, coal, 12)
        bead(crack(0.131), 0.0041, ochre)
    for j in range(3):

        def shell(u, v):
            q = tau * u
            r = 0.057 + 0.036 * v + 0.018 * j + 0.009 * cos(11 * q + v * 4)
            return a + pt(
                r * sin(q) + s * (0.029 * j + 0.029 * v),
                r * cos(q),
                0.086 - 0.092 * v - 0.051 * j + 0.057 * s * sin(q) + 0.008 * cos(4 * q),
            )

        patch(
            "Flaked pauldrons",
            shell,
            52,
            9,
            front,
            lambda u, v: (378 + 11 * sin(tau * u), 265 + 39 * v),
        )
        tube(lambda t: shell(t, 1), 0.0046, bronze, 36)
        for i in range(12):
            tube(
                lambda t: shell(i / 12 + 0.009 * sin(7 * t + i), 0.526 + t * 0.462),
                0.0027,
                coal,
                7,
            )
    brush.bone = "sleeve." + k

    def train(u, v):
        q = (u - 0.5) * 4.832
        r = 0.099 + 0.039 * v + 0.017 * sin(q * 6 + v * 5) + 0.008 * cos(3 * q - 6 * v)
        return e + pt(
            s * (0.062 * v + r * sin(q)),
            -0.113 * v - r * cos(q),
            0.078
            - (0.332 + 0.57 * cos(q / 2) ** 2 + 0.049 * sin(q * 7) + 0.02 * cos(q * 19))
            * v,
        )

    patch(
        "Hanging sleeve",
        train,
        49,
        29,
        front,
        lambda u, v: (384 + 19 * u, 475 + 192 * v),
    )
    fringe(lambda t: train(t, 1), 31, 0.067)
    for u in (0.008, 0.98):
        tube(lambda t: train(u, t), 0.0063, ash, 29)
    brush.bone = "arm." + k + ".1"
    patch(
        "Shrouded arm",
        arc(
            e + Z * 0.084,
            w,
            lambda t, v: 0.081 - 0.037 * t + 0.006 * sin(37 * t + v * tau),
        ),
        37,
        23,
        front,
        lambda t, v: (428 + 9 * cos(tau * v), 447 + 36 * t),
    )
    for j in range(8):

        def binding(t):
            q = t * tau
            r = 0.078 - 0.004 * j
            return e.lerp(w, 0.123 + 0.107 * j) + pt(
                r * cos(q), r * sin(q), 0.013 * cos(2 * q + j) + 0.016 * sin(q)
            )

        tube(binding, 0.0063, coal, 18)
    brush.bone = "hand." + k
    oval(w, 0.043 * X, 0.044 * Y, 0.046 * Z, coal)
    patch(
        "Palm",
        arc(
            w + Z * 0.02,
            h - Z * 0.01,
            lambda t, v: 0.043 + 0.012 * sin(pi * t) + 0.006 * cos(4 * tau * v),
        ),
        22,
        19,
        front,
        lambda t, v: (420 + 9 * cos(tau * v), 493 + 29 * t),
    )
    for j, n in enumerate(names):
        brush.bone = n + "." + k
        p = rig.data.bones[brush.bone].head_local.copy()

        def finger(t):
            return p + pt(
                -s * (0.039 * t**3 - 0.016 * sin(pi * t)),
                0.014 * sin(4 * t + j) - 0.028 * t * t,
                -(0.088 - 0.009 * abs(j - 1)) * sin(t * 1.92),
            )

        tube(finger, lambda t: 0.017 - 0.006 * t, coal, 18)
        for v in (0.18, 0.49, 0.769):
            bead(finger(v), 0.0163 - 0.004 * v, ash)
        tube(
            lambda t: finger(0.86 + t * 0.14) - s * X * 0.014 * t,
            lambda t: 0.009 * (1 - t) + 0.0001,
            bronze,
            7,
        )
    brush.bone = "Thumb." + k
    tube(
        lambda t: w
        + pt(-s * (0.026 + 0.059 * sin(t * 1.92)), 0.026 + 0.031 * t, -0.116 * t),
        lambda t: 0.023 - 0.011 * t,
        coal,
    )
for k, (a, e, h) in legs.items():
    brush.bone = "leg." + k + ".0"
    patch(
        "Leg",
        arc(a, e, lambda t, v: 0.105 - 0.014 * t),
        17,
        18,
        front,
        lambda t, v: (325 + 9 * sin(tau * v), 453 + 246 * t),
    )
    brush.bone = "leg." + k + ".1"
    patch(
        "Bound shin",
        arc(e + Z * 0.036, h, lambda t, v: 0.09 + 0.006 * sin(39 * t) - 0.023 * t),
        31,
        18,
        front,
        lambda t, v: (323 + 8 * sin(tau * v), 615 + 121 * t),
    )
    brush.bone = "foot." + k
    sole = h - h.z * Z

    def shoe(u, v):
        q = u * tau
        z, d, r, shift = at(
            v,
            [
                (0, 0.158, 0.081, 0.062),
                (0.021, 0.171, 0.093, 0.065),
                (0.073, 0.169, 0.094, 0.061),
                (0.102, 0.131, 0.091, 0.026),
                (0.155, 0.081, 0.078, 0),
                (0.213, 0.084, 0.083, 0),
            ],
        )
        return sole + pt(r * sin(q), shift + d * cos(q), z)

    patch(
        "Ash shoes",
        shoe,
        37,
        22,
        front,
        lambda u, v: (378 + 13 * sin(tau * u), 895 - 39 * v),
    )
    oval(sole + pt(0, 0.062, 0.016), 0.083 * X, 0.157 * Y, 0.016 * Z, coal)
    for v in (0.134, 0.222, 0.817, 0.901):
        tube(lambda t: shoe(t, v), 0.0051, ash, 26)

# The old records keep their chipped edges. Give the backs recessed ruling
# and build burnt borders on both faces so the turn reads from the side.
for i, c in enumerate(plates):
    brush.bone = "tablet." + str(i)
    r = Q(Z, twist[i])
    x = r @ X
    y = r @ Y
    w = [0.072, 0.076, 0.085, 0.09, 0.084, 0.072, 0.073][i]
    d = [0.123, 0.145, 0.136, 0.118, 0.132, 0.156, 0.131][i]

    def tablet(t, side):
        a = t * tau
        f = (sin(a) ** 8 + cos(a) ** 8) ** (-1 / 8)
        return (
            c
            + (x * (w - 0.004) * sin(a) + Z * (d - 0.006) * cos(a)) * f
            + y * 0.017 * side
        )

    for side in (-1, 1):
        tube(lambda t: tablet(t, side), 0.0037, bronze, 44)
        for j in range(3):
            bead(tablet(0.131 + j * 0.326, side), 0.0053, ochre)
    for j in range(6):
        z = d * (0.67 - 0.251 * j)
        tube(
            lambda t: c
            + x * (-0.739 + 1.367 * t) * w
            + y * 0.019
            + Z * (z + 0.003 * sin(4 * t + j)),
            0.0022,
            seams,
            11,
        )
    tube(
        lambda t: c
        + x * (0.036 * sin(7 * t + i) + 0.026 * t)
        + Z * d * (1 - 0.73 * t)
        - y * 0.018,
        0.0017,
        coal,
        12,
    )

cinder = pt(0, 0, 1.814)
for i in range(21):
    brush.bone = "ash." + str(i)
    q = i * 2.4
    size = rng.uniform(0.015, 0.052)
    radial = V((sin(q), 0, cos(q)))
    cross = radial.cross(Y)
    oval(
        cinder,
        radial * size,
        cross * size * 0.55,
        Y * size * 1.32,
        ochre if i % 3 else pale,
        8,
    )
    for j in range(3):
        tube(
            lambda t: cinder
            + radial * (0.01 * j + 0.011 * sin(t * 7 + i))
            + Y * (0.041 * j + (0.135 + 0.021 * i) * t)
            + cross * (0.028 * sin(t * 4 + j)),
            lambda t: 0.0051 * (1 - t) + 0.00051,
            [fire, ash, pale][j],
            11,
        )
finish(body, rig, None)

timings = {"Idle": 112, "Move": 40, "Attack": 76, "Hit": 22, "Victory": 90, "Yield": 66}


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    pulse = sin(2 * p) * walk
    idle = sin(p) * (name == "Idle")
    rise = beat("Attack", 0.017, 0.254, 0.411, 0.652)
    close = beat("Attack", 0.217, 0.397, 0.537, 0.703)
    launch = beat("Attack", 0.419, 0.572, 0.613, 0.801)
    return_hand = beat("Attack", 0.599, 0.767, 0.808, 0.991)
    hit = beat("Hit", 0, 0.193, 0.239, 0.613)
    recoil = beat("Hit", 0.184, 0.489, 0.577, 1)
    spread = beat("Victory", 0.018, 0.399, 0.61, 0.838)
    judge = beat("Victory", 0.378, 0.692, 0.736, 0.97)
    throne = beat("Victory", 0.709, 0.968)
    buckle = beat("Yield", 0.047, 0.328, 0.366, 0.589)
    sink = beat("Yield", 0.138, 0.878)
    step = pt(
        0.023 * idle + 0.039 * stride - 0.038 * rise + 0.051 * launch + 0.043 * hit,
        0.016 * idle - 0.047 * rise + 0.079 * launch - 0.105 * hit,
        0.014 * idle
        + 0.016 * pulse
        + 0.05 * rise
        - 0.062 * launch
        - 0.052 * recoil
        + 0.052 * spread
        - 0.166 * sink,
    )
    key("pelvis", Q(), step)
    spine = Q(
        X,
        0.032 * idle
        + 0.047 * pulse
        - 0.157 * rise
        + 0.204 * launch
        + 0.066 * return_hand
        - 0.271 * hit
        + 0.193 * recoil
        - 0.129 * spread
        + 0.171 * judge
        - 0.079 * throne
        + 0.301 * buckle
        + 0.394 * sink,
    ) @ Q(
        Z,
        0.072 * idle
        + 0.106 * stride
        + 0.284 * rise
        - 0.167 * launch
        - 0.237 * hit
        - 0.154 * spread
        + 0.189 * judge
        + 0.213 * sink,
    )
    key("spine", spine)
    key(
        "Head",
        Q(
            X,
            -0.064 * idle
            - 0.211 * rise
            + 0.126 * close
            + 0.158 * launch
            - 0.226 * hit
            + 0.258 * recoil
            - 0.178 * spread
            + 0.294 * judge
            - 0.181 * throne
            + 0.527 * sink,
        )
        @ Q(
            Z,
            -0.197 * idle
            - 0.123 * stride
            - 0.356 * rise
            + 0.208 * launch
            + 0.188 * hit
            - 0.451 * judge
            + 0.257 * sink,
        ),
    )
    for k, (a, e, h) in legs.items():
        s = int(k) * 2 - 1
        dest = (
            h
            + pt(0, -s * 0.173 * cos(p) * walk, 0.134 * max(0, s * stride) ** 2)
            - step
        )
        knee = e.lerp((a + dest) * 0.5, 0.421) + toward * (
            0.048
            + 0.052 * max(0, s * stride)
            + 0.093 * launch
            + 0.062 * recoil
            + 0.241 * sink
        )
        upper = (e - a).rotation_difference(knee - a)
        lower = (h - e).rotation_difference(dest - knee)
        key("leg." + k + ".0", upper)
        key(
            "leg." + k + ".1",
            upper.inverted() @ lower,
            upper.inverted() @ (knee - a) - (e - a),
        )
        key("foot." + k, lower.inverted(), lower.inverted() @ (dest - knee) - (h - e))
        arm = Q(
            X,
            -s * 0.119 * stride
            + 0.061 * idle
            - 0.427 * rise
            - 0.833 * launch
            + 0.321 * return_hand
            + 0.268 * hit
            - 0.362 * recoil
            - 0.718 * spread
            - 0.301 * judge
            + 0.459 * sink,
        ) @ Q(
            Y,
            -s
            * (
                0.042 * idle
                + 0.991 * rise
                + 0.131 * close
                + 0.387 * launch
                + 0.145 * hit
                + 1.069 * spread
                + 0.297 * judge
                + 0.189 * throne
                - 0.116 * sink
            ),
        )
        key("arm." + k + ".0", arm)
        key(
            "arm." + k + ".1",
            Q(
                X,
                -0.063 * idle
                - 0.591 * rise
                - 0.247 * launch
                - 0.631 * hit
                + 0.261 * recoil
                - 0.807 * spread
                - 0.116 * judge
                - 0.308 * buckle,
            )
            @ Q(
                Z, -s * (0.242 * rise + 0.652 * launch + 0.236 * recoil + 0.532 * judge)
            ),
        )
        key(
            "hand." + k,
            Q(
                X,
                0.093 * idle
                + 0.446 * rise
                - 0.464 * close
                + 0.758 * launch
                - 0.31 * hit
                - 0.54 * spread
                + 0.717 * judge
                + 0.372 * sink,
            )
            @ Q(
                Y, s * (0.171 * stride + 0.232 * rise - 0.227 * launch + 0.159 * throne)
            ),
        )
        key(
            "sleeve." + k,
            (spine @ arm).inverted()
            @ Q(
                X,
                0.086 * idle
                + 0.154 * s * stride
                + 0.311 * rise
                - 0.307 * launch
                + 0.26 * hit
                + 0.201 * spread
                - 0.114 * judge
                + 0.13 * sink,
            )
            @ Q(
                Y, -s * (0.321 * rise + 0.247 * launch + 0.483 * spread + 0.118 * judge)
            ),
        )
        for j, n in enumerate((*names, "Thumb")):
            fan = (j - 1.4) if j != 4 else -2.1
            key(
                n + "." + k,
                Q(
                    Y,
                    s
                    * (
                        0.089 * idle
                        + 0.041 * stride
                        + 0.273 * close
                        - 0.356 * launch
                        + 0.549 * hit
                        - 0.396 * spread
                        + 0.692 * judge
                        + 0.381 * sink
                    ),
                )
                @ Q(X, fan * (0.109 * rise + 0.147 * launch + 0.118 * spread)),
            )
        key(
            "stole." + k,
            Q(
                X,
                0.045 * idle
                + 0.116 * s * stride
                + 0.124 * rise
                - 0.239 * launch
                + 0.182 * hit
                - 0.238 * judge
                - 0.304 * sink,
            ),
        )
    for j in range(9):
        a = tau * j / 9
        # Lift the train on the final bow without sliding the planted soles.
        key(
            "habit." + str(j),
            Q(
                Z,
                0.063 * idle
                + 0.139 * stride
                + 0.131 * rise
                - 0.123 * launch
                + 0.104 * hit
                + 0.151 * spread
                + 0.204 * sink,
            )
            @ Q(
                X,
                0.054 * idle
                + 0.116 * sin(p + a) * walk
                - 0.048 * launch
                + 0.076 * recoil
                - 0.091 * judge
                - 0.115 * sink * cos(a),
            )
            @ Q(
                Y,
                -sin(a)
                * (0.098 * rise + 0.081 * launch + 0.179 * spread + 0.148 * sink),
            ),
            Z
            * (
                0.074 * launch
                + 0.059 * recoil
                + 0.183 * sink
                + 0.027 * walk
                + 0.022 * idle**2
            ),
        )
    orbit = Q(
        Y,
        0.118 * idle
        + 0.076 * stride
        - 0.183 * rise
        + 0.121 * launch
        + 0.112 * hit
        + 0.19 * spread
        - 0.211 * judge,
    ) @ Q(
        Z,
        0.101 * idle
        + 0.118 * stride
        + 0.278 * rise
        + 0.487 * hit
        + 0.358 * spread
        + 0.446 * sink,
    )
    key(
        "orbit",
        orbit,
        pt(
            0,
            -0.226 * rise - 0.119 * hit - 0.16 * spread,
            0.074 * rise + 0.145 * spread - 0.438 * sink,
        ),
    )
    for i, c in enumerate(plates):
        phase = i * tau / 7
        drift = (sin(p + phase) - sin(phase)) * (walk or name == "Idle")
        side = (i - 3) / 3
        arc = c - halo
        disp = arc * (
            0.047 * drift
            + 0.295 * rise
            + 0.176 * close
            + 0.142 * return_hand
            + 0.247 * hit
            + 0.304 * spread
            - 0.099 * sink
        )
        disp += pt(
            0.033 * drift,
            0.094 * drift + 0.153 * launch + 0.138 * judge + 0.247 * sink * cos(phase),
            0.061 * drift
            + 0.045 * stride
            - 0.118 * launch
            + 0.148 * recoil * cos(phase)
            + 0.198 * judge * sin(phase)
            - (0.435 + 0.131 * sin(phase)) * sink,
        )
        # Every clay face turns edge-on to the enemy before the names fly out.
        angle = pi * 0.5 * (1 if i < 4 else -1) - twist[i]
        alignment = (spine @ orbit).inverted() @ Q(Z, angle)
        spin = Q(
            Z,
            0.174 * drift
            + 0.422 * hit
            + 0.283 * spread
            + tau * smooth((t - 0.22) / 0.57) * (name == "Victory")
            + 1.06 * sink,
        ) @ Q(X, 0.069 * drift + 0.249 * hit + 0.416 * judge + 1.131 * sink)
        key("tablet." + str(i), spin.slerp(alignment, close), disp)
    # The attack traces one lane. Shards accelerate together, then scatter
    # and burn away before their hidden bones return to the chest.
    frame = round(t * 76)
    for j in range(21):
        q = j * 2.39996
        travel = smooth((frame - 32 - j % 4) / (13 + j % 4)) if name == "Attack" else 0
        swell = beat(
            "Attack",
            (30 + j % 4) / 76,
            (36 + j % 4) / 76,
            (44 + j % 4) / 76,
            (52 + j % 4) / 76,
        )
        r = 0.123 + 0.289 * travel + 0.079 * sin(j * 7)
        dest = pt(
            (0.17 if j == 0 else 0.25 if j == 1 else 1) * r * cos(q),
            0.278 + travel * (2.743 - 0.034 * j),
            1.823 + r * sin(q) - 0.76 * travel - 0.219 * travel**2,
        )
        key(
            "ash." + str(j),
            Q(Y, q + travel * 3.792 * swell),
            (dest - cinder - step) if swell > 0 else V(),
        )
        spark = rig.pose.bones["ash." + str(j)]
        spark.scale = (0.00001 + 0.99999 * swell,) * 3
        spark.keyframe_insert("scale", frame=round(t * timings[name]))


bake(rig, tuple(timings.values()), pose)
