"""Stonejaw Vixen · Memory Feint, original painting to rigged game GLB.

blender -b -t 1 --python-exit-code 1 -P stonejaw.py -- /tmp/stonejaw_vixen/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    joint,
    profile,
    path,
    ease,
    mix,
    solve,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(502)
rf = rng.uniform
art = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/cairn-beasts/stonejaw-vixen-v1.png"
)
coat = h.front = paint("Cairn pelt", art)
coat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.836
slate = coat.copy()
slate.name = "Chipped grave slate"
slate.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.535


def finish(name, col, rough=0.6, metal=0):
    m = material(name, col)
    m.roughness = rough
    m.metallic = metal
    return m


gorge = finish("Coal socket", (0.004, 0.003, 0.005))
graphite = finish("Fracture", (0.017, 0.015, 0.019))
lead = finish("Cold schist", (0.092, 0.088, 0.081))
limestone = finish("Stone dust", (0.383, 0.371, 0.324))
lichen = finish("Lichen", (0.141, 0.146, 0.085))
moss = finish("Leaf tips", (0.271, 0.273, 0.185))
gingiva = finish("Slate gum", (0.045, 0.017, 0.014), 0.414)
tooth = finish("Flint tooth", (0.489, 0.436, 0.355), 0.338)
nose = finish("Damp nose", (0.016, 0.012, 0.01), 0.221)
iris = finish("Basalt iris", (0.108, 0.093, 0.063), 0.143, 0.39)
quartz = finish("Inlaid quartz", (0.651, 0.537, 0.337), 0.17, 0.39)


def P(x, d, z):
    return X * x + F * d + Z * z


def uv(x, y):
    return x / 507, 1 - y / 760


def sample(x, y, w=18, l=22):
    return lambda u, v: uv(x + w * (v - 0.5), y + l * (u - 0.5))


def arc(seq, r, w, m, n=12, k=6, tex=None):
    tube(lambda t: path(seq, t), r, w, m, n, k, tex)


def pebble(c, r, w, m):
    oval(c, r * X, r * Y, r * Z, m, w, 8, 5)


def tuft(p, d, r, w, x=224, y=294):
    # A swept lock with a broad root, off-centre ridge and tapering tip.
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    tilt = rf(-1, 1)

    def fur(t, v):
        rad = r * (1.025 - t**1.27) * min(1, 0.02 + 4 * t)
        bend = sin(pi * t) * r * (a * tilt + 0.47 * b)
        return (
            p
            + (t - 0.176) * d
            + bend
            + rad * (a * cos(tau * v) + 0.57 * b * sin(tau * v)),
            w,
            uv(x + 11 * v, y + 15 * t),
        )

    grid(4, 5, fur, coat)


def shard(p, q, a, w, m=slate, patch=(79, 333)):
    # Five facets retain a sharp rim under grazing light.
    n = (q - p).cross(a).normalized()

    def point(u, v):
        f = cos(tau * v)
        d = sin(tau * v)
        r = (0.773 + 0.447 * sin(u * pi)) * (1 - u**1.47)
        pos = (
            p.lerp(q, u)
            + r * (a * f + n * d * a.length * 0.356)
            + 0.003 * n * sin(u * pi)
        )
        return pos, w, uv(patch[0] + 12 * f, patch[1] + 25 * u)

    base = len(h.faces)
    grid(4, 5, point, m)
    h.flat.update(range(base, len(h.faces)))


def bloom(p, w):
    for j in range(13):
        theta = rf(0, tau)
        direction = Y * sin(theta) + Z * cos(theta)
        off = p + direction * rf(0.004, 0.038)
        tip = off + direction * rf(0.012, 0.031) + X * rf(-0.018, 0.018)
        shard(
            off,
            tip,
            direction.cross(X) * rf(0.004, 0.012),
            w,
            rng.choice([moss, lichen]),
        )
        pebble(off, 0.005, w, lichen)


rig = h.rig = bpy.data.objects.new(
    "Stonejaw Vixen", bpy.data.armatures.new("Borrowed voices")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = bones.new("Root")
root.head = P(0, 0, 1.01)
root.tail = P(0, 0.176, 1.018)
neck = P(0, 0.369, 1.108)
head = P(0, 0.875, 1.001)
jaw = head + P(0, 0.067, -0.083)
tip = head + P(0, 0.479, -0.206)
joint("Neck", neck, head, "Root")
joint("Head", head, tip, "Neck")
joint("Jaw", jaw, tip - Z * 0.045, "Head")
legs = {}
for s in sides:
    ear = head + P(s * 0.136, -0.036, 0.096)
    joint(f"Ear.{s}", ear, ear + P(0.116 * s, -0.229, 0.179), "Head")
    for front in [True, False]:
        name = ("Fore" if front else "Hind") + f".{s}"
        if front:
            a = P(0.173 * s, 0.449, 1.012)
            b = P(0.211 * s, 0.275, 0.631)
            c = P(0.241 * s, 0.664 - 0.224 * s, 0.168)
            foot = P(0.247 * s, 0.728 - 0.226 * s, 0.079)
        else:
            a = P(0.164 * s, -0.478, 1.032)
            b = P(0.219 * s, -0.309, 0.715)
            c = P(0.237 * s, -0.743 - 0.048 * s, 0.346)
            foot = P(0.248 * s, -0.638 - 0.047 * s, 0.079)
        joint(name, a, b, "Root")
        joint(name + ".Lower", b, c, name)
        joint(name + ".Hock", c, foot, name + ".Lower")
        joint(name + ".Paw", foot, foot + 0.109 * F, name + ".Hock")
        legs[name] = (front, s, a, b, c, foot)
plume = [
    P(0.021, -0.592, 1.094),
    P(0.058, -0.806, 1.002),
    P(0.108, -0.968, 0.776),
    P(0.207, -1.09, 0.53),
    P(0.314, -1.285, 0.361),
    P(0.402, -1.502, 0.312),
    P(0.461, -1.716, 0.356),
    P(0.452, -1.83, 0.427),
]
for j in range(7):
    joint(f"Brush.{j}", plume[j], plume[j + 1], "Root" if j == 0 else f"Brush.{j-1}")
for j in range(14):
    p = P(0, 0.866, 0.024)
    joint(f"Echo.{j}", p, p + 0.018 * Z, "Root")
h.sculpt()
base = group("Root")
skull = group("Head")
chin = group("Jaw")


# The flank narrows above the loins. A second bulge carries the scapula
# toward the neck, with the mane breaking up the line of the back.
def core(t, v):
    d, z, w, r = profile(
        [
            (-0.729, 1.011, 0.026, 0.045),
            (-0.62, 1.024, 0.168, 0.187),
            (-0.489, 1.036, 0.207, 0.221),
            (-0.302, 1.061, 0.175, 0.166),
            (-0.091, 1.029, 0.194, 0.231),
            (0.147, 1.003, 0.244, 0.283),
            (0.335, 1.008, 0.268, 0.302),
            (0.471, 1.013, 0.256, 0.307),
            (0.629, 1.055, 0.214, 0.248),
            (0.798, 1.056, 0.171, 0.173),
            (0.916, 1.031, 0.137, 0.118),
            (0.992, 1.016, 0.024, 0.035),
        ],
        t,
    )
    a = tau * v
    p = P((w + 0.005 * sin(16 * a + 28 * t)) * sin(a), d, z + r * cos(a))
    q = (
        mix("Neck", "Head", ease((t - 0.812) / 0.176))
        if t > 0.81
        else mix("Root", "Neck", ease((t - 0.613) / 0.197))
    )
    return p, q, uv(225 + 39 * sin(7 * t), 286 + 26 * (1 - cos(a)))


grid(81, 58, core, coat, True)
for j in range(1240):
    t = rf(0.089, 0.951)
    v = rng.choice(sides) * rf(0.002, 0.456)
    a = tau * v
    p, w, _ = core(t, v)
    down = -0.033 - 0.074 * (1 - cos(a))
    direction = P(0.03 * sin(a), -rf(0.064, 0.131), down + 0.068 * cos(a))
    tuft(
        p,
        direction,
        rf(0.006, 0.018),
        w,
        rf(194, 238),
        rf(268, 283) + 21 * (1 - cos(a)),
    )
for j in range(28):
    t = 0.42 + 0.018 * j
    p, w, _ = core(t, 0.016 * sin(2 * j))
    shard(
        p - Z * 0.019,
        p + P(0.021 * cos(j), -0.162, rf(0.026, 0.079)),
        X * rf(0.011, 0.026),
        w,
    )


# The long, sparsely plated brush follows seven bones.
def brush(t, v):
    p = path(plume, t)
    d = (path(plume, t + 0.0002) - path(plume, t - 0.0002)).normalized()
    a = d.cross(X).normalized()
    b = d.cross(a)
    r = h.smooth([0.088, 0.097, 0.102, 0.126, 0.122, 0.101, 0.054, 0.003], 7 * t)
    i = min(5, int(7 * t))
    w = mix(f"Brush.{i}", f"Brush.{i+1}", ease((7 * t - i - 0.58) / 0.42))
    return (
        p + r * (a * cos(tau * v) + b * sin(tau * v)),
        w,
        uv(227 + 18 * sin(7 * t), 305 + 13 * cos(tau * v)),
    )


grid(54, 27, brush, coat)
for j in range(450):
    t = rf(0.074, 0.945)
    p, w, _ = brush(t, rf(0, 1))
    d = (path(plume, t + 0.01) - path(plume, t - 0.01)).normalized()
    tuft(
        p,
        d * rf(0.082, 0.148) + (p - path(plume, t)) * 0.34,
        rf(0.011, 0.026),
        w,
        rf(207, 237),
        rf(281, 306),
    )
for j in range(24):
    t = 0.057 + j * 0.037
    p, w, _ = brush(t, 0)
    if p.z < path(plume, t).z:
        p, w, _ = brush(t, 0.5)
    shard(
        p,
        p + P(0.017, -0.102, 0.013 + 0.024 * t),
        X * (0.021 - 0.013 * t),
        w,
        slate,
        (65, 338),
    )
# Hard plates follow a tapered upper muzzle, with an exposed shadow seam
# at every fracture. The paired brow plates almost occlude the dark eyes.
along = (tip - head).normalized()
up = along.cross(X)


def muzzle(t, a, raise_=0):
    length, breadth, depth, z = profile(
        [
            (-0.141, 0.049, 0.081, -0.002),
            (-0.088, 0.169, 0.167, 0.011),
            (0.012, 0.198, 0.195, 0.01),
            (0.12, 0.174, 0.174, 0.015),
            (0.212, 0.146, 0.131, 0.018),
            (0.285, 0.107, 0.104, 0.011),
            (0.383, 0.09, 0.078, 0.006),
            (0.469, 0.074, 0.069, 0.004),
            (0.523, 0.027, 0.04, -0.011),
        ],
        t,
    )
    return (
        head
        + length * along
        + X * (breadth + raise_) * sin(a)
        + up * (z + (depth + raise_) * cos(a))
    )


grid(48, 44, lambda t, v: (muzzle(t, v * tau), skull, (v, t)), graphite, True)


def plate_point(t, a, extra=0):
    crown = 0.009 + 0.003 * cos(a * 5 + t * 16) + 0.002 * sin(17 * t + 2 * a)
    return muzzle(t, a, crown + extra)


# Interlocking offsets keep the rows off a regular grid.
angle = [-2.28, -1.51, -0.826, 0, 0.826, 1.51, 2.28]
stations = [0.098, 0.285, 0.457, 0.614, 0.769, 0.907, 0.996]
corners = {}
for j, t in enumerate(stations):
    for k, a in enumerate(angle):
        corners[j, k] = (
            t + (0.046 * cos(k * 2.66 + 2 * j) if 0 < j < 6 else 0),
            a + 0.202 * sin(3.17 * k + 2.32 * j),
        )
for j in range(6):
    for k in range(6):

        def tile(u, v):
            def seam(col):
                x, a = corners[j, col]
                y, b = corners[j + 1, col]
                return x + (y - x) * u, a + (b - a) * u + 0.043 * sin(pi * u) * cos(
                    col * 4 + j
                )

            u = 0.018 + 0.964 * u
            v = 0.019 + 0.962 * v
            x, a = seam(k)
            y, b = seam(k + 1)
            t = x + (y - x) * v
            r = a + (b - a) * v
            bevel = (sin(u * pi) * sin(v * pi)) ** 0.34
            p = plate_point(t, r, -0.005 + 0.009 * bevel)
            return p, skull, uv(69 + 15 * sin(r) + 7 * cos(4 * k), 328 + 47 * t)

        start = len(h.faces)
        grid(7, 7, tile, slate, True)
        h.flat.update(range(start, len(h.faces)))
        if j < 5:
            tube(lambda t: tile(0.92, t)[0], 0.00071, skull, lead, 9, 4)
# A blunt slate nose with paired recessed nostril bowls.
p = tip - 0.004 * up
oval(p, 0.063 * X, 0.028 * along, 0.039 * up, nose, skull, 23, 14)
for s in sides:
    side = X * s
    oval(
        p + side * 0.03 + 0.019 * along + 0.002 * up,
        0.017 * side,
        0.009 * along,
        0.011 * up,
        gorge,
        skull,
        14,
        9,
    )
    arc(
        [
            p + side * 0.047 + 0.017 * along,
            p + side * 0.041 + 0.019 * up + 0.021 * along,
            p + side * 0.012 + 0.021 * along + 0.014 * up,
        ],
        0.0026,
        skull,
        lead,
        11,
    )
    # Narrow, hooded mineral eye. Only a grain of mica catches the light.
    p0 = plate_point(0.397, s * 1.385, 0.004)
    oval(p0, 0.021 * side, 0.058 * along, 0.025 * up, gorge, skull, 23, 12)
    oval(
        p0 + 0.015 * side, 0.011 * side, 0.023 * along, 0.013 * up, iris, skull, 20, 11
    )
    oval(p0 + 0.024 * side, 0.003 * side, 0.004 * along, 0.01 * up, gorge, skull)
    pebble(p0 + 0.026 * side + 0.004 * up + 0.006 * along, 0.0033, skull, quartz)
    for direction in sides:
        arc(
            [
                p0 - 0.064 * along + 0.019 * up,
                p0 + 0.016 * side + direction * 0.021 * up,
                p0 + 0.058 * along - 0.012 * up,
            ],
            lambda v: 0.012 * (1.046 - 0.56 * v),
            skull,
            slate,
            15,
            7,
            sample(66, 349),
        )
    for i in range(19):
        a = rf(1.02, 2.37)
        x = plate_point(rf(0.151, 0.344), a * s, 0.007)
        d = P(s * rf(0.021, 0.062), -rf(0.072, 0.164), rf(-0.028, 0.082))
        shard(x, x + d, up * rf(0.013, 0.042), skull, slate, (rf(59, 78), rf(328, 352)))
    # One long hollow pinna and an inner folded rim sweep back over the ruff.
    w = group(f"Ear.{s}")

    def ear(u, v):
        a = 2 * v - 1
        p = head + P(
            s * (0.126 + 0.233 * u),
            -0.019 - 0.37 * u,
            0.089 + 0.357 * u - 0.052 * sin(pi * u),
        )
        r = (0.078 + 0.036 * sin(pi * u)) * (1 - u**1.3)
        tangent = (0.79 * side - 0.53 * Z + 0.29 * Y).normalized()
        outward = (0.29 * side + 0.8 * F + 0.42 * Z).normalized()
        return p + tangent * r * a + outward * (0.046 * a * a - 0.031) * (1 - u)

    grid(
        24, 19, lambda u, v: (ear(u, v), w, uv(130 + 13 * v, 287 + 24 * u)), coat, s < 0
    )
    for e in [0, 1]:
        tube(
            lambda t: ear(t, e),
            lambda t: 0.016 * (1 - t**1.14),
            w,
            slate,
            24,
            8,
            sample(85, 336),
        )
    tube(
        lambda t: ear(t, 0.44) + 0.013 * Y,
        lambda t: 0.041 * (1 - t**1.04),
        w,
        graphite,
        23,
    )
    for j in range(36):
        u = rf(0.012, 0.787)
        p1 = ear(u, rf(0.02, 0.96))
        tuft(p1, P(s * 0.036, -0.083, 0.057), rf(0.005, 0.011), w, 192, 315)
    for j in range(95):
        p1 = muzzle(rf(0.095, 0.33), s * rf(1.031, 2.913))
        tuft(
            p1,
            P(rf(0.021, 0.051) * s, rf(-0.141, -0.081), rf(-0.093, 0.01)),
            rf(0.007, 0.023),
            skull,
            197,
            306,
        )
    bloom(head + side * 0.209 - 0.041 * F + 0.019 * Z, skull)


# Keep a continuous lip line and a recessed tongue behind both rows of teeth.
def mouth(t):
    return profile(
        [
            (0.024, 0.142, -0.122),
            (0.149, 0.154, -0.111),
            (0.248, 0.113, -0.097),
            (0.369, 0.087, -0.086),
            (0.47, 0.061, -0.062),
            (0.508, 0.009, -0.041),
        ],
        t,
    )


def lip(t, s):
    d, r, z = mouth(t)
    return head + along * d + X * s * r + up * z


for s in sides:
    tube(lambda t: lip(t, s), lambda t: 0.015 - 0.009 * t, skull, graphite, 42, 9)
    tube(
        lambda t: lip(t, s) - up * 0.051,
        lambda t: 0.016 - 0.008 * t,
        chin,
        slate,
        37,
        9,
        sample(72, 349),
    )
    for j in range(10):
        t = 0.154 + j * 0.073
        for order in sides:
            basepoint = lip(t + (0.035 if order < 0 else 0), s) + 0.005 * s * X
            basepoint += up * (0.006 if order > 0 else -0.059)
            fang = (
                0.067
                if (order > 0 and j == 5) or (order < 0 and j == 8)
                else rf(0.024, 0.037)
            )
            arc(
                [
                    basepoint,
                    basepoint - up * order * 0.49 * fang,
                    basepoint - up * order * fang - along * 0.012,
                ],
                lambda v: (0.013 + 0.11 * (fang - 0.023)) * (1.009 - v**1.36),
                skull if order > 0 else chin,
                tooth,
                9,
                7,
            )


def mandibular(t, v):
    d, r, z = mouth(t)
    a = tau * v
    return (
        head + along * d + X * r * sin(a) + up * (z - 0.059 + 0.027 * cos(a)),
        chin,
        uv(75 + 13 * sin(a), 336 + 33 * t),
    )


grid(44, 28, mandibular, slate, True)
oval(
    jaw + along * 0.177 - up * 0.054,
    0.083 * X,
    0.165 * along,
    0.028 * up,
    gingiva,
    chin,
)
for s in sides:
    for j in range(7):
        t = 0.162 + j * 0.091
        p = lip(t, s) - up * 0.074
        shard(p, p - 0.054 * along + 0.012 * s * X, 0.021 * up, chin, slate, (67, 347))
oval(
    tip - 0.098 * up - 0.046 * along,
    0.055 * X,
    0.049 * along,
    0.022 * up,
    slate,
    chin,
    17,
    9,
    uv(68, 358),
)
for s in sides:
    for j in range(9):
        a = rf(0.212, 0.73)
        phi = s * rf(0.139, 1.01)
        line = [
            plate_point(a, phi, 0.005),
            plate_point(a + 0.026, phi + s * 0.173, 0.005),
            plate_point(a + 0.037, phi + s * 0.147, 0.005),
            plate_point(a + 0.059, phi + s * 0.267, 0.005),
        ]
        arc(line, 0.0017, skull, graphite, 7, 4)
# Flexion folds at the carpus and hock are skinned through the neighbouring
# joint. The distal skin becomes stone at the knuckles, before the toe split.
for name, (front, s, a, b, c, foot) in legs.items():
    upper = name
    lower = name + ".Lower"
    hock = name + ".Hock"
    paw = group(name + ".Paw")
    trail = [a + Z * 0.106, b, c, foot]
    radii = (
        [0.096, 0.131, 0.111, 0.081, 0.073, 0.054, 0.047, 0.052, 0.063, 0.069]
        if front
        else [0.094, 0.167, 0.129, 0.102, 0.091, 0.072, 0.071, 0.063, 0.052, 0.069]
    )

    def limb(t, v):
        centre = path(trail, t)
        direction = (path(trail, t + 0.0001) - path(trail, t - 0.0001)).normalized()
        tx = direction.cross(X).normalized()
        ty = direction.cross(tx)
        a = tau * v
        radius = h.smooth(radii, t * 9) + 0.003 * sin(11 * a + 4 * t)
        p = centre + (tx * cos(a) + ty * sin(a)) * radius
        w = (
            mix(upper, lower, ease((t - 0.239) * 5.32))
            if t < 0.52
            else mix(lower, hock, ease((t - 0.592) * 6.51))
        )
        tex = (
            uv(192 + 14 * cos(a), 306 + 26 * t)
            if t < 0.605
            else uv(87 + 9 * cos(a), 480 + 38 * t)
        )
        return p, w, tex

    grid(54, 23, limb, coat)
    oval(
        a + 0.012 * Z,
        X * 0.114,
        Y * 0.162,
        Z * 0.211,
        coat,
        group(upper),
        27,
        19,
        uv(213, 301),
    )
    for j in range(129):
        t = rf(0.04, 0.696)
        p, w, _ = limb(t, rf(0.0, 1.0))
        d = (p - path(trail, t)) * 0.27 + P(
            0, rf(-0.046, -0.016), rf(-0.098, -0.037)
        ) * (1.17 - t)
        tuft(p, d, rf(0.005, 0.014), w, 206, 310)
    for j in range(7):
        p = limb(0.338 + j * 0.035, 0.881 if s < 0 else 0.356)[0]
        shard(p, p + 0.063 * Y - 0.044 * Z, 0.014 * X, group(lower))
    bloom(a + s * 0.124 * X + 0.03 * F, group(upper))
    bloom(b + 0.077 * s * X, group(upper))
    oval(
        foot + 0.023 * F - 0.01 * Z,
        0.089 * X,
        0.104 * F,
        0.066 * Z,
        slate,
        paw,
        23,
        14,
        uv(137, 512),
    )
    for j in range(4):
        lateral = j - 1.5
        toe = (
            foot + lateral * 0.052 * X + (0.151 - 0.016 * abs(lateral)) * F - 0.041 * Z
        )
        oval(toe, 0.028 * X, 0.063 * Y, 0.03768 * Z, slate, paw, 15, 10, uv(137, 512))
        line = [
            foot + lateral * 0.022 * X + 0.024 * Z,
            toe - 0.052 * F + 0.036 * Z,
            toe + 0.011 * F + 0.016 * Z,
        ]
        arc(
            line,
            lambda t: 0.021 + 0.014 * sin(pi * t) ** 2,
            paw,
            slate,
            12,
            8,
            sample(137, 511),
        )
        arc(
            [toe + 0.046 * F + 0.009 * Z, toe + 0.072 * F, toe + 0.089 * F - 0.031 * Z],
            lambda t: 0.014 * (1.041 - t),
            paw,
            lead,
            9,
            6,
        )
        for k in [-1, 1]:
            arc(
                [
                    line[0] + k * X * 0.009,
                    line[1] + k * X * 0.019 + 0.023 * Z,
                    line[2] + k * X * 0.015 + 0.007 * Z,
                ],
                0.0021,
                paw,
                lead,
                9,
                5,
            )
    p = c + X * s * 0.044
    arc(
        [p, p + 0.016 * s * X - 0.024 * Z, p + 0.019 * s * X - 0.061 * Z],
        lambda t: 0.016 * (1.02 - t),
        group(hock),
        lead,
        8,
        6,
    )
# The pale crumbs stay low. They begin to move under the true lead paw
# before the false head turn gives way to the bite.
for i in range(14):
    p = P(0, 0.866, 0.024)
    w = group(f"Echo.{i}")
    pebble(p, 0.011 + 0.003 * (i % 4), w, limestone)
    shard(p, p + P(0.01 * cos(i), 0.026, 0.013), X * 0.007, w, limestone)
h.finish("Broken epitaph")
counts = dict(Idle=114, Move=38, Attack=78, Hit=22, Victory=92, Yield=76)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    def weight(n, r):
        bone = rig.pose.bones[n]
        bone.scale = (r, r, r)
        bone.keyframe_insert("scale", frame=f)

    wind = cue(0, 17, 21, 37)
    cant = cue(5, 19, 24, 36)
    reach = cue(22, 40, 41, 69)
    snap = cue(36, 41, 43, 51)
    gap = cue(15, 30, 34, 41)
    flinch = beat("Hit", 0, 0.253, 0.309, 0.682)
    shake = beat("Hit", 0.293, 0.556, 0.628, 1)
    lift = beat("Victory", 0.028, 0.34, 0.561, 0.832)
    cry = beat("Victory", 0.165, 0.339, 0.557, 0.737)
    fall = beat("Yield", 0, 0.763)
    sleep = beat("Yield", 0.483, 0.984)
    step = float(name == "Move")
    look = beat("Idle", 0.217, 0.356, 0.459, 0.746)
    breath = sin(p)
    shift = P(
        0.013 * breath + 0.116 * wind - 0.086 * reach - 0.084 * flinch + 0.123 * fall,
        0.014 * breath
        - 0.144 * wind
        + 0.259 * reach
        - 0.119 * flinch
        + 0.075 * shake
        - 0.064 * fall,
        -0.028
        - 0.014 * breath
        - 0.092 * wind
        - 0.146 * reach
        - 0.043 * step * cos(p * 2)
        - 0.049 * flinch
        - 0.098 * shake
        + 0.026 * lift
        - 0.266 * fall,
    )
    key("Root", Q(), shift)
    key(
        "Neck",
        Q(
            Z,
            0.042 * breath
            + 0.317 * cant
            - 0.146 * reach
            + 0.264 * flinch
            - 0.172 * shake
            + 0.09 * step * sin(p)
            + 0.278 * fall,
        )
        @ Q(
            X,
            0.031 * breath
            - 0.129 * wind
            + 0.145 * reach
            - 0.314 * lift
            + 0.042 * step * cos(2 * p)
            + 0.137 * sleep,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.18 * look
            + 0.331 * cant
            - 0.112 * reach
            - 0.118 * snap
            - 0.198 * flinch
            + 0.213 * shake
            - 0.177 * lift
            + 0.168 * fall,
        )
        @ Q(Y, 0.061 * breath + 0.177 * cant - 0.213 * flinch + 0.283 * fall)
        @ Q(
            X,
            0.036 * sin(2 * p)
            - 0.171 * gap
            + 0.097 * snap
            + 0.057 * step * sin(2 * p)
            - 0.176 * shake
            - 0.413 * cry
            + 0.082 * sleep,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.011
            + 0.008 * breath
            + 0.602 * gap
            - 0.008 * snap
            + 0.268 * flinch
            + 0.442 * cry
            + 0.034 * step
            - 0.003 * sleep,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                X,
                0.092 * sin(2 * p + s)
                + 0.326 * look
                - 0.312 * wind
                - 0.278 * reach
                + 0.191 * step * sin(p)
                - 0.267 * fall
                + 0.336 * cry,
            )
            @ Q(
                Y,
                s
                * (
                    0.112 * breath
                    + 0.142 * cant
                    + 0.391 * flinch
                    + 0.037 * step
                    + 0.265 * sleep
                ),
            ),
        )
    for i in range(7):
        key(
            f"Brush.{i}",
            Q(
                Z,
                0.118 * sin(p - 0.53 * i)
                + 0.045 * step * sin(2 * p - 0.44 * i)
                + 0.127 * wind
                - 0.093 * reach
                + 0.096 * flinch
                + 0.088 * fall,
            )
            @ Q(
                X,
                0.028 * sin(p - 0.33 * i)
                + 0.14 * wind
                + 0.111 * reach
                + 0.109 * lift
                + 0.051 * shake
                + (0.398 * fall if i == 0 else -0.024 * fall),
            ),
        )
    for n, (front, s, a, b, c, paw) in legs.items():
        phase = p + (pi if (front == (s > 0)) else 0)
        stride = step * cos(phase)
        swing = step * max(0, sin(phase))
        advance = cue(21 if s < 0 else 26, 36 if s < 0 else 39, 48, 69) if front else 0
        planted = cue(18, 33, 41, 54) if not front else 0
        delta = P(
            s * 0.032 * swing + s * 0.049 * advance + s * 0.096 * fall,
            0.152 * stride
            + 0.376 * advance
            + 0.074 * planted
            + (0.197 if front else -0.187) * fall,
            0.121 * swing**2 + 0.113 * sin(advance * pi) ** 2,
        )
        angle = Q(
            X,
            -0.144 * swing
            + 0.112 * wind
            - 0.124 * reach
            + (0.259 if front else -0.117) * fall,
        )
        endpoint = paw + delta + angle @ (c - paw)
        top, bottom, slide = solve(
            a, b, c, a + shift, endpoint, (Y if front else F) + X * s * 0.239
        )
        key(n, top, slide)
        key(n + ".Lower", top.inverted() @ bottom)
        key(n + ".Hock", bottom.inverted() @ angle)
        key(n + ".Paw", angle.inverted())
    for i in range(14):
        puff = cue(24 + i % 6, 32 + i % 4, 41 + i % 6, 51 + i % 9)
        fly = cue(24 + i % 6, 50 + i % 6, 56 + i % 4, 70)
        n = f"Echo.{i}"
        world = P(
            -0.239 + 0.256 * sin(i * 12.7) + 0.24 * fly,
            0.911 + 0.029 * i + 0.369 * fly,
            0.037 + 0.149 * fly * (1 - fly) + 0.021 * cos(i),
        )
        key(n, Q(Y, fly * tau), world - P(0, 0.866, 0.024) - shift)
        weight(n, 0.00001 + puff * (0.6 + 0.22 * cos(i)))


bake(rig, tuple(counts.values()), pose)
