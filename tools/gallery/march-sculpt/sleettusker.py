"""Sleet Tusker • Stillwater. Blender 4.3 -- sleet_tusker/model.glb."""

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
rng = random.Random(553003)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Sleet Tusker", bpy.data.armatures.new("Graven March")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.333, 1.264))
chest = V((0, -0.327, 1.383))
neck = V((0, -0.671, 1.604))
head = V((0, -1.075, 1.567))
tail = V((0, 1.225, 1.461))
brush = V((-0.028, 1.665, 1.132))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head - 0.681 * Y - 0.247 * Z, "Neck")
joint("Muzzle", head - 0.309 * Y - 0.216 * Z, head - 0.687 * Y - 0.277 * Z, "Head")
joint("Tail", tail, brush, "Root")
joint("Brush", brush, brush - 0.269 * Z, "Tail")
legs = {}
for s in sides:
    ear = V((s * 0.198, -1.121, 1.818))
    joint(f"Ear.{s}", ear, ear + 0.251 * Z + s * 0.134 * X, "Head")
    p = V((s * 0.511, -1.741, 1.203))
    joint(f"Brine.{s}", p, p + 0.216 * s * X, "Head")
    joint(f"Drop.{s}", p, p - 0.166 * Z, f"Brine.{s}")
    for fore in (True, False):
        n = ("Fore" if fore else "Hind") + f".{s}"
        a = V((s * 0.293, -0.463 if fore else 0.772, 1.353 if fore else 1.261))
        k = V((s * 0.377, -0.414 if fore else 1.081, 0.722 if fore else 0.656))
        b = V(
            (
                s * (0.437 if fore else 0.348),
                (-0.791 if fore else 1.069) + s * (0.168 if fore else -0.18),
                0.147,
            )
        )
        legs[n] = (a, k, b)
        joint(n, a, k, "Root")
        joint(n + ".Cannon", k, b, n)
        joint(n + ".Hoof", b, b + 0.193 * F - 0.083 * Z, n + ".Cannon")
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


h.front = coat = patina("Winter guard hair", (0.051, 0.038, 0.032), 0.762, 0.019, 0.221)
fawn = patina("Tawny ends", (0.134, 0.091, 0.063), 0.727, 0.051, 0.347)
pitch = patina("Bog soot", (0.021, 0.016, 0.014), 0.748, 0.0, 0.081)
hoof = patina("Split horn", (0.061, 0.041, 0.029), 0.417, 0.361, 0.186)
skin = patina("Scalded hide", (0.112, 0.046, 0.034), 0.528, 0.039, 0.219)
shadow = patina("Deep pupil", (0.009, 0.004, 0.003), 0.232)
iris = patina("Rowan", (0.236, 0.062, 0.022), 0.266, 0.106, 0.0, 0.096)
frost = patina("Rime", (0.357, 0.447, 0.539), 0.347, 0.248, 0.494)
glaze = patina("Frost glaze", (0.187, 0.217, 0.241), 0.307, 0.434, 0.352)
ice = patina("Hollow ice", (0.388, 0.548, 0.64), 0.136, 0.146, 0.183)
ice.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.562
ice.diffuse_color = (*ice.diffuse_color[:3], 0.562)
ice.surface_render_method = "DITHERED"
brine = patina("Blue brine", (0.075, 0.351, 0.411), 0.131, 0.176, 0.0, 0.214)
white = patina("Opal", (0.727, 0.909, 1), 0.127, 0.136, 0.0, 0.328)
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


# The mane is thickest over the shoulder and breaks into lower bands of
# guard hair and icy debris. Both flanks get their own seeded strands.
sections = [
    (-1.249, 1.57, 0.074, 0.083),
    (-1.064, 1.517, 0.308, 0.383),
    (-0.74, 1.528, 0.453, 0.541),
    (-0.431, 1.487, 0.539, 0.682),
    (-0.134, 1.421, 0.492, 0.581),
    (0.226, 1.337, 0.462, 0.524),
    (0.613, 1.314, 0.389, 0.467),
    (0.941, 1.276, 0.371, 0.45),
    (1.161, 1.294, 0.282, 0.346),
    (1.321, 1.294, 0.037, 0.096),
]


