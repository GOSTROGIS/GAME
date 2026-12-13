"""Cairn Rack. Refit the skeleton and build a load-bearing crown in Blender."""

import bpy, sys, random
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 36299
rig = body.find_armature()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
legs = {
    "Hind.1": [
        (-0.57, -0.36, 1.02),
        (-0.714, -0.52, 0.51),
        (-0.929, -0.565, 0.103),
        (-0.87, -0.58, 0.026),
    ],
    "Hind.-1": [
        (-0.31, -0.25, 0.99),
        (-0.49, -0.46, 0.49),
        (-0.413, -0.39, 0.109),
        (-0.35, -0.38, 0.015),
    ],
    "Fore.1": [
        (0.22, 0.12, 1.09),
        (0.187, 0.14, 0.51),
        (0.152, 0.19, 0.14),
        (0.234, 0.218, 0.068),
    ],
    "Fore.-1": [
        (0.49, 0.35, 1.12),
        (0.48, 0.42, 0.53),
        (0.474, 0.47, 0.129),
        (0.563, 0.504, 0.047),
    ],
}
for name, chain in legs.items():
    for i, suffix in enumerate(["", ".Lower", ".Foot"]):
        b = bones[name + suffix]
        b.use_connect = False
        b.head, b.tail = chain[i : i + 2]
for name, a, b in [
    ("Neck", (0.36, 0.19, 1.24), (0.596, 0.216, 1.9)),
    ("Head", (0.596, 0.216, 1.9), (0.933, 0.119, 2.0)),
    ("Tail", (-0.56, -0.39, 1.22), (-0.81, -0.55, 0.78)),
]:
    bone = bones[name]
    bone.use_connect = False
    bone.head, bone.tail = a, b
bpy.ops.object.mode_set(mode="OBJECT")


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


# The recovered head was more than half a metre forward in depth.
# After blending it back to the shoulders, weight the guard hair the same way.
for obj in list(bpy.context.scene.objects):
    if obj.type != "MESH" or obj.find_armature() != rig:
        continue
    groups = obj.vertex_groups
    for group in groups:
        group.remove(list(range(len(obj.data.vertices))))
    for v in obj.data.vertices:
        x, y, z = v.co
        neck = ease((x - 0.192) / 0.266) * ease((z - 1.19) / 0.51)
        v.co.y += ease((x - 0.20) / 0.24) * ease((z - 1.32) / 0.66) * 0.527
        if z < 0.18 and x < -0.65:
            v.co.x += 0.042 * ease((0.18 - z) / 0.14)
        head = ease((z - 1.72) / 0.18)
        weights = {"Neck": neck * (1 - head), "Head": neck * head, "Root": 1 - neck}
        if z < 1.04:
            leg = (
                ("Hind.1" if x < -0.602 else "Hind.-1")
                if x < 0
                else ("Fore.1" if x < 0.333 else "Fore.-1")
            )
            load = ease((1.04 - z) / 0.36)
            shin = ease((0.582 - z) / 0.16)
            foot = ease((0.17 - z) / 0.077)
            tail = ease((-0.54 - x) / 0.23) * ease((z - 0.65) / 0.18)
            weights = {
                leg: load * (1 - shin) * (1 - tail),
                leg + ".Lower": load * shin * (1 - foot),
                leg + ".Foot": foot,
                "Tail": tail,
                "Root": (1 - load) * (1 - tail),
            }
        for name, w in weights.items():
            if w > 0:
                groups[name].add([v.index], w, "REPLACE")
rng = random.Random(512)
brush = portrait(rig)
horn = material("Peat antler", (0.094, 0.061, 0.043))
ridge = material("Worn ridges", (0.201, 0.144, 0.093))
black = material("Wet muzzle", (0.025, 0.017, 0.012))
amber = material("Lantern iris", (0.267, 0.124, 0.037))
moss = material("Ochre moss", (0.183, 0.115, 0.019))
lichen = material("Hanging lichen", (0.057, 0.048, 0.027))
slate = [
    material("Shale", rgb)
    for rgb in [
        (0.132, 0.119, 0.108),
        (0.208, 0.186, 0.167),
        (0.08, 0.074, 0.068),
        (0.178, 0.152, 0.11),
    ]
]


