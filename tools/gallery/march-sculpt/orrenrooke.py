"""Orren Rooke • Salt house interpreter. Blender 4.3 -- model.glb."""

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
    "Orren Rooke", bpy.data.armatures.new("The Court of Hide and Horn")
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
rng = random.Random(431529)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.126, 1.852))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.286, 0, 1.549))
    elbow = V((s * 0.399, -0.052, 1.194))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.502, -0.407, 1.476)) if s < 0 else V((0.307, -0.373, 1.213))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    p = arms[s][1]
    joint(f"Robe.{s}", p, p - 0.512 * Z, f"Arm.{s}")
p = head + 0.171 * F - 0.047 * Z
joint("Bill", p, p + 0.077 * F - 0.063 * Z, "Head")
grip = arms[-1][2] + 0.067 * F - 0.024 * Z
joint("Baton", grip, grip + 0.416 * Z, "Hand.-1")
scroll = arms[1][2] + 0.119 * F + 0.077 * Z
joint("Vow", scroll, scroll + 0.121 * X, "Hand.1")
joint("Seal", scroll, scroll - 0.263 * Z, "Vow")
for i in range(3):
    p = root + 0.217 * Y + 0.05 * (i - 1) * X
    joint(f"Tail.{i}", p, p + 0.661 * Y - 0.647 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Court of cobalt",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/orren_rooke.png",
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
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
gilt = finish("Salt gilt", (0.613, 0.348, 0.087), 0.786, 0.293)
scrollpaper = finish("Folded affidavits", (0.514, 0.337, 0.196), rough=0.811)
wax = finish("Attestation", (0.243, 0.028, 0.017), rough=0.481)
bloom = finish("Rain plumage", (0.141, 0.122, 0.132), rough=0.813)
fog = finish("Cloud plumage", (0.284, 0.269, 0.251), rough=0.741)
flax = finish("White cheek", (0.687, 0.621, 0.511), rough=0.767)
rust = finish("Tail red", (0.251, 0.023, 0.009), rough=0.771)
agate = finish("Black bill", (0.018, 0.013, 0.019), 0.189, 0.366)
yellow = finish("Sun iris", (0.534, 0.238, 0.033), 0.121, 0.269)
indigo = finish("Ink lining", (0.009, 0.018, 0.057), rough=0.83)
scale = finish("Ash scale", (0.111, 0.097, 0.093), rough=0.621)
# Two ranks of short scalloped feathers under each white orbital.
oval(head, 0.169 * X, 0.209 * Y, 0.177 * Z, bloom, H, 31, 21)
oval(head - 0.101 * Z + 0.039 * Y, 0.164 * X, 0.169 * Y, 0.171 * Z, bloom, H, 26, 14)
for j in range(11):
    a = 0.82 + j * 0.156
    for i in range(24):
        v = tau * (i + 0.5 * (j % 2)) / 24
        q = V(
            (0.172 * sin(a) * sin(v), -0.206 * sin(a) * cos(v), 0.181 * cos(a) - 0.014)
        )
        if abs(v - pi) > 2.164 and a < 2.01:
            continue
        d = V((sin(v), -cos(v), 0))
        b = Z.cross(d)
        p = head + q

        def feather(t, u):
            x = u * 2 - 1
            return (
                p
                + b * x * 0.027
                - 0.046 * t * Z
                + d * (0.027 * t - 0.019 * x * x)
                + 0.022 * x * x * Z * t**4
            )

        grid(4, 7, lambda t, u: (feather(t, u), H, (t, u)), bloom)
        tube(lambda u: feather(1, u), 0.00166, H, fog, 8, 4)
for s in sides:
    p = head + V((0.096 * s, -0.151, 0.039))
    n = V((0.611 * s, -0.792, 0))
    d = V((0.792, 0.611 * s, 0))
    oval(p, 0.084 * d, 0.031 * n, 0.089 * Z, flax, H, 26, 15)
    c = p + 0.031 * n
    for i in range(27):
        u = tau * i / 27
        r = cos(u) * Z + sin(u) * d
        arc(
            [c + r * 0.032, c + r * 0.053, c + r * 0.081 - 0.017 * n],
            0.0014,
            H,
            linen if i % 3 else pale,
            5,
            4,
        )
    ring(c, 0.03 * d, 0.032 * Z, 0.0049, H, linen)
    oval(c, 0.026 * d, 0.019 * n, 0.028 * Z, yellow, H, 26, 15)
    oval(c + 0.016 * n, 0.013 * d, 0.007 * n, 0.015 * Z, tear, H, 18, 11)
    bead(c + 0.023 * n + 0.007 * Z - 0.004 * X, 0.0031, H, pearl)
    arc(
        [
            p + 0.031 * n - 0.045 * s * d + 0.011 * Z,
            p + 0.023 * n + 0.046 * Z,
            p + 0.061 * s * d + 0.023 * Z,
        ],
        0.009,
        H,
        flax,
        13,
        6,
    )


# Heavy hooked bill and a distinct hinge for the repeated wedding vow.
def upper(t, v):
    x, y, z, h = profile(
        [
            (0.066, 0.131, 0.037, 0.052),
            (0.068, 0.188, 0.035, 0.061),
            (0.047, 0.239, -0.009, 0.062),
            (0.031, 0.247, -0.059, 0.039),
            (0.001, 0.221, -0.114, 0.001),
        ],
        t,
    )
    return head + V(
        (
            x * sin(v * tau),
            -y - h * cos(v * tau),
            z - 0.017 * sin(pi * t) * sin(v * tau) ** 2,
        )
    )


grid(29, 27, lambda t, v: (upper(t, v), H, (v, t)), agate)
for s in sides:
    p = upper(0.329, s * 0.169)
    oval(p, 0.008 * X, 0.011 * F, 0.009 * Z, sable, H)
    arc(
        [upper(0.36, s * 0.249), upper(0.47, s * 0.238), upper(0.74, s * 0.183)],
        0.0022,
        H,
        iron,
    )
w = group("Bill")
oval(head + 0.194 * F - 0.066 * Z, 0.069 * X, 0.077 * Y, 0.049 * Z, agate, w, 23, 14)
arc(
    [
        head + 0.184 * F - 0.034 * Z - 0.061 * X,
        head + 0.251 * F - 0.032 * Z,
        head + 0.184 * F - 0.034 * Z + 0.061 * X,
    ],
    0.0061,
    w,
    tar,
)


# The two top folds are pinched up like corners of a document. Slip a
# fan of paper between the cobalt shells and tack it down with red wax.
def hood(t, v, r=0):
    a = tau * v
    k = 0.236 + 0.071 * sin(pi * t) + 0.011 * cos(9 * a + 2 * t) + r
    return head + V(
        (
            k * sin(a),
            -0.141 + 0.416 * t - 0.031 * cos(a * 5),
            k * cos(a) + 0.093 * sin(2 * a) ** 8 * max(0, cos(a)) - 0.029,
        )
    )


grid(
    23,
    79,
    lambda t, v: (hood(t, v), H, uv(351 + 51 * sin(tau * v), 67 + t * 44)),
    panel,
)
for t in [0, 0.052, 0.842, 0.989]:
    tube(lambda v: hood(t, v, 0.004), 0.0061, H, gilt, 84)
for j in range(20):
    v = j / 20

    def fold(t, u):
        a = v + u / 20
        return hood(0, a, -0.064 * t) + F * (0.023 * sin(2 * pi * u) + 0.041 * t)

    grid(6, 11, lambda t, u: (fold(t, u), H, (u, t)), scrollpaper)
    tube(lambda t: fold(t, 0.25), 0.0023, H, linen, 6, 4)
    if j % 3 == 0:
        p = fold(0.57, 0.39)
        oval(p, 0.019 * X, 0.007 * F, 0.018 * Z, wax, H, 12, 7)
        ring(p + 0.008 * F, 0.013 * X, 0.012 * Z, 0.0016, H, brass, 12, 4)
grid(
    14,
    52,
    lambda t, v: (
        hood(1, v).lerp(head + 0.196 * Y, t) + 0.093 * sin(t * pi) * Y,
        H,
        uv(346 + 41 * sin(tau * v), 81 + 21 * t),
    ),
    panel,
)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.226, 0.183, 1.279),
            (0.228, 0.172, 1.411),
            (0.274, 0.204, 1.519),
            (0.249, 0.145, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(386 + 28 * sin(tau * v), 583 - 136 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(423 + 17 * t, 991 + 29 * v)),
        panel,
    )
    for k in [-1, 1]:
        tube(lambda t: fn(t, k * width * 0.5), 0.0028, w, wood, 36, 5)
        stitch(lambda t: fn(t, k * width * 0.37) + 0.003 * F, w, straw, 32)


