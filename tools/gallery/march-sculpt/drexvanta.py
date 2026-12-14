"""Drex Vanta • Gate of the black stair. Blender 4.3 -- model.glb."""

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
    "Drex Vanta", bpy.data.armatures.new("The Black Signal")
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
rng = random.Random(90145)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.031, 2.057))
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
    shoulder = V((s * 0.279, 0, 1.669))
    elbow = V((s * 0.422, -0.034, 1.316))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.586, -0.43, 1.612)) if s < 0 else V((0.487, -0.347, 1.047))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    c = arms[s][1]
    joint(f"Train.{s}", c, c - 0.616 * Z, f"Arm.{s}")
grip = arms[-1][2] + 0.058 * F - 0.036 * Z
crescent = grip + 0.573 * Z
joint("Crescent", grip, crescent, "Hand.-1")
p = arms[1][2] - 0.037 * X - 0.124 * Z + 0.137 * F
for j in range(5):
    joint(f"Step.{j}", p, p - 0.101 * Z, "Hand.1" if j == 0 else f"Step.{j-1}")
    p -= 0.101 * Z
joint("Fuchsia", chest, chest + 0.319 * Z, "Root")
joint("Cyan", chest, chest + 0.218 * Z, "Root")
joint("Laughter", head - 0.079 * Z, head - 0.154 * Z, "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Step brocade",
    Path(__file__).resolve().parents[3] / "site/factions/black_signal/drex_vanta.png",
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
jetblack = finish("Lacquer", (0.012, 0.009, 0.022), 0.832, 0.163)
nickel = finish("Black nickel", (0.104, 0.071, 0.103), 0.817, 0.272)
pewter = finish("Stair metal", (0.379, 0.269, 0.346), 0.761, 0.274)
violet = finish("Violet silk", (0.113, 0.007, 0.096), 0.213, 0.314)
pink = finish("Last step", (0.774, 0.002, 0.237), 0.254, 0.193, 2.416)
cyan = finish("First step", (0.003, 0.369, 0.824), 0.349, 0.191, 3.417)
ice = finish("Notches", (0.013, 0.067, 0.937), 0.341, 0.186, 5.83)
prism = finish("Glass heart", (0.214, 0.001, 0.059), 0.218, 0.146, 0.994)
chasm = finish("No tongue", (0.002, 0.001, 0.003), rough=0.969)
for m in (pink, cyan, ice, prism):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (
        *[v * 0.167 for v in shader.inputs["Emission Color"].default_value[:3]],
        1,
    )
    shader.inputs["Metallic"].default_value = 0.016
    shader.inputs["Specular IOR Level"].default_value = 0.061


# The mirror-bright face rises in five bevels. The two notches are
# inset cobalt under a rim of nickel. The laugh hinges below the nose.
def veil(t, v, r=0):
    a = tau * v
    x, y, z = profile(
        [
            (0.071, 0.081, -0.174),
            (0.079, 0.091, -0.126),
            (0.099, 0.109, -0.047),
            (0.116, 0.137, 0.031),
            (0.119, 0.159, 0.112),
            (0.111, 0.143, 0.224),
            (0.089, 0.097, 0.334),
            (0.049, 0.056, 0.446),
            (0.001, 0.001, 0.564),
        ],
        t,
    )
    return head + V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - 0.028 * max(0, cos(a)) ** 16 + 0.139 * t**3,
            z,
        )
    )


grid(47, 28, lambda t, v: (veil(t, v), H, (t, v)), jetblack)
for i in range(9):
    v = i / 9
    tube(lambda t: veil(t, v, 0.001), 0.0027, H, nickel if i % 3 else pewter, 39, 5)
for t in [0.378, 0.437]:
    for j in [-1, 0, 1]:
        tube(
            lambda v: veil(t + 0.013 * j, 0.209 * (v - 0.5), 0.006),
            lambda u: (0.0078 if j == 0 else 0.0033) * sin(u * pi) ** 0.617,
            H,
            ice if j == 0 else nickel,
            22,
            5,
        )
