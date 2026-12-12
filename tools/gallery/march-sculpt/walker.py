"""Standing Stone Walker. Broken slabs held together by a black root system."""

from pathlib import Path
from math import pi, tau, cos, sin
import bpy, sys, random

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from stride import plant
from portrait import portrait, material, finish
from measured import paint, uv

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Standing Stone Walker"]
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 26725
bpy.data.objects.remove(scan, do_unlink=True)
rng = random.Random(1047)
r = rng.uniform
brush = portrait(rig)
stone = paint("Graven grit", folder / "march-concepts/standing_stone_walker.webp")
slate = paint(
    "Shaded shale", folder / "march-back-paintings/standing_stone_walker-rear.webp"
)
char = material("Black birch", (0.024, 0.014, 0.011))
bark = material("Peeled roots", (0.076, 0.044, 0.027))
ochre = material("Amber scale", (0.372, 0.23, 0.038))
sage = material("Crustose lichen", (0.227, 0.239, 0.15))
fissure = material("Split flint", (0.019, 0.013, 0.007))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, a, b, parent):
    j = bones.get(n) or bones.new(n)
    j.use_connect = False
    j.head = a
    j.tail = b
    if parent:
        j.parent = bones[parent]


hip = V((0, 0.018, 0.799))
chest = V((-0.047, 0, 1.401))
joint("Root", hip, hip + Z * 0.129, None)
joint("Spine", hip, chest, "Root")
joint("Head", chest, (0.076, -0.117, 1.771), "Spine")
legs = {}
arms = {}
for s in (-1, 1):
    t = "." + str(s)
    a = V((s * 0.082, 0.014, 0.811))
    k = V((s * 0.138, -0.141, 0.451))
    h = V((s * 0.133, 0.056 + s * 0.064, 0.082))
    legs["Hind" + t] = (a, k, h, h - Y * 0.152)
    joint("Hind" + t, a, k, "Root")
    joint("Hind" + t + ".Lower", k, h, "Hind" + t)
    joint("Hind" + t + ".Foot", h, h - Y * 0.152, "Hind" + t + ".Lower")
    a = V((s * 0.242 - 0.049, 0.006, 1.302 - s * 0.059))
    k = V((s * 0.361 - 0.041, 0.069, 0.992 - s * 0.064))
    h = V((s * 0.398 - 0.047, -0.114, 0.667 - s * 0.055))
    arms[s] = (a, k, h)
    joint("Arm" + t, a, k, "Spine")
    joint("Forearm" + t, k, h, "Arm" + t)
    joint("Hand" + t, h, h - Z * 0.232, "Forearm" + t)
    joint("Digits" + t, h - Z * 0.141, h - Z * 0.3, "Hand" + t)
    joint("Vine" + t, a, a - Z * 0.283, "Arm" + t)
for i in range(12):
    joint("Bramble." + str(i), (0, 0, 0), (0, 0, 0.32), None)
bpy.ops.object.mode_set(mode="OBJECT")


def tendril(line, radius, mat=char, n=17, end=0.0011):
    brush.tube("Rootlet", line, lambda t: radius * (1 - t) ** 1.27 + end, mat, n)


def cord(a, b, rad, twist=1.2, count=5):
    d = b - a
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    for j in range(count):
        phase = tau * j / count

        def coil(t):
            u = phase + tau * t * twist + 0.168 * sin(13 * t + phase)
            return (
                a
                + t * d
                + (x * cos(u) + y * sin(u))
                * rad
                * (0.78 + 0.25 * sin(pi * t) + 0.054 * sin(14 * t))
            )

        tendril(coil, r(0.004, 0.011), char if j % 2 else bark, 27, 0.004)
        for i in range(4):
            t = r(0.07, 0.93)
            p = coil(t)
            delta = (p - a - t * d) * 0.51 - Z * r(0.036, 0.122)
            tendril(lambda u: p + delta * u + X * 0.01 * sin(12 * u), 0.004, char, 10)


