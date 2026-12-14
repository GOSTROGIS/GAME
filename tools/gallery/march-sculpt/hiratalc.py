"""Hira Talc • Court of Hide and Horn. Blender 4.3 -- hira_talc/model.glb.
Original construction. All surface maps and the complete skeleton are authored here.
"""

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
rng = random.Random(72041)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Hira Talc", bpy.data.armatures.new("Court of Hide and Horn")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, -0.018, 0.964)
chest = p(0, 0.021, 1.183)
head = p(0.009, 0.131, 1.667)
jaw = head + p(0, 0.127, -0.061)
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.132 * Z, "Chest")
joint("Jaw", jaw, jaw + 0.092 * F - 0.053 * Z, "Head")
legs = {}
arms = {}
for s in sides:
    a = p(0.092 * s, -0.005, 0.923)
    k = p(0.123 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.141 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.213 * s, 0.048, 1.441)
    k = p(s * 0.354, 0.154, 1.223 + 0.062 * s)
    b = p(0.387 * s, 0.364, 1.292 + 0.157 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}",
        head + p(s * 0.062, 0.136, 0.018),
        head + p(s * 0.062, 0.199, 0.018),
        "Head",
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    u = head + p(s * 0.131, -0.017, 0.037)
    joint(f"Ear.{s}", u, u + s * 0.068 * X + 0.065 * Z, "Head")
tail = [
    p(0, -0.162, 0.885),
    p(-0.159, -0.392, 0.728),
    p(-0.367, -0.401, 0.539),
    p(-0.452, -0.349, 0.307),
    p(-0.588, -0.234, 0.232),
    p(-0.687, -0.119, 0.359),
    p(-0.666, 0.009, 0.456),
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{i}", a, b, "Root" if not i else f"Tail.{i-1}")
for s, n in zip(sides, ["Silk", "Penny"]):
    b = arms[s][2]
    joint(n, b, b + 0.102 * F, f"Hand.{s}")
for i in range(7):
    u = arms[-1][2] + p(-0.053, 0.039, -0.118 * i)
    joint(f"Fall.{i}", u, u - 0.118 * Z, "Silk" if not i else f"Fall.{i-1}")
for i in sides:
    u = p(0.047 * i, 0.312, 1.215)
    joint(f"Trace.{i}", u, u + 0.086 * F, "Root")
joint("Locket", head - 0.185 * X, head - 0.185 * X - 0.062 * Z, "Head")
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
        sz = 256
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
            np.array([0.305, 0.076, 0.017])
            if metal
            else (
                np.array([0.169, 0.069, 0.035])
                if rough > 0.7
                else np.array([0.262, 0.121, 0.068])
            )
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + (0.056 if name == "Ash pallor" else 0.164) * f[:, :, None])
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


h.front = iron = patina(
    "Mottled wrought iron", (0.059, 0.051, 0.048), 0.448, 0.697, 0.73
)
rust = patina("Red scale", (0.153, 0.052, 0.016), 0.582, 0.52, 0.71)
brass = patina("Hammered brass", (0.384, 0.162, 0.036), 0.328, 0.674, 0.39)
bright = patina("Scraped nickel", (0.362, 0.296, 0.232), 0.282, 0.71)
steel = patina("Steel", (0.118, 0.107, 0.089), 0.38, 0.634)
pitch = patina("Black pitch", (0.006, 0.004, 0.003), 0.31)
wool = patina("Sooted wool", (0.027, 0.027, 0.023), 0.867, 0, 0.091)
hide = patina("Rendered hide", (0.078, 0.027, 0.011), 0.73, 0, 0.397)
strap = patina("Black strap", (0.018, 0.011, 0.008), 0.507)
skin = patina("Ash pallor", (0.292, 0.151, 0.108), 0.628, 0, 0.149)
raw = patina("Inflamed graft", (0.191, 0.042, 0.026), 0.55, 0, 0.227)
blood = patina("Dried blood", (0.089, 0.008, 0.004), 0.428)
scar = patina("Keloid", (0.343, 0.113, 0.066), 0.71)
enamel = patina("Rotten ivory", (0.493, 0.334, 0.192), 0.517)
fire = patina("Flue heat", (0.976, 0.137, 0.009), 0.261, 0.093, glow=1.7)
sun = patina("Molten gold", (1, 0.626, 0.111), 0.182, 0.061, glow=2.4)
glass = patina("Ox-blood crystal", (0.214, 0.022, 0.006), 0.194, 0.382, glow=0.633)
teal = patina("Oxide glass", (0.011, 0.105, 0.102), 0.191, 0.438, glow=0.479)
soot = patina("Charcoal", (0.016, 0.009, 0.006), 0.779)
body = group("Chest")
waist = group("Root")
mask = group("Head")
chin = group("Jaw")


