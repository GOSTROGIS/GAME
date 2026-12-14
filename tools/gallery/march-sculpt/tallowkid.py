"""Tallow Kid • Forked Wick. Blender 4.3 -- tallow_kid/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
)

F = -Y
sides = (-1, 1)
rng = random.Random(74502)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Tallow Kid", bpy.data.armatures.new("Hearthmere"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.213, 1.198))
chest = V((0, -0.248, 1.186))
neck = V((0, -0.469, 1.213))
head = V((0, -0.899, 0.924))
tail = V((0, 0.852, 1.407))
brush = V((-0.027, 1.105, 1.48))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head - 0.193 * Y - 0.296 * Z, "Neck")
lip = head + 0.23 * F - 0.335 * Z
joint("Muzzle", lip, lip + 0.134 * F, "Head")
joint("Rush", lip, lip - 0.27 * Z, "Muzzle")
joint("Tail", tail, brush, "Root")
fork = head + 0.052 * F + 0.188 * Z
joint("Fork", fork, fork + Z * 0.31, "Head")
legs = {}
for s in sides:
    ear = head + 0.159 * s * X + 0.06 * Z
    joint(f"Ear.{s}", ear, ear - 0.306 * Z + 0.137 * s * X, "Head")
    tip = fork + V((s * 0.154, -0.139, 0.493 + 0.041 * s))
    joint(f"Flare.{s}", tip, tip + 0.093 * Z, "Fork")
    joint(f"Smoke.{s}", tip, tip + 0.117 * Z, "Fork")
    for fore in (True, False):
        n = ("Fore" if fore else "Hind") + f".{s}"
        a = V((s * 0.149, -0.321 if fore else 0.656, 1.127 if fore else 1.206))
        k = V((s * 0.216, -0.438 if fore else 0.917, 0.541 if fore else 0.576))
        b = V(
            (
                s * (0.241 if fore else 0.251),
                (-0.507 if fore else 0.74) + s * (0.151 if fore else -0.19),
                0.114,
            )
        )
        legs[n] = (a, k, b)
        joint(n, a, k, "Root")
        joint(n + ".Cannon", k, b, n)
        joint(n + ".Hoof", b, b + 0.141 * F - 0.076 * Z, n + ".Cannon")
h.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.21, 0.175, 0.146])
            if rough > 0.5
            else np.array([0.613, 0.736, 0.851])
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


h.front = coat = patina("Lampblack fleece", (0.033, 0.022, 0.017), 0.781, 0.026, 0.18)
fawn = patina("Warm fringe", (0.082, 0.053, 0.034), 0.769, 0.02, 0.216)
pitch = patina("Soot", (0.012, 0.009, 0.008), 0.712, 0.0, 0.017)
hoof = patina("Brown keratin", (0.131, 0.084, 0.047), 0.458, 0.29, 0.039)
skin = patina("Lined ears", (0.089, 0.046, 0.034), 0.732, 0.013, 0.193)
shadow = patina("Pupil", (0.006, 0.003, 0.001), 0.214)
iris = patina("Iris", (0.329, 0.156, 0.027), 0.261, 0.096, 0.0, 0.116)
wax = patina("Tallow", (0.574, 0.389, 0.188), 0.36, 0.119, 0.112)
lit = patina("Burning wick", (0.986, 0.301, 0.013), 0.247, 0.132, 0.0, 1.238)
white = patina("Wax glow", (0.973, 0.715, 0.365), 0.121, 0.081, 0.0, 0.947)
reed = patina("Pith", (0.396, 0.277, 0.096), 0.702, 0.081, 0.073)
smoke = patina("Smoke", (0.136, 0.111, 0.092), 0.793, 0.0, 0.0, 0.071)
smoke.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.37
smoke.diffuse_color = (*smoke.diffuse_color[:3], 0.37)
smoke.surface_render_method = "DITHERED"
body = group("Chest")
waist = group("Root")
mask = group("Head")


def arc(points, r, w, m, n=10, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def tuft(p, d, n, r, w, m, count=2, k=5):
    across = d.cross(n).normalized()
    mid = p + 0.481 * d + 0.67 * r * n
    points = [p - 0.39 * r * n, mid, p + d]

    def strand(t, v):
        a = tau * v
        b = r * h.smooth([0.419, 1, 0.681, 0.347, 0.004], 4 * t)
        return path(points, t) + b * (across * cos(a) + 0.511 * n * sin(a)), w, (v, t)

    grid(4, k, strand, m)
    for i in range(count):
        j = rf(-0.956, 0.956)
        q = mid + r * (across * j + n * 0.514)
        a = p + 0.511 * r * across * j
        b = p + d * rf(0.85, 1.26) + r * (j * across + 0.262 * n)
        arc(
            [a, q, b],
            lambda t: r * 0.144 * (1 - t) + 0.0003,
            w,
            rng.choice([m, m, coat, fawn]),
            4,
            3,
        )


# A shallow rib cage meeting a second, higher roll at the withers.
# Field directions reverse along the crease between shoulder and neck.
curve = [
    (-1.027, 0.928, 0.061, 0.071),
    (-0.844, 0.975, 0.133, 0.137),
    (-0.621, 1.091, 0.146, 0.166),
    (-0.427, 1.207, 0.184, 0.243),
    (-0.265, 1.218, 0.234, 0.33),
    (-0.066, 1.187, 0.239, 0.312),
    (0.266, 1.163, 0.225, 0.306),
    (0.492, 1.197, 0.226, 0.319),
    (0.709, 1.26, 0.219, 0.293),
    (0.871, 1.264, 0.147, 0.207),
    (0.956, 1.263, 0.035, 0.049),
]


def bodyline(t, a):
    y, z, r, u = profile(curve, t)
    n = X * cos(a) + Z * sin(a)
    ripple = 0.009 * sin(7 * a + t * 17) + 0.007 * cos(16 * a + t * 24)
    p = V((r * cos(a), y, z + u * sin(a))) + n * ripple
    w = (
        mix("Neck", "Chest", ease((t - 0.151) / 0.186))
        if t < 0.431
        else mix("Chest", "Root", ease((t - 0.431) / 0.21))
    )
    return p, n, w


def barrel(t, v):
    p, n, w = bodyline(t, tau * v)
    return p, w, (t, v)


grid(52, 44, barrel, coat, True)


def lock(p, d, n, r, w, m):
    right = d.cross(n).normalized()
    mid = p + 0.36 * d + 0.88 * r * n
    twist = rf(-0.93, 0.93)
    q = mid + 0.422 * d + twist * r * right - 0.216 * n * r
    pts = [p, mid, q, p + d + twist * right * 0.217 * r]

    def strand(t, u):
        a = tau * u + t * twist
        width = r * h.smooth([0.41, 0.84, 1, 0.701, 0.382, 0.014], t * 5)
        return path(pts, t) + width * (right * cos(a) + 0.62 * n * sin(a)), w, (t, u)

    grid(5, 5, strand, m)
    for j in [-1, 1]:
        filaments = [
            p + 0.27 * r * j * right,
            mid + 0.677 * r * j * right + 0.32 * r * n,
            q + 0.401 * r * j * right,
            pts[-1] + 0.022 * j * right + rf(0.03, 0.16) * d,
        ]
        arc(
            filaments,
            lambda u: r * (0.13 - 0.123 * u),
            w,
            rng.choice([pitch, coat, coat, fawn]),
            5,
            3,
        )


for i in range(24):
    for j in range(28):
        t = 0.048 + 0.037 * i + rf(-0.017, 0.017)
        a = tau * (j + rf(-0.488, 0.488)) / 28
        p, n, w = bodyline(t, a)
        d = (
            Y * rf(0.043, 0.148)
            - Z * (0.159 - 0.097 * sin(a) + rf(-0.016, 0.037))
            + 0.016 * n
        )
        if 0.25 < t < 0.481:
            d += n * 0.04 - 0.057 * Z
        m = rng.choice([pitch, coat, coat, coat, fawn if sin(a) < 0.17 else pitch])
        lock(p - 0.007 * n, d, n, rf(0.021, 0.042), w, m)
for i in range(98):
    p, n, w = bodyline(rf(0.273, 0.83), pi * 0.5 + rf(-0.473, 0.473))
    lock(
        p + 0.021 * n,
        rf(0.089, 0.177) * Y + Z * rf(0.011, 0.076),
        n,
        rf(0.011, 0.031),
        w,
        rng.choice([coat, pitch, fawn]),
    )
for i in range(37):
    p = tail + V((rf(-0.034, 0.034), 0, rf(-0.021, 0.021)))
    d = V((rf(-0.067, 0.067), rf(0.166, 0.279), rf(-0.028, 0.202)))
    lock(
        p, d, X if i % 2 else -X, 0.018, group("Tail"), rng.choice([fawn, pitch, coat])
    )
for name, (a, k, b) in legs.items():
    upper = group(name)
    lower = group(name + ".Cannon")
    foot = group(name + ".Hoof")
    fore = name.startswith("Fore")
    s = 1 if a.x > 0 else -1
    for u, v, r, w in [
        (a, k, 0.096 if fore else 0.127, upper),
        (k, b, 0.047 if fore else 0.049, lower),
    ]:
        d = (v - u).normalized()
        x = Y.cross(d).normalized()
        y = d.cross(x)

        def muscle(t, angle):
            if w == upper:
                f, breadth = profile(
                    [
                        (-0.18, 0.056),
                        (-0.104, 0.811),
                        (0.106, 1.224),
                        (0.41, 1.042),
                        (0.68, 0.664),
                        (0.923, 0.47),
                        (0.972, 0.52),
                        (1.055, 0.133),
                    ],
                    t,
                )
            else:
                f, breadth = profile(
                    [
                        (-0.137, 0.067),
                        (-0.037, 1.314),
                        (0.083, 1.343),
                        (0.26, 0.872),
                        (0.466, 0.867),
                        (0.746, 0.784),
                        (0.963, 1.157),
                        (1.053, 0.733),
                    ],
                    t,
                )
            n = x * cos(angle) + y * sin(angle)
            return u.lerp(v, f) + r * breadth * n, n

        def leg(t, angle):
            return muscle(t, tau * angle)[0], w, (t, angle)

        grid(19, 17, leg, coat)
        for i in range(45 if w == upper else 23):
            t = rf(0.144, 0.638 if w == upper else 0.661)
            p, n = muscle(t, rf(0, tau))
            tuft(
                p,
                d * rf(0.112, 0.186 if w == upper else 0.114)
                + n * rf(0.007, 0.019)
                + 0.019 * Y,
                n,
                rf(0.017, 0.031 if w == upper else 0.018),
                w,
                rng.choice([pitch, coat, coat, fawn]),
                1,
            )
    for i in range(13):
        angle = tau * i / 13
        n = X * cos(angle) + Y * sin(angle)
        p = b + 0.086 * Z + 0.039 * n
        lock(p, 0.037 * n - 0.116 * Z, n, 0.023, lower, rng.choice([coat, pitch, fawn]))
    for toe in [-1, 1]:

        def keratin(t, v):
            z, r, f = profile(
                [
                    (0, 0.061, 0.051),
                    (0, 0.963, 0.047),
                    (0.024, 1, 0.046),
                    (0.078, 0.741, 0.009),
                    (0.137, 0.476, -0.003),
                    (0.139, 0.001, 0.008),
                ],
                t,
            )
            p = (
                b
                + Z * (max(0, z) - 0.114)
                + f * F
                + toe * (0.029 + 0.018 * r) * X
                + (0.045 * X * cos(tau * v) + 0.108 * Y * sin(tau * v)) * r
            )
            return p, foot, (t, v)

        grid(15, 17, keratin, hoof)
        p = b + 0.047 * toe * X + 0.044 * Y + 0.036 * Z
        arc(
            [p, p + 0.028 * Y, p + 0.033 * Y - 0.06 * Z],
            lambda t: 0.016 - 0.015 * t,
            foot,
            hoof,
            12,
            6,
        )


# Close both terminal loops and carry the rump fleece under the tail.
def cap(t, v, station):
    p, n, w = bodyline(station, tau * v)
    y, z, _, _ = profile(curve, station)
    return p.lerp(V((0, y, z)), t), w, (v, t)


for station in (0, 1):
    grid(2, 44, lambda t, v: cap(t, v, station), coat, station == 1)
for i in range(31):
    a = tau * i / 31
    p, n, w = bodyline(0.873 + 0.026 * sin(a * 3), a)
    lock(
        p,
        0.128 * Y - 0.129 * Z + 0.019 * n,
        n,
        0.031,
        w,
        rng.choice([pitch, fawn, coat]),
    )
for i in range(11):
    p = V((0.013 * (i - 5), 0.937, 1.356))
    lock(
        p,
        0.044 * Y - 0.227 * Z + X * 0.027 * sin(i * 4),
        Y,
        0.031,
        waist,
        rng.choice([pitch, coat, coat]),
    )


# Convex cheek and brow drawn into a narrow muzzle tilted towards the rushes.
def face(t, v):
    y, z, r, d = profile(
        [
            (0.17, 0.058, 0.008, 0.029),
            (0.097, 0.113, 0.11, 0.127),
            (0.012, 0.047, 0.182, 0.185),
            (-0.072, -0.024, 0.179, 0.169),
            (-0.117, -0.12, 0.131, 0.116),
            (-0.187, -0.237, 0.093, 0.076),
            (-0.231, -0.293, 0.082, 0.066),
            (-0.235, -0.31, 0.009, 0.009),
        ],
        t,
    )
    a = v * tau
    return (
        head + V((r * cos(a), y + d * 0.782 * sin(a), z - 0.627 * d * sin(a))),
        mask,
        (t, v),
    )


grid(31, 38, face, coat, True)
nose = head - 0.238 * Y - 0.299 * Z
oval(nose, 0.076 * X, 0.069 * Y, 0.047 * Z, skin, mask, 24, 16)
oval(lip, 0.069 * X, 0.079 * Y, 0.037 * Z, fawn, group("Muzzle"), 22, 13)
arc(
    [lip + 0.074 * s * X - 0.047 * Y + 0.017 * Z for s in [-1, -0.5, 0, 0.5, 1]],
    0.006,
    mask,
    shadow,
    19,
)
for s in sides:
    p = nose + s * 0.035 * X + 0.049 * F + 0.009 * Z
    arc(
        [p - 0.014 * s * X - 0.014 * Z, p + 0.008 * F, p + 0.014 * s * X + 0.011 * Z],
        0.012,
        mask,
        shadow,
    )
    arc(
        [
            p - 0.018 * s * X - 0.018 * Z,
            p + 0.006 * F + 0.016 * Z,
            p + 0.017 * s * X + 0.021 * Z,
        ],
        0.006,
        mask,
        fawn,
    )
    q = head + V((s * 0.136, -0.119, -0.041))
    outward = (s * 0.71 * X + 0.704 * F).normalized()
    right = Z.cross(outward)
    oval(q, 0.047 * right, 0.031 * outward, 0.038 * Z, shadow, mask, 22, 13)
    q += 0.022 * outward
    oval(q, 0.029 * right, 0.009 * outward, 0.028 * Z, iris, mask, 21, 13)
    oval(
        q + 0.008 * outward,
        0.024 * right,
        0.004 * outward,
        0.008 * Z,
        shadow,
        mask,
        19,
        10,
    )
    bead(q + 0.013 * outward + 0.007 * right + 0.007 * Z, 0.0037, mask, white)
    for j in [-1, 1]:
        arc(
            [
                q - right * 0.046 - 0.022 * outward,
                q - right * 0.024 + 0.021 * j * Z,
                q + j * 0.026 * Z,
                q + right * 0.031 + j * 0.018 * Z - 0.006 * outward,
                q + right * 0.049 - 0.024 * outward,
            ],
            0.009 if j < 0 else 0.012,
            mask,
            pitch,
            21,
            6,
        )
    for i in range(26):
        p = q + rf(-0.044, 0.038) * right + rf(0.024, 0.052) * Z - 0.002 * outward
        tuft(
            p,
            0.056 * Y + 0.024 * Z + 0.026 * s * X,
            outward,
            0.011,
            mask,
            rng.choice([pitch, coat, fawn]),
            1,
        )
    for i in range(41):
        p = head + V((s * rf(0.114, 0.157), rf(-0.107, 0.027), rf(-0.124, -0.076)))
        tuft(
            p,
            0.041 * Y - 0.056 * Z - 0.012 * s * X,
            s * X,
            0.013,
            mask,
            rng.choice([fawn, pitch, coat, coat]),
            1,
        )
    w = group(f"Ear.{s}")
    base = head + 0.159 * s * X + 0.06 * Z

    def earflap(t, v):
        u, k = profile(
            [
                (0, 0.071),
                (0.129, 0.711),
                (0.317, 0.909),
                (0.624, 1.044),
                (0.796, 0.913),
                (0.957, 0.51),
                (1, 0.036),
            ],
            t,
        )
        p = (
            base
            + s * X * (0.173 * u + 0.064 * sin(3 * u))
            - 0.379 * Z * u
            + 0.037 * u * Y
        )
        p += k * (
            (0.099 * s * X + 0.036 * Z) * (v - 0.5) * 2
            + 0.064 * Y * sin(pi * v)
            + 0.021 * F * sin(v * tau + 2 * u)
        )
        return p, w, (t, v)

    grid(24, 15, earflap, skin, s < 0)
    for v in [0, 1]:
        tube(lambda t: earflap(t, v)[0], lambda t: 0.019 - 0.013 * t, w, fawn, 21, 6)
        for i in range(14):
            p = earflap(i / 14, v)[0]
            tuft(p, 0.013 * s * X - 0.074 * Z, Y, 0.017, w, rng.choice([fawn, coat]), 1)
    for u in [0.27, 0.66]:
        tube(lambda t: earflap(t, u)[0] + 0.003 * F, 0.007, w, coat, 24, 5)
for i in range(76):
    t = rf(0.213, 0.354)
    p = face(t, rf(0.493, 0.971))[0]
    tuft(
        p,
        0.081 * Y + 0.047 * Z,
        Z,
        0.022,
        mask,
        rng.choice([pitch, fawn, coat, coat]),
        2,
    )
# The mouthful moves with the lower jaw.
w = group("Rush")
for i in range(9):
    p = lip + V((rf(-0.035, 0.035), rf(-0.066, -0.017), 0))
    q = p + rf(0.113, 0.207) * F - rf(0.216, 0.356) * Z + rf(-0.077, 0.077) * X
    arc(
        [p, p + 0.049 * F - 0.101 * Z, (p + q) * 0.5 + 0.014 * X, q],
        lambda t: 0.009 - 0.006 * t,
        w,
        reed if i % 2 else wax,
        15,
        5,
    )
for s in sides:
    p = head + V((s * 0.136, -0.119, -0.041))
    d = s * 0.71 * X + 0.704 * F
    r = Z.cross(d)
    arc(
        [
            p - 0.061 * r - 0.021 * Z,
            p - 0.026 * r - 0.027 * Z + 0.021 * d,
            p + 0.013 * r - 0.029 * Z + 0.019 * d,
            p + 0.059 * r - 0.012 * Z,
        ],
        0.009,
        mask,
        fawn,
        15,
        6,
    )
    for i in range(32):
        q = nose + rf(0.015, 0.061) * s * X + 0.019 * F + rf(0.024, 0.046) * Z
        tuft(
            q,
            0.079 * Y + rf(0.04, 0.089) * Z + 0.024 * s * X,
            d,
            0.009,
            mask,
            rng.choice([fawn, coat, coat]),
            1,
        )
for i in range(89):
    t = rf(0.324, 0.764)
    p = face(t, rf(0.618, 0.877))[0]
    tuft(
        p,
        0.046 * Y + 0.066 * Z,
        Z,
        0.012,
        mask,
        rng.choice([pitch, coat, coat, fawn]),
        1,
    )
# One plaited candle divides above the poll. Melted beads run down
# over the brow. The smouldering ends feed a travelling smoke curl.
w = group("Fork")
for i in range(17):
    d = X * cos(i * tau / 17) + Y * sin(i * tau / 17)
    p = fork + 0.046 * d + 0.079 * Z
    q = fork + 0.093 * d - 0.114 * Z * rf(0.33, 1.31)
    arc([p, p + 0.024 * d - 0.061 * Z, q], lambda t: 0.017 - 0.011 * t, w, wax, 12, 6)
    oval(q, 0.009 * X, 0.009 * Y, 0.014 * Z, wax, w, 8, 5)
for s in sides:
    tip = fork + V((s * 0.154, -0.139, 0.493 + 0.041 * s))
    points = [
        fork - 0.038 * Z,
        fork + 0.059 * F + 0.104 * Z,
        fork + 0.081 * F + 0.189 * Z,
        fork + 0.087 * s * X + 0.084 * F + 0.321 * Z,
        tip + s * 0.024 * X - 0.083 * Z,
        tip,
    ]
    for j in range(4):

        def wick(t):
            angle = j * pi / 2 + tau * 4 * t
            return path(points, t) + (0.031 - 0.03 * t) * (
                X * cos(angle) + Y * sin(angle)
            )

        tube(wick, lambda t: 0.024 - 0.018 * t, w, wax, 71, 6)
    arc(
        [path(points, t) for t in [0.833, 0.901, 0.943, 1]],
        lambda t: 0.018 - 0.014 * t,
        w,
        pitch,
        15,
        7,
    )
    flame = group(f"Flare.{s}")
    arc(
        [
            tip - 0.019 * Z,
            tip + 0.023 * Z - 0.01 * s * X,
            tip + 0.073 * Z - 0.006 * X,
            tip + 0.097 * Z - 0.021 * s * X,
        ],
        lambda t: 0.021 * (1 - t**1.36),
        flame,
        lit,
        18,
        8,
    )
    oval(
        tip + 0.013 * Z + 0.014 * F,
        0.011 * X,
        0.009 * Y,
        0.028 * Z,
        white,
        flame,
        13,
        9,
    )
    sp = group(f"Smoke.{s}")
    for i in range(3):
        p = tip + 0.023 * Z + 0.011 * i * Y
        arc(
            [
                p,
                p + 0.047 * Z + 0.021 * X * s,
                p + 0.083 * Z - 0.027 * X * s,
                p + 0.119 * Z - 0.016 * i * s * X,
                p + 0.151 * Z + 0.041 * s * X,
            ],
            lambda t: 0.007 * (1 - t),
            sp,
            smoke,
            27,
            5,
        )
h.finish("Tallow Kid • Forked Wick")
counts = dict(Idle=132, Move=32, Attack=86, Hit=27, Victory=103, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    gait = float(name == "Move")
    see = cue(1, 15, 34, 48)
    lift = cue(13, 27, 32, 47)
    coil = cue(23, 36, 39, 49)
    flare = cue(34, 46, 49, 67)
    butt = cue(37, 48, 50, 73)
    rebound = cue(49, 62, 65, 82)
    hit = beat("Hit", 0, 0.183, 0.206, 0.699)
    back = beat("Hit", 0.211, 0.512, 0.573, 0.984)
    salute = beat("Victory", 0.053, 0.298, 0.571, 0.917)
    kick = beat("Victory", 0.396, 0.527, 0.562, 0.764)
    down = beat("Yield", 0.023, 0.644)
    rest = beat("Yield", 0.23, 0.907)
    pulse = sin(p)
    shift = V(
        (
            0.017 * pulse
            + 0.021 * gait * cos(p)
            + 0.045 * lift
            - 0.094 * coil
            + 0.072 * butt
            - 0.033 * hit
            + 0.029 * rest,
            -0.019 * pulse
            - 0.047 * gait
            + 0.064 * coil
            - 0.418 * butt
            - 0.101 * rebound
            + 0.143 * hit
            + 0.038 * down,
            -0.017
            + 0.016 * pulse
            - 0.039 * gait
            + 0.024 * gait * cos(2 * p)
            + 0.011 * see
            - 0.046 * coil
            - 0.055 * butt
            - 0.069 * hit
            - 0.123 * down,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b) in legs.items():
        s = 1 if a.x > 0 else -1
        fore = n.startswith("Fore")
        phase = p + pi * ((s < 0) == fore)
        lead = (s < 0) == fore
        stride = cue(29, 38, 57, 67) if lead else cue(38, 47, 67, 79)
        target = (
            b + (0.201 * cos(phase) * F + 0.108 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += stride * (0.358 * F + 0.023 * s * X) + 0.139 * sin(pi * stride) * Z
        if n == "Hind.1":
            target += cue(13, 27, 31, 37) * (0.116 * Y + 0.109 * Z)
        if n == "Fore.-1":
            target += kick * (0.122 * F + 0.186 * Z)
        top, bottom, slide = solve(
            a, k, b, a + shift, target, (F if fore else Y) + 0.239 * s * X
        )
        key(n, top, slide)
        key(n + ".Cannon", top.inverted() @ bottom)
        key(n + ".Hoof", bottom.inverted())
    key(
        "Chest",
        Q(
            Z,
            0.021 * pulse
            + 0.036 * gait * cos(p)
            - 0.072 * see
            + 0.126 * butt
            + 0.134 * hit,
        )
        @ Q(
            X,
            0.016 * sin(2 * p)
            - 0.061 * gait
            - 0.134 * see
            + 0.113 * butt
            - 0.144 * hit
            - 0.104 * salute
            - 0.042 * down,
        ),
    )
    key(
        "Neck",
        Q(
            Z,
            0.043 * pulse
            + 0.112 * lift
            - 0.183 * coil
            - 0.113 * butt
            + 0.141 * hit
            - 0.126 * salute,
        )
        @ Q(
            X,
            0.02 * pulse
            - 0.133 * gait
            - 0.263 * see
            + 0.211 * butt
            - 0.167 * rebound
            - 0.176 * hit
            - 0.271 * salute
            - 0.086 * rest,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.027 * sin(2 * p)
            + 0.169 * see
            + 0.198 * coil
            - 0.137 * butt
            + 0.213 * hit
            - 0.207 * back
            + 0.146 * kick
            - 0.18 * rest,
        )
        @ Q(
            Z,
            0.077 * pulse
            - 0.137 * lift
            + 0.211 * coil
            - 0.068 * butt
            - 0.259 * hit
            + 0.127 * salute,
        )
        @ Q(
            X,
            0.029 * sin(2 * p)
            - 0.137 * gait
            - 0.286 * see
            + 0.279 * butt
            - 0.241 * rebound
            - 0.191 * hit
            - 0.367 * salute
            + 0.052 * rest,
        ),
    )
    key(
        "Muzzle",
        Q(
            X,
            0.063 * sin(6 * p)
            - 0.129 * gait
            + 0.117 * see
            - 0.132 * butt
            + 0.216 * hit
            + 0.11 * salute
            - 0.217 * down,
        ),
    )
    key(
        "Rush",
        Q(
            X,
            -0.187 * pulse
            - 0.313 * gait
            - 0.396 * see
            - 1.291 * butt
            + 0.164 * hit
            - 0.711 * salute
            - 0.557 * rest,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.227 * sin(2 * p)
            + 0.381 * gait * cos(p)
            + 0.469 * lift
            - 0.373 * butt
            - 0.546 * hit
            + 0.671 * salute
            - 0.451 * rest,
        )
        @ Q(
            X,
            0.194 * pulse
            + 0.314 * gait
            + 0.163 * see
            + 0.431 * butt
            - 0.424 * hit
            + 0.534 * kick
            - 0.618 * down,
        ),
    )
    key("Fork", Q(Y, 0.016 * sin(2 * p) + 0.031 * coil - 0.019 * butt + 0.055 * hit))
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    -0.217
                    + 0.046 * sin(3 * p + s)
                    - 0.227 * gait
                    - 0.344 * see
                    - 0.297 * butt
                    - 0.526 * hit
                    - 0.317 * salute
                    + 0.096 * rest
                ),
            )
            @ Q(
                X,
                0.081 * sin(p + s)
                + 0.319 * gait
                + 0.271 * lift
                + 0.357 * butt
                - 0.312 * hit
                + 0.197 * kick,
            ),
        )
        key(
            f"Flare.{s}",
            Q(Y, s * (0.183 * sin(5 * p + s) - 0.314 * flare + 0.393 * hit))
            @ Q(X, 0.148 * pulse + 0.391 * gait - 0.413 * flare + 0.143 * kick),
            Z
            * (
                -0.036
                + 0.009 * sin(3 * p + s)
                - 0.017 * coil
                + 0.052 * flare
                - 0.018 * rest
                + 0.026 * salute
            ),
        )
        key(
            f"Smoke.{s}",
            Q(
                Y,
                s
                * (0.187 * sin(2 * p + s) - 0.597 * coil + 0.317 * flare + 0.357 * hit),
            )
            @ Q(
                X,
                0.227 * sin(3 * p)
                + 0.471 * gait
                - 0.516 * butt
                - 0.334 * rebound
                + 0.261 * salute,
            ),
            V(
                (
                    -0.146 * s * coil,
                    -0.017 * pulse + 0.04 * coil,
                    -0.051
                    + 0.013 * sin(3 * p + s)
                    + 0.094 * coil
                    + 0.106 * flare
                    - 0.022 * rest,
                )
            ),
        )


bake(rig, tuple(counts.values()), pose)