for s in sides:
    # Kintsugi flecks up the enamel spire and around the temple.
    for j in range(3):
        tube(
            lambda t: veil(
                0.504 + 0.319 * t,
                s * (0.023 + 0.073 * j + 0.038 * t + 0.009 * cos(36 * t + j)),
                0.003,
            ),
            lambda t: 0.0014 * sin(t * pi),
            H,
            brass,
            29,
            4,
        )
    arc(
        [
            veil(0.287, 0.194 * s),
            veil(0.294, 0.111 * s, 0.016),
            veil(0.236, 0.083 * s, 0.026),
            veil(0.198, 0.037 * s, 0.019),
        ],
        0.009,
        H,
        nickel,
        16,
    )
    oval(
        veil(0.271, 0.066 * s, 0.009), 0.029 * X, 0.014 * Y, 0.009 * Z, chasm, H, 15, 7
    )
arc(
    [veil(0.341, 0, 0.013), veil(0.281, 0, 0.021), veil(0.216, 0, 0.046)],
    lambda t: 0.009 + 0.009 * t,
    H,
    nickel,
    11,
    5,
)
g = head + 0.139 * F - 0.088 * Z
oval(g, 0.061 * X, 0.051 * F, 0.083 * Z, chasm, H, 31, 12)
for s in sides:
    w = H if s > 0 else group("Laughter")

    def lip(t):
        return g + V(
            (
                0.057 * sin(t * pi - pi / 2),
                -0.043 * cos(t * pi - pi / 2),
                s * 0.071 * sin(t * pi) + 0.027 * (2 * t - 1) ** 2,
            )
        )

    tube(lip, 0.011, w, nickel, 26)
    tube(lambda t: lip(t) + 0.012 * F, 0.0027, w, pewter, 19, 5)
    for j in range(11):
        p = lip(0.161 + j * 0.067) - 0.011 * s * Z
        arc(
            [p, p - 0.021 * s * Z + 0.009 * F],
            lambda t: 0.0061 * (1 - t**2),
            w,
            edge if j % 3 else iron,
            5,
            6,
        )
oval(g - 0.087 * Z, 0.041 * X, 0.029 * Y, 0.028 * Z, nickel, group("Laughter"))
arc(
    [chest + 0.441 * Z, head - 0.061 * Z],
    lambda t: 0.127 - 0.046 * t,
    torso,
    jetblack,
    27,
    17,
)
for i in range(13):
    a = tau * i / 13
    arc(
        [
            chest + 0.438 * Z + 0.158 * (sin(a) * X + cos(a) * Y),
            chest + 0.575 * Z + 0.09 * (sin(a + 0.28) * X + cos(a + 0.28) * Y),
            veil(0.106, i / 13),
        ],
        0.009,
        torso,
        nickel,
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
        uv(559 + 19 * sin(tau * v), 548 - 102 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(551 + 17 * t, 831 + 29 * v)),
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


# The alternating black panels are open down one edge to reveal violet
# silk. Each metal hem traces five of his seemingly endless steps.
def gown(t, v, r=0):
    a = v * tau
    k = 0.239 + 0.239 * t + 0.019 * sin(13 * a - 4 * t) + 0.016 * cos(23 * a + t) + r
    return V(
        (
            k * sin(a),
            -0.014 + 0.066 * t - k * cos(a),
            1.197
            - 0.909 * t
            + 0.049 * t * sin(5 * a + 4 * t)
            + 0.019 * t * cos(13 * a),
        )
    )


def gw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.536) * ease(4 * abs(sin(v * tau))),
    )