def buckle(p, angle, w, r):
    a = Q(Y, angle) @ X
    b = Q(Y, angle) @ Z
    corners = [p + r * (a * i + b * k) for i, k in [(-1, 1), (1, 1), (1, -1), (-1, -1)]]
    for i in range(4):
        arc([corners[i], corners[(i + 1) % 4]], 0.005, w, brass, 3, 7)
        bead(corners[i], 0.006, w, copper)
    arc([p - r * b, p + r * b], 0.003, w, copper, 3)
    arc([p, p + a * r * 1.27 + 0.004 * F], 0.003, w, brass, 4)


# The robe opens over two long grey feet with independent talons.
def gown(t, v):
    a = tau * v
    r = 0.257 + t * 0.176 + 0.021 * sin(15 * a + t * 5) + 0.009 * cos(24 * a)
    return V(
        (
            r * sin(a),
            0.046 * t - r * cos(a),
            1.194
            - 0.877 * t
            + 0.083 * t * max(0, cos(a)) ** 7
            + 0.036 * sin(7 * a) * t,
        )
    )


def gw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.447) * ease(4 * abs(sin(tau * v))),
    )


grid(
    31,
    87,
    lambda t, v: (gown(t, v), gw(t, v), uv(317 + 31 * sin(tau * v), 777 + 311 * t)),
    panel,
)
for s in sides:
    grid(
        24,
        11,
        lambda t, u: (
            gown(t, s * (0.056 + 0.043 * u)) + V((s * 0.009, -0.017, 0)),
            gw(t, 0.062 * s),
            uv(439 + 29 * u, 711 + t * 483),
        ),
        panel,
    )
    for v in [0.056, 0.099]:
        tube(
            lambda t: gown(t, s * v) + V((s * 0.009, -0.017, 0)),
            0.0041,
            lambda t: gw(t, s * v),
            gilt,
            31,
        )
    arc(
        [
            jerkin(0.759, s * 0.189, 0.034),
            jerkin(0.546, s * 0.349, 0.023),
            jerkin(0.286, -0.043 * s, 0.029),
        ],
        0.031,
        torso,
        brass,
    )