def arc(points, r, w, m, n=12, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def stud(p, d, r, w, m=brass):
    post(p, p + d * r * 0.636, r, w, m, 6)
    bead(p + d * r * 0.69, r * 0.311, w, steel)


def flange(p, d, r, height, w, m=iron):
    a = d.orthogonal().normalized()
    b = d.cross(a)
    post(p, p + d * height, r, w, m, 30)
    for i in range(10):
        v = i * tau / 10
        stud(p + d * height + 0.835 * r * (a * cos(v) + b * sin(v)), d, r * 0.081, w)


def egg(o, x, y, z, w, m, k=16):
    oval(o, x * X, y * Y, z * Z, m, w, k, k // 2)


coal = patina("Sepia", (0.029, 0.012, 0.005), 0.721, 0, 0.128)
grizzle = patina("Dun", (0.338, 0.164, 0.063), 0.716, 0, 0.362)
silver = patina("Dawn", (0.512, 0.292, 0.138), 0.698, 0, 0.22)
cream = patina("Ear down", (0.742, 0.576, 0.366), 0.687, 0, 0.21)
nose = patina("Brick", (0.224, 0.052, 0.022), 0.364)
green = patina("Peridot", (0.17, 0.276, 0.028), 0.146, 0.082, glow=0.168)
white = patina("Sun fleck", (0.971, 0.847, 0.694), 0.197, glow=0.66)
sash = patina("Madder", (0.149, 0.026, 0.017), 0.69, 0, 0.48)


def tuft(a, b, r, w, m):
    tube(lambda t: a.lerp(b, t), lambda t: r * (1 - t) ** 1.36 + 0.00007, w, m, 4, 4)


def crown(t, v):
    a = tau * v
    z, x, y, d = profile(
        [
            (-0.144, 0.002, 0.001, 0.067),
            (-0.116, 0.109, 0.105, 0.045),
            (-0.067, 0.182, 0.152, 0.022),
            (-0.027, 0.193, 0.15, 0.017),
            (0.039, 0.171, 0.146, 0.007),
            (0.093, 0.161, 0.131, -0.002),
            (0.152, 0.138, 0.093, -0.02),
            (0.182, 0.001, 0.001, -0.021),
        ],
        t,
    )
    return head + p(x * sin(a), d + y * cos(a), z), mask, (v, t)


grid(46, 72, crown, grizzle)


def H(*args):
    return head + p(*args)


for i in range(2620):
    t, v = rf(0.13, 0.888), rf(-0.5, 0.5)
    u = crown(t, v)[0]
    if abs(v) < 0.106 and t < 0.61:
        continue
    a = v * tau
    shade = (
        coal
        if abs(v) < 0.278
        and (
            abs(t - 0.31 - 0.237 * abs(v)) < 0.026
            or abs(t - 0.44 - 0.253 * abs(v)) < 0.019
        )
        else rng.choice([grizzle, silver, grizzle, cream if t < 0.31 else grizzle])
    )
    tuft(u, u + p(0.033 * sin(a), 0.017 * cos(a) - 0.007, -0.02), 0.005, mask, shade)
egg(H(0, 0.171, -0.093), 0.073, 0.044, 0.042, chin, cream)
egg(H(0, 0.169, -0.077), 0.067, 0.044, 0.021, chin, coal)
egg(H(0, 0.149, -0.018), 0.041, 0.047, 0.074, mask, grizzle)
for s in sides:
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = tau * v
        r = (1 - t) ** 0.65
        return (
            H(
                s * (0.116 + 0.276 * t),
                -0.018 - 0.106 * t + 0.058 * r * cos(a) - 0.038 * r * cos(a) ** 5,
                0.029 + 0.098 * t * t + 0.112 * r * sin(a),
            ),
            w,
            (t, v),
        )

    grid(29, 43, ear, grizzle)
    for j in range(670):
        t, v = rf(0.014, 0.976), rf(-0.5, 0.5)
        u = ear(t, v)[0]
        tuft(
            u,
            u
            + p(
                s * rf(0.019, 0.042),
                0.017 * cos(tau * v),
                0.019 * sin(tau * v) + 0.037 * t - 0.014,
            ),
            0.006,
            w,
            (
                coal
                if t > 0.727
                else rng.choice(
                    [cream, silver, cream] if abs(v) < 0.246 else [grizzle, coal]
                )
            ),
        )
    u = ear(0.47, 0.75)[0]
    ring(u - 0.016 * Z, 0.017 * X, 0.026 * Z, 0.004, w, brass)
    eye = H(s * 0.07, 0.149, 0.022)

    def mark(x, z, d=0.0):
        return eye + p(s * x, d - 0.395 * x - 0.003 * (x / 0.046) ** 2, z + 0.328 * x)

    oval(
        eye,
        0.051 * (X + s * 0.395 * Y + s * 0.328 * Z),
        0.018 * Y,
        0.026 * Z,
        pitch,
        mask,
        29,
        17,
    )
    e = group(f"Eye.{s}")
    egg(mark(0, 0, 0.009), 0.027, 0.016, 0.024, e, green, 24)
    egg(mark(-0.003, 0, 0.024), 0.006, 0.003, 0.021, e, pitch)
    bead(mark(-0.011 * s, 0.007, 0.025), 0.0035, e, white)
    for j in sides:
        pts = [
            mark(x, 0.024 * j * (1 - (x / 0.046) ** 2), 0.013)
            for x in [-0.046, -0.024, 0, 0.025, 0.046]
        ]
        arc(
            pts, lambda t: 0.001 + 0.008 * sin(pi * t), mask, coal if j > 0 else grizzle
        )
    arc(
        [
            mark(-0.047, -0.011),
            mark(-0.02, 0.033),
            mark(0.046, 0.031),
            mark(0.086, 0.036, -0.042),
        ],
        lambda t: 0.015 * sin(pi * t) + 0.001,
        mask,
        silver,
    )
    for i in range(3):
        u = H(s * (0.011 + 0.027 * i), 0.152 - 0.006 * i, 0.061)
        arc(
            [u, u + p(0.006 * s, -0.001, 0.031), u + p(0.016 * s, -0.041, 0.077)],
            lambda t: 0.008 * sin(pi * t) + 0.001,
            mask,
            coal,
        )
    egg(H(s * 0.037, 0.178, -0.066), 0.053, 0.047, 0.039, mask, cream, 25)
    for j in range(13):
        u = H(s * rf(0.025, 0.069), 0.222, -0.068 + 0.004 * (j % 6))
        bead(u, 0.0025, mask, coal)
        if j % 2:
            arc(
                [
                    u,
                    u + p(s * 0.067, 0.025, 0.014),
                    u + p(s * 0.117, 0.044, 0.021),
                    u + p(s * rf(0.135, 0.203), 0.036, rf(-0.061, 0.049)),
                ],
                lambda t: 0.00127 - 0.001 * t,
                mask,
                enamel,
                13,
                4,
            )
    arc(
        [H(0, 0.228, -0.056), H(0.017 * s, 0.224, -0.036), H(0.024 * s, 0.218, -0.032)],
        0.009,
        mask,
        nose,
    )
    bead(H(0.015 * s, 0.235, -0.039), 0.005, mask, coal)
egg(H(0, 0.22, -0.036), 0.024, 0.011, 0.012, mask, nose)
egg(H(0, -0.036, 0.122), 0.169, 0.156, 0.084, mask, sash)
for j in range(3):
    ring(
        H(0, -0.019, 0.102 + 0.019 * j),
        0.168 * X + 0.023 * (-1) ** j * Z,
        0.156 * F - 0.007 * Z,
        0.017,
        mask,
        sash,
        52,
    )
for j in range(-6, 7):
    a = j * 0.221
    u = H(0.17 * sin(a), -0.017 + 0.177 * cos(a), 0.111 - 0.021 * abs(j / 6))
    post(u, u + F * 0.005, 0.011 + 0.006 * (j % 2), mask, brass)
    bead(u + 0.006 * F, 0.004, mask, bright)
w = group("Locket")
u = H(-0.185, 0.053, 0.028)
ring(u - 0.044 * Z, 0.024 * X, 0.049 * Z, 0.003, w, brass)
egg(u - 0.107 * Z, 0.018, 0.014, 0.032, w, bright)
night = patina("Peacock silk", (0.021, 0.095, 0.106), 0.482, 0.128, 0.475)
plum = patina("Selvedge", (0.023, 0.163, 0.191), 0.529, 0.104, 0.351)
hem = patina("Saffron", (0.451, 0.183, 0.028), 0.626, 0, 0.342)


def dress(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.667, 0.352, 0.281, -0.028),
            (0.785, 0.334, 0.247, -0.005),
            (0.914, 0.269, 0.214, 0.003),
            (1.065, 0.222, 0.19, 0.023),
            (1.225, 0.249, 0.207, 0.033),
            (1.413, 0.231, 0.177, 0.051),
            (1.477, 0.211, 0.132, 0.061),
            (1.531, 0.112, 0.106, 0.094),
        ],
        t,
    )
    f = (0.008 + 0.011 * (1 - t)) * sin(17 * a + 9 * t) + 0.007 * cos(33 * a + 5 * t)
    z += (0.017 * cos(7 * a) + 0.141 * cos(a) + 0.019 * cos(3 * a)) * (1 - t) ** 6
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 1 - ease(t * 3.5))
        if t < 0.31
        else mix("Root", "Chest", ease((t - 0.31) * 2.23))
    )
    return p((r + f) * sin(a), o + (d + f) * cos(a), z), w, (v, t)


