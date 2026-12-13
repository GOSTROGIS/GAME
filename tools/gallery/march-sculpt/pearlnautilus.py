"""Pearl Nautilus · one light remains.
blender -t 1 -b -P pearlnautilus.py -- original.glb /tmp/pearl_nautilus/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
src, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    joint,
    profile,
    material,
    paint,
    path,
    ease,
    solve,
)
from performance import bake, X, Y, Z, Q, V

old = bpy.data.objects["Pearl Nautilus"]
assert len(old.data.vertices) == 15813
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Pearl Nautilus"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "Body":
        bones.remove(bone)
F = -Y
rng = random.Random(2477)
rf = rng.uniform
sides = (-1, 1)
bones["Body"].name = "Root"
art = (
    Path(__file__).resolve().parents[3]
    / "site/infirmary/procession/pearl_nautilus.webp"
)
h.front = scale = paint("Pearl shell", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.394


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
eye = ink("Amber eye", (0.724, 0.313, 0.023), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(x, y):
    return x / 890, 1 - y / 890


# The logarithmic whorl is made from successive chambers. A pair of
# apertures below the penultimate suture leaves its inner flame visible.
def P(x, d, z):
    return X * x + F * d + Z * z


origin = P(0, -0.193, 1.377)
head = P(0, 0.661, 1.222)
hood = head + P(0, 0.034, 0.17)
bones["Root"].head = origin
bones["Root"].tail = origin + Z * 0.172
joint("Shell", origin, origin + Z * 0.416, "Root")
joint("Head", head, head + F * 0.251, "Root")
joint("Hood", hood, hood + F * 0.246, "Head")
joint("Jaw", head + F * 0.147 - Z * 0.137, head + F * 0.231 - Z * 0.201, "Head")


def radial(a):
    return F * cos(a) + Z * sin(a)


def radius(a):
    return 0.73 * exp(-a * 0.163)


def core(a):
    return origin + radial(a) * radius(a)


def spiral(a, v):
    r = radius(a)
    depth = 0.478 * r * cos(v)
    width = (0.091 + 0.455 * sqrt(r)) * sin(v)
    return (
        core(a) + X * width + radial(a) * depth + Z * 0.17 * max(0, 1 - a / 0.91) ** 2
    )


def chamber(i):
    return -0.008 + tau * i / 13


port = 4
mid = (chamber(port) + chamber(port + 1)) / 2
lamps = {}
paths = {}
for s in sides:
    k = f".{s}"
    lamp = spiral(mid, s * pi * 0.5) - X * 0.119 * s
    lamps[s] = lamp
    joint("Light" + k, lamp, lamp + Z * 0.107, "Shell")
    joint(
        "Eye" + k,
        head + P(s * 0.189, 0.227, 0.024),
        head + P(s * 0.218, 0.207, 0.022),
        "Head",
    )
    joint("Fin" + k, hood + X * 0.148 * s, hood + X * 0.316 * s + F * 0.212, "Head")
    for i in range(6):
        # Forefoot, trailing foot, lash, rear coil, side coil, feeler.
        start = head + P(
            s * [0.112, 0.151, 0.038, 0.201, 0.168, 0.061][i],
            [0.063, -0.134, 0.083, -0.061, 0.138, 0.199][i],
            [-0.111, -0.088, -0.14, -0.038, -0.036, -0.049][i],
        )
        data = [
            [
                (0.456, 0.841, 0.789),
                (0.293, 0.845, 0.41),
                (0.138, 0.638, 0.061),
                (0.283, 0.401, 0.061),
            ],
            [
                (0.503, 0.177, 0.754),
                (0.189, -0.418, 0.274),
                (0.36, -0.789, 0.061),
                (0.179, -0.871, 0.061),
            ],
            [
                (0.115, 0.811, 0.734),
                (0.156, 0.613, 0.422),
                (0.307, 0.365, 0.529),
                (0.462, 0.424, 0.673),
            ],
            [
                (0.461, 0.252, 0.864),
                (0.519, -0.261, 0.693),
                (0.623, -0.37, 0.414),
                (0.59, -0.057, 0.277),
            ],
            [
                (0.314, 0.988, 0.891),
                (0.51, 1.131, 0.603),
                (0.526, 1.091, 0.337),
                (0.452, 0.964, 0.286),
            ],
            [
                (0.153, 1.029, 1.056),
                (0.524, 0.781, 1.179),
                (0.614, 0.519, 1.481),
                (0.616, 0.431, 1.601),
            ],
        ][i]
        pts = [start] + [
            P(x * s, d + (s * 0.034 if i > 1 else 0), z + (s * 0.048 if i > 1 else 0))
            for x, d, z in data
        ]
        name = f"Arm.{i}" + k
        paths[name] = pts, i, s
        for j in range(4):
            joint(
                name + f".{j}",
                pts[j],
                pts[j + 1],
                "Head" if j == 0 else name + f".{j-1}",
            )
h.sculpt()
shell = group("Shell")
face = group("Head")
skin = layer("Rose mantle", 0.422, 0.035)
plate = layer("Glazed hood", 0.31, 0.296)
mother = layer("Inner nacre", 0.433, 0.208)
scale.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.226
ridge = ink("Patina", (0.091, 0.048, 0.026), 0.432, 0.369)
opal = ink("Opal", (0.837, 0.631, 0.378), 0.191, 0.24, 0.071)
rose = ink("Rose wash", (0.413, 0.231, 0.169), 0.478)
seal = ink("Rim enamel", (0.572, 0.349, 0.172), 0.349, 0.453)
dark = ink("Dark well", (0.019, 0.009, 0.006), 0.444)
wick = ink("Living flame", (0.99, 0.563, 0.141), 0.297, 0.29, 3.52)
glow = ink("Inner light", (0.898, 0.349, 0.054), 0.382, 0.163, 1.37, 0.443)
window = ink("Crystal", (0.517, 0.327, 0.177), 0.24, 0.077, 0.28, 0.261)
lining = ink("Seal wax", (0.276, 0.088, 0.034), 0.29, 0.322)
shadow = ink("Fold shade", (0.171, 0.072, 0.053), 0.486)


def tile(i, t, v):
    a = chamber(i + t)
    g = sin(pi * t)
    r = radius(a)
    p = spiral(a, v) + (0.016 * g + 0.005 * cos(t * 17 + v * 3)) * sqrt(r) * (
        radial(a) * cos(v) + X * sin(v)
    )
    j = i % 5
    u, y = [(483, 132), (531, 313), (681, 413), (719, 273), (367, 233)][j]
    return (
        p,
        shell,
        uv(
            u + 57 * t + 8 * sin(v * 3 + i),
            y - 49 * cos(v) - 22 * t + 13 * sin(v * 2 - t * 7),
        ),
    )


for i in range(35):
    a = chamber(i)
    r = radius(a)
    k = 11 if i < 14 else 6
    b = 34 if i < 18 else 18
    if i == port:
        for j in range(2):
            grid(
                12,
                17,
                lambda t, v: tile(i, t, pi * j + (v - 0.5) * 1.779),
                scale,
                False,
            )
    else:
        grid(k, b, lambda t, v: tile(i, t, v * tau), scale, False)
    tube(lambda t: spiral(a, t * tau), 0.017 * sqrt(r), shell, ridge, b, 6)
    for j in sides:
        tube(
            lambda t: spiral(a + j * 0.019, t * tau),
            0.008 * sqrt(r),
            shell,
            brass,
            b,
            5,
        )
    if i < 14:
        for j in range(5):
            v = 0.274 * (j - 2)
            q = spiral(a, v)
            bead(q, 0.019 * sqrt(r), shell, brass, 8)
            bead(q + radial(a) * 0.016 * sqrt(r), 0.012 * sqrt(r), shell, opal, 8)
    if i < 24:
        for s in sides:
            v = s * pi * 0.5
            if i != port:
                if i < 14:
                    for y in (0, 0.421, -0.421):
                        p = tile(i, 0.49, v + y)[0]
                        bead(p, 0.022 * sqrt(r), shell, brass)
                        bead(p + X * s * 0.01, 0.018 * sqrt(r), shell, opal)
                    tube(lambda t: tile(i, t, v)[0], 0.005, shell, brass, 17, 5)
                for sign in sides:
                    tube(
                        lambda t: tile(i, t, v + sign * 0.669 * sin(t * pi))[0],
                        0.004 * sqrt(r),
                        shell,
                        bronze,
                        14,
                        5,
                    )
            q = tile(i, 0, v)[0]
            d = radial(a)
            e = X.cross(d)
            bead(q, 0.045 * sqrt(r), shell, bronze)
            ring(
                q + X * 0.019 * s * sqrt(r),
                d * 0.032 * sqrt(r),
                e * 0.032 * sqrt(r),
                0.005 * sqrt(r),
                shell,
                brass,
                16,
                5,
            )
            bead(
                q + X * 0.043 * s * sqrt(r),
                0.021 * sqrt(r),
                shell,
                opal if i % 3 else lining,
            )
            for j in range(5):
                v0 = v + 0.29 * (j - 2)
                bead(spiral(a, v0), 0.011 * sqrt(r), shell, brass, 7)
oval(origin, X * 0.146, Y * 0.093, Z * 0.093, mother, shell, 16, 11, uv(611, 392))
for s, q in lamps.items():
    # Recessed light, copper lamp base and lens.
    lw = group(f"Light.{s}")
    d = radial(mid)
    e = X.cross(d)
    oval(q - X * s * 0.063, X * 0.031, d * 0.187, e * 0.136, ridge, shell, 17)
    oval(q, X * 0.041, d * 0.166, e * 0.121, glow, lw, 17, 11)
    center = q + X * s * 0.063 - Z * 0.079
    oval(center, X * 0.074, Y * 0.062, Z * 0.023, bronze, shell)
    ring(center + Z * 0.009, X * 0.072, Y * 0.066, 0.009, shell, brass)
    tube(
        lambda t: center + Z * (0.011 + 0.157 * t) + Y * 0.013 * sin(t * 7),
        lambda t: 0.029 * sin(pi * t) ** 0.772 * (1.27 - t),
        lw,
        wick,
        15,
        9,
    )

    def frame(v):
        a = mid + 0.23 * cos(v * tau)
        return spiral(a, s * (pi * 0.5 + 0.734 * sin(v * tau)))

    ring(q + X * s * 0.119, d * 0.179, e * 0.134, 0.012, shell, bronze, 34)
    tube(frame, 0.012, shell, brass, 47, 6)
    for j in range(17):
        bead(frame(j / 17), 0.01, shell, opal, 7)
    for j in sides:
        tube(
            lambda t: tile(port, t, s * pi * 0.5 + j * 0.681)[0],
            0.011,
            shell,
            brass,
            16,
            6,
        )
    oval(q + X * s * 0.108, X * 0.036, d * 0.179, e * 0.132, window, shell, 21, 13)
# Bell of the mantle and scalloped iridescent hood.
oval(head, X * 0.307, Y * 0.288, Z * 0.237, skin, face, 23, 17, uv(317, 414))
tube(lambda t: spiral(0, t * tau), 0.019, shell, brass, 36)


def hoodpoint(t, v):
    a = (v - 0.5) * pi * 0.876
    b = cos(v * tau * 12)
    d = 0.481 * t - 0.093
    r = 0.458 - 0.111 * t + 0.027 * cos(t * 11 + a * 3)
    p = hood + P(
        r * sin(a), d + 0.026 * t * b, 0.288 * cos(a) - 0.179 * t + 0.012 * b * t
    )
    return p, group("Hood"), uv(231 + 124 * sin(a), 241 + 64 * t + 13 * b)


grid(26, 62, hoodpoint, plate, True)
tube(lambda v: hoodpoint(1, v)[0], 0.011, group("Hood"), brass, 84, 6)
for j in range(18):
    tube(lambda t: hoodpoint(t, j / 17)[0], 0.005, group("Hood"), seal, 19, 4)
for s in sides:
    k = f".{s}"
    fw = group("Fin" + k)

    def ruff(t, v):
        a = (v - 0.5) * 2.196
        g = cos(v * tau * 6)
        p = hood + P(
            s * (0.166 + 0.321 * t + 0.058 * sin(a) + 0.034 * g * t),
            0.042 + 0.117 * cos(a) + 0.219 * sin(a) + 0.026 * sin(v * 13) * t,
            0.129 * cos(a) - 0.184 * t * t + 0.054 * g * t + 0.046 * sin(t * 7 + v * 4),
        )
        return p, fw, uv(201 - 75 * t, 361 + 73 * sin(a))

    grid(26, 56, ruff, plate, s < 0)
    tube(lambda t: ruff(1, t)[0], 0.009, fw, seal, 53, 5)
    for j in range(7):
        tube(lambda t: ruff(t, j / 6)[0], 0.003, fw, seal, 18, 4)
    q = head + P(s * 0.189, 0.227, 0.024)
    n = (X * s * 0.751 + F * 0.661).normalized()
    x = Z.cross(n)
    ew = group("Eye" + k)
    oval(q, x * 0.108, n * 0.075, Z * 0.087, skin, face, 22, 11, uv(302, 374))
    oval(q + n * 0.053, x * 0.077, n * 0.031, Z * 0.055, dark, face, 20)
    oval(q + n * 0.068, x * 0.052, n * 0.039, Z * 0.044, eye, ew, 21)
    oval(q + n * 0.102, x * 0.034, n * 0.009, Z * 0.015, pupil, ew, 14)
    bead(q + n * 0.112 - x * 0.016 + Z * 0.011, 0.009, ew, sun)
    for j in sides:
        pts = [
            q - x * 0.071 + n * 0.057,
            q - x * 0.027 + Z * 0.046 * j + n * 0.078,
            q + x * 0.029 + n * 0.078 + Z * 0.041 * j,
            q + x * 0.083 + n * 0.039,
        ]
        tube(
            lambda t: path(pts, t),
            0.017,
            face,
            skin,
            11,
            7,
            lambda t, v: uv(287 + 29 * t, 372 + 11 * cos(v * tau)),
        )
        for i in range(3):
            arc(
                [p + Z * j * 0.017 * i - n * 0.01 * i for p in pts],
                0.004,
                face,
                rose,
                13,
                5,
            )
    for i in range(4):
        p = head + P(s * (0.085 + 0.017 * i), 0.242 - 0.007 * i, 0.011 - 0.032 * i)
        arc(
            [
                p + Z * 0.064,
                p + F * 0.042,
                p + Z * (-0.129 + 0.009 * i) + X * s * 0.049,
            ],
            0.009,
            face,
            rose,
        )
    for i in range(17):
        p = q - Z * rf(0.043, 0.129) + x * rf(-0.059, 0.114) + n * rf(0.017, 0.054)
        bead(p, rf(0.006, 0.018), face, rose if i % 4 else opal)
for j in sides:
    p = head + F * 0.211 - Z * 0.123
    pts = [
        p + X * j * 0.076,
        p + F * 0.066 + X * j * 0.048 - Z * 0.042,
        p + F * 0.084 + X * j * 0.008 - Z * 0.097,
    ]
    arc(pts, lambda t: 0.051 * (1 - t), group("Jaw"), ridge, 9, 7)
# Anchor arms carry a soft, flat pad. Terminal sections hold the floor
# while the previous three links roll over the planted contact.
for label, (pts, i, s) in paths.items():
    widths = [
        [0.096, 0.077, 0.069, 0.048, 0.009],
        [0.091, 0.086, 0.069, 0.058, 0.007],
        [0.084, 0.063, 0.044, 0.031, 0.006],
        [0.076, 0.065, 0.044, 0.024, 0.003],
        [0.05, 0.041, 0.026, 0.019, 0.003],
        [0.032, 0.021, 0.013, 0.008, 0.001],
    ][i]

    def width(t):
        return h.smooth(widths, 4 * t)

    def bind(t):
        j = min(3, int(4 * t))
        if j == 0 and t < 0.059:
            return mix("Head", label + ".0", ease(t / 0.059))
        nearest = min(3, max(1, round(t * 4)))
        return mix(
            label + f".{nearest-1}",
            label + f".{nearest}",
            ease((4 * t - nearest + 0.269) / 0.538),
        )

    def rail(t):
        p = path(pts, t)
        if i < 2:
            p.z = max(0.061, p.z)
        return p

    tube(
        rail,
        width,
        bind,
        skin,
        43,
        11,
        lambda t, v: uv(306 + 15 * sin(v * tau), 468 + 109 * t),
    )
    for j in range(15 if i < 5 else 10):
        t = 0.072 + j * (0.612 if i < 2 else 0.896) / (14 if i < 5 else 9)
        d = (rail(t + 0.01) - rail(t - 0.01)).normalized()
        n = X * s * 0.723 + F * 0.516 + Z * 0.214 * sin(t * 13)
        n = (n - d * d.dot(n)).normalized()
        x = d.cross(n)
        p = rail(t) + n * width(t) * 0.968
        w = bind(t)
        r = width(t) * 0.377
        if p.z - r < 0.082:
            continue
        ring(p, x * r, d * r * 0.918, r * 0.268, w, opal, 9, 4)
        oval(p - n * r * 0.042, x * r * 0.8, d * r * 0.79, n * r * 0.241, seal, w, 7, 4)
        if j % 3 == 1:
            bead(p + n * r * 0.087, r * 0.526, w, opal, 7)
    if i < 2:
        p = pts[3]
        w = group(label + ".3")
        oval(
            p - Z * 0.016,
            X * 0.063,
            Y * 0.099,
            Z * 0.0445,
            plate,
            w,
            16,
            10,
            uv(304, 802),
        )
        ring(p - Z * 0.041, X * 0.044, Y * 0.076, 0.006, w, seal)
    if i in (3, 5):
        p = pts[-1]
        bead(p, 0.008, group(label + ".3"), opal)
h.finish("The keeper of the last candle")
counts = (102, 44, 88, 24, 96, 80)


def pose(name, t, p, key, beat):
    def at(*f):
        return beat("Attack", *(v / 88 for v in f))

    air = sin(p) * (name == "Idle")
    survey = beat("Idle", 0.169, 0.379, 0.451, 0.681)
    walk = name == "Move"
    sway = sin(p) * walk
    bob = cos(p * 2) * walk
    pulse = sum(at(i - 6, i, i, i + 6) for i in (9, 19, 29))
    withdraw = at(0, 24, 29, 41)
    lunge = at(29, 43, 46, 73)
    lash = at(30, 44, 44, 68)
    drag = at(47, 57, 59, 75)
    flinch = beat("Hit", 0, 0.172, 0.233, 0.523)
    cringe = beat("Hit", 0.173, 0.441, 0.553, 1)
    flare = beat("Victory", 0.034, 0.316, 0.591, 0.836)
    bow = beat("Victory", 0.424, 0.672, 0.797, 0.986)
    crouch = beat("Yield", 0.041, 0.369)
    sag = beat("Yield", 0.206, 0.762)
    out = beat("Yield", 0.622, 0.958)
    shift = P(
        0.029 * air
        + 0.047 * sway
        + 0.044 * withdraw
        - 0.043 * flinch
        + 0.061 * cringe
        - 0.054 * bow
        - 0.18 * sag,
        0.037 * survey
        - 0.119 * withdraw
        + 0.266 * lunge
        - 0.147 * flinch
        - 0.091 * cringe
        - 0.071 * flare
        + 0.069 * bow
        - 0.059 * crouch,
        0.031 * air
        - 0.045 * walk
        + 0.037 * bob
        + 0.044 * withdraw
        + 0.012 * pulse
        - 0.108 * lunge
        - 0.101 * flinch
        - 0.128 * cringe
        + 0.064 * flare
        - 0.151 * bow
        - 0.164 * crouch
        - 0.119 * sag,
    )
    turn = (
        Q(
            Z,
            0.039 * air
            + 0.047 * sway
            - 0.092 * withdraw
            + 0.182 * flinch
            - 0.087 * cringe
            + 0.175 * flare
            - 0.079 * bow
            + 0.211 * sag,
        )
        @ Q(
            Y,
            0.057 * sway
            + 0.056 * withdraw
            - 0.079 * flinch
            + 0.072 * flare
            - 0.193 * sag,
        )
        @ Q(
            X,
            0.023 * air
            + 0.043 * bob
            - 0.054 * withdraw
            + 0.096 * lunge
            - 0.113 * flinch
            + 0.088 * cringe
            - 0.071 * flare
            + 0.075 * bow
            + 0.102 * crouch,
        )
    )
    key("Root", turn, shift)
    key(
        "Shell",
        Q(
            X,
            0.037 * air
            - 0.088 * bob
            + 0.103 * withdraw
            + 0.033 * pulse
            - 0.114 * lunge
            + 0.151 * drag
            + 0.182 * flinch
            - 0.163 * cringe
            - 0.177 * flare
            + 0.169 * bow
            - 0.286 * sag,
        )
        @ Q(
            Y,
            0.044 * air
            + 0.041 * sway
            - 0.077 * withdraw
            + 0.081 * drag
            + 0.202 * flinch
            + 0.142 * flare
            - 0.337 * out,
        ),
    )
    chin = Q(
        Z,
        0.147 * survey
        - 0.069 * sway
        + 0.079 * withdraw
        + 0.114 * flinch
        - 0.133 * flare
        - 0.098 * sag,
    ) @ Q(
        X,
        0.041 * air
        + 0.094 * survey
        + 0.074 * bob
        + 0.194 * withdraw
        - 0.068 * lunge
        + 0.068 * drag
        - 0.137 * flinch
        + 0.177 * cringe
        - 0.138 * flare
        + 0.191 * bow
        + 0.23 * out,
    )
    key("Head", chin)
    key(
        "Jaw",
        Q(
            X,
            0.154 * survey
            + 0.097 * bob
            + 0.18 * pulse
            + 0.318 * lash
            + 0.212 * flinch
            + 0.273 * flare
            + 0.16 * sag,
        ),
    )
    key(
        "Hood",
        Q(
            X,
            0.033 * air
            + 0.061 * sway
            + 0.123 * withdraw
            - 0.113 * lash
            + 0.177 * cringe
            - 0.113 * flare
            + 0.138 * bow
            + 0.274 * out,
        ),
    )
    for s in sides:
        k = f".{s}"
        key(
            "Eye" + k,
            Q(
                Z,
                0.214 * survey
                + 0.072 * sway
                + s
                * (
                    0.148 * withdraw
                    - 0.167 * lash
                    + 0.134 * flinch
                    + 0.179 * flare
                    + 0.474 * out
                ),
            ),
        )
        key(
            "Fin" + k,
            Q(
                Y,
                s
                * (
                    0.113 * air
                    + 0.207 * bob
                    + 0.263 * withdraw
                    - 0.561 * lash
                    + 0.153 * drag
                    + 0.291 * cringe
                    - 0.462 * flare
                    + 0.406 * bow
                    + 0.53 * out
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.134 * survey
                    + 0.216 * walk
                    + 0.314 * withdraw
                    - 0.221 * lash
                    + 0.197 * flinch
                    + 0.142 * bow
                ),
            ),
        )
        key(
            "Light" + k,
            Q(
                X,
                0.11 * air
                + 0.073 * sway
                + 0.089 * withdraw
                - 0.114 * flinch
                + 0.184 * flare,
            ),
            Z * (0.005 * air + 0.019 * pulse + 0.013 * flare - 0.021 * cringe),
        )
        light = rig.pose.bones["Light" + k]
        strength = (
            0.88
            + 0.081 * air
            + 0.041 * bob
            + 0.559 * pulse
            + 0.319 * flare
            - 0.24 * cringe
            - 0.816 * out
        )
        light.scale = (strength,) * 3
        light.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )
    cran = turn @ chin
    for label, (pts, i, s) in paths.items():
        phase = 0.791 * i + 0.816 * s
        free = sin(p + phase) * (name in ("Idle", "Move"))
        bend = cos(p + phase) * (name in ("Idle", "Move"))
        if i < 2:
            j = (i + (s > 0)) % 2
            u = (t + 0.5 * j) % 1
            m = min(1, u / 0.444)
            stride = 0.156 * (
                (2 * ease(m) - 1) if u < 0.444 else (1 - 2 * (u - 0.444) / 0.556)
            )
            high = 0.114 * sin(pi * m) * walk
            dest = pts[3] + P(s * 0.117 * sag, stride * walk, high)
            base = origin + shift + turn @ (head - origin) + cran @ (pts[0] - head)
            # Solve hip through elbow, then fit the two terminal links to
            # the foot with the original dorsal bend preserved.
            q, _, extra = solve(
                pts[0], pts[1], pts[3], base, dest, X * s * 0.592 + F * (1 - 2 * i)
            )
            joint1 = base + extra + q @ (pts[1] - pts[0])
            a, b, move = solve(
                pts[1], pts[2], pts[3], joint1, dest, X * s * 0.429 + F * (1 - 2 * i)
            )
            key(label + ".0", cran.inverted() @ q, cran.inverted() @ extra)
            key(label + ".1", q.inverted() @ a, q.inverted() @ move)
            key(label + ".2", a.inverted() @ b)
            key(label + ".3", b.inverted())
        else:
            prev = natural = cran
            base = origin + shift + turn @ (head - origin) + cran @ (pts[0] - head)
            for j in range(4):
                wave = sin(p + phase - 0.71 * j) * (name in ("Idle", "Move"))
                curl = (
                    0.113 * wave
                    + 0.038 * free
                    + 0.13 * sway
                    + 0.101 * survey
                    + 0.223 * withdraw
                    - 0.179 * lunge
                    + 0.153 * drag
                    - 0.237 * flinch
                    + 0.191 * cringe
                    - 0.244 * flare
                    + 0.212 * bow
                    + 0.137 * crouch
                )
                q = Q(X, curl * (1 - 0.182 * j)) @ Q(
                    Y,
                    s
                    * (
                        0.093 * bend
                        + 0.115 * withdraw
                        + 0.108 * drag
                        + 0.191 * flinch
                        - 0.171 * flare
                        + 0.264 * sag
                    )
                    * (1 - 0.14 * j),
                )
                # Blend the natural curl independently at each joint to avoid
                # passing a partial rotation into the entire distal chain.
                natural = natural @ q
                aim = natural
                vec = pts[j + 1] - pts[j]
                if i == 2:
                    point = P(
                        s * [0.319, 0.083, -0.253, -0.223][j],
                        1,
                        [-0.416, -0.277, -0.095, 0.066][j],
                    ).normalized()
                    aim = aim.slerp(vec.rotation_difference(point), lash)
                # Bend around the road instead of extending below it. Keep
                # the length of the link while clamping its depression angle.
                direction = aim @ vec
                minimum = [0.234, 0.156, 0.113, 0.09][j] - base.z
                if direction.z < minimum:
                    flat = direction - Z * direction.z
                    tangent = flat.normalized() if flat.length > 0.0001 else X * s
                    corrected = (
                        tangent * sqrt(max(0, direction.length_squared - minimum**2))
                        + Z * minimum
                    )
                    aim = direction.rotation_difference(corrected) @ aim
                base += aim @ vec
                key(label + f".{j}", prev.inverted() @ aim)
                prev = aim


bake(rig, counts, pose)
