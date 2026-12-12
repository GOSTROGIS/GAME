"""blender -b restored/alma_tern.blend -P alma.py -- submissions/alma_tern/model.glb"""

import bpy, math, random, sys
from mathutils import Matrix, Vector
from math import sin, cos, pi

o = bpy.data.objects["Measured portrait facial musculature"]
m = o.data
assert len(m.vertices) == 31126 and len(m.polygons) > 0
rig = o.find_armature()
pivot = Vector((0.055, 0, 1.58))
right = Vector((0.96, 0.28, 0))
front = Vector((0.28, -0.96, 0))
up = Vector((0, 0, 1))
turn = Matrix.Rotation(0.22, 3, right)
for v in m.vertices:
    p = v.co - pivot
    # Seat the free hand on the belt, easing back toward the elbow.
    if 579 <= v.index < 647 or 29601 <= v.index < 29945:
        t = min(1, max(0, (1.25 - v.co.z) / 0.12))
        v.co.y += 0.116 * t
        v.co.x -= 0.039 * t
    if v.index >= 31013:
        t = max(0, min(1, (v.co.z - 1.43) / 0.09))
        v.co.y = v.co.y * 1.55 - 0.014 * t
        v.co.x = 0.055 + (v.co.x - 0.055) * 1.12
        v.co.z += 0.022 * t
    elif any(g.group == 8 and g.weight > 0.5 for g in v.groups):
        p -= front * max(0, p.dot(front) - 0.059) * min(0.32, max(0, -p.z * 6))
        v.co = pivot + turn @ p
m.update()
# The painted neck is narrow in side view. Give the throat a rounded transition.
m.materials[13] = bpy.data.materials["Tinted finger skin"]


from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

brush = portrait(rig)
grid, tube, skin = brush.grid, brush.tube, brush.skin
brush.eyes(m)
import bmesh

bm = bmesh.new()
bm.from_mesh(m)
bmesh.ops.delete(
    bm,
    geom=[
        v
        for v in bm.verts
        if 4671 <= v.index < 28827 or 29401 <= v.index < 29601 or 567 <= v.index < 579
    ],
    context="VERTS",
)
bm.to_mesh(m)
bm.free()
hair = [
    material("Chestnut " + str(i), tuple(x * k for x in (0.023, 0.008, 0.004)))
    for i, k in enumerate((0.38, 0.65, 0.93, 1.5, 2.1))
]
rng = random.Random(316)


def local(x, y, z):
    return pivot + turn @ (right * x + front * y + up * z)


def cap(t, v):
    a = 2 * pi * t
    b = v * (1.62 - 0.78 * cos(a) - 0.018 * cos(3 * a))
    return local(
        0.076 * sin(a) * sin(b), 0.078 * cos(a) * sin(b) - 0.003, 0.093 * cos(b) + 0.011
    )


grid("Swept crown", cap, 64, 24, hair[0])


def bun(t, v):
    a, b = 2 * pi * t, pi * v
    return local(
        0.068 * cos(a) * sin(b) - 0.014,
        0.055 * sin(a) * sin(b) - 0.073,
        0.056 * cos(b) + 0.045,
    )


grid("Pinned knot", bun, 44, 22, hair[1])
# Sweep the waves away from a short, off-centre part. Vary the paths
# around each temple together so neighboring strands follow the comb.
for side in (-1, 1):
    for j in range(46):
        v = (j + 0.5) / 46
        phase = rng.uniform(0, 2 * pi)

        def sweep(u):
            a = (
                side * (0.008 + 0.47 * u)
                + 0.029 * (1 - u)
                + 0.008 * sin(15 * u + 4 * v) * sin(pi * u)
            )
            q = 0.064 + 0.906 * v + 0.055 * sin(13 * u + v * 4) * sin(pi * u)
            return cap(a, q) + turn @ up * (
                0.002 + 0.006 * sin(9 * u + phase) * sin(pi * u)
            )

        tube(
            "Combed wave",
            sweep,
            lambda t: 0.00018 + (0.0034 + 0.0018 * v) * sin(pi * t) ** 0.45,
            rng.choice(hair[:4]),
            42,
        )
        for k in range(3):

            def thread(t):
                return sweep(t) + turn @ (
                    up * (0.0044 + 0.001 * sin(t * 14 + k)) + right * 0.0019 * (k - 1)
                )

            tube(
                "Chestnut highlight",
                thread,
                lambda t: 0.00065 * sin(pi * t) ** 0.4,
                rng.choice(hair),
                32,
            )
