"""borrowed_spine. Blender 4.3, with original painted model and armature.
blender -b -t 1 --python-exit-code 1 -P borrowedspine.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/bestiary/borrowed_spine/borrowed-spine-authored.glb
from archive revision 28bf54a041f7daa2223973e466582b076bcd4e12.
"""

import bpy, sys, hashlib, random
from math import sin, cos, tau, pi, atan2, exp
from pathlib import Path
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

source = Path(sys.argv[-2])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "4314ea15a2190954c19c1a9741c7bdb32994b084644e03e54acf40e5292217f8"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
import harbor_mesh as mesh
from harbor_mesh import group, oval, tube, material, solve, joint, ease

rig = mesh.rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
parts = [
    o
    for o in bpy.context.scene.objects
    if o.type == "MESH" and o.find_armature() == rig
]
body = max(parts, key=lambda o: len(o.data.vertices))
F = mesh.F = -Y
mesh.R = X
sides = (-1, 1)
rng = random.Random(3445)
rand = rng.uniform


def pt(x, d, h):
    return x * X + d * F + h * Z


def bind(o, v, values):
    for w in list(v.groups):
        o.vertex_groups[w.group].remove([v.index])
    for b, w in values:
        g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
        if w > 0.00001:
            g.add([v.index], w, "REPLACE")


def arc(l, r, w, m, n=12, k=7):
    tube(lambda t: mesh.path(l, t), r, group(w), m, n, k)


def ring(o, a, b, r, w, m, n=26):
    tube(lambda t: o + a * cos(tau * t) + b * sin(tau * t), r, group(w), m, n, 6)