def flank(t, a, pad=0):
    y, z, r, u = profile(sections, t)
    n = (X * cos(a) + Z * sin(a)).normalized()
    p = V((r * cos(a), y, z + u * sin(a))) + pad * n
    if t < 0.315:
        w = mix("Neck", "Chest", ease((t - 0.14) / 0.175))
    elif t < 0.674:
        w = mix("Chest", "Root", ease((t - 0.34) / 0.334))
    else:
        w = waist
    return p, n, w


def hide(t, v):
    p, n, w = flank(
        t, v * tau, 0.007 * sin(v * 121 + 23 * t) + 0.011 * cos(v * 49 + t * 25)
    )
    return p, w, (v, t)


grid(46, 42, hide, coat)
for i in range(22):
    for j in range(29):
        t = rf(0.039, 0.064) + i * 0.04
        a = (j + rf(-0.47, 0.47)) * tau / 29
        p, n, w = flank(t, a, -0.007)
        d = Y * rf(0.137, 0.336) + 0.046 * n - Z * (0.034 + 0.166 * (1 - sin(a)) * 0.5)
        m = rng.choice([pitch, coat, coat, coat, fawn if sin(a) < 0.65 else glaze])
        tuft(p, d, n, rf(0.036, 0.071), w, m, 1)
for i in range(108):
    t = rf(0.112, 0.689)
    a = pi * 0.5 + rf(-0.37, 0.37)
    p, n, w = flank(t, a, 0.012)
    tuft(
        p,
        rf(0.211, 0.416) * Y + rf(0.047, 0.172) * Z,
        n,
        rf(0.019, 0.048),
        w,
        rng.choice([coat, pitch, glaze]),
        2,
    )
for s in sides:
    for j in range(3):
        pts = []
        for i in range(21):
            t = 0.285 + 0.021 * i + 0.044 * j
            a = 1.166 - 0.191 * j - 0.026 * i + 0.094 * sin(i * 1.452 + j * 0.773)
            if s < 0:
                a = pi - a
            p, n, w = flank(t, a, 0.064)
            pts.append(p)
            if rng.random() > 0.33:
                d = Y * rf(0.124, 0.296) + n * 0.037 - Z * rf(0.063, 0.173)
                tuft(p, d, n, rf(0.018, 0.046), w, rng.choice([frost, glaze, glaze]), 1)
                if i % 2:
                    arc(
                        [p, p + 0.09 * d, p - 0.129 * Z + 0.06 * Y],
                        lambda u: 0.018 * (1 - u),
                        w,
                        ice,
                        5,
                        5,
                    )
            if j == 1 and i % 3 == 1:
                for k in range(4):
                    bead(
                        p + 0.022 * n + V(tuple(rf(-0.028, 0.028) for _ in range(3))),
                        rf(0.009, 0.019),
                        w,
                        iris,
                    )
        arc(
            pts,
            0.013,
            lambda u: flank(0.285 + 0.42 * u + 0.044 * j, 0)[2],
            hoof if j == 1 else glaze,
            36,
            5,
        )
# A weighted tail and streaked brush.
arc(
    [tail, tail + 0.216 * Y - 0.042 * Z, brush],
    lambda t: 0.055 - 0.028 * t,
    group("Tail"),
    coat,
)
for i in range(21):
    p = brush + 0.024 * V((sin(i * 2), cos(i * 2), rf(-1, 1)))
    tuft(
        p,
        rf(0.013, 0.114) * Y - rf(0.169, 0.297) * Z + rf(-0.073, 0.073) * X,
        X if i % 2 else -X,
        rf(0.015, 0.037),
        group("Brush"),
        rng.choice([coat, pitch, fawn]),
        2,
    )
