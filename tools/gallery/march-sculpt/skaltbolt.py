"""Skalt Bolt • Mothers of the Ebb. Blender 4.3 -- skalt_bolt/model.glb.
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
rng = random.Random(83091)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Skalt Bolt", bpy.data.armatures.new("Mothers of the Ebb")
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
head = p(0.006, 0.133, 1.781)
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
    b = p(0.176 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.199 * s, 0.071, 1.526)
    k = p(s * 0.323, 0.124, 1.195 - 0.071 * s)
    b = p(0.134 + 0.298 * s, 0.349 - 0.086 * s, 1.163 - 0.251 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
for s in sides:
    u = head + p(0.114 * s, 0.021, 0.027)
    joint(f"Lock.{s}", u, u - 0.237 * Z, "Head")
    joint(f"End.{s}", u - 0.237 * Z, u - 0.419 * Z, f"Lock.{s}")
    u = p(0.238 * s, 0.016, 1.465)
    joint(f"Cape.{s}", u, u - 0.682 * Z, "Chest")
    joint(f"Hem.{s}", u - 0.682 * Z, u - 1.204 * Z, f"Cape.{s}")
plane = arms[1][2] + p(0, 0.069, -0.047)
joint("Plane", plane, plane + 0.17 * F, "Hand.1")
shell = arms[-1][2] + p(0, 0.069, 0.043)
joint("Shell", shell, shell + 0.111 * F, "Hand.-1")
for s in sides:
    u = shell + p(0.046 * s, 0.061, 0)
    joint(f"Knot.{s}", u, u - 0.231 * Z, "Shell")
base = p(0, -0.352, 1.067)
joint("Frame", base, base + 0.576 * Z, "Chest")
joint("Upper", base + 0.576 * Z, base + 1.054 * Z, "Frame")
u = base + 0.996 * Z
joint("Seventh", u, u + 0.203 * X, "Upper")
joint("Sheet", u, u + 0.233 * Z, "Seventh")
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
            * (1 + (0.056 if name == "Kiln tan" else 0.164) * f[:, :, None])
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
skin = patina("Kiln tan", (0.211, 0.081, 0.037), 0.628, 0, 0.149)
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


pearl = patina("Pearl", (0.693, 0.572, 0.413), 0.211, 0.197, 0.11)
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


ginger = patina("Wet copper", (0.134, 0.043, 0.013), 0.516, 0, 0.37)
sand = patina("Pale beard", (0.292, 0.149, 0.053), 0.679, 0, 0.097)
ice = patina("Open sea", (0.079, 0.274, 0.472), 0.129, 0.079, 0.088)


def visage(t, v):
    a = v * tau
    z, r, d, o = profile(
        [
            (-0.174, 0.001, 0.001, 0.086),
            (-0.143, 0.057, 0.046, 0.078),
            (-0.097, 0.097, 0.068, 0.039),
            (-0.062, 0.099, 0.079, 0.027),
            (-0.029, 0.112, 0.096, 0.019),
            (0.011, 0.103, 0.107, 0.008),
            (0.099, 0.107, 0.106, -0.012),
            (0.14, 0.086, 0.089, -0.018),
            (0.163, 0.046, 0.049, -0.021),
            (0.17, 0.001, 0.001, 0),
        ],
        t,
    )
    x = r * sin(a)
    y = (
        o
        + d * cos(a)
        + max(0, cos(a)) ** 2
        * (
            0.017 * gauss(abs(x) - 0.069, z + 0.032, 0.028, 0.018)
            - 0.015 * gauss(abs(x) - 0.071, z + 0.076, 0.027, 0.031)
            + 0.022 * gauss(x, z + 0.089, 0.051, 0.023)
            - 0.016 * gauss(abs(x) - 0.044, z, 0.026, 0.015)
            + 0.015 * gauss(abs(x) - 0.029, z - 0.032, 0.037, 0.019)
        )
    )
    return head + p(x, y, z), mask, (t, v)


grid(68, 72, visage, skin)


def nose(t, v):
    z, y, d, r = profile(
        [
            (-0.071, 0.149, 0.002, 0.002),
            (-0.057, 0.154, 0.023, 0.016),
            (-0.044, 0.144, 0.031, 0.019),
            (-0.029, 0.127, 0.026, 0.014),
            (0.016, 0.113, 0.019, 0.012),
            (0.043, 0.108, 0.016, 0.017),
        ],
        t,
    )
    return head + p(r * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(34, 23, nose, skin)
egg(head + p(0, 0.128, -0.094), 0.029, 0.009, 0.014, mask, blood)
for j in sides:
    tube(
        lambda t: head
        + p(
            0.069 * (t - 0.5),
            0.136 - 0.019 * (2 * t - 1) ** 2,
            -0.094 - 0.012 * (2 * t - 1) ** 2 + j * 0.009 * sin(pi * t),
        ),
        0.004,
        mask if j > 0 else chin,
        scar,
        16,
        7,
    )
for s in sides:
    egg(head + p(0.018 * s, 0.148, -0.059), 0.012, 0.011, 0.012, mask, skin)
    egg(head + p(0.019 * s, 0.154, -0.064), 0.006, 0.006, 0.004, mask, blood)
    egg(head + p(0.119 * s, -0.014, -0.029), 0.035, 0.029, 0.059, mask, skin, 22)
    egg(head + p(0.129 * s, 0.004, -0.027), 0.016, 0.014, 0.037, mask, scar)
    u = head + p(0.044 * s, 0.096, 0.003)
    w = group(f"Eye.{s}")
    egg(u, 0.021, 0.016, 0.016, w, pearl, 22)
    egg(u + p(-0.002 * s, 0.014, 0.004), 0.011, 0.005, 0.011, w, ice)
    egg(u + p(-0.002 * s, 0.017, 0.004), 0.006, 0.003, 0.007, w, pitch)
    bead(u + p(0.001, 0.02, 0.007), 0.002, w, pearl)
    for j in sides:

        def lid(t):
            return u + p(
                s * 0.051 * (t - 0.5),
                0.016 - 0.015 * t + 0.01 * sin(t * pi),
                0.004 - 0.007 * t + j * 0.01 * sin(pi * t),
            )

        tube(lid, 0.005, mask, skin, 21, 7)
        tube(lambda t: lid(t) + 0.005 * F, 0.0012, mask, hide, 17, 5)
    for i in range(23):
        a = u + p(-0.033 * s, 0.012, rf(0.029, 0.037))
        arc(
            [
                a,
                a + p(0.026 * s, 0.004, -0.003),
                a + p(0.057 * s, -0.015, -0.016),
                a + p(0.081 * s, -0.052, -0.019),
            ],
            lambda t: 0.00135 * sin(t * pi),
            mask,
            ginger,
            21,
            5,
        )
    for i in range(4):
        arc(
            [
                u + p(-0.012 * s, 0.014, -0.012),
                u + p(0.017 * s, 0.009, -0.02 - 0.004 * i),
                u + p(0.054 * s, -0.043, -0.021 - 0.003 * i),
            ],
            0.00074,
            mask,
            hide,
        )
    for i in range(144):
        y = rf(-0.099, 0.034)
        a = head + p(s * rf(0.014, 0.082), y, 0.139)

        def strand(t):
            u = path(
                [
                    a,
                    head + p(0.086 * s, y + 0.021, 0.146),
                    head + p(0.119 * s, y, 0.063),
                    head + p(0.109 * s, y + 0.031, -0.087),
                    head + p(0.138 * s, 0.056 + y, -0.23),
                    head + p(0.161 * s, y + 0.131, -0.424 + offset),
                ],
                t,
            )
            return u + p(0.009 * sin(31 * t + i), 0.006 * sin(27 * t), 0)

        offset = rf(-0.053, 0.176)
        tube(
            strand,
            lambda t: 0.0049 * (1 - t * t),
            lambda t: (
                mix("Head", f"Lock.{s}", ease((t - 0.33) * 7))
                if t < 0.61
                else mix(f"Lock.{s}", f"End.{s}", ease((t - 0.61) * 5))
            ),
            rng.choice([chestnut, ginger, ginger, sand]),
            28,
            5,
        )
    for i in range(347):
        t = rf(0.061, 0.296)
        v = rf(0.002, 0.215)
        u = visage(t, v * s)[0]
        if t > 0.155 and abs((u - head).x) < 0.036:
            continue
        d = rf(0.008, 0.032)
        arc(
            [
                u,
                u + p(0.003 * s, 0.005, -0.012),
                u + p(rf(-0.007, 0.003) * s, 0.009, -d),
            ],
            lambda t: 0.00163 * (1 - t * t),
            chin,
            rng.choice([sand, ginger, silver, chestnut]),
            7,
            5,
        )
    for i in range(49):
        u = head + p(s * rf(0.002, 0.016), 0.125, rf(-0.089, -0.074))
        arc(
            [
                u,
                u + p(s * 0.017, 0.013, -0.006),
                head + p(s * rf(0.028, 0.046), 0.113, rf(-0.112, -0.087)),
            ],
            lambda t: 0.0016 * (1 - t),
            mask,
            rng.choice([sand, ginger, chestnut]),
            9,
            5,
        )
navy = patina("Salted navy", (0.023, 0.024, 0.052), 0.869, 0, 0.217)
olive = patina("Dry moss", (0.094, 0.091, 0.026), 0.851, 0, 0.327)
fur = patina("Grey sealskin", (0.051, 0.041, 0.034), 0.879, 0, 0.136)
ruff = patina("Ice collar", (0.376, 0.304, 0.261), 0.873, 0, 0.147)
rope = patina("Flax cord", (0.207, 0.123, 0.046), 0.887, 0, 0.122)


def coat(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.695, 0.253, 0.213, 0),
            (0.937, 0.181, 0.168, 0.029),
            (1.091, 0.187, 0.156, 0.039),
            (1.421, 0.191, 0.163, 0.06),
            (1.536, 0.187, 0.121, 0.069),
            (1.569, 0.098, 0.096, 0.089),
        ],
        t,
    )
    f = 0.012 * cos(16 * a + 6 * t)
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 1 - ease(t * 3))
        if t < 0.334
        else mix("Root", "Chest", ease(t * 1.61))
    )
    return p((r + f) * sin(a), o + (d + f) * cos(a), z), w, (t, v)


grid(41, 81, coat, navy)
arc([chest + 0.178 * Z, head - 0.057 * Z, head], 0.093, body, skin, 17, 17)
for j in range(3):
    ring(
        p(0, 0.028, 0.924 + j * 0.027),
        0.213 * X,
        0.186 * Y + 0.042 * X,
        0.023,
        waist,
        hide,
        39,
        8,
    )
for i in range(8):
    u = p(-0.171 + 0.019 * i, 0.154 + 0.009 * i, 0.914 - 0.027 * i)
    tube(
        lambda t: u + p(0.031 * cos(7 * t), 0.087 * t, 0.031 * sin(7 * t)),
        0.006,
        waist,
        sand,
        26,
        5,
    )
for s in sides:

    def mantle(t, v):
        a = s * (1.013 + 2.179 * v - 0.33 * t)
        z, r, d, o = profile(
            [
                (0.263, 0.628, 0.547, -0.27),
                (0.521, 0.535, 0.431, -0.176),
                (0.878, 0.474, 0.379, -0.124),
                (1.283, 0.414, 0.334, -0.054),
                (1.504, 0.317, 0.267, 0.036),
                (1.625, 0.147, 0.174, 0.049),
            ],
            t,
        )
        f = 0.024 * sin(11 * a + 6 * t) + 0.013 * cos(33 * a - 3 * t)
        w = (
            mix(f"Hem.{s}", f"Cape.{s}", ease((t - 0.147) * 3.78))
            if t < 0.619
            else mix(f"Cape.{s}", "Chest", ease((t - 0.619) * 3.41))
        )
        return (
            p(
                (r + f) * sin(a),
                o + (d + f) * cos(a),
                z + 0.077 * cos(7 * a) * (1 - t) ** 4,
            ),
            w,
            (t, v),
        )

    grid(44, 106, lambda t, v: mantle(t * 0.729, v), fur)
    grid(24, 106, lambda t, v: mantle(0.729 + 0.271 * t, v), ruff)
    for i in range(428):
        t, v = rf(0.043, 0.99), rf(0, 1)
        u, w, _ = mantle(t, v)
        a = s * (1.013 + 2.179 * v - 0.33 * t)
        d = p(sin(a), cos(a), 0.4 * t)
        r = rf(0.003, 0.012)
        arc(
            [u, u + d * 0.012 - 0.027 * Z, u + d * 0.016 - rf(0.049, 0.111) * Z],
            lambda t: r * (1 - t),
            w,
            rng.choice([fur, strap, wool, ruff if t > 0.71 else fur]),
            8,
            5,
        )
    for i in range(3):
        arc(
            [
                base + 0.36 * Z,
                p(0.141 * s, 0.021, 1.618 + 0.009 * i),
                p(0.148 * s, 0.211, 1.496),
                p(0.173 * s, 0.176, 1.178),
                p(0.229 * s, -0.137, 1.026),
            ],
            0.021,
            body,
            rope,
            31,
            8,
        )
    arc(
        [p(0.16 * s, 0.202, 1.475), p(0.073 * s, 0.248, 1.451), p(0, 0.256, 1.467)],
        0.011,
        body,
        rope,
    )
    a, k, b = legs[s]
    thigh, shin, foot = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc([a, k], lambda t: 0.097 + 0.018 * sin(16 * t), thigh, olive, 21, 18)
    egg(k, 0.107, 0.109, 0.096, shin, olive)
    arc([k, b], lambda t: 0.088 + 0.013 * cos(32 * t) - 0.028 * t, shin, olive, 37, 18)
    post(k.lerp(b, 0.611), b, 0.076, shin, hide)
    for j in range(4):
        u = k.lerp(b, 0.693 + 0.094 * j)
        ring(u, 0.078 * X, 0.078 * Y + 0.023 * cos(j * 3) * Z, 0.007, shin, rope)
    u = b + p(0, 0.071, -0.049)
    egg(u, 0.086, 0.153, 0.057, foot, skin, 24)
    egg(u - 0.037 * Z, 0.096, 0.174, 0.032, foot, hide, 24)
    for j in range(5):
        egg(u + p((j - 2) * 0.029, 0.136, -0.007), 0.017, 0.034, 0.023, foot, skin)
        arc(
            [
                u + p(-0.078, -0.055, 0.016),
                u + p(0, 0.038 * j - 0.038, 0.071),
                u + p(0.078, 0.093, 0.014),
            ],
            0.009,
            foot,
            rope,
            13,
            6,
        )
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.081 + 0.009 * sin(23 * t), arm, navy, 31, 16)
    egg(a, 0.087, 0.097, 0.092, arm, navy)
    egg(k, 0.076, 0.079, 0.079, low, navy)
    arc([k, b], lambda t: 0.071 + 0.009 * cos(21 * t), low, navy, 28, 17)
    egg(b, 0.055, 0.061, 0.049, hand, skin)
    for i in range(4):
        u = b + p((i - 1.5) * 0.021, 0.027, -0.021 if s < 0 else 0.021)
        arc(
            [
                u,
                u + p(0, 0.041, -0.012),
                u + p(0, 0.076, 0.026 * -s),
                u + p(0.008, 0.064, 0.056 * -s),
            ],
            0.014,
            hand,
            skin,
            15,
            8,
        )
    arc([b, b + p(0.053, 0.041, 0.021), b + p(0.049, 0.077, 0.047)], 0.018, hand, skin)
w = group("Shell")
mother = patina("Moon nacre", (0.683, 0.554, 0.472), 0.271, 0.197, 0.167, 0.319)


def spiral(t):
    a = 37 * t
    return shell + p(
        0.057 * cos(a) * (1 - t), 0.059 * sin(a) * (1 - t), 0.156 * t - 0.052
    )


tube(spiral, lambda t: 0.041 * (1 - t) + 0.003, w, mother, 194, 14)
for i in range(42):
    t = i / 42
    u = spiral(t)
    d = (spiral(t + 0.001) - u).normalized()
    e = d.orthogonal().normalized()
    r = 0.041 * (1 - t) + 0.004
    ring(u, r * e, r * d.cross(e), 0.0021, w, brass, 15, 4)
for s in sides:
    u = shell + p(0.046 * s, 0.061, 0)
    w = group(f"Knot.{s}")
    for j in sides:
        tube(
            lambda t: u
            + p(0.009 * cos(t * 16) * j, 0.009 * sin(t * 16) * j, -0.231 * t),
            0.006,
            w,
            pearl if j > 0 else raw,
            31,
            6,
        )
    bead(u - 0.234 * Z, 0.014, w, rope)
    for i in range(13):
        v = u + p(rf(-0.018, 0.018), rf(-0.018, 0.018), -0.298)
        post(u - 0.234 * Z, v, 0.002, w, raw, 5)
w = group("Plane")
for i in range(4):
    u = plane + p((i - 1.5) * 0.028, 0, -0.052)
    post(u - 0.169 * F, u + 0.176 * F, 0.026, w, hide, 6)
post(plane - 0.136 * F, plane - 0.136 * F + 0.097 * Z, 0.024, w, hide)
arc(
    [
        plane - 0.12 * F,
        plane - 0.098 * F + 0.072 * Z,
        plane + 0.017 * F + 0.063 * Z,
        plane + 0.024 * F,
    ],
    0.022,
    w,
    hide,
)
post(plane + 0.082 * F - 0.051 * Z, plane + 0.043 * F + 0.081 * Z, 0.029, w, steel, 6)
bead(plane + 0.142 * F, 0.028, w, hide)
wood = patina("Wreck oak", (0.116, 0.052, 0.016), 0.726, 0, 0.338)
linen = patina("Sailcloth", (0.472, 0.372, 0.248), 0.788, 0, 0.28)
for i in range(7):
    w = group("Frame" if i < 4 else "Upper" if i < 6 else "Seventh")
    u = base + 0.166 * i * Z
    for s in sides:
        a = u + 0.172 * s * F
        post(a - 0.337 * X, a + 0.337 * X, 0.028, w, wood, 6)
        for j in sides:
            b = a + j * 0.321 * X
            post(b - 0.038 * Z, b + 0.144 * Z, 0.026, w, wood, 6)
            stud(b + 0.021 * s * F, s * F, 0.011, w)
            arc(
                [
                    b + 0.079 * Z,
                    b + 0.117 * Z - s * 0.172 * F,
                    b + 0.079 * Z - s * 0.344 * F,
                ],
                0.023,
                w,
                wood,
                17,
                7,
            )
    for j in range(12):
        a = u + 0.048 * (j - 5.5) * X
        post(a - 0.164 * F, a + 0.164 * F, 0.027, w, wood, 6)
    egg(u + 0.044 * Z, 0.326, 0.186, 0.051, w, linen, 24)
    egg(u + p(0.221, 0, 0.093), 0.092, 0.136, 0.036, w, pearl)
    for j in range(4):
        a = u + p(0.162 - 0.113 * j, 0, 0.082)
        arc([a - 0.146 * F, a + 0.034 * Z, a + 0.141 * F], 0.009, w, rope, 14, 6)
    if i == 6:

        def cloth(t, v):
            a = pi * t
            return (
                u
                + p(
                    0.132 - 0.594 * t,
                    0.298 * (v - 0.5),
                    0.096 + 0.044 * sin(12 * v) * sin(a) + 0.089 * sin(a),
                ),
                group("Sheet"),
                (t, v),
            )

        grid(31, 29, cloth, linen)
for s in sides:
    for j in range(3):
        u = base + p(0.176 * s + 0.013 * j, -0.196, 0)
        post(u, u + 0.567 * Z, 0.012, group("Frame"), rope, 7)
        post(u + 0.567 * Z, u + 0.942 * Z, 0.012, group("Upper"), rope, 7)
h.finish("A berth for her")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.218, 0.274, 0.393)
    pour = beat("Attack", 0.312, 0.456, 0.524, 0.876)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    shift = p(
        0.029 * walk * sin(q),
        0.144 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.049 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + 0.213 * pour - 0.293 * count + 0.171 * recoil) @ Q(
        X, 0.108 * pour - 0.14 * win + 0.114 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, -0.093 + 0.055 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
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
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.022 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(
            f"Lock.{s}",
            Q(X, -0.16 + 0.159 * sin(q + s) - 0.231 * pour)
            @ Q(Y, 0.107 * cos(2 * q + s)),
        )
        key(
            f"End.{s}",
            Q(Y, 0.131 * sin(q + s) - 0.268 * s * pour) @ Q(X, -0.104 - 0.181 * pour),
        )
        key(
            f"Cape.{s}",
            Q(Y, -s * (0.051 + 0.038 * sin(q + s) + 0.163 * pour))
            @ Q(X, 0.063 * walk * sin(phase)),
        )
        key(
            f"Hem.{s}",
            Q(Y, -s * (0.087 + 0.056 * sin(q + s) + 0.17 * pour))
            @ Q(X, 0.104 * walk * sin(phase)),
        )
        key(
            f"Knot.{s}",
            Q(Y, 0.19 * sin(q + s)) @ Q(X, 0.244 * sin(q + s) - 0.574 * pour),
        )
    for s, (a, k, b) in arms.items():
        if s > 0:
            delta = p(
                0.026 * sin(q) - 0.112 * pour,
                -0.154 * count + 0.224 * pour,
                0.018 * cos(q)
                + 0.183 * count
                + 0.271 * pour
                + 0.214 * win
                - 0.119 * fall,
            )
            hand = Q(Y, 0.058 * sin(q) + 0.131 * count) @ Q(
                X, 0.41 + 0.041 * sin(q) - 0.93 * pour
            )
        else:
            delta = p(
                0.039 * sin(q) - 0.099 * count,
                0.034 * cos(q) + 0.203 * pour,
                0.029 * sin(q) + 0.099 * count - 0.093 * fall + 0.181 * win,
            )
            hand = Q(Z, 0.084 * cos(q) + 0.12 * count) @ Q(
                X, -0.426 - 0.162 * win + 0.287 * fall
            )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    key("Frame", Q(X, 0.024 * cos(q) - 0.117 * count + 0.094 * pour))
    key("Upper", Q(Y, 0.057 * sin(q) + 0.088 * count) @ Q(X, 0.041 * cos(q)))
    raiseup = beat("Attack", 0.062, 0.277, 0.794, 0.96)
    send = beat("Attack", 0.271, 0.528, 0.537, 0.823)
    key(
        "Seventh",
        Q(Z, -0.257 * send) @ Q(X, 0.411 * send),
        p(
            -0.357 * send,
            2.214 * send,
            0.397 * raiseup - 1.378 * send + 0.37 * sin(pi * send),
        ),
    )
    key(
        "Sheet",
        Q(X, 0.123 * cos(q) + 0.955 * raiseup)
        @ Q(Y, 0.063 * cos(2 * q) + 0.535 * send),
    )


bake(rig, tuple(counts.values()), pose)