for j in [0.903, 0.947, 0.987]:
    tube(lambda v: gown(j, v), 0.0043, lambda v: gw(j, v), gilt, 88)
tube(lambda v: jerkin(0.246, tau * v, 0.043), 0.031, waist, brass, 67)
for i, t in enumerate([0.249, 0.736]):
    p = jerkin(t, 0, 0.081)
    ring(p, 0.047 * X, 0.047 * Z, 0.008, jw(t), gilt)
    for k in range(8):
        arc(
            [p, p + 0.041 * (X * sin(k * tau / 8) + Z * cos(k * tau / 8))],
            0.0051,
            jw(t),
            brass,
            4,
        )
    bead(p, 0.013, jw(t), gilt)
# Rust-red flight feathers. Each third of the fan follows its own hinge.
for i in range(13):
    a = i / 12
    q = root + 0.189 * Y + 0.171 * (a - 0.5) * X
    p = V((0.417 * (a - 0.5) + 0.263, 0.812 - 0.128 * a, 0.181 + 0.297 * abs(a - 0.51)))
    w = group(f"Tail.{min(2,int(3*a))}")

    def feather(t, v):
        x = 2 * v - 1
        return q.lerp(p, t) + V(
            (
                0.071 * x * sin(t * pi) ** 0.444,
                0.036 * cos(pi * x) + 0.064 * sin(t * pi),
                0.041 * x * x * t,
            )
        )

    grid(
        17,
        7,
        lambda t, v: (feather(t, v), w, uv(783 + 29 * v, 963 + 211 * t)),
        panel if i % 3 else rust,
    )
    tube(lambda t: feather(t, 0.5), 0.0023, w, rust, 14, 4)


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
        [0.117, 0.113, 0.113, 0.102, 0.083, 0.071, 0.052, 0.041, 0.033],
        lambda u, v: uv(231 + 16 * sin(tau * v), 1193 + 209 * u),
    )
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.053 - 0.023 * t,
        group(f"Shin.{s}"),
        scale,
        15,
        11,
    )
    for j in range(12):
        t = 0.349 + 0.051 * j
        tube(lambda v: leg(0.5 + 0.5 * t, v), 0.007, lw(0.5 + 0.5 * t), scale, 18)
    # Three forward toes and a back toe end in polished dark nails.
    oval(h - 0.041 * Z, 0.051 * X, 0.068 * Y, 0.059 * Z, scale, shoe)
    for j in range(4):
        d = Q(Z, (j - 1) * 0.623) @ F if j < 3 else Y
        p = h - 0.067 * Z + 0.036 * d
        q = p + 0.116 * d - 0.014 * Z
        arc(
            [p, p + 0.049 * d - 0.008 * Z, q],
            lambda t: 0.026 - 0.008 * t,
            shoe,
            scale,
            9,
            7,
        )
        for i in range(5):
            t = 0.123 + i * 0.183
            r = 0.026 - 0.008 * t
            ring(
                p.lerp(q, t) - 0.002 * Z, d.cross(Z) * r, Z * r, 0.003, shoe, fog, 13, 4
            )
        arc(
            [q, q + 0.026 * d + 0.003 * Z, q + 0.053 * d - 0.028 * Z],
            lambda t: 0.014 * (1 - t),
            shoe,
            agate,
            8,
            7,
        )
        oval(q - 0.012 * Z, 0.013 * X, 0.016 * Y, 0.0178 * Z, scale, shoe, 8, 5)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.106, 0.127, 0.116, 0.109, 0.101, 0.087, 0.069, 0.051, 0.044],
        lambda t, v: uv(403 + 17 * sin(v * tau), 532 - 79 * t),
    )
    textile(a, 0.143 * X, 0.149 * Y, 0.126 * Z, group(upper), (493, 477))
    for i in range(4):
        for j in range(9):
            p = sleeve(0.621 + i * 0.078, j / 9)
            axis = (h - k).normalized() * 0.054
            oval(
                p,
                0.027 * X,
                0.026 * Y,
                axis,
                bloom if i % 2 else fog,
                group(lower),
                8,
                5,
            )
    w = group(f"Robe.{s}")

    def tab(t, v):
        return k + V(
            (
                s * (0.104 * sin(v * tau) + 0.034 * cos(v * 41)),
                0.149 * cos(v * tau) + 0.134 * t,
                -t * (0.527 + 0.081 * cos(v * 17)),
            )
        )

    grid(
        24,
        37,
        lambda t, v: (tab(t, v), w, uv(181 + 31 * sin(tau * v), 542 + 231 * t)),
        panel,
    )
    for v in [0.061, 0.149, 0.894]:
        tube(lambda t: tab(t, v), 0.0071, w, gilt, 23, 5)
    w = group(f"Hand.{s}")
    oval(h, 0.051 * X, 0.057 * Y, 0.067 * Z, scale, w)
    for j in range(3):
        if s < 0:
            p = grip + (0.054 - 0.041 * j) * Z
            u = [
                p - 0.044 * X - 0.051 * F,
                p - 0.047 * X + 0.021 * F,
                p + 0.021 * X + 0.044 * F,
                p + 0.061 * X + 0.021 * F,
                p + 0.064 * X - 0.017 * F,
            ]
        else:
            p = h + 0.034 * (j - 1) * X
            u = [
                p,
                p + 0.081 * F,
                p + 0.16 * F + 0.044 * Z,
                p + 0.174 * F + 0.094 * Z,
                p + 0.133 * F + 0.129 * Z,
            ]
        arc(u[:3], lambda t: 0.021 - 0.007 * t, w, scale, 12, 8)
        for i in range(8):
            bead(path(u[:3], i / 8), 0.019 - 0.003 * i / 8, w, scale)
        arc(u[2:], lambda t: 0.016 * (1 - t * t), w, agate, 9, 8)
    arc(
        [h, h - 0.044 * s * X + 0.053 * Z, h - 0.017 * s * X + 0.076 * F + 0.063 * Z],
        0.017,
        group(f"Thumb.{s}"),
        agate,
    )
