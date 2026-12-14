"""Tavia Rindle • Court of Hide and Horn. Blender 4.3 -- tavia_rindle/model.glb.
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
rng = random.Random(66219)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Tavia Rindle", bpy.data.armatures.new("Court of Hide and Horn")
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
    k = p(s * 0.373, 0.166, 1.29)
    b = p(0.342 * s, 0.466, 1.098)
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
    u = head + p(s * 0.116, -0.017, 0.117)
    joint(f"Ear.{s}", u, u + s * 0.068 * X + 0.065 * Z, "Head")
stack = p(0, 0.467, 1.069)
joint("Basin", stack, stack + 0.196 * F, "Root")
joint("Foam", stack, stack + 0.13 * X, "Basin")
for i in range(4):
    a = (i + 0.33) * tau / 4
    u = stack + p(0.197 * cos(a), 0.106 * sin(a), 0.002)
    joint(f"Shoe.{i}", u, u + 0.072 * F, "Foam")
for i in range(6):
    u = stack + p(0.226 * cos(i), 0.202, 0.017 * sin(i))
    joint(f"Spill.{i}", u, u + 0.097 * F, "Basin")
tail = [
    p(-0.024, -0.123, 0.905),
    p(-0.139, -0.412, 0.783),
    p(-0.382, -0.554, 0.87),
    p(-0.546, -0.512, 1.125),
    p(-0.59, -0.377, 1.34),
    p(-0.543, -0.326, 1.543),
    p(-0.426, -0.272, 1.613),
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{i}", a, b, "Root" if not i else f"Tail.{i-1}")
for n, u in [("Brush", p(-0.303, 0.198, 0.915)), ("Doll", p(-0.21, 0.249, 0.867))]:
    joint(n, u, u - 0.211 * Z, "Root")
u = head + p(-0.069, 0.17, 0.009)
joint("Tear", u, u - 0.086 * Z, "Head")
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


coal = patina("Raccoon mask", (0.014, 0.011, 0.011), 0.687, 0, 0.281)
grizzle = patina("Iron grey", (0.125, 0.103, 0.084), 0.719, 0, 0.368)
silver = patina("Rain on guard hair", (0.266, 0.221, 0.182), 0.691, 0, 0.261)
cream = patina("Ivory fleece", (0.46, 0.385, 0.308), 0.739, 0, 0.163)
nose = patina("Wet muzzle", (0.016, 0.009, 0.007), 0.24, 0, 0.23)
amber = patina("Auburn", (0.163, 0.047, 0.006), 0.163, 0.28, 0.12)
drip = patina("Falling water", (0.057, 0.209, 0.237), 0.138, 0.54, 0, 0.269)
catch = patina("Window", (0.684, 0.816, 0.77), 0.1, 0.294, 0, 0.787)
pelt = [coal, grizzle, silver, grizzle]


def tuft(a, b, r, w, m):
    x = (b - a).normalized()
    y = x.orthogonal().normalized()
    z = x.cross(y)
    tube(lambda t: a.lerp(b, t), lambda t: r * (1 - t) ** 1.36 + 0.00007, w, m, 4, 4)


def crown(t, v):
    a = tau * v
    z, x, y, d = profile(
        [
            (-0.144, 0.002, 0.001, 0.067),
            (-0.115, 0.121, 0.122, 0.023),
            (-0.07, 0.194, 0.166, 0.022),
            (-0.025, 0.183, 0.158, 0.014),
            (0.021, 0.161, 0.146, 0.003),
            (0.081, 0.151, 0.144, -0.012),
            (0.147, 0.107, 0.111, -0.02),
            (0.185, 0.001, 0.001, -0.017),
        ],
        t,
    )
    return head + p(x * sin(a), d + y * cos(a), z), mask, (v, t)


grid(42, 66, crown, grizzle)
for i in range(1570):
    v = rf(-0.5, 0.5)
    t = rf(0.105, 0.953)
    u = crown(t, v)[0]
    a = tau * v
    back = 1 if v > 0 else -1
    w = v + back * rf(0.045, 0.094)
    trend = rf(-0.097, -0.041) if t < 0.57 else rf(-0.087, 0.009)
    h0 = rf(0.002, 0.009)

    def flow(q):
        u0 = crown(t + trend * q, v + (w - v) * q)[0]
        return u0 + (u0 - head).normalized() * (h0 * (0.24 + 1.65 * q))

    tube(flow, lambda q: 0.0046 * (1 - q) + 0.0002, mask, rng.choice(pelt), 6, 4)
egg(head + p(0, 0.144, -0.089), 0.081, 0.102, 0.043, chin, cream, 24)
egg(head + p(0, 0.184, -0.066), 0.074, 0.082, 0.023, chin, pitch, 23)
egg(head + p(0, 0.16, -0.012), 0.058, 0.091, 0.068, mask, grizzle, 24)
for s in sides:
    u = head + p(s * 0.042, 0.202, -0.038)
    egg(u, 0.058, 0.073, 0.047, mask, silver, 28)
    for i in range(53):
        a = u + p(s * rf(0.013, 0.046), rf(0.037, 0.061), rf(-0.026, 0.026))
        tuft(
            a - 0.011 * F,
            a + p(0.013 * s, 0.004, -0.004),
            0.004,
            mask,
            cream if i % 3 else silver,
        )
    for i in range(14):
        a = u + p(s * rf(0.012, 0.047), 0.053, rf(-0.019, 0.019))
        bead(a, 0.0024, mask, coal)
        arc(
            [
                a,
                a + p(0.055 * s, 0.039, 0.008),
                a + p(0.124 * s, 0.052, rf(-0.093, 0.036)),
            ],
            lambda t: 0.0013 * (1 - 0.87 * t),
            mask,
            cream,
            14,
            4,
        )
    a = head + p(s * 0.082, 0.114, 0.016)
    oval(a, p(s * 0.091, -0.044, -0.032), 0.033 * F, 0.046 * Z, coal, mask, 29, 15)
    for i in range(82):
        v = rf(0, 1)
        a = head + p(
            s * (0.036 + 0.117 * v), 0.148 - 0.073 * v**1.67, 0.047 - 0.044 * v
        )
        tuft(a, a + p(0.051 * s, -0.031, -0.034 + rf(-0.032, 0.016)), 0.009, mask, coal)
        tuft(
            a + 0.006 * Z,
            a + p(0.036 * s, -0.024, 0.022 + rf(-0.021, 0.004)),
            0.006,
            mask,
            cream if i % 2 else silver,
        )
    u = head + p(s * 0.062, 0.152, 0.027)
    w = group(f"Eye.{s}")
    egg(u, 0.03, 0.026, 0.03, w, pitch, 26)
    egg(u + p(-s * 0.003, 0.021, 0.001), 0.02, 0.008, 0.021, w, amber, 22)
    egg(u + p(-s * 0.003, 0.027, 0.001), 0.014, 0.004, 0.016, w, pitch, 22)
    egg(u + p(-0.008, 0.031, 0.009), 0.004, 0.002, 0.004, w, catch)
    for j in sides:
        arc(
            [
                u + p(-0.029 * s, 0.011, -0.007),
                u + p(-0.007 * s, 0.019, 0.022 * j),
                u + p(s * 0.029, 0.009, 0.004),
            ],
            0.005,
            mask,
            nose,
            21,
            6,
        )
    w = group(f"Ear.{s}")
    e = head + p(0.151 * s, -0.017, 0.154)
    egg(e, 0.067, 0.035, 0.067, w, coal, 24)
    egg(e + 0.027 * F, 0.048, 0.014, 0.052, w, hide, 20)
    for i in range(118):
        t = tau * i / 118
        if s < 0 and 1.92 < t < 2.33:
            continue
        d = p(s * cos(t), 0, sin(t))
        u = e + d * 0.052 + 0.024 * F
        tuft(
            u - 0.018 * d,
            u + d * rf(0.008, 0.02) + 0.008 * F,
            0.006,
            w,
            silver if i % 3 else grizzle,
        )
    for i in range(12):
        t = rf(0.2, 2.86)
        tuft(
            e + p(0.066 * s * cos(t), 0.039, 0.049 * sin(t)),
            e + p(0.026 * s, 0.041, 0.038),
            0.002,
            w,
            grizzle,
        )
a = head + p(0, 0.262, -0.006)
egg(a, 0.045, 0.029, 0.032, mask, nose, 32)
egg(a - 0.018 * Z, 0.026, 0.023, 0.023, mask, nose)
for s in sides:
    u = a + p(0.024 * s, 0.022, -0.001)
    egg(u, 0.011, 0.006, 0.009, mask, pitch)
    arc([u - 0.007 * X, u + 0.009 * Z + 0.004 * F, u + 0.008 * X], 0.002, mask, grizzle)
u = rig.data.bones["Tear"].head_local
arc(
    [
        u,
        u + p(-0.025, -0.004, -0.023),
        u + p(-0.043, -0.039, -0.058),
        u + p(-0.053, -0.041, -0.116),
    ],
    0.0017,
    mask,
    drip,
    17,
    5,
)
egg(u + p(-0.053, -0.041, -0.117), 0.005, 0.005, 0.014, group("Tear"), drip)
night = patina("Orchid smock", (0.112, 0.048, 0.107), 0.78, 0, 0.34)
plum = patina("Bruised satin", (0.187, 0.086, 0.145), 0.73, 0, 0.41)
apron = patina("Oilskin", (0.049, 0.023, 0.013), 0.46, 0, 0.33)
hem = patina("Worsted", (0.257, 0.154, 0.096), 0.68, 0, 0.221)


def dress(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.32, 0.403, 0.325, 0.013),
            (0.637, 0.382, 0.309, -0.02),
            (0.882, 0.321, 0.243, 0.018),
            (1.065, 0.234, 0.211, 0.023),
            (1.225, 0.268, 0.227, 0.033),
            (1.413, 0.246, 0.187, 0.051),
            (1.477, 0.211, 0.132, 0.061),
            (1.531, 0.112, 0.106, 0.094),
        ],
        t,
    )
    f = (0.011 + 0.013 * (1 - t)) * sin(17 * a + 9 * t) + 0.009 * cos(33 * a + 5 * t)
    z += (0.031 * cos(7 * a) + 0.018 * sin(29 * a) + 0.05 * cos(a)) * (1 - t) ** 6
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 1 - ease(t * 2.94))
        if t < 0.36
        else mix("Root", "Chest", ease((t - 0.36) * 2.23))
    )
    return p((r + f) * sin(a), o + (d + f) * cos(a), z), w, (v, t)


grid(68, 139, dress, night)
for j in [0, 1, 2]:
    grid(
        3,
        139,
        lambda t, v: dress(0.014 + 0.019 * j + 0.006 * t, v),
        plum if j % 2 else hem,
    )
arc([chest + 0.163 * Z, head - 0.119 * Z, head], 0.108, body, grizzle, 18, 17)


def bib(t, v):
    a = (2 * v - 1) * (0.95 - 0.479 * ease(3 * (t - 0.5)))
    u, w, _ = dress(0.036 + 0.754 * t, a / tau)
    return (
        u + p(0.045 * sin(a), 0.042 * cos(a), 0.014 * (1 - t) * sin(11 * v)),
        w,
        (v, t),
    )


grid(56, 56, bib, apron)
for j in (0, 1):
    grid(56, 3, lambda t, v: bib(t, abs(j - 0.012 * v)), hide)
    grid(3, 58, lambda t, v: bib(abs(j - 0.014 * t), v), hide)
for i in range(22):
    u, w, _ = bib(0.018, (i + 0.5) / 22)
    post(u, u + 0.012 * X, 0.0019, w, hem, 4)
for i in range(3):
    ring(
        p(0, 0.012, 0.969 + 0.027 * i),
        0.293 * X,
        0.246 * Y,
        0.019,
        waist,
        strap if i != 1 else hide,
        58,
        7,
    )
for s in sides:
    arc(
        [
            p(0.124 * s, 0.249, 1.329),
            p(0.157 * s, 0.211, 1.451),
            p(0.146 * s, 0.047, 1.524),
            p(0.136 * s, -0.128, 1.39),
            p(0.057 * s, -0.221, 1.057),
        ],
        0.031,
        body,
        hide,
        29,
        10,
    )
    u = p(0.153 * s, 0.23, 1.417)
    for j in sides:
        post(
            u + p(j * 0.037, 0.022, -0.031),
            u + p(j * 0.037, 0.022, 0.031),
            0.005,
            body,
            brass,
        )
        post(
            u + p(-0.037, 0.022, j * 0.031),
            u + p(0.037, 0.022, j * 0.031),
            0.005,
            body,
            brass,
        )
    stud(u - 0.049 * Z, F, 0.012, body)
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.091 + 0.021 * sin(t * pi) - 0.01 * t**4,
        thigh,
        night,
        21,
        21,
    )
    egg(k, 0.099, 0.092, 0.099, shin, night)
    arc([k, b], lambda t: 0.087 + 0.013 * sin(27 * t) - 0.026 * t, shin, night, 31, 16)
    post(k.lerp(b, 0.656), b, 0.071, shin, hide, 20)
    for j in range(3):
        u = k.lerp(b, 0.68 + 0.118 * j)
        ring(u, 0.072 * X, 0.072 * Y + 0.009 * Z, 0.011, shin, strap, 24)
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.089, 0.158, 0.071, shoe, hide, 22)
    egg(o - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    for j in range(6):
        u = o + p(0, 0.052 + j * 0.017, 0.061)
        arc([u - 0.047 * X, u + 0.016 * Z, u + 0.045 * X], 0.004, shoe, bright, 7, 4)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.088 + 0.019 * sin(17 * t), arm, night, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, night)
    egg(k, 0.079, 0.086, 0.091, arm, night)
    arc([k, b], lambda t: 0.044 + 0.009 * sin(t * 4), low, coal, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.039 + 0.067 * i)
        ring(
            u,
            x * (0.086 - 0.003 * i),
            y * (0.086 - 0.003 * i),
            0.021,
            low,
            strap if i == 4 else night,
        )
    egg(b, 0.044, 0.056, 0.047, hand, coal)
    for j in range(4):
        u = b + p(s * 0.013, (j - 1.5) * 0.021, 0.012)
        v = u + p(0.029 * s, 0.008, -0.077 + 0.011 * abs(j - 1))
        arc(
            [u, u + p(0.026 * s, 0, 0.001), u + p(0.039 * s, 0.002, -0.046), v],
            0.011,
            hand,
            coal,
            13,
            7,
        )
        post(v, v + p(-s * 0.013, 0.002, -0.016), 0.006, hand, nose, 6, 0.001)
    arc(
        [
            b - 0.017 * F,
            b + p(-s * 0.029, 0.031, 0.008),
            b + p(-s * 0.04, 0.045, -0.041),
        ],
        0.014,
        hand,
        coal,
        14,
        6,
    )
for i in range(6):
    a, b = tail[i : i + 2]
    w = group(f"Tail.{i}")
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    arc([a, b], lambda t: 0.073 + 0.044 * sin(pi * (i + t) / 6), w, grizzle, 14, 19)
    for j in range(278):
        ang = rf(0, tau)
        t = rf(0, 1)
        n = x * sin(ang) + y * cos(ang)
        u = a.lerp(b, t) + (0.057 + 0.041 * sin(pi * (i + t) / 6)) * n
        m = coal if t > 0.524 else rng.choice([silver, cream, grizzle])
        tuft(u, u + rf(0.038, 0.071) * n + d * rf(0.049, 0.102), 0.019, w, m)
water = patina("Shoe blue", (0.009, 0.117, 0.116), 0.185, 0.361, 0.12, 0.463)
suds = patina("Verdigris", (0.078, 0.693, 0.517), 0.196, 0.198, 0.1, 1.37)
oak = patina("Soaked oak", (0.139, 0.062, 0.019), 0.582, 0, 0.447)
cherry = patina("Lace", (0.32, 0.005, 0.007), 0.661, 0, 0.24)
w = group("Basin")


def stave(t, v):
    a = tau * v
    z, r, d = profile(
        [
            (-0.203, 0.003, 0.003),
            (-0.201, 0.29, 0.194),
            (-0.185, 0.309, 0.201),
            (-0.021, 0.352, 0.238),
            (0.004, 0.351, 0.241),
            (0.011, 0.331, 0.224),
            (-0.097, 0.307, 0.193),
            (-0.139, 0.001, 0.001),
        ],
        t,
    )
    return stack + p(r * sin(a), d * cos(a), z), w, (t, v)


grid(31, 94, stave, oak)
for i in range(32):
    v = i / 32
    arc([stave(t, v)[0] for t in [0.289, 0.449, 0.56, 0.639, 0.721]], 0.0026, w, strap)
    for t in [0.302, 0.513]:
        u = stave(t, v)[0]
        stud(u, p(sin(v * tau), cos(v * tau), 0), 0.008, w)
for t in [0.306, 0.521, 0.635]:
    tube(lambda v: stave(t, v)[0], 0.013, w, brass, 87, 8)
w = group("Foam")


def wave(t, v):
    a = tau * v
    return (
        stack
        + p(
            0.326 * t * sin(a),
            0.224 * t * cos(a),
            -0.023 + 0.009 * sin(37 * t + 9 * a) * t + 0.006 * sin(14 * a),
        ),
        w,
        (v, t),
    )


grid(31, 91, wave, water)
for i in range(89):
    v = rf(0, 1)
    u = wave(rf(0.32, 1), v)[0]
    bead(u, rf(0.003, 0.013), w, drip if i % 7 else suds)
for i in range(4):
    w = group(f"Shoe.{i}")
    u = rig.data.bones[f"Shoe.{i}"].head_local
    m = [strap, hide, cherry, apron][i]
    r = [0.88, 1.26, 0.657, 1.03][i]
    egg(u, 0.053 * r, 0.107 * r, 0.039 * r, w, m)
    egg(u - 0.026 * r * Z, 0.056 * r, 0.111 * r, 0.014 * r, w, strap)
    v = u - 0.043 * r * F + 0.043 * r * Z
    post(v - 0.042 * r * Z, v + 0.029 * r * Z, 0.047 * r, w, m, 16)
    ring(v + 0.029 * r * Z, 0.047 * r * X, 0.047 * r * Y, 0.005 * r, w, oak)
    egg(v + 0.029 * r * Z, 0.042 * r, 0.042 * r, 0.003, w, pitch)
    arc([u - 0.047 * r * X, u + 0.046 * r * Z, u + 0.047 * r * X], 0.009 * r, w, m)
    stud(u + 0.052 * r * Z, Z, 0.012 * r, w, brass)
for i in range(6):
    w = group(f"Spill.{i}")
    u = rig.data.bones[f"Spill.{i}"].head_local
    a = u + p(0.068 * sin(i), 0.216, 0.078 * cos(i))
    arc(
        [u, (u + a) * 0.5 + 0.041 * Z, a],
        lambda t: 0.004 + 0.014 * sin(3 * t) ** 2,
        w,
        suds if i % 3 == 0 else drip,
        18,
        8,
    )
    for j in range(12):
        bead(
            a + p(rf(-0.06, 0.06), rf(-0.04, 0.137), rf(-0.051, 0.051)),
            rf(0.004, 0.015),
            w,
            suds if j % 3 == 0 else drip,
        )
w = group("Brush")
u = rig.data.bones["Brush"].head_local
arc([u, u + p(0.077, -0.038, 0.084), u + p(0.117, -0.074, 0.086)], 0.013, waist, hide)
ring(u, 0.022 * X, 0.04 * Z, 0.007, w, brass)
post(u, u - 0.144 * Z, 0.02, w, oak)
egg(u - 0.2 * Z, 0.046, 0.023, 0.122, w, oak)
for i in range(65):
    a = u + p(rf(-0.032, 0.032), 0.013, rf(-0.284, -0.133))
    post(a, a + F * rf(0.052, 0.075), 0.004, w, hem, 4)
w = group("Doll")
u = rig.data.bones["Doll"].head_local + 0.062 * F
arc([u, u + p(0.034, -0.049, 0.079), u + p(0.037, -0.066, 0.146)], 0.006, waist, cherry)
egg(u, 0.044, 0.036, 0.048, w, hem)
egg(u - 0.099 * Z, 0.039, 0.026, 0.061, w, hem)
for s in sides:
    bead(u + p(s * 0.017, 0.034, 0.004), 0.006, w, pitch)
    post(u + p(0.023 * s, 0, -0.063), u + p(0.073 * s, 0.013, -0.119), 0.011, w, hem)
    post(u + p(0.017 * s, 0, -0.146), u + p(0.031 * s, 0, -0.227), 0.012, w, hem)
ring(u - 0.043 * Z, 0.034 * X, 0.024 * Y, 0.007, w, cherry)
arc(
    [
        u,
        u + p(0.047, 0.028, -0.067),
        u + p(0.053, 0.028, -0.132),
        u + p(0.084, 0.021, -0.197),
    ],
    0.006,
    w,
    cherry,
)
h.finish("Which shoe ran red")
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
        0.135 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.106 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.135 * pour - 0.393 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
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
            Q(Y, 0.112 * sin(3 * q + s) + 0.361 * recoil)
            @ Q(X, -0.431 * pour + 0.207 * count),
        )
    key("Tear", Q(Y, 0.031 * cos(q)), Z * (0.014 * cos(q)))
    key("Doll", Q(X, 0.163 * sin(q) - 0.52 * pour) @ Q(Y, 0.216 * cos(q)))
    key("Brush", Q(Y, 0.127 * cos(2 * q) + 0.311 * count) @ Q(X, -0.233 * pour))
    for i in range(6):
        key(
            f"Tail.{i}",
            Q(Z, 0.141 * sin(q - i * 0.71) + 0.169 * count - 0.11 * pour)
            @ Q(X, 0.106 * cos(q - 0.55 * i) + 0.173 * fall),
        )
    tilt = Q(Y, 0.053 * cos(q) + 0.134 * count) @ Q(
        X, 0.023 * sin(q) + 0.507 * pour - 0.246 * count - 0.139 * win
    )
    change = p(
        0.066 * count,
        0.021 * cos(q) + 0.143 * pour,
        0.022 * cos(q) + 0.143 * count + 0.156 * win + 0.073 * pour,
    )
    key("Basin", tilt, change)
    for s, (a, k, b) in arms.items():
        dest = stack + change + tilt @ (b - stack)
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", tilt, dest - b)
    key("Foam", Q(X, 0.036 * sin(3 * q) - 0.056 * pour) @ Q(Y, 0.029 * cos(2 * q)))
    for i in range(4):
        leap = beat(
            "Attack",
            0.239 + 0.031 * i,
            0.408 + 0.034 * i,
            0.426 + 0.033 * i,
            0.68 + 0.024 * i,
        )
        key(
            f"Shoe.{i}",
            Q(X, 0.116 * sin(2 * q + i) - leap * 3.62)
            @ Q(Z, 1.56 * sin(i + 0.3) + 1.63 * leap),
            p(
                0.034 * cos(i) * leap,
                0.112 * leap,
                0.017 * sin(2 * q + i) + (0.132 + 0.016 * i) * leap,
            ),
        )
    for i in range(6):
        rise = beat(
            "Attack",
            0.302 + i * 0.011,
            0.459 + i * 0.013,
            0.466 + i * 0.013,
            0.761 + i * 0.009,
        )
        life = beat(
            "Attack",
            0.241 + 0.01 * i,
            0.351 + 0.01 * i,
            0.466 + 0.013 * i,
            0.541 + 0.013 * i,
        )
        v = Q(X, -0.507 * pour) @ p(
            0.288 * sin(i),
            1.22 + 0.309 * (i == 4),
            0.17 * cos(i) + 0.164 * sin(pi * rise),
        )
        key(f"Spill.{i}", Q(X, -0.507 * pour) @ Q(Y, 2 * rise), v * rise)
        drop = rig.pose.bones[f"Spill.{i}"]
        drop.scale = (0.001 + life,) * 3
        drop.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
