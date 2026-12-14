"""Eastward Witness • Salt Waste. Blender 4.3 -- model.glb."""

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
    "Eastward Witness", bpy.data.armatures.new("Single Aspect")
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
rng = random.Random(736821)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.034, 1.959))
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
    shoulder = V((s * 0.234, 0, 1.656))
    elbow = V((s * 0.323, -0.041, 1.285))
    wrist = V((s * 0.338, -0.178, 0.968))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    for j in range(4):
        p = wrist - 0.081 * Z + 0.024 * (j - 1.5) * Y
        joint(f"Finger.{s}.{j}", p, p - 0.093 * Z, f"Hand.{s}")
pivot = head + 0.289 * X + 0.162 * F
joint("Mirror", pivot, pivot + 0.286 * Z, "Head")
joint("Witness", pivot, pivot + 0.229 * Z, "Root")
pleats = []
for j in range(20):
    a = tau * j / 20
    p = V((0.209 * sin(a), -0.164 * cos(a), 1.24))
    pleats.append((a, p))
    joint(f"Fold.{j}", p, p - 0.401 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Salt rind",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/salt-waste/eastward-witness-v4.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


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


steel = finish("Mirror silver", (0.246, 0.338, 0.449), 0.772, 0.319)
edge = finish("Silver rim", (0.506, 0.621, 0.73), 0.78, 0.243)
ash = finish("Ash salt", (0.46, 0.431, 0.40), 0.124, 0.572)
grey = finish("Desert braid", (0.204, 0.184, 0.174), 0.184, 0.529)
snow = finish("Sodium scale", (0.751, 0.719, 0.679), 0.168, 0.541)
gold = finish("Oxidized gold", (0.339, 0.203, 0.087), 0.833, 0.398)
brass = finish("Weathered link", (0.198, 0.127, 0.071), 0.638, 0.476)
black = finish("Silence", (0.009, 0.008, 0.009), 0.247, 0.304)
sun = finish("Mirage", (0.327, 0.698, 1), 0.107, 0.349, 1.317)
sun.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.136,
    0.331,
    0.417,
    1,
)
torso = group("Chest")
waist = group("Root")
H = group("Head")


def uv(x, y):
    return (x / 513, 1 - y / 770)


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


# Deep cowl. The overlapping returns taper into a hood with an
# eccentric mouth. A separate brass seat keeps the mask recessed.
def hood(t, v):
    a = tau * v
    x, z, y = profile(
        [
            (0.001, 0.001, 0.229),
            (0.143, 0.192, 0.21),
            (0.189, 0.261, 0.123),
            (0.205, 0.287, 0.012),
            (0.19, 0.283, -0.119),
            (0.186, 0.273, -0.171),
            (0.154, 0.237, -0.181),
            (0.146, 0.227, -0.143),
            (0.001, 0.001, -0.127),
        ],
        t,
    )
    d = (0.004 * sin(41 * a + 17 * t) + 0.004 * cos(7 * a - 27 * t)) * min(1, t * 6)
    return head + V(((x + d) * sin(a), y + 0.016 * cos(a), (z + d) * cos(a)))


grid(
    42,
    89,
    lambda t, v: (hood(t, v), H, uv(234 + 18 * sin(4 * tau * v), 373 + 97 * t)),
    panel,
    True,
)
for i in range(5):
    t = 0.499 + 0.053 * i
    tube(
        lambda v: hood(t + 0.012 * cos(tau * 3 * v + 0.491 * i), v),
        0.014 if i < 4 else 0.01,
        H,
        [grey, ash, snow, grey, gold][i],
        76,
        7,
    )
for i in range(55):
    bead(hood(0.677, i / 55) + 0.009 * F, 0.007, H, ash)
mask = head + 0.136 * F
oval(mask, 0.151 * X, 0.098 * Y, 0.229 * Z, steel, H, 52, 34)
ring(mask + 0.045 * F, 0.153 * X, 0.231 * Z, 0.009, H, black, 57)
ring(mask + 0.049 * F, 0.149 * X, 0.226 * Z, 0.004, H, gold, 57)


def surface(x, z):
    return (
        mask
        + x * X
        + z * Z
        + 0.098 * sqrt(max(0, 1 - (x / 0.151) ** 2 - (z / 0.229) ** 2)) * F
    )


