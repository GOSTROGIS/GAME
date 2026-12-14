"""Asta Splice • The Black Signal. Blender 4.3 -- asta_splice/model.glb.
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
rng = random.Random(77063)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Asta Splice", bpy.data.armatures.new("The Black Signal")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, -0.018, 1.064)
chest = p(0, 0.021, 1.283)
head = p(0.009, 0.094, 1.913)
jaw = head + p(0, 0.031, -0.046)
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.132 * Z, "Chest")
joint("Jaw", jaw, jaw + 0.092 * F - 0.053 * Z, "Head")
legs = {}
arms = {}
for s in sides:
    a = p(0.092 * s, -0.005, 1.023)
    k = p(0.123 * s, 0.069 - 0.039 * s, 0.584)
    b = p(0.141 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.243 * s, 0.037, 1.613)
    k = p(s * 0.329, 0.087, 1.28 + 0.039 * s)
    b = p(-0.041 + 0.417 * s, 0.358, 1.252 + 0.259 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 1.056)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    for j in range(5):
        u = head + p(s * (0.151 + 0.059 * j), -0.186 - 0.078 * j, 0.093 - 0.297 * j)
        joint(f"Veil.{s}.{j}", u, u - 0.282 * Z, "Head" if not j else f"Veil.{s}.{j-1}")
    u = b + 0.083 * F
    joint("Moon" if s < 0 else "Roses", u, u + 0.152 * Z, f"Hand.{s}")
for i in range(3):
    u = p(0, 0.242 - 0.019 * i, 1.564 - 0.126 * i)
    joint(f"Heart.{i}", u, u + 0.082 * F, "Chest")
    joint(f"Echo.{i}", u, u + 0.082 * F, "Root")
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


pink = patina("Borrowed pulse", (0.823, 0.004, 0.211), 0.231, 0.228, glow=2.18)
cyan = patina("Return current", (0.009, 0.483, 0.664), 0.159, 0.28, glow=1.91)
veil = patina("Wedding wire", (0.194, 0.002, 0.047), 0.32, 0.344, glow=1.38)
frost = patina("Ice filament", (0.005, 0.131, 0.199), 0.337, 0.326, glow=0.844)
bone = patina("Glazed bone", (0.389, 0.327, 0.309), 0.349, 0.264, 0.241)
rot = patina("Flaking salt", (0.073, 0.049, 0.038), 0.627, 0.376, 0.739)
black = patina("Dark glass", (0.006, 0.004, 0.011), 0.183, 0.614, 0.126)
armor = patina("Oil scales", (0.051, 0.027, 0.073), 0.346, 0.644, 0.657)


def H(*xyz):
    return head + p(*xyz)


def gauss(x, z, w, d):
    return exp(-((x / w) ** 2 + (z / d) ** 2))


# Cheek hollows, temples, malar ridge and a long upper lip folded over the gums
def visage(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.153, 0.001, 0.001, 0.087),
            (-0.125, 0.048, 0.052, 0.066),
            (-0.087, 0.079, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.107, 0.116, 0.014),
            (0.008, 0.112, 0.113, 0.006),
            (0.047, 0.119, 0.121, 0.001),
            (0.11, 0.11, 0.11, -0.016),
            (0.151, 0.091, 0.076, -0.013),
            (0.166, 0.001, 0.001, 0),
        ],
        t,
    )
    x = r * sin(a)
    y = offset + d * cos(a)
    l = abs(x)
    y += max(0, cos(a)) ** 2 * (
        0.011 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.006 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.009 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


for s in sides:
    m = bone if s < 0 else rot
    grid(63, 41, lambda t, v: visage(t, (v + s * 0.0001) * s * 0.5), m)

    def nosepiece(t, v):
        z, y, w, d = profile(
            [
                (-0.063, 0.146, 0.001, 0.002),
                (-0.051, 0.148, 0.012, 0.019),
                (-0.043, 0.149, 0.018, 0.028),
                (-0.014, 0.132, 0.012, 0.028),
                (0.022, 0.112, 0.014, 0.024),
                (0.044, 0.098, 0.018, 0.013),
            ],
            t,
        )
        return H(s * w * sin(pi * v), y + d * cos(pi * v), z), mask, (t, v)

    grid(32, 26, nosepiece, m)
    egg(H(s * 0.014, 0.146, -0.049), 0.014, 0.013, 0.011, mask, m)
    egg(H(s * 0.014, 0.157, -0.052), 0.007, 0.005, 0.008, mask, black)
    u = H(s * 0.046, 0.106, 0.006)
    oval(
        u,
        0.038 * (X + s * 0.328 * Z + s * 0.367 * Y),
        0.022 * Y,
        0.026 * Z,
        black,
        mask,
        28,
        18,
    )
    for i in range(6):
        a = tau * i / 6
        bead(
            u + p(0.012 * sin(a), 0.022 - 0.004 * s * sin(a), 0.009 * cos(a)),
            0.0027,
            group(f"Eye.{s}"),
            cyan,
        )
    bead(u + 0.023 * F, 0.005, group(f"Eye.{s}"), cyan)
    arc(
        [
            H(s * 0.012, 0.129, -0.004),
            H(s * 0.031, 0.133, 0.029),
            H(s * 0.063, 0.118, 0.039),
            H(s * 0.089, 0.083, 0.024),
        ],
        0.006,
        mask,
        m,
    )
    arc(
        [
            H(s * 0.013, 0.128, -0.007),
            H(s * 0.046, 0.122, -0.019),
            H(s * 0.071, 0.096, -0.008),
            H(s * 0.087, 0.081, 0.023),
        ],
        0.003,
        mask,
        iron,
    )
    for i in range(11 if s < 0 else 97):
        t = rf(0.173, 0.712)
        v = rf(0.037, 0.201)
        u = visage(t, s * v)[0]
        bead(u, rf(0.001, 0.006), mask, brass if i % 7 == 0 else soot)
    for i in range(3):
        u = H(s * (0.011 + i * 0.011), 0.148 - 0.004 * i, -0.08 - 0.002 * i)
        arc([u - 0.011 * Z, u + 0.005 * F, u + 0.009 * Z], 0.0023, mask, brass)
        bead(u - 0.012 * Z, 0.0035, mask, iron)
egg(H(0, 0.106, -0.122), 0.042, 0.031, 0.027, chin, bone)
arc(
    [H(-0.046, 0.126, -0.087), H(0, 0.145, -0.08), H(0.046, 0.126, -0.087)],
    0.003,
    mask,
    black,
)
arc(
    [
        H(0.002, 0.124, -0.142),
        H(0.002, 0.147, -0.109),
        H(-0.004, 0.149, -0.074),
        H(0, 0.178, -0.041),
        H(-0.003, 0.148, 0.003),
        H(0.001, 0.139, 0.044),
        H(-0.006, 0.113, 0.099),
        H(0, 0.049, 0.16),
    ],
    0.0026,
    mask,
    pink,
    58,
    6,
)
u = H(0, -0.021, 0.111)
for i in range(3):
    ring(
        u + 0.017 * i * Z,
        0.181 * X,
        0.161 * Y + 0.038 * F + 0.061 * Z,
        0.005,
        mask,
        iron if i != 1 else brass,
        66,
    )
for i in range(23):
    a = tau * i / 23
    v = u + p(0.181 * sin(a), 0.123 * cos(a), -0.061 * cos(a))
    d = p(0.02 * sin(a), 0.019 * cos(a), 0.108 + 0.051 * (i % 2))
    post(v, v + d, 0.008, mask, brass, 8, 0.001)
    bead(v + d * 0.763, 0.006, mask, pink)
    arc(
        [
            v + 0.03 * Z,
            v + p(0.021 * cos(a), -0.016 * sin(a), 0.01),
            u
            + p(
                0.181 * sin(a + tau / 23),
                0.123 * cos(a + tau / 23),
                0.03 - 0.061 * cos(a + tau / 23),
            ),
        ],
        0.003,
        mask,
        bright,
    )
for s in sides:
    for j in range(3):
        u = H(s * 0.109, -0.013, 0.031 + 0.022 * j)
        v = H(0.179 * s, -0.022, 0.113 + 0.016 * j)
        arc([u, u + p(0.026 * s, 0.01, 0.017), v], 0.009, mask, iron)
        bead(u + 0.01 * F, 0.012, mask, brass)
    for i in range(48):
        a = rf(0.012, 0.187)
        u = H(s * 0.082, -a * 0.43, 0.131)
        arc(
            [
                u,
                H(s * 0.121, -a * 0.34, 0.067),
                H(s * 0.111, -a * 0.55, -0.063),
                H(s * 0.154, -a, -0.188),
                H(s * rf(0.126, 0.217), -0.129 - a, rf(-0.451, -0.237)),
            ],
            lambda t: 0.0049 * (1 - t**5),
            mask,
            black if i % 7 else veil,
            23,
            5,
        )
    u = H(s * 0.091, 0.041, 0.11)
    arc([u, H(s * 0.13, 0.054, 0.105), H(s * 0.16, 0.042, 0.09)], 0.005, mask, bright)
silk = patina("Widows silk", (0.016, 0.008, 0.021), 0.61, 0, 0.159)


def dress(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.229, 0.449, 0.367, -0.039),
            (0.607, 0.394, 0.293, -0.05),
            (0.93, 0.294, 0.211, -0.016),
            (1.121, 0.194, 0.146, 0.019),
            (1.267, 0.148, 0.129, 0.022),
            (1.521, 0.227, 0.192, 0.038),
            (1.611, 0.213, 0.116, 0.031),
            (1.683, 0.068, 0.061, 0.051),
        ],
        t,
    )
    f = (0.019 - 0.014 * t) * sin(23 * a + 9 * t) + 0.007 * cos(33 * a + 5 * t)
    z += (
        (0.042 * sin(19 * a) + 0.167 * cos(a) ** 9 + 0.029 * cos(a)) * (1 - t) ** 5
        if cos(a) > 0
        else 0.032 * cos(13 * a) * (1 - t) ** 6
    )
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 1 - ease(t * 2.8))
        if t < 0.36
        else mix("Root", "Chest", ease((t - 0.36) * 2.23))
    )
    return p((r + f) * sin(a), o + (d + f) * cos(a), z), w, (v, t)


grid(72, 171, dress, silk)
for i in range(10):
    for j in range(17):
        if j % 17 == 0 and i < 4:
            continue

        def scale(t, v):
            a = (j + 0.455 * (i % 2) + (v - 0.5) * (0.221 + 0.97 * t**0.51)) / 17
            u, w, _ = dress(
                0.034 + 0.054 * i + 0.093 * t + 0.023 * abs(2 * v - 1) * (1 - t), a
            )
            return (
                u
                + p(sin(a * tau), cos(a * tau), 0)
                * (0.017 + 0.05 * (1 - t) + 0.028 * sin(v * pi)),
                w,
                (t, v),
            )

        grid(8, 9, scale, armor if (j + i) % 3 else black)
        grid(2, 8, lambda t, v: scale(0.021 * t, v), bright if i % 3 else brass)
arc([chest + 0.293 * Z, head - 0.116 * Z, head], 0.057, body, iron, 21, 17)
for i in range(11):
    ring(
        p(0, 0.063 + 0.003 * i, 1.638 + i * 0.013),
        0.063 * X,
        0.061 * Y,
        0.009,
        body,
        black if i % 3 else veil,
    )
for s in sides:
    for j in range(8):
        z = 1.603 - j * 0.051
        u = p(0.049 * s, 0.246 - 0.012 * j, z - 0.031)
        arc(
            [
                u,
                p(0.146 * s, 0.231 - 0.01 * j, z + 0.021),
                p((0.244 - 0.008 * j) * s, 0.077, z),
                p(0.121 * s, -0.127, z - 0.058),
                p(0, -0.137, z - 0.037),
            ],
            lambda t: 0.006 + 0.018 * sin(3 * pi * t) ** 2,
            body,
            bright if j % 2 else iron,
            21,
            8,
        )
        arc(
            [u, u + p(0.081 * s, -0.012, 0.011), u + p(0.172 * s, -0.108, 0.014)],
            0.004,
            body,
            veil,
        )
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.074 + 0.016 * sin(t * pi) - 0.01 * t**4,
        thigh,
        black,
        21,
        21,
    )
    egg(k, 0.099, 0.092, 0.099, shin, black)
    arc([k, b], lambda t: 0.068 + 0.011 * sin(27 * t) - 0.026 * t, shin, black, 31, 16)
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
    egg(a, 0.114, 0.104, 0.082, arm, armor, 25)
    egg(k, 0.064, 0.058, 0.057, arm, iron, 18)
    for j in range(3):
        u = a + p((0.046 + 0.018 * j) * s, 0.096 - 0.01 * j, -0.031 + 0.026 * j)
        ring(u, 0.029 * X, 0.027 * Z, 0.006, arm, brass)
        egg(u, 0.024, 0.019, 0.025, arm, black)
    for i, (start, end, w) in enumerate([(a, k, arm), (k, b, low)]):
        d = (end - start).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        post(start, end, 0.034, w, iron, 17, 0.021)
        for j in range(13):

            def cable(t):
                ang = tau * j / 13 + 6 * t
                return start.lerp(end, t) + (0.033 + 0.012 * sin(t * pi)) * (
                    x * sin(ang) + y * cos(ang)
                )

            tube(
                cable,
                0.008,
                w,
                [
                    black,
                    armor,
                    veil,
                    black,
                    cyan if i else brass,
                    black,
                    iron,
                    pink,
                    black,
                    black,
                    armor,
                    iron,
                    bright,
                ][j],
                24,
                6,
            )
        for t in (0.159, 0.741, 0.803, 0.94):
            ring(
                start.lerp(end, t),
                x * 0.052,
                y * 0.052,
                0.012,
                w,
                bright if t == 0.803 else iron,
            )
    egg(b + 0.039 * F, 0.046, 0.062, 0.049, hand, rot)
    for j in range(4):
        u = b + p(0.031 * s, 0.041, 0.041 - 0.023 * j)
        v = u + p(-0.063 * s, 0.069, 0.014)
        arc(
            [u, u + p(0.009 * s, 0.036, 0.008), u + p(-0.019 * s, 0.071, 0.011), v],
            0.009,
            hand,
            bone,
            14,
            7,
        )
        bead(u + p(0.009 * s, 0.036, 0.008), 0.013, hand, brass)
        post(v, v + p(-s * 0.026, -0.014, -0.017), 0.007, hand, bright, 7, 0.001)
    arc(
        [
            b + 0.015 * F,
            b + p(-s * 0.042, 0.041, 0.044),
            b + p(-s * 0.021, 0.092, 0.051),
        ],
        0.013,
        hand,
        rot,
    )
    # The combs and shoulders part the veil into individual strands.
    for j in range(47):
        phase = rf(0, tau)
        end = rf(1.02, 1.651)
        sweep = rf(0.269, 0.551)
        dep = rf(0.172, 0.691)

        def strand(t):
            return head + p(
                s * (0.148 + sweep * t + 0.029 * sin(17 * t + phase) * t**0.51),
                -0.061 - dep * t + 0.116 * sin(phase + t * 2),
                0.091 - end * t,
            )

        def weight(t):
            i = min(3, int(4 * t))
            return mix(f"Veil.{s}.{i}", f"Veil.{s}.{i+1}", ease(t * 4 - i))

        def fiber(t, v):
            u = strand(t)
            r = 0.0016 if j % 3 else 0.0031
            return u + r * (X * cos(v * tau) + Y * sin(v * tau)), weight(t), (t, v)

        grid(35, 4, fiber, [veil, black, veil, frost, black, black, armor][j % 7])
        for i in range(3):
            t = rf(0.061, 0.946)
            bead(strand(t), 0.0039, weight(t), cyan if j % 7 == 3 else pink)


def heart(u, r, w, m):
    for j in sides:
        egg(u + p(0.018 * j, 0, 0.017) * r, 0.027 * r, 0.024 * r, 0.029 * r, w, m)
        arc(
            [u + 0.032 * j * r * X, u + p(0.029 * j, 0, -0.019) * r, u - 0.053 * r * Z],
            lambda t: r * (0.019 * (1 - t) + 0.001),
            w,
            m,
        )
    egg(u, 0.033 * r, 0.025 * r, 0.031 * r, w, m)
    arc(
        [
            u + p(-0.017, 0.028, 0.019) * r,
            u + p(-0.027, 0.026, 0.014) * r,
            u + p(0, 0.024, -0.038) * r,
            u + p(0.027, 0.026, 0.014) * r,
            u + p(0.017, 0.028, 0.019) * r,
        ],
        0.003 * r,
        w,
        cyan,
    )


for i in range(3):
    u = rig.data.bones[f"Heart.{i}"].head_local
    heart(u + 0.018 * F, 1.16 - 0.122 * i, group(f"Heart.{i}"), pink)
    heart(u, 1.91, group(f"Echo.{i}"), veil)
    ring(u, 0.061 * X, 0.058 * Z, 0.006, body, brass)
w = group("Moon")
u = rig.data.bones["Moon"].head_local
post(u + 0.176 * Z, u - 0.208 * Z, 0.021, w, black, 17)
for i in range(13):
    ring(
        u + (0.15 - 0.027 * i) * Z,
        0.021 * X,
        0.022 * Y,
        0.005,
        w,
        bright if i % 3 else frost,
    )
for j in sides:

    def blade(t, v):
        a = pi * t * 1.165 - 0.247
        r = 0.233 - 0.099 * v * sin(t * pi) ** 0.65
        return (
            u + p(j * 0.017 * sin(pi * v), r * sin(a) + 0.057, -0.429 + r * cos(a)),
            w,
            (t, v),
        )

    grid(51, 7, blade, cyan)
    grid(51, 4, lambda t, v: blade(t, 0.271 * v), armor)
    grid(51, 3, lambda t, v: blade(t, 0.276 + 0.038 * v), bright)
egg(u - 0.196 * Z, 0.039, 0.059, 0.037, w, iron)
w = group("Roses")
u = rig.data.bones["Roses"].head_local
for i in range(13):
    a = tau * i / 13
    top = u + p(0.128 * cos(a), 0.117 * sin(a), 0.259 + 0.031 * cos(i * 7))
    arc([u - 0.119 * Z, u, u + 0.111 * Z, top], 0.007, w, iron)
    egg(top, 0.049, 0.048, 0.043, w, black)
    for j in range(7):
        d = Q(Z, j * tau / 7) @ X
        oval(
            top + 0.041 * d + 0.012 * Z,
            0.013 * d,
            0.029 * d.cross(Z),
            0.039 * Z,
            armor,
            w,
            12,
            7,
        )
    bead(top + 0.051 * Z, 0.008, w, cyan)
    arc(
        [
            top,
            top + p(0.039 * cos(a), 0.041 * sin(a), 0.059),
            top + p(0.058 * cos(a), 0.082 * sin(a), 0.008),
        ],
        0.002,
        w,
        frost,
    )
    bead(top + p(0.058 * cos(a), 0.082 * sin(a), 0.008), 0.007, w, cyan)
    arc(
        [
            u - 0.072 * Z,
            u + p(0.033 * cos(a), 0.034 * sin(a), -0.207),
            u + p(0.057 * cos(a), 0.062 * sin(a), rf(-0.458, -0.271)),
        ],
        0.007,
        w,
        silk,
    )
h.finish("Every widow saw a different dawn")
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
        0.144 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.055 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + +0.23 * pour - 0.364 * count + 0.171 * recoil) @ Q(
        X, 0.103 * pour - 0.14 * win + 0.13 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, --0.124 + 0.037 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
    )
    key("Jaw", Q(X, -0.037 * sin(q) - 0.081 * count - 0.045 * win - 0.103 * pour))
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
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.076 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        for j in range(5):
            key(
                f"Veil.{s}.{j}",
                Q(Y, -s * 0.046 * sin(2 * q + j * 0.6) - s * 0.063 * pour)
                @ Q(X, 0.043 * sin(2 * q - j * 0.67) - 0.069 * count),
            )
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                -0.046 * pour,
                0.109 * count + 0.275 * pour,
                0.063 * sin(q) + 0.499 * count + 0.241 * pour + 0.238 * win,
            )
            hand = Q(Y, 0.128 * sin(q) + -0.314 * count) @ Q(
                X, 1.357 * count + 1.537 * pour + 0.491 * win
            )
        else:
            delta = p(
                -0.234 * count + 0.079 * pour,
                0.016 * cos(q) + 0.056 * count,
                0.042 * sin(q) - 0.18 * fall + 0.141 * win,
            )
            hand = Q(Y, -0.072 * sin(q) + 0.313 * count) @ Q(
                X, -0.126 * count + 0.118 * pour
            )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    for i in range(3):
        key(f"Heart.{i}", Q(Z, 0.082 * sin(q + i)), F * (0.011 * sin(q * 6 + i)))
        peak = 0.407 + i * 0.091
        r = beat("Attack", peak - 0.202, peak, peak + 0.007, peak + 0.271)
        life = beat("Attack", peak - 0.196, peak - 0.102, peak + 0.017, peak + 0.098)
        key(
            f"Echo.{i}",
            Q(Y, r * 6.28),
            p(
                0.141 * sin(i * 4) * r,
                (1.866 + 0.168 * i) * r,
                0.14 * sin(4 * pi * r) - 0.238 * r,
            ),
        )
        f = rig.pose.bones[f"Echo.{i}"]
        f.scale = (0.001 + life,) * 3
        f.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