def pebble(pos, size, mat, rough=0):
    angle = rng.random() * 6

    def shape(u, v):
        a, b = 2 * pi * u, pi * (v - 0.5)
        r = 1 + rough * (
            0.092 * sin(3 * a + angle) + 0.061 * cos(5 * a) + 0.042 * cos(11 * b)
        )
        return V(pos) + V(
            (
                size[0] * cos(a) * cos(b) * r,
                size[1] * sin(a) * cos(b) * r,
                size[2] * (sin(b) + rough * 0.19 * cos(a + angle) * cos(b)),
            )
        )

    brush.grid("Split slate", shape, 14, 8, mat)


def limb(points, radius):
    a, b, c, d = map(V, points)

    def bend(t):
        s = 1 - t
        return a * s**3 + 3 * b * t * s * s + 3 * c * t * t * s + d * t**3

    def radius_at(t):
        return (
            radius
            * (1 - max(t, 0) ** 1.58)
            * (0.99 + 0.064 * sin(t * 39) + 0.04 * cos(t * 67))
        )

    brush.tube("Beam", bend, radius_at, horn, 38)
    for i in range(6):

        def grain(t):
            ang = i * pi / 3 + 0.63 * sin(t * 5)
            axis = (bend(t + 0.001) - bend(t - 0.001)).normalized()
            p = axis.cross(V((1, 0, 0))).normalized()
            return bend(t) + radius_at(t) * 0.9 * (
                cos(ang) * p + sin(ang) * axis.cross(p)
            )

        brush.tube("Fluting", grain, lambda t: radius_at(t) * 0.107, ridge, 23)
    return bend


def stack(p, w, n):
    p = V(p)
    for i in range(n):
        h = w * rng.uniform(0.26, 0.42)
        p.z += h * 0.87
        pebble(p, (w, w * 0.74, h), rng.choice(slate), 1)
        for j in range(3):
            pebble(
                p + V((rng.uniform(-0.55, 0.55) * w, -0.62 * w, 0.46 * h)),
                (w * 0.15, w * 0.12, h * 0.43),
                moss,
                1,
            )
        p += V((w * rng.uniform(-0.14, 0.14), w * rng.uniform(-0.128, 0.128), h * 0.82))
        w *= rng.uniform(0.63, 0.85)


for side in [-1, 1]:

    def pt(x, y, z):
        return V(
            (
                x,
                0.2 + y * side * (0.73 if side > 0 else 1),
                z - (0.118 if side > 0 else 0) * y,
            )
        )

    main = limb(
        [
            pt(0.611, 0.05, 2.057),
            pt(0.384, 0.474, 2.54),
            pt(-0.225, 0.79, 2.105),
            pt(-0.368, 0.87, 2.545),
        ],
        0.061,
    )
    for t, dx, dy, dz in [
        (0.185, 0.11, 0.13, 0.256),
        (0.416, -0.19, -0.09, 0.32),
        (0.69, 0.034, 0.128, 0.196),
    ]:
        a = main(t)
        v = V((dx, side * dy, dz))
        twig = limb([a, a + v * 0.4, a + v * 0.55 + V((-0.08, 0, 0.054)), a + v], 0.034)
        if t > 0.3:
            stack(twig(0.73), 0.065, 3)
    for t in [0.28, 0.535, 0.789]:
        p = main(t)
        stack(p + V((0, 0, 0.017)), 0.106 if t == 0.535 else 0.076, rng.randint(3, 5))
        for i in range(13):
            root = p + V((rng.uniform(-0.033, 0.033), rng.uniform(-0.025, 0.025), 0.01))
            drop = rng.uniform(0.076, 0.31)
            brush.tube(
                "Beard moss",
                lambda u: root
                + V((0.013 * sin(8 * u + i), 0.006 * sin(12 * u), -drop * u)),
                lambda u: 0.006 * (1 - u),
                lichen if i % 4 else moss,
                10,
            )
    for i in range(16):
        p = main(rng.random() * 0.87)
        pebble(p + V((0, -0.024, 0.024)), (0.026, 0.018, 0.017), moss, 1)
brush.bone = "Root"
stack((0.151, 0.229, 1.837), 0.113, 4)
stack((-0.21, -0.15, 1.485), 0.078, 3)
brush.bone = "Head"
# Use a local frame along the raised snout. The original photogrammetric
# muzzle and its stray planes fold inside the cheek and throat.
origin = V((0.62, 0.207, 1.951))
forward = V((0.963, -0.27, 0)).normalized()
across = V((-forward.y, forward.x, 0))
up = V((0, 0, 1))