grid(58, 143, dress, night)
for j in [0, 1, 2]:
    grid(
        3,
        143,
        lambda t, v: dress(0.014 + 0.019 * j + 0.009 * t, v),
        plum if j % 2 else brass,
    )
for j in range(26):
    for side in sides:
        pts = []
        for i in range(12):
            u, w, _ = dress(
                0.064 + i * 0.017, (j + side * 0.216 * sin(pi * i / 11)) / 26
            )
            pts.append(u + 0.009 * (u - root).normalized())
        arc(pts, 0.0026, w, brass)
arc([chest + 0.163 * Z, head - 0.119 * Z, head], 0.108, body, grizzle, 18, 17)
for i in range(3):
    ring(
        p(0, 0.012, 0.957 + 0.026 * i),
        0.277 * X,
        0.224 * Y,
        0.02,
        waist,
        strap if i != 1 else hide,
        58,
        7,
    )
for s in sides:
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]

    def breech(t, v):
        ang = v * tau + 1.52 * t
        r = 0.103 + 0.04 * sin(t * pi) + 0.009 * sin(ang * 15 + 23 * t)
        return a.lerp(k, t) + r * (X * cos(ang) + Y * sin(ang)), thigh, (t, v)

    for i in range(18):
        grid(32, 7, lambda t, v: breech(t, (v + i) / 18), hide if i % 2 else enamel)
    egg(k, 0.11, 0.106, 0.103, shin, hide)
    arc([k, b], lambda t: 0.092 + 0.013 * sin(27 * t) - 0.028 * t, shin, sash, 31, 16)
    for j in range(5):
        u = k.lerp(b, 0.189 + 0.162 * j)
        ring(
            u,
            (0.094 - 0.005 * j) * X,
            (0.094 - 0.005 * j) * Y + 0.018 * (-1) ** j * Z,
            0.014,
            shin,
            strap,
            24,
        )
        for l in sides:
            bead(u + p(0.06 * l, 0.074, -0.017), 0.014, shin, brass)
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.089, 0.158, 0.071, shoe, hide, 22)
    egg(o - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    arc(
        [
            o + 0.09 * F,
            o + p(0, 0.181, -0.017),
            o + p(0, 0.223, 0.058),
            o + p(0, 0.201, 0.09),
            o + p(0, 0.186, 0.069),
        ],
        lambda t: 0.057 * (1 - t) ** 2 + 0.006,
        shoe,
        hide,
        26,
        13,
    )
    bead(o + p(0, 0.186, 0.069), 0.012, shoe, brass)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    egg(a, 0.094, 0.107, 0.093, arm, night)
    egg(k, 0.088, 0.091, 0.092, arm, night)
    for u, v, w in [(a, k, arm), (k, b, low)]:
        d = (v - u).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)

        def sleeve(t, c):
            ang = c * tau + 0.56 * t
            r = (
                0.089
                + 0.059 * sin(pi * t)
                + 0.014 * sin(ang * 11)
                - 0.035 * t * (w == low)
            )
            return u.lerp(v, t) + r * (x * cos(ang) + y * sin(ang)), w, (t, c)

        for j in range(10):
            grid(20, 9, lambda t, c: sleeve(t, (j + 0.8 * c) / 10), night)
            grid(20, 4, lambda t, c: sleeve(t, (j + 0.8 + 0.2 * c) / 10), hem)
        for i in range(3):
            ring(
                v - i * 0.011 * d,
                x * (0.096 - 0.03 * (w == low)),
                y * (0.096 - 0.03 * (w == low)),
                0.009,
                w,
                brass if i == 1 else plum,
            )
    egg(b + 0.042 * F, 0.051, 0.078, 0.056, hand, coal)
    for j in range(4):
        u = b + p(s * 0.021, 0.076, (1.5 - j) * 0.024)
        v = u + p(-0.059 * s, 0.054, 0)
        arc(
            [u, u + p(0.017 * s, 0.038, 0.002), u + p(-0.021 * s, 0.068, 0), v],
            0.014,
            hand,
            coal,
            14,
            8,
        )
        post(v, v + p(-s * 0.012, -0.01, 0.001), 0.007, hand, enamel, 6, 0.001)
    arc(
        [
            b + 0.047 * F,
            b + p(-s * 0.053, 0.064, 0.032),
            b + p(-s * 0.04, 0.106, 0.064),
        ],
        0.018,
        hand,
        coal,
        14,
        8,
    )
