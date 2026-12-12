"""Rebuild Tinder Prowler from the restored Blender 4.3 study and both paintings.

Use longitudinal body stations measured on the scan. The fused hind foot
and tail need independent surfaces to separate in the wheel.
"""

import bpy, sys, random
from math import sin, cos, pi, exp, sqrt, floor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 25111
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(1828)
tau = 2 * pi
F = V((-0.8, -0.6, 0))
R = V((0.6, -0.8, 0))


def local(x, y, z):
    return x * R + y * F + z * Z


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


flank = paint("Smoke mottling", folder / "march-concepts/tinder_prowler.webp")
rear = paint("Scored haunch", folder / "march-back-paintings/tinder_prowler-rear.webp")
for painted in (flank, rear):
    painted.node_tree.nodes.get("Principled BSDF").inputs[
        "Roughness"
    ].default_value = 0.78
matte = material("Burnt hide", (0.032, 0.018, 0.014))
soot = material("Soot", (0.009, 0.005, 0.005))
nose = material("Muzzle leather", (0.011, 0.007, 0.005))
nose.roughness = 0.27
tissue = material("Gum", (0.079, 0.019, 0.016))
teeth = material("Ivory", (0.459, 0.341, 0.221))
horn = material("Claws", (0.065, 0.041, 0.021))
rust = [
    material("Mane " + str(i), c)
    for i, c in enumerate(
        [
            (0.019, 0.008, 0.005),
            (0.044, 0.014, 0.007),
            (0.093, 0.027, 0.009),
            (0.167, 0.043, 0.012),
            (0.248, 0.079, 0.022),
            (0.329, 0.114, 0.043),
        ]
    )
]


def burn(name, rgb, power):
    mat = material(name, rgb)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Emission Color"].default_value = (*rgb, 1)
    node.inputs["Emission Strength"].default_value = power
    return mat


fire = burn("Amber spark", (1, 0.199, 0.011), 3.1)
coal = burn("Banked coals", (0.79, 0.072, 0.004), 1.25)
bright = burn("Kindling", (1, 0.52, 0.087), 4.38)

# Each foot is referenced to its own wrist or hock.
legs = {}
for side in (-1, 1):
    for front in (True, False):
        name = ("Fore." if front else "Hind.") + str(side)
        hip = local(0.137 * side, 0.245 if front else -0.229, 0.699 if front else 0.658)
        knee = local(
            0.196 * side,
            (0.141 if side == 1 else 0.242) if front else -0.106,
            0.397 if front else 0.431,
        )
        foot = local(
            0.218 * side,
            (
                (0.447 if side == 1 else 0.242)
                if front
                else (-0.446 if side == 1 else -0.302)
            ),
            0.083,
        )
        legs[name] = (hip, knee, foot, foot + F * 0.116 - Z * 0.038)
root = V((0, 0, 0.58))
neck = local(-0.023, 0.272, 0.739)
head = local(-0.051, 0.567, 0.548)
gaze = Q(Z, 0.69) @ F
right = Z.cross(gaze)
sight = gaze * 0.899 - Z * 0.438
up = right.cross(-sight).normalized()


def face(x, y, z):
    return head + x * right + y * sight + z * up


hinge = face(0, 0.073, -0.051)
tail = [
    local(*p)
    for p in [
        (0.01, -0.307, 0.682),
        (0.035, -0.489, 0.611),
        (0.038, -0.655, 0.495),
        (0.003, -0.787, 0.364),
        (-0.044, -0.791, 0.262),
    ]
]

bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.111


def joint(name, a, b, parent="Root"):
    bone = bones.new(name)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


joint("Neck", neck, head)
joint("Head", head, face(0, 0.235, 0), "Neck")
joint("Jaw", hinge, face(0, 0.222, -0.093), "Head")
for n, (a, k, h, p) in legs.items():
    joint(n, a, k)
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, p, n + ".Lower")
for i in range(4):
    joint(
        "Tail." + str(i),
        tail[i],
        tail[i + 1],
        ("Root" if i == 0 else "Tail." + str(i - 1)),
    )
for side in (-1, 1):
    joint(
        "Ear." + str(side),
        face(0.071 * side, 0.052, 0.064),
        face(0.209 * side, 0.019, 0.138),
        "Head",
    )
    joint(
        "Ruff." + str(side),
        local(0.081 * side, 0.352, 0.786),
        local(0.15 * side, 0.235, 0.918),
        "Neck",
    )