def local(x, y, z):
    return origin + x * forward + y * across + z * up


# From the poll through the orbit to the nostrils. Each ring has its own
# width and crown and a flatter underside along the jaw.
rings = [
    (-0.153, 0, 0.055, 0.035),
    (-0.105, 0.009, 0.134, 0.125),
    (-0.037, 0.014, 0.174, 0.166),
    (0.026, 0.012, 0.171, 0.175),
    (0.105, 0.012, 0.146, 0.152),
    (0.154, 0.012, 0.121, 0.126),
    (0.202, 0.019, 0.091, 0.102),
    (0.285, 0.046, 0.077, 0.083),
    (0.365, 0.071, 0.076, 0.067),
    (0.399, 0.08, 0.056, 0.05),
    (0.413, 0.087, 0.001, 0.001),
]


def section(x):
    i = next((i for i in range(len(rings) - 1) if x <= rings[i + 1][0]), len(rings) - 2)
    a, b = rings[i : i + 2]
    t = min(1, max(0, (x - a[0]) / (b[0] - a[0])))
    return tuple(a[j] * (1 - t) + b[j] * t for j in (1, 2, 3))


for obj in list(bpy.context.scene.objects):
    if obj.type != "MESH" or obj.find_armature() != rig or len(obj.vertex_groups) == 1:
        continue
    for v in obj.data.vertices:
        p = v.co - origin
        x = p.dot(forward)
        if x < -0.2 or p.z < -0.225:
            continue
        m = ease((p.z + 0.225) / 0.143) * ease((x + 0.2) / 0.139)
        x = min(0.306, x * 0.78)
        z, w, h = section(x)
        v.co = v.co.lerp(
            local(
                x,
                max(-w * 0.68, min(w * 0.68, p.dot(across))),
                z + max(-h * 0.68, min(h * 0.68, p.z - z)),
            ),
            m,
        )
fur = material("Moor brindle", (0.068, 0.051, 0.042))
cream = material("Fallow", (0.145, 0.103, 0.078))
dark = material("Charcoal socket", (0.009, 0.006, 0.005))
light = material("Eye glint", (0.84, 0.77, 0.59))
pelt = random.Random(620)


def face(x, a, extra=0):
    z, w, h = section(x)
    return local(x, (w + extra) * cos(a), z + (h + extra) * sin(a))


brush.grid(
    "Cervine skull", lambda u, v: face(-0.153 + 0.566 * v, 2 * pi * u), 52, 60, fur
)


def oval(label, center, radii, mat, ax=forward, ay=across, az=up):
    def pt(u, v):
        a = 2 * pi * u
        b = pi * (v - 0.5)
        return (
            center
            + ax * (radii[0] * cos(a) * cos(b))
            + ay * (radii[1] * sin(a) * cos(b))
            + az * (radii[2] * sin(b))
        )

    brush.grid(label, pt, 24, 14, mat)