for i in range(6):
    a, b = tail[i : i + 2]
    w = group(f"Tail.{i}")
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    arc([a, b], lambda t: 0.048 + 0.006 * sin(pi * (i + t) / 6), w, grizzle, 14, 19)
    for j in range(278):
        ang = rf(0, tau)
        t = rf(0, 1)
        n = x * sin(ang) + y * cos(ang)
        u = a.lerp(b, t) + (0.039 + 0.006 * sin(pi * (i + t) / 6)) * n
        m = coal if t > 0.621 or i == 5 else rng.choice([silver, cream, grizzle])
        tuft(u, u + rf(0.024, 0.041) * n + d * rf(0.022, 0.047), 0.013, w, m)
lake = patina("Quicksilver", (0.211, 0.299, 0.327), 0.116, 0.719, 0.187, glow=0.193)
ghost = patina("Lost soles", (0.031, 0.209, 0.234), 0.21, 0.158, glow=0.516)
mirror = p(0, 0.246, 1.265)
egg(mirror, 0.188, 0.04, 0.188, body, lake, 48)
for j in range(3):
    r = 0.176 + j * 0.009
    ring(mirror + 0.013 * F, r * X, r * Z, 0.006, body, brass if j != 1 else bright, 61)
for j in range(28):
    a = tau * j / 28
    u = X * sin(a) + Z * cos(a)
    v = X * cos(a) - Z * sin(a)
    bead(mirror + 0.186 * u + 0.019 * F, 0.008, body, brass)
    if j % 2:
        o = mirror + 0.194 * u
        arc([o - 0.016 * v, o + 0.027 * u, o + 0.016 * v], 0.003, body, brass)