grid(
    28,
    89,
    lambda t, v: (gown(t, v), gw(t, v), uv(478 + 8 * cos(v * tau), 882 + 287 * t)),
    panel,
)
for i in range(7):

    def hang(t, v):
        return i / 7 + 0.113 * v + 0.076 * (1 - t)

    def skirt(t, v):
        return (
            gown(t, hang(t, v), 0.034 + 0.011 * cos(v * 7))
            - 0.067 * (1 - v) ** 2 * t * Z
        )

    def pw(t, v):
        return gw(t, i / 7 + 0.067 + 0.061 * (1 - t))

    grid(
        28,
        19,
        lambda t, v: (skirt(t, v), pw(t, v), uv(531 + 74 * v, 761 + 293 * t)),
        panel,
    )
    tube(lambda t: skirt(t, 0), 0.0043, lambda t: pw(t, 0), pewter, 31, 5)
    for j in range(5):
        a = 0.941 - j * 0.011
        tube(
            lambda v: skirt(a - 0.011 * (v > 0.871), (j + v) / 5)
            + 0.011
            * (
                X * sin(tau * hang(a, (j + v) / 5))
                + F * cos(tau * hang(a, (j + v) / 5))
            ),
            0.0041,
            pw(a, 0),
            pewter,
            9,
            5,
        )
for j in range(3):
    tube(lambda v: jerkin(0.218 + 0.042 * j, v * tau, 0.027), 0.021, waist, nickel, 47)
for s in sides:
    for i in range(3):
        tube(
            lambda v: jerkin(
                0.287 + 0.443 * v + 0.027 * i, s * (0.01 + 1.486 * v), 0.029
            ),
            0.0041,
            torso,
            pewter if i % 2 else jetblack,
            36,
        )
for t in [0.251, 0.683]:
    p = jerkin(t, 0.021, 0.046)
    w = jw(t)
    ring(p, 0.056 * X, 0.048 * Z, 0.0067, w, edge)
    for s in sides:
        arc([p, p + 0.071 * s * Z, p + 0.036 * X, p - 0.067 * s * Z], 0.0061, w, pewter)
    bead(p, 0.013, w, pink)