for name, (a, k, b) in legs.items():
    upper = group(name)
    lower = group(name + ".Cannon")
    foot = group(name + ".Hoof")
    fore = name.startswith("Fore")
    s = 1 if a.x > 0 else -1
    for u, v, r, w in [
        (a, k, 0.219 if fore else 0.227, upper),
        (k, b, 0.133 if fore else 0.101, lower),
    ]:
        d = (v - u).normalized()
        x = Y.cross(d).normalized()
        y = d.cross(x)

        def rising(t, angle):
            f, breadth = profile(
                [
                    (-0.27, 0.037),
                    (-0.123, 0.871),
                    (0.132, 1.19),
                    (0.33, 1.117),
                    (0.69, 0.867),
                    (0.931, 0.714),
                    (1.085, 0.428),
                    (1.113, 0.001),
                ],
                t,
            )
            n = x * cos(angle) + y * sin(angle)
            return u.lerp(v, f) + r * breadth * n, n

        def leg(t, angle):
            return rising(t, angle * tau)[0], w, (t, angle)

        grid(16, 16, leg, coat if w == upper else fawn)
        for i in range(34):
            t = rf(0.173, 0.708 if w == upper else 0.589)
            angle = rf(0, tau)
            p, n = rising(t, angle)
            tuft(
                p,
                d * rf(0.118, 0.221 if w == upper else 0.166)
                + n * rf(0.021, 0.069)
                + 0.036 * Y,
                n,
                rf(0.019, 0.044),
                w,
                rng.choice(
                    [coat, coat, fawn, fawn, glaze if fore and i % 3 else pitch]
                ),
                1,
            )
    for i in range(11):
        angle = tau * i / 11
        n = X * cos(angle) + Y * sin(angle)
        p = b + Z * 0.114 + 0.097 * n
        tuft(
            p, n * 0.043 - 0.171 * Z, n, 0.037, foot, rng.choice([fawn, coat, pitch]), 1
        )
    for toe in [-1, 1]:

        def keratin(t, v):
            z, r, f = profile(
                [
                    (0, 0.089, 0.083),
                    (0, 0.927, 0.083),
                    (0.027, 1, 0.082),
                    (0.111, 0.804, 0.049),
                    (0.162, 0.587, 0.007),
                    (0.179, 0.021, 0.006),
                ],
                t,
            )
            p = (
                b
                + Z * (max(0, z) - 0.147)
                + f * F
                + toe * 0.058 * X
                + (0.055 * X * cos(tau * v) + 0.158 * Y * sin(tau * v)) * r
            )
            return p, foot, (t, v)

        grid(12, 14, keratin, hoof)
# A tapering blunt skull with a separate broad nose disc. The socket
# rolls into a heavy outer brow rather than a projecting sphere.
skull = [
    (0.232, 0.022, 0.035, 0.08),
    (0.053, 0.02, 0.318, 0.387),
    (-0.134, -0.013, 0.36, 0.383),
    (-0.274, -0.061, 0.312, 0.303),
    (-0.412, -0.112, 0.28, 0.235),
    (-0.536, -0.144, 0.233, 0.194),
    (-0.687, -0.17, 0.177, 0.142),
    (-0.726, -0.171, 0.128, 0.112),
]


def face(u, a):
    y, z, rx, rz = profile(skull, u)
    n = X * cos(a) + Z * sin(a)
    return head + V((rx * cos(a), y, z + rz * sin(a))), n


def cranium(u, v):
    return face(u, v * tau)[0], mask, (u, v)


grid(36, 36, cranium, coat, True)
nose = head + V((0, -0.734, -0.171))
oval(nose, 0.167 * X, 0.064 * Y, 0.124 * Z, skin, mask, 30, 18)
for i in range(5):
    p = nose + Y * (0.049 + 0.038 * i)
    arc(
        [
            p
            + X * cos(v * pi / 14) * (0.164 + i * 0.012)
            + Z * sin(v * pi / 14) * (0.127 + i * 0.021)
            for v in range(15)
        ],
        0.009,
        mask,
        skin if i < 2 else fawn,
        20,
    )