w = group("Baton")
arc([grip - 1.263 * Z, grip + 0.371 * Z], 0.017, w, gilt, 21, 11)
for i in [-1.231, -1.163, -1.064, 0.219, 0.249, 0.331]:
    bead(grip + i * Z, 0.029, w, gilt)
    ring(grip + i * Z, 0.03 * X, 0.03 * F, 0.0041, w, brass)
for s in sides:
    p = grip + 0.409 * Z + 0.046 * s * X + 0.017 * s * Z
    ring(p, 0.071 * X + 0.042 * s * Y, 0.064 * Z, 0.013, w, gilt, 31, 8)
w = group("Vow")
grid(
    27,
    11,
    lambda t, v: (
        scroll
        + 0.291 * (v - 0.5) * X
        + 0.048 * (0.56 + 0.44 * t) * (F * cos(9 * t) + Z * sin(9 * t)),
        w,
        (t, v),
    ),
    scrollpaper,
)
for j in [-1, 0, 1]:
    ring(scroll + 0.008 * j * X, 0.051 * F, 0.051 * Z, 0.004, w, wax)
w = group("Seal")
arc(
    [
        scroll - 0.046 * Z,
        scroll - 0.081 * F - 0.094 * Z,
        scroll - 0.094 * F - 0.216 * Z,
    ],
    0.004,
    w,
    wax,
    11,
)
p = scroll - 0.094 * F - 0.217 * Z
oval(p, 0.034 * X, 0.009 * Y, 0.034 * Z, wax, w)
ring(p + 0.007 * F, 0.024 * X, 0.024 * Z, 0.0027, w, brass, 17)

