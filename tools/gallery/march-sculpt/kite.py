"""Chimney Kite. Author against the 550-square painting in profile."""

from pathlib import Path
import bpy, sys, random
from math import sin, cos, pi
from mathutils import Vector as V, Quaternion as Q

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from stride import record

o = bpy.data.objects["geometry_0"]
assert len(o.data.vertices) == 20050
rig = o.find_armature()
brush = portrait(rig)
o.data = bpy.data.meshes.new("Kite")
o.vertex_groups.clear()
rng = random.Random(304)
art = paint(
    "Chimney soot", Path(bpy.data.filepath).parent / "march-concepts/chimney_kite.webp"
)
coal = material("Coal", (0.014, 0.011, 0.011))
slate = material("Slate", (0.05, 0.046, 0.049))
horn = material("Horn", (0.103, 0.073, 0.048))
glint = material("Sky", (0.82, 0.78, 0.63))
amber = material("Bronze", (0.37, 0.159, 0.036))
ash = material("Ash", (0.21, 0.18, 0.16))
X, Y, Z = [V(a) for a in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]]


def P(x, z, y=0):
    return V((x - 290, y, 546 - z)) / 455


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    bones.remove(b)


def fit(name, a, b, parent="Root"):
    bone = bones.new(name)
    bone.head = P(*a)
    bone.tail = P(*b)
    if parent:
        bone.parent = bones[parent]


fit("Root", (193, 158), (153, 100), None)
fit("Head", (122, 67), (149, 28))
fit("Jaw", (145, 37), (202, 38), "Head")
fit("Tail", (238, 218), (296, 290))
for s in [-1, 1]:
    k = str(s)
    fit("Wing." + k, (161, 117, 43 * s), (227, 176, 58 * s))
    fit("Wrist." + k, (227, 176, 58 * s), (329, 310, 44 * s), "Wing." + k)
    fit("Leg." + k, (187 + 22 * s, 213, 23 * s), (158 + 22 * s, 277, 25 * s))
    fit("Fork." + k, (297, 292, 14 * s), (391, 436, 54 * s), "Tail")
bpy.ops.object.mode_set(mode="OBJECT")


def painted(obj, lookup):
    uv(obj, lambda i: (lookup(i)[0] / 550, 1 - lookup(i)[1] / 550))


def oval(c, r, mat=art, angle=0):
    def point(u, v):
        d = V(
            (
                r[0] * cos(2 * pi * u) * sin(pi * v),
                r[1] * sin(2 * pi * u) * sin(pi * v),
                -r[2] * cos(pi * v),
            )
        )
        return P(*c) + Q(Y, angle) @ d / 455

    obj = brush.grid("Contour", point, 40, 20, mat)
    if mat == art:
        painted(
            obj,
            lambda i: (
                c[0] + 0.68 * (290 + 455 * obj.data.vertices[i].co.x - c[0]),
                c[1] + 0.68 * (546 - 455 * obj.data.vertices[i].co.z - c[1]),
            ),
        )


def tube(a, b, c, width, mat, end=0.03):
    a, b, c = map(lambda p: P(*p), (a, b, c))
    brush.tube(
        "Arc",
        lambda u: a.lerp(b, u).lerp(b.lerp(c, u), u),
        lambda u: width * (1 - (1 - end) * u) / 455,
        mat,
        12,
    )


brush.bone = "Root"
oval((185, 156), (114, 54, 65), art, 0.77)
oval((129, 101), (31, 32, 62), art, -0.15)
brush.bone = "Head"
oval((129, 41), (34, 26, 21), art, -0.48)
oval((121, 60), (24, 23, 26))
tube((150, 28), (197, 0), (209, 26), 9, slate)
tube((156, 24), (194, 3), (208, 23), 2, horn)
brush.bone = "Jaw"
tube((146, 41), (177, 30), (205, 40), 6, horn)
tube((146, 38), (176, 31), (205, 40), 3, coal)
for s in [-1, 1]:
    brush.bone = "Head"
    for y, r, mat in [
        (22, 8, coal),
        (25, 5.3, amber),
        (26, 4.35, coal),
        (28, 1.55, glint),
    ]:
        oval(
            (140 + (2 if mat == glint else 0), 30 - (2 if mat == glint else 0), y * s),
            (r, 2.5, r),
            mat,
        )
    tube((125, 27, 22 * s), (141, 16, 22 * s), (155, 26, 16 * s), 3.7, slate)
    oval((167, 20, 6 * s), (4, 1.8, 1.8), coal, -0.35)
    brush.bone = "Leg." + str(s)
    x = 171 + 22 * s
    tube(
        (x + 16, 208, 23 * s),
        (x + 22, 228, 24 * s),
        (x - 13, 278, 25 * s),
        6,
        coal,
        0.62,
    )
    for j in range(7):
        tube(
            (x + 15 - 3 * j, 237 + 5 * j, 27 * s),
            (x + 11 - 3 * j, 236 + 5 * j, 29 * s),
            (x + 8 - 3 * j, 233 + 5 * j, 27 * s),
            1.45,
            horn,
        )
    for j in [-1, 0, 1, 2]:
        dx = 31 if j == 2 else -36 + 6 * abs(j)
        tip = (x - 13 + dx, 278, 25 * s + (j if j < 2 else 0) * 14)
        tube(
            (x - 13, 277, 25 * s),
            (x - 13 + dx * 0.44, 266, tip[2]),
            tip,
            4.6,
            coal,
            0.55,
        )
        tube(
            tip,
            (tip[0] + 0.19 * dx, 278, tip[2]),
            (tip[0] + 0.22 * dx, 290, tip[2]),
            2.7,
            horn,
        )