oval("Rhinarium", local(0.383, 0, 0.092), (0.048, 0.079, 0.049), black)
for s in (-1, 1):
    oval("Nostril", local(0.411, 0.045 * s, 0.107), (0.014, 0.023, 0.012), dark)
    brush.tube(
        "Lip",
        lambda t: local(
            0.252 + 0.143 * t,
            s * (0.076 - 0.021 * t**5),
            0.012 + 0.019 * t - 0.011 * sin(pi * t),
        ),
        lambda t: 0.004 * sin(pi * t),
        dark,
        18,
    )
    center = local(0.108, s * 0.124, 0.057)
    normal = 0.415 * forward + 0.875 * s * across + 0.25 * up
    normal.normalize()
    side = normal.cross(up).normalized() * s
    vertical = side.cross(normal) * s
    oval("Orbit", center, (0.072, 0.027, 0.059), black, side, normal, vertical)
    oval(
        "Cornea",
        center + normal * 0.011,
        (0.044, 0.024, 0.026),
        dark,
        side,
        normal,
        vertical,
    )
    oval(
        "Iris",
        center + normal * 0.026,
        (0.019, 0.011, 0.016),
        amber,
        side,
        normal,
        vertical,
    )
    oval(
        "Pupil",
        center + normal * 0.035,
        (0.016, 0.004, 0.009),
        dark,
        side,
        normal,
        vertical,
    )
    oval(
        "Dew",
        center + normal * 0.037 + vertical * 0.006 + side * 0.007,
        (0.003, 0.002, 0.003),
        light,
    )
    for sign in (-1, 1):

        def lid(t):
            return (
                center
                + side * (0.094 * (t - 0.5))
                + normal * (0.017 + 0.007 * sin(pi * t))
                + vertical * (sign * 0.017 * sin(pi * t) - 0.011 * (t - 0.5))
            )

        brush.tube("Lid", lid, lambda t: 0.008 * sin(pi * t), black, 20)
        brush.tube(
            "Orbital stripe",
            lambda t: lid(t) + vertical * sign * 0.014 - normal * 0.006,
            lambda t: 0.012 * sin(pi * t),
            cream,
            20,
        )

    def pinna(t, u):
        q = sin(pi * t) ** 0.82
        return local(
            0.008 - 0.071 * t + 0.053 * q * u,
            s * (0.115 + 0.195 * t),
            0.046 + 0.109 * t + 0.073 * q * u + 0.019 * sin(pi * t),
        ) + forward * (0.07 * q * u * u)

    brush.grid("Ear", lambda u, v: pinna(v, 2 * u - 1), 18, 32, horn)
    brush.grid(
        "Ear cup",
        lambda u, v: pinna(0.1 + v * 0.81, (2 * u - 1) * 0.72) + forward * 0.002,
        16,
        28,
        cream,
    )
    for sign in (-1, 1):
        brush.tube(
            "Ear rim",
            lambda t: pinna(max(0, min(1, t)), sign),
            lambda t: 0.011 * sin(pi * t),
            fur,
            18,
        )
# Break the join into the scanned neck with small overlapping locks of
# guard hair. The muzzle and eye margins stay clear of the longer tufts.
umber = material("Rain-dark hair", (0.042, 0.032, 0.026))
silver = material("Grey ruff", (0.172, 0.151, 0.128))
fawn = material("Driftwood", (0.098, 0.082, 0.069))
for i in range(1190):
    a = pelt.uniform(0, 2 * pi)
    x = pelt.uniform(-0.131, 0.342)
    z, w, h = section(x)
    patch = sin(52 * x + sin(a * 5)) * cos(7 * a - 11 * x)
    t = ease((0.187 - x) / 0.203)
    root = face(x, a, -0.005)
    if 0.037 < x < 0.171 and 0.018 < root.z - origin.z < 0.091 and abs(cos(a)) > 0.52:
        continue
    if x > 0.24 and root.z < 1.997:
        continue
    normal = cos(a) * across + sin(a) * up
    tangent = -sin(a) * across + cos(a) * up
    reach = pelt.uniform(0.028, 0.057) + t * pelt.uniform(0.041, 0.113)
    r = pelt.uniform(0.002, 0.008) + t * 0.007
    drift = pelt.uniform(-0.017, 0.017)
    direction = (-forward - up * (0.21 + 1.26 * t)).normalized()

    def lock(u, v):
        mid = (
            root
            + direction * (v * reach)
            + normal * (v * (0.006 + t * 0.025) + 0.007 * sin(v * pi))
            + tangent * (drift * v)
            + up * (0.04 * t * v * (1 - 2 * v))
        )
        return mid + (1 - v) * r * (
            tangent * cos(2 * pi * u) + 0.43 * normal * sin(2 * pi * u)
        )

    pigment = pelt.choice(
        [
            umber,
            fur,
            fawn,
            silver if patch > 0.23 else fur,
            fawn if patch < 0.25 else cream,
        ]
    )
    brush.grid("Matted winter hair", lock, 3, 2, pigment)


def strand(label, curve, radius, mat, segments=3):
    # Triangular section, tapered at both ends. Use the same frame
    # along a strand to prevent flipping near the tip.
    axis = (curve(1) - curve(0)).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def point(u, v):
        a = u * 2 * pi
        return curve(v) + radius(v) * (cos(a) * x + sin(a) * y)

    brush.grid(label, point, 3, segments, mat)


for s in (-1, 1):
    for j in range(28):
        start = local(pelt.uniform(0.32, 0.38), s * 0.064, pelt.uniform(0.043, 0.09))
        delta = V(
            (
                pelt.uniform(-0.035, 0.048),
                s * pelt.uniform(0.025, 0.068),
                pelt.uniform(-0.056, 0.012),
            )
        )
        strand(
            "Whisker",
            lambda t: start + delta * t - up * 0.017 * t * t,
            lambda t: 0.0014 * (1 - t),
            silver,
        )