def egg(o, x, y, z, w, m, n=16):
    oval(o, x * X, y * Y, z * Z, m, group(w), n, max(n // 2, 4))


for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o not in parts:
        bpy.data.objects.remove(o, do_unlink=True)
body.data.materials[0].name = "Marrow shale"
m = Matrix.Scale(2.767, 4) @ Matrix.Translation(pt(0, 0, 0.468))
rig.data.transform(m)
body.data.transform(m)
seq = [f"vertebrae.upper.{j:02}" for j in range(11, 0, -1)] + [
    f"vertebrae.lower.{j:02}" for j in range(1, 12)
]
names = ["Head"] + [f"Vertebra.{j}" for j in range(1, 22)]
for a, b in [("central.vertebra", "Root")] + list(zip(seq, names)):
    rig.data.bones[a].name = b
    if a in body.vertex_groups:
        body.vertex_groups[a].name = b
# Find the actual centre of each ring by the weighted fossil vertices.
centres = []
for n in names:
    idx = body.vertex_groups[n].index
    pts = [
        (v.co.copy(), g.weight**2)
        for v in body.data.vertices
        for g in v.groups
        if g.group == idx and g.weight > 0.12
    ]
    c = sum((p * t for p, t in pts), V((0, 0, 0))) / sum(t for p, t in pts)
    centres.append(c)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
for i, n in enumerate(names):
    c = centres[i]
    b = bones[n]
    b.use_connect = False
    b.parent = bones["Root"]
    b.head = c
    b.tail = c + 0.094 * Z
    joint(f"Palate.{i}", c, c + 0.096 * Z, n)
mesh.sculpt()
ivory = mesh.front = material("Vertebral ivory", (0.238, 0.191, 0.136))
ink = material("Socket ink", (0.016, 0.011, 0.006))
rust = material("Nerve rust", (0.163, 0.059, 0.029))
tooth = material("Nacre tooth", (0.438, 0.319, 0.21))
cord = material("Spinal cord", (0.081, 0.041, 0.021))
# Open arches sit proud of the vertebral body. Lateral processes taper and turn with the column.
for i, (n, c) in enumerate(zip(names, centres)):
    a = (centres[min(21, i + 1)] - centres[max(i - 1, 0)]).normalized()
    side = a.cross(Y).normalized()
    if side.z < 0:
        side = -side
    view = side.cross(a)
    if view.y > 0:
        view = -view
    r = 0.178 * (1 - 0.762 * (i / 22) ** 1.9)
    bridge = c + side * 1.16 * r
    ring(bridge, side * 0.587 * r, view * 0.591 * r, 0.129 * r, n, ivory, 26)
    ring(bridge, side * 0.444 * r, view * 0.441 * r, 0.058 * r, n, rust, 26)
    up = bridge + side * 0.525 * r
    arc(
        [
            up,
            up + side * 0.291 * r,
            up + side * r * (0.563 + 0.252 * sin(i)) + 0.513 * r * a,
        ],
        lambda t: r * (0.181 - 0.151 * t),
        n,
        ivory,
    )
    face = c + view * 0.838 * r
    egg(face, 0.688 * r, 0.533 * r, 0.771 * r, n, ivory)
    for s in sides:
        v = face + 0.351 * r * s * X + 0.306 * r * F + 0.093 * r * Z
        egg(v, 0.257 * r, 0.147 * r, 0.203 * r, n, ink)
        egg(v + 0.057 * Z * r, 0.146 * r, 0.128 * r, 0.107 * r, n, cord)
        arc(
            [
                c + view * r * 0.61,
                c + view * r + side * 0.22 * r,
                c + view * r * 1.34 + s * r * 0.36 * a + side * 0.419 * r,
            ],
            lambda t: r * 0.092 * (1 - 0.896 * t),
            n,
            ivory,
        )
    egg(face + 0.478 * r * F - 0.262 * r * Z, 0.091 * r, 0.061 * r, 0.126 * r, n, ink)
    for k in range(6):
        o = face + pt((k - 2.5) * 0.136, 0.271 - 0.019 * (k - 2.5) ** 2, -0.601) * r
        egg(
            o,
            0.058 * r,
            0.071 * r,
            (0.133 + 0.061 * (k % 2)) * r,
            f"Palate.{i}",
            tooth,
            9,
        )

    for s in sides:

        def brow(t):
            return face + r * pt(
                s * (0.058 + 0.551 * t),
                0.527 - 0.254 * t * t,
                0.189 + 0.169 * t + 0.061 * sin(t * pi),
            )

        tube(brow, lambda t: r * (0.091 - 0.041 * t), group(n), ivory, 14, 6)
        arc(
            [
                face + r * pt(0.59 * s, 0.276, 0.176),
                face + r * pt(0.61 * s, 0.298, -0.098),
                face + r * pt(0.482 * s, 0.352, -0.191),
                face + r * pt(0.217 * s, 0.473, -0.117),
            ],
            r * 0.046,
            n,
            ivory,
        )
        u = face + r * pt(0.091 * s, 0.513, -0.322)
        egg(u, r * 0.054, r * 0.039, r * 0.083, n, ink, 9)
        arc(
            [
                face + r * pt(0.141 * s, 0.527, 0.102),
                u + 0.086 * r * s * X,
                face + r * pt(0.261 * s, 0.441, -0.491),
            ],
            0.051 * r,
            n,
            ivory,
        )
        for j in range(3):
            y = 0.484 - 0.043 * j
            arc(
                [
                    face + r * pt(s * (0.124 + j * 0.099), y, -0.303),
                    face + r * pt(s * (0.178 + j * 0.106), y - 0.106, -0.547),
                ],
                0.039 * r,
                n,
                ivory,
                5,
            )
    o = face + r * pt(0.023, 0.372, 0.43)
    arc(
        [
            o,
            o + r * pt(0.128, -0.076, 0.157),
            o + r * pt(0.071, -0.136, 0.077),
            o + r * pt(0.208, -0.246, 0.243),
        ],
        r * 0.011,
        n,
        rust,
        11,
        4,
    )
    for j in range(7):
        p = bridge + 0.57 * r * (cos(0.78 * j) * side + sin(0.78 * j) * view)
        egg(p, 0.143 * r, 0.126 * r, 0.141 * r, n, ivory, 7)
mesh.finish("The quarrel in the marrow")


def pose(name, t, p, key, beat):
    pull = beat("Attack", 0.031, 0.206, 0.239, 0.514)
    whip = beat("Attack", 0.219, 0.529, 0.531, 0.91)
    win = beat("Victory", 0.074, 0.392, 0.721, 0.967)
    fall = beat("Yield", 0.083, 0.837)
    hit = beat("Hit", 0, 0.227, 0.338, 0.913)
    move = float(name == "Move")
    key(
        "Root",
        Q(Z, 0.089 * sin(p) + 0.136 * hit - 0.133 * pull),
        F * (0.341 * whip - 0.14 * pull)
        + Z * (0.047 * sin(p) + 0.139 * win - 0.046 * fall),
    )
    for i, (n, c) in enumerate(zip(names, centres)):
        u = i / 21
        wave = sin(2 * p - u * 8)
        bite = beat(
            "Attack",
            0.011 + 0.014 * i,
            0.091 + 0.014 * i,
            0.109 + 0.014 * i,
            0.212 + 0.014 * i,
        )
        r = Q(Y, 0.141 * wave + 0.317 * bite + 0.061 * move * sin(p + i)) @ Q(
            Z, 0.084 * cos(2 * p + i) - 0.12 * hit
        )
        key(
            n,
            r,
            pt(
                0.066 * wave + move * 0.114 * cos(p - u * 5),
                0.141 * wave + 1.42 * u**2 * whip - 0.156 * bite,
                0.056 * sin(2 * p - u * 6)
                + 0.627 * u**2 * whip
                - 0.471 * fall * (1 - u) ** 2,
            ),
        )
        key(
            f"Palate.{i}",
            Q(X, 0.077 * cos(2 * p - i) + 0.209 * bite - 0.125 * whip),
            Z * (0.008 * sin(3 * p + i) - 0.036 * bite),
        )


bake(rig, (114, 46, 100, 30, 116, 84), pose)