# Cambered vanes. Break the edge of each one twice, with a separate rachis.
def feather(a, b, width, offset, swatch, stream=False, normal=None):
    a, b = P(*a), P(*b)
    axis = (b - a).normalized()
    if normal is None:
        normal = Y * s
    side = axis.cross(normal).normalized()
    n = 32 if stream else 14
    cuts = [rng.randrange(4, n - 1) for i in range(2)]

    def path(u):
        return (
            a.lerp(b, u) + offset * (sin(2 * pi * u) if stream else sin(pi * u)) / 455
        )

    def vane(u, v):
        w = 2 * v - 1
        span = width * (0.28 + 0.86 * sin(pi * u) ** 0.67) * (1 - u**5)
        if round(u * n) in cuts and w > 0.5:
            span *= 0.64
        return path(u) + (side * w * span + normal * (1 - w * w) * width * 0.25) / 455

    obj = brush.grid("Vane", vane, n, 6, art)
    x, z, dx, dz = swatch
    painted(
        obj,
        lambda i: (
            x + dx * ((i % (n + 1)) / n) + (i // (n + 1) - 3) * width * 0.49,
            z + dz * ((i % (n + 1)) / n) - (i // (n + 1) - 3) * width * 0.35,
        ),
    )
    brush.tube(
        "Shaft",
        lambda u: path(u) + normal * 0.23 * width * sin(pi * u) / 455,
        lambda u: (1 - u) * width * 0.09 / 455,
        ash if stream else slate,
        10,
    )


for s in [-1, 1]:
    k = str(s)
    brush.bone = "Head"
    for j in range(6):
        feather(
            (138, 21 + 6 * j, 14 * s),
            (82 - 2 * j, 46 + j * 8, 9 * s),
            5,
            Z * 7,
            (133, 23, -28, 24),
        )
    brush.bone = "Root"
    for j in range(10):
        feather(
            (114 + 3 * j, 66 + j * 9, 22 * s),
            (96 + 6 * j, 129 + 9 * j, 24 * s),
            9,
            -X * 11,
            (121, 70, 4, 71),
        )
    for j in range(8):
        feather(
            (123 + 10 * j, 74 + 7 * j, 14 * s),
            (174 + 13 * j, 92 + 9 * j, 26 * s),
            8,
            Z * 9,
            (144, 95, 75, 30),
        )
    brush.bone = "Tail"
    if s == 1:
        oval((267, 247), (68, 29, 27), art, 0.96)
    brush.bone = "Fork." + k
    for j in [-1, 0, 1]:
        feather(
            (279 + 5 * j, 269, 14 * s),
            (452 + 41 * s + 7 * j, 527 + 11 * s - 28 * abs(j), 61 * s + 7 * j),
            13 if not j else 8,
            X * (-39) + Y * 8 * s,
            (303, 311, 11, 94),
            True,
        )
    brush.bone = "Wing." + k
    oval((199, 161, 43 * s), (75, 23, 43), art, 0.72)
    for row in range(4):
        brush.bone = ("Wrist." if row == 0 else "Wing.") + k
        for j in range(9):
            t = j / 8
            x = 191 - 18 * row + 58 * t
            z = 206 - 34 * row - 53 * t + 55 * t * (row / 3) ** 2
            length = (131 if row == 0 else 68) - rng.uniform(0, 19)
            y = 45 + 4 * row + 11 * sin(pi * t) - 15 * t**3
            feather(
                (x, z, y * s),
                (
                    x + length * (0.58 + 0.5 * t),
                    z + length * (1.16 - 0.54 * t),
                    (0.71 * y + 5 * row) * s,
                ),
                11 if row == 0 else 9,
                Y * s * 8 + Z * (9 * t - 2),
                (156 + 46 * t, 107 + 25 * t + 12 * (3 - row), 56, 65),
            )
# Follow the curved mantle across the back so the wings can separate in flight.
brush.bone = "Root"


def mantle(distance, angle, height):
    r = (1 - (distance / 114) ** 2) ** 0.5
    v = Q(Y, 0.77) @ V((distance, 54 * r * sin(angle), 65 * r * cos(angle) + height))
    return (185 + v.x, 156 - v.z, v.y)


for j in range(5):
    for i in range(-3, 4):
        a = (i + 0.24 * (j % 2)) * 0.26
        d = 59 - j * 31
        normal = Q(Y, 0.77) @ V((0, sin(a), cos(a)))
        feather(
            mantle(d, a, 1),
            mantle(min(111, d + 52), a * 1.2, 14),
            10,
            normal * 10,
            (167 + 6 * i, 117 + 6 * i, 41, 51),
            normal=normal,
        )
finish(o, rig, None)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def key(name, q, shift=V((0, 0, 0))):
    record(rig.pose.bones, frame, name, q, shift)


bpy.context.scene.render.fps = 24
rig.animation_data_create()
for action, count in zip(
    ["Idle", "Move", "Attack", "Hit", "Victory", "Yield"], [84, 22, 46, 16, 48, 40]
):
    clip = bpy.data.actions.new(action)
    clip.use_fake_user = True
    rig.animation_data.action = clip
    for frame in range(count + 1):
        t = frame / count
        p = 2 * pi * t

        def ramp(a, b):
            return ease((t - a) / (b - a))

        def beat(name, a, b, c=1, d=2):
            return (ramp(a, b) - ramp(c, d)) if action == name else 0

        idle = action == "Idle"
        fly = action == "Move"
        # Streamers close first. Sweep up, tuck, pitch forward and flare for recovery.
        fold = beat("Attack", 0.02, 0.21, 0.62, 0.78)
        rise = beat("Attack", 0.11, 0.35, 0.39, 0.62)
        dive = beat("Attack", 0.34, 0.55, 0.61, 0.89)
        strike = beat("Attack", 0.41, 0.63, 0.71, 1)
        brake = beat("Attack", 0.58, 0.74, 0.76, 0.99)
        hit = beat("Hit", 0, 0.24, 0.3, 1)
        cry = beat("Victory", 0.06, 0.41, 0.62, 0.99)
        proud = beat("Victory", 0.19, 0.79)
        sag = beat("Yield", 0.05, 0.76)
        look = beat("Idle", 0.17, 0.27, 0.44, 0.62)
        wing = fly + rise + brake + 0.68 * hit + 0.76 * cry
        flap = fly * sin(p) + cry * 0.62 * sin(3 * p) + 0.53 * brake - 0.4 * rise
        tilt = (
            -0.71 * fly
            - 1.69 * dive
            - 0.47 * brake
            + 0.27 * hit
            + 0.18 * cry
            - 0.53 * sag
        )
        height = (
            0.003 * sin(p) * idle
            + 0.048 * fold
            + 0.29 * rise
            - 0.27 * strike
            + 0.12 * brake
            + 0.18 * fly
            - 0.06 * fly * sin(p - 0.65)
            + 0.11 * cry
            + 0.06 * hit
            - 0.465 * sag
        )
        key(
            "Root",
            Q(Y, tilt) @ Q(X, 0.3 * hit - 0.14 * fly * sin(p)),
            Z * height + X * (0.085 * rise - 0.28 * strike + 0.097 * hit),
        )
        key(
            "Head",
            Q(
                Z,
                2.74 * (fly + beat("Attack", 0.025, 0.26, 0.74, 0.98))
                + 0.42 * look
                - 0.19 * hit
                + 0.13 * sin(p) * idle,
            )
            @ Q(
                Y,
                1.02 * fly
                + 0.036 * sin(2 * p) * idle
                + 0.54 * dive
                - 0.23 * cry
                + 0.57 * sag
                + 0.24 * hit,
            ),
        )
        key("Jaw", Q(Y, -0.14 + 0.13 * cry + 0.1 * strike + 0.03 * sin(2 * p)))
        key(
            "Tail",
            Q(
                Y,
                -0.007 * idle * sin(p)
                + 0.18 * fly * sin(p)
                - 0.21 * hit
                - 0.28 * sag
                - 0.28 * cry,
            ),
        )
        for s in [-1, 1]:
            k = str(s)
            key(
                "Leg." + k,
                Q(
                    Y,
                    -0.84 * fly
                    - 0.97 * rise
                    - 0.7 * dive
                    + 0.52 * brake
                    - 0.92 * sag
                    + 0.24 * hit,
                ),
            )
            key(
                "Wing." + k,
                Q(X, s * 1.04 * flap)
                @ Q(Z, s * (1.14 * wing + 0.04 * idle * sin(p) + 0.12 * sag))
                @ Q(Y, -0.75 * wing - 0.18 * flap)
                @ Q(X, s * (0.93 * wing + 0.21 * flap)),
            )
            key(
                "Wrist." + k,
                Q(Z, s * 0.46 * wing)
                @ Q(Y, -0.39 * wing + 0.20 * fly * cos(p) + 0.18 * hit + 0.43 * sag),
            )
            key(
                "Fork." + k,
                Q(X, s * (-0.20 * fold + 0.14 * brake + 0.13 * cry) + 0.021 * sin(p))
                @ Q(
                    Y,
                    s * 0.16 * fold
                    + 0.1 * sin(p) * fly
                    + 0.007 * sin(2 * p) * idle
                    - 0.27 * sag,
                ),
            )
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
target = Path(sys.argv[-1])
if target.suffix == ".glb":
    target.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_animation_mode="ACTIONS",
        export_frame_range=False,
        export_force_sampling=True,
    )