# Clustered testimony. Each socket, ear and eyelid conforms to
# the sphere's tangent rather than sitting on a flat plane.
def patch(x, z):
    p = surface(x, z)
    out = V((x / 0.151**2, (p.y - mask.y) / 0.098**2, z / 0.229**2)).normalized()
    u = Z.cross(out).normalized()
    up = out.cross(u)
    return p, u, up, out


for x, z in [(0.046, 0.069), (0.094, 0.071)]:
    p, u, v, out = patch(x, z)
    oval(p + 0.004 * out, 0.019 * u, 0.011 * out, 0.016 * v, black, H, 19, 9)
    ring(p + 0.006 * out, 0.018 * u, 0.017 * v, 0.0036, H, gold, 21, 6)
    ring(p + 0.013 * out, 0.01 * u, 0.01 * v, 0.002, H, edge, 19, 5)
    bead(p + 0.015 * out - 0.003 * u + 0.003 * v, 0.003, H, snow)
    arc(
        [p - 0.022 * u + 0.011 * v, p + 0.023 * v, p + 0.02 * u + 0.016 * v],
        0.003,
        H,
        steel,
    )
for x, z in [(0.114, 0.001), (0.072, -0.117)]:
    p, u, v, out = patch(x, z)
    oval(p, 0.016 * u, 0.009 * out, 0.029 * v, black, H, 17, 9)
    tube(
        lambda t: p
        + (0.017 * cos(t * tau) + 0.007 * sin(t * tau)) * u
        + 0.027 * sin(t * tau) * v
        + 0.007 * out,
        0.0051,
        H,
        edge,
        25,
        7,
    )
    arc(
        [
            p - 0.013 * u + 0.018 * v + 0.011 * out,
            p + 0.006 * u + 0.012 * v + 0.013 * out,
            p + 0.004 * u - 0.008 * v + 0.013 * out,
            p - 0.008 * u - 0.013 * v + 0.011 * out,
        ],
        0.004,
        H,
        steel,
    )
p, u, v, out = patch(0.073, 0.011)
tube(
    lambda t: p + (0.032 - 0.056 * t) * v + 0.024 * t * out,
    lambda t: 0.004 + 0.009 * t,
    H,
    edge,
    13,
    9,
)
for s in sides:
    q = p + s * 0.009 * u - 0.019 * v + 0.021 * out
    oval(q, 0.01 * u, 0.011 * out, 0.01 * v, steel, H)
    oval(q - 0.004 * v + 0.009 * out, 0.005 * u, 0.003 * out, 0.003 * v, black, H)
p, u, v, out = patch(0.069, -0.062)
oval(p + 0.005 * out, 0.024 * u, 0.01 * out, 0.015 * v, black, H)
for s in sides:
    tube(
        lambda t: p
        + 0.052 * (t - 0.5) * u
        + 0.011 * out
        + s * v * (0.006 * sin(t * pi) + 0.003 * cos(t * tau * 2)),
        lambda t: 0.005 + 0.002 * sin(pi * t),
        H,
        gold,
        21,
        7,
    )
# Mirror floats on a three-link tether through the mask's east rim.
for j in range(6):
    p = pivot - (j * 0.016 + 0.013) * X
    ring(p, 0.012 * X, 0.009 * (Z if j % 2 else Y), 0.003, H, gold, 13, 5)
for p in [pivot, pivot - 0.102 * X]:
    oval(p, 0.014 * X, 0.016 * Y, 0.029 * Z, brass, H)
for j in range(7):

    def stripe(t):
        return hood(0.097 + 0.047 * j + 0.012 * cos(3 * t * tau), t)

    tube(stripe, 0.012, H, grey if j % 2 else ash, 63)
    if j % 3 == 1:
        tube(lambda t: stripe(t) + 0.011 * Y, 0.003, H, gold, 61, 5)
cap = head + 0.236 * Y
oval(cap, 0.058 * X, 0.018 * Y, 0.071 * Z, grey, H)
ring(cap + 0.011 * Y, 0.047 * X, 0.061 * Z, 0.006, H, gold)
for i in range(7):
    a = tau * i / 7
    bead(cap + 0.043 * sin(a) * X + 0.053 * cos(a) * Z + 0.016 * Y, 0.007, H, ash)
oval(cap + 0.017 * Y, 0.026 * X, 0.013 * Y, 0.037 * Z, steel, H)