for s in (-1, 1):
    normal = (0.415 * forward + 0.875 * s * across + 0.25 * up).normalized()
    side = normal.cross(up).normalized() * s
    vertical = side.cross(normal) * s
    center = local(0.108, s * 0.124, 0.057)
    for sign in (-1, 1):
        for i in range(105):
            t = pelt.random()
            length = pelt.uniform(0.024, 0.053)
            r = pelt.uniform(0.002, 0.0055)
            base = (
                center
                + side * (0.101 * (t - 0.5))
                + normal * 0.015
                + vertical
                * (
                    sign * (0.032 * sin(pi * t) + pelt.uniform(0.004, 0.014))
                    - 0.011 * (t - 0.5)
                )
            )
            delta = (-side * 0.8 + sign * vertical * pelt.uniform(0.24, 0.85)) * length
            strand(
                "Brow hair",
                lambda u: base
                + delta * u
                + normal * (0.007 * sin(pi * u) - 0.014 * u * u),
                lambda u: r * (1 - u),
                pelt.choice([umber, fur, fawn, silver if sign == 1 else cream]),
            )
    for j in range(42):
        t = pelt.random()
        root = local(0.005 - 0.07 * t, s * (0.128 + 0.166 * t), 0.044 + 0.109 * t)
        delta = (
            forward * 0.025
            + across * s * pelt.uniform(0.016, 0.061)
            + up * pelt.uniform(-0.024, 0.033)
        )
        strand(
            "Pinna tuft",
            lambda u: root + delta * u - forward * 0.009 * u * u,
            lambda u: 0.005 * (1 - u),
            pelt.choice([fawn, cream, silver]),
        )
# A tapered broken blaze on the bridge and shorter fur across the forehead.
for i in range(530):
    x = pelt.uniform(-0.065, 0.351)
    spread = 0.44 - 0.19 * ease((x - 0.03) / 0.17) + 0.09 * sin(41 * x)
    a = 0.5 * pi + pelt.uniform(-1.06, 1.06)
    offset = abs(a - 0.5 * pi)
    root = face(x, a, -0.001)
    n = cos(a) * across + sin(a) * up
    width = pelt.uniform(0.0016, 0.0044)
    pigment = pelt.choice(
        [silver, cream, fawn] if offset < spread else [umber, fawn, fur]
    )
    end = face(x - pelt.uniform(0.015, 0.049), a + 0.037 * sin(a * 4), 0.004)
    strand(
        "Winter blaze",
        lambda t: root.lerp(end, t) + n * 0.005 * sin(t * pi),
        lambda t: width * sin(t * pi),
        pigment,
    )
for s in (-1, 1):
    for i in range(16):
        t = i / 15
        start = local(0.272 + 0.024 * t, s * (0.073 - 0.008 * t), 0.021 - 0.015 * t)
        strand(
            "Lower lip",
            lambda u: start
            + forward * (0.087 * u)
            + up * (0.021 * u)
            - across * s * (0.014 * u * u),
            lambda u: 0.0024 * sin(pi * u),
            cream,
        )
strand(
    "Nasal groove",
    lambda t: local(0.432 - 0.016 * t * t, 0, 0.094 - 0.046 * t),
    lambda t: 0.003 * sin(t * pi),
    dark,
    9,
)


