"""Blender 4.3.2. Restore alma_tern.blend in the same studio for the shared 468-point topology."""

import bpy, bmesh, sys, math, random, json
from mathutils import Vector, Matrix
from math import pi, sin, cos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from portrait import material, portrait, finish

file = Path(bpy.data.filepath)
actor = file.stem
folder = file.parent
mira = actor == "mira_croft"
assert mira or actor == "fenn_kiver"
o = bpy.data.objects["geometry_0"]
rig = o.find_armature()
brush = portrait(rig)
rng = random.Random(348 if mira else 628)


from measured import paint, uv, fit_face

concept = paint("Portrait", folder / "march-concepts" / (actor + ".webp"))
reverse = paint("Rear", folder / "march-back-paintings" / (actor + "-rear.webp"))


for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != o:
        bpy.data.objects.remove(obj, do_unlink=True)
bm = bmesh.new()
bm.from_mesh(o.data)
bmesh.ops.delete(
    bm,
    geom=[
        v
        for v in bm.verts
        if v.co.z > (1.427 if mira else 1.488)
        or (mira and v.co.x > 0.19 and v.co.z > 1.355)
        or (not mira and v.co.x < -0.231 and v.co.z > 1.421)
    ],
    context="VERTS",
)
for v in bm.verts:
    if v.co.y > 0:
        v.co.y *= 0.69 if mira else 0.80
    if mira and v.co.x < -0.19 and v.co.z < 1.115 and v.co.y < -0.441:
        v.co.y = -0.441 + (v.co.y + 0.441) * 0.44
bm.to_mesh(o.data)
bm.free()
pivot = Vector((-0.045, -0.122, 1.603) if mira else (-0.015, 0.032, 1.626))
yaw = 0.25 if mira else 0.49
local, right, forward, up, verts, skin = fit_face(
    folder,
    actor,
    rig,
    brush,
    concept,
    pivot,
    yaw,
    0.35 if mira else 0.215,
    1.88 if mira else 2.62,
    not mira,
    0.48 if mira else 0.57,
    0.0032 if mira else 0.0037,
)
linen = material("Faded madder", (0.145, 0.035, 0.018))
soot = material("Charcoal", (0.023, 0.015, 0.013))
hair = [
    material(
        "Curls" + str(i),
        tuple(k * x for x in ((0.17, 0.12, 0.095) if mira else (0.023, 0.014, 0.009))),
    )
    for i, k in enumerate([0.48, 0.68, 0.9, 1.25, 1.56])
]


def ellipsoid(p, r, mat):
    return brush.grid(
        "Form",
        lambda t, v: p
        + right * (r[0] * sin(pi * v) * cos(2 * pi * t))
        + forward * (r[1] * sin(pi * v) * sin(2 * pi * t))
        + up * r[2] * cos(pi * v),
        36,
        22,
        mat,
    )


ellipsoid(local(0, -0.023, 0.018), (0.079, 0.079, 0.114), hair[1])
ellipsoid(local(0, 0.006, -0.024), (0.073, 0.054, 0.077), skin)
brush.bone = "Spine"
ellipsoid(local(0, -0.019, -0.145), (0.064, 0.076, 0.151), skin)
brush.bone = "Head"
for side in [-1, 1]:
    for j in range(19):
        phase = rng.uniform(0, 2 * pi)
        length = rng.uniform(0.075, 0.154)

        def curl(u):
            angle = side * (0.55 + j * 0.126 + 0.108 * sin(15 * u + phase))
            return local(
                ((0.074 if mira else 0.084) + 0.006 * sin(10 * u + phase)) * sin(angle),
                0.083 * cos(angle) - 0.009,
                0.075 - length * u + 0.007 * sin(17 * u + phase),
            )

        brush.tube(
            "Lock", curl, lambda t: 0.001 + 0.009 * (1 - t * t), rng.choice(hair), 32
        )
