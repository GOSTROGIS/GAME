"""flint_pelt. Blender 4.3, with original painted model and armature.
blender -b -t 1 --python-exit-code 1 -P flintpelt.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/bestiary/flint_pelt/flint-pelt-authored.glb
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
    == "ae146db2a5453aeabac4242c794402135a0699fc76fc62e07e32b3ca49dc21ee"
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
body.data.materials[0].name = "Flint mantle"
M = (
    Matrix.Scale(2.81, 4)
    @ Matrix.Translation(pt(0, -0.042, 0.303))
    @ Matrix.Rotation(atan2(0.848, 0.53), 4, "Z")
)
rig.data.transform(M)
for obj in parts:
    assert obj.matrix_world == Matrix.Identity(4)
    obj.data.transform(M)
for old, new in [("pelvis", "Root"), ("skull", "Head")] + [
    (f"flint.{i}", f"Flint.{i}") for i in range(7)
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
            if v.co.z < 0.26 and (v.co.x - 0.035) * s > 0 and (-v.co.y - 0.024) * j > 0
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
    a = f + 0.781 * Z - 0.019 * j * F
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


def eyeplace(s):
    return pt(0.224 if s > 0 else -0.351, 1.162, 1.112)


joint("Jaw", pt(-0.037, 0.93, 1.008), pt(-0.014, 1.257, 0.881), "Head")
for s in sides:
    u = eyeplace(s)
    joint(f"Lid.{s}", u, u + 0.063 * Z, "Head")
    joint(f"Spark.{s}", u, u + 0.098 * Z, "Head")
mesh.sculpt()
for v in body.data.vertices:
    x, d, z = v.co.x, -v.co.y, v.co.z
    n = ("fore" if d > 0.024 else "hind") + (".R" if x > 0.035 else ".L")
    a, k, f, j = legs[n]
    if z < 0.814 and (d < 0.931 or z < 0.383 or x < -0.267) and d > -1.104:
        v.co.z -= (feet[n][1] - 0.006) * ease((0.496 - z) / 0.211)
        leg = ease((0.814 - z) / 0.323)
        mid = ease((0.562 - z) / 0.189)
        end = ease((0.312 - z) / 0.129)
        bind(
            body,
            v,
            [
                ("Root", 1 - leg),
                (n + ".upper", leg * (1 - mid)),
                (n + ".shin", leg * mid * (1 - end)),
                (n + ".foot", leg * end),
            ],
        )
    elif z < 1.51 and d > 0.876 and abs(x) < 0.412:
        w = ease((d - 0.876) / 0.191)
        lower = ease((1.006 - z) / 0.103)
        bind(body, v, [("chest", 1 - w), ("Head", w * (1 - lower)), ("Jaw", w * lower)])
ember = mesh.front = material("Fire flake", (0.696, 0.171, 0.012))
edge = material("Glassy edge", (0.167, 0.174, 0.192))
soot = material("Soot pelt", (0.027, 0.022, 0.017))
gold = material("Burnt iris", (0.889, 0.419, 0.062))
onyx = material("Deep claw", (0.011, 0.008, 0.005))
for s in sides:
    n = f"Lid.{s}"
    e = eyeplace(s)
    egg(e, 0.077, 0.116, 0.072, "Head", soot)
    egg(e + pt(0.034 * s, 0.059, 0), 0.059, 0.062, 0.033, "Head", ember)
    egg(e + pt(0.056 * s, 0.081, 0), 0.041, 0.046, 0.026, "Head", gold)
    egg(e + pt(0.081 * s, 0.11, 0), 0.014, 0.019, 0.029, "Head", onyx)

    def lid(t):
        return e + pt(
            (0.099 - 0.083 * t) * s,
            -0.049 + 0.197 * t,
            0.062 - 0.051 * t + 0.011 * sin(t * pi),
        )

    tube(lid, 0.016, group(n), soot, 22)
    for j in range(6):
        u = lid(0.168 * j)
        arc(
            [
                u,
                u + 0.026 * s * X + 0.034 * Z,
                u + pt(s * 0.041, -0.138, 0.098 + 0.026 * cos(j)),
            ],
            lambda t: 0.031 * (1 - 0.921 * t),
            n,
            edge if j % 2 else soot,
            11,
            5,
        )
    arc(
        [
            e + 0.083 * s * X,
            e + pt(0.073 * s, 0.058, -0.036),
            e + pt(0.032 * s, 0.132, -0.024),
        ],
        0.013,
        "Head",
        edge,
    )
    for j in range(14):
        u = e + pt(0.031 * s, rand(-0.093, 0.028), rand(0.041, 0.176))
        v = pt(0.031 * s, rand(-0.461, -0.191), rand(0.073, 0.18))
        arc(
            [u, u + v * 0.631 + 0.017 * Z, u + v],
            lambda t: 0.027 * (1 - 0.994 * t),
            "Head",
            soot if j % 4 else edge,
            13,
            5,
        )
    for j in range(6):
        u = pt(0.079 * s - 0.054, 0.971 + 0.052 * j, 0.923)
        arc(
            [u, u + pt(s * 0.063, 0.019, -0.029), u + pt(s * 0.074, 0.071, -0.102)],
            lambda t: 0.021 * (1 - 0.971 * t),
            "Jaw",
            edge,
        )
    for j in range(10):
        u = e + pt(s * rand(0.071, 0.169), rand(-0.094, 0.089), rand(-0.037, 0.071))
        egg(u, 0.012, 0.019, 0.021, f"Spark.{s}", ember, 7)
for n, (a, k, f, j) in legs.items():
    egg(f - 0.044 * Z, 0.114, 0.139, 0.094, n + ".foot", soot)
    for i in range(4):
        u = f + pt((i - 1.5) * 0.047, 0.089, -0.061)
        arc(
            [u, u + 0.082 * F, u + 0.134 * F - 0.082 * Z],
            lambda t: 0.026 * (1 - t**1.4),
            n + ".foot",
            onyx,
        )
mesh.finish("The prowler in flint")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    crouch = beat("Attack", 0.028, 0.161, 0.204, 0.363)
    leap = beat("Attack", 0.223, 0.334, 0.351, 0.49)
    strike = beat("Attack", 0.217, 0.49, 0.491, 0.929)
    hit = beat("Hit", 0, 0.234, 0.324, 0.841)
    win = beat("Victory", 0.053, 0.391, 0.668, 0.968)
    fall = beat("Yield", 0.031, 0.927)
    moving = float(name == "Move")
    drive = 0.472 * strike - 0.134 * crouch - 0.119 * hit
    shift = F * drive + Z * (
        0.013 * sin(p)
        - 0.081 * crouch
        + 0.291 * leap
        - 0.108 * fall
        + 0.034 * moving * cos(2 * p)
    )
    key("Root", Q(Z, 0), shift)
    key("spine", Q(X, 0.038 * cos(p) + 0.063 * hit - 0.071 * leap))
    key("chest", Q(Z, 0.044 * cos(p) + 0.137 * hit - 0.139 * crouch))
    key("Head", Q(X, 0.047 * sin(p) + 0.164 * strike - 0.168 * win - 0.12 * hit))
    key("Jaw", Q(X, 0.053 + 0.04 * cos(2 * p) + 0.26 * leap + 0.143 * win))
    for s in sides:
        key(
            f"Lid.{s}",
            Q(X, 0.043 * cos(p) + 0.298 * crouch - 0.217 * strike + 0.243 * fall),
            Z * (0.003 * cos(2 * p) - 0.023 * crouch - 0.031 * fall),
        )
        n = f"Spark.{s}"
        key(
            n,
            Q(X, 0.171 * sin(p) + 0.46 * strike),
            (0.341 * s * X + 0.261 * Z + 0.321 * F) * strike,
        )
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (0.0001 + 1.362 * strike)
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for j in ("tail.base", "tail.tip"):
        key(j, Q(Z, 0.239 * sin(p) + 0.211 * hit + 0.163 * moving))
    for i in range(7):
        key(
            f"Flint.{i}", Q(X, 0.113 * cos(p * 2 + i) + 0.284 * crouch - 0.227 * strike)
        )
    for n, (a, k, f, j) in legs.items():
        phase = p + (pi if n in ("fore.R", "hind.L") else 0)
        lift = max(0, sin(phase)) ** 2
        goal = (
            f
            + F
            * (
                drive * (0.834 if j > 0 else 0.57)
                - 0.26 * moving * cos(phase)
                + leap * 0.176 * j
            )
            + Z * (0.152 * moving * lift + 0.373 * leap)
        )
        up, lo, slip = solve(a, k, f, a + shift, goal, F * j)
        key(n + ".upper", up, slip)
        key(n + ".shin", up.inverted() @ lo)
        key(n + ".foot", lo.inverted() @ Q(X, 0.147 * leap))


bake(rig, tuple(counts.values()), pose)