for i in range(23):
    z = rf(-0.118, -0.077)
    u = mirror + p(rf(-0.087, 0.074), 0.043, z)
    post(u, u + X * rf(0.012, 0.035), 0.0015, body, white, 4)
for s in sides:
    u = p(0.047 * s, 0.312, 1.215)
    arc(
        [u, u + p(0.007 * s, 0.001, 0.086), u + p(0.005 * s, -0.034, 0.208)],
        lambda t: 0.019 + 0.012 * t,
        body,
        wool,
        14,
        10,
    )

    def shoe(o, w, r, m, trim):
        egg(o, 0.027 * r, 0.021 * r, 0.047 * r, w, m)
        egg(o + p(0.012 * s, 0.002, -0.029) * r, 0.042 * r, 0.025 * r, 0.019 * r, w, m)
        for i in range(3):
            ring(
                o + Z * (i * 0.019 * r),
                X * 0.029 * r,
                Y * 0.023 * r,
                0.003 * r,
                w,
                trim,
                16,
            )
        arc(
            [
                o + p(0.021 * s, 0, -0.036) * r,
                o + p(0.054 * s, 0, -0.035) * r,
                o + p(0.069 * s, 0, -0.008) * r,
            ],
            lambda t: r * (0.016 - 0.014 * t),
            w,
            m,
        )

    shoe(u, body, 1, hide, brass)
    shoe(u, group(f"Trace.{s}"), 3.08, ghost, lake)
    u = p(0.231 * s, 0.131, 0.918)
    arc(
        [u, u + p(0.055 * s, 0.007, -0.098), u + p(0.053 * s, 0.023, -0.16)],
        0.014,
        waist,
        strap,
    )
    egg(
        u + p(0.058 * s, 0.02, -0.146),
        0.055,
        0.051,
        0.079,
        waist,
        brass if s < 0 else hide,
    )
    ring(u + p(0.058 * s, 0.02, -0.097), 0.046 * X, 0.043 * Y, 0.009, waist, bright)