# Curved strips of accreted salt, gathered at the root and tapering
# to individual points. Bark samples come from the matching robe.
def frond(c, d, x, out, w, seed, brightness):
    def face(t, v):
        u = 2 * v - 1
        width = (0.427 + 0.658 * sin(t * pi * 0.953)) * (1 - t**5) + 0.006
        h = (
            0.012 * (1 - u * u)
            + 0.005 * cos(t * 23 + seed * 1.36 + u * 5)
            + 0.004 * cos(t * 67 + u * 3)
        )
        pos = (
            c
            + d * t
            + x * (u * width + 0.161 * sin(t * pi * 1.77 + seed))
            + out * (0.031 * sin(t * pi) + h + 0.009 * t)
        )
        return pos, w, uv(223 + 11 * u + 7 * cos(seed), 384 + t * 141)

    grid(17, 6, face, panel, x.cross(d).dot(out) < 0)
    for s in [-1, 1]:
        tube(
            lambda t: face(t, 0.51 + s * 0.414)[0],
            lambda t: 0.0037 * (1 - t**5),
            w,
            brightness,
            16,
            4,
        )


def jacket(t, a):
    x, y, z = profile(
        [
            (0.193, 0.17, 1.061),
            (0.214, 0.171, 1.178),
            (0.182, 0.141, 1.31),
            (0.224, 0.173, 1.497),
            (0.257, 0.163, 1.602),
            (0.246, 0.149, 1.658),
            (0.107, 0.103, 1.732),
        ],
        t,
    )
    d = 0.008 * cos(22 * a - 7 * t) + 0.003 * sin(43 * t)
    return V(((x + d) * sin(a), -(y + d) * cos(a), z))


def wr(t):
    return mix("Root", "Chest", ease((t - 0.138) / 0.278))


grid(
    27,
    81,
    lambda t, v: (jacket(t, tau * v), wr(t), uv(229 + 14 * cos(tau * v), 302 - 71 * t)),
    panel,
)
for s in sides:
    for i in range(5):

        def ribbon(t):
            return jacket(t, s * (-1.214 + i * 0.191 + t * 2.473))

        tube(ribbon, 0.022, wr, ash if i % 2 else grey, 41, 8)
        tube(lambda t: ribbon(t) + 0.021 * F, 0.002, wr, gold, 43, 5)
    for j in range(4):

        def strand(t):
            return V(
                (
                    s * (0.231 - 0.057 * j) * t,
                    -0.227 + 0.094 * t * t,
                    1.421 + 0.056 * j + 0.218 * t**1.7,
                )
            )

        tube(strand, 0.0042, torso, gold, 31, 5)
        for k in range(14):
            t = (k + 0.3) / 14
            bead(strand(t), 0.0061, torso, brass)
    p = V((0.188 * s, -0.17, 1.579))
    for i in [0, 1]:
        ring(
            p + i * 0.003 * F,
            (0.039 - 0.011 * i) * X,
            (0.041 - 0.011 * i) * Z,
            0.006,
            torso,
            gold,
        )
    oval(p, 0.019 * X, 0.011 * Y, 0.019 * Z, steel, torso)
# Segmented cowl, including the folds crossing behind the neck.
for j in range(8):

    def shawl(v):
        a = v * tau
        r = 0.212 - 0.006 * j + 0.011 * cos(3 * a) + 0.009 * sin(j * 1.428 + a * 4)
        return V(
            (
                r * sin(a),
                -(r + 0.016) * cos(a),
                1.631 + 0.025 * j - 0.052 * cos(a) - 0.044 * cos(2 * a),
            )
        )

    tube(shawl, 0.024, torso, [ash, snow, grey][j % 3], 79, 8)
    tube(
        lambda t: shawl(t) + 0.024 * V((sin(t * tau), -cos(t * tau), 0)),
        0.0027,
        torso,
        grey,
        87,
        5,
    )
for j in range(21):
    a = pi * 0.351 + 1.298 * pi * j / 20
    u = sin(a) * X - cos(a) * Y
    v = cos(a) * X + sin(a) * Y
    p = 0.174 * u + 1.736 * Z
    for i in range(3):
        d = (0.117 + 0.069 * abs(sin(a))) * u - (
            0.683 - 0.234 * i - 0.186 * abs(sin(a)) + 0.026 * sin(37 * a)
        ) * Z
        frond(p + 0.009 * i * u, d, 0.052 * v, u, torso, j + i, ash if j % 3 else grey)