def slab(a, b, w, d, patch=(0.519, 0.228), painted=stone, taper=0.73, lichen=7):
    # A shared radial fracture changes direction at the flaked end planes.
    axis = b - a
    u = axis.normalized()
    v = (Y if abs(u.y) < 0.93 else X).cross(u).normalized()
    normal = u.cross(v)
    n = 11
    phase = r(0, 1)
    radii = [r(0.8, 1.16) for i in range(n)]
    rows = [
        (0, 0.06),
        (0.063, 0.69),
        (0.22, 1),
        (0.69, 0.929),
        (0.891, taper),
        (0.982, 0.44 * taper),
        (1, 0.013),
    ]
    points = []
    for t, scale in rows:
        ring = []
        for j in range(n):
            angle = phase + tau * j / n + t * 0.273
            radius = radii[j] * scale * r(0.911, 1.065)
            ring.append(
                a
                + axis * (t + scale * (0.068 * cos(angle) + r(-0.027, 0.027)))
                + radius * (w * v * cos(angle) + d * normal * sin(angle))
            )
        points.append(ring)

    def at(x, y):
        return points[round(y * 6)][round(x * n) % n]

    o = brush.grid("Weathered fracture", at, n, 6, painted)
    for f in o.data.polygons:
        f.use_smooth = False

    # Map the usable centre of the painted face around the stone.
    def register(i):
        p = o.data.vertices[i].co - (a + b) * 0.5
        return patch[0] + 0.279 * p.dot(v) + 0.083 * p.dot(normal), 1 - patch[
            1
        ] + 0.241 * p.dot(u)

    uv(o, register)
    for i in range(lichen):
        f = rng.choice(list(o.data.polygons)[n:-n])
        center = f.center + f.normal * 0.0008
        tangent = f.normal.orthogonal().normalized()
        bit = f.normal.cross(tangent)
        for j in range(4):
            c = center + tangent * r(-0.011, 0.011) + bit * r(-0.01, 0.01)
            size = r(0.0019, 0.008)
            brush.grid(
                "Lichen",
                lambda t, y: c
                + (tangent * cos(tau * t) + bit * sin(tau * t)) * size * y
                + f.normal * (1 - y) * 0.0012,
                6,
                1,
                ochre if i % 3 else sage,
            )
    return o


