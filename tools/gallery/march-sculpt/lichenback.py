"""lichen_back. Blender 4.3, with original painted model and armature.
blender -b -t 1 --python-exit-code 1 -P lichenback.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/bestiary/lichen_back/lichen-back-authored.glb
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
    == "78bcfcdf09012ada51d751204e627963a16fe0464c50140060d9572d2af3ad0f"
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


# Align the original oblique pose with the Yard and correct the lifted right hooves.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj not in parts:
        bpy.data.objects.remove(obj, do_unlink=True)
body.data.materials[0].name = "Lichen mantle"
M = (
    Matrix.Scale(2.941, 4)
    @ Matrix.Translation(pt(-0.028, -0.068, 0.41))
    @ Matrix.Rotation(atan2(0.86, 0.51), 4, "Z")
)
rig.data.transform(M)
for obj in parts:
    assert obj.matrix_world == Matrix.Identity(4)
    obj.data.transform(M)
for old, new in [("pelvis", "Root"), ("skull", "Head")] + [
    (f"cap.{i}", f"Cap.{i}") for i in range(7)
]:
    rig.data.bones[old].name = new
    for obj in parts:
        if old in obj.vertex_groups:
            obj.vertex_groups[old].name = new
feet = {}
for s in sides:
    for j in sides:
        w = ("fore" if j == 1 else "hind") + (".R" if s > 0 else ".L")
        vs = [
            v
            for v in body.data.vertices
            if v.co.z < 0.251 and (v.co.x - 0.064) * s > 0 and (-v.co.y - 0.024) * j > 0
        ]
        c = sum((v.co for v in vs), V((0, 0, 0))) / len(vs)
        feet[w] = pt(c.x, -c.y, 0.153), min(v.co.z for v in vs)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
legs = {}
for n, (f, h) in feet.items():
    j = 1 if n.startswith("fore") else -1
    a = f + 0.751 * Z - 0.019 * j * F
    k = f + 0.361 * Z + j * 0.11 * F
    legs[n] = a, k, f, j
    for suffix, start, end in [
        (".upper", a, k),
        (".shin", k, f),
        (".foot", f, f + 0.11 * F),
    ]:
        b = bones[n + suffix]
        b.use_connect = False
        b.head = start
        b.tail = end
    bones[n + ".upper"].parent = bones["Root"]
joint("Jaw", pt(0.071, 1.084, 0.507), pt(0.126, 1.443, 0.379), "Head")
for i in range(7):
    c = bones[f"Cap.{i}"].head.copy()
    joint(f"Spore.{i}", c, c + 0.068 * Z, "Root")
mesh.sculpt()
for v in body.data.vertices:
    x, y, z = v.co
    d = -y
    n = ("fore" if d > 0.024 else "hind") + (".R" if x > 0.064 else ".L")
    a, k, f, j = legs[n]
    if z < 0.838 and d < 0.88 and d > -0.925 and (abs(x - f.x) < 0.396 or z < 0.386):
        v.co.z -= (feet[n][1] - 0.006) * ease((0.541 - z) / 0.261)
        leg = ease((0.841 - z) / 0.271)
        joint1 = ease((0.592 - z) / 0.208)
        joint2 = ease((0.332 - z) / 0.151)
        bind(
            body,
            v,
            [
                ("Root", 1 - leg),
                (n + ".upper", leg * (1 - joint1)),
                (n + ".shin", leg * joint1 * (1 - joint2)),
                (n + ".foot", leg * joint2),
            ],
        )
    elif d > 0.825 and z < 1.287:
        neck = ease((d - 0.825) / 0.214)
        lower = ease((0.503 - z) / 0.104) * ease((d - 1.026) / 0.205)
        bind(
            body,
            v,
            [("chest", 1 - neck), ("Head", neck * (1 - lower)), ("Jaw", neck * lower)],
        )
basalt = mesh.front = material("Horn basalt", (0.073, 0.059, 0.043))
slate = material("Slate cap", (0.219, 0.192, 0.146))
moss = material("Living moss", (0.166, 0.17, 0.049))
pore = material("Warm pore", (0.819, 0.226, 0.016))
eye = material("Grazer eye", (0.006, 0.004, 0.002))
claw = material("Thorn claw", (0.314, 0.224, 0.137))
# Low muzzle and lip split, with two cheek tufts held away from the shoulders.
h = pt(0.149, 1.441, 0.504)
egg(h, 0.229, 0.179, 0.107, "Head", basalt, 25)
egg(h - 0.133 * Z - 0.044 * F, 0.21, 0.172, 0.062, "Jaw", slate, 23)
egg(h - 0.091 * Z - 0.011 * F, 0.226, 0.161, 0.034, "Head", eye)
for s in sides:
    o = h + pt(0.197 * s, -0.126, 0.161)
    egg(o, 0.068, 0.078, 0.071, "Head", basalt)
    egg(o + pt(0.031 * s, 0.039, 0), 0.039, 0.045, 0.027, "Head", pore)
    egg(o + pt(0.052 * s, 0.061, 0), 0.026, 0.032, 0.021, "Head", eye)
    egg(o + pt(0.071 * s, 0.08, 0.008), 0.008, 0.008, 0.008, "Head", slate, 9)
    arc(
        [
            o + 0.134 * Y + 0.012 * Z,
            o + 0.061 * Z + 0.033 * s * X,
            o + 0.098 * F + 0.021 * Z,
        ],
        0.029,
        "Head",
        slate,
    )
    for j in range(19):
        u = o + pt(s * 0.044, rand(-0.211, 0.041), rand(0.081, 0.182))
        arc(
            [
                u,
                u + 0.027 * s * X - 0.047 * Z,
                u + 0.024 * s * X - rand(0.061, 0.18) * Z,
            ],
            lambda t: 0.012 * (1 - 0.93 * t),
            "Head",
            moss if j % 3 else basalt,
            8,
            4,
        )
    egg(h + pt(0.109 * s, 0.146, 0.022), 0.036, 0.018, 0.024, "Head", eye)
    for j in range(5):
        u = h + pt(s * (0.086 + 0.031 * j), 0.117 - 0.026 * j, -0.129)
        egg(u, 0.013, 0.017, 0.032, "Jaw", claw)
for n, (a, k, f, j) in legs.items():
    for i in range(3):
        egg(
            f + pt(0.081 * (i - 1), 0.136, 0.0) - 0.096 * Z,
            0.047,
            0.074,
            0.052,
            n + ".foot",
            claw,
            12,
        )
for i in range(7):
    n = f"Cap.{i}"
    o = rig.data.bones[n].head_local
    for j in range(7):
        u = o + pt(rand(-0.062, 0.017), rand(-0.087, 0.074), rand(-0.04, 0.083))
        egg(u, 0.031, 0.058, 0.033, n, pore, 9)
    egg(o, 0.048, 0.054, 0.046, f"Spore.{i}", pore, 13)
for s in sides:
    for j in range(6):
        u = h + pt(s * (0.056 + 0.026 * j), -0.014 - 0.007 * j, 0.201 - 0.011 * j)
        egg(u, 0.047, 0.081, 0.028, "Head", slate if j % 2 else basalt, 11)
    for i in range(61):
        a = rand(0.051, 1.017)
        q = rand(0.24, 1.09)
        u = h + pt(0.224 * s * sin(a) * cos(q), 0.178 * cos(a) * cos(q), 0.103 * sin(q))
        r = rand(0.004, 0.017)
        egg(u, r, r, r * 0.816, "Head", slate if i % 7 == 0 else basalt, 7)
    o = h + pt(s * 0.107, 0.147, 0.022)
    ring(o, 0.036 * X, 0.024 * Z, 0.007, "Head", basalt, 17)
    arc(
        [
            o + 0.031 * s * X,
            o - 0.016 * Z + 0.046 * s * X,
            h + pt(0.19 * s, 0.07, -0.038),
        ],
        0.006,
        "Head",
        basalt,
    )
    for i in range(6):
        u = h + pt(0.174 * s, -0.168 + 0.038 * i, -0.097)
        egg(u, 0.051, 0.029, 0.031, "Jaw", basalt, 9)
for n, (a, k, f, j) in legs.items():
    egg(f - 0.056 * Z, 0.161, 0.167, 0.092, n + ".foot", basalt)
mesh.finish("The summer grazer")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    rise = beat("Attack", 0.037, 0.251, 0.328, 0.523)
    impact = beat("Attack", 0.266, 0.52, 0.521, 0.86)
    hit = beat("Hit", 0, 0.227, 0.331, 0.83)
    win = beat("Victory", 0.074, 0.412, 0.706, 0.933)
    fall = beat("Yield", 0.071, 0.929)
    move = float(name == "Move")
    shift = 0.208 * impact * F + Z * (
        0.016 * sin(p) + 0.084 * rise - 0.131 * fall + 0.032 * move * sin(2 * p)
    )
    key("Root", Q(Z, 0), shift)
    key("spine", Q(X, 0.019 * cos(p) + 0.063 * hit))
    key("chest", Q(Z, 0.03 * sin(p) + 0.091 * rise - 0.096 * hit))
    key(
        "Head",
        Q(
            X,
            0.044 * sin(p) - 0.269 * rise - 0.122 * win + 0.092 * impact + 0.046 * fall,
        ),
    )
    key(
        "Jaw",
        Q(X, 0.083 + 0.048 * cos(2 * p) + 0.159 * rise + 0.061 * win - 0.064 * fall),
    )
    for j in ("tail.base", "tail.tip"):
        key(j, Q(Z, 0.148 * sin(p) + 0.213 * hit + 0.117 * move))
    for i in range(7):
        key(f"Cap.{i}", Q(Y, 0.116 * sin(2 * p + i) + 0.38 * rise - 0.246 * impact))
        n = f"Spore.{i}"
        q = beat("Attack", 0.103 + 0.029 * i, 0.52, 0.521, 0.724 + 0.013 * i)
        target = pt((i - 3) * 0.216, 1.877 + 0.036 * cos(i), 0.91 + 0.197 * sin(i))
        key(
            n,
            Q(X, 0.16 * cos(p + i)),
            q * (target - rig.data.bones[n].head_local) + 0.016 * Z * sin(p + i),
        )
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (0.001 + 1.359 * q)
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for n, (a, k, f, j) in legs.items():
        phase = p + (pi if n in ("fore.R", "hind.L") else 0)
        lift = max(0, sin(phase)) ** 2
        dest = (
            f
            + F * (0.144 * impact - 0.173 * move * cos(phase))
            + Z * (0.153 * move * lift + 0.067 * rise * (j > 0))
        )
        up, lo, slip = solve(a, k, f, a + shift, dest, F * j)
        key(n + ".upper", up, slip)
        key(n + ".shin", up.inverted() @ lo)
        key(n + ".foot", lo.inverted())


bake(rig, (114, 46, 100, 30, 116, 84), pose)
