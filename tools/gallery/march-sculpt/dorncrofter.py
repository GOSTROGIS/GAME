"""Dorn Crofter • Last meal cook. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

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
    "Dorn Crofter", bpy.data.armatures.new("The Court of Hide and Horn")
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
rng = random.Random(95841)
rand = rng.uniform
root = V((0, 0.029, 0.763))
chest = V((0, 0.024, 0.92))
head = V((0, -0.193, 1.427))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.151, 0.071, 0.756))
    knee = V((s * 0.188, -0.109, 0.437))
    ankle = V((s * 0.191, 0.061 + s * 0.071, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.346, 0, 1.263))
    elbow = V((s * 0.483, -0.108, 1.021))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.499, -0.449, 1.349)) if s < 0 else V((0.378, -0.493, 1.014))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    ear = head + 0.178 * s * X + 0.087 * F + 0.101 * Z
    joint(f"Ear.{s}", ear, ear + 0.063 * Z + 0.039 * s * X, "Head")
    p = V((s * 0.199, -0.261, 0.897))
    joint(f"Pantry.{s}", p, p - 0.251 * Z, "Root")
grip = arms[-1][2] + 0.061 * F + 0.034 * Z
joint("Ladle", grip, grip + 0.278 * Z, "Hand.-1")
bowl = arms[1][2] + 0.089 * Z + 0.083 * F - 0.032 * X
joint("Bowl", bowl, bowl + 0.171 * Z, "Hand.1")

mesh.sculpt()
panel = mesh.front = paint(
    "Hearth velvet",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/dorn_crofter.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Unlit eye", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.257, 0.154, 0.076), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


def uv(x, y):
    return (x / 1024, 1 - y / 1536)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


skin = finish("Salt skin", (0.254, 0.138, 0.091))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.014, 0.013, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000519
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
import numpy as np
from math import asin

quill = finish("Dorn’s spines", (0.051, 0.019, 0.009), rough=0.812)
tip = finish("Winter spines", (0.59, 0.401, 0.237), rough=0.684)
burr = finish("Grizzled spines", (0.24, 0.092, 0.038), rough=0.673)
mahogany = finish("Paw fur", (0.077, 0.033, 0.019), rough=0.792)
throat = finish("Milky chin", (0.421, 0.257, 0.139), rough=0.74)
fur = finish("Dappled chin", (0.376, 0.189, 0.088), rough=0.896)
net = finish("Parsley", (0.097, 0.093, 0.029), rough=0.819)
tin = finish("Silver dipper", (0.573, 0.496, 0.439), 0.904, 0.237)
glaze = finish("Potter’s glaze", (0.117, 0.133, 0.064), 0.138, 0.267)


# A radial muzzle from black nose to the nape. Pinch below the orbit
# and broaden the lower cheeks to carry the pale winter beard.
def section(t):
    return profile(
        [
            (0.365, 0.022, 0.001, 0.001),
            (0.317, 0.011, 0.053, 0.047),
            (0.212, 0.004, 0.079, 0.086),
            (0.161, 0.002, 0.139, 0.134),
            (0.094, 0.001, 0.187, 0.168),
            (0.016, 0.012, 0.195, 0.192),
            (-0.112, 0.029, 0.153, 0.127),
            (-0.2, 0.063, 0.052, 0.063),
        ],
        t,
    )


def face(t, a, r=0):
    f, z, x, h = section(t)
    q = cos(a)
    d = sin(a)
    return head + V(
        (
            (x + r + 0.034 * max(0, -q) * sin(pi * t)) * d,
            -f + 0.013 * sin(t * pi) * q,
            z + (h + r) * q,
        )
    )


# Packed two-tone fur and light underjaw. Hairs sit on top of this
# gradient so there are no hard stripes at the boundary.
D, W = 256, 412
rngv = np.random.default_rng(98121)
t, v = np.mgrid[0 : 1 : D * 1j, 0 : 1 : W * 1j]
gray = np.clip(-np.cos(v * tau) * 1.6, 0, 1)[:, :, None]
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = (
    np.array([0.472, 0.277, 0.164]) + gray * np.array([0.195, 0.237, 0.261])
) * (rngv.uniform(0.866, 1.113, (D, W, 1)))
fur.use_nodes = True
tex = bpy.data.images.new("Dorn • sable and flax", width=W, height=D)
tex.pixels.foreach_set(pix.ravel())
tex.pack()
nt = fur.node_tree
node = nt.nodes.new("ShaderNodeTexImage")
node.image = tex
nt.links.new(node.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
grid(46, 54, lambda t, v: (face(t, v * tau), H, (v, t)), fur)
for i in range(591):
    t = rand(0.213, 0.729)
    a = rand(0, tau)
    p = face(t, a, -0.006)
    q = face(t + rand(0.035, 0.122), a, rand(0.004, 0.014))
    arc([p, q], lambda u: 0.00148 * (1 - u), H, throat if cos(a) < 0 else hemp, 2, 3)
nose = head + 0.361 * F + 0.022 * Z
oval(nose, 0.039 * X, 0.025 * Y, 0.029 * Z, tear, H, 23, 12)
arc(
    [
        nose + 0.026 * F + 0.012 * Z,
        nose + 0.026 * F - 0.014 * Z,
        nose - 0.031 * Z + 0.002 * F,
    ],
    0.0019,
    H,
    sable,
)
for s in sides:
    p = nose + 0.028 * s * X + 0.017 * F
    oval(p, 0.009 * X, 0.008 * F, 0.009 * Z, sable, H, 9, 6)
    ring(p + 0.004 * F, 0.008 * X, 0.009 * Z, 0.002, H, tear, 15, 4)
    l = face(0.393, 1.091 * s, 0.004)
    tangent = V((s * 0.714, 0.686, 0))
    ring(l - 0.005 * F, 0.031 * tangent, 0.029 * Z, 0.009, H, mahogany, 29, 7)
    oval(l, 0.021 * X, 0.022 * F, 0.025 * Z, tear, H, 24, 13)
    bead(l + 0.021 * F + 0.007 * Z - 0.005 * X, 0.0033, H, pearl)
    arc(
        [
            l - 0.037 * tangent + 0.021 * Z,
            l - 0.006 * tangent + 0.043 * Z,
            l + 0.049 * tangent + 0.024 * Z,
        ],
        lambda t: 0.009 * sin(pi * t),
        H,
        hemp,
    )
    p = head + 0.178 * s * X + 0.087 * F + 0.101 * Z
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = tau * v
        return (
            p
            + 0.036 * s * X
            + 0.021 * Z
            + t * (0.047 * cos(a) * s * X + 0.061 * sin(a) * Z)
            + (0.038 * t**2 - 0.017 * cos(a) * t) * F
        )

    grid(12, 29, lambda t, v: (ear(t, v), w, (t, v)), mahogany)
    tube(lambda v: ear(1, v), 0.009, w, burr, 29)
    tube(lambda v: ear(0.557, v * 0.771 + 0.653), 0.0051, w, blush, 23)
    for j in range(14):
        t = rand(0.178, 0.297)
        p = face(t, s * rand(1.623, 2.291))
        arc(
            [
                p,
                p + 0.071 * s * X + 0.064 * F,
                p + rand(0.109, 0.221) * s * X + 0.133 * F + rand(-0.076, 0.026) * Z,
            ],
            lambda u: 0.0012 * (1 - u),
            H,
            linen if j % 3 else sable,
            9,
            3,
        )
tube(
    lambda t: face(0.183 + 0.034 * abs(2 * t - 1), pi + 0.713 * (2 * t - 1), 0.003),
    0.0034,
    H,
    fold,
    19,
)


# Sweep the winter quills over an egg-shaped mantle. The net follows
# their upper surface and twists in alternating rows around each knot.
def mantle(t, a, r=0):
    x, f, z = profile(
        [
            (0.222, -0.018, 1.119),
            (0.349, 0.064, 1.23),
            (0.321, 0.073, 1.489),
            (0.237, 0.034, 1.646),
            (0.008, 0.021, 1.706),
        ],
        t,
    )
    return V(
        ((x + r) * sin(a), f - (x + r + 0.029) * cos(a), z + 0.096 * r / 0.069 * t * t)
    )


def hood(t):
    return mix("Chest", "Head", ease((t - 0.273) / 0.629))


grid(31, 61, lambda t, v: (mantle(t, tau * v), hood(t), (v, t)), quill)


def spine(p, d, w):
    # Three tonal bands on a tapered triangular cross section.
    u = d.orthogonal().normalized()
    v = d.cross(u).normalized()
    r = rand(0.009, 0.019)

    def point(t, s):
        a = s * tau
        return p + t * d + r * (1 - t**2) * (u * cos(a) + v * sin(a))

    for a, b, m in [
        (0, 0.554, quill),
        (0.554, 1, tip if rng.random() < 0.412 else burr),
    ]:
        grid(1, 3, lambda t, v: (point(a + t * (b - a), v), w, (v, t)), m)


for i in range(614):
    t = rand(0.041, 0.932)
    a = rand(0.01, tau - 0.01)
    if (a < 0.55 or a > tau - 0.55) and 0.354 < t < 0.687:
        continue
    p = mantle(t, a, -0.006)
    d = V((sin(a), -cos(a) + 0.211, t * 2.18 - 0.946)).normalized()
    spine(p, d * rand(0.061, 0.127), hood(t))
for j in range(14):
    for s in sides:

        def cord(t):
            a = tau * j / 14 + t * 1.77 * s
            # Pull the narrowest diamonds back above his eyes.
            u = ease((cos(a) - 0.519) / 0.475) * ease((t - 0.271) / 0.378)
            return mantle(t + 0.046 * u * ease((0.938 - t) / 0.191), a, 0.055)

        tube(
            lambda t: cord(0.037 + 0.927 * t),
            0.0058,
            lambda t: hood(0.037 + 0.927 * t),
            net,
            31,
            5,
        )
        if s > 0:
            for i in range(1, 8):
                t = i * pi / (14 * 1.77)
                bead(cord(t), 0.011, hood(t), net)
for j in [0.039, 0.95]:
    tube(lambda t: mantle(j, tau * t, 0.053), 0.009, hood(j), net, 63)
# A second whorl below the cervicals anchors the mantle at the waist.
oval(V((0, 0.269, 1.031)), 0.399 * X, 0.274 * Y, 0.454 * Z, quill, torso, 22, 21)
for i in range(387):
    a = rand(0.109, pi - 0.109)
    b = rand(-1.129, 1.118)
    d = V((cos(a) * cos(b), sin(a) * cos(b), sin(b)))
    p = V((0.387 * d.x, 0.269 + 0.271 * d.y, 1.031 + 0.446 * d.z))
    spine(p, (d - 0.49 * Z).normalized() * rand(0.064, 0.129), torso)
# Insert pale quill bunches under the net over the brow and below
# the ear. The pointed silhouette continues over both shoulders.
for s in sides:
    for i in range(163):
        a = s * rand(0.021, 1.579)
        t = rand(0.253, 0.869)
        if 0.346 < t < 0.711 and abs(a) < 0.643:
            continue
        base = mantle(t, a, -0.011)
        d = V((sin(a) * 1.221, -cos(a), t * 2.414 - 1.073)).normalized()
        spine(base, d * rand(0.076, 0.13), hood(t))


def coat(t, v, r=0):
    a = tau * v
    size, z = profile(
        [
            (0.453, 0.537),
            (0.406, 0.741),
            (0.372, 0.927),
            (0.391, 1.134),
            (0.346, 1.218),
            (0.128, 1.354),
        ],
        t,
    )
    size += r + 0.017 * cos(a * 17 + t * 8) + 0.014 * cos(23 * a + t * 3)
    return V(
        (
            size * sin(a),
            0.031 - (size - 0.032) * cos(a),
            z - 0.022 * sin(7 * a) * (1 - t) + 0.014 * cos(11 * a - t * 27),
        )
    )


def cw(t, v):
    if t < 0.412:
        return mix(
            "Root",
            f"Apron.{1 if v%1<.5 else -1}",
            ease(1 - t / 0.412) * ease(abs(sin(v * tau)) * 3.5),
        )
    return mix("Root", "Chest", ease((t - 0.412) / 0.269))


grid(
    38,
    91,
    lambda t, v: (coat(t, v), cw(t, v), uv(356 + 39 * sin(v * tau), 592 - 121 * t)),
    panel,
)
for i in range(6):
    t = 0.563 + 0.051 * i
    bead(coat(t, 0, 0.017), 0.016, cw(t, 0), copper)


def apron(t, v, r=0):
    u = 0.241 * (v - 0.5)
    return coat(0.666 * (1 - t), u, 0.039 + 0.069 * t**2 + r) - 0.168 * t * t * Z


grid(
    29,
    49,
    lambda t, v: (
        apron(t, v),
        cw(0.666 * (1 - t), (v - 0.5) * 0.241),
        uv(429 + 181 * v, 618 + t * 513),
    ),
    panel,
)
for i in range(8):
    v = (i + 0.5) / 8
    tube(
        lambda t: apron(t, v, 0.004),
        0.0021,
        lambda t: cw(0.666 * (1 - t), (v - 0.5) * 0.241),
        net,
        31,
        4,
    )
for s in sides:
    grid(
        24,
        6,
        lambda t, v: (
            coat(0.664 + 0.255 * t, (0.101 + 0.019 * v) * s, 0.036),
            torso,
            uv(419 + 29 * v, 714 - 106 * t),
        ),
        panel,
    )
    bead(coat(0.671, 0.111 * s, 0.047), 0.012, torso, brass)
    w = group(f"Pantry.{s}")
    p = V((s * 0.224, -0.367, 0.912))
    for j in [0, 1]:
        q = p + (0.043 * s - 0.093 * j * s) * X + 0.131 * F - (0.131 + 0.027 * j) * Z
        arc([p, p + 0.067 * F - 0.027 * Z, q], 0.007, w, net)
        if s < 0:
            ring(q, 0.026 * X, 0.028 * Z, 0.0067, w, iron, 17)
            arc([q - 0.023 * Z, q - 0.171 * Z], 0.007, w, copper)
            for u in [0.142, 0.166]:
                arc([q - u * Z, q - u * Z - 0.029 * X], 0.009, w, iron)
        else:
            arc([q, q - 0.128 * Z], 0.047, w, copper, 9, 17)
            bead(q, 0.048, w, copper)
            for u in [0, 0.107, 0.127]:
                ring(q - u * Z, 0.048 * X, 0.048 * Y, 0.004, w, brass, 17)
            for i in range(6):
                bead(q + V((0.032 * sin(i), -0.033 * cos(i), 0.031)), 0.004, w, sable)
for j in range(3):
    tube(
        lambda v: coat(0.413 + 0.016 * j + 0.013 * sin(v * 36 + j), v, 0.054),
        0.019,
        waist,
        net,
        86,
    )


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    limit = 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
    )
    if limit < 1:
        grid(
            16,
            29,
            lambda u, v: (
                point(limit + u * (1 - limit), v),
                weights(limit + u * (1 - limit)),
                (u, v),
            ),
            skin,
        )
    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.143, 0.159, 0.173, 0.176, 0.161, 0.139, 0.141, 0.084, 0.061],
        lambda u, v: uv(231 + 16 * sin(tau * v), 1123 + 143 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1462 - 54 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (302, 1441))
    for i in range(3):
        arc(
            [
                h
                + V(
                    (
                        0.059 * k,
                        -0.116 + 0.019 * i,
                        0.025 - 0.011 * i + 0.028 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.005,
            shoe,
            tar,
            9,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.112, 0.143, 0.152, 0.163, 0.139, 0.151, 0.137, 0.096, 0.063],
        lambda u, v: uv(308 + 42 * sin(v * tau), 433 + u * 184),
    )
    textile(a, 0.143 * X, 0.137 * Y, 0.132 * Z, group(upper), (341, 531))
    for j in range(4):
        t = 0.797 + 0.046 * j
        tube(
            lambda v: sleeve(t + 0.026 * sin(v * 41), v),
            0.016,
            sw(t),
            linen if j % 3 else straw,
            49,
            6,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.069 * X, 0.063 * F, 0.073 * Z, mahogany, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.046 - 0.032 * j) * Z
            points = [
                p - 0.047 * X - 0.049 * F,
                p - 0.051 * X + 0.014 * F,
                p - 0.021 * X + 0.04 * F,
                p + 0.019 * X + 0.033 * F,
                p + 0.028 * X + 0.023 * F,
            ]
        else:
            p = h + (0.044 - 0.031 * j) * X
            points = [
                p,
                p + 0.055 * F - 0.024 * X,
                p - 0.042 * X + 0.102 * F,
                p - 0.069 * X + 0.189 * F + 0.021 * Z,
                p - 0.079 * X + 0.201 * F + 0.043 * Z,
            ]
        arc(points, lambda t: 0.021 - 0.008 * t, w, mahogany, 14, 7)
        arc(
            [
                points[-2],
                points[-1],
                points[-1] + 0.017 * (points[-1] - points[-2]).normalized(),
            ],
            lambda t: 0.011 * (1 - t**2),
            w,
            tear,
            7,
            6,
        )
    if s < 0:
        arc(
            [h + 0.037 * X, h + 0.058 * X + 0.057 * Z, grip + 0.031 * X + 0.064 * Z],
            0.019,
            group("Thumb.-1"),
            mahogany,
        )
    else:
        arc(
            [
                h + 0.04 * X,
                h + 0.096 * X + 0.061 * Z,
                h + 0.071 * X + 0.099 * Z + 0.057 * F,
            ],
            0.022,
            group("Thumb.1"),
            mahogany,
        )


# Both vessels have a full inner and outer glaze. The lip is rolled
# into the wall to make silhouette and reflection read when tilted.
def dish(c, r, d, q, w, m):
    def cup(v, t):
        radius, z = profile(
            [
                (0.001, 0),
                (0.449, 0.043),
                (0.773, 0.327),
                (0.946, 0.783),
                (1, 1),
                (0.966, 1.021),
                (0.931, 0.89),
                (0.738, 0.371),
                (0.437, 0.137),
                (0.001, 0.091),
            ],
            t,
        )
        return c + q @ (r * radius * (cos(v * tau) * X + sin(v * tau) * Y) + d * z * Z)

    grid(28, 43, lambda t, v: (cup(v, t), w, (t, v)), m)
    tube(lambda v: cup(v, 0.513), 0.0046, w, edge, 46, 6)


w = group("Ladle")
arc([grip - 0.533 * Z, grip + 0.221 * Z], 0.018, w, tin, 17, 11)
for u in [-0.509, -0.421, 0.168]:
    bead(grip + u * Z, 0.031, w, edge)
    ring(grip + u * Z, 0.03 * X, 0.03 * F, 0.004, w, brass)
dish(grip + 0.278 * Z - 0.036 * F, 0.103, 0.078, Q(X, 1.037), w, tin)
arc([grip + 0.192 * Z, grip + 0.241 * Z, grip + 0.277 * Z - 0.027 * F], 0.026, w, edge)
w = group("Bowl")
dish(bowl - 0.047 * Z, 0.148, 0.104, Q(), w, glaze)
ring(bowl - 0.049 * Z, 0.067 * X, 0.067 * F, 0.008, w, glaze)
oval(bowl + 0.038 * Z, 0.131 * X, 0.132 * Y, 0.004 * Z, amber, w, 37, 9)
for i in range(17):
    p = bowl + 0.043 * Z + rand(-0.092, 0.092) * X + rand(-0.066, 0.066) * F
    oval(p, 0.013 * X, 0.008 * F, 0.006 * Z, net if i % 2 else straw, w, 7, 5)

mesh.finish("A bowl for yesterday")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.019
        + 0.053 * breath
        + 0.117 * step * cos(p)
        - 0.217 * inhale
        + 0.296 * vent
        - 0.173 * hit
        + 0.181 * trace,
    ) @ Q(
        X,
        0.036
        + 0.029 * cos(p)
        + 0.047 * step
        - 0.126 * inhale
        + 0.168 * vent
        - 0.161 * hit
        + 0.116 * back
        + 0.331 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            -0.161
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            X,
            -0.092
            + 0.031 * cos(p)
            + 0.147 * inhale
            - 0.161 * vent
            - 0.213 * trace
            + 0.23 * bow,
        ),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.231 * step * max(0, cos(p) * s)
                - 0.171 * vent
                - 0.079 * hit
                - 0.089 * trace
                - 0.164 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.013 * breath
                + 0.016 * step * cos(p)
                - 0.033 * inhale
                + 0.171 * vent * (s > 0)
                + 0.031 * hit
                - 0.054 * trace
                + 0.036 * bow,
            ),
        )
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.097 * sin(2 * p)
                    + 0.117 * step * cos(p)
                    - 0.153 * inhale
                    + 0.221 * vent
                    + 0.367 * hit
                    - 0.192 * listen
                    + 0.301 * bow
                ),
            ),
        )
        key(
            f"Pantry.{s}",
            Q(
                X,
                0.029 * s
                + 0.047 * sin(p + 0.632 * s)
                + 0.328 * step * cos(p + 0.557 * s)
                + 0.179 * inhale
                - 0.368 * vent
                + 0.163 * hit
                - 0.127 * trace
                + 0.114 * bow,
            )
            @ Q(Y, 0.081 * s * sin(p)),
        )
    key(
        "Ladle",
        Q(
            Y,
            -0.097
            + 0.032 * breath
            + 0.031 * step
            - 0.126 * inhale
            + 0.107 * vent
            + 0.029 * hit
            + 0.113 * trace,
        ),
    )
    key(
        "Bowl",
        Q(
            Y,
            0.036 * breath
            + 0.041 * step * cos(p)
            - 0.047 * inhale
            + 0.037 * vent
            + 0.181 * hit
            + 0.021 * trace,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(
                    Z,
                    0.031
                    - 0.061 * breath
                    + 0.047 * step * cos(p)
                    - 0.196 * inhale
                    + 0.019 * vent
                    + 0.061 * hit
                    - 0.042 * trace,
                )
                @ Q(
                    Y,
                    -0.031
                    + 0.027 * breath
                    + 0.052 * step
                    - 0.147 * inhale
                    + 0.054 * vent
                    + 0.143 * hit
                    + 0.346 * trace
                    + 0.127 * bow,
                )
                @ Q(
                    X,
                    0.064
                    + 0.041 * cos(p)
                    + 0.142 * step * cos(p)
                    - 0.173 * inhale
                    + 1.503 * vent
                    + 0.379 * recover
                    - 0.257 * hit
                    + 0.088 * listen
                    + 0.831 * trace
                    + 0.314 * kneel,
                )
            )
            target = h + V(
                (
                    -0.037 * breath
                    - 0.051 * step
                    - 0.176 * inhale
                    + 0.351 * vent
                    - 0.059 * hit
                    + 0.288 * trace
                    - 0.081 * kneel,
                    -0.026 * breath
                    - 0.139 * step * cos(p)
                    + 0.278 * inhale
                    - 0.429 * vent
                    - 0.077 * hit
                    - 0.089 * trace
                    - 0.061 * bow,
                    0.026
                    + 0.022 * cos(p)
                    - 0.076 * step
                    + 0.279 * inhale
                    - 0.181 * vent
                    + 0.034 * hit
                    + 0.016 * trace
                    - 0.191 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                -0.036
                + 0.023 * breath
                - 0.045 * step * cos(p)
                - 0.073 * inhale
                + 0.117 * vent
                - 0.137 * hit
                - 0.101 * listen,
            ) @ Q(
                X,
                0.015
                + 0.037 * breath
                - 0.061 * step * cos(p)
                - 0.086 * inhale
                + 0.133 * vent
                + 0.276 * hit
                + 0.116 * trace
                - 0.147 * kneel,
            )
            target = h + V(
                (
                    0.027 * breath
                    + 0.029 * step
                    - 0.121 * inhale
                    + 0.282 * vent
                    + 0.081 * hit
                    - 0.278 * trace
                    + 0.031 * bow,
                    -0.018 * breath
                    - 0.073 * step * cos(p)
                    - 0.156 * inhale
                    + 0.248 * vent
                    + 0.041 * hit
                    - 0.184 * trace
                    - 0.069 * bow,
                    0.012
                    + 0.021 * cos(p)
                    + 0.071 * step
                    + 0.103 * inhale
                    + 0.011 * vent
                    + 0.094 * hit
                    + 0.193 * trace
                    - 0.087 * bow,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.421 * s * X + 0.637 * Y - 0.781 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