oval(
    head - 0.416 * Y - 0.254 * Z,
    0.193 * X,
    0.213 * Y,
    0.137 * Z,
    pitch,
    group("Muzzle"),
    22,
    15,
)
for s in sides:
    p = nose + s * 0.069 * X + 0.053 * F
    oval(p, 0.037 * X, 0.014 * Y, 0.049 * Z, shadow, mask, 20, 11)
    tube(
        lambda t: p + 0.044 * X * cos(t * tau) + 0.057 * Z * sin(t * tau) + 0.006 * F,
        0.011,
        mask,
        skin,
        25,
        7,
    )
    q = head + V((s * 0.27, -0.317, 0.052))
    outward = (s * 0.848 * X + 0.53 * F).normalized()
    right = Z.cross(outward)
    oval(q, right * 0.077, outward * 0.038, Z * 0.056, pitch, mask, 20, 12)
    q += outward * 0.034
    oval(q, right * 0.044, outward * 0.022, Z * 0.038, shadow, mask, 20, 12)
    q += outward * 0.021
    oval(q, right * 0.027, outward * 0.007, Z * 0.029, iris, mask, 17, 11)
    oval(
        q + 0.007 * outward,
        right * 0.017,
        outward * 0.006,
        Z * 0.023,
        shadow,
        mask,
        15,
        9,
    )
    bead(q + 0.014 * outward + 0.008 * right + 0.011 * Z, 0.005, mask, white)
    for j in [-1, 1]:
        arc(
            [
                q + right * 0.066 - 0.023 * outward,
                q + Z * 0.038 * j - 0.004 * outward,
                q - right * 0.063 - 0.02 * outward,
            ],
            0.011,
            mask,
            fawn if j > 0 else skin,
            18,
        )
    for i in range(27):
        p = (
            q
            - 0.027 * outward
            + 0.039 * Z
            + rf(-0.122, 0.056) * right
            + rf(0.002, 0.106) * Z
        )
        tuft(
            p,
            0.139 * Y + 0.039 * s * X + 0.017 * Z,
            outward,
            0.026,
            mask,
            rng.choice([coat, fawn, pitch]),
            1,
        )
    for i in range(65):
        u = rf(0.311, 0.867)
        a = rf(-1.341, 0.086)
        p, n = face(u, a if s > 0 else pi - a)
        tuft(
            p,
            Y * rf(0.091, 0.197) - Z * rf(0.041, 0.17) + n * 0.026,
            n,
            0.029,
            mask,
            rng.choice([fawn, coat, coat, pitch]),
            1,
        )
    ear = V((s * 0.198, -1.121, 1.818))
    w = group(f"Ear.{s}")
    tip = ear + s * 0.214 * X + 0.294 * Z + 0.113 * Y

    def earflap(u, v):
        width = 0.132 * (1 - u**1.723)
        p = (
            ear.lerp(tip, u)
            + width * (2 * v - 1) * (s * X - 0.641 * Z)
            - 0.087 * F * (1 - u) * sin(pi * v)
        )
        return p, w, (u, v)

    grid(16, 13, earflap, skin, s < 0)
    for v in [0, 1]:
        tube(
            lambda t: earflap(t, v)[0],
            lambda t: 0.036 * (1 - t) + 0.004,
            w,
            pitch,
            18,
            7,
        )
        for i in range(14):
            p = earflap(i / 16, v)[0]
            tuft(
                p,
                0.083 * Z + 0.063 * s * X,
                F,
                0.018,
                w,
                rng.choice([coat, fawn, glaze]),
                1,
            )
for i in range(59):
    u = rf(0.197, 0.721)
    p, n = face(u, rf(1.178, 1.982))
    tuft(p, 0.141 * Y + 0.029 * Z, n, 0.027, mask, rng.choice([fawn, coat, glaze]), 1)
# Guard hairs lay flat on the forehead and turn down at the temples.
for i in range(227):
    u = rf(0.215, 0.857)
    a = rf(0.287, pi - 0.287)
    p, n = face(u, a)
    p += 0.003 * n
    q, nq = face(max(0, u - 0.112), a)
    tuft(
        p,
        q - p + n * rf(0.007, 0.024),
        n,
        rf(0.008, 0.021),
        mask,
        rng.choice([coat, coat, coat, fawn, pitch]),
        1,
    )