# Overlap the bright, stretched neck pixels with a wet ruff. Root each
# lock at a surface sample, inheriting that point's skeletal weights so
# it cannot detach during the crown sweep.
def ruff():
    verts, faces, weights, slots = [], [], [], []
    mats = [umber, fur, fawn, silver, cream]
    for v in body.data.vertices:
        x, y, z = v.co
        if not (1.065 < z < 1.94 and x > 0.37 and (x > 0.635 or z < 1.57)):
            continue
        if v.normal.x < 0.13 or pelt.random() > 0.24:
            continue
        anchor = v.co.copy()
        sway = pelt.uniform(-0.046, 0.046)
        length = pelt.uniform(0.076, 0.235)
        r = pelt.uniform(0.009, 0.028)
        tone = pelt.choice([0, 1, 2, 2, 3, 4])
        influence = [
            (body.vertex_groups[g.group].name, g.weight)
            for g in v.groups
            if g.weight > 0.001
        ]
        if not influence:
            continue
        base = len(verts)
        for row in range(3):
            t = row / 2
            size = r * (1 - t**1.3)
            pos = anchor + V(
                (
                    -0.012 + 0.045 * sin(pi * t) + 0.021 * t,
                    sway * t + 0.009 * sin(6 * t),
                    -length * t,
                )
            )
            for col in range(3):
                a = 2 * pi * col / 3
                verts.append(
                    pos + V((0.46 * size * cos(a), size * sin(a), 0.17 * size * cos(a)))
                )
                if row:
                    j = base + 3 * row + col
                    k = base + 3 * row + (col + 1) % 3
                    faces.append((j - 3, j, k, k - 3))
                    slots.append(tone)
        weights.append((base, influence))
    mesh = bpy.data.meshes.new("Neck hackles")
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = rig
    obj.modifiers.new("Follow throat", "ARMATURE").object = rig
    for mat in mats:
        mesh.materials.append(mat)
    for f, slot in zip(mesh.polygons, slots):
        f.material_index = slot
        f.use_smooth = True
    for base, items in weights:
        for joint, w in items:
            group = obj.vertex_groups.get(joint) or obj.vertex_groups.new(name=joint)
            group.add(list(range(base, base + 9)), w, "REPLACE")
    print("Ruff locks", len(weights))


ruff()
for i in range(56):
    root = V((rng.uniform(0.71, 0.826), rng.uniform(0.094, 0.239), 1.954))
    fall = rng.uniform(0.094, 0.31)
    brush.tube(
        "Wet chin fringe",
        lambda t: root
        + V((0.012 * sin(t * 7 + i) - 0.025 * t, 0.009 * cos(7 * t + i), -fall * t)),
        lambda t: 0.008 * (1 - t),
        rng.choice([horn, lichen, ridge]),
        12,
    )
finish(body, rig, None)

# In-place combat actions. Positive pitch lowers the muzzle toward +X.
from mathutils import Quaternion
from math import radians, sqrt

scene = bpy.context.scene
scene.render.fps = 24
rig.animation_data_create()
pose = rig.pose.bones


def turn(name, pitch=0, yaw=0, roll=0, dip=0, curve=0, parent=None):
    b = pose[name]
    r = b.bone.matrix_local.to_quaternion()
    delta = (
        Quaternion((0, 0, 1), radians(yaw))
        @ Quaternion((0, 1, 0), radians(pitch))
        @ Quaternion((1, 0, 0), radians(roll))
    )
    if dip or curve:
        adjust = Quaternion((0, 0, 1), radians(curve)) @ Quaternion(
            (0, 1, 0), radians(dip)
        )
        if parent is not None:
            # Keep the pitch in the plane of travel through the yaw of the neck.
            adjust = parent.inverted() @ adjust @ parent
        delta = adjust @ delta
    b.rotation_mode = "QUATERNION"
    b.rotation_quaternion = r.inverted() @ delta @ r
    b.keyframe_insert("rotation_quaternion", frame=frame)
    return delta


def stride(name, offset, sink):
    # Solve the knee on the intersection circle of the thigh and shank.
    a, k, h, _ = map(V, legs[name])
    u, v = k - a, h - k
    target = h + offset + V((0, 0, sink)) - a
    d = target.length
    axis = target.normalized()
    along = (u.length_squared - v.length_squared + d * d) / (2 * d)
    bend = V((-1 if name.startswith("Hind") else 1, 0, 0))
    normal = (bend - axis * axis.dot(bend)).normalized()
    joint = axis * along + normal * sqrt(max(0, u.length_squared - along * along))
    upper = u.rotation_difference(joint)
    lower = v.rotation_difference(target - joint)
    for suffix, q in [
        ("", upper),
        (".Lower", upper.inverted() @ lower),
        (".Foot", lower.inverted()),
    ]:
        b = pose[name + suffix]
        r = b.bone.matrix_local.to_quaternion()
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = r.inverted() @ q @ r
        b.keyframe_insert("rotation_quaternion", frame=frame)


