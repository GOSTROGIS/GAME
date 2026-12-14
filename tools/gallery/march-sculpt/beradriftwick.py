"""Bera Driftwick • Quay marriage captain. Blender 4.3 -- model.glb."""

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
    "Bera Driftwick", bpy.data.armatures.new("Borrowed bride")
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
rng = random.Random(804721)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.129, 0, 1.05))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.179, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.247, 0, 1.647))
    elbow = V((s * 0.487, -0.049, 1.431))
    wrist = V((-0.606, -0.426, 1.693)) if s < 0 else V((0.461, -0.371, 1.238))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    for j in range(3):
        p = V(((0.124 + 0.081 * j) * s, -0.343 + 0.061 * j, 1.54 + 0.041 * j))
        joint(f"Key.{s}.{j}", p, p - 0.171 * Z, "Chest")
    q = head + 0.189 * F + 0.061 * s * X - 0.031 * Z
    joint(f"Whiskers.{s}", q, q + 0.134 * s * X, "Head")
tie = arms[-1][2] + 0.137 * F + 0.087 * X + 0.128 * Z
joint("Cord", tie, tie - 0.157 * Z, "Hand.-1")
book = arms[1][2] + 0.047 * F - 0.126 * X + 0.117 * Z
joint("Vows", book, book + 0.197 * Z, "Hand.1")
p = V((0, -2.164, 0.046))
for n in ["Bride", "Return"]:
    joint(n, p, p + 0.239 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/bera_driftwick.png"
)
panel = mesh.front = paint(
    "Quay navy", painting if painting.is_file() else Path("bera_driftwick.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.193, 0.074, 0.038), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.013, 0.007, 0.009), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.194, 0.161, 0.126), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
iron = finish("White steel", (0.512, 0.531, 0.581), 0.89, 0.231)
chalk = finish("Chalk", (0.692, 0.557, 0.443), 0.028, 0.686)
cedar = finish("Cedar cut", (0.351, 0.138, 0.033), 0.037, 0.648)
reed = finish("Split rush", (0.142, 0.078, 0.031), 0.017, 0.837)
scour = finish("Cedar stain", (0.436, 0.332, 0.203), rough=0.711)
blush = finish("Soft crease", (0.113, 0.034, 0.021), rough=0.914)
nail = finish("Shell", (0.349, 0.171, 0.113), rough=0.611)
sock = finish("Lost wool", (0.326, 0.013, 0.008), rough=0.911)
rib = finish("Spun wool", (0.493, 0.024, 0.009), rough=0.867)
blue = finish("Night teal", (0.008, 0.031, 0.046), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (0.991, 0.141, 0.016), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Navy wool", (0.013, 0.019, 0.047), rough=0.896)
wine = finish("Wine ribbon", (0.155, 0.023, 0.042), rough=0.638)
warm = finish("Vesper", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Matins", (0.151, 0.607, 1), 0.017, 0.501, 2.281)
whisker = finish("Ivory", (0.817, 0.746, 0.629), rough=0.713)
nose = finish("Wet slate", (0.013, 0.011, 0.014), rough=0.283)
fur = finish("Grey fur", (0.163, 0.144, 0.127), rough=0.794)
muzzle = finish("Sand", (0.413, 0.336, 0.256), rough=0.731)
char = finish("Seal spot", (0.036, 0.03, 0.026), rough=0.847)
glass = finish("Pool", (0.011, 0.008, 0.006), rough=0.134)
wine = finish("Oxblood", (0.111, 0.013, 0.012), rough=0.637)
sage = finish("Seafoam", (0.103, 0.157, 0.136), rough=0.951)
navy = finish("Quay coat", (0.011, 0.016, 0.029), rough=0.847)
braid = finish("Tide braid", (0.021, 0.059, 0.061), rough=0.917)
thread = finish("Marriage cord", (0.41, 0.009, 0.006), rough=0.52)
rose = finish("First oath", (0.909, 0.181, 0.047), 0.117, 0.316, 1.749)
flash = finish("Second oath", (0.989, 0.714, 0.211), 0.173, 0.27, 2.083)
gloom = finish("Black reef", (0.001, 0.001, 0.001), rough=0.974)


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


H = group("Head")
torso = group("Chest")
waist = group("Root")


# The head and nape share a dappled coat. Keep each marking seated in the fur.
def mottled(c, dx, dy, dz, w, number):
    oval(c, dx, dy, dz, fur, w, 31, 19)
    for j in range(number):
        a = rand(-1.231, 1.231)
        b = rand(0, tau)
        u = dx * cos(b) + dy * sin(b)
        p = c + cos(a) * u + sin(a) * dz
        x = (-dx * sin(b) + dy * cos(b)).normalized()
        y = (cos(a) * dz - sin(a) * u).normalized()
        r = rand(0.003, 0.015)
        oval(
            p,
            r * x,
            rand(0.636, 1.513) * r * y,
            0.0028 * x.cross(y),
            char if j % 4 else ash,
            w,
            8,
            5,
        )


mottled(head, 0.153 * X, 0.166 * Y, 0.163 * Z, H, 231)
mottled(head + 0.038 * Y - 0.146 * Z, 0.157 * X, 0.141 * Y, 0.219 * Z, torso, 161)
oval(head + 0.103 * F - 0.064 * Z, 0.126 * X, 0.137 * Y, 0.091 * Z, ash, H, 26, 19)
oval(head + 0.151 * F - 0.109 * Z, 0.071 * X, 0.081 * Y, 0.053 * Z, muzzle, H, 23, 13)
oval(head + 0.183 * F - 0.094 * Z, 0.044 * X, 0.059 * Y, 0.022 * Z, char, H, 18, 11)
for s in sides:
    d = 0.851 * F + 0.521 * s * X
    b = 0.851 * s * X - 0.521 * F
    c = head + 0.151 * d + 0.033 * Z
    oval(c, 0.061 * b, 0.017 * d, 0.038 * Z, char, H, 21, 14)
    oval(c + 0.013 * d, 0.037 * b, 0.012 * d, 0.026 * Z, fold, H, 21, 14)
    oval(c + 0.017 * d, 0.031 * b, 0.017 * d, 0.027 * Z, glass, H, 23, 17)
    bead(c + 0.032 * d + 0.01 * Z - 0.006 * b, 0.005, H, whisker)
    bead(c + 0.033 * d - 0.007 * Z + 0.007 * b, 0.0019, H, silver)
    for k in [1, -1]:
        tube(
            lambda t: c
            + 0.046 * (2 * t - 1) * b
            + (0.026 * k * sin(pi * t) + 0.006 * (1 - t)) * Z
            + 0.018 * d,
            lambda t: 0.006 * sin(pi * t) ** 0.419,
            H,
            nose,
            17,
            7,
        )
    arc(
        [
            c - 0.061 * b + 0.056 * Z,
            c + 0.037 * Z + 0.011 * d,
            c + 0.067 * b + 0.011 * Z,
        ],
        lambda t: 0.016 * sin(pi * t),
        H,
        fur,
        17,
        8,
    )
    for j in range(8):
        p = c + 0.039 * Z + 0.015 * d + rand(-0.029, 0.031) * b
        arc(
            [p, p + 0.026 * Z + 0.013 * d, p + rand(0.037, 0.059) * Z + 0.026 * d],
            lambda t: 0.0014 * (1 - t),
            H,
            ash,
            9,
            4,
        )
    cheek = head + 0.047 * s * X + 0.184 * F - 0.046 * Z
    oval(cheek, 0.071 * X, 0.069 * Y, 0.049 * Z, muzzle, H, 26, 17)
    fw = group(f"Whiskers.{s}")
    for j in range(36):
        a = rand(0.016, 1.191)
        f = rand(-0.727, 0.681)
        p = (
            cheek
            + 0.072 * s * sin(a) * cos(f) * X
            + 0.069 * cos(a) * cos(f) * F
            + 0.05 * sin(f) * Z
        )
        bead(p, 0.0028, H, char)
        end = (
            p
            + rand(0.136, 0.247) * s * X
            + rand(-0.011, 0.11) * F
            + rand(-0.177, 0.027) * Z
        )
        arc(
            [p, p.lerp(end, 0.35) + 0.036 * Z + 0.026 * F, end],
            lambda t: 0.00163 * (1 - 0.914 * t),
            lambda t: mix("Head", f"Whiskers.{s}", ease(t * 2)),
            whisker,
            17,
            4,
        )
    tube(
        lambda t: head
        + 0.242 * F
        + 0.059 * t * s * X
        - (0.079 + 0.016 * t - 0.011 * t * t) * Z,
        0.0024,
        H,
        nose,
        14,
        5,
    )
snout = head + 0.234 * F - 0.004 * Z
oval(snout, 0.041 * X, 0.027 * Y, 0.021 * Z, nose, H, 23, 14)
for s in sides:
    arc(
        [
            snout + s * 0.029 * X + 0.014 * Z + 0.014 * F,
            snout + s * 0.015 * X + 0.023 * F,
            snout + 0.031 * F - 0.021 * Z,
        ],
        lambda t: 0.0076 * sin(pi * t) ** 0.46,
        H,
        gloom,
        13,
        7,
    )
arc(
    [snout + 0.027 * F, snout + 0.012 * F - 0.034 * Z, snout - 0.07 * Z], 0.003, H, char
)


# Sea-green wool split at the shin.
def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.501, 0.419, 0.231),
            (0.471, 0.381, 0.463),
            (0.446, 0.359, 0.769),
            (0.402, 0.337, 1.067),
            (0.327, 0.247, 1.289),
            (0.341, 0.273, 1.473),
            (0.339, 0.229, 1.641),
            (0.181, 0.174, 1.773),
        ],
        t,
    )
    r = (0.023 * sin(17 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.557:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.339))
    return mix("Root", "Chest", ease((t - 0.552) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(391 + 33 * sin(tau * v), 1203 - 394 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    plum,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, linen, 46, 7)
for s in sides:
    tube(
        lambda t: gown(0.566 * t, s * (0.271 - 0.246 * t), 0.009),
        0.006,
        lambda t: gw(0.566 * t, 0),
        linen,
        37,
        5,
    )


def vest(t, v):
    a = (v - 0.5) * 0.893 * tau + pi
    u = 0.469 + 0.514 * t
    return gown(u, a, 0.031 + 0.011 * sin(21 * a + 6 * t)), gw(u, a)


grid(
    19,
    64,
    lambda t, v: (*vest(t, v), uv(369 + 29 * sin(tau * v), 597 - 172 * t)),
    panel,
)
for t in [0, 1]:
    tube(lambda v: vest(t, v)[0], 0.007, lambda v: vest(t, v)[1], navy, 67, 5)
for v in [0, 1]:
    tube(lambda t: vest(t, v)[0], 0.005, lambda t: vest(t, v)[1], gilt, 26, 6)
grid(
    14,
    19,
    lambda t, v: (
        gown(0.566 + 0.401 * t, (v - 0.5) * 0.739, 0.013),
        torso,
        uv(529 + 41 * v, 555 - 73 * t),
    ),
    panel,
)
for s in sides:

    def collar(t, v):
        a = t * 2.913 + 0.217
        return (
            gown(0.947, s * a, 0.036)
            + v * (0.093 - 0.067 * cos(a)) * Z
            + 0.024 * s * X * sin(a) * v
        )

    grid(21, 12, lambda t, v: (collar(t, v), torso, (t, v)), navy)
    tube(lambda t: collar(t, 1), 0.011, torso, linen, 21, 6)
    arc(
        [
            V((s * 0.061, -0.26, 1.635)),
            V((s * 0.141, -0.201, 1.7)),
            V((s * 0.174, -0.056, 1.746)),
        ],
        0.034,
        torso,
        sage,
    )

    def cravat(t, v):
        return V(
            (
                s * (0.071 * t + 0.019 * sin(7 * t)) + 0.081 * (v - 0.5),
                -0.267 - 0.061 * t + 0.009 * sin(18 * v + t),
                1.673 - 0.177 * t,
            )
        )

    grid(17, 14, lambda t, v: (cravat(t, v), torso, (t, v)), sage)
oval(V((0, -0.291, 1.661)), 0.061 * X, 0.046 * Y, 0.049 * Z, sage, torso)
# Six swinging keys have individual teeth and suspension loops.
for s in sides:
    for j in range(3):
        p = V(((0.124 + 0.081 * j) * s, -0.343 + 0.061 * j, 1.54 + 0.041 * j))
        w = group(f"Key.{s}.{j}")
        arc([p, p + 0.109 * Y - 0.031 * Z], 0.012, torso, brass)
        bead(p, 0.021, torso, gilt)
        arc([p, p - 0.039 * Z], 0.004, w, gilt)
        ring(p - 0.053 * Z, 0.023 * X, 0.019 * Z, 0.005, w, gilt, 14, 5)
        q = p - 0.166 * Z - 0.02 * F
        arc([p - 0.067 * Z, q], 0.008, w, brass)
        for k in range(2):
            arc(
                [q + 0.017 * k * Z, q + 0.017 * k * Z - (0.023 + 0.009 * k) * s * X],
                0.005,
                w,
                gilt,
            )
for j in range(7):

    def rope(t):
        a = tau * t
        b = 23 * a + tau * j / 7
        return gown(0.503 + 0.014 * sin(b), a, 0.053 + 0.009 * cos(b))

    tube(rope, 0.017, waist, braid if j % 3 else sage, 176, 5)
for s in sides:

    def knot(t, v):
        return gown(
            0.221 + 0.291 * t,
            0.511 + 0.29 * (v - 0.5) + s * 0.186 * (1 - t),
            0.076 + 0.012 * sin(14 * v + 3 * t),
        )

    grid(
        21,
        14,
        lambda t, v: (
            knot(t, v),
            gw(0.221 + 0.291 * t, 0.49),
            uv(634 + 29 * v, 897 - 107 * t),
        ),
        panel,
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

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        plum if upper.startswith("Arm.") else panel,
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
        [0.119, 0.113, 0.111, 0.108, 0.097, 0.091, 0.081, 0.071, 0.058],
        lambda u, v: uv(224 + 27 * sin(tau * v), 1327 + 67 * u),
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
                0.087 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(214 + 23 * sin(tau * v), 1461 - u * 61)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (212, 1373))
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
        [0.094, 0.097, 0.101, 0.087, 0.079, 0.069, 0.059, 0.046, 0.039],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (389, 372))

    def sleevefold(t, v):
        d = (sleeve(t, v) - path([a, k, h], t)).normalized()
        return sleeve(t, v) + d * (
            0.021 + 0.051 * (1 - t) + 0.008 * sin(39 * t) + 0.007 * cos(19 * v)
        )

    grid(
        26,
        34,
        lambda t, v: (
            sleevefold(t, v),
            sw(t),
            uv(359 + 28 * sin(v * tau), 411 + 71 * t),
        ),
        panel,
    )
    for j in [0.21, 0.257, 0.89, 0.956]:
        tube(
            lambda v: sleevefold(j, v), 0.011, sw(j), navy if j < 0.93 else linen, 31, 6
        )
    bead(sleevefold(0.874, 0.5), 0.016, sw(0.874), brass)
    w = group(f"Hand.{s}")
    if s < 0:
        q = h + 0.096 * F + 0.092 * Z
        mottled(q, 0.052 * X, 0.076 * Y, 0.054 * Z, w, 27)
        arc([h, h + 0.067 * F + 0.027 * Z, q], 0.054, w, fur)
        for i in range(4):
            p = q + V((0, 0.011 * i, 0.037 - 0.016 * i))
            end = tie - 0.014 * i * Z
            arc(
                [p, p + 0.036 * Z + 0.053 * X, end],
                lambda t: 0.019 - 0.007 * t,
                w,
                fur,
                11,
                7,
            )
            bead(end, 0.008, w, nose)
        arc([q - 0.04 * Z, tie - 0.051 * Z - 0.033 * X, tie - 0.021 * Z], 0.019, w, ash)
    else:
        p = h + 0.123 * F - 0.056 * X
        mottled(p, 0.064 * X, 0.039 * Y, 0.071 * Z, w, 21)
        arc([h, h + 0.087 * F, p], 0.041, w, fur)
        for j in range(4):
            q = p + 0.026 * (j - 1.5) * Z
            arc(
                [q, q - 0.071 * X + 0.013 * F, q - 0.144 * X + 0.039 * Z],
                lambda t: 0.023 - 0.013 * t,
                w,
                fur,
                15,
                6,
            )

# The ring swings below the red cord. Two glyphs on the clasp repeat beneath her feet.
w = group("Cord")
for s in sides:
    arc(
        [tie, tie + 0.014 * s * X - 0.056 * Z, tie - 0.153 * Z], 0.004, w, thread, 16, 6
    )
ring(tie - 0.184 * Z, 0.032 * X, 0.034 * Z, 0.008, w, gilt)
vows = group("Vows")


def box(p, a, b, c, m):
    for i in sides:
        for u, v, n in [(a, b, c), (b, c, a), (c, a, b)]:
            grid(
                3,
                3,
                lambda t, z: (
                    p + (2 * t - 1) * u + (2 * z - 1) * v + i * n,
                    vows,
                    (t, z),
                ),
                m,
            )


box(book, 0.127 * X, 0.037 * Y, 0.186 * Z, linen)
for j in sides:
    box(book + 0.041 * j * Y, 0.133 * X, 0.006 * Y, 0.193 * Z, wine)
    arc(
        [
            book + 0.051 * F + 0.124 * j * X - 0.181 * Z,
            book + 0.051 * F + 0.124 * j * X + 0.181 * Z,
        ],
        0.003,
        vows,
        brass,
    )
box(book - 0.127 * X, 0.009 * X, 0.043 * Y, 0.193 * Z, wine)
clasp = book + 0.051 * F + 0.064 * X + 0.019 * Z
box(clasp, 0.071 * X, 0.008 * Y, 0.029 * Z, brass)
for s in sides:
    ring(clasp + 0.023 * s * X + 0.011 * F, 0.027 * X, 0.021 * Z, 0.004, vows, gilt)
    w = group("Bride" if s < 0 else "Return")
    m = rose if s < 0 else flash
    p = V((0, -2.164, 0.046))
    ring(p, 0.472 * X, 0.472 * Y, 0.009, w, m, 39, 6)
    for j in sides:
        ring(p + 0.154 * j * X, 0.241 * X, 0.241 * Y, 0.013, w, m, 34, 6)
    for k in range(13):
        a = k * tau / 13

        def swirl(t):
            b = a + s * 2.6 * t
            return (
                p
                + 0.389 * cos(b) * X
                + 0.389 * sin(b) * Y
                + (0.613 + 0.17 * cos(a)) * t * Z
            )

        tube(swirl, lambda t: 0.011 * (1 - t), w, m, 17, 5)
        for j in range(4):
            bead(swirl(rand(0.019, 0.87)) + 0.054 * Z, rand(0.007, 0.017), w, m)

mesh.finish("Borrowed bride")
counts = dict(Idle=141, Move=57, Attack=107, Hit=33, Victory=128, Yield=99)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 107, b / 107, c / 107, d / 107)

    walk = float(name == "Move")
    trace = beat("Idle", 0.019, 0.217, 0.307, 0.599)
    press = beat("Idle", 0.363, 0.618, 0.704, 0.941)
    listen = cue(1, 14, 19, 32)
    rise = cue(13, 26, 31, 41)
    draw = cue(29, 39, 43, 52)
    cross = cue(39, 48, 52, 61)
    close = cue(51, 60, 65, 81)
    stagger = cue(64, 79, 84, 103)
    knock = beat("Hit", 0.013, 0.187, 0.236, 0.713)
    catch = beat("Hit", 0.221, 0.41, 0.539, 0.936)
    recognise = beat("Victory", 0.071, 0.29, 0.723, 0.957)
    lift = beat("Victory", 0.311, 0.517, 0.687, 0.876)
    grieve = beat("Yield", 0.047, 0.571)
    fall = beat("Yield", 0.233, 0.933)
    shift = V(
        (
            0.024 * cos(p)
            + 0.074 * walk * cos(p)
            - 0.074 * trace
            + 0.061 * press
            + 0.116 * listen
            + 0.037 * rise
            - 0.139 * draw
            - 0.034 * cross
            + 0.131 * close
            + 0.104 * knock
            - 0.075 * fall,
            0.016 * sin(p)
            + 0.036 * listen
            + 0.084 * rise
            - 0.235 * draw
            + 0.059 * cross
            - 0.197 * close
            + 0.053 * stagger
            + 0.116 * knock
            - 0.086 * fall,
            -0.023
            + 0.013 * cos(p)
            - 0.033 * walk
            - 0.019 * walk * cos(2 * p)
            - 0.052 * listen
            - 0.061 * draw
            - 0.026 * cross
            - 0.083 * close
            - 0.093 * knock
            - 0.031 * catch
            - 0.104 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.19 * cos(phase) * Y + 0.147 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.244 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.016 * sin(p)
                    + 0.107 * walk
                    + 0.111 * listen
                    + 0.097 * close
                    + 0.086 * knock
                    + 0.077 * grieve
                ),
            )
            @ Q(X, -0.027 - 0.149 * walk * cos(phase) - 0.063 * draw - 0.023 * grieve),
        )
    key(
        "Hem",
        Q(
            X,
            -0.039
            - 0.233 * walk
            - 0.061 * listen
            - 0.127 * close
            - 0.114 * knock
            - 0.206 * fall,
        ),
    )
    turn = Q(
        Z,
        0.053 * sin(p)
        + 0.174 * walk * cos(p)
        - 0.213 * trace
        + 0.229 * press
        - 0.161 * listen
        - 0.373 * rise
        + 0.413 * draw
        + 0.183 * cross
        - 0.374 * close
        + 0.219 * stagger
        - 0.283 * knock
        + 0.153 * recognise
        - 0.211 * lift
        - 0.259 * fall,
    ) @ Q(
        X,
        0.023 * cos(p)
        + 0.116 * walk
        + 0.086 * trace
        + 0.113 * listen
        - 0.118 * rise
        + 0.231 * draw
        - 0.138 * cross
        + 0.186 * close
        - 0.193 * knock
        + 0.169 * catch
        - 0.097 * recognise
        + 0.151 * lift
        + 0.267 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.259
            + 0.14 * sin(p)
            + 0.196 * walk
            - 0.429 * trace
            + 0.709 * press
            + 0.191 * listen
            + 0.411 * rise
            - 0.132 * draw
            + 0.517 * cross
            + 0.449 * close
            - 0.171 * stagger
            + 0.266 * knock
            + 0.393 * recognise
            - 0.573 * lift
            + 0.21 * fall,
        )
        @ Q(
            X,
            -0.029
            + 0.053 * cos(p)
            + 0.217 * trace
            + 0.27 * press
            + 0.171 * listen
            - 0.161 * rise
            + 0.123 * draw
            + 0.039 * cross
            - 0.097 * close
            + 0.214 * stagger
            + 0.217 * catch
            - 0.147 * recognise
            + 0.131 * lift
            + 0.203 * fall,
        )
        @ Q(
            Y,
            0.115
            + 0.049 * sin(p)
            - 0.191 * trace
            + 0.157 * press
            - 0.061 * listen
            + 0.071 * rise
            - 0.237 * draw
            + 0.117 * cross
            + 0.139 * close
            - 0.167 * knock
            - 0.176 * recognise
            + 0.083 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Whiskers.{s}",
            Q(
                Y,
                s
                * (
                    0.061 * sin(4 * p + s)
                    + 0.093 * walk
                    - 0.113 * trace
                    + 0.164 * draw
                    + 0.103 * cross
                    - 0.164 * knock
                    + 0.093 * lift
                ),
            ),
        )
        for j in range(3):
            key(
                f"Key.{s}.{j}",
                Q(
                    Y,
                    0.06 * sin(2 * p + s + j)
                    + 0.134 * walk * cos(2 * p + j)
                    + 0.179 * rise
                    - 0.131 * draw
                    + 0.157 * close
                    - 0.163 * knock
                    + 0.124 * fall,
                )
                @ Q(
                    X,
                    0.207
                    + 0.076 * sin(3 * p + j)
                    + 0.093 * walk
                    + 0.097 * close
                    + 0.221 * knock
                    - 0.069 * fall,
                ),
            )
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.029 * cos(p)
                    - 0.041 * walk
                    + 0.214 * trace
                    + 0.131 * press
                    + 0.294 * listen
                    - 0.11 * rise
                    + 0.406 * draw
                    - 0.091 * cross
                    - 0.127 * close
                    + 0.211 * stagger
                    + 0.117 * knock
                    + 0.209 * recognise
                    + 0.093 * lift
                    - 0.107 * fall,
                    0.093 * walk * cos(p)
                    - 0.117 * trace
                    + 0.014 * press
                    - 0.149 * listen
                    + 0.164 * rise
                    - 0.336 * draw
                    + 0.153 * cross
                    + 0.17 * close
                    - 0.112 * stagger
                    + 0.093 * knock
                    - 0.09 * recognise
                    - 0.124 * lift
                    + 0.051 * fall,
                    0.034 * sin(p)
                    - 0.357 * walk
                    + 0.067 * trace
                    - 0.229 * press
                    - 0.216 * listen
                    + 0.284 * rise
                    - 0.201 * draw
                    + 0.197 * cross
                    - 0.34 * close
                    - 0.127 * stagger
                    - 0.214 * knock
                    + 0.124 * catch
                    + 0.137 * recognise
                    - 0.311 * lift
                    - 0.471 * grieve
                    - 0.083 * fall,
                )
            )
            rot = Q(
                Y,
                0.107 * sin(p)
                + 0.216 * trace
                - 0.241 * press
                + 0.187 * listen
                - 0.214 * rise
                + 0.251 * draw
                - 0.169 * cross
                + 0.203 * close
                + 0.379 * knock
                - 0.131 * recognise
                + 0.216 * lift
                - 0.336 * fall,
            ) @ Q(
                X,
                0.043 * cos(p)
                + 0.167 * walk
                + 0.107 * trace
                + 0.226 * listen
                - 0.181 * rise
                + 0.461 * draw
                - 0.137 * cross
                + 0.316 * close
                + 0.091 * knock
                - 0.293 * lift
                + 0.527 * fall,
            )
        else:
            goal = h + V(
                (
                    0.019 * sin(p)
                    + 0.086 * walk
                    + 0.013 * trace
                    - 0.146 * press
                    + 0.077 * listen
                    - 0.141 * rise
                    + 0.149 * draw
                    + 0.083 * cross
                    - 0.406 * close
                    + 0.064 * stagger
                    + 0.114 * knock
                    - 0.149 * recognise
                    + 0.13 * lift
                    + 0.209 * fall,
                    -0.138 * walk * cos(p)
                    - 0.037 * trace
                    - 0.141 * press
                    - 0.117 * listen
                    - 0.136 * rise
                    + 0.128 * draw
                    - 0.116 * cross
                    - 0.461 * close
                    + 0.053 * stagger
                    - 0.156 * knock
                    - 0.112 * recognise
                    - 0.094 * lift
                    + 0.081 * fall,
                    0.014 * cos(p)
                    + 0.037 * walk
                    + 0.077 * trace
                    + 0.19 * press
                    + 0.126 * listen
                    + 0.047 * rise
                    + 0.237 * draw
                    + 0.546 * cross
                    + 0.229 * close
                    + 0.087 * stagger
                    + 0.124 * knock
                    + 0.166 * catch
                    + 0.347 * recognise
                    + 0.044 * lift
                    - 0.166 * grieve,
                )
            )
            rot = Q(
                Y,
                0.161
                + 0.067 * cos(p)
                + 0.191 * walk
                - 0.174 * listen
                + 0.117 * rise
                + 0.294 * draw
                - 0.401 * cross
                - 0.193 * close
                - 0.067 * stagger
                + 0.297 * knock
                - 0.191 * lift
                - 0.113 * fall,
            ) @ Q(
                X,
                -0.093
                + 0.036 * sin(p)
                + 0.069 * walk
                + 0.164 * listen
                - 0.118 * rise
                + 0.203 * draw
                - 0.061 * cross
                + 0.611 * close
                + 0.127 * stagger
                + 0.29 * knock
                - 0.136 * recognise
                + 0.119 * grieve,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.831 * s * X + 0.177 * Y - 0.561 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        if s < 0:
            key(
                "Cord",
                rot.inverted()
                @ Q(
                    X,
                    0.099 * sin(2 * p)
                    + 0.219 * walk
                    + 0.174 * trace
                    - 0.18 * listen
                    + 0.283 * rise
                    - 0.827 * draw
                    + 0.387 * cross
                    - 0.103 * close
                    + 0.207 * knock
                    - 0.149 * lift
                    - 0.132 * fall,
                )
                @ Q(Y, -0.071 * cos(2 * p) - 0.21 * draw + 0.283 * close),
            )
    key("Vows")
    for n, f in [("Bride", 41), ("Return", 61)]:
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 9, f, f + 4, f + 16),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