for s in sides:
    q = head + V((s * 0.27, -0.317, 0.052))
    outward = (s * 0.848 * X + 0.53 * F).normalized()
    right = Z.cross(outward)
    arc(
        [
            q - 0.059 * right + 0.013 * Z,
            q + 0.026 * Z + 0.043 * outward,
            q + 0.056 * right + 0.027 * Z,
        ],
        0.017,
        mask,
        coat,
        17,
    )
    arc(
        [
            q - 0.053 * right - 0.009 * Z,
            q - 0.024 * Z + 0.036 * outward,
            q + 0.063 * right - 0.011 * Z,
        ],
        0.012,
        mask,
        skin,
        17,
    )
    for i in range(53):
        u = rf(0.134, 0.379)
        a = rf(-1.047, 0.213)
        p, n = face(u, a if s > 0 else pi - a)
        tuft(
            p,
            Y * rf(0.081, 0.171) - Z * rf(0.039, 0.117) + n * 0.036,
            n,
            0.022,
            mask,
            rng.choice([fawn, coat, pitch]),
            1,
        )
    for i in range(31):
        p = V((s * rf(0.097, 0.167), rf(-1.782, -1.735), rf(1.322, 1.406)))
        arc(
            [
                p,
                p + 0.062 * s * X + 0.03 * F,
                p + 0.147 * s * X + rf(-0.08, 0.092) * Z + 0.036 * F,
            ],
            lambda t: 0.0034 * (1 - t),
            mask,
            rng.choice([pitch, coat, fawn]),
            6,
            3,
        )
# Each tusk is a hollow swept shell, open along the chute. The blue
# liquid, white foam and trailing drop belong to two distinct joints.
for s in sides:
    points = [
        V((s * x, y, z))
        for x, y, z in [
            (0.166, -1.62, 1.414),
            (0.263, -1.683, 1.257),
            (0.448, -1.739, 1.182),
            (0.687, -1.741, 1.201),
            (0.842, -1.747, 1.322),
            (0.899, -1.738, 1.515),
            (0.852, -1.697, 1.718),
            (0.779, -1.663, 1.812),
        ]
    ]

    def curve(t):
        return path(points, t)

    def section(t, a, frac=1):
        side = curve(min(1, t + 0.001)) - curve(max(0, t - 0.001))
        up = s * F.cross(side).normalized()
        r = h.smooth([0.09, 0.131, 0.116, 0.104, 0.088, 0.069, 0.034, 0.0009], t * 7)
        return curve(t) + r * frac * (F * cos(a) + up * sin(a))

    for inside in [False, True]:

        def cross(t, v):
            a = 0.836 + (tau - 0.836) * v
            p = section(
                t,
                a,
                (0.747 if inside else 1)
                * (
                    0.971
                    + 0.031 * sin(17 * a + 27 * t)
                    + 0.021 * sin(83 * t - 0.617 * a)
                ),
            )
            return p, mask, (t, v)

        grid(32, 14, cross, ice if not inside else glaze, (s > 0) != inside)
    for a in [0, 0.836]:

        def edge(t, v):
            return section(t, a, 0.747 + 0.254 * v), mask, (t, v)

        grid(32, 3, edge, ice, (a == 0) != (s > 0))
        tube(
            lambda t: section(t, a),
            lambda t: 0.006 * (1 - t) + 0.001,
            mask,
            frost,
            31,
            5,
        )
    for i in range(21):
        t = rf(0.084, 0.911)
        a = rf(0.858, 6.177)
        arc(
            [
                section(t, a),
                section(t + 0.014, a + 0.16),
                section(t + 0.038, a - 0.077),
                section(t + 0.061, a + 0.21),
            ],
            0.0023,
            mask,
            frost,
            7,
            4,
        )
    oval(points[0], 0.113 * X, 0.106 * Y, 0.136 * Z, skin, mask)
    w = group(f"Brine.{s}")

    def pool(t):
        return (
            section(0.169 + 0.404 * t, 0.414, 0.873)
            - Z * (0.036 * abs(t - 0.5))
            + 0.009 * Z * sin(t * 23)
        )

    tube(pool, lambda t: 0.029 * sin(pi * t) ** 0.549 + 0.001, w, brine, 29, 8)
    tube(
        lambda t: pool(t) + (0.022 + 0.004 * cos(t * 39)) * Z + 0.013 * F,
        0.004,
        w,
        white,
        28,
        5,
    )
    for i in range(14):
        p = pool(rf(0.074, 0.887)) + 0.022 * F + rf(0.006, 0.031) * Z
        bead(p, rf(0.002, 0.008), w, white)
    p = pool(0.517)
    w = group(f"Drop.{s}")
    arc(
        [p, p + 0.036 * F - 0.064 * Z, p + 0.014 * F - 0.154 * Z],
        lambda t: 0.012 - 0.009 * t,
        w,
        brine,
        14,
        6,
    )
    oval(p + 0.014 * F - 0.174 * Z, 0.012 * X, 0.012 * Y, 0.026 * Z, brine, w, 9, 7)
    bead(p + 0.027 * F - 0.171 * Z, 0.004, w, white)