# The belt is a rope of staggered links.
for j in range(6):
    ring(
        V((0, 0, 1.244 - j * 0.014)),
        0.226 * X,
        0.191 * Y,
        0.011,
        waist,
        gold if j % 2 else brass,
        39,
    )
for j in range(41):
    a = tau * j / 41
    out = V((sin(a), -cos(a), 0))
    u = V((cos(a), sin(a), 0))
    c = V((0.234 * sin(a), -0.198 * cos(a), 1.209))
    ring(c, 0.029 * u + 0.009 * Z, 0.014 * Z, 0.004, waist, gold, 13, 5)
for j, (a, p) in enumerate(pleats):
    u = V((sin(a), -cos(a), 0))
    v = V((cos(a), sin(a), 0))
    w = group(f"Fold.{j}")
    for i in range(3):
        length = 0.941 - 0.163 * i + 0.041 * sin(8.98 * j + 2 * i)
        d = V((0.254 * sin(a), -0.137 * cos(a) + 0.084, -length))
        frond(
            p - 0.018 * u + i * 0.013 * u,
            d + 0.017 * i * u,
            0.119 * v,
            u,
            w,
            i + 3 * j,
            grey if i < 2 else ash,
        )
    if j % 2 == 0:
        tube(
            lambda t: p
            + 0.023 * u
            + t * 0.223 * u
            - (0.041 + 0.49 * t) * Z
            + 0.046 * v * sin(pi * t),
            0.0034,
            w,
            gold,
            16,
            5,
        )

for s, (a, k, h) in legs.items():
    for part, u, v, r in [("Thigh", a, k, 0.087), ("Shin", k, h, 0.073)]:
        w = group(f"{part}.{s}")
        tube(lambda t: u.lerp(v, t), lambda t: r * (1 - 0.211 * t), w, grey, 12, 11)
        oval(u, r * X, r * Y, r * Z, grey, w)
        for j in range(12):
            t = j / 12
            ring(
                u.lerp(v, t),
                r * (1 - 0.183 * t) * X,
                r * (1 - 0.183 * t) * Y - 0.013 * Z,
                0.009,
                w,
                ash,
                14,
                5,
            )
    w = group(f"Foot.{s}")
    oval(h, 0.077 * X, 0.091 * Y, 0.105 * Z, grey, w)
    foot = h + 0.076 * F - 0.05 * Z
    oval(foot, 0.082 * X, 0.163 * Y, 0.061 * Z, ash, w, 26, 10)
    oval(foot - 0.032 * Z, 0.083 * X, 0.166 * Y, 0.0287 * Z, grey, w, 29, 10)
    ring(foot - 0.024 * Z, 0.081 * X, 0.161 * Y, 0.008, w, brass)
    for j in range(7):
        t = j / 7
        ring(
            h + 0.216 * t * F - 0.037 * Z,
            0.078 * X,
            0.065 * (1 - 0.43 * t) * Z,
            0.007,
            w,
            grey,
            13,
        )
