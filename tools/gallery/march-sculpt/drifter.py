"""Drownlight Drifter. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Drownlight Drifter"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 48419
rng = random.Random(1051)
b = portrait(rig)
front = paint("Lamellae", src.parent / "march-concepts/drownlight_drifter.webp")
back = paint(
    "Fire jelly", src.parent / "march-back-paintings/drownlight_drifter-rear.webp"
)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def ring(p, x, y, r, m, n=32):
    tube(lambda u: p + x * cos(tau * u) + y * sin(tau * u), r, m, n)


def orb(p, r, m, n=16, axes=(X, Y, Z)):
    x, y, z = axes
    return b.grid(
        "Volume",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def cloth(name, fn, n, k, m, pixel):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    return obj


for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
dark = material("Chain", (0.036, 0.022, 0.016))
ink = material("Filament", (0.004, 0.003, 0.002))
from portrait import finish
from math import sqrt

dark.metallic = 0.69
dark.roughness = 0.315
bronze = material("Russet", (0.262, 0.096, 0.028))
bronze.metallic = 0.53
brass = material("Tarnished edge", (0.436, 0.246, 0.096))
brass.metallic = 0.618
white = material("Mist", (0.584, 0.686, 0.73))
white.roughness = 0.207


def spark(name, rgb, level):
    m = material(name, rgb)
    m.use_nodes = True
    node = m.node_tree.nodes.get("Principled BSDF")
    node.inputs["Emission Color"].default_value = (*rgb, 1)
    node.inputs["Emission Strength"].default_value = level
    return m


light = spark("Wick", (1, 0.342, 0.064), 4)
salt = spark("Sodium", (1, 0.632, 0.237), 0.83)
mist = spark("Spindrift", (0.567, 0.792, 0.917), 0.63)


def veil(m, name, alpha, shine):
    v = m.copy()
    v.name = name
    v.surface_render_method = "BLENDED"
    shader = v.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Alpha"].default_value = alpha
    shader.inputs["Roughness"].default_value = shine
    return v


glass = veil(front, "Water skin", 0.51, 0.187)
silk = veil(back, "Frilled arms", 0.857, 0.421)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, c, d, parent="Root"):
    x = bones.get(n) or bones.new(n)
    x.head = c
    x.tail = c + d
    x.use_connect = False
    x.parent = bones[parent] if parent else None


def polar(a):
    return V((cos(a), sin(a), 0))


origin = Z * 1.259
joint("Root", origin, Z * 0.2, None)
joint("Head", origin, Z * 0.25)
joint("Bloom", origin, Z * 0.148, "Head")
lamps = []
for i, (a, h) in enumerate([(2.924, 0.52), (-1.146, 0.791), (0.37, 0.435)]):
    anchor = origin + polar(a) * 0.346
    mid = anchor + polar(a) * 0.071 - Z * (0.45 * h)
    end = anchor + polar(a) * 0.039 - Z * h
    lamps.append((anchor, mid, end))
    joint(f"Cord.{i}", anchor, mid - anchor, "Head")
    joint(f"Hang.{i}", mid, end - mid, f"Cord.{i}")
    joint(f"Lamp.{i}", end, -Z * 0.18, f"Hang.{i}")
    joint(f"Wick.{i}", end - Z * 0.139, -Z * 0.059, f"Lamp.{i}")
    joint(f"Wave.{i}", Z * (0.025 + 0.007 * i), Z * 0.038)
for j in range(12):
    p = origin + polar(j * tau / 12) * 0.177
    n = f"Tendril.{j}"
    joint(n, p, -Z * 0.39, "Head")
    joint(n + ".Mid", p - Z * 0.39, -Z * 0.298, n)
    joint(n + ".Tip", p - Z * 0.688, -Z * 0.25, n + ".Mid")
bpy.ops.object.mode_set(mode="OBJECT")
r = rng.uniform
b.bone = "Head"


def dome(u, v):
    a = tau * u
    w = sin(v * pi * 0.5)
    R = (0.487 + 0.036 * cos(a * 3) + 0.026 * sin(a * 7) + 0.014 * sin(a * 24)) * w
    drop = (
        0.327 * cos(v * pi * 0.5)
        + (0.027 * sin(12 * a) - 0.14 * max(0, cos(a + 2.99)) ** 12 + 0.101 * sin(a))
        * v
        * v
    )
    return origin + R * polar(a) + Z * drop


base = cloth(
    "Parasol",
    dome,
    168,
    38,
    glass,
    lambda u, v: (312 + 143 * sin(tau * u) * v, 6 + 98 * v),
)
for i in range(36):
    a = i / 36
    tube(
        lambda t: dome(a, t),
        lambda t: 0.0007 + 0.0014 * t,
        brass if i % 4 == 2 else white,
        24,
    )
    p = dome(a, 1)
    h = r(0.027, 0.151)
    tube(lambda t: p - Z * (h * t) + polar(tau * a) * (0.019 * t), 0.00119, white, 6)
    orb(p - Z * h + polar(tau * a) * 0.019, (0.0039, 0.0039, 0.0087), mist, 8)
tube(lambda t: dome(t, 1), 0.0024, brass, 216)
b.bone = "Bloom"
cloth(
    "Bell",
    lambda u, v: origin
    + Z * (0.077 + 0.109 * cos(v * pi))
    + polar(tau * u) * sin(pi * v) * (0.262 + 0.015 * sin(18 * tau * u)),
    84,
    32,
    back,
    lambda u, v: (314 + 79 * cos(tau * u) * sin(pi * v), 34 + 75 * v),
)
for i in range(26):
    a = tau * i / 26
    tube(
        lambda t: origin
        + polar(a) * (0.209 * sin(pi * t) + 0.035)
        + Z * (0.181 - 0.214 * t),
        0.0022,
        salt,
        16,
    )
    orb(origin + polar(a) * 0.141 - Z * 0.012, (0.017, 0.017, 0.039), light, 10)
# Chain links alternate planes so the hanging lamps still read at profile.
for i, (anchor, mid, end) in enumerate(lamps):
    b.bone = "Head"
    tube(lambda t: anchor.lerp(origin, t) + Z * 0.104 * sin(pi * t), 0.0055, bronze, 16)
    for name, p, q in [("Cord", anchor, mid), ("Hang", mid, end)]:
        b.bone = f"{name}.{i}"
        d = q - p
        k = round(d.length / 0.036)
        x = d.orthogonal().normalized()
        for j in range(k):
            y = x if j % 2 else x.cross(d.normalized())
            ring(
                p.lerp(q, (j + 0.5) / k),
                d * (0.591 / k),
                y * 0.008,
                0.0026,
                dark if j % 3 else bronze,
                10,
            )
    b.bone = f"Lamp.{i}"
    ring(end - Z * 0.02, X * 0.021, Z * 0.026, 0.004, bronze, 20)
    c = end - Z * 0.139
    for h, w in ((0.09, 0.039), (0.067, 0.061), (-0.067, 0.061), (-0.081, 0.049)):
        ring(c + Z * h, X * w, Y * w, 0.005, brass, 28)
    for j in range(8):
        a = polar(tau * j / 8)
        tube(
            lambda t: c + a * (0.054 + 0.004 * sin(t * pi)) + Z * (0.071 - 0.148 * t),
            0.0043,
            dark,
            8,
        )
    for s in (-1, 1):
        b.grid(
            "Fluted iron",
            lambda u, v: c
            + Z * (0.07 + 0.037 * v) * s
            + polar(u * tau) * (0.069 - 0.063 * v + 0.005 * cos(u * tau * 8)),
            48,
            5,
            bronze,
        )
    ring(c - Z * 0.118, Z * 0.015, Y * 0.015, 0.0027, brass, 18)
    orb(c, (0.018, 0.018, 0.059), ink)
    b.bone = f"Wick.{i}"
    orb(c, (0.036, 0.036, 0.057), light)
    for j in range(4):
        p = c + polar(tau * j / 4) * 0.041
        tube(lambda t: p + Z * (0.055 - 0.095 * t), 0.0027, salt, 6)
    b.bone = f"Wave.{i}"
    p = Z * (0.025 + 0.007 * i)
    ring(p, X, Y, 0.0056, mist, 104)
    for j in range(22):
        a = j * tau / 22
        tube(
            lambda t: p
            + polar(a + 0.133 * t) * (0.949 + 0.013 * sin(8 * t + j))
            + Z * (0.007 + 0.024 * sin(t * pi)),
            0.0031,
            salt,
            7,
        )
# Staggered mouth arms. Split each curl at the two bend lines.
for j in range(12):
    a = tau * j / 12
    length = r(0.734, 1.018) if j % 3 else 1.088

    def lace(t, u):
        angle = a + 0.784 * sin(5 * t + j) + 0.242 * cos(14 * t)
        radius = 0.179 - 0.089 * t + 0.039 * sin(t * 7 + j)
        w = (0.028 + 0.018 * sin(pi * t)) * (1 - t * t)
        frill = (0.75 + 0.26 * cos(48 * t + j) + 0.146 * sin(129 * t)) * w
        return (
            origin
            + polar(angle) * radius
            - Z * (length * t)
            + polar(15 * t + j) * (frill * u)
            + X * 0.033 * sin(13 * t)
            + Z * 0.009 * sin(61 * t + u * j)
        )

    for n, start, stop in [
        ("", 0, 0.39),
        (".Mid", 0.39, 0.688),
        (".Tip", 0.688, length),
    ]:
        b.bone = f"Tendril.{j}" + n

        def at(v):
            return (start + v * (stop - start)) / length

        cloth(
            "Ruffle",
            lambda u, v: lace(at(v), 2 * u - 1),
            8,
            36,
            front if j % 3 == 0 else silk,
            lambda u, v: (305 + 42 * sin(a + v * 1.43) + 27 * u, 131 + at(v) * 215),
        )
        for side in (-1, 1):
            tube(
                lambda v: lace(at(v), side),
                lambda v: 0.0023 - 0.0016 * at(v),
                white if j % 3 == 0 else bronze,
                37,
            )
        tube(lambda v: lace(at(v), 0), lambda v: 0.005 - 0.003 * at(v), bronze, 18)
        k = polar(a) * (0.132 + 0.065 * sin(j))
        tube(
            lambda v: lace(at(v), 0) + k * (1 + 0.29 * sin(at(v) * 13 + j)),
            0.00195,
            brass,
            26,
        )
        for m in range(3):
            f = at(r(0.13, 0.89))
            orb(lace(f, 1), (0.003, 0.003, 0.006), salt, 8)
finish(base, rig, None)
counts = (104, 38, 76, 20, 88, 66)


def pose(name, t, p, key, beat):
    def resize(n, s):
        x = rig.pose.bones[n]
        x.scale = (s,) * 3
        x.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )

    run = name == "Move"
    idle = name == "Idle"
    rise = beat("Attack", 0, 0.266, 0.332, 0.482)
    sink = beat("Attack", 0.32, 0.527, 0.624, 0.932)
    off = beat("Attack", 0.139, 0.271, 0.674, 0.794)
    hit = beat("Hit", 0, 0.22, 0.316, 0.976)
    win = beat("Victory", 0.027, 0.42, 0.71, 1)
    fall = beat("Yield", 0.11, 0.954)
    bob = (
        0.039 * idle * sin(p)
        + 0.053 * run * sin(p * 2)
        + 0.101 * rise
        + 0.107 * win
        - 0.101 * sink
        - 0.085 * fall
    )
    shift = V((0.031 * idle * sin(p), 0.094 * hit, bob))
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Y,
            0.079 * idle * sin(p)
            + 0.132 * run * sin(p)
            + 0.125 * rise
            - 0.062 * sink
            - 0.297 * hit
            + 0.352 * fall,
        )
        @ Q(X, -0.163 * run + 0.092 * sink + 0.213 * hit),
    )
    key("Bloom", Q(Z, 0.193 * idle * sin(p) + 0.378 * rise - 0.33 * sink + 0.221 * win))
    resize(
        "Bloom", 1 + 0.042 * idle * sin(p) - 0.191 * rise + 0.174 * sink - 0.464 * fall
    )
    for i in range(3):
        lag = (0.159 * idle + 0.238 * run) * (sin(p + 0.93 * i) - sin(0.93 * i))
        swing = (i - 1) * (0.456 * rise - 0.103 * sink + 0.465 * win)
        key(
            f"Cord.{i}",
            Q(Y, swing + lag) @ Q(X, 0.518 * run - 0.116 * sink - 0.412 * hit),
        )
        key(
            f"Hang.{i}",
            Q(Y, -0.42 * swing - 0.34 * lag) @ Q(X, -0.267 * run + 0.193 * hit),
        )
        key(
            f"Lamp.{i}",
            Q(Y, -0.562 * swing - 0.741 * lag) @ Q(X, -0.134 * run + 0.197 * hit),
        )
        resize(f"Wick.{i}", 1 - 0.987 * fall - (0.991 if i == 1 else 0.336) * off)
        wave = f"Wave.{i}"
        key(wave, Q(), -shift)
        resize(
            wave,
            0.00014
            + 1.397
            * beat(
                "Attack",
                (35 + 2 * i) / 76,
                (45 + 2 * i) / 76,
                (46 + 2 * i) / 76,
                (51 + 2 * i) / 76,
            ),
        )
    for j in range(12):
        n = f"Tendril.{j}"
        for k, suffix in enumerate(("", ".Mid", ".Tip")):
            phi = j * 0.73 - k * 0.482
            drift = (sin(p + phi) - sin(phi)) * (0.132 * idle + 0.226 * run)
            turn = (0.248 * rise + 0.289 * win + 0.214 * fall) * (0.74 if k else 1.41)
            key(
                n + suffix,
                Q(
                    X,
                    drift
                    + turn * sin(j * tau / 12)
                    + (0.35 * run - 0.186 * hit) / (k + 1),
                )
                @ Q(Y, -turn * cos(j * tau / 12) + 0.13 * sink * sin(phi)),
            )


bake(rig, counts, pose)