h.finish("Sleet Tusker • Stillwater")
counts = dict(Idle=124, Move=36, Attack=97, Hit=31, Victory=112, Yield=79)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    gait = float(name == "Move")
    paw = cue(0, 13, 16, 29)
    left = cue(3, 12, 32, 39)
    right = cue(33, 42, 57, 65)
    charge = cue(13, 32, 34, 49)
    gather = cue(32, 43, 45, 57)
    toss = cue(44, 57, 59, 84)
    settle = cue(58, 72, 76, 95)
    recoil = beat("Hit", 0, 0.172, 0.204, 0.67)
    shake = beat("Hit", 0.16, 0.447, 0.504, 0.92)
    trumpet = beat("Victory", 0.054, 0.339, 0.481, 0.767)
    grunt = beat("Victory", 0.439, 0.603, 0.704, 0.946)
    fold = beat("Yield", 0, 0.584)
    bow = beat("Yield", 0.217, 0.948)
    pulse = sin(p)
    shift = V(
        (
            0.019 * pulse
            + 0.046 * gait * cos(p)
            - 0.036 * paw
            + 0.078 * charge
            - 0.059 * gather
            - 0.093 * toss
            + 0.117 * recoil
            - 0.051 * fold,
            0.037 * pulse
            - 0.076 * gait
            + 0.084 * paw
            - 0.289 * charge
            - 0.174 * gather
            - 0.425 * toss
            - 0.044 * settle
            + 0.132 * recoil
            - 0.099 * trumpet
            + 0.053 * bow,
            -0.042
            + 0.019 * pulse
            - 0.069 * gait
            + 0.056 * gait * cos(p * 2)
            - 0.043 * paw
            - 0.095 * charge
            - 0.151 * gather
            - 0.061 * toss
            - 0.083 * settle
            - 0.089 * recoil
            - 0.213 * fold,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b) in legs.items():
        s = 1 if a.x > 0 else -1
        fore = n.startswith("Fore")
        phase = p + pi * ((s < 0) == fore)
        lead = (s < 0) == fore
        stride = cue(12, 22, 65, 76) if lead else cue(22, 32, 76, 92)
        target = (
            b + (0.273 * cos(phase) * F + 0.137 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += stride * (0.377 * F + 0.054 * s * X) + 0.146 * sin(pi * stride) * Z
        if n == "Fore.-1":
            target += cue(0, 10, 14, 21) * (0.067 * F + 0.083 * Z)
        top, bottom, slide = solve(
            a, k, b, a + shift, target, (Y if fore else 0.741 * Y) + 0.279 * s * X
        )
        key(n, top, slide)
        key(n + ".Cannon", top.inverted() @ bottom)
        key(n + ".Hoof", bottom.inverted())
    key(
        "Chest",
        Q(
            Z,
            0.027 * pulse
            + 0.071 * gait * cos(p)
            - 0.127 * paw
            + 0.151 * charge
            + 0.119 * gather
            - 0.162 * toss
            + 0.165 * recoil,
        )
        @ Q(
            X,
            0.031 * pulse
            - 0.047 * gait * sin(p * 2)
            + 0.104 * paw
            + 0.116 * charge
            + 0.117 * gather
            - 0.083 * toss
            - 0.086 * trumpet
            + 0.131 * fold,
        ),
    )
    key(
        "Neck",
        Q(
            Z,
            0.067 * pulse
            - 0.048 * gait * sin(p)
            - 0.209 * paw
            + 0.231 * charge
            + 0.244 * gather
            - 0.206 * toss
            + 0.218 * shake
            - 0.157 * trumpet,
        )
        @ Q(
            X,
            0.049 * sin(2 * p)
            + 0.104 * paw
            + 0.102 * charge
            + 0.153 * gather
            - 0.174 * toss
            + 0.124 * settle
            - 0.128 * recoil
            - 0.239 * trumpet
            + 0.203 * bow,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.034 * pulse
            + 0.047 * gait * sin(p)
            + 0.156 * paw
            - 0.189 * charge
            - 0.228 * gather
            + 0.218 * toss
            + 0.227 * recoil
            - 0.191 * shake
            + 0.113 * trumpet
            + 0.278 * bow,
        )
        @ Q(
            Z,
            0.059 * sin(2 * p)
            - 0.155 * paw
            + 0.156 * charge
            + 0.083 * gather
            - 0.146 * toss
            - 0.267 * recoil
            + 0.141 * grunt,
        )
        @ Q(
            X,
            0.028 * pulse
            + 0.077 * gait * cos(p * 2)
            + 0.188 * paw
            - 0.113 * charge
            + 0.11 * gather
            - 0.238 * toss
            + 0.069 * settle
            - 0.114 * recoil
            - 0.217 * trumpet
            + 0.186 * grunt
            + 0.213 * bow,
        ),
    )
    key(
        "Muzzle",
        Q(
            X,
            0.041
            + 0.041 * pulse
            + 0.134 * gait * abs(sin(p))
            + 0.172 * paw
            + 0.231 * charge
            + 0.16 * toss
            + 0.201 * recoil
            + 0.411 * trumpet
            + 0.176 * grunt
            + 0.061 * bow,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.273 * sin(2 * p)
            + 0.332 * gait * cos(p)
            + 0.266 * charge
            - 0.459 * toss
            - 0.391 * recoil
            + 0.318 * trumpet,
        )
        @ Q(
            X,
            0.151 * pulse
            + 0.266 * gait
            + 0.211 * paw
            + 0.351 * toss
            + 0.312 * recoil
            + 0.613 * trumpet
            - 0.267 * bow,
        ),
    )
    key(
        "Brush",
        Q(
            X,
            0.317 * sin(2 * p + 0.576)
            + 0.216 * gait * cos(p)
            + 0.391 * charge
            - 0.221 * settle
            + 0.719 * trumpet
            - 0.332 * fold,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.154 * sin(3 * p + s)
                    + 0.193 * gait
                    + 0.327 * paw
                    + 0.546 * charge
                    + 0.527 * toss
                    + 0.756 * recoil
                    - 0.178 * trumpet
                    + 0.682 * bow
                ),
            )
            @ Q(
                X,
                -0.168 * pulse
                - 0.459 * gait
                - 0.511 * charge
                - 0.602 * toss
                - 0.213 * recoil
                + 0.286 * grunt,
            ),
        )
        # The still side leads the swing. Its flow and drop stop in
        # tusk space while the opposite trough continues to surge.
        flow = 1 - (left if s < 0 else right)
        wave = sin(4 * p + 0.917 * s)
        key(
            f"Brine.{s}",
            Q(Y, flow * s * 0.084 * wave),
            flow * (s * 0.025 * X * wave + 0.008 * Z * cos(4 * p + s)),
        )
        key(
            f"Drop.{s}",
            Q(X, 0.133 * flow * sin(4 * p + s)),
            Z * 0.017 * flow * sin(4 * p - s),
        )


bake(rig, tuple(counts.values()), pose)