if mira:

    def kerchief(t, v):
        a = 2 * pi * t
        b = v * (1.78 - 0.91 * cos(a))
        return local(
            0.107 * sin(a) * sin(b),
            0.119 * cos(a) * sin(b) - 0.016,
            0.126 * cos(b) + 0.02 + 0.005 * sin(a * 9),
        )

    cap = brush.grid("Knotted kerchief", kerchief, 76, 26, reverse)
    uv(
        cap,
        lambda i: (
            0.486 + 0.052 * sin(i % 77 / 76 * pi * 2),
            0.96 - 0.077 * (i // 77) / 26,
        ),
    )
    brush.tube("Bound edge", lambda t: kerchief(t, 1), lambda t: 0.007, linen, 80)
    ellipsoid(local(-0.039, -0.129, -0.006), (0.051, 0.043, 0.038), linen)
else:
    crown = ellipsoid(local(0, 0, 0.087), (0.119, 0.118, 0.057), reverse)
    uv(
        crown,
        lambda i: (
            0.482 + 0.048 * sin(i % 37 / 36 * 2 * pi),
            0.976 - 0.041 * (i // 37) / 22,
        ),
    )
    peak = ellipsoid(local(0, 0.064, 0.067), (0.104, 0.078, 0.008), soot)
    for part in [crown, peak]:
        for vert in part.data.vertices:
            vert.co.z += 0.17 * (vert.co.x - pivot.x) + 0.012
    for s in [-1, 1]:
        p = verts[0]
        for k in range(8):
            brush.tube(
                "Moustache",
                lambda u: p
                + right * (s * u * 0.036)
                + forward * (0.004 - 0.026 * u)
                + up * (0.008 - u * 0.013 + k * 0.0008),
                lambda u: 0.0022 * (1 - u) + 0.0004,
                hair[k % 4],
                14,
            )
brush.bone = "Spine"
for j in range(4):

    def wrap(t, v):
        a = t * 2 * pi
        b = v * 2 * pi
        w = (0.203 if mira else 0.171) - j * 0.026 + 0.031 * cos(b)
        return local(
            w * sin(a),
            w * 0.88 * cos(a) - 0.066,
            (-0.188 if mira else -0.146)
            + j * 0.029
            + 0.027 * sin(b)
            + 0.017 * sin(3 * a + j)
            - 0.027 * cos(a),
        )

    c = brush.grid("Neck wrap", wrap, 92, 14, reverse)
    uv(
        c,
        lambda i: (
            0.426 + 0.045 * sin(i % 93 / 92 * 2 * pi),
            (0.732 if mira else 0.746) + j * 0.009 - 0.02 * (i // 93) / 14,
        ),
    )
    if not mira:
        c.data.materials[0] = material(
            "Coal dust " + str(j),
            (0.038 + 0.005 * j, 0.028 + 0.004 * j, 0.023 + 0.002 * j),
        )
# Fit the hand pivot to the recovered wrist, independently of the torso.
wrist = Vector((-0.324, -0.476, 1.046) if mira else (-0.187, -0.12, 1.332))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["Head"].head = pivot - Vector((0, 0, 0.094))
bones["Head"].tail = pivot + Vector((0, 0, 0.103))
bones["Hand.-1"].head = wrist
bones["Hand.-1"].tail = wrist + Vector((-0.014, -0.084, 0.016))
bpy.ops.object.mode_set(mode="OBJECT")
brush.bone = "Hand.-1"
palm = material("Warm palm", (0.295, 0.14, 0.088))
oak = material("Oiled oak", (0.091, 0.043, 0.015))
brass = material("Burnished brass", (0.38, 0.174, 0.045))
brass.metallic = 0.72
if mira:
    p = wrist + Vector((-0.003, -0.047, -0.007))
    ellipsoid(p, (0.049, 0.077, 0.022), palm)
    for i in range(4):

        def finger(t):
            return p + Vector(
                (
                    (i - 1.5) * (0.019 + 0.009 * t),
                    -0.044 - (0.066 - 0.011 * abs(i - 1.4)) * t,
                    0.019 * t**2 - 0.006 * sin(pi * t),
                )
            )

        brush.tube(
            "Open finger",
            finger,
            lambda t: 0.0105 * (1 - 0.21 * t) * min(1, ((1 - t) * 9) ** 0.5),
            palm,
            16,
        )
    brush.tube(
        "Thumb",
        lambda t: p + Vector((0.032 + 0.036 * t, -0.065 * t, 0.032 * t)),
        lambda t: 0.014 * (1 - 0.48 * t),
        palm,
    )
    for i in range(17):
        ellipsoid(
            p
            + Vector(
                (
                    rng.uniform(-0.029, 0.029),
                    rng.uniform(-0.048, 0.004),
                    0.022 + rng.uniform(0, 0.006),
                )
            ),
            (0.004, 0.007, 0.003),
            brass,
        )
else:
    end = Vector((-0.292, 0.092, 1.565))
    axis = (end - wrist).normalized()
    p = wrist + Vector((0, -0.031, 0))
    ellipsoid(wrist, (0.049, 0.045, 0.058), palm)
    brush.tube(
        "Sweep handle", lambda t: p + axis * (t * 0.533 - 0.15), lambda t: 0.014, oak
    )
    across = axis.cross(up).normalized()
    along = axis.cross(across)
    for i in range(4):

        def finger(t):
            return (
                p
                + axis * ((1.5 - i) * 0.019)
                + across * 0.024 * sin(4 * t - 1.2)
                + along * 0.023 * cos(4 * t - 1.2)
            )

        brush.tube(
            "Gripping finger", finger, lambda t: 0.0105 * (1 - 0.2 * t), palm, 14
        )
    brush.tube(
        "Thumb",
        lambda t: p + axis * 0.044 * t - across * 0.025 + along * 0.017 * sin(t * pi),
        lambda t: 0.014 - 0.006 * t,
        palm,
    )
    hub = p + axis * 0.349
    ellipsoid(hub, (0.043, 0.043, 0.044), oak)
    for i in range(180):
        a = i * 2 * pi / 180
        start = hub + axis * rng.uniform(-0.028, 0.028)
        reach = rng.uniform(0.131, 0.177)
        direction = across * cos(a) + along * sin(a)
        brush.tube(
            "Wire tuft",
            lambda t: start + direction * (reach * t) + axis * 0.016 * t * t,
            lambda t: 0.0042 - 0.0029 * t,
            soot if i % 4 else oak,
            8,
        )
    for i in range(3):
        point = p + Vector((-0.073 - 0.059 * i, -0.029, 0.016 - 0.083 * i)) - up * 0.295
        brush.tube(
            "Hanging strap",
            lambda t: p.lerp(point, t) + Vector((-0.046 * sin(pi * t), 0, 0)),
            lambda t: 0.006,
            oak,
        )
        brush.grid(
            "Bell",
            lambda t, v: point
            + Vector(
                (
                    cos(t * 2 * pi) * (0.019 + 0.029 * v**3),
                    sin(t * 2 * pi) * (0.019 + 0.029 * v**3),
                    -0.087 * v,
                )
            ),
            28,
            10,
            brass,
        )
        ellipsoid(point - up * 0.085, (0.013, 0.013, 0.018), soot)
# Continuous rear garment with the painted crossed straps and hanging bags.
brush.bone = "Spine"


def drape(u, v):
    a = (u - 0.5) * pi * (1.15 + 0.089 * sin(7 * v) - 0.035 * sin(14 * v))
    w = (
        (0.362 if mira else 0.265)
        + v * (0.097 if mira else 0.146)
        - 0.037 * sin(v * pi * 1.6)
        + 0.013 * cos(15 * a + v)
    )
    taper = min(1, 0.53 + v * 3.26)
    w *= taper
    back = (0.359 if mira else 0.289) * taper + 0.068 * v
    z = (
        (1.442 if mira else 1.498)
        - v * (1.126 if mira else 1.002)
        + 0.023 * cos(11 * a) * v
    )
    return Vector(
        (-0.012 + w * sin(a), 0.031 + (back + 0.013 * sin(16 * a)) * cos(a), z)
    )


coat = brush.grid("Reverse folds", drape, 90, 42, reverse)
uv(
    coat,
    lambda i: (
        0.503 - (0.152 if mira else 0.136) * (2 * (i % 91) / 90 - 1),
        (0.822 if mira else 0.862) - (0.638 if mira else 0.573) * (i // 91) / 42,
    ),
)

for side in [-1, 1]:
    brush.tube(
        "Hem piping", lambda t: drape(0.5 + side * t * 0.5, 1), lambda t: 0.005, oak, 50
    )

    # Leather straps crossing the shoulder blades.
    def strap(t, v):
        u = 0.50 + side * (0.155 - 0.295 * t) + (v - 0.5) * 0.03
        return drape(u, 0.04 + t * 0.43) + Vector((0, 0.012, 0))

    brush.grid("Back harness", strap, 50, 5, oak)
    for k in range(6):
        ellipsoid(
            strap(0.18 + k * 0.139, 0.5) + Vector((0, 0.006, 0)),
            (0.004, 0.004, 0.004),
            brass,
        )
for side in [-1, 1]:
    # The curled selvedge follows the opening, including the hanging folds.
    for j in range(3):
        brush.tube(
            "Selvedge",
            lambda t: drape((0.012 * j if side == -1 else 1 - 0.012 * j), t),
            lambda t: 0.007 if j else 0.011,
            oak if j == 1 else soot,
            68,
        )


def shoulder(t, v):
    a = pi * t * 2
    w = (0.312 if mira else 0.253) * (0.49 + 0.51 * sin(v * pi * 0.5))
    return Vector(
        (
            -0.021 + w * sin(a),
            0.013 + (0.11 + 0.191 * v) * cos(a),
            (1.463 if mira else 1.511) - 0.121 * v * v + 0.008 * cos(a * 13),
        )
    )


yoke = brush.grid("Shoulder shawl", shoulder, 74, 16, reverse)
uv(
    yoke,
    lambda i: (
        0.493 + 0.11 * sin(2 * pi * (i % 75 / 74)),
        (0.813 if mira else 0.84) - 0.096 * (i // 75) / 16,
    ),
)
finish(o, rig, Path(sys.argv[-1]).resolve() if "--" in sys.argv else None)
