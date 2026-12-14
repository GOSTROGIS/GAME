"""Mott Sumner • Exiles of Noon. Blender 4.3 -- mott_sumner/model.glb.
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
rng = random.Random(70042)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Mott Sumner", bpy.data.armatures.new("Exiles of Noon")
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
head = p(0.009, 0.064, 2.022)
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
    a = p(0.092 * s, -0.005, 0.923)
    k = p(0.123 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.141 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.252 * s, 0.016, 1.759)
    k = p(s * 0.437, 0.078, 1.342)
    b = p(0.546 * s, 0.248, 0.969)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    u = head + p(s * 0.024, 0.126, -0.12)
    joint(f"Plait.{s}", u, u - 0.228 * Z, "Jaw")
    joint(f"Shaft.{s}", b, b + 0.153 * s * X, f"Hand.{s}")
    u = b + p(s * 0.139, 0, -0.119)
    joint(f"Loop.{s}", u, u - 0.164 * Z, f"Shaft.{s}")
    joint(f"Tail.{s}", u - 0.164 * Z, u - 0.274 * Z, f"Loop.{s}")
    u = p(s * 0.248, -0.031, 1.67)
    joint(f"Wrap.{s}", u, u - 0.616 * Z, "Chest")
    u = p(s * 0.164, 0.147, 0.98)
    joint(f"Kit.{s}", u, u - 0.229 * Z, "Root")
hub = p(0, 0.031, 1.436)
joint("Wheel", hub, hub + 0.282 * Z, "Chest")
joint("Noon", hub, hub + 0.268 * F, "Chest")
for j in range(9):
    joint(f"Ray.{j}", hub, hub + 0.152 * F, "Noon")
u = head + p(-0.12, -0.08, 0.073)
joint("Cloth", u, u - 0.263 * X, "Head")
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
            * (1 + (0.056 if name == "Windburn" else 0.164) * f[:, :, None])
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
skin = patina("Windburn", (0.201, 0.069, 0.028), 0.628, 0, 0.149)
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


chestnut = patina("Chestnut", (0.093, 0.027, 0.008), 0.752, 0, 0.227)
fog = patina("Clouded blue", (0.034, 0.083, 0.092), 0.22, 0.41, 0.13)
smoke = patina("Clouded ochre", (0.182, 0.073, 0.009), 0.213, 0.33, 0.17)


def egg(o, x, y, z, w, m, k=16):
    oval(o, x * X, y * Y, z * Z, m, w, k, k // 2)


ochre = patina("Yellow ticking", (0.286, 0.112, 0.022), 0.8, 0, 0.316)
thread = patina("Clotted silk", (0.37, 0.009, 0.005), 0.47)
silver = patina("Pewter curls", (0.327, 0.26, 0.193), 0.67)
chalk = patina("Bone chalk", (0.736, 0.567, 0.392), 0.51, 0, 0.13)


def gauss(x, z, w, d):
    return exp(-((x / w) ** 2 + (z / d) ** 2))


# Cheek hollows, temples, malar ridge and a long upper lip folded over the gums
def visage(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.162, 0.001, 0.001, 0.087),
            (-0.125, 0.058, 0.052, 0.066),
            (-0.087, 0.092, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.122, 0.118, 0.014),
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
        0.021 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.006 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.018 * gauss(l - 0.051 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
mark = patina("Port wine", (0.121, 0.012, 0.032), 0.671, 0, 0.26)
lip = patina("Cold rose", (0.262, 0.055, 0.047), 0.596, 0, 0.031)
blonde = patina("Salt gold", (0.291, 0.193, 0.109), 0.749, 0, 0.187)
hood = patina("Storm hood", (0.089, 0.099, 0.127), 0.794, 0, 0.13)
mulberry = patina("Mulberry", (0.109, 0.018, 0.029), 0.694, 0, 0.169)
spume = patina("Sea foam", (0.244, 0.681, 0.814), 0.234, 0.131, 0, 0.839)


def bridge(t, v):
    z, y, w, d = profile(
        [
            (-0.062, 0.151, 0.001, 0.002),
            (-0.057, 0.155, 0.011, 0.014),
            (-0.046, 0.148, 0.024, 0.042),
            (-0.031, 0.139, 0.019, 0.029),
            (-0.013, 0.129, 0.013, 0.029),
            (0.028, 0.111, 0.014, 0.025),
            (0.05, 0.097, 0.018, 0.017),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.119), 0.049, 0.044, 0.032, chin, skin)
flax = patina("Salt flax", (0.487, 0.327, 0.191), 0.792, 0, 0.31)
flint = patina("Storm grey", (0.143, 0.121, 0.103), 0.681, 0, 0.37)
sand = patina("Sallow", (0.311, 0.169, 0.074), 0.829, 0, 0.357)
night = patina("Four horizons", (0.013, 0.023, 0.073), 0.726, 0, 0.427)
gold = patina("Fringe", (0.399, 0.187, 0.031), 0.681, 0.134, 0.294)
sight = patina("Dust blindness", (0.597, 0.494, 0.441), 0.355, 0, 0.017, 0.366)


def mouth(t):
    x = 2 * t - 1
    return head + p(
        0.045 * x, 0.149 - 0.022 * x * x, -0.081 - 0.019 * x * x + 0.005 * x
    )


tube(mouth, 0.007, mask, pitch, 26, 7)
for s in sides:
    tube(
        lambda t: mouth(t) + s * 0.009 * Z + 0.003 * F,
        lambda t: 0.001 + 0.005 * sin(pi * t),
        mask if s > 0 else chin,
        skin,
        23,
        7,
    )
    egg(head + p(0.017 * s, 0.147, -0.048), 0.017, 0.019, 0.012, mask, skin)
    egg(head + p(0.021 * s, 0.162, -0.055), 0.006, 0.004, 0.004, mask, blood)
    ear = head + p(0.116 * s, 0, -0.036)
    egg(ear, 0.021, 0.024, 0.043, mask, skin)
    ring(ear + 0.014 * F, 0.018 * X, 0.033 * Z, 0.005, mask, skin)
    egg(ear + 0.021 * F, 0.011, 0.007, 0.024, mask, chestnut)
    u = head + p(0.048 * s, 0.113, 0.001)
    n = group(f"Eye.{s}")
    egg(u, 0.022, 0.016, 0.018, n, sight, 26)
    egg(u + 0.014 * F + 0.006 * Z, 0.009, 0.004, 0.009, n, chalk, 18)
    for j in sides:

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.052,
                0.011 - 0.012 * t + 0.012 * sin(t * pi),
                j * (0.002 + 0.013 * sin(t * pi)) - 0.003 * t,
            )

        tube(lid, 0.006, mask, skin, 26, 7)
        tube(lambda t: lid(t) + 0.005 * F - j * 0.002 * Z, 0.0017, mask, hide, 19, 5)
    for i in range(4):
        tube(
            lambda t: lid(t) - (0.008 + i * 0.005) * Z - (i * 0.002) * F,
            0.0018,
            mask,
            hide if i % 2 else skin,
            19,
            5,
        )
    for i in range(33):
        u = head + p(0.018 * s, 0.131, rf(0.026, 0.041))
        arc(
            [
                u,
                u + p(0.024 * s, -0.004, 0.006),
                u + p(0.067 * s, -0.034, -0.007),
                u + p(0.086 * s, -0.057, -0.023),
            ],
            lambda t: 0.0023 * (1 - t * t),
            mask,
            rng.choice([flint, hide, silver]),
            19,
            4,
        )
    for i in range(28):
        u = head + p(s * rf(0.005, 0.028), 0.155, rf(-0.078, -0.067))
        arc(
            [u, u + p(0.021 * s, 0.001, -0.003), u + p(0.041 * s, -0.033, -0.039)],
            lambda t: 0.0019 * (1 - t**3),
            mask,
            rng.choice([flax, flint, silver]),
            13,
            4,
        )
    w = group(f"Plait.{s}")
    u = rig.data.bones[f"Plait.{s}"].head_local

    def cord(t, j):
        return u + p(
            0.014 * sin(27 * t + j) + (0.013 + 0.021 * t) * s,
            0.014 * cos(27 * t + j) + 0.09 * t - 0.03 * t * t,
            -0.241 * t,
        )

    for j in range(3):
        tube(
            lambda t: cord(t, j * tau / 3),
            lambda t: 0.018 - 0.013 * t,
            w,
            silver,
            57,
            8,
        )
        for i in range(8):
            tube(
                lambda t: cord(t, j * tau / 3 + 0.091 * i) + F * (0.015 - 0.011 * t),
                0.0018,
                w,
                flax if i % 2 else flint,
                54,
                4,
            )
    for i in range(39):
        a = head + p(rf(-0.061, 0.061), rf(0.124, 0.138), rf(-0.112, -0.089))
        arc(
            [a, a + 0.036 * F - 0.036 * Z, cord(0.243, 0.081 * i)],
            lambda t: 0.003 * (1 - t * t),
            w,
            rng.choice([silver, flint, flax]),
            14,
            5,
        )
    ring(u + p(0.027 * s, 0.047, -0.165), 0.037 * X, 0.036 * Y, 0.007, w, brass)
    for i in range(48):
        u = head + p(0.113 * s, rf(-0.077, 0.038), 0.067)
        arc(
            [
                u,
                u + p(0.034 * s, 0.017, -0.102),
                u + p(0.061 * s, 0.02, -0.161),
                u + p(0.057 * s, 0.081, rf(-0.274, -0.197)),
            ],
            lambda t: 0.0024 * (1 - t**4),
            mask,
            rng.choice([silver, flint]),
            17,
            4,
        )
egg(head + p(0, -0.061, 0.068), 0.163, 0.153, 0.179, mask, flax, 32)
for j in range(10):
    a = 0.41 * cos(2 * j)
    u = head + p(0, -0.038, 0.092 + 0.012 * j)
    ring(
        u,
        (0.157 - 0.005 * j) * X + 0.031 * sin(j) * Z,
        (0.157 - 0.005 * j) * Y + 0.024 * sin(j + 2) * Z,
        0.023,
        mask,
        flax if j % 4 else sand,
        58,
        10,
    )
for j in range(2):

    def strip(t, v):
        return (
            head
            + p(
                -0.131 - 0.236 * t,
                -0.051 - 0.162 * t + 0.011 * sin(16 * v),
                0.101 - 0.089 * t - 0.086 * t * j + 0.022 * cos(13 * t) + 0.058 * v,
            ),
            group("Cloth"),
            (v, t),
        )

    grid(36, 13, strip, flax)
brick = patina("Tangerine", (0.292, 0.046, 0.008), 0.701, 0, 0.414)
egg(root, 0.197, 0.161, 0.146, waist, hide)
post(p(0, 0, 1.017), p(0, 0, 1.103), 0.151, waist, strap, 28)
arc(
    [p(-0.247, 0.016, 1.748), p(0, 0.021, 1.751), p(0.247, 0.016, 1.748)],
    0.063,
    body,
    skin,
    24,
    17,
)
arc([p(0, 0.015, 1.721), head], 0.076, body, skin, 19, 19)
for s in sides:

    def drape(t, v, inside=0):
        a = p(0.238 * s, -0.026, 1.786)
        l = 1.474 + 0.026 * sin(v * 15) + 0.024 * sin(31 * v)
        x = (
            0.104
            + 0.18 * t
            + 0.084 * sin(t * 4)
            + (0.213 + 0.096 * t) * v
            + 0.021 * cos(23 * t + 29 * v)
        )
        d = (
            0.015
            - 0.171 * (1 - t) ** 7
            - 0.262 * sin(v * 3.18)
            - 0.309 * t
            + 0.052 * cos(31 * v - 6 * t)
        )
        gather = 1 - ease(t * 3.36)
        x += (0.169 + 0.132 * v - x) * gather
        d += (-0.045 - 0.052 * sin(v * 3.14) - d) * gather
        u = p(s * (x - inside), d + inside * 0.16, -t * l + 1.744 + 0.037 * sin(4 * v))
        w = mix(f"Wrap.{s}", f"Coat.{s}", ease(t * 2 - 0.36))
        return u, w, (v, t)

    grid(62, 71, drape, night)
    grid(62, 71, lambda t, v: drape(t, v, 0.012), brick)
    for v in (0, 1):
        grid(62, 3, lambda t, q: drape(t, v, q * 0.012), gold)
    for v in [0.013, 0.049, 0.927, 0.98]:
        grid(63, 3, lambda t, q: drape(t, v + 0.011 * q, -0.004), gold)
    for j in range(21):
        u, w, _ = drape(0.059 + 0.045 * j, 0.983, -0.006)
        post(u, u + p(0.026 * s, 0, -0.074), 0.008, w, gold, 6, 0.003)
        bead(u, 0.012, w, brass)
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]

    def pant(t, v):
        r = (
            0.131
            + 0.029 * sin(3 * t)
            + 0.016 * sin(31 * t + 19 * v)
            + 0.009 * cos(v * 75)
        )
        u = a.lerp(k, t)
        return (
            u + p(r * sin(tau * v), r * cos(tau * v), 0.019 * sin(23 * v + 9 * t)),
            thigh,
            (t, v),
        )

    grid(53, 84, pant, sand)
    for j in range(11):
        grid(43, 4, lambda t, v: pant(t, (j + 0.263 * v) / 11), brick)
    egg(k, 0.122, 0.115, 0.114, shin, sand)
    arc([k, b], lambda t: 0.073 + 0.016 * cos(t * 21) - 0.014 * t, shin, sand, 29, 16)
    for j in range(11):
        u = k.lerp(b, 0.18 + j * 0.064)
        ring(
            u,
            0.083 * X,
            0.083 * Y + (-1) ** j * 0.026 * Z,
            0.014,
            shin,
            hide if j % 3 else strap,
            26,
            6,
        )
    u = b + p(0, 0.064, -0.04)
    egg(u, 0.089, 0.158, 0.071, shoe, hide, 22)
    egg(u - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    arc(
        [u + 0.091 * F, u + 0.149 * F, u + 0.201 * F + 0.052 * Z],
        lambda t: 0.045 * (1 - t) + 0.004,
        shoe,
        hide,
        18,
        9,
    )
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    egg(a, 0.103, 0.078, 0.085, arm, skin)
    arc([a, k], lambda t: 0.071 + 0.014 * cos(17 * t), arm, night, 27, 13)
    egg(k, 0.081, 0.071, 0.082, low, night)
    arc([k, b], lambda t: 0.052 + 0.018 * sin(6 * t), low, skin, 23, 17)
    for j in range(6):
        arc(
            [
                k + p(0.009 * j, 0.052, 0),
                k.lerp(b, 0.4) + p(0.022 * sin(j), 0.061, 0),
                b + p(0.017 * sin(j), 0.031, 0.007),
            ],
            0.004,
            low,
            skin,
        )
    for j in range(5):
        u = a.lerp(k, 0.49 + 0.102 * j)
        ring(
            u,
            0.09 * X,
            0.081 * Y - 0.022 * s * Z,
            0.017,
            arm,
            night if j % 2 else gold,
            21,
            7,
        )
    egg(b, 0.051, 0.049, 0.071, hand, skin)
    for i in range(4):
        u = b + p(0.021 * (i - 1.5), 0.026, 0.019)
        arc(
            [
                u,
                u + p(0, 0.039, -0.029),
                u + p(0, 0.03, -0.083),
                u + p(0, -0.006, -0.086),
            ],
            0.011,
            hand,
            skin,
            21,
            7,
        )
    arc(
        [b, b + p(-s * 0.051, 0.022, -0.011), b + p(-s * 0.039, 0.049, -0.061)],
        0.015,
        hand,
        skin,
    )
    u = rig.data.bones[f"Kit.{s}"].head_local
    w = group(f"Kit.{s}")
    ring(u, 0.026 * X, 0.032 * Z, 0.006, w, brass)
    if s > 0:
        egg(u - 0.116 * Z, 0.069, 0.057, 0.086, w, hide)
        for i in range(7):
            d = p(cos(i), sin(i), 0)
            arc([u, u + 0.065 * d - 0.099 * Z, u - 0.199 * Z], 0.003, w, sand)
    else:
        egg(u - 0.081 * Z, 0.092, 0.077, 0.103, w, hide)
        stud(u + 0.078 * F - 0.083 * Z, F, 0.018, w)
        for i in range(3):
            a = u + p(0.063 * i, 0.046, -0.154)
            post(a, a - 0.071 * Z, 0.01, w, brass)
            post(a - 0.046 * Z, a - 0.112 * Z, 0.019, w, brass, 12, 0.043)
for s in sides:
    for j in range(8):
        arc(
            [
                p(0.111 * s, -0.068, 1.754 + 0.006 * j),
                p(0.227 * s, -0.063, 1.839 - 0.006 * j),
                p(0.314 * s, -0.103, 1.676),
                p(0.352 * s, -0.19, 1.575),
            ],
            0.019,
            body,
            night if j % 6 else gold,
            26,
            7,
        )
timber = patina("Light warped oak", (0.209, 0.079, 0.014), 0.758, 0, 0.518)
coal = patina("Char", (0.044, 0.017, 0.009), 0.702, 0, 0.312)
glare = patina("White noon", (0.987, 0.396, 0.01), 0.13, 0.224, 0, 3.124)
w = group("Wheel")
for j in range(3):
    r = 0.299 + 0.022 * j
    ring(hub, r * X, r * Z, 0.036, w, timber if j != 2 else hide, 79, 9)
for j in range(9):
    a = j * tau / 9
    d = p(sin(a), 0, cos(a))
    u = hub + d * 0.311
    post(hub, u, 0.026, w, coal, 9, 0.017)
    post(u - 0.043 * F, u + 0.04 * F, 0.037, w, hide, 6)
    stud(u + 0.044 * F, F, 0.016, w, brass)
    for k in range(4):
        arc(
            [
                hub + 0.061 * d + 0.021 * F,
                hub + 0.139 * d + 0.021 * F + 0.006 * k * X,
                u + 0.016 * F,
            ],
            0.002,
            w,
            hide,
            9,
            4,
        )
post(hub - 0.044 * F, hub + 0.054 * F, 0.081, w, brass, 23)
egg(hub + 0.048 * F, 0.068, 0.063, 0.069, w, glare, 23)
for i in range(37):
    d = p(sin(2 * i), 0, cos(2 * i))
    post(
        hub + 0.061 * F,
        hub + 0.065 * F + rf(0.073, 0.104) * d,
        0.006,
        w,
        fire,
        5,
        0.001,
    )
w = group("Noon")
egg(hub, 0.087, 0.088, 0.087, w, sun)
for j in range(9):
    d = p(sin(j * tau / 9), 0, cos(j * tau / 9))
    w = group(f"Ray.{j}")
    post(hub, hub + d * 0.263, 0.022, w, fire, 6, 0.002)
    bead(hub + d * 0.219, 0.013, w, sun)
for s in sides:
    u = arms[s][2] + p(0, 0.011, -0.046)
    w = group(f"Shaft.{s}")
    a = u + p(-0.137 * s, 0.016, -0.024)
    b = u + p(0.139 * s, 0, -0.072)
    arc([a, u, b], 0.028, w, timber, 15, 9)
    for i in range(12):
        v = a + p(0, rf(-0.022, 0.022), rf(-0.017, 0.021))
        post(v, v + p(-s * rf(0.016, 0.066), 0.013, -0.019), 0.008, w, sand, 5, 0.001)
    for i in range(5):
        ring(b + p(-0.01 * s * i, 0, 0.008 * i), 0.036 * Y, 0.038 * Z, 0.005, w, sand)
    w = group(f"Loop.{s}")
    arc(
        [
            b,
            b + p(0.027 * s, 0.01, -0.081),
            b + p(0.019 * s, 0, -0.164),
            b + p(-0.028 * s, 0.013, -0.109),
            b,
        ],
        0.008,
        w,
        sand,
        19,
        6,
    )
    u = b + p(0.019 * s, 0, -0.164)
    w = group(f"Tail.{s}")
    for j in range(13):
        post(
            u,
            u + p(rf(-0.021, 0.021), rf(-0.012, 0.012), rf(-0.13, -0.088)),
            0.004,
            w,
            gold,
            5,
            0.002,
        )
h.finish("Noon has no shadow")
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
        0.109 * pour - 0.086 * recoil,
        0.014 * cos(q) - 0.08 * fall - 0.037 * walk * (1 + cos(2 * q)) - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.031 * pour - 0.271 * count + 0.171 * recoil) @ Q(
        X, 0.062 * pour - 0.14 * win + 0.189 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, -0.246 + 0.088 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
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
            Q(X, -0.041 - 0.249 * walk * max(0, -cos(phase)) - 0.114 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(
            f"Plait.{s}",
            Q(Y, 0.157 * sin(q + s) + 0.417 * pour * s) @ Q(X, 0.089 * cos(q + s)),
        )
        key(
            f"Wrap.{s}",
            Q(Y, 0.079 * sin(q + s) - s * 0.362 * pour)
            @ Q(X, 0.053 * cos(2 * q) + 0.034 * walk),
        )
        key(f"Kit.{s}", Q(Y, 0.143 * sin(q + s) + 0.182 * count) @ Q(X, -0.133 * pour))
        key(f"Loop.{s}", Q(X, 0.216 * sin(q + s) - 0.543 * pour))
        key(f"Tail.{s}", Q(Y, 0.363 * cos(q + s) + 0.246 * count))
    key("Cloth", Q(Y, 0.177 * sin(q) + 0.353 * pour) @ Q(X, 0.11 * sin(3 * q)))
    rev = beat("Attack", 0.076, 0.593) + beat("Victory", 0.09, 0.88)
    key("Wheel", Q(Y, 0.156 * sin(q) + tau * rev))
    for s, (a, k, b) in arms.items():
        delta = p(
            s * (0.026 * cos(q) + 0.216 * pour - 0.32 * count),
            0.23 * pour + 0.18 * count - 0.074 * walk * sin(q + s),
            0.034 * sin(q + s) + 0.217 * count + 0.262 * pour + 0.458 * win,
        )
        tilt = Q(X, 0.086 * sin(q) + 0.151 * count) @ Q(
            Y, -s * 0.712 * win + s * 0.321 * pour
        )
        top, low, extra = solve(
            a, k, b, chest + rot @ (a - chest), b + delta, s * X - 0.56 * Z + 0.316 * Y
        )
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", tilt, delta)
    hit = beat("Attack", 0.349, 0.547, 0.558, 0.84)
    life = beat("Attack", 0.289, 0.401, 0.554, 0.643)
    key("Noon", Q(Y, hit * 4.81), rot.inverted() @ p(0, 2.182, -0.491) * hit)
    noon = rig.pose.bones["Noon"]
    noon.scale = (0.001 + life,) * 3
    noon.keyframe_insert("scale", frame=round(t * counts[name]))
    for j in range(9):
        key(f"Ray.{j}", Q(Y, 0.12 * sin(3 * q + j) + 0.581 * hit))


bake(rig, tuple(counts.values()), pose)
