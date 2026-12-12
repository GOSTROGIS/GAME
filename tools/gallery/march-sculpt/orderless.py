"""Reform the paper-thin Orderless harness and retain the painted linen limbs."""

from pathlib import Path
import bpy, sys
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, finish, material
from performance import bake, Q, V, X, Y, Z

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-2])
(body,) = [
    o for o in bpy.context.scene.objects if o.type == "MESH" and o.find_armature()
]
rig = body.find_armature()
rig.data.bones["head"].name = "Head"


def form(n, v):
    x, y, z = v
    if n.startswith("banner"):
        y += 0.126 + 0.19 * (x - 0.3)
        if n.endswith("cloth"):
            y += 0.069 * sin(36 * x + z * 2) * min(1, max(0, (2.02 - z) * 3))
    elif n == "spine":
        y *= 2.19
    elif n in ("neck", "Head"):
        y = 1.86 * y - 0.02
    elif n == "pelvis":
        y *= 1.94
    elif n.startswith(("hand", "upper_arm", "forearm")):
        if n == "hand.R":
            y -= 0.178
        else:
            y = 1.45 * y - min(0.177, 0.29 * max(0, 1.715 - z))
    else:
        # Bring both feet onto a common floor and stagger their tracks.
        f = min(1, max(0, (1.12 - z) / 0.92))
        y = 1.38 * y + f * (0.101 if n.endswith(".R") else -0.061)
        z -= f * (0.03333364 if n.endswith(".R") else 0.103)
    return V((x - 0.108, y, z))


# Weight both ends of the ankle ribbon. The lower loop at the other wrist
# ends on the left knee and should flex with either joint.
linen_ids = {
    i for face in body.data.polygons if face.material_index == 6 for i in face.vertices
}
for v in body.data.vertices:
    x, y, z = v.co
    if v.index in linen_ids and z < 0.292:
        w = max(0, min(1, (x + 0.303) / 0.727))
        for side, weight in (("R", 1 - w), ("L", w)):
            body.vertex_groups["shin." + side].add([v.index], weight, "REPLACE")
    if (
        v.index in linen_ids
        and z < 1.207
        and any(body.vertex_groups[g.group].name == "hand.L" for g in v.groups)
    ):
        w = min(1, max(0, (1.18 - z) / 0.305))
        body.vertex_groups["hand.L"].add([v.index], 1 - w, "REPLACE")
        body.vertex_groups["shin.L"].add([v.index], w, "REPLACE")
    v.co = sum(
        (form(body.vertex_groups[g.group].name, v.co) * g.weight for g in v.groups), V()
    )
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
saved = {j.name: (j.head.copy(), j.tail.copy()) for j in bones}
for j in bones:
    j.use_connect = False
for j in bones:
    j.head, j.tail = [form(j.name, p) for p in saved[j.name]]
bpy.ops.object.mode_set(mode="OBJECT")

b = portrait(rig)
edge = material("Scuffed tin", (0.207, 0.184, 0.151))
metal = material("Blacked ribs", (0.048, 0.043, 0.039))
black = material("Empty visor", (0.006, 0.005, 0.004))
brass = material("Mute bronze", (0.227, 0.115, 0.043))
linen = material("Weathered ivory", (0.53, 0.44, 0.341))
b.bone = "Head"
# Convex crown, recessed brow and raised fluting across the helmet back.
b.grid(
    "Crown",
    lambda u, v: V(
        (
            0.004 + 0.068 * cos(tau * u) * sin(pi * v),
            -0.012 + 0.101 * sin(tau * u) * sin(pi * v),
            1.909 - 0.08 * cos(pi * v),
        )
    ),
    36,
    22,
    metal,
)
for i in range(7):
    a = 0.32 + i * 0.42
    b.tube(
        "Flute",
        lambda t: V(
            (
                0.004 + 0.07 * cos(a) * cos(t * 1.54),
                -0.012 + 0.104 * sin(a) * cos(t * 1.54),
                1.89 + 0.101 * sin(t * 1.54),
            )
        ),
        lambda t: 0.0037 * (1 - 0.6 * t),
        edge,
        18,
    )
for j in range(2):
    b.tube(
        "Brow",
        lambda t: V(
            (
                0.004 + 0.065 * cos(pi * t),
                -0.054 - 0.077 * sin(pi * t),
                1.925 - 0.015 * sin(pi * t) + j * 0.01,
            )
        ),
        lambda t: 0.006 if j else 0.008,
        edge if j else black,
    )
b.bone = "spine"
for side in [-1, 1]:
    for i in range(7):
        z = 1.246 + 0.058 * i
        w = 0.074 + 0.073 * sin((i + 1) * 0.242)
        depth = 0.092 + 0.082 * sin((i + 1) * 0.246)

        def rim(t):
            return V(
                (
                    0.004 + side * w * cos(1.57 * t),
                    depth * sin(1.57 * t),
                    z + 0.029 * sin(t * 2.37),
                )
            )

        b.tube("Back seam", rim, lambda t: 0.008 + 0.004 * cos(t * 3), metal, 20)
        b.tube(
            "Battered edge", lambda t: rim(t) + Z * 0.006, lambda t: 0.0024, edge, 18
        )
    for j in range(2):
        b.tube(
            "Retaining strap",
            lambda t: V(
                (
                    side * (0.044 + 0.062 * t) + 0.005 * j,
                    0.102 + 0.072 * sin(t * 1.84),
                    1.225 + 0.436 * t,
                )
            ),
            lambda t: 0.008,
            brass if j else metal,
        )
