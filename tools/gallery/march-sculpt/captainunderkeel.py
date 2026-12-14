"""Captain Under the Keel • Land Hull. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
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
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Captain Under the Keel", bpy.data.armatures.new("Anchored Quarantine")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(9417)
rand = rng.uniform
hips = V((0, 0, 1.984))
chest = V((0, -0.031, 1.269))
head = V((0, -0.069, 1.004))
bones["Root"].head = hips
bones["Root"].tail = chest
joint("Chest", chest, chest - 0.224 * Z, "Root")
joint("Neck", chest - 0.119 * Z, head, "Chest")
joint("Head", head, head - 0.242 * Z, "Neck")
pivot = head + V((0, -0.071, -0.159))
joint("Jaw", pivot, pivot + 0.117 * F + 0.113 * Z, "Head")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.142, 0, 1.967))
    k = V((s * 0.151, -0.112, 2.456))
    h = V((s * 0.137, 0.047 + s * 0.167, 2.979))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.151 * F, f"Shin.{s}")
    a = V((s * 0.318, 0.008, 1.328))
    k = V((s * 0.438, 0.067, 1.084))
    h = V((s * 0.517, -0.294, 0.783))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Elbow.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + s * 0.041 * X - 0.174 * Z, f"Elbow.{s}")
    p = V((s * 0.278, 0.057, 1.104))
    joint(f"Veil.{s}", p, p + s * X * 1.203, "Chest")
    p = head + V((s * 0.071, 0.055, -0.262))
    joint(f"Tendril.{s}", p, p + s * 0.269 * X - 0.349 * Z, "Head")
    p = hips + V((s * 0.137, -0.196, -0.316))
    joint(f"Skirt.{s}", p, p + 0.891 * Z, "Root")
joint("Back", hips + Y * 0.217 - 0.233 * Z, hips + Y * 0.261 + 0.769 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
def pigment(name, pixels, rough=0.76):
    image = bpy.data.images.new(
        name, width=pixels.shape[1], height=pixels.shape[0], alpha=False
    )
    image.colorspace_settings.name = "sRGB"
    rgba = np.ones((*pixels.shape[:2], 4), dtype="float32")
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = finish(name, (0.18, 0.1, 0.07), rough=rough)
    mat.use_nodes = True
    bs = mat.node_tree
    tex = bs.nodes.new("ShaderNodeTexImage")
    tex.image = image
    bs.links.new(tex.outputs["Color"], bs.nodes["Principled BSDF"].inputs["Base Color"])
    bs.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.197
    return mat


noise = np.random.default_rng(3289)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


cloth = mesh.front = weave("Storm wool", (0.176, 0.168, 0.143))
black = finish("Pitch", (0.013, 0.017, 0.019), 0.088, 0.482)
hide = finish("Drowned hide", (0.029, 0.027, 0.023), 0.237, 0.419)
wire = finish("Patina", (0.176, 0.119, 0.064), 0.631, 0.423)
brass = finish("Fouled badge", (0.294, 0.209, 0.121), 0.694, 0.357)
keel = finish("Green keel", (0.022, 0.094, 0.083), 0.373, 0.391, 0.177)
rim = finish("Rimed edge", (0.193, 0.472, 0.413), 0.488, 0.359, 0.326)
glass = finish("Sea glass", (0.074, 0.193, 0.152), 0.327, 0.409, 0.188)
glass.use_nodes = True
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.541
glass.blend_method = "BLEND"
eye = finish("Fogged eye", (0.58, 0.732, 0.67), 0.235, 0.298, 0.296)
tooth = finish("Tooth", (0.523, 0.413, 0.296), 0.139, 0.487)
skin = finish("Wreck skin", (0.213, 0.161, 0.115), 0.071, 0.589)
silt = finish("Drowned earth", (0.087, 0.064, 0.047), 0.07, 0.513)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def sheet(fn, w, m, n=27, k=26, rev=False):
    grid(n, k, lambda t, v: (fn(t, v), w(t) if callable(w) else w, (t, v)), m, rev)


def scar(fn, n, w):
    for i in range(n):
        t, v = rand(0.024, 0.976), rand(0.021, 0.968)
        r = fn(t, v)
        a = fn(t + rand(0.004, 0.019), v) - r
        b = fn(t, v + rand(0.003, 0.011)) - r
        if a.length * b.length > 0.000012:
            oval(
                r,
                a,
                b,
                0.002 * a.cross(b).normalized(),
                silt if i % 3 == 0 else black,
                w(t) if callable(w) else w,
                7,
                4,
            )


def welt(fn, w, m=wire, r=0.0055, n=41):
    tube(fn, r, w, m, n, 6)


def beads(fn, w, n, m=brass, r=0.008):
    for j in range(n):
        t = (j + 0.5) / n
        bead(fn(t), r, w(t) if callable(w) else w, m)


def body(t, v):
    a = v * tau
    z = 1.039 + 1.039 * t
    x = mesh.smooth([0.128, 0.339, 0.312, 0.253, 0.206, 0.212, 0.251], t * 6)
    y = mesh.smooth([0.143, 0.236, 0.247, 0.211, 0.192, 0.209, 0.193], t * 6)
    pleat = 0.011 * sin(a * 13 + 4 * t) + 0.007 * cos(a * 24 - 6 * t)
    return V(((x + pleat) * sin(a), -(y + pleat) * cos(a), z))


def torso(t):
    return mix("Chest", "Root", ease((t - 0.19) * 1.831))


sheet(body, torso, cloth, 48, 63)
scar(body, 184, torso)
for s in sides:

    def lapel(t, v):
        q = 0.006 + s * (0.022 + 0.129 * (1 - t) ** 1.89) * v
        return body(0.079 + 0.623 * t, q) + F * (0.023 + 0.006 * sin(pi * t))

    def coat(t):
        return torso(0.079 + 0.623 * t)

    sheet(lapel, coat, hide, 33, 11, s == 1)
    welt(lambda t: lapel(t, 1), coat, brass)
    beads(lambda t: lapel(t, 0.831), coat, 11)
    for j in range(6):
        t = 0.46 + j * 0.098
        p = lapel(t, 0.523) + 0.011 * F
        bead(p, 0.017, coat(t), wire)
        ring(p + 0.016 * F, 0.011 * X, 0.011 * Z, 0.0026, coat(t), brass, 12)
    a, k, h = legs[s]
    w = group(f"Foot.{s}")

    def leg(t):
        return mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.404) / 0.172))

    tube(
        lambda t: path([a, k, h], t),
        lambda t: 0.153 - 0.087 * t + 0.016 * sin(t * 14),
        leg,
        hide,
        41,
        21,
    )

    def boot(t, v):
        p = path([a, k, h], 0.64 + t * 0.336)
        r = 0.108 - 0.035 * t + 0.01 * sin(23 * t)
        return p + r * V((sin(v * tau), -cos(v * tau), 0))

    sheet(boot, group(f"Shin.{s}"), hide)
    scar(boot, 44, group(f"Shin.{s}"))
    for t in [0.049, 0.14, 0.678, 0.753, 0.821]:
        welt(lambda v: boot(t, v), group(f"Shin.{s}"), wire)
    oval(h + 0.091 * F + 0.052 * Z, 0.108 * X, 0.211 * Y, 0.092 * Z, hide, w, 27, 15)
    oval(h + 0.095 * F + 0.133 * Z, 0.114 * X, 0.221 * Y, 0.024 * Z, black, w, 26, 13)
    ring(h + 0.097 * F + 0.128 * Z, 0.114 * X, 0.22 * Y, 0.005, w, wire, 31)
    for j in range(6):
        arc(
            [
                h + V((0.062 * i, -0.052 - j * 0.024, -0.029 + 0.031 * i * i))
                for i in [-1, 0, 1]
            ],
            0.007,
            w,
            black,
            11,
        )
    a, k, h = arms[s]

    def elbow(t):
        return mix(f"Arm.{s}", f"Elbow.{s}", ease((t - 0.402) / 0.171))

    # The captain's elbows hang in deep folded cuffs above the pointing fingers.
    tube(
        lambda t: path([a, k, h], t),
        lambda t: 0.109 - 0.041 * t + 0.021 * sin(t * 14),
        elbow,
        cloth,
        43,
        21,
    )
    w = group(f"Arm.{s}")
    oval(a, 0.126 * X, 0.151 * Y, 0.123 * Z, hide, w, 21, 15)
    for i in range(11):
        p = a + V((s * 0.044, -0.129 + i * 0.026, -0.071))
        arc([p, p + X * s * 0.081, p + 0.109 * X * s - 0.087 * Z], 0.009, w, brass, 9)
    w = group(f"Elbow.{s}")
    for t in [0.791, 0.897, 0.936]:
        p = path([a, k, h], t)
        ring(p, 0.093 * X, 0.075 * Y - 0.053 * Z, 0.012, w, wire)
    w = group(f"Hand.{s}")
    c = h + V((s * 0.013, -0.078, -0.096))
    oval(c, 0.069 * X, 0.064 * Y, 0.099 * Z, hide, w, 21, 13)
    for j in range(5):
        u = j - 2
        p = c + V((s * 0.029 * u, -0.019, -0.039))
        q = p + V((s * (0.011 * u + 0.039), -0.034, -0.123 + 0.014 * u * u))
        r = q + V((-s * 0.047, -0.041, -0.089 + 0.008 * u * u))
        arc([p, q, r], lambda t: 0.021 - 0.009 * t, w, hide, 15, 8)
        bead(q, 0.019, w, wire if j == 1 else black)
        bead(r, 0.012, w, silt)
# Panels diverge toward the upturned boots, with a third, deeper panel over the back.
for j in (-1, 0, 1):
    w = group(f"Skirt.{j}" if j else "Back")

    def tail(t, v):
        a = (
            j * tau * (0.003 + 0.236 * v + 0.045 * t * v)
            if j
            else pi + (v - 0.5) * 3.517
        )
        r = 0.222 + 0.121 * sin(t * 2.16) + 0.007 * cos(v * 37 + t * 6)
        return V(
            (
                r * sin(a),
                -r * cos(a) + 0.064 * t if not j else -r * cos(a) - 0.053 * t,
                1.731
                + t * (0.704 + 0.117 * sin(pi * v) + 0.071 * cos(v * 9))
                + 0.012 * sin(v * 47) * t**6,
            )
        )

    sheet(tail, w, cloth, 29, 39, j < 0)
    for v in (0, 1):
        welt(lambda t: tail(t, v), w, hide, 0.013)
    for t in [0.927, 0.993]:
        welt(lambda v: tail(t, v), w, wire)
    scar(tail, 156, w)
    for i in range(9):
        p = tail(1, rand(0.013, 0.998))
        arc([p, p + 0.035 * Z, p + 0.033 * Y + rand(0.039, 0.119) * Z], 0.005, w, hide)
for t in [0.655, 0.741]:
    welt(lambda v: body(t, v), group("Root"), hide, 0.027)

nape = group("Neck")
oval(head + 0.063 * Z, 0.119 * X, 0.127 * Y, 0.146 * Z, hide, nape, 27, 15)
skull = group("Head")
mandible = group("Jaw")


# A gaunt, inverted face with the lips torn into the corners of the mouth.
def face(t, v):
    z = -0.301 + t * 0.287
    a = tau * v
    x = mesh.smooth(
        [0.031, 0.117, 0.134, 0.136, 0.129, 0.107, 0.086, 0.061], t * 7
    ) * sin(a)
    y = mesh.smooth([0.059, 0.138, 0.154, 0.163, 0.167, 0.149, 0.118, 0.096], t * 7)
    hollow = (
        0.026
        * exp(-(((z + 0.156) / 0.029) ** 2))
        * exp(-(((abs(x) - 0.059) / 0.031) ** 2))
    )
    malar = (
        0.014
        * exp(-(((z + 0.111) / 0.019) ** 2))
        * exp(-(((abs(x) - 0.089) / 0.028) ** 2))
    )
    mouth = 0.067 * exp(-(((z + 0.042) / 0.044) ** 2)) * exp(-((x / 0.046) ** 2))
    return head + V((x, -y * cos(a) + (hollow - malar + mouth) * max(0, cos(a)), z))


sheet(face, skull, skin, 53, 69, True)
scar(face, 131, skull)
for s in sides:
    q = head + V((s * 0.059, -0.131, -0.159))
    oval(q, 0.041 * X, 0.019 * Y, 0.024 * Z, black, skull, 23, 13)
    oval(q + F * 0.013, 0.027 * X, 0.016 * Y, 0.016 * Z, eye, skull, 21, 13)
    oval(q + F * 0.029, 0.009 * X, 0.003 * Y, 0.011 * Z, silt, skull, 13, 9)
    bead(q + F * 0.032 + 0.004 * X, 0.003, skull, eye)
    for u in (-1, 1):
        arc(
            [
                q
                + V(
                    (
                        s * 0.037 * k,
                        -0.012 - 0.012 * (1 - k * k),
                        u * 0.017 * (1 - k * k) + 0.007 * k,
                    )
                )
                for k in (-1, -0.5, 0, 0.5, 1)
            ],
            0.005,
            skull,
            silt,
            15,
            7,
        )
    brow = [
        q + V((s * x, y, z))
        for x, y, z in [
            (-0.039, -0.028, -0.024),
            (-0.014, -0.036, -0.039),
            (0.021, -0.016, -0.036),
            (0.052, 0.026, -0.007),
        ]
    ]
    arc(brow, 0.012, skull, skin, 17, 9)
    arc([pt - 0.009 * Z + 0.006 * F for pt in brow], 0.006, skull, hide, 17)
    for j in range(4):
        pts = [
            q + V((s * x, y, z + 0.006 * j))
            for x, y, z in [
                (-0.017, -0.011, 0.021),
                (0.007, -0.018, 0.026),
                (0.036, 0.016, 0.019),
            ]
        ]
        arc(pts, 0.002, skull, silt, 13)
    arc(
        [
            q + V((s * 0.009, -0.019, 0.061)),
            head + V((s * 0.059, -0.127, -0.078)),
            head + V((s * 0.076, -0.106, -0.014)),
        ],
        0.007,
        skull,
        silt,
        17,
    )
    oval(
        head + V((s * 0.131, -0.021, -0.142)),
        0.023 * X,
        0.032 * Y,
        0.053 * Z,
        skin,
        skull,
        19,
        13,
    )
    ring(
        head + V((s * 0.146, -0.03, -0.076)), X * 0.021, Z * 0.028, 0.005, skull, brass
    )
    arc(
        [
            head + V((s * 0.038, -0.147, -0.075)),
            head + V((s * 0.067, -0.092, -0.022)),
            head + V((s * 0.061, -0.086, 0.013)),
        ],
        0.013,
        mandible,
        skin,
        17,
        8,
    )
arc(
    [
        head + V((0, y, z))
        for y, z in [(-0.151, -0.196), (-0.162, -0.155), (-0.186, -0.104)]
    ],
    0.018,
    skull,
    skin,
    19,
    11,
)
oval(
    head + V((0, -0.191, -0.104)), 0.019 * X, 0.015 * Y, 0.016 * Z, skin, skull, 23, 13
)
for s in sides:
    q = head + V((s * 0.019, -0.178, -0.101))
    oval(q, X * 0.017, Y * 0.019, Z * 0.013, skin, skull, 19, 11)
    oval(
        q + F * 0.015 + 0.006 * Z, X * 0.008, Y * 0.007, Z * 0.006, black, skull, 13, 9
    )
# A dark membrane remains behind both sets of teeth even at the loudest call.
q = head + V((0, -0.153, -0.039))
oval(q, 0.051 * X, 0.029 * Y, 0.068 * Z, black, skull, 25, 16)
for sign, w in [(-1, skull), (1, mandible)]:

    def lip(t):
        a = pi * t
        return q + V(
            (
                0.044 * cos(a),
                -0.032 + 0.016 * cos(a) ** 2,
                0.049 * sign * sin(a) ** 0.816,
            )
        )

    welt(lip, w, silt, 0.009, 31)
    for i in range(9):
        if i == 2 and sign == 1:
            continue
        p = lip((i + 0.5) / 9)
        oval(
            p + 0.004 * F - sign * Z * 0.009,
            0.006 * X,
            0.005 * Y,
            rand(0.01, 0.016) * Z,
            tooth,
            w,
            11,
            8,
        )
oval(
    head + V((0, -0.101, 0.015)),
    0.063 * X,
    0.052 * Y,
    0.029 * Z,
    skin,
    mandible,
    21,
    13,
)


# Broken bicorne and soaked curls.
def brim(t, v):
    a = v * tau
    r = 1 - 0.286 * t
    return head + V(
        (
            r * 0.181 * sin(a),
            r * 0.203 * cos(a),
            -0.229 - 0.103 * t - 0.091 * abs(sin(a)) ** 4,
        )
    )


sheet(brim, skull, hide, 21, 53)
for t in (0.017, 0.102, 0.944):
    welt(lambda v: brim(t, v), skull, wire)
beads(lambda v: brim(0.184, v), skull, 26)
oval(head - Z * 0.31, 0.141 * X, 0.153 * Y, 0.059 * Z, black, skull, 31, 13)
coin = head + V((0, -0.184, -0.264))
ring(coin, X * 0.036, Z * 0.036, 0.005, skull, brass)
arc([coin - 0.029 * X, coin + 0.022 * Z, coin + 0.029 * X], 0.006, skull, wire)
for i in range(23):
    p = brim(0.161, (0.61 + 0.774 * i / 22) % 1)
    arc(
        [
            p,
            p + 0.036 * Y + 0.056 * Z,
            p + 0.093 * Y + 0.133 * Z,
            p + 0.119 * Y + 0.174 * Z,
        ],
        lambda t: 0.014 * (1 - 0.943 * t),
        skull,
        black if i % 3 else silt,
        17,
    )

# Salt stiffens the sideburns and mats against the cheek furrows.
for s in sides:
    for j in range(31):
        u = rand(0.011, 0.043)
        p = head + V((s * rand(0.066, 0.098), rand(-0.107, -0.082), -0.109 + u))
        c = p + V((s * 0.009, -0.009, 0.046))
        q = c + V((-0.018 * s, 0.022, rand(0.036, 0.083)))
        arc(
            [p, c, q],
            lambda t: 0.0062 * (1 - 0.966 * t),
            skull,
            wire if j % 11 == 0 else hide if j % 3 else silt,
            11,
            5,
        )
for i in range(27):
    a = i * pi / 26
    p = head + V((0.064 * cos(a), -0.128 - 0.013 * sin(a), 0.008 + 0.022 * sin(a)))
    arc(
        [p, p + F * 0.012 + 0.011 * Z, p + F * 0.017 + rand(0.044, 0.066) * Z],
        lambda t: 0.004 * (1 - 0.941 * t),
        mandible,
        silt if i % 3 else hide,
        9,
        5,
    )

# Two interlocked strakes bank through the shoulders. Each has a forward spar
# and a curved after edge, tied together by hoops of translucent oak.
for s in sides:
    w = group(f"Veil.{s}")

    def keel_line(t):
        return V(
            (
                s * (0.096 + 1.429 * t),
                0.093 + 0.319 * sin(pi * t) - 0.053 * t,
                1.092 + 0.426 * t * t,
            )
        )

    def shell(t, v):
        a = v * tau
        d = 0.171 * (1 - 0.933 * t**3)
        return keel_line(t) + d * V((0, cos(a), sin(a) * 0.619))

    sheet(shell, w, glass, 61, 23, s < 0)
    for j in range(9):
        welt(
            lambda t: shell(t, j / 9),
            w,
            rim if j % 3 == 1 else keel,
            0.006 if j % 3 == 1 else 0.011,
            51,
        )
    for i in range(12):
        u = 0.044 + 0.084 * i
        welt(lambda v: shell(u, v), w, keel, 0.006, 23)
        if i % 2:
            p = shell(u, 0.236)
            arc(
                [p, p + 0.112 * Z - 0.019 * s * X, p + 0.17 * Z + 0.041 * s * X],
                lambda t: 0.041 * (1 - 0.973 * t),
                w,
                keel,
                14,
                8,
            )
        p = shell(u, 0.726)
        for j in range(3):
            q = p + V((0.024 * j, -0.013 * j, -rand(0.041, 0.287)))
            arc([p, p.lerp(q, 0.671), q], lambda t: 0.007 * (1 - 0.764 * t), w, glass)
            if j == 0:
                bead(q, 0.008, w, rim)
    # A long torn streamer remains physically attached at the skull.
    w = group(f"Tendril.{s}")
    p = head + V((s * 0.071, 0.055, -0.262))

    def train(t, v):
        u = v - 0.5
        return p + V(
            (
                s * (0.159 * sin(3 * t) + 0.367 * t + 0.122 * u * sin(pi * t)),
                t * 0.289 + 0.061 * sin(9 * t) + u * 0.161 * t,
                -t * (0.364 + 0.048 * sin(v * 18)) - 0.044 * v,
            )
        )

    sheet(train, w, glass, 33, 19)
    for j in range(8):
        tube(
            lambda t: train(t, j / 7),
            lambda t: 0.009 - 0.007 * t,
            w,
            keel if j % 3 else rim,
            27,
            6,
        )

mesh.finish("Anchored under land")

counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    list_ = cue(3, 20, 27, 45)
    order = cue(16, 31, 35, 49)
    bank = cue(32, 50, 50.01, 72)
    drift = cue(52, 67, 78, 94)
    hit = beat("Hit", 0.009, 0.214, 0.297, 0.729)
    return_ = beat("Hit", 0.227, 0.449, 0.538, 1)
    salute = beat("Victory", 0.009, 0.318, 0.516, 0.911)
    cry = beat("Victory", 0.263, 0.503, 0.692, 1)
    fold = beat("Yield", 0.051, 0.983)
    submerge = beat("Yield", 0.319, 0.913)
    breath = sin(p)
    # The boots walk upside down on a plane just above the flooded road.
    shift = V(
        (
            0.017 * breath
            + 0.039 * step * cos(p)
            - 0.041 * list_
            - 0.097 * bank
            + 0.104 * hit,
            0.036 * (1 - bank) * cos(p) + 0.078 * list_ - 0.339 * bank + 0.087 * hit,
            0.067
            + 0.042 * breath
            + 0.083 * step
            + 0.038 * step * cos(2 * p)
            + 0.171 * list_
            + 0.144 * bank
            + 0.177 * hit
            + 0.141 * salute
            + 0.056 * submerge,
        )
    )
    yaw = Q(
        Z,
        0.043 * breath * (1 - bank)
        + 0.262 * list_
        - 0.796 * bank
        - 0.231 * drift
        + 0.189 * hit
        - 0.219 * salute,
    )
    key("Root", yaw, shift)
    chestturn = Q(
        Z,
        0.071 * cos(p) * (1 - bank)
        + 0.188 * step * sin(p)
        + 0.229 * list_
        - 0.812 * bank
        - 0.214 * drift
        + 0.198 * hit
        - 0.136 * return_
        + 0.296 * salute
        - 0.189 * cry,
    )
    pitch = Q(
        X,
        0.046 * breath * (1 - bank)
        - 0.129 * step
        + 0.112 * list_
        - 0.089 * bank
        + 0.162 * hit
        - 0.206 * salute
        + 0.272 * fold,
    )
    roll = Q(
        Y,
        0.029 * cos(p) * (1 - bank)
        - 0.21 * list_
        + 0.186 * order
        - 0.013 * bank
        + 0.096 * drift
        + 0.182 * hit
        + 0.154 * salute
        + 0.211 * fold,
    )
    key("Chest", chestturn @ pitch @ roll)
    key(
        "Neck",
        Q(
            Z,
            0.089 * breath
            - 0.312 * list_
            + 0.701 * bank
            - 0.319 * hit
            - 0.524 * salute,
        )
        @ Q(
            X,
            -0.091 * cos(p)
            + 0.166 * order
            - 0.209 * hit
            + 0.121 * return_
            + 0.189 * cry
            - 0.204 * submerge,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.074 * cos(p)
            + 0.199 * list_
            - 0.184 * bank
            - 0.344 * hit
            + 0.099 * salute
            - 0.239 * fold,
        )
        @ Q(Z, 0.043 * breath + 0.326 * bank - 0.162 * drift - 0.274 * salute),
    )
    key(
        "Jaw",
        Q(
            X,
            0.052
            + 0.046 * sin(p)
            + 0.371 * order
            + 0.193 * bank
            + 0.264 * hit
            + 0.397 * cry
            - 0.036 * fold,
        ),
    )
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase)) ** 2
        forward = step * 0.213 * cos(phase)
        dest = h + F * forward - swing * 0.112 * Z
        # The plane of the boots remains horizontal throughout the banking turn.
        delta = (
            dest - a - V((0, 0, shift.z)) - yaw.inverted() @ V((shift.x, shift.y, 0))
        )
        upper, lower, slide = solve(a, k, h, a, a + delta, F + s * 0.067 * X)
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
        knee = a + slide + upper @ (k - a)
        sweep = max(0.028, min(0.563, (-knee.y - 0.131) * 1.496))
        key(
            f"Skirt.{s}",
            Q(
                Y,
                s
                * (
                    0.027
                    + 0.014 * sin(phase)
                    + 0.028 * step
                    + 0.044 * list_
                    + 0.032 * bank
                    + 0.035 * hit
                    + 0.039 * salute
                    + 0.049 * fold
                ),
            )
            @ Q(
                X,
                sweep
                + 0.034 * breath
                + 0.071 * step
                + 0.063 * order
                + 0.032 * bank
                + 0.069 * hit,
            ),
        )
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.061
                    + 0.049 * sin(phase)
                    + 0.119 * step
                    + 0.291 * list_
                    + 0.523 * order
                    + 0.083 * bank
                    + 0.239 * hit
                    + 0.831 * salute
                    + 0.204 * cry
                    - 0.077 * fold
                ),
            )
            @ Q(
                X,
                0.074 * breath
                + 0.344 * step * cos(phase)
                - 0.467 * list_
                - 0.181 * order
                + 0.389 * bank
                + 0.249 * hit
                - 0.714 * salute
                + 0.371 * cry
                - 0.286 * fold,
            ),
        )
        key(
            f"Elbow.{s}",
            Q(
                X,
                0.077 * sin(phase)
                + 0.144 * step
                - 0.221 * list_
                + 0.343 * bank
                - 0.517 * hit
                - 0.419 * salute
                - 0.321 * fold,
            )
            @ Q(
                Z,
                s
                * (
                    0.063 * cos(p)
                    + 0.214 * order
                    - 0.118 * bank
                    - 0.213 * hit
                    + 0.316 * cry
                ),
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.048 * sin(p + s)
                    + 0.369 * list_
                    - 0.578 * order
                    - 0.31 * bank
                    + 0.27 * hit
                    - 0.287 * salute
                    + 0.267 * cry
                    + 0.543 * fold
                ),
            ),
        )
        key(
            f"Veil.{s}",
            Q(
                Y,
                s
                * (
                    0.038 * breath * (1 - bank)
                    + 0.061 * step
                    - 0.214 * list_
                    + 0.178 * order
                    - 0.053 * bank
                    + 0.129 * drift
                    + 0.109 * hit
                    - 0.247 * salute
                    + 0.101 * fold
                ),
            )
            @ Q(
                X,
                0.054 * breath * (1 - bank)
                + 0.153 * order
                - 0.161 * hit
                + 0.174 * salute
                + 0.086 * submerge,
            ),
        )
        key(
            f"Tendril.{s}",
            Q(
                Y,
                s
                * (
                    0.061 * cos(phase)
                    + 0.243 * step
                    + 0.367 * order
                    - 0.083 * bank
                    + 0.327 * hit
                    + 0.429 * cry
                    + 0.158 * fold
                ),
            )
            @ Q(
                X,
                0.15 * breath
                + 0.184 * step
                + 0.167 * list_
                + 0.341 * bank
                - 0.367 * hit
                + 0.316 * salute
                - 0.131 * submerge,
            ),
        )
    key(
        "Back",
        Q(
            X,
            -0.084
            + 0.047 * breath
            - 0.181 * step
            - 0.177 * list_
            - 0.274 * bank
            - 0.186 * hit
            - 0.073 * salute
            - 0.192 * fold,
        )
        @ Q(Y, 0.052 * sin(p) + 0.144 * bank - 0.177 * hit + 0.119 * cry),
    )


bake(rig, tuple(counts.values()), pose)
