"""Prent Lowes • Root Choir. Blender 4.3 -- prent_lowes/model.glb.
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
rng = random.Random(67131)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Prent Lowes", bpy.data.armatures.new("Root Choir"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, -0.018, 0.964)
chest = p(0, 0.021, 1.183)
head = p(0.009, 0.078, 1.871)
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
    a = p(0.198 * s, 0.018, 1.571)
    k = p(s * 0.319, 0.106, 1.296)
    b = p(0.314 * s + 0.091, 0.311, 1.577 - 0.126 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
pear = arms[-1][2] + p(0.021, 0.064, 0.089)
joint("Pear", pear, pear + 0.101 * Z, "Hand.-1")
wick = pear + 0.083 * Z
joint("Flame", wick, wick + 0.068 * Z, "Pear")
beam = arms[1][2] + p(0.067, 0.071, -0.276)
joint("Balance", beam, beam + 0.129 * X, "Hand.1")
for s in sides:
    u = beam + 0.164 * s * X
    joint(f"Pan.{s}", u, u - (0.321 + 0.044 * s) * Z, "Balance")
    u = p(s * 0.074, 0.178, 1.545)
    joint(f"Ruffle.{s}", u, u - 0.212 * Z, "Chest")
    u = arms[s][1].lerp(arms[s][2], 0.681)
    joint(f"Cuff.{s}", u, u - 0.169 * Z, f"Forearm.{s}")
bell = head + p(0.143, 0.007, -0.022)
joint("Horn", bell, bell + 0.258 * X, "Head")
for i in range(3):
    u = bell + 0.276 * X + 0.119 * F
    joint(f"Call.{i}", u, u + 0.262 * F, "Horn")
u = head + p(0, 0.147, -0.138)
joint("Beard", u, u - 0.112 * Z, "Jaw")
u = p(-0.191, 0.127, 0.993)
joint("Purse", u, u - 0.197 * Z, "Root")
joint("Tie", p(0, 0.189, 1.546), p(0, 0.197, 1.261), "Chest")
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
            * (1 + (0.056 if name == "Weathered umber" else 0.164) * f[:, :, None])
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
skin = patina("Weathered umber", (0.099, 0.037, 0.016), 0.464, 0, 0.149)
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
            (-0.169, 0.001, 0.001, 0.087),
            (-0.125, 0.058, 0.052, 0.066),
            (-0.087, 0.092, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.118, 0.123, 0.014),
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
        0.02 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.006 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.017 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
mark = patina("Port wine", (0.121, 0.012, 0.032), 0.671, 0, 0.26)
lip = patina("Cold rose", (0.132, 0.04, 0.023), 0.596, 0, 0.031)
blonde = patina("Salt gold", (0.291, 0.193, 0.109), 0.749, 0, 0.187)
hood = patina("Storm hood", (0.089, 0.099, 0.127), 0.794, 0, 0.13)
mulberry = patina("Mulberry", (0.109, 0.018, 0.029), 0.694, 0, 0.169)
spume = patina("Sea foam", (0.244, 0.681, 0.814), 0.234, 0.131, 0, 0.839)


def bridge(t, v):
    z, y, w, d = profile(
        [
            (-0.062, 0.151, 0.001, 0.002),
            (-0.057, 0.155, 0.011, 0.014),
            (-0.046, 0.148, 0.029, 0.046),
            (-0.031, 0.139, 0.023, 0.034),
            (-0.013, 0.129, 0.013, 0.029),
            (0.028, 0.111, 0.014, 0.025),
            (0.05, 0.097, 0.018, 0.017),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.119), 0.046, 0.039, 0.039, chin, skin)
lens = patina("Tea smoke", (0.067, 0.023, 0.002), 0.193, 0.427, 0.17)
pepper = patina("Pepper", (0.036, 0.027, 0.022), 0.76)
crease = patina("Furrow", (0.046, 0.014, 0.006), 0.72)
for s in sides:
    egg(head + p(0.021 * s, 0.145, -0.049), 0.016, 0.019, 0.013, mask, skin)
    egg(head + p(0.023 * s, 0.161, -0.056), 0.007, 0.004, 0.004, mask, crease)
    ear = head + p(0.115 * s, -0.007, -0.022)
    egg(ear, 0.029, 0.026, 0.047, mask, skin, 24)
    ring(ear + 0.016 * F, 0.024 * X, 0.044 * Z, 0.006, mask, skin)
    egg(ear + 0.021 * F, 0.013, 0.009, 0.022, mask, crease)
    w = group(f"Eye.{s}")
    u = head + p(0.048 * s, 0.109, 0.003)
    egg(u, 0.022, 0.012, 0.014, w, enamel)
    egg(u + 0.009 * F, 0.011, 0.005, 0.011, w, fog)
    for j in sides:
        arc(
            [u - 0.021 * s * X, u + 0.012 * F + 0.011 * j * Z, u + 0.026 * s * X],
            0.006,
            mask,
            skin,
        )
    for i in range(25):
        u = head + p(0.017 * s, 0.119, 0.028 + rf(0.001, 0.011))
        arc(
            [u, u + p(0.029 * s, -0.003, 0.007), u + p(0.072 * s, -0.037, -0.004)],
            lambda t: 0.0018 * (1 - t),
            mask,
            pepper if i % 3 else silver,
            14,
            4,
        )
    u = head + p(0.052 * s, 0.151, -0.001)
    ring(u, 0.04 * X - 0.006 * s * F, 0.039 * Z, 0.003, mask, brass, 36, 7)
    egg(u, 0.039, 0.007, 0.039, w, lens, 29)
    arc(
        [
            u + 0.037 * s * X,
            u + p(0.068 * s, -0.052, 0.003),
            ear + 0.033 * Z,
            ear + 0.019 * Y,
        ],
        0.0034,
        mask,
        brass,
        22,
        6,
    )
    for i in range(6):
        u = head + p(0.018 * s, 0.146, -0.061)
        arc(
            [
                u,
                u + p(0.028 * s, -0.012, -0.013),
                u + p(0.039 * s, -0.035, -0.048 - i * 0.003),
            ],
            0.0016,
            mask,
            skin if i % 2 else crease,
        )
arc(
    [head + p(-0.013, 0.156, 0), head + p(0, 0.176, 0.008), head + p(0.013, 0.156, 0)],
    0.0034,
    mask,
    brass,
)
for i in range(4):
    t = 0.53 + 0.026 * i
    tube(
        lambda v: visage(t + 0.006 * sin(8 * v), v * 0.212 - 0.106)[0],
        0.0016,
        mask,
        crease if i % 2 else skin,
        29,
        5,
    )


def lipline(t):
    return head + p(
        (t - 0.5) * 0.086,
        0.154 - 0.035 * (2 * t - 1) ** 2,
        -0.084 - 0.009 * (2 * t - 1) ** 2 - 0.0016 * cos(4 * t * pi),
    )


for j in sides:
    tube(
        lambda t: lipline(t) + j * 0.006 * sin(pi * t) * Z,
        lambda t: 0.001 + 0.007 * sin(t * pi),
        mask if j > 0 else chin,
        lip,
        27,
        9,
    )
tube(lambda t: lipline(t) + 0.006 * F, 0.0016, mask, crease, 29, 6)
for i in range(819):
    v = rf(0.132, 0.868)
    t = rf(0.503 + 0.15 * abs(2 * v - 1), 0.974)
    u = visage(t, v)[0]
    d = (u - head).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    ang = rf(0, tau)
    r = rf(0.005, 0.011)
    tube(
        lambda q: u
        + d * (0.001 + 0.008 * q)
        + r * (x * sin(ang + 11 * q) + y * cos(ang + 11 * q)),
        lambda q: 0.0036 * (1 - 0.6 * q),
        mask,
        silver if i % 6 == 1 else pepper,
        12,
        4,
    )
for i in range(146):
    a = head + p(rf(-0.032, 0.032), rf(0.135, 0.15), rf(-0.142, -0.115))
    arc(
        [
            a,
            a + p(rf(-0.008, 0.01), 0.021, -0.031),
            head + p(rf(-0.014, 0.018), 0.176 + rf(-0.006, 0.009), -0.193),
            head + p(0.019, 0.196, -0.218),
            head + p(0.003, 0.21, -0.227),
        ],
        lambda t: 0.0024 * (1 - t),
        group("Beard"),
        silver if i % 4 else pepper,
        17,
        4,
    )
w = group("Horn")


def trumpet(t, v):
    u, r = profile(
        [
            (0, 0.016),
            (0.274, 0.026),
            (0.622, 0.063),
            (0.832, 0.136),
            (0.955, 0.209),
            (1, 0.238),
        ],
        t,
    )
    a = tau * v
    x = 0.406 * u + 0.028 * sin(a * 8) * u**5
    d = 0.207 * u**3
    b = 0.941 * u**2
    r *= 1 + 0.086 * cos(a * 8) * u**3
    return (
        bell
        + p(x - r * cos(a) * sin(b), d + r * cos(a) * cos(b), r * sin(a) + 0.031 * u),
        w,
        (v, t),
    )


grid(53, 106, trumpet, brass)
for t in [0.127, 0.33, 0.37, 0.68, 0.998]:
    tube(lambda v: trumpet(t, v)[0], 0.005, w, bright if t > 0.9 else rust, 71, 6)
for i in range(16):
    tube(lambda t: trumpet(t, i / 16)[0], 0.002, w, brass if i % 2 else bright, 36, 4)
post(bell - 0.058 * X, bell + 0.032 * X, 0.019, mask, brass)
velvet = patina("Oxidised velvet", (0.009, 0.056, 0.044), 0.724, 0, 0.386)
lace = patina("Ivory lace", (0.42, 0.313, 0.204), 0.744, 0, 0.21)
silk = patina("Damson", (0.104, 0.012, 0.024), 0.581, 0, 0.241)
leaves = patina("Old braid", (0.244, 0.129, 0.033), 0.599, 0.196, 0.361)
tie = patina("Saffron", (0.447, 0.188, 0.014), 0.511, 0, 0.309)
arc(
    [chest, head - 0.136 * Z, head],
    lambda t: 0.081 + 0.014 * cos(t * 9),
    body,
    skin,
    31,
    22,
)
egg(chest + 0.047 * Z, 0.158, 0.146, 0.354, body, lace)
egg(root, 0.162, 0.124, 0.177, waist, silk)


def coat(t, v):
    r, d, z, h = profile(
        [
            (0.292, 0.238, 0.469, -0.029),
            (0.253, 0.208, 0.72, -0.022),
            (0.207, 0.193, 0.986, -0.019),
            (0.186, 0.172, 1.158, 0.011),
            (0.198, 0.191, 1.344, 0.018),
            (0.229, 0.144, 1.552, 0.038),
            (0.112, 0.092, 1.63, 0.048),
        ],
        t,
    )
    g = 0.098 + 0.531 * (max(0, 1 - 2.38 * t)) + 0.27 * ease((t - 0.55) * 3)
    a = g + v * (tau - 2 * g)
    f = 0.009 * cos(18 * a + 5 * t) + 0.003 * sin(52 * t + 2 * a)
    w = (
        mix("Root", f"Coat.{1 if v<.5 else -1}", 1 - ease(t * 2.984))
        if t < 0.344
        else mix("Root", "Chest", ease(t * 3 - 1))
    )
    return (
        p(
            (r + f) * sin(a),
            h + (d + f) * cos(a),
            z + 0.026 * sin(7 * a) * (1 - t) ** 4,
        ),
        w,
        (t, v),
    )


grid(56, 112, coat, velvet)
for v in [0, 0.013, 0.982, 0.995]:
    grid(64, 3, lambda t, q: coat(t, v + 0.005 * q), leaves)
for i in range(13):
    t = 0.332 + 0.024 * i
    u, w, _ = coat(t, 0.02)
    stud(u, F, 0.012, w)
for i in range(20):
    for j in range(7):
        v = (i + 0.31) / 20
        t = 0.026 + j * 0.131
        u, w, _ = coat(t, v)
        a, w1, _ = coat(t + 0.076, v + 0.011)
        mid = coat(t + 0.038, v + 0.002)[0]
        arc([u, mid, a], 0.0018, w, leaves, 8, 4)
        for k in range(2):
            e = coat(t + 0.041 + 0.027 * k, v + 0.018 * (-1) ** k)[0]
            oval(
                (mid + e) * 0.5, 0.006 * X, 0.006 * Y, 0.5 * (e - mid), leaves, w, 6, 4
            )
for s in sides:
    w = group(f"Ruffle.{s}")

    def ruff(t, v):
        return (
            p(
                s * (0.027 + 0.084 * v) + 0.01 * cos(6 * t),
                0.186 + 0.031 * sin(7 * t) + 0.018 * sin(v * 29 + 7 * t),
                1.529 - 0.208 * t + 0.019 * sin(t * 23 + v * 6),
            ),
            w,
            (t, v),
        )

    grid(34, 53, ruff, lace)
w = group("Tie")
egg(p(0, 0.166, 1.584), 0.054, 0.061, 0.051, w, tie)
for s in sides:
    arc(
        [
            p(0, 0.172, 1.597),
            p(0.057 * s, 0.176, 1.647),
            p(0.074 * s, 0.207, 1.618),
            p(0, 0.219, 1.576),
        ],
        0.024,
        w,
        tie,
        28,
        9,
    )
    arc(
        [
            p(0.017 * s, 0.217, 1.574),
            p(0.022 * s, 0.246, 1.497),
            p(0.059 * s, 0.229, 1.37 + 0.051 * s),
        ],
        lambda t: 0.029 + 0.008 * sin(13 * t),
        w,
        tie,
        39,
        12,
    )
w = group("Purse")
u = rig.data.bones["Purse"].head_local
egg(u - 0.107 * Z, 0.111, 0.072, 0.123, w, hide)
arc(
    [u, p(-0.129, 0.157, 1.224), p(0.144, 0.189, 1.545), p(0.127, 0.042, 1.619)],
    0.023,
    body,
    strap,
    42,
    8,
)
for s in sides:
    ring(u + p(s * 0.021, 0, 0.056), 0.024 * X, 0.026 * Z, 0.005, w, brass)
    post(u + p(0.021 * s, 0, 0.03), u + p(-0.024 * s, 0, -0.067), 0.006, w, steel)
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc([a, k], lambda t: 0.08 + 0.016 * sin(t * pi) - 0.01 * t**4, thigh, silk, 21, 21)
    egg(k, 0.099, 0.092, 0.099, shin, lace)
    arc([k, b], lambda t: 0.064 + 0.005 * sin(27 * t) - 0.011 * t, shin, lace, 31, 16)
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
    arc([a, k], lambda t: 0.071 + 0.015 * sin(17 * t), arm, velvet, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, velvet)
    egg(k, 0.079, 0.086, 0.091, arm, velvet)
    arc([k, b], lambda t: 0.044 + 0.009 * sin(t * 4), low, velvet, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.039 + 0.067 * i)
        ring(u, x * (0.072 - 0.002 * i), y * (0.072 - 0.002 * i), 0.021, low, velvet)
    egg(b, 0.044, 0.056, 0.047, hand, skin)
    u = rig.data.bones[f"Cuff.{s}"].head_local
    for j in range(3):

        def cuff(t, v):
            r = 0.043 + 0.037 * t + 0.011 * cos(tau * 14 * v + 0.4 * j)
            return (
                u
                + p(
                    r * cos(tau * v),
                    r * sin(tau * v),
                    -0.145 * t + 0.037 * j + 0.011 * sin(7 * tau * v),
                ),
                group(f"Cuff.{s}"),
                (v, t),
            )

        grid(11, 67, cuff, lace)
        tube(lambda v: cuff(0.984, v)[0], 0.002, group(f"Cuff.{s}"), leaves, 72, 5)
    for j in range(4):
        u = b + p((j - 1.5) * 0.022, 0.026, 0.012)
        if s < 0:
            end = pear + p((j - 1.5) * 0.024, 0.045, -0.021 + j * 0.009)
            arc(
                [u, u + p(0.002, 0.042, 0.014), u + p(0, 0.082, 0.038), end],
                lambda t: 0.011 - 0.003 * t,
                hand,
                skin,
                18,
                7,
            )
        else:
            end = u + p(0.052, 0.022, -0.033)
            arc(
                [u, u + p(0.029, 0.047, 0.021), u + p(0.051, 0.068, -0.006), end],
                0.011,
                hand,
                skin,
                18,
                7,
            )
        egg(end, 0.006, 0.008, 0.004, hand, lip)
    arc(
        [
            b,
            b + p(0.043 * s, 0.023, 0.018),
            b + p(0.029 * s, 0.063, 0.076 if s < 0 else -0.019),
        ],
        0.014,
        hand,
        skin,
    )
    toe = legs[s][2] + p(0, 0.161, -0.044)
    arc(
        [toe, toe + 0.088 * F, toe + p(0, 0.152, 0.052)],
        lambda t: 0.044 * (1 - t) + 0.004,
        shoe,
        hide,
        19,
        9,
    )
orchard = patina("Red pear", (0.211, 0.017, 0.007), 0.375, 0, 0.514)
willow = patina("Willow", (0.213, 0.082, 0.026), 0.722, 0, 0.517)
green = patina("Oxalis", (0.066, 0.091, 0.014), 0.636, 0, 0.233)


def fruit(u, r, w):
    def flesh(t, v):
        z, a = profile(
            [
                (-0.054, 0.001),
                (-0.057, 0.029),
                (-0.041, 0.052),
                (-0.011, 0.056),
                (0.034, 0.033),
                (0.067, 0.022),
                (0.069, 0.001),
            ],
            t,
        )
        return u + r * p(a * cos(v * tau), a * sin(v * tau), z), w, (t, v)

    grid(22, 29, flesh, orchard)
    post(u + 0.061 * r * Z, u + r * p(0.012, 0, 0.094), 0.003, w, strap)
    egg(
        u + 0.044 * r * F - 0.015 * r * Z, 0.032 * r, 0.014 * r, 0.018 * r, w, pitch, 16
    )
    egg(u + 0.053 * r * F - 0.016 * r * Z, 0.021 * r, 0.007 * r, 0.008 * r, w, fire, 14)
    for i in range(5):
        egg(
            u + r * p(0.009 * (i - 2), 0.058, -0.012 + 0.002 * cos(i)),
            0.004 * r,
            0.003 * r,
            0.003 * r,
            w,
            enamel,
            9,
        )


fruit(pear, 1, group("Pear"))
post(pear + 0.061 * Z, wick + 0.01 * Z, 0.004, group("Pear"), pitch)
w = group("Flame")
arc(
    [wick, wick + 0.033 * Z, wick + 0.081 * Z - 0.009 * X],
    lambda t: 0.013 * (1 - t) + 0.004 * sin(pi * t),
    w,
    fire,
    14,
    8,
)
egg(wick + 0.021 * Z, 0.008, 0.007, 0.026, w, sun, 14)
w = group("Hand.1")
u = beam + 0.25 * Z
ring(u, 0.045 * X, 0.045 * Z, 0.006, w, brass)
post(beam, u - 0.041 * Z, 0.011, w, brass)
post(beam + 0.043 * Z, u - 0.069 * Z, 0.024, w, strap)
tube(
    lambda t: beam
    + p(0.025 * cos(23 * pi * t), 0.025 * sin(23 * pi * t), 0.051 + 0.116 * t),
    0.003,
    w,
    bright,
    122,
    6,
)
for s in sides:
    post(beam + p(0.031 * s, 0, 0.042), u + p(0.031 * s, 0, -0.067), 0.004, w, brass)
w = group("Balance")
arc([beam - 0.164 * X, beam + 0.026 * Z, beam + 0.164 * X], 0.009, w, brass, 22, 8)
stud(beam, F, 0.019, w)
for s in sides:
    w = group(f"Pan.{s}")
    v = beam + 0.164 * s * X
    ring(v, 0.016 * X, 0.016 * Z, 0.004, w, brass)
    u = v - (0.321 + 0.044 * s) * Z
    r = 0.142 if s > 0 else 0.066
    for j in range(3):
        a = tau * j / 3
        d = p(cos(a), sin(a), 0)
        end = u + r * d
        for k in range(16):
            ring(
                v.lerp(end, (k + 0.5) / 16),
                0.005 * (d if k % 2 else d.cross(Z)),
                0.039 * (end - v),
                0.0017,
                w,
                brass,
                10,
                4,
            )
    egg(u - 0.021 * Z, r, r, 0.044, w, brass if s < 0 else hide)
    if s < 0:
        for i in range(25):
            a = i * 2.4
            c = u + p(0.036 * cos(a), 0.036 * sin(a), 0.016 + i * 0.0011)
            post(c, c + 0.005 * Z, 0.021, w, brass, 13)
    else:
        for i in range(13):
            ring(
                u - 0.006 * i * Z,
                (r - 0.004 * i) * X,
                (r - 0.004 * i) * Y,
                0.005,
                w,
                willow,
                42,
                5,
            )
        for i in range(21):
            a = tau * i / 21
            v = p(cos(a), sin(a), 0)
            post(u + 0.143 * v, u + 0.084 * v - 0.084 * Z, 0.005, w, hide)
        for i in range(6):
            a = i * 2.399
            c = u + p(0.078 * cos(a), 0.078 * sin(a), 0.033 + i * 0.017)
            fruit(c, 0.81, w)
            oval(c + 0.059 * Z, 0.034 * X, 0.012 * Y, 0.003 * Z, green, w)
for i in range(3):
    w = group(f"Call.{i}")
    u = rig.data.bones[f"Call.{i}"].head_local
    r = 0.123 + 0.029 * i
    ring(u, r * X, r * Z, 0.005, w, fire, 42, 5)
    for j in range(11):
        a = tau * j / 11
        d = p(cos(a), 0, sin(a))
        post(u + r * d, u + d * (r + 0.041), 0.008, w, sun, 5, 0.001)
h.finish("The price of a name")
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
        0.014 * cos(q)
        - 0.106 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.131 * pour - 0.271 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.342 * count - 0.671 * pour)
        @ Q(X, -0.107 + 0.047 * sin(q) - 0.042 * count - 0.141 * win + 0.247 * pour),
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
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.318 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(f"Ruffle.{s}", Q(X, 0.028 * sin(q + s) - 0.231 * pour))
        key(f"Cuff.{s}", Q(Y, 0.083 * sin(q + s) + 0.261 * count))
    key("Purse", Q(Y, 0.178 * sin(2 * q) - 0.144 * pour))
    key("Tie", Q(X, -0.106 + 0.081 * cos(q) - 0.326 * pour) @ Q(Y, 0.158 * cos(2 * q)))
    key("Beard", Q(Y, 0.156 * sin(2 * q) - 0.306 * count))
    key("Flame", Q(X, 0.134 * sin(6 * q) + 0.473 * pour))
    key(
        "Horn",
        Q(Z, -0.052 * sin(2 * q) - 0.361 * pour) @ Q(Y, 0.04 * cos(q) + 0.132 * count),
    )
    roll = 0.104 * sin(q) - 0.228 * count + 0.177 * pour
    key("Balance", Q(Y, roll))
    for s, (a, k, b) in arms.items():
        key(
            f"Pan.{s}",
            Q(Y, -roll + 0.063 * sin(q + s)) @ Q(X, 0.083 * sin(q) + 0.236 * pour),
        )
        if s < 0:
            delta = p(
                0.036 * sin(q) + 0.098 * count - 0.127 * pour,
                0.082 * count - 0.031 * pour,
                0.043 * sin(q) - 0.056 * count - 0.19 * pour + 0.106 * win,
            )
            tilt = Q(X, 0.09 * cos(q) - 0.228 * count + 0.305 * pour)
        else:
            delta = p(
                0.019 * sin(q) + 0.068 * pour,
                0.074 * count + 0.114 * pour,
                0.022 * sin(q) + 0.093 * count - 0.136 * pour + 0.115 * win,
            )
            tilt = Q(X, 0.031 * cos(q) - 0.096 * count + 0.124 * pour)
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(
            a, k, b, origin, b + delta, s * X - 0.664 * Z + 0.237 * Y
        )
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", tilt, delta)
    for i in range(3):
        v = beat("Attack", 0.284 + 0.049 * i, 0.457 + 0.049 * i, 0.47 + 0.049 * i, 0.77)
        visible = beat(
            "Attack",
            0.28 + 0.049 * i,
            0.324 + 0.049 * i,
            0.453 + 0.049 * i,
            0.5 + 0.049 * i,
        )
        key(
            f"Call.{i}",
            Q(Z, 1.091) @ Q(Y, v * 2.06),
            p(1.538 + 0.181 * i, 0.769 + 0.094 * i, -0.387) * v,
        )
        call = rig.pose.bones[f"Call.{i}"]
        call.scale = (0.001 + visible * (0.41 + 0.827 * v),) * 3
        call.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