# Two incomplete circuits turn independently, a slow return in cyan
# and an abrupt command in pink. Their bright tails reverse on impact.
for s in sides:
    w = group("Fuchsia" if s < 0 else "Cyan")
    m = pink if s < 0 else cyan

    def orbit(t):
        a = 3.8 * t + 1 + s * 1.61
        return chest + V(
            (0.679 * sin(a), -0.403 * cos(a), 0.026 + 0.743 * (t - 0.5) * s)
        )

    tube(orbit, lambda t: 0.0027 * sin(pi * t) ** 0.67, w, m, 69, 4)
    for j in range(7):
        bead(orbit(0.483 + 0.017 * j), 0.0041, w, m)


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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(231 + 16 * sin(tau * v), 1143 + 209 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(583 + 11 * sin(tau * v), 1399 - 81 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (583, 1364))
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
        [0.101, 0.113, 0.099, 0.089, 0.091, 0.069, 0.063, 0.052, 0.034],
        lambda u, v: uv(371 + 14 * sin(v * tau), 468 + 274 * u),
    )
    w = group(upper)
    oval(a, 0.117 * X, 0.124 * Y, 0.127 * Z, jetblack, w)
    # Laminar blade pauldrons meet the shoulder high on the outer arc.
    for j in range(3):

        def plate(t, v):
            x = 0.117 + 0.327 * t
            return a + V(
                (
                    s * (x - 0.19),
                    0.181 * (2 * v - 1),
                    0.149
                    - 0.063 * j
                    - 0.146 * (2 * v - 1) ** 2
                    + 0.052 * sin(pi * t)
                    - 0.046 * t
                    + 0.22 * t**5 * sin(pi * v),
                )
            )

        grid(
            29, 23, lambda t, v: (plate(t, v), w, uv(347 + 42 * v, 379 + 24 * t)), panel
        )
        for v in [0, 1]:
            tube(lambda t: plate(t, v), 0.0056, w, pewter, 25)
        tube(lambda v: plate(1, v), 0.0047, w, edge, 21)
        for i in range(6):
            bead(plate(0.071 + i * 0.144, 0), 0.007, w, brass)
    arc(
        [a + 0.096 * Z, a + 0.21 * s * X + 0.136 * Z, a + 0.287 * s * X + 0.389 * Z],
        lambda t: 0.107 * (1 - t**1.71),
        w,
        jetblack,
        14,
        7,
    )
    w = group(f"Train.{s}")

    def train(t, v):
        return k + V(
            (
                s * (0.113 * sin(pi * v) + 0.045 * sin(23 * v + t * 3)),
                0.117 * (v - 0.5) + 0.249 * t,
                -0.609 * t + 0.071 * t * sin(v * 11) + 0.018 * cos(29 * v),
            )
        )

    grid(26, 38, lambda t, v: (train(t, v), w, uv(323 + 18 * v, 601 + t * 237)), panel)
    for v in [0.01, 0.177, 0.896]:
        tube(lambda t: train(t, v), 0.0061, w, violet, 24)
    w = group(lower)
    tube(lambda t: k.lerp(h, t), lambda t: 0.076 - 0.034 * t, w, jetblack, 19, 11)
    d = (h - k).normalized()
    l = d.cross(X).normalized()
    b = d.cross(l)
    for i in range(6):
        t = 0.281 + 0.129 * i
        r = 0.081 - 0.038 * t
        ring(k.lerp(h, t), l * r, b * r, 0.0061, w, pewter, 23, 5)
    w = group(f"Hand.{s}")
    oval(h, 0.054 * X, 0.052 * F, 0.064 * Z, nickel, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.047 - 0.026 * j) * Z
            u = [
                p - 0.049 * X - 0.057 * F,
                p - 0.047 * X + 0.008 * F,
                p - 0.017 * X + 0.037 * F,
                p + 0.024 * X + 0.033 * F,
                p + 0.036 * X + 0.012 * F,
            ]
        else:
            p = h + (0.039 - 0.026 * j) * X
            u = [
                p,
                p + 0.046 * F - 0.049 * Z,
                p + 0.099 * F - 0.076 * Z,
                p + 0.138 * F - 0.117 * Z,
                p + 0.119 * F - 0.167 * Z,
            ]
        for q, r in zip(u, u[1:]):
            arc([q, r], lambda t: 0.017 - 0.008 * t, w, pewter, 5, 5)
            bead(q, 0.015, w, nickel)
        arc([u[-2], u[-1], u[-1] - 0.036 * Z], lambda t: 0.011 * (1 - t), w, edge, 7, 5)
    p = h + 0.036 * s * X
    arc(
        [p, p + 0.029 * s * X + 0.044 * F, p + 0.066 * F - 0.053 * Z],
        0.017,
        group(f"Thumb.{s}"),
        pewter,
    )
w = group("Crescent")
arc([grip - 1.277 * Z, grip + 0.291 * Z], 0.022, w, jetblack, 19, 9)
arc(
    [grip - 1.211 * Z + 0.022 * F, grip + 0.207 * Z + 0.022 * F], 0.0027, w, pink, 17, 4
)
for t in [-1.198, -1.017, -0.83, -0.379, 0.113, 0.197]:
    p = grip + t * Z
    ring(p, 0.032 * X, 0.032 * Y, 0.007, w, edge)
    oval(p, 0.039 * X, 0.039 * Y, 0.081 * Z, nickel, w, 7, 6)
arc([grip - 1.277 * Z, grip - 1.391 * Z], lambda t: 0.026 * (1 - t), w, pewter)
for s in sides:
    arc(
        [
            grip + 0.187 * Z,
            crescent - 0.241 * Z + s * 0.093 * X,
            crescent - 0.169 * Z + s * 0.079 * X,
        ],
        lambda t: 0.027 * (1 - t**2),
        w,
        pewter,
        12,
        6,
    )

    # Each wing comprises a deep pink bevel and a hot leading edge.
    def moon(t, v):
        a = t * 2.896
        r = 0.248 - 0.064 * (v - 0.5) * sin(pi * t) ** 0.67
        return crescent + V(
            (s * r * sin(a), -0.021 * sin(v * pi), -r * cos(a) + 0.053 * v * (1 - t))
        )

    grid(36, 12, lambda t, v: (moon(t, v), w, (t, v)), prism)
    for i in [0, 0.917]:
        tube(lambda t: moon(t, i), lambda t: 0.0066 * (1 - t**2), w, pink, 31, 6)
    for j in range(9):
        t = rand(0.033, 0.796)
        tube(lambda v: moon(t + 0.056 * v, v), 0.0016, w, pink, 8, 4)