u = arms[1][2] + p(-0.037, 0.126, 0.094)
w = group("Penny")
post(u, u + F * 0.009, 0.041, w, brass, 39)
ring(u + 0.011 * F, 0.035 * X, 0.035 * Z, 0.0025, w, bright)
for i in range(6):
    a = tau * i / 6
    post(
        u + 0.011 * F,
        u + 0.011 * F + 0.023 * (sin(a) * X + cos(a) * Z),
        0.003,
        w,
        bright,
    )
b = arms[-1][2]
arc(
    [
        b + 0.105 * F,
        b + p(0, 0.116, 0.082),
        b + p(-0.071, 0.053, 0.084),
        b + p(-0.053, 0.039, 0),
    ],
    0.031,
    group("Silk"),
    plum,
    15,
    11,
)


def cloth(t, v):
    x = (v - 0.5) * (0.099 + 0.134 * t)
    w = mix(f"Fall.{min(6,int(t*7))}", f"Fall.{min(6,int(t*7)+1)}", ease(t * 7 % 1))
    return (
        b
        + p(
            x - 0.053 - 0.053 * sin(pi * t),
            0.039 + 0.029 * sin(18 * v + 10 * t) + 0.052 * sin(7 * t),
            -0.826 * t + 0.031 * sin(v * 9) * t**6,
        ),
        w,
        (v, t),
    )