brush.bone = "Root"
core = slab(V((0, 0, 0.678)), V((0.016, 0.019, 1.059)), 0.156, 0.136, (0.526, 0.375))
brush.bone = "Spine"
slab(hip + Z * 0.122, chest + Z * 0.051, 0.232, 0.158, lichen=22)
slab(
    hip + V((-0.045, -0.052, 0.156)),
    chest + V((-0.026, -0.047, -0.021)),
    0.161,
    0.149,
    (0.492, 0.225),
    slate,
    lichen=12,
)
cord(hip + Z * 0.036, chest, 0.174, 0.857, 6)
brush.bone = "Head"
slab(
    chest - Z * 0.082,
    V((0.112, -0.158, 1.798)),
    0.121,
    0.108,
    (0.55, 0.192),
    taper=0.53,
    lichen=14,
)
slab(
    chest - Z * 0.092,
    chest + V((-0.081, 0.011, 0.194)),
    0.069,
    0.071,
    (0.487, 0.22),
    slate,
)
cord(chest - Z * 0.092, chest + Z * 0.076, 0.109, 0.65, 3)
for s in [-1, 1]:
    t = "." + str(s)
    a, k, h, _ = legs["Hind" + t]
    brush.bone = "Hind" + t
    slab(a + Z * 0.025, k - Z * 0.042, 0.097, 0.093, (0.491, 0.559), slate)
    cord(a, k, 0.092, 0.735, 4)
    brush.bone = "Hind" + t + ".Lower"
    slab(k + Z * 0.034, h + Z * 0.047, 0.075, 0.068, (0.497, 0.537))
    cord(k, h + Z * 0.21, 0.073, 1.12, 4)
    brush.bone = "Hind" + t + ".Foot"
    slab(h - Y * 0.106, h + Z * 0.083, 0.077, 0.06, (0.527, 0.34), slate)
    for j in range(11):
        phase = tau * j / 11
        reach = V((0.103 * cos(phase), 0.202 * sin(phase), 0))
        a0 = h + Z * r(0.037, 0.182)
        end = V((h.x, h.y, 0.0022)) + reach

        def root(u):
            return (
                a0.lerp(end, 1 - (1 - u) ** 2)
                + Z * 0.011 * sin(4 * pi * u) * (1 - u)
                + X * 0.009 * sin(11 * u)
            )

        tendril(root, r(0.008, 0.021), bark if j % 3 else char, 21, 0.00155)
    a, k, h = arms[s]
    brush.bone = "Arm" + t
    slab(a + Z * 0.057, k - Z * 0.037, 0.068, 0.061, (0.482, 0.219), slate)
    slab(
        a + V((-0.074 * s, 0.018, 0.116)),
        a + V((0.107 * s, -0.033, -0.108)),
        0.134 if s < 0 else 0.092,
        0.106,
        (0.529, 0.26),
    )
    cord(a + Z * 0.037, k, 0.061, 0.72, 4)
    brush.bone = "Vine" + t
    for j in range(5):
        d = V((s * r(0.071, 0.173), r(-0.086, 0.086), -r(0.251, 0.496)))
        tendril(
            lambda u: a
            + Z * 0.069
            + d * u
            + X * (s * 0.071 * sin(pi * u) + 0.011 * sin(19 * u + j)),
            r(0.006, 0.013),
            char,
        )
    brush.bone = "Forearm" + t
    slab(k + Z * 0.041, h - Z * 0.017, 0.084, 0.076, (0.51, 0.55), slate)
    cord(k, h, 0.066, 0.97, 4)
    brush.bone = "Hand" + t
    slab(h + Z * 0.044, h - Z * 0.165, 0.066, 0.046, (0.518, 0.235))
    tendril(
        lambda u: h - X * s * 0.078 * u - Z * 0.148 * u - Y * 0.084 * sin(pi * u * 0.7),
        0.023,
        bark,
        14,
        0.008,
    )
    brush.bone = "Digits" + t
    for j in range(4):
        o = h - Z * 0.104 + X * (j - 1.5) * 0.031
        q = o - Z * (0.151 - 0.012 * abs(j - 1)) + Y * (j - 2) * 0.014
        tendril(
            lambda u: o.lerp(q, u) + X * s * 0.022 * sin(pi * u) - Y * 0.082 * u**3,
            0.016,
            char,
            16,
            0.007,
        )
        slab(o + Z * 0.016, o - Z * 0.069, 0.018, 0.021, (0.51, 0.56), slate, lichen=0)
for j in range(12):
    brush.bone = "Bramble." + str(j)
    tip = V((r(-0.104, 0.104), r(-0.225, -0.061), r(0.245, 0.617)))

    def thorn(u):
        return tip * u + Y * 0.067 * sin(pi * u) + X * 0.012 * sin(14 * u)

    tendril(thorn, 0.041, bark, 24)
    for k in range(5):
        p = thorn(0.122 + k * 0.141)
        d = V(((-1) ** k * r(0.04, 0.09), -0.035, 0.108))
        tendril(lambda u: p + d * u + X * 0.009 * sin(9 * u), 0.012, char, 10)
finish(core, rig, None)
for v in core.data.vertices:
    if core.vertex_groups[v.groups[0].group].name.startswith("Bramble."):
        v.co.z = max(0, v.co.z)