# Ten sensation beads for every ten steps. Five swinging pairs
# prevent the return stroke from behaving like a rigid pendulum.
p = arms[1][2] - 0.037 * X - 0.124 * Z + 0.137 * F
for i in range(5):
    w = group(f"Step.{i}")
    arc([p, p - 0.101 * Z], 0.0034, w, pewter, 3)
    for j in [0, 1]:
        q = p - (0.026 + 0.051 * j) * Z
        bead(q, 0.017, w, cyan)
        ring(q, 0.018 * X, 0.018 * Y, 0.0023, w, pewter, 11, 4)
    p -= 0.101 * Z
oval(p - 0.03 * Z, 0.014 * X, 0.014 * Y, 0.049 * Z, edge, w, 6, 4)

mesh.finish("The hundredth stair")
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
        - 0.421 * inhale
        + 0.297 * vent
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
            0.13
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            X,
            -0.041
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
            f"Train.{s}",
            Q(
                X,
                0.133
                + 0.037 * breath
                + 0.117 * step * cos(p + 0.147 * s)
                + 0.198 * inhale
                + 0.173 * vent
                + 0.243 * hit
                + 0.31 * trace
                + 0.177 * kneel,
            ),
        )
    key(
        "Crescent",
        Q(
            Y,
            0.018 * breath
            + 0.044 * step
            - 0.088 * inhale
            + 0.063 * vent
            + 0.029 * hit
            + 0.093 * trace,
        ),
    )
    key(
        "Laughter",
        Q(
            X,
            0.119
            + 0.087 * sin(2 * p)
            + 0.039 * step
            + 0.18 * inhale
            - 0.097 * vent
            + 0.041 * hit
            + 0.227 * trace
            - 0.024 * bow,
        ),
    )
    key(
        "Fuchsia",
        Q(
            Z,
            0.173 * breath
            + 0.467 * step * cos(p)
            - 0.776 * inhale
            + 1.761 * vent
            + 0.446 * hit
            + 1.141 * trace
            - 0.156 * bow,
        ),
    )
    key(
        "Cyan",
        Q(
            Z,
            -0.183 * breath
            - 0.231 * step * cos(p)
            + 0.357 * inhale
            - 1.343 * vent
            - 0.121 * hit
            - 0.972 * trace
            + 0.113 * bow,
        ),
    )
    for j in range(5):
        key(
            f"Step.{j}",
            Q(
                X,
                0.063 * sin(p - 0.517 * j)
                + 0.171 * step * cos(p - 0.383 * j)
                + 0.137 * inhale
                - 0.203 * vent
                + 0.111 * hit
                + 0.149 * trace
                - 0.081 * bow,
            )
            @ Q(Y, 0.067 * cos(p + 0.521 * j) - 0.082 * inhale + 0.041 * vent),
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
                    - 0.231 * vent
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
                    - 0.24 * inhale
                    + 0.284 * vent
                    + 0.041 * hit
                    - 0.26 * trace
                    + 0.026 * bow,
                    -0.044 * breath
                    - 0.14 * step * cos(p)
                    - 0.221 * inhale
                    + 0.342 * vent
                    - 0.038 * hit
                    - 0.201 * trace
                    - 0.047 * bow,
                    0.074
                    + 0.044 * cos(p)
                    + 0.063 * step
                    + 0.287 * inhale
                    + 0.133 * vent
                    + 0.118 * hit
                    + 0.637 * trace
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
