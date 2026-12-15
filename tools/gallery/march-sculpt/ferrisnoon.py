"""Ferris Noon • Porters of the Ember Gate. Blender 4.3 -- ferris_noon/model.glb.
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
rng = random.Random(84053)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Ferris Noon", bpy.data.armatures.new("Porters of the Ember Gate")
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
head = p(0.019, 0.111, 1.849)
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
    a = p(0.229 * s, 0.064, 1.568)
    k = p(s * 0.369, 0.149, 1.219 + 0.084 * s)
    b = p(-0.066 + 0.379 * s, 0.341 + 0.163 * s, 1.199 + 0.244 * s)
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
    u = head + p(0.123 * s, 0.021, 0.018)
    joint(f"Curl.{s}", u, u - 0.212 * Z, "Head")
    joint(f"End.{s}", u - 0.212 * Z, u - 0.42 * Z, f"Curl.{s}")
    u = p(0.293 * s, 0.029, 1.531)
    joint(f"Cape.{s}", u, u - 0.677 * Z, "Chest")
    joint(f"Edge.{s}", u - 0.677 * Z, u - 1.178 * Z, f"Cape.{s}")
clasp = arms[1][2] + p(0, 0.057, 0.006)
joint("Tongs", clasp, clasp + 0.291 * Z, "Hand.1")
flower = clasp + p(0, 0.126, 0.357)
joint("Marigold", flower, flower + 0.138 * Z, "Tongs")
string = arms[-1][2] + p(0, 0.066, 0.002)
joint("Cord", string, string - 0.041 * Z, "Hand.-1")
for i in range(7):
    u = string - 0.041 * Z - i * 0.096 * Z
    joint(f"Card.{i}", u, u - 0.096 * Z, "Cord" if not i else f"Card.{i-1}")
base = p(0, -0.376, 1.048)
joint("Creel", base, base + 0.71 * Z, "Chest")
for i in range(13):
    joint(f"Ember.{i}", flower, flower + 0.036 * Z, "Root")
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
            * (1 + (0.056 if name == "Umber" else 0.164) * f[:, :, None])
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
skin = patina("Umber", (0.115, 0.036, 0.017), 0.628, 0, 0.149)
raw = patina("Inflamed graft", (0.191, 0.042, 0.026), 0.55, 0, 0.227)
blood = patina("Dried blood", (0.089, 0.008, 0.004), 0.428)
scar = patina("Keloid", (0.151, 0.042, 0.023), 0.71)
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


lip = patina("Rosewood", (0.132, 0.027, 0.018), 0.477)
curl = patina("Soaked curl", (0.012, 0.007, 0.008), 0.244)
salt = patina("Ash grey", (0.209, 0.174, 0.151), 0.671)


def visage(t, v):
    a = v * tau
    z, r, d, o = profile(
        [
            (-0.166, 0.001, 0.001, 0.071),
            (-0.135, 0.072, 0.063, 0.072),
            (-0.099, 0.109, 0.083, 0.044),
            (-0.064, 0.115, 0.093, 0.032),
            (-0.026, 0.129, 0.11, 0.014),
            (0.008, 0.115, 0.114, 0.008),
            (0.071, 0.117, 0.122, -0.006),
            (0.131, 0.107, 0.094, -0.016),
            (0.162, 0.051, 0.049, -0.014),
            (0.17, 0.001, 0.001, 0),
        ],
        t,
    )
    x = r * sin(a)
    y = (
        o
        + d * cos(a)
        + max(0, cos(a)) ** 3
        * (
            0.018 * gauss(abs(x) - 0.071, z + 0.037, 0.031, 0.018)
            - 0.018 * gauss(abs(x) - 0.072, z + 0.076, 0.029, 0.034)
            + 0.022 * gauss(x, z + 0.084, 0.06, 0.018)
            - 0.021 * gauss(abs(x) - 0.049, z, 0.024, 0.021)
            + 0.016 * gauss(abs(x) - 0.043, z - 0.028, 0.031, 0.014)
        )
    )
    return head + p(x, y, z), mask, (t, v)


grid(73, 76, visage, skin)


def nose(t, v):
    z, y, d, r = profile(
        [
            (-0.068, 0.143, 0.003, 0.002),
            (-0.057, 0.151, 0.024, 0.022),
            (-0.048, 0.15, 0.033, 0.026),
            (-0.029, 0.132, 0.026, 0.018),
            (0.012, 0.114, 0.022, 0.017),
            (0.043, 0.111, 0.011, 0.018),
        ],
        t,
    )
    return head + p(r * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(31, 26, nose, skin)
egg(head + p(0, 0.143, -0.089), 0.031, 0.009, 0.009, mask, blood)
for j in sides:
    tube(
        lambda t: head
        + p(
            0.092 * (t - 0.5),
            0.153 - 0.028 * (2 * t - 1) ** 2,
            -0.088
            - 0.006 * (2 * t - 1) ** 2
            + j * 0.008 * sin(pi * t)
            - 0.002 * cos(4 * pi * t),
        ),
        lambda t: 0.009 * sin(t * pi),
        mask if j > 0 else chin,
        lip,
        27,
        8,
    )
for s in sides:
    egg(head + p(0.026 * s, 0.148, -0.051), 0.018, 0.019, 0.012, mask, skin)
    egg(head + p(0.023 * s, 0.161, -0.057), 0.009, 0.005, 0.004, mask, soot)
    egg(head + p(0.119 * s, -0.007, -0.026), 0.028, 0.031, 0.046, mask, skin)
    u = head + p(0.046 * s, 0.101, 0.003)
    w = group(f"Eye.{s}")
    egg(u, 0.024, 0.016, 0.013, w, pearl, 22)
    egg(u + p(0.001 * s, 0.014, 0.004), 0.01, 0.005, 0.011, w, chestnut)
    egg(u + p(0.001 * s, 0.017, 0.004), 0.006, 0.003, 0.007, w, pitch)
    bead(u + p(0.003, 0.02, 0.007), 0.002, w, pearl)
    for j in sides:

        def lid(t):
            return u + p(
                s * 0.057 * (t - 0.5),
                0.016 - 0.014 * t + 0.009 * sin(t * pi),
                0.003 - 0.005 * t + j * 0.009 * sin(pi * t),
            )

        tube(lid, 0.005, mask, skin, 23, 7)
        tube(lambda t: lid(t) + 0.005 * F, 0.0016, mask, soot, 23, 5)
    for i in range(26):
        a = u + p(-0.034 * s, 0.021, rf(0.022, 0.032))
        arc(
            [
                a,
                a + p(0.029 * s, 0.001, 0.004),
                a + p(0.062 * s, -0.019, -0.009),
                a + p(0.091 * s, -0.058, -0.021),
            ],
            lambda t: 0.002 * sin(t * pi),
            mask,
            curl,
            17,
            5,
        )
    for i in range(3):
        arc(
            [
                u + p(-0.019 * s, 0.014, -0.009),
                u + p(0.017 * s, 0.012, -0.017 - 0.004 * i),
                u + p(0.049 * s, -0.037, -0.011 - 0.004 * i),
            ],
            0.0008,
            mask,
            hide,
        )
    for i in range(354):
        t = rf(0.063, 0.289)
        v = rf(0.003, 0.21)
        a = visage(t, v * s)[0]
        if t > 0.154 and abs((a - head).x) < 0.042:
            continue
        arc(
            [
                a,
                a + p(0.004 * s, 0.006, -0.008),
                a + p(-0.006 * s, 0.006, rf(-0.024, -0.007)),
            ],
            lambda t: 0.0017 * (1 - t),
            chin,
            rng.choice([curl, soot, salt]),
            7,
            5,
        )
    for i in range(46):
        a = head + p(s * rf(0.006, 0.019), 0.142, rf(-0.079, -0.066))
        arc(
            [
                a,
                a + p(0.019 * s, 0.011, -0.004),
                head + p(s * rf(0.034, 0.059), 0.118, rf(-0.103, -0.087)),
            ],
            lambda t: 0.0016 * (1 - t),
            mask,
            soot,
            11,
            5,
        )
    for i in range(69):
        y = rf(-0.113, 0.065)
        a = head + p(
            s * rf(0.004, 0.074),
            y,
            0.169 - 0.067 * (y / 0.122) ** 2 + rf(-0.011, 0.012),
        )
        length = rf(0.094, 0.422)

        def coil(t):
            b = path(
                [
                    a,
                    head + p(0.097 * s, 0.017 + y, 0.139 - 0.051 * (y / 0.122) ** 2),
                    head + p(0.137 * s, 0.021 + y, 0.046),
                    head + p(0.129 * s, 0.024 + y, -0.09),
                    head + p(0.162 * s, 0.086 + y, -length),
                ],
                t,
            )
            return b + p(
                0.012 * cos(39 * t + i), 0.016 * sin(39 * t + i), 0.021 * sin(8 * t)
            )

        tube(
            coil,
            lambda t: 0.01 * (1 - t**4),
            lambda t: (
                mix("Head", f"Curl.{s}", ease((t - 0.51) * 8))
                if t < 0.72
                else mix(f"Curl.{s}", f"End.{s}", ease((t - 0.72) * 5))
            ),
            curl if i % 4 else soot,
            46,
            6,
        )
for i in range(43):
    x = rf(-0.127, 0.126)
    y = rf(-0.149, -0.108)
    length = rf(0.173, 0.344)
    tube(
        lambda t: head
        + p(
            x + 0.016 * cos(33 * t + i),
            y + 0.067 * (1 - t) ** 2 + 0.01 * sin(33 * t + i),
            0.097 - length * t,
        ),
        lambda t: 0.008 * (1 - t * t),
        mask,
        curl,
        23,
        5,
    )
navy = patina("Coal doublet", (0.022, 0.011, 0.009), 0.869, 0, 0.217)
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
            (1.568, 0.229, 0.149, 0.069),
            (1.63, 0.098, 0.096, 0.089),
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
for i in range(11):
    u, w, _ = coat(0.037 + 0.088 * i, 0)
    stud(u, F, 0.011, w)
for j in range(2):
    ring(p(0, 0.018, 0.983 + 0.036 * j), 0.22 * X, 0.193 * Y, 0.024, waist, hide, 46, 7)
red = patina("Smouldering cape", (0.163, 0.008, 0.009), 0.873, 0, 0.283)
border = patina("Charred edge", (0.043, 0.007, 0.008), 0.914, 0, 0.165)
for s in sides:

    def mantle(t, v, j=0):
        a = s * (1.19 + 2.059 * v - 0.419 * t)
        z, r, d, o = profile(
            [
                (0.337, 0.671, 0.541, -0.227),
                (0.641, 0.562, 0.455, -0.158),
                (1.189, 0.457, 0.378, -0.063),
                (1.507, 0.367, 0.273, 0.038),
                (1.694, 0.131, 0.14, 0.061),
            ],
            t,
        )
        f = 0.028 * sin(17 * a + 5 * t) + 0.016 * cos(38 * a + 4 * t) + 0.046 * j
        w = (
            mix(f"Edge.{s}", f"Cape.{s}", ease((t - 0.132) * 4))
            if t < 0.654
            else mix(f"Cape.{s}", "Chest", ease((t - 0.654) * 3.76))
        )
        return (
            p(
                (r + f) * sin(a),
                o + (d + f) * cos(a),
                z + (0.096 * sin(11 * a) + 0.035 * cos(67 * a)) * (1 - t) ** 4,
            ),
            w,
            (t, v),
        )

    grid(44, 139, mantle, red)
    for j in range(1, 4):

        def fold(t, v):
            u, w, _ = mantle(0.582 + 0.127 * j + 0.181 * t, v, j * 0.481)
            return u - 0.121 * (1 - t) * (1 + 0.214 * sin(v * 49)) * Z, w, (t, v)

        grid(16, 107, fold, red if j != 2 else border)
    for i in range(371):
        u, w, _ = mantle(rf(0.021, 0.978), rf(0, 1))
        bead(
            u,
            rf(0.003, 0.012),
            w,
            rng.choice([border, border, fire, glass, iron]),
        )
    arc(
        [
            base + 0.256 * Z,
            p(0.171 * s, 0.016, 1.661),
            p(0.179 * s, 0.227, 1.488),
            p(-0.119 * s, 0.213, 1.062),
            p(-0.209 * s, -0.148, 1.056),
        ],
        0.029,
        body,
        rope,
        33,
        8,
    )
    stud(p(0.177 * s, 0.21, 1.523), F, 0.037, body)
    arc(
        [
            head + p(0.104 * s, -0.019, -0.224),
            p(0.101 * s, 0.19, 1.529),
            p(0, 0.244, 1.354),
        ],
        0.006,
        body,
        bright,
    )
egg(p(0, 0.254, 1.361), 0.043, 0.017, 0.051, body, bright)
ring(p(0, 0.272, 1.361), 0.037 * X, 0.043 * Z, 0.006, body, brass)
for s in sides:
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.091 + 0.021 * sin(t * pi) - 0.01 * t**4,
        thigh,
        strap,
        21,
        21,
    )
    egg(k, 0.099, 0.092, 0.099, shin, strap)
    arc([k, b], lambda t: 0.087 + 0.013 * sin(27 * t) - 0.026 * t, shin, strap, 31, 16)
    post(k.lerp(b, 0.239), b, 0.071, shin, hide, 20)
    for j in range(3):
        u = k.lerp(b, 0.36 + 0.218 * j)
        ring(u, 0.072 * X, 0.072 * Y + 0.009 * Z, 0.011, shin, strap, 24)
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.089, 0.158, 0.071, shoe, hide, 22)
    egg(o - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    for j in range(6):
        u = o + p(0, 0.052 + j * 0.017, 0.061)
        arc([u - 0.047 * X, u + 0.016 * Z, u + 0.045 * X], 0.004, shoe, bright, 7, 4)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.093 + 0.015 * sin(17 * t), arm, wool, 24, 15)
    egg(a, 0.09, 0.106, 0.078, arm, wool)
    egg(k, 0.079, 0.086, 0.091, arm, wool)
    arc([k, b], lambda t: 0.053 + 0.018 * sin(t * 4), low, hide, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.039 + 0.067 * i)
        ring(
            u,
            x * (0.072 - 0.002 * i),
            y * (0.072 - 0.002 * i),
            0.021,
            low,
            strap if i == 4 else wool,
        )
    egg(b, 0.055, 0.062, 0.051, hand, skin)
    if s < 0:
        for i in range(4):
            a = b + p(0.024 - 0.018 * i, 0.024, 0.027)
            arc(
                [
                    a,
                    a + p(0, 0.045, 0.012),
                    a + p(0, 0.106, 0.005),
                    a + p(0, 0.098, -0.039),
                    a + p(0, 0.055, -0.048),
                ],
                0.015,
                hand,
                skin,
                17,
                8,
            )
        arc(
            [b + 0.036 * X, b + p(0.041, 0.043, -0.034), b + p(0.018, 0.091, -0.043)],
            0.018,
            hand,
            skin,
        )
    else:
        for i in range(4):
            a = b + p(0.019 - 0.019 * i, 0.018, -0.018)
            arc(
                [
                    a,
                    a + p(0.006, 0.093, -0.016),
                    a + p(0.031, 0.122, 0.027),
                    a + p(0.041, 0.117, 0.068 - 0.015 * i),
                ],
                0.014,
                hand,
                skin,
                13,
                8,
            )
        arc(
            [b + 0.033 * X, b + p(0.063, 0.061, 0.029), b + p(0.078, 0.062, 0.096)],
            0.017,
            hand,
            skin,
        )
w = group("Creel")
willow = patina("Burnt osier", (0.092, 0.032, 0.011), 0.746, 0, 0.462)


def basket(t, v):
    a = v * tau
    return base + p(
        (0.268 + 0.123 * t) * sin(a),
        (0.189 + 0.109 * t) * cos(a) - 0.022 * t,
        t * 0.714,
    )


grid(27, 59, lambda t, v: (basket(t, v), w, (t, v)), willow)
for i in range(36):
    a = tau * i / 36
    tube(
        lambda t: basket(t, i / 36) + 0.009 * p(sin(a), cos(a), 0),
        0.012,
        w,
        hide,
        12,
        6,
    )
for i in range(39):
    tube(
        lambda t: basket(i / 38, t)
        + (0.012 + 0.012 * cos(18 * tau * t + pi * i))
        * p(sin(t * tau), cos(t * tau), 0),
        0.009,
        w,
        willow if i % 3 else rope,
        99,
        5,
    )
for i in range(183):
    a = rf(0, tau)
    r = rf(0.02, 1)
    u = base + p(
        0.351 * r * sin(a),
        0.244 * r * cos(a) - 0.028,
        0.713 + 0.111 * (1 - r) + rf(-0.041, 0.047),
    )
    egg(u, 0.051, 0.046, 0.064, w, rng.choice([wool, strap, salt, iron]), 9)
    if i % 6 == 0:
        bead(u + 0.061 * Z, 0.009, w, fire)
egg(base, 0.269, 0.194, 0.026, w, willow)
w = group("Tongs")
for s in sides:
    arc(
        [
            clasp - 0.167 * Z,
            clasp + 0.013 * s * X,
            clasp + p(0.016 * s, 0.071, 0.184),
            clasp + p(0.051 * s, 0.102, 0.275),
            flower,
        ],
        0.012,
        w,
        iron,
        23,
        7,
    )
    stud(clasp + p(0.016 * s, 0.071, 0.184), s * X, 0.014, w)
w = group("Marigold")
u = flower + 0.119 * Z
post(flower - 0.059 * Z, u, 0.007, w, olive)
for s in sides:
    arc(
        [
            flower,
            flower + p(0.039 * s, 0.017, 0.03),
            flower + p(0.067 * s, 0.023, -0.021),
        ],
        lambda t: 0.014 * sin(t * pi),
        w,
        olive,
    )
for i in range(79):
    a = tau * i / 21
    r = 0.104 - 0.00089 * i
    arc(
        [
            u,
            u + p(0.77 * r * sin(a), 0.77 * r * cos(a), 0.027),
            u + p(r * sin(a), r * cos(a), 0.041 + 0.0002 * i),
        ],
        lambda t: 0.017 * sin(pi * t) ** 0.4,
        w,
        fire if i % 4 == 0 else sun,
        9,
        5,
    )
flax = patina("Paper", (0.564, 0.411, 0.232), 0.668, 0, 0.136)
post(string, string - 0.042 * Z, 0.004, group("Cord"), rope)
for i in range(7):
    u = string - (0.041 + i * 0.096) * Z
    w = group(f"Card.{i}")
    for s in sides:
        post(u, u + p(0.041 * s, 0, -0.027), 0.003, w, rope)
        post(u + p(0.041 * s, 0, -0.027), u - 0.096 * Z, 0.003, w, rope)

        def paper(t, v):
            return (
                u + p((t - 0.5) * 0.116, 0.026 * v * s, -0.026 - 0.069 * v),
                w,
                (t, v),
            )

        grid(2, 2, paper, flax)
    o = u + p(0, 0.013, -0.054)
    post(o, o + p(0.009, 0.013, -0.033), 0.002, w, olive)
    for j in range(11):
        a = j * tau / 11
        bead(o + p(0.013 * sin(a), 0.005, 0.011 * cos(a)), 0.005, w, rust)
    bead(o + 0.006 * F, 0.009, w, brass)
for i in range(13):
    w = group(f"Ember.{i}")
    for j in range(9):
        a = tau * j / 9
        egg(
            flower + p(0.028 * cos(a), 0.011, 0.031 * sin(a)),
            0.014,
            0.011,
            0.019,
            w,
            sun if j % 3 else fire,
        )
h.finish("The years between")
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
            f"Curl.{s}",
            Q(X, -0.149 + 0.128 * sin(q + s) - 0.192 * pour)
            @ Q(Y, 0.087 * cos(2 * q + s)),
        )
        key(
            f"End.{s}",
            Q(Y, 0.103 * sin(q + s) - 0.134 * s * pour) @ Q(X, -0.084 - 0.128 * pour),
        )
        key(
            f"Cape.{s}",
            Q(Y, -s * (0.062 + 0.036 * sin(q + s) + 0.173 * pour))
            @ Q(X, 0.062 * walk * sin(phase)),
        )
        key(
            f"Edge.{s}",
            Q(Y, -s * (0.095 + 0.043 * sin(q + s) + 0.137 * pour))
            @ Q(X, 0.108 * walk * sin(phase)),
        )
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.024 * sin(q) - 0.054 * pour,
                0.173 * count + 0.174 * pour,
                0.021 * cos(q)
                + 0.155 * count
                + 0.243 * pour
                + 0.347 * win
                + 0.052 * fall,
            )
            hand = Q(Y, 0.042 * sin(q) + 0.121 * count) @ Q(X, 0.063 * sin(q))
        else:
            delta = p(
                0.039 * sin(q) + 0.128 * count - 0.149 * pour,
                -0.131 * count + 0.313 * pour,
                0.029 * sin(q)
                + 0.329 * count
                - 0.092 * fall
                + 0.178 * win
                - 0.236 * pour,
            )
            hand = Q(Y, 0.097 * cos(q) + 0.184 * count) @ Q(
                X, 0.019 - 0.481 * count + 1.14 * pour
            )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    key("Creel", Q(X, 0.027 * sin(q) - 0.126 * count + 0.102 * pour))
    key("Marigold", Q(Y, 0.14 * cos(2 * q)) @ Q(X, 0.128 * sin(2 * q) - 0.434 * pour))
    for i in range(7):
        key(
            f"Card.{i}",
            Q(Y, 0.171 * cos(q - 0.7 * i) - 0.079 * pour)
            @ Q(X, 0.098 * sin(q + 0.29 * i) - 0.138 * count + 0.114 * pour),
        )
    for i in range(13):
        peak = 0.495 + 0.009 * i
        r = beat("Attack", peak - 0.173, peak, peak + 0.005, peak + 0.178)
        life = beat("Attack", peak - 0.171, peak - 0.092, peak + 0.01, peak + 0.093)
        key(
            f"Ember.{i}",
            Q(X, r * 5) @ Q(Y, sin(q + i)),
            p(
                -0.049 + r * (-0.259 + 0.334 * sin(i * 1.51)),
                0.647 + r * (1.128 + 0.201 * (i == 6)),
                0.019 + r * (0.319 * cos(i) - 0.832) + 0.154 * sin(pi * r),
            ),
        )
        f = rig.pose.bones[f"Ember.{i}"]
        f.scale = (0.001 + life,) * 3
        f.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