mesh.finish("His own voice")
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
        - 0.253 * inhale
        + 0.313 * vent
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
            -0.081
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            Z,
            -0.246
            + 0.143 * breath
            - 0.219 * step * cos(p)
            + 0.368 * vent
            - 0.226 * trace,
        )
        @ Q(
            X,
            -0.031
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
            f"Robe.{s}",
            Q(
                X,
                0.091
                + 0.051 * breath
                + 0.126 * step * cos(p)
                + 0.241 * inhale
                + 0.116 * vent
                + 0.112 * hit
                + 0.293 * trace
                + 0.117 * kneel,
            ),
        )
    # Two short imitations on the vow, a sustained answer on contact.
    call = 0.5 - 0.5 * cos(4 * p)
    key(
        "Bill",
        Q(
            X,
            0.011
            + 0.061 * call
            + 0.076 * step
            + 0.244 * inhale
            + 0.389 * vent
            + 0.267 * hit
            + (0.119 + 0.176 * call) * trace
            + 0.08 * bow,
        ),
    )
    key(
        "Baton",
        Q(
            Y,
            0.029 * breath
            + 0.033 * step
            - 0.093 * inhale
            + 0.056 * vent
            + 0.031 * hit
            - 0.061 * trace,
        ),
    )
    key(
        "Vow",
        Q(
            X,
            0.053 * breath
            + 0.064 * step * cos(p)
            + 0.216 * inhale
            + 0.146 * vent
            + 0.104 * hit
            - 0.091 * trace
            - 0.141 * kneel,
        ),
    )
    key(
        "Seal",
        Q(
            X,
            0.117 * sin(p + 0.591)
            + 0.481 * step * cos(p - 0.581)
            - 0.523 * inhale
            + 0.433 * vent
            + 0.263 * hit
            - 0.154 * trace
            - 0.33 * bow,
        ),
    )
    for j in range(3):
        key(
            f"Tail.{j}",
            Q(
                Z,
                0.04 * (j - 1)
                + 0.083 * sin(p + j * 0.471)
                - 0.209 * step * cos(p)
                + 0.177 * inhale
                - 0.241 * vent
                + 0.264 * hit
                + 0.196 * trace
                - 0.134 * bow,
            )
            @ Q(
                X,
                0.033
                + 0.026 * breath
                + 0.096 * step
                + 0.041 * inhale
                + 0.162 * vent
                + 0.111 * hit
                + 0.061 * trace
                + 0.157 * bow,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(
                    Z,
                    0.072
                    - 0.044 * breath
                    + 0.081 * step * cos(p)
                    - 0.205 * inhale
                    + 0.027 * vent
                    + 0.053 * hit
                    + 0.136 * trace,
                )
                @ Q(
                    Y,
                    -0.041
                    + 0.039 * breath
                    + 0.083 * step
                    - 0.26 * inhale
                    + 0.148 * vent
                    + 0.07 * hit
                    + 0.091 * trace
                    + 0.549 * bow,
                )
                @ Q(
                    X,
                    0.046
                    + 0.039 * cos(p)
                    + 0.211 * step * cos(p)
                    - 0.211 * inhale
                    + 1.627 * vent
                    + 0.356 * recover
                    - 0.321 * hit
                    + 0.103 * listen
                    - 0.167 * trace
                    + 0.491 * kneel,
                )
            )
            target = h + V(
                (
                    -0.028 * breath
                    - 0.052 * step
                    - 0.123 * inhale
                    + 0.281 * vent
                    - 0.039 * hit
                    - 0.029 * trace
                    - 0.129 * kneel,
                    -0.031 * breath
                    - 0.119 * step * cos(p)
                    + 0.278 * inhale
                    - 0.491 * vent
                    - 0.084 * hit
                    - 0.133 * trace
                    - 0.037 * bow,
                    0.071
                    + 0.018 * cos(p)
                    - 0.016 * step
                    + 0.246 * inhale
                    - 0.184 * vent
                    + 0.081 * hit
                    + 0.169 * trace
                    + 0.013 * kneel,
                )
            )
        else:
            hand = Q(
                Z,
                -0.07
                + 0.073 * breath
                - 0.067 * step * cos(p)
                - 0.271 * inhale
                + 0.223 * vent
                - 0.198 * hit
                - 0.347 * listen,
            ) @ Q(
                X,
                0.017
                + 0.037 * breath
                - 0.136 * step * cos(p)
                - 0.265 * inhale
                + 0.221 * vent
                + 0.241 * hit
                - 0.369 * trace
                - 0.074 * kneel,
            )
            target = h + V(
                (
                    0.041 * breath
                    + 0.029 * step
                    - 0.196 * inhale
                    + 0.284 * vent
                    + 0.041 * hit
                    - 0.26 * trace
                    + 0.026 * bow,
                    -0.044 * breath
                    - 0.14 * step * cos(p)
                    - 0.221 * inhale
                    + 0.108 * vent
                    - 0.038 * hit
                    - 0.201 * trace
                    - 0.047 * bow,
                    0.074
                    + 0.044 * cos(p)
                    + 0.063 * step
                    + 0.287 * inhale
                    + 0.133 * vent
                    + 0.118 * hit
                    + 0.312 * trace
                    + 0.141 * kneel,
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
