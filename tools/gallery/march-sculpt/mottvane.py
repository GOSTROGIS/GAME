"""Mott Vane, the travelling case.
blender -b -t 1 --python-exit-code 1 -P mottvane.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/cast/mott_vane/landmark-distal-torso-inset-rig.glb
from archive revision 28bf54a041f7daa2223973e466582b076bcd4e12.
"""

import sys, hashlib, bpy, bmesh
from pathlib import Path
from math import sin, cos, tau, pi
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

source = Path(sys.argv[-2])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "6b26a0cd1a2cd1b3f883686de1bcee9a41152c89149af8e5ec2824797d778e73"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
import harbor_mesh as mesh
from harbor_mesh import group, oval, tube, material, solve, joint

body = bpy.data.objects["geometry_0"]
rig = mesh.rig = body.find_armature()
F = mesh.F = -Y
mesh.R = X
sides = (-1, 1)
names = {
    "pelvis": "Root",
    "spine": "Spine",
    "chest": "Chest",
    "head": "Head",
    "neck": "Neck",
}
for sign in sides:
    for old, new in zip(
        ("clavicle", "upper_arm", "forearm", "hand", "thigh", "shin", "foot"),
        ("Shoulder", "Arm", "Forearm", "Hand", "Thigh", "Shin", "Foot"),
    ):
        names[old + (".L" if sign > 0 else ".R")] = f"{new}.{sign}"
for old, new in names.items():
    rig.data.bones[old].name = new
    if old in body.vertex_groups:
        body.vertex_groups[old].name = new
# The case and fingers were fused to the coat and partly bound to the knee.
bm = bmesh.new()
bm.from_mesh(body.data)


def excise(v):
    x, y, z = v.co
    d = -y
    return (
        z < -0.054 and z > -0.273 and x < min(-0.046, max(-0.113, 0.55 * d - 0.143))
    ) or (-0.073 < z < -0.014 and x < -0.111 and d > -0.014)


bmesh.ops.delete(bm, geom=[v for v in bm.verts if excise(v)], context="VERTS")
# Keep the painted eyes fixed while softening ridges under the cheekbones and at the temples.
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00002)
for i in range(5):
    soft = [
        v
        for v in bm.verts
        if v.co.z > 0.319
        and (
            v.co.z > 0.417
            or v.co.z < 0.363
            or abs(v.co.x - 0.016) > 0.041
            or v.co.y > 0
        )
    ]
    bmesh.ops.smooth_vert(
        bm, verts=soft, factor=0.423, use_axis_x=True, use_axis_y=True, use_axis_z=True
    )
bm.to_mesh(body.data)
bm.free()
mat = Matrix.Scale(2.086, 4) @ Matrix.Translation(V((0, 0, 0.479)))
body.data.transform(mat)
rig.data.transform(mat)


def pt(x, d, z):
    return x * X + d * F + z * Z


def at(x, d, z):
    return mat @ pt(x, d, z)


def assign(v, n):
    for w in list(v.groups):
        body.vertex_groups[w.group].remove([v.index])
    body.vertex_groups[n].add([v.index], 1, "REPLACE")


for v in body.data.vertices:
    x, y, z = v.co
    if x < -0.216 and -0.196 < y < 0.03 and 0.973 < z < 1.138:
        assign(v, "Hand.-1" if z < 1.015 else "Forearm.-1")
    elif x < -0.187 and 0.423 < z < 0.944:
        assign(v, "Root")
    elif z < 0.286:
        assign(v, "Foot.1" if x > 0 else "Foot.-1")
# Preserve the flex zones at the wrist, elbow and neck. Only the stable core
# of each garment and the skull have a rigid fastening for removable armour.
for v in body.data.vertices:
    if not v.groups:
        continue
    g = max(v.groups, key=lambda g: g.weight)
    n = body.vertex_groups[g.group].name
    if n in ("Head", "Arm.-1", "Arm.1", "Forearm.-1", "Forearm.1") and g.weight > 0.824:
        assign(v, n)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
legs = {
    s: tuple(bones[f"{n}.{s}"].head.copy() for n in ("Thigh", "Shin", "Foot"))
    for s in sides
}
palm = at(-0.146, 0.038, -0.043)
pivot = palm - 0.024 * Z
joint("Handle", pivot, pivot - 0.092 * Z, "Hand.-1")
joint("Case", pivot - 0.092 * Z, pivot - 0.209 * Z, "Handle")
joint("Clasp", pivot + pt(0, 0.22, -0.19), pivot + pt(0, 0.22, -0.143), "Case")
joint("Vent", at(0.035, -0.061, 0.039), at(0.035, -0.064, -0.121), "Root")
for j in range(4):
    a = palm + F * (j - 1.5) * 0.022
    joint(f"Knuckle.{j}", a, a - 0.051 * Z, "Hand.-1")