counts = dict(Idle=120, Move=48, Attack=80, Hit=24, Victory=96, Yield=72)


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    step = name == "Move"
    brace = beat("Attack", 0.007, 0.274, 0.345, 0.47)
    fall = beat("Attack", 0.313, 0.467, 0.646, 0.982)
    shake = beat("Attack", 0.496, 0.55, 0.57, 0.768)
    hit = beat("Hit", 0.01, 0.24, 0.328, 0.986)
    raise_up = beat("Victory", 0.087, 0.52, 0.78, 0.988)
    kneel = beat("Yield", 0.04, 0.94)
    shift = (
        X * (0.013 * idle + 0.047 * step * cos(p) - 0.066 * brace)
        + Z
        * (
            -0.018
            - 0.046 * brace
            - 0.25462 * fall
            - 0.19 * kneel
            - 0.038 * hit
            - 0.058 * step * sin(p) ** 2
        )
        + Y * (0.083 * brace - 0.156 * fall + 0.058 * hit)
    )
    key("Root", Q(), shift)
    pitch = (
        0.036 * idle
        + 0.102 * step * sin(p)
        - 0.207 * brace
        + 0.963 * fall
        - 0.162 * hit
        + 0.464 * kneel
        - 0.126 * raise_up
    )
    key(
        "Spine",
        Q(X, pitch) @ Q(Y, -0.25 * brace - 0.1283 * fall + 0.197 * hit + 0.061 * idle),
    )
    key(
        "Head",
        Q(
            X,
            0.066 * idle
            + 0.056 * step * sin(p - 0.7)
            + 0.127 * brace
            - 0.238 * fall
            + 0.194 * shake
            - 0.379 * hit
            - 0.331 * raise_up
            + 0.438 * kneel,
        )
        @ Q(Z, 0.155 * idle + 0.483 * raise_up * sin(p)),
    )
    for s in [-1, 1]:
        suffix = "." + str(s)
        phase = p + (pi if s < 0 else 0)
        delta = Y * (0.126 * cos(phase) * step) + Z * (
            0.119 * step * max(0, sin(phase)) ** 2
        )
        plant(legs, key, "Hind" + suffix, delta - shift)
        key(
            "Arm" + suffix,
            Q(
                X,
                0.04 * idle
                - 0.221 * step * cos(phase)
                - 0.8 * brace
                - 0.584 * fall
                + 0.254 * hit,
            )
            @ Q(
                Y,
                -s * (0.076 * idle + 0.341 * brace + 1.823 * raise_up + 0.321 * kneel),
            ),
        )
        key(
            "Forearm" + suffix,
            Q(
                X,
                -0.096 * idle
                - 0.528 * brace
                - 0.398 * fall
                - 0.155 * hit
                - 0.221 * raise_up
                + 0.117 * kneel,
            ),
        )
        key(
            "Hand" + suffix,
            Q(
                X,
                0.093 * idle
                + 0.047 * step * sin(phase)
                - 0.25 * brace
                - 0.168 * fall
                + 0.216 * hit
                - 0.182 * kneel,
            ),
        )
        key(
            "Digits" + suffix,
            Q(
                X,
                -0.116 * idle
                - 0.437 * brace
                - 0.223 * fall
                - 0.662 * hit
                - 0.511 * raise_up,
            ),
        )
        key(
            "Vine" + suffix,
            Q(
                X,
                0.135 * idle
                + 0.331 * step * sin(phase)
                - 0.192 * brace
                + 0.45 * shake
                + 0.107 * hit
                - 0.248 * kneel,
            ),
        )
    for j in range(12):
        n = "Bramble." + str(j)
        onset = (38 + 1.13 * (j // 2)) / 80
        amount = beat(
            "Attack", onset, onset + 0.05, 0.67 + 0.006 * j, 0.844 + 0.007 * j
        )
        key(
            n,
            Q(),
            V(
                (
                    (-1) ** j * (0.138 + 0.063 * sin(j * 7)),
                    -0.485 - 0.189 * (j // 2),
                    0.001,
                )
            ),
        )
        b = rig.pose.bones[n]
        b.scale = (0.0001 + 0.9999 * amount,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