for s, (a, k, h) in arms.items():
    up = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    oval(a, 0.119 * X, 0.117 * Y, 0.106 * Z, ash, up, 18, 9)
    for j in range(11):
        angle = tau * j / 11
        u = V((sin(angle), -cos(angle), 0))
        v = V((cos(angle), sin(angle), 0))
        for i in [0, 1]:
            frond(
                a + 0.046 * u + 0.088 * Z,
                0.112 * u + 0.071 * s * X - (0.291 - 0.099 * i + 0.041 * j % 0.055) * Z,
                0.052 * v,
                u,
                up,
                j + i,
                ash,
            )
    for w, u, v, r in [(up, a, k, 0.091), (low, k, h, 0.072)]:
        tube(lambda t: u.lerp(v, t), lambda t: r * (1 - 0.325 * t), w, ash, 16, 14)
        oval(u, r * X, r * Y, r * Z, ash, w)
        axis = (v - u).normalized()
        across = Y.cross(axis).normalized()
        side = axis.cross(across)
        for i in range(12):
            t = i / 12
            width = r * (1 - 0.322 * t)
            ring(
                u.lerp(v, t),
                width * across,
                width * side - 0.013 * axis,
                0.008,
                w,
                grey if i % 3 else ash,
                13,
                5,
            )
    for j in range(8):
        b = tau * j / 8
        u = V((sin(b), -cos(b), 0))
        v = V((cos(b), sin(b), 0))
        frond(
            k + 0.042 * u + 0.028 * Z,
            0.081 * u
            + 0.074 * s * X
            + 0.104 * Y
            - (0.172 + 0.22 * max(0, sin(b) * s)) * Z,
            0.048 * v,
            u,
            low,
            j,
            ash,
        )

    w = group(f"Hand.{s}")
    oval(h - 0.037 * Z, 0.042 * X, 0.058 * Y, 0.074 * Z, ash, w)
    for j in range(4):
        p = h - 0.081 * Z + 0.024 * (j - 1.5) * Y
        knuckle = p + 0.026 * s * X
        arc([h + 0.033 * s * X, knuckle, p], 0.008, w, grey, 9, 5)
        f = group(f"Finger.{s}.{j}")
        end = p - 0.094 * Z - 0.031 * s * X + 0.012 * (j - 1.5) ** 2 * Z
        arc(
            [p + 0.016 * Z, p - 0.041 * Z, end],
            lambda t: 0.016 - 0.007 * t,
            f,
            ash,
            12,
            7,
        )
        bead(end, 0.01, f, grey)
        ring(p - 0.039 * Z, 0.012 * X, 0.012 * Y, 0.0021, f, gold, 11, 4)
    arc(
        [
            h - 0.013 * Z + 0.029 * F,
            h + 0.074 * F - 0.046 * Z,
            h + 0.084 * F - 0.1 * Z - 0.009 * s * X,
        ],
        0.016,
        w,
        ash,
    )

# A single lens beside the mask unfolds toward the observer. A
# second iris peels away carrying a phantom image of the witness.
w = group("Mirror")


def lens(t, v):
    a = tau * v
    return pivot + 0.061 * t * t * X + 0.159 * t * sin(a) * Y + 0.306 * t * cos(a) * Z


grid(24, 54, lambda t, v: (lens(t, v), w, uv(236, 103)), steel)
oval(pivot + 0.031 * X, 0.032 * X, 0.157 * Y, 0.303 * Z, steel, w, 36, 19)
for i in [0, 1]:
    tube(lambda v: lens(1 - 0.047 * i, v), 0.005, w, gold if i == 0 else edge, 51)
for j in range(39):
    bead(lens(1, j / 39), 0.006, w, brass)
w = group("Witness")
p = pivot + 0.069 * X
ring(p, 0.101 * Y, 0.147 * Z, 0.009, w, gold, 42)
ring(p, 0.084 * Y, 0.134 * Z, 0.003, w, sun, 41)
oval(p, 0.038 * X, 0.041 * Y, 0.061 * Z, black, w)
ring(p + 0.034 * X, 0.019 * Y, 0.023 * Z, 0.006, w, sun, 19)
for j in range(11):
    a = j * tau / 11
    u = sin(a) * Y + cos(a) * Z
    p0 = p + 0.102 * sin(a) * Y + 0.146 * cos(a) * Z
    tube(lambda t: p0 + u * t * 0.039, lambda t: 0.009 * (1 - 0.996 * t), w, edge, 5, 6)