mesh.sculpt()
from mathutils.bvhtree import BVHTree

bvh = BVHTree.FromPolygons(
    [v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons]
)
calf = mesh.front = material("Oxblood calfskin", (0.054, 0.019, 0.012))
skin = material("Sunburn", (0.287, 0.127, 0.073))
linen = material("Cuff lining", (0.173, 0.127, 0.083))
ink = material("Vent seam", (0.018, 0.014, 0.012))
felt = material("Tithe charcoal", (0.024, 0.021, 0.019))
case = "Case"
brass = mesh.bronze
shiny = mesh.gold


def bead(o, r, w, m):
    mesh.bead(o, r, group(w), m)


def pill(o, x, y, z, w, m):
    oval(o, x * X, y * Y, z * Z, m, group(w), 16, 10)


def line(a, b, r, w, m):
    tube(lambda t: a.lerp(b, t), r, group(w), m, 3, 8)


def box(o, u, v, z, w, m):
    for a, b, c in ((u, v, z), (v, z, u), (z, u, v)):
        for s in sides:
            mesh.grid(
                2,
                2,
                lambda t, k: (
                    o + s * a + (2 * t - 1) * b + (2 * k - 1) * c,
                    group(w),
                    (t, k),
                ),
                m,
                s < 0,
            )


# Twin overlapping tails shield the repaired coat opening, with separate raised seams.
for s in sides:

    def panel(t, v):
        x = 0.088 + 0.044 * s * v + s * 0.018 * (t**3)
        z = 1.114 - 0.502 * t + 0.043 * v * t
        hit = bvh.ray_cast(V((x, 0.556, z)), F)[0]
        y = hit.y if hit else 0.147
        return V((x, y + 0.007 + 0.004 * (1 - v) + 0.012 * t * t, z))

    mesh.grid(25, 12, lambda t, v: (panel(t, v), group("Vent"), (t, v)), felt, s < 0)
    tube(lambda t: panel(t, 0.014) - 0.003 * F, 0.005, group("Vent"), ink, 22)
    for j in range(23):
        line(
            panel(j / 23, 0.039) - 0.004 * F,
            panel((j + 0.45) / 23, 0.039) - 0.004 * F,
            0.0016,
            "Vent",
            linen,
        )
    bead(panel(0.046, 0.174), 0.009, "Vent", brass)
pill(at(-0.087, 0.012, -0.131), 0.062, 0.123, 0.204, "Thigh.-1", felt)
pill(palm + 0.034 * Z, 0.039, 0.053, 0.069, "Hand.-1", skin)
pill(palm + 0.076 * Z, 0.057, 0.063, 0.027, "Hand.-1", felt)
for j in range(4):
    u = palm + (j - 1.5) * 0.022 * F
    w = f"Knuckle.{j}"
    arc = [
        u - 0.017 * X,
        u - 0.033 * X - 0.034 * Z,
        u - 0.012 * X - 0.054 * Z,
        u + 0.011 * X - 0.041 * Z,
    ]
    tube(lambda t: mesh.path(arc, t), 0.0116, group(w), skin, 14, 8)
    pill(arc[1], 0.013, 0.012, 0.017, w, skin)
pill(palm + 0.026 * X - 0.031 * F - 0.011 * Z, 0.014, 0.021, 0.036, "Hand.-1", skin)
# Gaps under the knuckles keep the handle readable in profile.
A = Q(Z, 0.327) @ X
B = Q(Z, 0.327) @ F


def c(x, y, z):
    return pivot + A * x + B * y + Z * z


line(c(0, -0.097, 0), c(0, 0.097, 0), 0.016, "Handle", calf)
for s in sides:
    line(c(0, 0.092 * s, 0), c(0, 0.092 * s, -0.092), 0.009, "Handle", brass)
    box(c(0, 0.092 * s, -0.091), 0.029 * A, 0.027 * B, 0.007 * Z, case, brass)