for i in range(10):
    z = 1.27 + 0.042 * i
    b.grid(
        "Stud",
        lambda u, v: V(
            (
                0.008 + 0.012 * cos(tau * u) * sin(pi * v),
                0.109 + 0.07 * sin(0.22 * i) + 0.011 * sin(tau * u) * sin(pi * v),
                z - 0.013 * cos(pi * v),
            )
        ),
        12,
        8,
        brass,
    )
# Curl the trailing ends of the linen in three dimensions. Keep the original
# broad, unfilled gaps between the greaves and the shoulders.
b.bone = "forearm.R"
elbow = rig.data.bones["forearm.R"].head_local
hand = rig.data.bones["hand.R"].head_local
b.grid(
    "Folded sleeve",
    lambda u, v: elbow.lerp(hand, u)
    + X * (0.039 * (v - 0.5))
    + 0.012 * Y * sin(7 * u + v),
    20,
    6,
    linen,
)
b.bone = "banner.cloth"
for i in range(9):
    x = 0.217 + 0.021 * i
    b.tube(
        "Ravel",
        lambda t: V(
            (
                x + 0.045 * t + 0.013 * sin(t * 6 + i),
                0.224 + 0.042 * sin(4 * t + i),
                1.858 - t * (0.491 + 0.122 * cos(i * 2)),
            )
        ),
        lambda t: 0.0037 * (1 - t) + 0.00041,
        metal if i % 3 else brass,
    )
finish(body, rig, None)


def pose(name, t, p, key, beat):
    breath = sin(p) * (name in ("Idle", "Move"))
    walk = name == "Move"
    bow = beat("Attack", 0.03, 0.33, 0.382, 0.536)
    hit = beat("Attack", 0.376, 29 / 54, 0.585, 0.933)
    recoil = beat("Hit", 0, 0.255, 0.358, 0.938)
    rise = beat("Victory", 0.06, 0.437, 0.701, 1)
    sink = beat("Yield", 0.023, 0.864)
    step = V(
        (
            0.026 * breath,
            0.11 * bow - 0.196 * hit + 0.039 * recoil,
            -0.021 * abs(breath)
            - 0.073 * bow
            - 0.048 * hit
            - 0.072 * recoil
            - 0.219 * sink,
        )
    )
    key("pelvis", Q(), step)
    for i, s in enumerate(("L", "R")):
        u = max(0, sin(p + i * pi)) ** 2 * walk
        shift = Y * (0.092 * cos(p + i * pi) * walk) + Z * 0.116 * u
        key("thigh." + s, Q(), shift - step)
        key("shin." + s)
        key("foot." + s)
    key(
        "spine",
        Q(
            X,
            0.028 * breath
            + 0.132 * bow
            - 0.193 * hit
            + 0.22 * recoil
            - 0.488 * sink
            + 0.113 * rise,
        )
        @ Q(Z, 0.098 * breath - 0.31 * bow - 0.296 * hit),
    )
    key("neck", Q(Y, 0.071 * breath + 0.241 * recoil))
    key(
        "Head",
        Q(X, 0.067 * breath - 0.148 * bow + 0.124 * hit - 0.34 * sink + 0.24 * rise)
        @ Q(Z, 0.169 * bow - 0.149 * hit),
    )
    for i, s in enumerate(("L", "R")):
        side = 1 - 2 * i
        key(
            "upper_arm." + s,
            Q(
                X,
                side * 0.12 * breath
                + 0.312 * bow
                - 0.372 * hit
                - 0.286 * rise
                + 0.179 * sink,
            )
            @ Q(Y, side * (0.17 * bow - 0.36 * rise + 0.145 * recoil)),
        )
        key(
            "forearm." + s,
            Q(
                X,
                -0.071 * breath
                - 0.117 * hit
                + 0.132 * recoil
                - 0.055 * rise
                - 0.173 * sink,
            ),
        )
        key(
            "hand." + s,
            Q(Z, 0.063 * breath + 0.158 * bow - 0.126 * hit)
            @ Q(Y, side * (0.135 * rise - 0.117 * recoil)),
        )
    key(
        "banner",
        Q(Y, -0.068 * breath - 0.246 * bow + 0.229 * hit - 0.31 * rise + 0.293 * sink),
    )
    key(
        "banner.cloth",
        Q(
            X,
            0.156 * breath
            + 0.415 * bow
            - 0.192 * hit
            + 0.265 * recoil
            - 0.214 * rise
            + 0.335 * sink,
        )
        @ Q(Z, 0.225 * breath + 0.21 * hit),
    )


bake(rig, (92, 38, 54, 18, 66, 48), pose)
