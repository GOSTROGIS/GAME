"""Ironroot Auroch, Cinderward. Blender -b -P ironroot.py -- original.glb model.glb"""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import Q, V, X, Y, Z, bake
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    paint,
    material,
    path,
    joint,
    ease,
    profile,
)

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
rig = h.rig = next(o.find_armature() for o in parts if o.find_armature())
assert "trunk" in rig.data.bones and "horn.1" in rig.data.bones
for o in parts:
    bpy.data.objects.remove(o, do_unlink=True)
rig.animation_data_clear()
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
rig.matrix_world.identity()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "trunk":
        bones.remove(b)
root = V((0, 0.23, 1.27))
neck = V((0, -0.526, 1.486))
head = V((0, -1.019, 1.644))
jaw = head + V((0, -0.083, -0.177))
tail = V((0, 1.019, 1.476))
brush = tail + V((0, 0.467, -0.395))
end = brush + V((0, 0.428, -0.18))
bones["trunk"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + 0.212 * Z
joint("Neck", neck, head, "Root")
joint("Head", head, head - 0.39 * Y - 0.217 * Z, "Neck")
joint("Jaw", jaw, jaw - 0.434 * Y - 0.213 * Z, "Head")
joint("Tail", tail, brush, "Root")
joint("Brush", brush, end, "Tail")
sides = (-1, 1)
limbs = {}
for s in sides:
    joint(f"Ribs.{s}", neck + 0.144 * Y, neck + 0.36 * Y - 0.52 * Z, "Root")
    ear = head + V((s * 0.181, -0.094, -0.057))
    joint(f"Ear.{s}", ear, ear + s * 0.267 * X, "Head")
    for front in [True, False]:
        n = ("Fore" if front else "Hind") + f".{s}"
        if front:
            a, k, b = (
                V((s * 0.347, -0.472, 1.408)),
                V((s * 0.479, -0.449, 0.815)),
                V((s * 0.586, -1.048, 0.183)),
            )
        else:
            a, k, b = (
                V((s * 0.275, 0.649, 1.216)),
                V((s * 0.314, 1.216, 0.704)),
                V((s * 0.304, 1.267, 0.183)),
            )
        limbs[n] = (front, s, a, k, b)
        joint(n, a, k, "Root")
        joint(n + ".Cannon", k, b, n)
        joint(n + ".Hoof", b, b - 0.217 * Y - 0.12 * Z, n + ".Cannon")
        joint(n + ".Scar", b - 0.178 * Z, b - 0.178 * Z + 0.52 * Y, n + ".Hoof")
h.sculpt()
h.front = iron = paint(
    "Ironroot",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/glasswood/ironroot-auroch-v5.png",
)
bs = iron.node_tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.358
bs.inputs["Metallic"].default_value = 0.327


def enamel(name, c, r, m, g=0):
    t = material(name, c)
    t.roughness = r
    t.metallic = m
    if g:
        t.use_nodes = True
        b = t.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = g
        b.inputs["Roughness"].default_value = r
    return t


pitch = enamel("Black glass", (0.009, 0.006, 0.008), 0.226, 0.38)
steel = enamel("Blued steel", (0.104, 0.091, 0.115), 0.254, 0.721)
edge = enamel("Whetstone", (0.292, 0.261, 0.238), 0.225, 0.714)
bark = enamel("Heartwood", (0.044, 0.024, 0.018), 0.561, 0.22)
rootline = enamel("Furrow", (0.189, 0.063, 0.017), 0.419, 0.257, 0.294)
copper = enamel("Russet", (0.324, 0.126, 0.034), 0.298, 0.64)
blood = enamel("Furnace", (0.652, 0.145, 0.014), 0.278, 0.23, 0.672)
light = enamel("Hot sap", (1, 0.62, 0.21), 0.274, 0.24, 1.73)
rng = random.Random(8853)
rf = rng.uniform
body = group("Root")
mask = group("Head")


def patch(x=582, y=211):
    return x / 1050, 1 - y / 700


def strand(points, r, w, m=steel, n=10, k=6):
    tube(
        lambda u: path(points, u),
        r,
        w,
        m,
        n,
        k,
        lambda u, v: patch(535 + 78 * u, 178 + 56 * v),
    )


def thorn(o, d, r, w, m=iron):
    pts = [o, o + d * 0.51 + r * 0.391 * Z, o + d]
    strand(pts, lambda t: r * (1 - t) ** 1.25 + 0.0004, w, m, 6, 7)
    strand(
        [o + r * 0.74 * Z, pts[1] + r * 0.314 * Z, pts[2]],
        lambda t: r * 0.071 * (1 - t) + 0.00041,
        w,
        edge,
        3,
        4,
    )


def cords(pts, r, w, m=iron, n=18, k=10, count=4):
    strand(pts, r, w, m, n, k)
    # Raised helices on the principal root, etched in copper and blue iron.
    for j in range(count):

        def rib(t):
            d = (
                path(pts, min(1, t + 0.002)) - path(pts, max(0, t - 0.002))
            ).normalized()
            x = d.cross(X if abs(d.x) < 0.82 else Z).normalized()
            a = tau * j / count + 1.23 * t
            return path(pts, t) + 0.957 * r(t) * (x * cos(a) + d.cross(x) * sin(a))

        tube(
            rib,
            lambda t: 0.079 * r(t) + 0.001,
            w,
            [steel, copper, pitch, edge][j % 4],
            n,
            5,
        )


# Sculpt the long axis from a narrow croup up to a pronounced wither.
torso = [
    (-1.047, 1.562, 0.131, 0.163),
    (-0.831, 1.495, 0.323, 0.351),
    (-0.557, 1.443, 0.519, 0.644),
    (-0.294, 1.413, 0.573, 0.692),
    (0.014, 1.344, 0.519, 0.587),
    (0.352, 1.313, 0.352, 0.351),
    (0.636, 1.311, 0.382, 0.355),
    (0.902, 1.28, 0.304, 0.321),
    (1.087, 1.25, 0.039, 0.075),
]


def barrel(t, a, pad=0):
    y, z, r, b = profile(torso, t)
    return V(((r + pad) * sin(a), y, z + (b + pad) * cos(a)))


def burden(t):
    return mix("Neck", "Root", ease((t - 0.045) * 4.67))


def hide(t, v):
    a = tau * v
    p = barrel(t, a, 0.01 * sin(23 * a + 6 * t) * sin(pi * t))
    return p, burden(t), patch(416 + t * 351 + 76 * sin(a), 255 - 95 * cos(a))


grid(55, 54, hide, iron)
# A banked furnace appears between the paired articulated costal arches.
for s in sides:
    w = group(f"Ribs.{s}")
    oval(
        V((s * 0.386, -0.297, 1.382)),
        X * 0.174,
        Y * 0.511,
        Z * 0.413,
        bark,
        body,
        22,
        16,
    )
    for i in range(7):
        t = 0.231 + i * 0.067

        def cage(u, r=0):
            return barrel(
                t + 0.075 * sin(u * pi) - 0.033 * u, s * (0.19 + u * 2.654), 0.039 + r
            )

        thickness = 0.051 - 0.0028 * i
        tube(
            cage,
            lambda u: thickness * (1 + 0.361 * sin(u * pi)),
            w,
            iron,
            24,
            11,
            lambda u, v: patch(568 + 53 * v, 173 + 103 * u),
        )
        for j in [-1, 0, 1]:
            tube(
                lambda u: cage(u, thickness * (1.173 if j == 0 else 0.98))
                + j * thickness * 0.525 * Y,
                0.005,
                w,
                [steel, edge, copper][j],
                23,
                5,
            )
        tube(
            lambda u: cage(0.22 + u * 0.527, 0.011) + 0.066 * Y,
            lambda u: 0.013 * sin(u * pi),
            w,
            blood,
            13,
            5,
        )
        for j in range(4):
            u = 0.13 + j * 0.147
            o = cage(u, 0.026)
            thorn(o, V((0.074 * s, 0.137, 0.113 - 0.052 * j)), 0.041, w)
    # The shoulder blade and haunch remain distinct from the cage.
    for i, t in enumerate((0.25, 0.746)):
        ctr = barrel(t, s * pi * 0.5, -0.105)
        oval(ctr, 0.197 * X, 0.301 * Y, 0.406 * Z, iron, body, 22, 16, patch(622, 236))
        for j in range(7):
            a = 0.221 + j * 0.38
            p = ctr + V((s * 0.163, -0.223 * sin(a), 0.315 * cos(a)))
            strand(
                [
                    p + 0.168 * Y + 0.095 * Z,
                    p + 0.017 * s * X,
                    p - 0.038 * Y - 0.174 * Z,
                ],
                lambda u: 0.04 * sin(pi * u),
                body,
                iron,
                9,
                7,
            )
# Broken spines and swept secondary splinters.
for i in range(15):
    t = 0.087 + 0.059 * i
    d = (0.11 + 0.309 * exp(-(((t - 0.366) / 0.22) ** 2))) * rf(0.8, 1.19)
    thorn(
        barrel(t, 0, -0.054), V((rf(-0.06, 0.06), d * 0.723, d)), d * 0.257, burden(t)
    )
    for s in sides:
        thorn(
            barrel(t, s * 0.238, -0.023),
            V((s * 0.086, d * 0.717, d * 0.534)),
            d * 0.158,
            burden(t),
        )


# Tapered nasal shield, jaw sling, flared muzzle and recesses for the fire-lit eyes.
def skull(t, v):
    a = v * tau
    y, z, xr, zr = profile(
        [
            (0.151, 0.021, 0.132, 0.166),
            (0.045, -0.042, 0.267, 0.239),
            (-0.116, -0.096, 0.243, 0.246),
            (-0.231, -0.181, 0.193, 0.182),
            (-0.383, -0.276, 0.139, 0.148),
            (-0.492, -0.324, 0.162, 0.107),
            (-0.532, -0.345, 0.056, 0.041),
        ],
        t,
    )
    return (
        head + V((sin(a) * xr, y, cos(a) * zr + z)),
        mask,
        patch(283 + 44 * sin(a), 194 + t * 156),
    )


grid(28, 26, skull, iron, True)
muzzle = head + V((0, -0.474, -0.332))
oval(muzzle, 0.171 * X, 0.091 * Y, 0.094 * Z, pitch, mask, 26, 13)
oval(muzzle - 0.085 * Z, 0.134 * X, 0.072 * Y, 0.029 * Z, pitch, group("Jaw"), 18, 10)
oval(
    muzzle - 0.111 * Z + 0.015 * Y,
    0.129 * X,
    0.076 * Y,
    0.036 * Z,
    iron,
    group("Jaw"),
    20,
    9,
    patch(316, 294),
)
for s in sides:
    chin = jaw + 0.134 * s * X
    cords(
        [
            chin,
            chin - 0.152 * Y - 0.167 * Z,
            muzzle - 0.124 * Z + 0.053 * Y + 0.062 * s * X,
        ],
        lambda u: 0.076 - 0.043 * u,
        group("Jaw"),
        n=12,
        k=8,
        count=2,
    )
    for j in range(4):
        thorn(
            chin - V((0, 0.061 * j, 0.075 + 0.056 * j)),
            V((0.026 * s, 0.055, -0.098 + 0.017 * j)),
            0.033,
            group("Jaw"),
            bark,
        )
    # Small crescent nostrils with a cast lip.
    nostril = muzzle + V((s * 0.087, -0.071, 0.016))
    oval(nostril, 0.039 * X + s * 0.021 * Y, 0.015 * Y, 0.027 * Z, pitch, mask)
    strand(
        [
            nostril - 0.032 * s * X,
            nostril + 0.029 * Z,
            nostril + 0.036 * s * X - 0.009 * Z,
        ],
        0.008,
        mask,
        copper,
        10,
    )
    strand(
        [
            nostril - 0.018 * Z,
            nostril - 0.022 * Z - 0.011 * Y,
            nostril + 0.015 * s * X - 0.015 * Y - 0.014 * Z,
        ],
        0.004,
        mask,
        blood,
        6,
    )
    e = head + V((s * 0.175, -0.215, -0.114))
    oval(e, X * 0.071, Y * 0.059, Z * 0.062, pitch, mask, 20, 10)
    iris = e + V((s * 0.043, -0.039, -0.003))
    oval(iris, X * 0.026, Y * 0.023, Z * 0.026, blood, mask)
    oval(iris + 0.012 * s * X - 0.012 * Y, 0.016 * X, 0.016 * Y, 0.019 * Z, light, mask)
    oval(
        iris + 0.023 * s * X - 0.023 * Y, 0.012 * X, 0.012 * Y, 0.0047 * Z, pitch, mask
    )
    for j in [-1, 1]:
        strand(
            [
                e + V((-0.022 * s, -0.065, -0.011)),
                iris + V((0.014 * s, -0.009, 0.032 * j)),
                e + V((0.092 * s, 0.023, 0.031 * j)),
            ],
            lambda t: 0.01 + 0.012 * t,
            mask,
            steel if j > 0 else copper,
            13,
        )
    # Brow sweeps back over the canthus and up towards the roots of the horns.
    cords(
        [
            muzzle + V((s * 0.038, -0.046, 0.049)),
            head + V((s * 0.066, -0.33, -0.076)),
            e + 0.056 * Z - 0.036 * Y,
            e + 0.112 * Z + 0.098 * s * X + 0.067 * Y,
        ],
        lambda t: 0.011 + 0.059 * t,
        mask,
        n=18,
        k=9,
        count=3,
    )
    p = head + V((s * 0.198, -0.086, -0.057))
    ew = group(f"Ear.{s}")
    oval(
        p + 0.139 * s * X,
        s * 0.192 * X + 0.031 * Y + 0.031 * Z,
        0.046 * Y,
        0.071 * Z,
        iron,
        ew,
        18,
        9,
        patch(364, 201),
    )
    oval(
        p + 0.159 * s * X - 0.031 * Y + 0.013 * Z,
        s * 0.129 * X + 0.028 * Y + 0.027 * Z,
        0.021 * Y,
        0.042 * Z,
        bark,
        ew,
    )
    thorn(p + 0.245 * s * X + 0.021 * Z, V((s * 0.127, 0.045, 0.041)), 0.051, ew, steel)
    # Bowed roots, interlocking saw-tooth rings, tapering upturned tine.
    horn = [
        head + V((s * x, y, z))
        for x, y, z in [
            (0.124, -0.083, 0.041),
            (0.353, -0.138, 0.188),
            (0.582, -0.195, 0.248),
            (0.817, -0.242, 0.241),
            (1.057, -0.278, 0.207),
            (1.266, -0.322, 0.268),
            (1.418, -0.433, 0.422),
            (1.514, -0.538, 0.638),
        ]
    ]

    def bow(t):
        return path(horn, t)

    def basis(t):
        axis = (bow(min(1, t + 0.001)) - bow(max(0, t - 0.001))).normalized()
        up = axis.cross(-s * Y).normalized()
        return up, axis.cross(up)

    def radius(t):
        return 0.174 * (1 - t**1.71) ** 1.132 + 0.004

    def rim(t, a, depth=1):
        u, v = basis(t)
        return bow(t) + radius(t) * depth * (u * cos(a) + v * sin(a))

    def horn_skin(t, v):
        a = v * tau + t * 1.643
        return (
            rim(
                t,
                a,
                1
                + 0.037 * cos(8 * a - 13 * t)
                + 0.048 * sin(19 * tau * t + 2 * cos(a * 3)),
            ),
            mask,
            patch(352 + 224 * t, 191 - 27 * cos(a) - 39 * sin(pi * t)),
        )

    grid(77, 23, horn_skin, iron)
    for j in range(8):
        tube(
            lambda t: rim(t, j * tau / 8 + t * 1.647),
            lambda t: 0.085 * radius(t),
            mask,
            [steel, copper, steel, edge][j % 4],
            38,
            5,
        )
    for j in range(12):
        t = 0.047 + 0.073 * j
        tube(
            lambda v: rim(t + 0.017 * sin(3 * tau * v + j), tau * v, 1.018),
            radius(t) * 0.082,
            mask,
            copper if j in [1, 3] else steel,
            22,
            6,
        )
        for k in range(3):
            a = pi + (0.653 if k == 0 else -0.43 if k == 1 else pi) + rf(-0.283, 0.283)
            p = rim(t, a, 0.91)
            thorn(
                p,
                (p - bow(t)) * rf(0.371, 0.73) + X * s * 0.077,
                radius(t) * 0.243,
                mask,
            )
    for j in range(4):
        thorn(
            head + V((s * (0.086 + 0.055 * j), -0.109 - 0.038 * j, 0.107 + 0.017 * j)),
            V((0.056 * s, 0.036, 0.246 - 0.039 * j)),
            0.065,
            mask,
        )
cords(
    [
        muzzle + 0.066 * Z,
        head + V((0, -0.345, -0.032)),
        head + V((0, -0.26, 0.097)),
        head + V((0, -0.074, 0.166)),
    ],
    lambda t: 0.025 + 0.059 * t,
    mask,
    n=18,
    k=9,
    count=3,
)
thorn(head + V((0, -0.133, 0.104)), V((0, 0.052, 0.282)), 0.095, mask)
# Root tail splits into a broken hooked crown.
for n, p, q in [("Tail", tail, brush), ("Brush", brush, end)]:
    w = group(n)
    cords(
        [p, p.lerp(q, 0.47) + Z * (0.047 if n == "Tail" else -0.032), q],
        lambda u: 0.039 + 0.044 * (1 - u) if n == "Tail" else 0.042 + 0.041 * u,
        w,
        n=16,
        k=9,
    )
    for i in range(6):
        t = 0.16 * i
        for s in sides:
            thorn(p.lerp(q, t), V((0.075 * s, 0.128, 0.067 - 0.015 * i)), 0.032, w)
for i in range(5):
    thorn(
        end,
        V(((i - 2) * 0.058, 0.21 - abs(i - 2) * 0.017, 0.237 - 0.111 * i)),
        0.072,
        group("Brush"),
    )
# Heavy scapulae, hocks, rolled fetlocks and paired iron claws.
for n, (front, s, a, k, b) in limbs.items():
    w = group(n)
    low = group(n + ".Cannon")
    shoe = group(n + ".Hoof")
    elbow = a.lerp(k, 0.539) + Y * (0.102 if front else -0.114)
    cords(
        [a + 0.115 * Z, a, elbow, k],
        lambda t: 0.093 + 0.106 * sin((0.229 + t * 0.764) * pi),
        w,
        n=19,
        k=13,
    )
    for j in range(6):
        d = s * X * cos(tau * j / 6) + Y * sin(tau * j / 6)
        p = elbow + 0.143 * d
        cords(
            [a + 0.143 * d + 0.127 * Z, p, k + 0.067 * d],
            lambda u: 0.025 + 0.029 * sin(pi * u),
            w,
            n=10,
            k=6,
            count=1,
        )
        thorn(p, Y * 0.103 + Z * 0.178 + 0.102 * d, 0.053, w)
    oval(k, 0.117 * X, 0.137 * Y, 0.131 * Z, iron, w, 16, 9, patch(574, 423))
    thorn(k + 0.074 * Y, V((s * 0.047, 0.135, 0.132)), 0.066, w)
    mid = k.lerp(b, 0.589) + Y * (0.043 if not front else -0.029)
    cords([k, mid, b], lambda t: 0.071 + 0.026 * cos(t * tau), low, n=16, k=10)
    for i in range(4):
        t = i * 0.216 + 0.13
        p = path([k, mid, b], t)
        r = 0.072 + 0.026 * cos(t * tau)
        for j in [-1, 1]:
            p0 = p + j * 0.009 * Z
            tube(
                lambda u: p0 + r * (X * cos(tau * u) + Y * sin(tau * u)),
                0.008,
                low,
                copper if j < 0 else steel,
                13,
                5,
            )
        thorn(p + 0.046 * s * X, V((s * 0.071, 0.056, 0.097)), 0.029, low)
    oval(b, 0.129 * X, 0.124 * Y, 0.103 * Z, iron, shoe, 18, 11, patch(485, 572))
    for j in [-1, 1]:

        def keratin(t, v):
            a = v * tau
            y, z, xr, yr = profile(
                [
                    (-0.064, 0.00004, 0.006, 0.005),
                    (-0.07, 0.00008, 0.068, 0.161),
                    (-0.066, 0.024, 0.067, 0.157),
                    (-0.048, 0.093, 0.064, 0.133),
                    (-0.017, 0.154, 0.055, 0.099),
                    (0, 0.183, 0.034, 0.062),
                ],
                t,
            )
            return (
                b
                + V(
                    (0.071 * j + xr * cos(a), y + yr * sin(a), max(z, 0.00004) - 0.183)
                ),
                shoe,
                patch(481 + 18 * cos(a), 625 - 54 * t),
            )

        grid(13, 16, keratin, iron)
        for l in range(5):
            v = 0.541 + 0.098 * l
            tube(
                lambda u: keratin(0.272 + 0.664 * u, v)[0],
                lambda t: 0.005 * (1 - 0.61 * t),
                shoe,
                steel if l % 2 else edge,
                7,
                5,
            )
        thorn(
            b + V((j * 0.072, 0.043, -0.021)),
            V((0.027 * j, 0.084, -0.091)),
            0.036,
            shoe,
            bark,
        )
    # Two thin irregular lines written into the soil, never drawn between feet.
    for j in [-1, 1]:
        p = b - 0.175 * Z + 0.024 * j * X
        strand(
            [
                p,
                p + 0.253 * Y - 0.008 * j * X,
                p + 0.673 * Y + 0.018 * j * X,
                p + (1.26 if front else 0.921) * Y,
            ],
            lambda t: 0.006 * (1 - t) + 0.0003,
            group(n + ".Scar"),
            rootline,
            12,
            5,
        )


# The dried root is split along its grain. Each break has two bevels, a
# lifted tip and a dark undercut, with the warm cut edge on the upper lip.
def flake(start, delta, normal, width, weight, m=iron):
    u = delta.normalized()
    side = normal.cross(u).normalized()
    top = u.cross(side)
    left, right = rf(0.734, 1.145), rf(0.714, 1.153)
    centre = rf(-0.226, 0.22)
    drift = rf(0.042, 0.353)
    px = rf(518, 596)
    py = rf(151, 199)

    def split(t, v):
        a = v * tau
        r = width * sin(t * pi) ** 0.631
        x = r * cos(a) * (left if cos(a) < 0 else right)
        z = r * sin(a) * (0.441 if sin(a) > 0 else 0.263)
        z += width * (0.487 * t + drift * t**3 - 0.266 * (1 - t))
        p = start + delta * t + side * (x + centre * r * t) + top * z
        return p, weight, patch(px + 67 * t, py + 28 * cos(a))

    grid(7, 7, split, m)
    tube(
        lambda t: split(0.074 + t * 0.897, 0.281 - 0.093 * t)[0],
        lambda t: width * 0.061 * (1.08 - 0.843 * t),
        weight,
        rng.choice([steel, copper, steel, edge]),
        6,
        4,
    )


# Concentric cheek plates help separate the near-black muzzle from the chest.
for s in sides:
    for j in range(4):
        p = head + V((s * (0.134 + 0.024 * j), -0.318 + 0.035 * j, -0.18 + 0.013 * j))
        flake(
            p,
            V((s * 0.072, 0.188 - 0.022 * j, -0.166 + 0.029 * j)),
            s * X - 0.172 * Y,
            0.059,
            mask,
        )
        thorn(p + Y * 0.064, V((0.058 * s, 0.149, -0.093)), 0.031, mask, steel)
    # Deep overlapping breast collar, following the changing neck weights.
    for i in range(4):
        t = 0.117 + 0.038 * i
        for j in range(7):
            a = 0.625 + j * 0.315
            rad = X * s * sin(a) + Z * cos(a)
            start = barrel(t, s * a, -0.018)
            direction = barrel(t + 0.115, s * (a + 0.446), 0.042) - start
            flake(start, direction, rad, 0.081, burden(t))
    for j in range(6):
        start = V((s * (0.061 + 0.061 * j), -0.913 + 0.023 * j, 1.394 + 0.051 * j))
        endp = V((s * (0.051 + 0.066 * j), -0.603 + 0.042 * j, 0.764 + 0.042 * j))
        mid = start.lerp(endp, 0.5) - 0.042 * Y
        wt = mix("Root", "Neck", 0.28)
        strand(
            [start, mid, endp], lambda t: 0.062 * sin(pi * t) ** 0.713, wt, iron, 11, 8
        )
        flake(start, mid - start - 0.048 * Z, -Y, 0.07, wt)
        flake(mid + 0.071 * Z, endp - mid - 0.054 * Z, -Y, 0.074, wt)
        strand(
            [start, mid - 0.06 * Y, endp],
            lambda t: 0.005 * sin(pi * t),
            wt,
            copper,
            11,
            4,
        )
    # Half-open lateral shields and lit seams between the rib tips.
    w = group(f"Ribs.{s}")
    for i in range(7):
        for j in range(4):
            t = 0.231 + i * 0.067
            u = 0.16 + 0.176 * j + 0.031 * (i % 2)
            a = 0.19 + u * 2.654
            rad = X * s * sin(a) + Z * cos(a)
            p = barrel(t + 0.075 * sin(u * pi) - 0.033 * u, s * a, 0.062)
            flake(p, V((s * 0.019, 0.096, 0.051 - 0.081 * j)), rad, 0.068, w)
            if j == 2 or j == 1:
                strand(
                    [p - 0.031 * Z, p + 0.018 * Y, p + 0.059 * Z + 0.057 * Y],
                    0.005,
                    w,
                    rootline,
                    6,
                    4,
                )
    # Distinct rump with descending muscles and chipped black caps.
    for i in range(6):
        t = 0.613 + i * 0.062
        for j in range(5):
            a = 0.376 + j * 0.391 + 0.084 * (i % 2)
            start = barrel(t, s * a, 0.009)
            rad = X * s * sin(a) + Z * cos(a)
            flake(
                start,
                barrel(t + 0.064, s * (a + 0.53), 0.053) - start,
                rad,
                0.069,
                body,
            )
    for j in range(6):
        p = V((s * (0.038 + 0.053 * j), 1.004 - 0.037 * j, 1.427 + 0.013 * j))
        q = V((s * (0.034 + 0.069 * j), 0.93 - 0.049 * j, 0.984 + 0.036 * j))
        mid = p.lerp(q, 0.5) + 0.093 * Y + 0.047 * s * X
        strand([p, mid, q], lambda t: 0.052 * sin(pi * t), body, iron)
        flake(p + 0.018 * Y, mid - p - 0.063 * Z, Y, 0.061, body)
        flake(mid + 0.064 * Z, q - mid - 0.072 * Z, Y, 0.067, body)
for n, (front, s, a, k, b) in limbs.items():
    w = group(n)
    elbow = a.lerp(k, 0.539) + Y * (0.102 if front else -0.114)
    for j in range(7):
        d = s * X * cos((j - 3) * 0.585) + Y * sin((j - 3) * 0.585)
        p = elbow + 0.174 * d
        flake(a + 0.193 * d, p - a - 0.182 * d, d, 0.093, w)
        flake(p + 0.084 * Z, k - p + 0.092 * d - 0.035 * Z, d, 0.081, w)
        flake(k + 0.106 * d + 0.064 * Z, 0.042 * d - 0.19 * Z, d, 0.039, w)
    for j in range(6):
        d = X * cos(tau * j / 6) + Y * sin(tau * j / 6)
        flake(
            b + 0.103 * d + 0.043 * Z,
            0.057 * d - 0.116 * Z,
            d,
            0.047,
            group(n + ".Hoof"),
        )
# The jaw hinges under a roof of black glass. The tongue stays inside the
# lower dental arch when the head lifts to bellow.
oral = group("Jaw")
oval(
    jaw + V((0, -0.174, -0.156)),
    X * 0.11,
    Y * 0.204 - Z * 0.097,
    Z * 0.039,
    pitch,
    oral,
    19,
    9,
)
oval(
    jaw + V((0, -0.213, -0.151)),
    X * 0.079,
    Y * 0.158 - Z * 0.073,
    Z * 0.024,
    bark,
    oral,
    16,
    9,
)
for s in sides:
    for j in range(6):
        p = jaw + V((s * 0.099, -0.149 - 0.036 * j, -0.124 - 0.019 * j))
        thorn(p, V((s * 0.004, -0.019, 0.038 + 0.009 * (j % 2))), 0.019, oral, edge)
    # Split the smooth hip into a fan of recurved plate tips.
    ctr = barrel(0.746, s * pi * 0.5, -0.105)
    for j in range(7):
        a = (j - 3) * 0.389
        for k in range(3):
            f = k * 0.439 - 0.63
            normal = V((s * cos(a) * cos(f), sin(a) * cos(f), sin(f)))
            start = ctr + V((normal.x * 0.185, normal.y * 0.303, normal.z * 0.39))
            flake(start, normal * 0.068 + 0.118 * Y - 0.164 * Z, normal, 0.062, body)
    for i in range(5):
        p = V((s * (0.132 + 0.061 * i), -0.708, 1.548 + 0.034 * i))
        flake(
            p - 0.149 * Y - 0.091 * Z,
            0.275 * Y + 0.231 * Z,
            s * X + 0.21 * Z,
            0.094,
            group("Neck"),
        )

# Taper the nasal bridge into a long, drooping pad. Jaw and teeth move together.
for p, weight in zip(h.verts, h.weights):
    if weight[0][0] in ("Head", "Jaw"):
        pull = ease((-1.21 - p.y) / 0.301) * ease((1.573 - p.z) / 0.221)
        p.z -= 0.112 * pull
        p.y -= 0.046 * pull
        p.x *= 1 - 0.19 * pull

h.finish("Ironroot Auroch")
print("Triangles", len(h.faces) * 2, flush=True)
counts = {"Idle": 120, "Move": 36, "Attack": 90, "Hit": 26, "Victory": 104, "Yield": 74}


def pose(name, t, p, key, beat):
    def a(start, end, release, stop):
        return beat("Attack", start / 90, end / 90, release / 90, stop / 90)

    run = float(name == "Move")
    wind = a(0, 23, 28, 39)
    shove = a(27, 46, 46, 76)
    lower = a(11, 34, 42, 50)
    toss = a(45, 54, 55, 78)
    recoil = beat("Hit", 0, 0.204, 0.226, 0.92)
    bellow = beat("Victory", 0.052, 0.224, 0.594, 0.897)
    fold = beat("Yield", 0.086, 0.817)
    wave = sin(p)
    turn = (
        0.089 * wave
        + 0.407 * wind
        - 0.512 * a(34, 48, 48, 68)
        + 0.236 * bellow * sin(p * 3)
    )
    shift = V(
        (
            0.045 * wave + 0.067 * wind - 0.089 * shove,
            0.173 * a(0, 19, 20, 30)
            - 0.331 * a(21, 32, 67, 80)
            - 0.420 * a(30, 46, 46, 68)
            + 0.154 * recoil
            + 0.215 * fold,
            0.034 * wave
            + 0.069 * run * (cos(2 * p) - 1)
            - 0.142 * wind
            - 0.079 * shove
            + 0.056 * toss
            + 0.065 * bellow
            - 0.407 * fold,
        )
    )
    key("Root", Q(), shift)
    key(
        "Neck",
        Q(Z, turn * 0.41)
        @ Q(
            X,
            0.031 * wave
            + 0.089 * run * sin(2 * p)
            + 0.351 * lower
            - 0.259 * toss
            - 0.285 * bellow
            + 0.463 * fold
            - 0.199 * recoil,
        ),
    )
    key(
        "Head",
        Q(Z, 0.59 * turn)
        @ Q(
            Y,
            0.038 * wave
            + 0.324 * wind
            - 0.174 * shove
            + 0.118 * bellow * sin(4 * p)
            + 0.204 * recoil,
        )
        @ Q(
            X,
            0.059 * wave
            + 0.131 * lower
            - 0.241 * toss
            - 0.181 * bellow
            + 0.099 * run * cos(2 * p)
            + 0.174 * fold
            - 0.094 * recoil,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.055 * (1 - cos(p))
            + 0.43 * bellow
            + 0.251 * toss
            + 0.218 * recoil
            + 0.118 * run * (1 - cos(p * 2)),
        ),
    )
    key(
        "Tail",
        Q(Z, 0.287 * sin(2 * p) + 0.213 + 0.476 * shove - 0.347 * wind)
        @ Q(X, 0.122 * wave + 0.536 * bellow + 0.273 * run - 0.211 * fold),
    )
    key(
        "Brush",
        Q(Z, 0.468 * sin(2 * p - 0.871) + 0.389 * shove)
        @ Q(X, 0.146 * sin(3 * p) + 0.231 * bellow + 0.289 * fold),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.094 * sin(3 * p + s)
                    + 0.507 * lower
                    + 0.646 * fold
                    - 0.271 * bellow
                ),
            )
            @ Q(Z, s * (0.417 * wind + 0.221 * recoil)),
        )
        key(
            f"Ribs.{s}",
            Q(Y, -s * (0.041 * wave + 0.063 * wind + 0.087 * bellow - 0.036 * fold)),
        )
    for n, (front, s, a0, k, b) in limbs.items():
        # Walk in diagonal pairs. Split the advance into two planted braces.
        phase = p + pi * float(front == (s > 0))
        stagger = 0 if front == (s > 0) else 11
        t0 = 21 + stagger
        t1 = 56 + stagger
        step = a(t0, t0 + 10, t1, t1 + 11)
        lift = a(t0, t0 + 5, t0 + 5, t0 + 10) + a(t1, t1 + 5, t1 + 5, t1 + 11)
        paw = a(3, 10, 12, 21) if front and s == 1 else 0
        high = 0.213 * lift + 0.232 * paw + 0.176 * run * max(0, sin(phase)) ** 2
        d = V(
            (
                s * (0.073 * step + 0.06 * lift),
                -0.666 * step + 0.243 * run * cos(phase) + 0.207 * paw,
                high,
            )
        )
        bend = Y + 0.062 * s * X
        upper, lower_leg, extra = h.solve(a0, k, b, a0 + shift, b + d, bend)
        key(n, upper, extra)
        key(n + ".Cannon", upper.inverted() @ lower_leg)
        key(n + ".Hoof", lower_leg.inverted())
        label = n + ".Scar"
        key(label)
        bone = rig.pose.bones[label]
        bone.scale = (0.0001 + ease(1 - high / 0.022),) * 3
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