# Twist from the crown around the coil with no exposed patch at the nape.
for i in range(92):
    t = i / 92
    rev = rng.uniform(0.35, 0.42)
    tube(
        "Coil",
        lambda u: bun(t + u * rev + 0.018 * sin(9 * u + 5 * t), u),
        lambda u: 0.0003 + 0.0052 * sin(pi * u) ** 0.72,
        rng.choice(hair),
        32,
    )
for side in (-1, 1):
    for j in range(15):
        a = rng.uniform(0, 6.28)

        def curl(u):
            return local(
                side
                * (
                    0.045 + 0.011 * sin(15 * u + a) + 0.0014 * j + 0.024 * sin(2.45 * u)
                ),
                0.041 - 0.049 * u + 0.009 * cos(13 * u + a),
                0.076 - u * (0.104 + 0.0037 * j) + 0.006 * sin(15 * u + a),
            )

        tube(
            "Loose tendril",
            curl,
            lambda u: 0.0028 * (1 - u) ** 0.75 * min(1, u * 9) + 0.00004,
            rng.choice(hair),
            46,
        )
    for j in range(18):
        a = rng.uniform(0, 6.28)

        def nape(u):
            return local(
                side * (0.054 + 0.011 * sin(17 * u + a) + 0.007 * cos(a + 3 * u)),
                -0.047 + 0.013 * cos(17 * u + a),
                0.016 - (0.093 + 0.002 * j) * u,
            )

        tube(
            "Nape curl",
            nape,
            lambda u: 0.003 * (1 - u) ** 0.6 * min(1, u * 6) + 0.00005,
            rng.choice(hair[:4]),
            31,
        )
# Fine flyaways break the rolled outline and cover the hairline.
for side in (-1, 1):
    for j in range(38):
        a = rng.uniform(-0.45, 0.45)
        drift = rng.uniform(0.78, 1.3)

        def wisp(t):
            angle = side * (0.63 + t * 1.42 + a * 0.49)
            return local(
                0.079 * sin(angle),
                0.079 * cos(angle) - 0.009,
                0.074 - 0.086 * t * drift + 0.009 * sin(16 * t + 11 * a),
            )

        tube(
            "Fine loose wave",
            wisp,
            lambda t: 0.0015 * sin(t * pi) ** 0.45,
            rng.choice(hair),
            36,
        )
for side in [-1, 1]:

    def ear(u):
        a = u * pi * 1.85
        return local(
            side * (0.069 + 0.004 * sin(a)),
            0.021 + 0.009 * cos(a),
            -0.009 + 0.014 * sin(a),
        )

    tube("Helix", ear, lambda u: 0.002 + 0.001 * sin(pi * u), skin)
# Each finger follows its own phalanx around the sloping peel shaft.
for j, joint in enumerate(["Index", "Middle", "Ring", "Little"]):
    brush.bone = joint + ".-1"

    def finger(u):
        a = -2.92 + u * (4.13 - 0.17 * j)
        z = 1.406 - 0.0157 * j - 0.004 * u
        return Vector(
            (
                -0.255 + 0.05 * (z - 1.4) + 0.022 * cos(a),
                -0.254 + 0.06 * (z - 1.4) + 0.022 * sin(a),
                z,
            )
        )

    tube(
        joint,
        finger,
        lambda u: (0.0088 - 0.00048 * j)
        * (1 - 0.23 * u)
        * min(1, math.sqrt(max(0, 12 * (1 - u)))),
        skin,
    )
brush.bone = "Thumb.-1"


def thumb(u):
    a = 3.18 - u * 2.85
    return Vector(
        (
            -0.255 + 0.023 * cos(a),
            -0.254 + 0.023 * sin(a),
            1.382 + 0.035 * sin(u * 2.15),
        )
    )


tube(
    "Opposing thumb",
    thumb,
    lambda u: 0.011 * (1 - 0.25 * u) * min(1, math.sqrt(max(0, 10 * (1 - u)))),
    skin,
)
brush.bone = "Hand.-1"
grid(
    "Thenar pad",
    lambda u, v: Vector(
        (
            -0.282 + 0.016 * cos(2 * pi * u) * sin(pi * v),
            -0.255 + 0.026 * sin(2 * pi * u) * sin(pi * v),
            1.382 + 0.036 * cos(pi * v),
        )
    ),
    24,
    16,
    skin,
)
finish(o, rig, Path(sys.argv[-1]).resolve() if "--" in sys.argv else None)