sparks = 17
for i in range(sparks):
    joint("Spark." + str(i), neck, neck + Z * 0.023, None)
bpy.ops.object.mode_set(mode="OBJECT")

# Author one skinned mesh, with a material per painted or sculpted surface.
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


def oval(p, x, y, z, mat, w, n=12, m=8):
    def at(u, v):
        angle = tau * v
        point = p + sin(u * pi) * (x * cos(angle) + y * sin(angle)) - z * cos(u * pi)
        return (
            point,
            w,
            (
                0.445 + 0.032 * cos(angle),
                0.393 + 0.049 * sin(angle) + 0.064 * (u - 0.5),
            ),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def hair(curve, radius, w, mat, n=8, k=4):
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
        r = radius(u) if callable(radius) else radius * (1 - u) ** 0.83
        weight = w(u) if callable(w) else w
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, (u, v)

    grid(n, k, at, mat)


# Transverse sections follow the high scapula, concave flank and low neck.
# Columns are offset, reach, height, half-width, depth, and painting centres.
sections = [
    (0.012, -0.404, 0.641, 0.009, 0.017, 0.742, 0.413, 0.425, 0.344),
    (0.011, -0.348, 0.637, 0.107, 0.103, 0.71, 0.401, 0.436, 0.35),
    (0.013, -0.249, 0.638, 0.163, 0.155, 0.655, 0.379, 0.468, 0.347),
    (0.008, -0.143, 0.636, 0.129, 0.129, 0.592, 0.388, 0.528, 0.326),
    (0.002, -0.024, 0.631, 0.125, 0.147, 0.536, 0.413, 0.59, 0.316),
    (-0.012, 0.088, 0.622, 0.157, 0.184, 0.482, 0.413, 0.648, 0.305),
    (-0.023, 0.187, 0.642, 0.178, 0.227, 0.411, 0.39, 0.689, 0.265),
    (-0.022, 0.259, 0.665, 0.183, 0.226, 0.367, 0.367, 0.727, 0.253),
    (-0.02, 0.353, 0.67, 0.172, 0.192, 0.295, 0.375, 0.773, 0.237),
    (-0.027, 0.428, 0.641, 0.157, 0.168, 0.25, 0.395, 0.806, 0.23),
    (-0.035, 0.497, 0.593, 0.143, 0.143, 0.205, 0.443, 0.842, 0.231),
    (-0.05, 0.566, 0.551, 0.114, 0.121, 0.167, 0.481, 0.868, 0.225),
    (-0.053, 0.63, 0.516, 0.06, 0.078, 0.149, 0.508, 0.881, 0.223),
    (-0.053, 0.66, 0.505, 0.004, 0.006, 0.143, 0.517, 0.892, 0.218),
]


def station(t):
    return [smooth(line, t) for line in zip(*sections)]


def spine(t):
    if t < 9:
        return mix("Root", "Neck", ease((t - 6.3) / 2.7))
    return mix("Neck", "Head", ease((t - 9.33) / 2.35))


def body_at(t, a):
    x, y, z, w, h, fx, fy, rx, ry = station(t)
    ridge = (
        0.004 * sin(a * 7 + t * 2)
        + 0.003 * sin(a * 13 + t * 3)
        + 0.002 * sin(a * 25 - t * 7)
    )
    rib = 0.0048 * sin(11 * t - 2 * sin(a)) * exp(-(((t - 4.8) / 1.6) ** 2))
    detail = (ridge + rib) * min(1, w * 21)
    u = (w + detail) * cos(a)
    v = (h + detail) * sin(a)
    return (
        local(x + u, y, z + v),
        spine(t),
        (max(0.127, min(0.734, fx + 0.136 * u)), 1 - fy + 0.6 * v),
        (rx - 0.18 * u, 1 - ry + 0.49 * v),
    )


for side in (-1, 1):

    def coat(u, v):
        p, w, front, back = body_at(13 * u, pi * (v - 0.5) + (0 if side == 1 else pi))
        return p, w, front if side == 1 else back

    grid(113, 28, coat, flank if side == 1 else rear)

# Anatomical limb sections sampled between the shoulder/hip, bent elbow or
# stifle and grounded foot. A reverse bend gives the rear leg its hock.
for n, (a, k, h, tip) in legs.items():
    sign = 1 if n.endswith(".1") else -1
    fore = n.startswith("Fore")
    widths = (
        [0.005, 0.069, 0.103, 0.076, 0.058, 0.061, 0.043, 0.039, 0.033, 0.039, 0.028]
        if fore
        else [
            0.007,
            0.068,
            0.099,
            0.097,
            0.066,
            0.058,
            0.045,
            0.046,
            0.039,
            0.033,
            0.029,
        ]
    )
    centers = [
        a + Z * 0.089,
        a + Z * 0.059,
        a,
        a.lerp(k, 0.42),
        a.lerp(k, 0.79),
        k,
        k.lerp(h, 0.235),
        k.lerp(h, 0.519),
        k.lerp(h, 0.765),
        h,
        h + F * 0.034 - Z * 0.035,
    ]
    if not fore:
        centers[6] -= F * 0.064
        centers[7] -= F * 0.108
        centers[8] -= F * 0.055
    if fore and sign == 1:
        paintline = [
            (0.371, 0.271),
            (0.39, 0.322),
            (0.408, 0.39),
            (0.411, 0.46),
            (0.437, 0.513),
            (0.448, 0.55),
            (0.401, 0.61),
            (0.347, 0.68),
            (0.293, 0.739),
            (0.25, 0.8),
            (0.241, 0.817),
        ]
    elif fore:
        paintline = [
            (0.737, 0.233),
            (0.761, 0.279),
            (0.778, 0.352),
            (0.768, 0.401),
            (0.799, 0.461),
            (0.809, 0.509),
            (0.821, 0.562),
            (0.854, 0.635),
            (0.872, 0.691),
            (0.882, 0.733),
            (0.898, 0.756),
        ]
    elif sign == 1:
        paintline = [
            (0.642, 0.33),
            (0.666, 0.36),
            (0.692, 0.407),
            (0.699, 0.465),
            (0.723, 0.509),
            (0.741, 0.536),
            (0.781, 0.587),
            (0.828, 0.645),
            (0.848, 0.69),
            (0.868, 0.733),
            (0.876, 0.744),
        ]
    else:
        paintline = [
            (0.48, 0.294),
            (0.463, 0.341),
            (0.457, 0.386),
            (0.45, 0.447),
            (0.429, 0.49),
            (0.405, 0.544),
            (0.388, 0.61),
            (0.389, 0.669),
            (0.409, 0.758),
            (0.436, 0.837),
            (0.453, 0.86),
        ]

    def skin_leg(t):
        if t < 3.55:
            return mix("Root", n, ease((t - 0.35) / 2.51))
        if t < 8:
            return mix(n, n + ".Lower", ease((t - 3.94) / 2.17))
        return mix(n + ".Lower", n + ".Foot", ease((t - 8.25) / 1.45))

    def limb(t, ang):
        point = smooth(centers, t)
        tangent = (smooth(centers, t + 0.001) - smooth(centers, t - 0.001)).normalized()
        b = tangent.cross(R).normalized()
        lat = b.cross(tangent)
        radius = smooth(widths, t)
        radius *= 1 + 0.054 * sin(5 * ang + 0.7 * t) + 0.044 * cos(11 * ang + t * 1.45)
        length = 1.12 + 0.31 * exp(-(((t - 2) / 1.8) ** 2))
        point += radius * (lat * cos(ang) + b * sin(ang) * length)
        x, y = [smooth(c, t) for c in zip(*paintline)]
        if t > 4.5:
            f = ease((t - 4.5) / 1.1)
            x = x * (1 - f) + f * (
                (0.42 if fore else 0.687) if sign == 1 else (0.79 if fore else 0.456)
            )
            y = y * (1 - f) + f * (0.36 + 0.064 * sin(0.69 * (t - 5.2)))
        if t > 4.5 and sign == 1 and not fore:
            x = 0.698 + 0.008 * sin(t)
            y = 0.416 + 0.052 * sin(1.47 * t)
        return (
            point,
            skin_leg(t),
            (
                x + (0.53 * sin(ang) + 0.15 * cos(ang)) * min(0.059, radius),
                1 - y - 0.006 * cos(ang),
            ),
        )

    grid(53, 24, lambda u, v: limb(10 * u, tau * v), flank if sign == 1 else rear)
    foot = group(n + ".Foot")
    oval(
        h + F * 0.037 - Z * 0.031, R * 0.054, F * 0.081, Z * 0.041, flank, foot, 19, 12
    )
    for i in range(4):
        s = i - 1.5
        toe = h + F * (0.094 - 0.012 * abs(s)) + R * (0.031 * s) - Z * 0.052
        oval(toe, R * 0.019, F * 0.05, Z * 0.031, flank, foot, 12, 9)
        nail = toe + F * 0.033 + Z * 0.008
        hair(
            lambda u: nail + (F * 0.034 + R * s * 0.006) * u - Z * 0.035 * u * u,
            lambda u: 0.010 * (1 - u) ** 0.72,
            foot,
            horn,
            8,
            7,
        )
        hair(
            lambda u: toe
            + Z * 0.028
            + R * 0.009
            + F * (0.031 * u - 0.009)
            + Z * 0.005 * sin(3 * u),
            0.0035,
            foot,
            soot,
        )
    for i in range(67):
        t = rng.uniform(1.34, 8.72)
        p, w, _ = limb(t, rng.uniform(0, tau))
        direction = (smooth(centers, t + 0.4) - smooth(centers, t)).normalized()
        extent = direction * rng.uniform(0.035, 0.089) - Z * rng.uniform(0.007, 0.024)
        if t > 7:
            extent *= 0.59
        curl = R * rng.uniform(-0.032, 0.032) - F * rng.uniform(-0.018, 0.024)
        hair(
            lambda u: p + extent * u + curl * sin(u * pi),
            0.0048,
            w,
            rng.choice([matte, soot, rust[1], rust[0]]),
            6,
            3,
        )

# Sculpt the face in a separate frame looking out across the forward paw.
# Curved muzzle, paired jowls, recessed eye corners and an open lower arcade.
skull = group("Head")
jaw = group("Jaw")
profile = [
    (-0.085, 0.024, 0.013, 0.024),
    (-0.05, 0.015, 0.09, 0.083),
    (0.019, 0.009, 0.116, 0.113),
    (0.07, 0.009, 0.114, 0.095),
    (0.108, 0.013, 0.096, 0.076),
    (0.139, -0.003, 0.071, 0.054),
    (0.176, -0.012, 0.061, 0.046),
    (0.224, -0.014, 0.057, 0.041),
    (0.244, -0.011, 0.042, 0.031),
    (0.251, -0.008, 0.009, 0.01),
]


def cranium(t, a):
    y, z, w, h = [smooth(c, t) for c in zip(*profile)]
    x = w * cos(a)
    v = h * sin(a)
    brow = exp(-(((t - 4) / 0.77) ** 2)) * 0.01 * cos(4 * a)
    z += v + brow
    p = face(x, y, z)
    return p, skull, (0.136 + 0.574 * x, 1 - (0.507 + 0.463 * y - 0.61 * z))


grid(53, 44, lambda u, v: cranium(9 * u, tau * v), flank)
oval(face(0, 0.178, -0.058), right * 0.053, sight * 0.068, up * 0.021, soot, skull)
oval(face(0, 0.17, -0.104), right * 0.052, sight * 0.076, up * 0.019, flank, jaw)
oval(face(0, 0.171, -0.092), right * 0.041, sight * 0.066, up * 0.008, tissue, jaw)
oval(
    face(0, 0.246, -0.008),
    right * 0.047,
    sight * 0.026,
    up * 0.029,
    nose,
    skull,
    20,
    12,
)
for side in (-1, 1):
    oval(
        face(0.021 * side, 0.266, -0.009),
        right * 0.011,
        sight * 0.009,
        up * 0.007,
        soot,
        skull,
    )
    # Socket planes angle away from the bridge on each side.
    axis = (right * 0.8 - sight * 0.6 * side + up * 0.356 * side).normalized()
    normal = (sight * 0.8 + right * 0.6 * side + up * 0.139).normalized()
    center = face(side * 0.064, 0.119, 0.028)
    oval(center, axis * 0.039, normal * 0.018, up * 0.024, soot, skull)
    eye = center + normal * 0.0165
    oval(eye, axis * 0.017, normal * 0.008, up * 0.011, coal, skull)
    oval(eye + normal * 0.006, axis * 0.009, normal * 0.005, up * 0.009, fire, skull)
    oval(eye + normal * 0.011, axis * 0.0031, normal * 0.002, up * 0.008, soot, skull)
    oval(
        eye + normal * 0.012 + up * 0.004 + right * 0.003,
        axis * 0.0026,
        normal * 0.002,
        up * 0.0023,
        bright,
        skull,
    )
    for sign in (-1, 1):
        hair(
            lambda u: center
            + axis * side * 0.081 * (u - 0.5)
            + up * sign * (0.006 + 0.006 * sin(pi * u))
            + normal * 0.02 * sin(pi * u),
            lambda u: 0.003 + (0.009 if sign == 1 else 0.004) * sin(pi * u),
            skull,
            matte if sign == 1 else nose,
            15,
            7,
        )
    for j in range(19):
        p = (
            center
            + axis * side * rng.uniform(-0.018, 0.024)
            + up * rng.uniform(0.012, 0.037)
            + normal * 0.009
        )
        tuft = (
            axis * side * rng.uniform(0.038, 0.085)
            + up * rng.uniform(0.006, 0.021)
            - normal * 0.025
        )
        hair(
            lambda u: p + tuft * u + up * 0.009 * sin(pi * u),
            0.004,
            skull,
            rng.choice([matte, soot, rust[1]]),
            6,
            3,
        )
    # Torn triangular ear, with a folded inner surface and a nick in the edge.
    ear = group("Ear." + str(side))

    def pinna(u, v):
        s = (v - 0.5) * 2
        notch = 0.011 * exp(-(((u - 0.64) / 0.044) ** 2)) * max(0, s)
        p = face(
            side * (0.055 + 0.184 * u - 0.019 * u * u),
            0.039 - 0.067 * u + 0.028 * s * s - 0.023 * sin(pi * u),
            0.062 + 0.034 * u + 0.018 * sin(pi * u) + 0.077 * s * (1 - u) - notch,
        )
        return (
            p,
            ear,
            (0.145 + side * (0.038 + 0.045 * u), 1 - (0.461 - 0.014 * u - 0.009 * s)),
        )

    grid(22, 12, pinna, flank, side == 1)
    for v in [0, 1]:
        hair(lambda u: pinna(u, v)[0], 0.007, ear, matte, 18, 6)
    for j in range(13):
        p = pinna(rng.uniform(0.1, 0.66), rng.choice((0, 1)))[0]
        strand = right * side * rng.uniform(0.018, 0.036) + up * rng.uniform(
            -0.032, 0.023
        )
        hair(
            lambda u: p + strand * u,
            0.0035,
            ear,
            rng.choice((matte, rust[1], rust[2])),
            5,
            3,
        )
    for upper in (False, True):
        w = skull if upper else jaw

        def edge(t):
            return face(
                side * (0.034 + 0.02 * sin(t * pi)),
                0.107 + 0.124 * t,
                (-0.045 if upper else -0.094) + 0.024 * (1 - t) ** 3,
            )

        hair(edge, lambda u: 0.008 + 0.006 * (1 - u), w, matte, 22, 8)
        for j in range(9):
            u = (j + 0.15 + 0.37 * upper) / 9
            p = edge(u)
            length = 0.04 if j == (6 if upper else 7) else rng.uniform(0.011, 0.018)
            hair(
                lambda t: p
                + up * length * t * (-1 if upper else 1)
                - sight * 0.008 * t * t,
                lambda t: (0.008 if length > 0.02 else 0.005) * (1 - t) ** 0.79,
                w,
                teeth,
                8,
                6,
            )
    for j in range(9):
        p = face(0.051 * side, 0.16 + j * 0.007, -0.023)
        v = (
            right * side * rng.uniform(0.046, 0.096)
            - sight * rng.uniform(0.026, 0.068)
            - up * rng.uniform(0.011, 0.047)
        )
        hair(lambda t: p + v * t + up * 0.012 * sin(t * pi), 0.0015, skull, matte, 7, 3)


# A four-joint brush curves down behind the hips. Use the reverse painting
# along the shaft, then break its outline with clumped wiry hairs.
def brush(t, angle):
    p = smooth(tail, t)
    d = (smooth(tail, t + 0.001) - smooth(tail, t - 0.001)).normalized()
    b = d.cross(R).normalized()
    a = b.cross(d)
    radius = 0.069 * (1 - (t / 4) ** 1.36) + 0.001
    p += radius * (a * cos(angle) + b * sin(angle))
    i = min(3, int(t))
    w = mix("Tail." + str(i), "Tail." + str(min(i + 1, 3)), ease((t - i - 0.63) / 0.37))
    return (
        p,
        w,
        (
            0.407 - 0.066 * t + 0.019 * cos(angle),
            1 - (0.304 + 0.106 * t + 0.013 * sin(angle)),
        ),
    )


grid(56, 22, lambda u, v: brush(4 * u, tau * v), rear)
for j in range(226):
    t = rng.uniform(0.05, 3.99)
    a = rng.uniform(0, tau)
    p, w, _ = brush(t, a)
    d = (smooth(tail, t + 0.001) - smooth(tail, t - 0.001)).normalized()
    extent = d * rng.uniform(0.072, 0.187) - Z * 0.034
    curl = R * rng.uniform(-0.036, 0.036) + F * rng.uniform(-0.03, 0.029) + Z * 0.021
    hair(
        lambda u: p + extent * u + curl * sin(6 * u),
        rng.uniform(0.002, 0.007),
        w,
        rng.choice(rust[:4]),
        9,
        3,
    )

# The scorched ruff has heavy underlocks and thin curling tips. Separate roots
# let the two cheeks sweep in sequence while the nape follows the neck.
for j in range(630):
    t = rng.uniform(5.48, 11.86) if j < 506 else rng.uniform(1.5, 7.2)
    angle = rng.uniform(-pi * 0.43, pi * 1.43) if t > 7 else rng.uniform(0.66, 2.48)
    p, w, _, _ = body_at(t, angle)
    lateral = cos(angle)
    radial = R * lateral + Z * sin(angle)
    if 7.64 < t < 10.64:
        w = mix("Neck", "Ruff." + str(1 if lateral > 0 else -1), 0.71)
    length = rng.uniform(0.074, 0.201) * (0.64 if t < 6 else 1)
    bend = (
        -F * length
        + radial * length * 0.33
        - Z * (0.103 if sin(angle) < 0.36 else 0.033)
    )
    wave = rng.uniform(0.012, 0.041)
    lift = radial * wave * 0.63
    drift = (R * sin(angle) - Z * lateral) * rng.uniform(-0.03, 0.029)
    phase = rng.uniform(-0.5, 0.5)
    thickness = rng.uniform(0.003, 0.009) if j < 380 else rng.uniform(0.0014, 0.0042)
    colour = rng.choice(rust[:4] if thickness > 0.005 else rust[1:])
    hair(
        lambda u: p
        + u * bend
        + lift * (sin(8 * u + phase) - sin(phase))
        + drift * sin(pi * u)
        + Z * 0.018 * sin(pi * u),
        thickness,
        w,
        colour,
        10,
        3,
    )
for j in range(123):
    side = rng.choice((-1, 1))
    p = face(
        side * rng.uniform(0.077, 0.111),
        rng.uniform(-0.012, 0.077),
        rng.uniform(-0.049, 0.043),
    )
    v = (
        right * side * rng.uniform(0.029, 0.086)
        - up * rng.uniform(0.052, 0.143)
        - sight * 0.031
    )
    hair(
        lambda u: p + v * u + right * side * 0.02 * sin(5 * u),
        rng.uniform(0.002, 0.008),
        skull,
        rng.choice(rust[:3]),
        8,
        3,
    )

# Swept guard locks grow up from a russet crest between the ears, past the
# scapula and along each haunch. Taper from a broad root to a fine tip.
for i in range(396):
    t = rng.uniform(1.6, 11.8) if i < 190 else rng.uniform(6.3, 11.81)
    angle = rng.uniform(0.12, pi - 0.12)
    p, w, _, _ = body_at(t, angle)
    n = R * cos(angle) + Z * sin(angle)
    length = rng.uniform(0.071, 0.167)
    drift = rng.uniform(-0.026, 0.027) * R
    fall = rng.uniform(0.021, 0.115)
    tint = rng.choice(rust[1:5]) if t > 5.7 else rng.choice(rust[:4])
    hair(
        lambda u: p
        - F * length * u
        + n * (0.05 * sin(2.6 * u) - 0.006)
        + drift * sin(6 * u)
        - Z * fall * u * u,
        rng.uniform(0.003, 0.009),
        w,
        tint,
        8,
        3,
    )
for i in range(119):
    x = rng.uniform(-0.059, 0.059)
    p = face(x, rng.uniform(0.003, 0.093), 0.098 - 4.2 * x * x)
    length = rng.uniform(0.087, 0.17)
    curl = right * rng.uniform(-0.034, 0.042)
    tint = rng.choice(rust[2:]) if abs(x) < 0.035 else rng.choice(rust[1:4])
    hair(
        lambda u: p
        - F * length * u
        + up * (0.056 * u + 0.024 * sin(3 * u))
        + curl * sin(7 * u)
        + Z * 0.04 * u,
        0.0047,
        skull,
        tint,
        9,
        3,
    )

# Embers caught along the ventral seam. Independent scatter controls stay
# buried inside the chest unless the hound is turning.
for side in (-1, 1):
    for j in range(35):
        t = rng.uniform(3.5, 6.17)
        angle = rng.uniform(-1.29, -0.38)
        if side < 0:
            angle = pi - angle
        p, w, _, _ = body_at(t, angle)
        r = rng.uniform(0.0019, 0.0063)
        oval(p, R * r, F * (r * 1.54), Z * r, rng.choice((coal, fire, coal)), w, 7, 5)
for i in range(sparks):
    w = group("Spark." + str(i))
    for j in range(6):
        offset = V(tuple(rng.uniform(-0.033, 0.033) for _ in range(3)))
        r = rng.uniform(0.0024, 0.0082)
        oval(
            neck + offset,
            R * r,
            F * r,
            Z * (r * 2.3),
            fire if j == 0 else coal,
            w,
            6,
            4,
        )

mesh = bpy.data.meshes.new("Ashbound hound")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Tinder Prowler coat", mesh)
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
actor.modifiers.new("Wheel", "ARMATURE").object = rig

# Feet take alternating half-steps around the pivot. During the supporting
# half-cycle the paw stays fixed in world space, including its orientation.
counts = dict(Idle=78, Move=24, Attack=64, Hit=15, Victory=48, Yield=44)
origins = {}


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    draw = beat("Attack", 0, 0.132, 0.155, 0.314)
    turn = beat("Attack", 0.145, 0.702)
    arc = beat("Attack", 0.142, 0.33, 0.551, 0.788)
    snap = beat("Attack", 0.492, 0.636, 0.674, 0.939)
    check = beat("Attack", 0.68, 0.796, 0.822, 1)
    flinch = beat("Hit", 0, 0.153, 0.22, 0.732)
    shiver = beat("Hit", 0.159, 0.38, 0.422, 1)
    call = beat("Victory", 0.06, 0.552)
    howl = beat("Victory", 0.275, 0.436, 0.629, 0.846)
    sink = beat("Yield", 0.082, 0.906)
    buckle = beat("Yield", 0, 0.216, 0.25, 0.523)
    shift = F * (
        0.014 * sin(p) * idle
        - 0.051 * draw
        + 0.079 * snap
        - 0.092 * flinch
        + 0.031 * call
        - 0.042 * sink
    )
    shift += R * (0.016 * sin(p) * move - 0.054 * shiver + 0.051 * sink)
    shift += Z * (
        0.008 * sin(p) * idle
        + 0.031 * sin(2 * p) * move
        - 0.069 * draw
        - 0.074 * arc
        - 0.052 * snap
        - 0.035 * check
        - 0.083 * flinch
        - 0.178 * sink
        - 0.041 * buckle
    )
    yaw = tau * turn - 0.326 * draw + 0.291 * snap
    pivot = Q(Z, yaw)
    key("Root", pivot, shift)
    neck_q = Q(
        Z,
        0.122 * sin(p) * idle
        + 0.049 * sin(p) * move
        - 0.411 * draw
        + 0.296 * arc
        + 0.245 * flinch
        - 0.233 * shiver
        - 0.315 * call
        - 0.395 * sink,
    ) @ Q(
        R,
        0.036 * sin(p) * idle
        + 0.059 * sin(2 * p) * move
        + 0.067 * draw
        - 0.124 * arc
        - 0.146 * snap
        + 0.122 * check
        - 0.25 * flinch
        - 0.78 * call
        + 0.124 * sink,
    )
    head_q = (
        Q(
            Z,
            -0.084 * sin(p) * idle
            - 0.235 * draw
            + 0.321 * arc
            - 0.273 * snap
            + 0.179 * check
            + 0.272 * flinch
            - 0.375 * call
            + 0.135 * sink,
        )
        @ Q(
            right,
            0.063 * cos(p) * idle
            + 0.049 * sin(2 * p) * move
            + 0.118 * draw
            - 0.219 * arc
            - 0.158 * snap
            + 0.064 * shiver
            - 0.638 * call
            + 0.149 * sink,
        )
        @ Q(gaze, 0.21 * flinch - 0.41 * sink + 0.081 * sin(p) * idle)
    )
    key("Neck", neck_q)
    key("Head", head_q)
    key(
        "Jaw",
        Q(
            right,
            0.077 * idle * sin(2 * p)
            + 0.056 * move * sin(2 * p)
            + 0.259 * draw
            + 0.172 * arc
            + 0.34 * snap
            - 0.147 * check
            + 0.14 * flinch
            + 0.401 * howl
            - 0.08 * sink,
        ),
    )
    for side in (-1, 1):
        key(
            "Ear." + str(side),
            Q(
                right,
                0.112 * sin(2 * p + side) * idle
                + 0.36 * arc
                + 0.244 * draw
                + 0.256 * flinch
                - 0.308 * call
                + 0.44 * sink,
            )
            @ Q(up, side * (0.16 * arc - 0.186 * call + 0.119 * check)),
        )
        key(
            "Ruff." + str(side),
            Q(
                F,
                side
                * (
                    0.095 * sin(2 * p + side) * (move or idle)
                    + 0.369 * draw
                    + 0.364 * arc
                    - 0.35 * check
                    + 0.24 * shiver
                    + 0.156 * howl
                    - 0.296 * sink
                ),
            )
            @ Q(Z, -0.313 * arc + 0.209 * check),
        )
    for i in range(4):
        whip = beat(
            "Attack",
            0.168 + 0.028 * i,
            0.311 + 0.025 * i,
            0.546 + 0.026 * i,
            0.715 + 0.023 * i,
        )
        follow = beat(
            "Attack", 0.635 + 0.024 * i, 0.749 + 0.026 * i, 0.808 + 0.035 * i, 1
        )
        key(
            "Tail." + str(i),
            Q(
                Z,
                0.147 * sin(p - i * 0.65) * idle
                + 0.159 * sin(2 * p - i * 0.531) * move
                + 0.182 * draw
                - 0.34 * whip
                + 0.276 * follow
                + 0.158 * flinch
                - 0.17 * shiver
                + 0.086 * call
                - 0.133 * sink,
            )
            @ Q(
                R,
                0.045 * sin(p - 0.6 * i) * idle
                + 0.074 * move
                + 0.15 * whip
                + 0.057 * flinch
                + 0.096 * call
                + 0.098 * sink,
            ),
        )
    for j, (n, (a, k, h, tip)) in enumerate(legs.items()):
        diagonal = j in (0, 3)
        phase = turn * 6
        stride = min(5, int(phase))
        u = ease(2 * (phase - stride) - (0 if diagonal else 1))
        swivel = (stride + u) * (tau / 6) - yaw
        spin = Q(Z, swivel)
        goal = root + spin @ (h - root)
        step = 1 if diagonal else -1
        goal += Z * 0.114 * sin(pi * u)
        if move:
            goal += F * (step * 0.136 * cos(p)) + Z * (
                0.108 * max(0, step * sin(p)) ** 2
            )

        # Shift the wrist under the chest at the bottom of the bow.
        def paw(bone, q):
            if bone.endswith(".Foot"):
                q = q @ spin
            key(bone, q)

        plant(legs, paw, n, goal - h - pivot.inverted() @ shift)

    # Track the bristle at release, then carry the amber clumps along
    # their tangent under gravity with drag. Fade before touching the ground.
    frame = round(t * counts[name])
    for i in range(sparks):
        bone = "Spark." + str(i)
        start = 21 + (i * 7) % 22
        seed = local(
            0.119 * cos(i * 2.41),
            0.362 + 0.076 * sin(i * 1.67),
            0.814 + 0.076 * cos(i * 1.83),
        )
        pin = root + shift + pivot @ (neck - root + neck_q @ (seed - neck))
        point = pin
        scale = 0.0001
        q = Q()
        if name == "Attack":
            if frame < start:
                origins[i] = pin, None
                scale = max(0.0001, ease((frame - start + 4) / 4))
            else:
                pos, vel = origins[i]
                if vel is None:
                    vel = (pin - pos) * 13.5 + Z * (0.76 + 0.32 * cos(i * 3.57))
                    vel += pivot @ (F * (0.73 + 0.26 * sin(i * 4.21)))
                    pos = pin
                    origins[i] = (pos, vel)
                dt = (frame - start) / 24
                flight = (vel.z + sqrt(vel.z * vel.z + 19.62 * (pos.z - 0.053))) / 9.81
                if dt < flight:
                    point = pos + vel * dt - Z * 4.905 * dt * dt
                    scale = max(
                        0.0001, 1 - ease((dt - 0.72 * flight) / (0.28 * flight))
                    )
                    q = Q(R, dt * (12 + i * 0.64))
        key(bone, q, point - neck)
        ctrl = rig.pose.bones[bone]
        ctrl.scale = V((scale,) * 3)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, tuple(counts.values()), pose)