grid(67, 31, cloth, plum)
for j in [0, 1]:
    grid(67, 4, lambda t, v: cloth(t, abs(j - 0.028 * v)), brass)
for i in range(7):
    u, w, _ = cloth(0.063 + 0.139 * i, 0.4 + 0.211 * sin(4 * i))
    for j, m in enumerate([brass, night, teal]):
        egg(
            u + (0.007 + 0.004 * j) * F,
            0.023 - 0.006 * j,
            0.004,
            0.032 - 0.008 * j,
            w,
            m,
        )
h.finish("The price of looking")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.222, 0.247, 0.351)
    pour = beat("Attack", 0.234, 0.424, 0.535, 0.853)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    shift = p(
        0.029 * walk * sin(q),
        0.098 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.106 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.098 * pour - 0.27 * count + 0.171 * recoil) @ Q(
        X, -0.183 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.207 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, -0.017 + 0.044 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
    )
    key("Jaw", Q(X, -0.037 * sin(q) - 0.081 * count - 0.045 * win - 0.304 * pour))
    for s, (a, k, b) in legs.items():
        phase = q + pi * (s < 0)
        target = (
            b
            + Y * 0.182 * walk * cos(phase)
            + 0.111 * Z * walk * max(0, sin(phase)) ** 2
        )
        top, low, extra = solve(a, k, b, a + shift, target, F + 0.186 * s * X)
        key(f"Thigh.{s}", top, extra)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Coat.{s}",
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.318 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(
            f"Ear.{s}",
            Q(Y, 0.112 * sin(3 * q + s) + s * 0.361 * recoil)
            @ Q(X, -0.27 * pour + 0.207 * count),
        )
    key("Locket", Q(X, 0.229 * cos(q) - 0.423 * pour) @ Q(Y, 0.173 * sin(2 * q)))
    for i in range(6):
        key(
            f"Tail.{i}",
            Q(Z, 0.144 * sin(q - i * 0.71) + 0.124 * count - 0.163 * pour)
            @ Q(X, 0.051 * cos(q - 0.55 * i) + 0.072 * fall)
            @ Q(Y, 0.052 * walk + 0.099 * fall),
        )
    for s, (a, k, b) in arms.items():
        change = p(
            0.037 * s * sin(q) + s * 0.081 * pour,
            0.022 * cos(q) - 0.111 * pour,
            0.027 * sin(q + s) + 0.062 * walk * cos(q) - 0.136 * fall,
        )
        change += (
            p(-0.272, 0.058, 0.116) * count + p(0.078, -0.032, 0.155) * win
            if s > 0
            else p(0.281, 0.083, 0.152) * count + p(-0.128, 0.042, 0.32) * win
        )
        dest = b + change
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(
            f"Hand.{s}",
            Q(Z, 0.134 * sin(q) + 0.287 * s * count - 0.163 * s * pour)
            @ Q(X, 0.069 * cos(q) - 0.236 * win),
            dest - b,
        )
    for i in range(7):
        key(
            f"Fall.{i}",
            Q(Y, 0.072 * cos(q - 0.63 * i) + 0.037 * pour + 0.025 * count)
            @ Q(X, -0.051 * sin(q - 0.51 * i) - 0.092 * pour),
        )
    for i, s in enumerate(sides):
        step = 0.438 + 0.123 * i
        reach = beat("Attack", step - 0.187, step, step + 0.007, step + 0.188)
        life = beat("Attack", step - 0.191, step - 0.13, step + 0.023, step + 0.073)
        key(
            f"Trace.{s}",
            Q(X, -0.466 * reach + 0.171 * cos(q)),
            p(
                s * 0.073 * reach,
                reach * (1.829 + i * 0.316),
                -0.298 * reach + 0.247 * sin(pi * reach),
            ),
        )
        foot = rig.pose.bones[f"Trace.{s}"]
        foot.scale = (0.001 + life,) * 3
        foot.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