box(c(0, 0, -0.254), 0.086 * A, 0.219 * B, 0.152 * Z, case, calf)
for s in sides:
    for h in sides:
        line(
            c(0.086 * s, -0.217, -0.254 + 0.152 * h),
            c(0.086 * s, 0.217, -0.254 + 0.152 * h),
            0.006,
            case,
            ink,
        )
        line(
            c(0.086 * s, 0.219 * h, -0.407),
            c(0.086 * s, 0.219 * h, -0.102),
            0.006,
            case,
            brass,
        )
        line(
            c(-0.089, 0.219 * s, -0.254 + 0.152 * h),
            c(0.089, 0.219 * s, -0.254 + 0.152 * h),
            0.006,
            case,
            brass,
        )
        for k in sides:
            box(
                c(0.081 * s, 0.211 * h, -0.254 + 0.145 * k),
                0.009 * A,
                0.022 * B,
                0.019 * Z,
                case,
                brass,
            )
            bead(c(0.092 * s, 0.206 * h, -0.254 + 0.145 * k), 0.005, case, shiny)
        for j in range(17):
            y = -0.198 + 0.023 * j
            line(
                c(0.087 * s, y, -0.254 + 0.137 * h),
                c(0.087 * s, y + 0.012, -0.254 + 0.137 * h),
                0.0013,
                case,
                linen,
            )
    box(c(0, s * 0.221, -0.175), A * 0.046, B * 0.008, Z * 0.033, case, brass)
    box(c(0, s * 0.232, -0.178), A * 0.018, B * 0.006, Z * 0.017, case, ink)
    for h in sides:
        bead(c(h * 0.033, s * 0.232, -0.168), 0.006, case, shiny)
box(c(0, 0.245, -0.177), 0.012 * A, 0.006 * B, 0.027 * Z, "Clasp", shiny)
bead(c(0, 0.251, -0.186), 0.006, "Clasp", ink)
mesh.finish("Mott's travelling case")


def pose(name, t, p, key, beat):
    load = beat("Attack", 0.041, 0.223, 0.276, 0.489)
    swing = beat("Attack", 0.242, 0.5, 0.501, 0.868)
    pace = float(name == "Move")
    win = beat("Victory", 0.074, 0.394, 0.714, 0.947)
    fall = beat("Yield", 0.083, 0.914)
    hit = beat("Hit", 0, 0.211, 0.337, 0.812)
    advance = 0.199 * swing - 0.083 * load - 0.127 * hit
    shift = advance * F + Z * (
        0.008 * cos(p) + 0.019 * pace * cos(2 * p) - 0.208 * fall - 0.052 * load
    )
    key("Root", Q(Z, 0), shift)
    key("Spine", Q(X, 0.019 * sin(p) + 0.12 * swing + 0.196 * fall))
    key(
        "Chest",
        Q(Z, 0.034 * cos(p) - 0.187 * load + 0.176 * swing + 0.079 * pace * sin(p))
        @ Q(X, -0.187 * hit - 0.068 * win),
    )
    key("Neck", Q(X, 0.022 * cos(p) + 0.093 * load + 0.189 * fall))
    key(
        "Head",
        Q(Z, 0.052 * sin(p) + 0.128 * load - 0.166 * swing)
        @ Q(X, 0.018 * sin(2 * p) - 0.124 * win + 0.208 * fall),
    )
    for s in sides:
        lead = s == -1
        key(f"Shoulder.{s}", Q(Y, -s * (0.036 * sin(p) + 0.132 * load + 0.091 * hit)))
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.123 + 0.042 * sin(p) + 0.302 * load + 0.146 * swing + 0.179 * fall
                ),
            )
            @ Q(
                X,
                0.151 * s * pace * sin(p)
                + (
                    0.337 * load - 0.951 * swing - 0.607 * win
                    if lead
                    else -0.536 * load + 0.372 * swing - 0.156 * hit
                ),
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.067
                - 0.051 * cos(p)
                + (
                    -0.413 * load - 0.377 * swing - 0.697 * win
                    if lead
                    else -0.58 * load - 0.25 * win
                ),
            ),
        )
        key(
            f"Hand.{s}",
            Q(Z, s * (0.076 * cos(p) - 0.164 * load + 0.261 * swing + 0.164 * win)),
        )
    key("Handle", Q(X, 0))
    key(
        "Case",
        Q(
            A,
            0.086 * sin(p)
            + 0.234 * load
            - 0.407 * swing
            + 0.83 * win
            + 0.312 * pace * sin(p),
        ),
    )
    key("Clasp", Q(X, 0.039 * cos(p * 3) + 0.318 * swing + 0.452 * win))
    key("Vent", Q(X, 0.006 * cos(p) + 0.083 * swing + 0.037 * pace * cos(2 * p)))
    for j in range(4):
        key(f"Knuckle.{j}", Q(F, 0.038 * sin(p + j) + 0.111 * load + 0.081 * win))
    for s, (a, k, f) in legs.items():
        phase = p + (pi if s < 0 else 0)
        h = max(0, sin(phase)) ** 2
        target = (
            f
            + F * (0.177 * swing * (s < 0) - 0.209 * pace * cos(phase))
            + Z * (0.112 * pace * h + 0.054 * load * (s < 0))
        )
        up, lo, slip = solve(a, k, f, a + shift, target, F)
        key(f"Thigh.{s}", up, slip)
        key(f"Shin.{s}", up.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted() @ Q(X, 0.17 * pace * h))


bake(rig, (114, 46, 100, 30, 116, 84), pose)