for action, frames in [
    ("Idle", 72),
    ("Attack", 42),
    ("Hit", 15),
    ("Move", 24),
    ("Victory", 36),
    ("Yield", 30),
]:
    clip = bpy.data.actions.new(action)
    clip.use_fake_user = True
    rig.animation_data.action = clip
    for frame in range(frames + 1):
        t = frame / frames
        phase = t * 2 * pi

        def ramp(a, b):
            return ease((t - a) / (b - a))

        sink = 0
        if action == "Idle":
            turn("Neck", 2 * sin(phase), 2 * sin(phase))
            turn("Head", -2.8 * sin(phase), 4 * sin(phase * 2), 1 - cos(phase))
            turn("Tail", 0, 9 * sin(phase * 2))
        elif action == "Attack":
            # Counterturn before the long beam cuts through. The skull follows
            # through four frames later than the neck.
            ready = ramp(0, 0.4) - ramp(0.42, 0.64)
            strike = ramp(0.4, 0.62) - ramp(0.71, 1)
            sweep = ramp(0.45, 0.71) - ramp(0.72, 1)
            # Lower the long tine into the occupied space on contact at 28.
            keys = [
                (21, 0, 0),
                (23, 0.27, 5),
                (25, 0.54, 6),
                (26, 0.75, 5),
                (27, 0.91, 2),
                (28, 1, 0),
                (29, 0.94, 1),
                (30, 0.82, 2),
                (31, 0.72, 3),
                (33, 0.38, 2),
                (36, 0, 0),
            ]
            dip = offset_yaw = 0
            for (a, x, y), (b, u, v) in zip(keys, keys[1:]):
                if a <= frame <= b:
                    w = (frame - a) / (b - a)
                    dip = x + (u - x) * w
                    offset_yaw = y + (v - y) * w
                    break
            neck_turn = turn(
                "Neck",
                -9 * ready + 46 * strike,
                -18 * ready + 39 * strike,
                dip=26.4 * dip,
                curve=24.6 * dip + offset_yaw,
            )
            turn(
                "Head",
                -4 * ready - 19 * sweep,
                -11 * ready + 43 * sweep,
                12 * ready - 44 * sweep,
                dip=26.0 * dip,
                curve=-22.0 * dip - offset_yaw,
                parent=neck_turn,
            )
            turn("Tail", -11 * strike, 29 * ready - 20 * sweep)
            sink = 0.113 * strike
        elif action == "Hit":
            recoil = ramp(0, 0.21) - ramp(0.22, 1)
            lag = ramp(0.08, 0.34) - ramp(0.37, 0.94)
            turn("Neck", -16 * recoil, 13 * recoil)
            turn("Head", 11 * lag, -26 * lag, -15 * lag)
            turn("Tail", 0, -24 * lag)
            sink = 0.052 * lag
        elif action == "Move":
            sink = 0.038 + 0.03 * cos(phase * 2)
            turn("Neck", 4 * sin(phase * 2))
            turn("Head", -3 * sin(phase * 2 - 0.7), 3 * cos(phase))
            turn("Tail", 0, 21 * sin(phase))
        elif action == "Victory":
            lift = ramp(0.23, 0.56) - 0.46 * ramp(0.7, 1)
            shake = sin(phase * 3) * sin(pi * t) ** 2
            turn("Neck", 8 * ramp(0, 0.23) - 22 * lift, 8 * shake)
            turn("Head", -10 * lift, 14 * shake, 8 * shake)
            turn("Tail", 0, 25 * shake)
        else:
            drop = ramp(0.11, 0.77)
            sink = 0.235 * drop
            turn("Neck", 47 * drop - 7 * ramp(0.79, 1), -10 * drop)
            turn("Head", 32 * ramp(0.28, 0.9), -9 * drop, 23 * drop)
            turn("Tail", 14 * drop)
        root = pose["Root"]
        root.location = root.bone.matrix_local.to_quaternion().inverted() @ V(
            (0, 0, -sink)
        )
        root.keyframe_insert("location", frame=frame)
        for name in legs:
            offset = V((0, 0, 0))
            if action == "Move":
                phase_leg = phase + (pi if name in ("Fore.1", "Hind.-1") else 0)
                offset = V(
                    (-0.145 * cos(phase_leg), 0, 0.124 * max(0, sin(phase_leg)) ** 2)
                )
            stride(name, offset, sink)
rig.animation_data.action = None
for b in pose:
    b.matrix_basis.identity()
target = Path(sys.argv[-1])
if target.suffix == ".glb":
    target.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_animation_mode="ACTIONS",
        export_frame_range=False,
        export_force_sampling=True,
        export_negative_frame="SLIDE",
    )