mesh.finish("Single Aspect")
counts = dict(Idle=116, Move=48, Attack=100, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    aside = cue(2, 19, 27, 44)
    turn = cue(14, 35, 67, 93)
    cast = cue(33, 54, 54, 78)
    settle = cue(57, 71, 75, 98)
    hit = beat("Hit", 0, 0.227, 0.312, 0.715)
    recoil = beat("Hit", 0.216, 0.526, 0.591, 0.912)
    salute = beat("Victory", 0.058, 0.402, 0.708, 0.943)
    admire = beat("Victory", 0.342, 0.529, 0.589, 0.803)
    kneel = beat("Yield", 0.131, 0.841)
    bow = beat("Yield", 0.244, 0.949)
    scan = beat("Idle", 0.191, 0.39, 0.523, 0.804)
    breath = sin(p)
    offset = V(
        (
            0.016 * breath
            + 0.041 * step * sin(p)
            - 0.073 * aside
            + 0.081 * cast
            + 0.069 * hit,
            0.083 * aside - 0.121 * cast + 0.127 * hit - 0.047 * salute + 0.071 * kneel,
            -0.031
            + 0.012 * breath
            - 0.031 * step * cos(2 * p)
            - 0.047 * aside
            - 0.043 * cast
            - 0.061 * hit
            + 0.018 * salute
            - 0.214 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        sway = step * max(0, sin(phase))
        to = h + step * 0.147 * cos(phase) * F + 0.116 * sway**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.289 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem")
    lean = Q(
        Z,
        -0.061
        + 0.049 * breath
        + 0.154 * step * cos(p)
        + 0.261 * aside
        - 0.143 * cast
        + 0.223 * hit
        - 0.153 * recoil
        + 0.167 * admire,
    ) @ Q(
        X,
        0.017 * breath
        + 0.066 * step
        - 0.134 * aside
        + 0.116 * cast
        - 0.193 * hit
        + 0.136 * recoil
        - 0.081 * salute
        + 0.282 * kneel,
    )
    key("Chest", lean)
    sight = (
        Q(
            Z,
            -0.035
            - 0.156 * breath
            + 0.441 * scan
            + 0.419 * aside
            - 0.151 * turn
            + 0.204 * settle
            - 0.206 * hit
            + 0.123 * salute
            + 0.461 * admire,
        )
        @ Q(
            X,
            0.043 * cos(p)
            + 0.105 * step
            - 0.121 * turn
            + 0.076 * cast
            + 0.244 * recoil
            - 0.182 * salute
            + 0.339 * bow,
        )
        @ Q(Y, -0.031 + 0.131 * scan + 0.086 * cast + 0.169 * hit)
    )
    key("Head", sight)
    spin = Q(
        Z,
        -0.193
        + 0.123 * breath
        - 0.183 * scan
        - 1.193 * turn
        - 0.419 * hit
        - 0.926 * salute,
    )
    key("Mirror", spin)
    start = chest + lean @ (head - chest + sight @ (pivot - head))
    end = V((0.42, -2.221, 1.174)) + 0.069 * Y
    ghost = start.lerp(end - offset, cast) + 0.171 * Z * sin(pi * cast)
    key(
        "Witness",
        (lean @ sight @ spin).slerp(Q(Z, -pi / 2), cast) @ Q(X, tau * cast),
        ghost - pivot,
    )
    for s, (a, k, h) in arms.items():
        start = chest + lean @ (a - chest)
        raise_hand = turn if s > 0 else aside
        flourish = salute if s > 0 else admire
        move = V(
            (
                s
                * (
                    0.031
                    + 0.009 * breath
                    + 0.113 * raise_hand
                    + 0.069 * hit
                    + 0.207 * flourish
                    - 0.071 * cast
                ),
                -0.026
                + 0.129 * s * step * cos(p)
                - 0.206 * raise_hand
                - 0.29 * cast
                - 0.109 * flourish
                + 0.094 * hit
                - 0.112 * bow,
                0.097
                + 0.025 * breath
                + 0.051 * s * step * cos(p)
                + 0.326 * raise_hand
                + 0.183 * cast
                + 0.113 * hit
                + 0.154 * recoil
                + 0.571 * flourish
                + 0.104 * bow,
            )
        )
        rot = Q(
            X,
            -0.079
            + 0.038 * cos(p)
            - 0.877 * raise_hand
            - 0.497 * cast
            - 0.611 * flourish
            - 0.146 * hit,
        ) @ Q(Y, -s * (0.086 + 0.146 * raise_hand + 0.481 * flourish - 0.231 * recoil))
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.83 + Y * 0.514 - Z * 0.153
        )
        key(f"Arm.{s}", lean.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - h)
        for j in range(4):
            key(
                f"Finger.{s}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.121
                        + 0.076 * sin(p + j)
                        + 0.417 * aside
                        - 0.171 * cast
                        + 0.37 * recoil
                        - 0.103 * flourish
                        + 0.133 * bow
                    ),
                ),
            )
    for i, (a, p0) in enumerate(pleats):
        phase = p + pi * (sin(a) < 0)
        key(
            f"Fold.{i}",
            Q(
                X,
                0.041 * sin(2 * p + a)
                - step * (0.119 + 0.172 * cos(phase))
                - 0.109 * aside
                - 0.087 * cast
                - 0.208 * hit
                + 0.043 * salute
                + 0.096 * kneel,
            )
            @ Q(
                Y,
                -sin(a)
                * (
                    0.051
                    + 0.039 * breath
                    + 0.061 * turn
                    + 0.113 * cast
                    + 0.101 * hit
                    + 0.106 * salute
                    + 0.213 * kneel
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
