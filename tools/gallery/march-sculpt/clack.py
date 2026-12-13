"""Dorra Clack. Restore the Afterward stage with Alma's template alongside it.

The stage supplies six arm stations and a 468-point portrait. Replace the
fused scan, close the rear dress and carry the ground on the enamel tips.
"""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, fit_face
from portrait import material, finish, portrait
from stride import plant

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Dorra Clack"]
assert len(rig.data.bones) == 33
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(52849)
tau = 2 * pi
front = paint("Keeper of the count", folder / "march-concepts/dorra_clack.webp")
back = paint("Patched coverlet", folder / "march-back-paintings/dorra_clack-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.79
wine = material("Madder", (0.082, 0.021, 0.022))
linen = material("Oat", (0.187, 0.117, 0.069))
shadow = material("Torn fibres", (0.039, 0.018, 0.013))
hemp = material("Darning thread", (0.216, 0.136, 0.063))
teeth = material("Worn tooth", (0.446, 0.327, 0.214))
gum = material("Quick", (0.119, 0.047, 0.032))
sinew = material("Tendon", (0.183, 0.094, 0.062))
vein = material("Old veins", (0.098, 0.048, 0.041))
stones = [
    material("River stone " + str(i), col)
    for i, col in enumerate(
        [(0.132, 0.083, 0.046), (0.051, 0.052, 0.042), (0.255, 0.134, 0.051)]
    )
]
hair = [
    material("Grey curl " + str(i), col)
    for i, col in enumerate(
        [
            (0.022, 0.011, 0.008),
            (0.038, 0.026, 0.021),
            (0.064, 0.043, 0.033),
            (0.105, 0.077, 0.055),
            (0.164, 0.126, 0.089),
        ]
    )
]


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def smooth(line, t):
    n = len(line) - 1
    i = max(0, min(n - 1, int(t)))
    a, b, c, d = [line[min(n, max(j, 0))] for j in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


# The pairs travel front, middle and rear. Keep the alternate tripod
# independent by separating both shoulders that crossed in the scan.
root = V((-0.017, 0.017, 0.571))
head = V((0.306, -0.377, 0.678))
limbs = {}
for i, (a, k, p) in enumerate(
    [
        ((-0.241, 0.024, 0.66), (-0.451, -0.06, 0.354), (-0.491, -0.149, 0.123)),
        ((-0.181, 0.221, 0.632), (-0.354, 0.287, 0.333), (-0.282, 0.315, 0.123)),
        ((0.014, -0.242, 0.691), (-0.134, -0.407, 0.338), (-0.045, -0.517, 0.123)),
        ((0.104, 0.203, 0.653), (0.257, 0.359, 0.334), (0.151, 0.39, 0.123)),
        ((0.255, -0.188, 0.658), (0.463, -0.249, 0.354), (0.403, -0.408, 0.123)),
        ((0.262, 0.03, 0.662), (0.519, 0.083, 0.366), (0.551, -0.046, 0.123)),
    ]
):
    a, k, h = map(V, (a, k, p))
    limbs[str(i)] = (a, k, h, h - Y * 0.129 - Z * 0.094)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.104


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Spine", root, head, "Root")
joint("Head", head - Z * 0.072, head + Z * 0.085, "Spine")
for i, (a, k, h, tip) in limbs.items():
    joint("Knuckled limb " + i, a, k, "Root")
    joint("Wrist " + i, k, h, "Knuckled limb " + i)
    joint("Counting hand " + i, h, tip, "Wrist " + i)
    joint("Fingers " + i, h - Y * 0.063 - Z * 0.041, tip, "Counting hand " + i)
    point = V((-0.288 + 0.114 * int(i), 0.351 - 0.078 * (int(i) - 2.5) ** 2, 0.748))
    joint("Patch " + i, point, point - 0.272 * Z, "Spine")
cord = V((-0.121, -0.394, 0.75))
joint("Tally", cord, cord - Z * 0.261, "Spine")
bpy.ops.object.mode_set(mode="OBJECT")

verts = []
weights = []
uvs = []
faces = []
indices = []
materials = []


def group(n):
    return ((n, 1),)


def mix(n, m, t):
    return ((n, 1 - t), (m, t))


def grid(rows, cols, sample, mat, reverse=False):
    base = len(verts)
    if mat not in materials:
        materials.append(mat)
    index = materials.index(mat)
    for i in range(rows + 1):
        for j in range(cols + 1):
            p, w, uv = sample(i / rows, j / cols)
            verts.append(p)
            weights.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


def oval(p, x, y, z, mat, w, n=14, m=9, patch=(0.453, 0.357)):
    def at(u, v):
        a = tau * v
        point = p + sin(u * pi) * (x * cos(a) + y * sin(a)) - z * cos(u * pi)
        return (
            point,
            w,
            (patch[0] + 0.023 * cos(a), patch[1] + 0.019 * sin(a) + 0.043 * (u - 0.5)),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def tube(curve, radius, w, mat, n=10, k=6, texture=None):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (curve(u + 0.0001) - curve(u - 0.0001)).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def at(u, v):
        a, b = frames[round(u * n)]
        r = radius(u) if callable(radius) else radius
        weight = w(u) if callable(w) else w
        coords = texture(u, v) if texture else (u, v)
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, coords

    grid(n, k, at, mat)


# Shape the folded torso along the spine with uneven quilt ridges. The back
# panels overlap the lining below, leaving room for all six upper arms.
spine = group("Spine")
sections = [
    (-0.43, 0.114, 0.616, 0, 0),
    (-0.386, 0.093, 0.638, 0.175, 0.156),
    (-0.309, 0.048, 0.659, 0.246, 0.233),
    (-0.197, 0.012, 0.681, 0.308, 0.281),
    (-0.083, -0.012, 0.706, 0.355, 0.329),
    (0.052, -0.034, 0.709, 0.381, 0.353),
    (0.19, -0.05, 0.693, 0.371, 0.348),
    (0.302, -0.058, 0.675, 0.303, 0.284),
    (0.365, -0.046, 0.641, 0.207, 0.212),
    (0.424, -0.026, 0.601, 0, 0),
]


def torso(t, a):
    y, x, z, w, h = [smooth(line, t) for line in zip(*sections)]
    ripple = (
        0.011 * sin(13 * a + t * 1.62)
        + 0.005 * cos(23 * a - t * 2)
        + 0.007 * sin(3 * t + 5 * a)
    )
    ripple *= ease(min(t, 9 - t) * 2)
    point = V((x + (w + ripple) * cos(a), y, z + (h + ripple) * sin(a)))
    return point


for upper in (False, True):

    def fabric(u, v):
        angle = pi * v + (0 if upper else pi)
        p = torso(9 * u, angle)
        if upper:
            uv = (0.467 + 0.537 * p.x, 0.874 - 0.23 * u - 0.121 * abs(cos(angle)))
        else:
            uv = (0.488 - 0.47 * p.x, 0.52 + 0.186 * (p.z - 0.46))
        return p, spine, uv

    grid(76, 54, fabric, front if upper else back, True)


# Thick ragged skirts run round both flanks. The central patches carry
# independent secondary motion. Keep the elevated neck opening free.
def skirt(a, t, layer):
    width = 0.298 + 0.091 * sin(t * 2.02) + 0.041 * layer
    puff = (
        0.015 * sin(13 * a + 2 * t)
        + 0.012 * cos(25 * a - 3 * t)
        + 0.006 * sin(41 * a + 5 * t)
    )
    depth = 0.303 + 0.107 * sin(1.95 * t) + 0.041 * layer
    z = 0.889 - 0.411 * t + 0.054 * layer + 0.064 * cos(a)
    if layer:
        z -= 0.032
    else:
        z -= 0.093 * t
    z += t * t * (0.04 * cos(9 * a) + 0.027 * sin(21 * a) + 0.019 * sin(67 * a))
    return V((-0.033 + (width + puff) * sin(a), 0.027 + (depth + puff) * cos(a), z))


for j in range(12):
    center = (j - 5.5) * 0.407
    panel = "Patch " + str(min(5, max(0, (j - 1) // 2)))
    for layer in (0, 1):

        def rag(u, v):
            a = center + (v - 0.5) * (0.476 + 0.033 * sin(7 * u + j))
            p = skirt(a, u, layer)
            # The top of the coat tucks under the main folds.
            p.x *= 0.812 + 0.188 * ease(u * 3)
            p.y *= 0.741 + 0.259 * ease(u * 3)
            p.z -= 0.049 * (1 - ease(u * 2.9))
            p.z += 0.028 * sin(j * 3.31) * u
            if abs(a) < 1.39:
                uv = (0.514 - 0.60 * p.x, 0.262 + 0.687 * (p.z - 0.31))
            else:
                uv = (0.421 + 0.055 * cos(3 * a) + 0.047 * v, 0.773 - 0.252 * u)
            return p, mix("Spine", panel, ease((u - 0.23) / 0.68)), uv

        textile = back if abs(center) < 1.39 else front
        grid(27, 16, rag, textile)
        for side in (0.03, 0.97):
            tube(
                lambda u: rag(u, side)[0],
                0.0027,
                lambda u: rag(u, side)[1],
                linen if j % 3 == 0 else shadow,
                20,
                5,
            )
        for k in range(7):
            v = rng.uniform(0.015, 0.985)
            pos, w, _ = rag(1, v)
            creep = V(
                (
                    rng.uniform(-0.025, 0.024),
                    rng.uniform(-0.012, 0.034),
                    -rng.uniform(0.011, 0.053),
                )
            )
            tube(
                lambda u: pos + u * creep + X * 0.008 * sin(u * 6),
                lambda u: 0.0027 * (1 - 0.78 * u),
                w,
                linen if k % 3 else wine,
                6,
                3,
            )

# Crossed strips of the painted checked quilt, bound with hand stitches.
for j in range(5):
    start = 1.8 + j * 1.02

    def fold(u, v):
        a = pi * (0.065 + 0.87 * v)
        t = start + 0.54 * sin(pi * v + j) + 1.36 * (u - 0.5)
        p = torso(t, a) + V((cos(a), 0, sin(a))) * (
            0.026
            + 0.008 * sin(5 * pi * u + 3 * v)
            + 0.004 * j
            - 0.021 * ease((u - 0.74) * 4)
        )
        return (
            p,
            spine,
            (0.473 + 0.589 * p.x, 0.903 - 0.064 * j + 0.076 * u - 0.076 * abs(cos(a))),
        )

    grid(14, 59, fold, front, True)
    for k in range(28):
        a = (k + 0.134) / 28
        tube(
            lambda t: fold(0.937 + 0.041 * sin(pi * t), a + 0.019 * t)[0] + Z * 0.002,
            0.00195,
            spine,
            hemp,
            4,
            4,
        )


# Darned checks overlap the seam on the crown and turn down into the rear
# skirt. The original painting carries a contrasting lighter square here.
def repair(u, v):
    angle = (v - 0.5) * 1.33 + 0.122 * cos(3 * u)
    r = (
        0.273
        + 0.218 * ease(u * 1.91)
        + 0.014 * sin(15 * angle - u * 7)
        + 0.006 * sin(38 * angle + u * 11)
    )
    z = 0.98 - 0.331 * u + 0.031 * sin(6 * angle) * u + 0.016 * sin(17 * angle) * u * u
    p = V((-0.034 + 0.89 * r * sin(angle), 0.001 + r * cos(angle), z))
    return p, spine, (0.526 - 0.579 * p.x, 0.409 + 0.516 * (z - 0.291))


grid(31, 45, repair, back)
for v in (0.011, 0.213, 0.617, 0.894, 0.982):
    tube(lambda t: repair(t, v)[0], 0.0032, spine, shadow, 31, 5)
    for j in range(13):
        tube(
            lambda t: repair((j + 0.77 * t) / 13, v - 0.013 + 0.029 * t)[0] + 0.002 * Y,
            0.002,
            spine,
            hemp,
            5,
            4,
        )
for j in range(15):
    tube(
        lambda t: repair(0.986 - 0.021 * t, (j + 0.71 * t) / 15)[0] + 0.002 * Y,
        0.002,
        spine,
        hemp,
        5,
        4,
    )


# A gathering strap travels over the left side and carries one worn bead
# per missing neighbour.
def sash(u, v):
    a = (v - 0.5) * 0.081
    p = V(
        (
            -0.121 + a - 0.067 * sin(3.4 * u),
            -0.407 + 0.684 * u,
            0.707 + 0.365 * max(0, sin(pi * u)) ** 0.81,
        )
    )
    p += Z * (0.008 * cos(8 * pi * v) + 0.008 * cos(12 * u))
    return p, spine, (0.459 + 0.075 * v, 0.805 - 0.349 * u)


grid(45, 14, sash, front)
for side in (-1, 1):
    tube(lambda u: sash(u, 0.5 + side * 0.476)[0], 0.005, spine, linen, 33)

    # Turn the selvedge in against the quilt instead of a paper-thin strap.
    def selvedge(u, v):
        p, w, tex = sash(u, 0.5 + side * 0.476)
        tuck = V((0.12, 0.11, 0.649))
        return (
            p.lerp(tuck, 0.41 * v) + X * (side * 0.009 * sin(2 * pi * v)),
            w,
            (tex[0] + 0.033 * v, tex[1]),
        )

    grid(45, 10, selvedge, front, side < 0)

tally = group("Tally")
# Crocheted tie at the crossing and a weathered hood rolled back over the arms.
for band in range(3):

    def shawl(u, v):
        a = v * tau
        p = V((0.093, -0.259, 0.606)) + V(
            (0.185 * cos(a), 0.153 * sin(a), -0.046 * cos(a + 0.2) + 0.036 * sin(a))
        )
        fold = (
            0.011 * sin(13 * a + u * 7)
            + 0.018 * sin(5 * a - u * 4)
            + 0.01 * cos(15 * u)
        )
        p += V((cos(a), sin(a), 0.3)) * (fold + 0.017 * band - 0.019 * u) + Z * (
            0.11 * u - 0.032 * band
        )
        return (
            p,
            spine,
            (0.46 + 0.091 * cos(a) + 0.049 * band, 0.729 - 0.126 * u + 0.04 * sin(a)),
        )

    grid(22, 80, shawl, front)
    tube(lambda u: shawl(0.03, u)[0], 0.004, spine, linen if band == 0 else shadow, 76)
oval(cord - 0.031 * Y, 0.029 * X, 0.031 * Y, 0.023 * Z, hemp, tally)


def necklace(u):
    return (
        cord
        - X * 0.023 * sin(4 * u)
        - Y * (0.038 + 0.042 * sin(pi * u))
        - Z * 0.297 * u
    )


tube(necklace, 0.0044, tally, hemp, 27)
for j in range(11):
    p = necklace(0.044 + 0.087 * j)
    oval(p, X * 0.012, Y * 0.012, Z * 0.014, stones[j % 3], tally)
# The elbows bend to the outside. Follow each bend with continuous
# tendons, a painted sleeve, a rolled cuff, a palm and five separate digits.
for i, (a, k, h, tip) in limbs.items():
    side = -1 if int(i) < 3 else 1
    upper = "Knuckled limb " + i
    lower = "Wrist " + i
    palm = "Counting hand " + i
    finger = "Fingers " + i
    s = group(palm)
    rear = i in ("1", "3")
    shoulder = V((side * 0.022, 0.014, 0.023))
    centers = [
        a + Z * 0.051,
        a,
        a.lerp(k, 0.41) + shoulder,
        k.lerp(a, 0.21),
        k,
        k.lerp(h, 0.21),
        k.lerp(h, 0.61),
        h,
        h - Y * 0.039 - Z * 0.022,
    ]
    sizes = [0.039, 0.077, 0.062, 0.045, 0.048, 0.041, 0.034, 0.037, 0.029]

    def bind(t):
        if t < 3.15:
            return mix("Root", upper, ease(t / 1.35))
        if t < 6.11:
            return mix(upper, lower, ease((t - 3.38) / 1.24))
        return mix(lower, palm, ease((t - 6.2) / 1.16))

    def arm(t, angle, extra=0):
        p = smooth(centers, t)
        d = (smooth(centers, t + 0.0001) - smooth(centers, t - 0.0001)).normalized()
        b = d.cross(X).normalized()
        n = b.cross(d)
        r = (smooth(sizes, t) + extra) * (
            1 + 0.037 * sin(6 * angle + 1.9 * t) + 0.024 * sin(9 * angle)
        )
        p += r * (n * cos(angle) + b * sin(angle) * 0.948)
        if rear:
            coords = (
                0.396 + 0.026 * cos(angle) + 0.014 * sin(0.95 * t),
                0.498 - 0.038 * t,
            )
        else:
            coords = (
                0.463 - 0.006 * t + 0.018 * cos(angle) + 0.013 * sin(1.23 * t),
                0.485 - 0.035 * t,
            )
        return p, bind(t), coords

    grid(51, 21, lambda u, v: arm(u * 8, tau * v), back if rear else front)
    for j in range(7):
        angle = tau * j / 7
        tube(
            lambda u: arm(4.07 + u * 3.14, angle + 0.19 * sin(5 * u), 0.0006)[0],
            lambda u: 0.0006 + 0.0019 * sin(u * pi),
            lambda u: bind(4.07 + u * 3.14),
            vein if j % 4 == 1 else sinew,
            17,
            4,
        )
    for j in range(2):

        def sleeve(u, v):
            angle = v * tau
            t = (-0.018 + u * (3.55 - j * 0.78)) + 0.138 * cos(5 * angle + j) * u * u
            padding = (
                0.029
                + 0.013 * j
                + 0.011 * sin(15 * u + angle)
                + 0.009 * cos(7 * angle + 2 * u)
                + 0.009 * u
            )
            p, w, _ = arm(t, angle, padding)
            coords = (0.509 - 0.038 * u + 0.014 * cos(angle), 0.672 - 0.158 * u)
            if j:
                coords = (0.427 + 0.036 * cos(angle), 0.807 - 0.246 * u)
            if rear:
                coords = (0.628 + 0.046 * sin(angle), 0.734 - 0.226 * u)
            return p, w, coords

        grid(29, 24, sleeve, back if rear else front)
        for stitch in range(17):
            tube(
                lambda t: sleeve(0.913 + 0.021 * sin(pi * t), (stitch + 0.63 * t) / 17)[
                    0
                ],
                0.00195,
                lambda t: sleeve(0.913 + 0.021 * sin(pi * t), (stitch + 0.63 * t) / 17)[
                    1
                ],
                hemp,
                4,
                4,
            )
        tube(
            lambda u: sleeve(0.984, u)[0],
            0.0048,
            lambda u: sleeve(0.984, u)[1],
            wine if j == 0 else linen,
            33,
            5,
        )
        for f in range(9):
            v = rng.uniform(0.02, 0.96)
            p, w, _ = sleeve(1, v)
            tube(
                lambda u: p + X * 0.009 * sin(4 * u) - Z * 0.033 * u,
                lambda u: 0.0027 * (1 - 0.91 * u),
                w,
                hemp,
                7,
                4,
            )
    # The thumb curves toward the palm. Four enamel crowns land together
    # and the finger tendons fan back into the bony wrist.
    axis = Q(Z, side * (0.294 if i in ("0", "5") else 0.12)) @ (-Y)
    across = Z.cross(axis)
    palmpos = h + axis * 0.041 - Z * 0.04
    oval(palmpos, across * 0.051, axis * 0.067, Z * 0.03, front, s, 20, 15)
    for j in range(4):
        # Land all crowns on the plane, in an arc from index to little
        # finger. The weight shifts to the middle fingers of the lead pair.
        rank = j if side > 0 else 3 - j
        span = 1.0 if i in ("2", "4") else (0.46 if rear else 0.72)
        reach = span * (-0.002, 0.018, 0.004, -0.021)[rank]
        arch = span * (0.001, 0.009, 0.004, -0.006)[rank]
        spread = j - 1.5
        base = h + axis * 0.023 + across * (0.011 * spread) - Z * 0.011
        joint1 = (
            palmpos
            + axis * (0.03 + reach * 0.32)
            + across * (0.023 * spread)
            + Z * (0.008 + arch)
        )
        joint2 = (
            palmpos
            + axis * (0.065 - 0.005 * abs(spread) + reach * 0.64)
            + across * (0.026 * spread)
            - Z * (0.01 - arch * 0.8)
        )
        end = (
            V((h.x, h.y, 0.034))
            + axis * (0.134 - 0.009 * abs(spread) + reach)
            + across * ((0.028 + 0.005 * span) * spread)
        )
        curve = [base, joint1, joint2, end]

        def digit(u):
            return smooth(curve, 3 * u)

        def texture(u, v):
            return (0.462 + 0.014 * cos(v * tau), 0.285 - 0.084 * u)

        tube(
            digit,
            lambda u: 0.006 + 0.006 * ease(4 * u) + 0.003 * sin(pi * 3 * u) ** 2,
            lambda u: mix(palm, finger, ease((u - 0.24) / 0.34)),
            front,
            20,
            10,
            texture,
        )
        for point in (joint1, joint2, end):
            oval(
                point,
                across * 0.014,
                axis * 0.016,
                Z * 0.014,
                front,
                group(finger) if point != joint1 else s,
            )
        top = end + axis * 0.005

        def enamel(u, v):
            z, r = [
                (0.001, 0.006),
                (0.002, 0.01),
                (0.011, 0.011),
                (0.024, 0.012),
                (0.031, 0.009),
                (0.034, 0.005),
                (0.035, 0.001),
            ][round(u * 6)]
            return (
                V((top.x, top.y, z - 0.001))
                + r * (across * cos(tau * v) - axis * 0.94 * sin(tau * v)),
                group(finger),
                (u, v),
            )

        grid(6, 12, enamel, teeth)
        tube(
            lambda u: end
            - Z * 0.006
            + axis * 0.009 * sin(pi * u)
            + across * 0.011 * cos(pi * u),
            0.0022,
            group(finger),
            gum,
            13,
            5,
        )
        tube(
            lambda u: base.lerp(joint1, u) + Z * (0.003 + 0.014 * u),
            0.0019,
            s,
            sinew,
            8,
            4,
        )
    thumb = [
        h + axis * 0.009 - Z * 0.018,
        palmpos - side * across * 0.052,
        palmpos - side * across * 0.071 - Z * 0.019,
        palmpos - side * across * 0.055 + axis * 0.046 - Z * 0.041,
    ]
    tube(
        lambda u: smooth(thumb, u * 3),
        lambda u: 0.018 - 0.007 * u,
        s,
        front,
        21,
        10,
        texture,
    )
    oval(thumb[-1] - Z * 0.007, across * 0.009, axis * 0.008, Z * 0.012, teeth, s)

# Offset sampling points compensate for the portrait's high chin. Keep
# the original upward gaze and the fine asymmetry in her cheeks.
skull = group("Head")
tube(
    lambda u: V((0.122, -0.221, 0.573)).lerp(head - Z * 0.055, u),
    lambda u: 0.104 - 0.038 * u,
    spine,
    front,
    22,
    21,
    lambda u, v: (0.709 + 0.019 * cos(tau * v), 0.475 + 0.062 * u),
)
brush = portrait(rig)
brush.bone = "Head"
local, right, forward, up, lm, skin = fit_face(
    folder,
    "dorra_clack",
    rig,
    brush,
    front,
    head,
    0.31,
    0.146,
    1.38,
    False,
    0.51,
    0.004,
    folder / "afterward-studio/dorra_clack/face-points.json",
)


def cap(u, v):
    a = v * tau
    b = (2.54 - 1.486 * cos(a)) * u
    point = local(
        0.114 * sin(a) * sin(b), -0.023 + 0.104 * cos(a) * sin(b), 0.14 * cos(b)
    )
    return point, skull, (0.713 + 0.042 * sin(a), 0.73 - 0.076 * u)


grid(24, 46, cap, front, True)
for side in (-1, 1):
    oval(
        local(0.097 * side, -0.001, -0.011),
        right * 0.019,
        forward * 0.026,
        Z * 0.042,
        skin,
        skull,
    )
    oval(
        local(0.087 * side, 0.008, -0.036),
        right * 0.016,
        forward * 0.014,
        Z * 0.018,
        skin,
        skull,
    )
# Follow the measured temple line in soft diagonal locks.
for side in (-1, 1):
    for n in range(19):
        u = n / 19
        start = local(-0.032 + 0.028 * u, 0.061 + 0.009 * u, 0.109 - 0.02 * u)
        ridge = local(0.052 * side, 0.083 + 0.013 * u, 0.105 - 0.037 * u)
        end = local(0.101 * side, 0.041 + 0.032 * u, 0.021 - 0.062 * u)
        phase = rng.uniform(0, tau)

        def sweep(t):
            return (
                smooth((start, ridge, end), 2 * t)
                + Z * 0.005 * sin(15 * t + phase)
                + forward * 0.004 * cos(9 * t + phase)
            )

        tube(
            sweep,
            lambda t: (0.004 + 0.002 * (n % 2)) * (1 - 0.91 * t),
            skull,
            rng.choice(hair),
            21,
            5,
        )
for j in range(134):
    side = -1 if j % 2 else 1
    a = rng.uniform(0.26, 2.99) * side
    r = rng.uniform(0.096, 0.122)
    h = rng.uniform(0.115, 0.151)
    phase = rng.uniform(0, tau)
    extent = min(2.87, 1.04 + 2.41 * abs(a))

    def curl(t):
        angle = a + side * (0.53 * t + 0.099 * sin(13 * t + phase))
        arc = t * extent
        wave = 0.009 * sin(22 * t + phase)
        return local(
            (r + wave) * sin(angle) * sin(arc),
            -0.019 + (r + wave) * cos(angle) * sin(arc),
            h * cos(arc) + 0.009 * sin(17 * t + phase),
        )

    thickness = rng.uniform(0.0032, 0.009)
    tube(curl, lambda u: thickness * (1 - 0.85 * u), skull, rng.choice(hair), 20, 5)
# Bound braid at the nape and loose tendrils escaping around each ear.
oval(
    local(0, -0.116, 0.084),
    right * 0.073,
    forward * 0.068,
    Z * 0.061,
    back,
    skull,
    22,
    14,
    (0.31, 0.851),
)
for j in range(24):
    a = j * tau / 24
    tube(
        lambda u: local(
            0.071 * sin(a + u * 5) * sin(pi * u),
            -0.103 - 0.077 * cos(a + 5 * u) * sin(pi * u),
            0.148 - 0.113 * u,
        ),
        0.005,
        skull,
        rng.choice(hair),
        14,
        5,
    )
for side in (-1, 1):
    for j in range(22):
        depth = rng.uniform(-0.045, 0.048)
        phase = rng.uniform(0, tau)
        length = rng.uniform(0.119, 0.247)
        tube(
            lambda t: local(
                side * (0.096 + 0.013 * sin(t * 12 + phase) + 0.021 * sin(t * pi)),
                depth + 0.013 * cos(t * 14 + phase),
                0.084 - length * t,
            ),
            lambda t: 0.0037 * (1 - 0.91 * t),
            skull,
            rng.choice(hair),
            17,
            4,
        )

mesh = bpy.data.meshes.new("Counting cloak and enamel hands")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Dorra Clack · sixfold count", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = True
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Six arms", "ARMATURE").object = rig
finish(actor, rig, None)

counts = (84, 32, 54, 16, 62, 46)


def pose(name, t, p, key, beat):
    idle = 1 if name == "Idle" else 0
    walk = 1 if name == "Move" else 0
    inhale = idle * (1 - cos(p))
    rock = walk * sin(p)
    brace = beat("Attack", 0.03, 0.35, 0.41, 0.57)
    stamp = beat("Attack", 0.404, 32 / 54, 0.64, 0.975)
    spring = beat("Attack", 0.618, 0.699, 0.725, 0.949)
    recoil = beat("Hit", 0.01, 0.24, 0.275, 0.917)
    settle = beat("Hit", 0.33, 0.61, 0.64, 0.99)
    praise = beat("Victory", 0.071, 0.771)
    nod = beat("Victory", 0.662, 0.865, 0.87, 0.99)
    fall = beat("Yield", 0.021, 0.674)
    loss = beat("Yield", 0.102, 0.968)
    shift = V(
        (
            0.012 * idle * sin(p)
            + 0.031 * rock
            + 0.026 * stamp
            - 0.04 * recoil
            - 0.023 * fall,
            0.008 * inhale
            + 0.053 * brace
            - 0.14 * stamp
            + 0.078 * recoil
            - 0.043 * fall
            - 0.031 * praise,
            -0.012 * inhale
            - walk * (0.046 - 0.016 * cos(2 * p))
            - 0.02 * brace
            - 0.133 * stamp
            + 0.047 * spring
            - 0.046 * recoil
            - 0.064 * settle
            - 0.164 * fall
            - 0.019 * praise,
        )
    )
    key("Root", Q(), shift)
    roll = 0.035 * idle * sin(p) + 0.072 * rock + 0.21 * recoil - 0.16 * loss
    pitch = (
        0.024 * inhale
        + 0.042 * walk * sin(2 * p)
        - 0.155 * brace
        + 0.173 * stamp
        - 0.17 * recoil
        + 0.08 * settle
        - 0.098 * praise
        + 0.18 * loss
    )
    key("Spine", Q(X, pitch) @ Q(Y, roll))
    turn = (
        0.151 * idle * sin(p)
        - 0.046 * rock
        - 0.194 * brace
        + 0.366 * recoil
        - 0.392 * praise
        + 0.18 * loss
    )
    bow = (
        -0.033 * inhale
        - 0.063 * walk * sin(2 * p)
        - 0.111 * brace
        + 0.15 * stamp
        + 0.304 * settle
        + 0.213 * nod
        - 0.159 * praise
        + 0.39 * loss
    )
    key("Head", Q(Z, turn) @ Q(X, bow) @ Q(Y, -0.51 * roll))
    key(
        "Tally",
        Q(
            X,
            0.104 * idle * sin(p)
            + 0.204 * walk * sin(2 * p)
            + 0.24 * brace
            - 0.46 * stamp
            + 0.41 * spring
            - 0.31 * recoil
            + 0.22 * settle
            - 0.11 * fall,
        )
        @ Q(Y, 0.091 * idle * sin(2 * p) + 0.21 * rock + 0.14 * nod + 0.19 * loss),
    )
    for i, (a, k, h, _) in limbs.items():
        idx = int(i)
        side = -1 if idx < 3 else 1
        tripod = 1 if idx in (2, 5, 1) else -1
        key(
            "Patch " + i,
            Q(
                X,
                0.034 * idle * sin(p + idx)
                + 0.119 * walk * cos(2 * p + 0.753 * idx)
                - 0.16 * brace
                + 0.132 * stamp
                - 0.145 * spring
                - 0.14 * recoil
                - 0.124 * loss,
            )
            @ Q(Y, 0.055 * rock - side * 0.226 * fall),
        )
        lift = walk * max(0, tripod * sin(p)) ** 2
        offset = V((0.023 * side * lift, 0.078 * tripod * walk * cos(p), 0.084 * lift))
        # The tallied knocks pass around the body before the final nod.
        delay = 0.089 * (2, 0, 4, 1, 5, 3)[idx]
        tap = beat("Victory", delay, delay + 0.094, delay + 0.118, delay + 0.212)
        offset += tap * V((0.012 * side, -0.04, 0.092))
        flex = 0.35 * lift + 0.34 * tap
        wrist = 0.112 * lift
        if i in ("2", "4"):
            # Two small warnings then both toothed hands clap down.
            start = 0.098 if idx == 4 else 0
            warning = beat("Attack", start, start + 0.051, start + 0.055, start + 0.116)
            rise = beat("Attack", 0.199 + start, 0.404 + start * 0.41, 0.473, 32 / 54)
            reach = beat("Attack", 0.419, 0.562, 0.702, 0.94)
            gather = beat("Attack", 0.69, 0.762, 0.798, 0.94)
            jerk = beat("Hit", 0.061, 0.251, 0.31, 0.575)
            offset += V(
                (
                    side * 0.059 * rise + 0.043 * reach,
                    0.022 * rise - 0.198 * reach + 0.043 * jerk,
                    0.055 * warning + 0.272 * rise + 0.102 * gather + 0.147 * jerk,
                )
            )
            flex += 0.244 * warning + 0.621 * rise + 0.263 * gather + 0.361 * jerk
            wrist += 0.479 * rise + 0.138 * jerk
        delta = offset - shift

        def solve(part, q):
            if part == i:
                key("Knuckled limb " + i, q)
            elif part == i + ".Lower":
                key("Wrist " + i, q)
            else:
                key("Counting hand " + i, q @ Q(X, -wrist))

        plant(limbs, solve, i, delta)
        key("Fingers " + i, Q(X, -flex))


bake(rig, counts, pose)
