"""Command Leech • Graven March. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Command Leech", bpy.data.armatures.new("Borrow Authority")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(153980)
rand = rng.uniform
root = 1.011 * Z
bones["Root"].head = root
bones["Root"].tail = root + 0.187 * Z
head = root + 0.194 * F - 0.223 * Z
mouth = head + 0.493 * F - 0.247 * Z
joint("Head", head, mouth, "Root")
joint("Helm", mouth, mouth + 0.114 * F, "Head")
joint("Thread", mouth, mouth + 1.525 * F, "Root")
mark = V((0, -2.212, 0.541))
joint("Stamp", mark, mark + 0.071 * Z, "Root")
legs = {}
for i in range(6):
    s = (-1) ** i
    t = 0.873 * (i // 2 - 1)
    d = cos(t) * s * X + sin(t) * F
    a = root + 0.561 * d - 0.076 * Z
    k = 1.011 * d + 0.779 * Z
    q = 1.231 * d + 0.348 * Z
    h = 1.336 * d
    legs[i] = a, k, q, h, d, s
    joint(f"Leg.{i}", a, k, "Root")
    joint(f"Shin.{i}", k, q, f"Leg.{i}")
    joint(f"Spike.{i}", q, h, f"Shin.{i}")
    joint(f"Tip.{i}", h, h + 0.124 * Z, f"Spike.{i}")
for s in sides:
    c = root + 0.284 * s * X + 0.496 * Y + 0.399 * Z
    joint(f"Slat.{s}", c, c - 0.287 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Dispatch case",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/march-deserters/command-leech-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


B = group("Root")
H = group("Head")
iron = finish("Black iron", (0.048, 0.041, 0.039), 0.851, 0.414)
bronze = finish("Worn rivet", (0.246, 0.147, 0.079), 0.764, 0.373)
edge = finish("Razor edge", (0.452, 0.398, 0.344), 0.736, 0.322)
paper = finish("Folding writ", (0.436, 0.307, 0.198), 0.017, 0.878)
stain = finish("Lampblack", (0.133, 0.071, 0.034), 0.021, 0.937)
wax = finish("Order wax", (0.246, 0.032, 0.018), 0.127, 0.472)
wire = finish("Command thread", (0.872, 0.043, 0.011), 0.096, 0.376, 1.056)
wire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.872,
    0.043,
    0.011,
    1,
)


def seal(c, d, w, size=0.054):
    t = d.cross(Z)
    oval(c, t * size, d * 0.024, Z * size, wax, w, 16, 8)
    ring(c + 0.017 * d, t * size * 0.736, Z * size * 0.736, 0.005, w, bronze, 18, 5)
    arc([c + 0.029 * d + 0.019 * Z, c + 0.029 * d - 0.017 * Z], 0.005, w, bronze)


def uv(x, y):
    return (x / 480, 1 - y / 720)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


h = group("Helm")


def body(t):
    return head.lerp(mouth, t) + sin(pi * t) * (0.049 * X - 0.169 * Z)


arc([body(j / 8) for j in range(9)], lambda t: 0.113 - 0.041 * t, H, wax, 28, 16)
for j in range(14):
    t = j / 14
    d = (body(t + 0.01) - body(t)).normalized()
    a = d.cross(Z).normalized()
    b = a.cross(d)
    r = 0.113 - 0.041 * t
    ring(body(t), a * r, b * r, 0.012, H, wax if j % 4 else bronze, 15, 6)
oval(mouth, 0.136 * X, 0.108 * F, 0.115 * Z, iron, h, 19, 11)
for z, r, m in [(0, 0.109, bronze), (0.071, 0.094, bronze), (0.091, 0.076, wax)]:
    ring(mouth + z * F, r * X, r * Z, 0.014, h, m, 22, 7)
for j in range(11):
    d = cos(tau * j / 11) * X + sin(tau * j / 11) * Z
    p = mouth + 0.083 * F + 0.084 * d
    arc([p, p + 0.077 * F - 0.027 * d], lambda t: 0.014 * (1.02 - t), h, edge, 5, 6)
for s in sides:
    bead(mouth + 0.079 * F + 0.092 * s * X + 0.046 * Z, 0.019, h, wire)
oval(root + 0.154 * Z, 0.697 * X, 0.697 * Y, 0.712 * Z, panel, B, 57, 28, uv(228, 307))


def dome(a, v):
    return (
        root
        + 0.154 * Z
        + 0.696 * (sin(a) * X + cos(a) * F) * cos(v)
        + 0.714 * Z * sin(v)
    )


for i in range(14):
    a = tau * i / 14
    tube(lambda u: dome(a, -0.525 + 1.94 * u), 0.022, B, bronze, 24, 6)
    tube(lambda u: dome(a + 0.029, -0.532 + 1.932 * u), 0.011, B, stain, 24, 5)
    for j in range(9):
        bead(
            dome(a, -0.47 + 0.176 * j) + 0.016 * (sin(a) * X + cos(a) * F),
            0.012,
            B,
            edge,
        )
for v in [-0.451, -0.104, 0.464, 1.011]:
    tube(lambda t: dome(t * tau, v), 0.021, B, bronze, 55, 6)
    tube(lambda t: dome(t * tau, v - 0.034), 0.011, B, stain, 55, 5)

for a in [0, 0.911, -0.911, 1.783, -1.783, 2.621, -2.621]:
    d = sin(a) * X + cos(a) * F
    v = Z.cross(d)
    back = abs(a) > 2.4
    w = group(f"Slat.{1 if a>0 else -1}") if back else B
    c = dome(a, 0.514) + 0.039 * d

    def page(t, u, l=0):
        torn = 0.153 * max(0, 1 - abs(u - 0.411) * 7) if a == 0 else 0.032 * sin(9 * u)
        k = t * (0.449 - torn + 0.016 * sin(56 * u) + l * 0.012)
        return (
            c
            + v * (u - 0.5) * 0.257
            + (0.063 * sin(3 * t) + (0.251 if back else 0.083) * t * t + 0.008 * l) * d
            - k * Z
        )

    for i in range(4):
        grid(
            13,
            29,
            lambda t, u: (page(1 - t, u, i), w, uv(132 + 35 * u, 303 - 44 * t)),
            paper if i % 3 else panel,
        )
    for u in [0.037, 0.499, 0.973]:
        tube(lambda t: page(t, u, 3) + 0.004 * d, 0.007, w, stain, 16, 5)
    for j in range(12):
        t = 0.173 + 0.056 * j
        tube(
            lambda u: page(t, 0.084 + 0.821 * u, 3) + 0.003 * d, 0.002, w, stain, 10, 4
        )
    seal(c + 0.044 * d, d, w)
for j in range(8):

    def leaf(t, v):
        return (
            root
            + (0.171 + 0.018 * sin(j)) * (2 * t - 1) * X
            + (0.446 * v - 0.233) * Y
            + (0.876 + 0.011 * j - 0.094 * (v - 0.41) ** 2 + 0.021 * sin(4 * t)) * Z
        )

    grid(
        11,
        12,
        lambda t, v: (leaf(t, v), B, uv(218 + 71 * t, 172 + 37 * v)),
        paper if j % 2 else stain,
        True,
    )
    tube(lambda t: leaf(t, 0), 0.005, B, paper)
for u in [0.271, 0.783]:
    tube(lambda t: leaf(u, t) + 0.013 * Z, 0.011, B, wax)
for i, (a, k, q, h, d, s) in legs.items():
    v = d.cross(Z)
    u = group(f"Leg.{i}")
    w = group(f"Shin.{i}")
    g = group(f"Spike.{i}")
    for p, b, r, f in [(a, k, 0.094, u), (k, q, 0.068, w)]:
        e = (b - p).normalized()
        o = v.cross(e)
        arc([p, b], r, f, iron, 8, 12)
        for t in [0.131, 0.211, 0.791, 0.871]:
            ring(p.lerp(b, t), r * v, r * o, 0.011, f, bronze, 15, 6)
        for z in sides:
            arc([p + 0.891 * z * r * o, b + 0.891 * z * r * o], 0.014, f, bronze)
        oval(b, 0.113 * v, 0.109 * o, 0.093 * e, iron, f)
        for z in sides:
            ring(b + 0.092 * z * v, 0.066 * o, 0.066 * e, 0.017, f, bronze)
            bead(b + 0.113 * z * v, 0.039, f, bronze)
        if p == k and i // 2 != 1:
            grid(
                7,
                5,
                lambda t, y: (
                    p.lerp(b, 0.141 + 0.701 * t) - r * o + v * 0.053 * (2 * y - 1),
                    f,
                    uv(204 + 14 * y, 398 + 39 * t),
                ),
                paper,
            )
    arc([q, h], lambda t: 0.071 * (1 - t), g, edge, 8, 9)
    e = (h - q).normalized()
    for t in [0.141, 0.271]:
        ring(q.lerp(h, t), v * 0.061, v.cross(e) * 0.061, 0.012, g, bronze)
arc([mouth, mark], 0.008, group("Thread"), wire, 8, 6)
seal(mark, F, group("Stamp"), 0.097)
ring(mark, 0.274 * X, 0.274 * Y, 0.008, group("Stamp"), wire, 36, 6)

mesh.finish("Borrow Authority")
counts = dict(Idle=107, Move=44, Attack=88, Hit=27, Victory=94, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    listen = beat("Idle", 0.079, 0.274, 0.551, 0.911)
    raise_head = cue(2, 24, 32, 43)
    bite = cue(29, 43, 51, 72)
    reel = cue(44, 58, 62, 83)
    hit = beat("Hit", 0.019, 0.142, 0.251, 0.631)
    shake = beat("Hit", 0.203, 0.472, 0.617, 0.903)
    call = beat("Victory", 0.059, 0.229, 0.709, 0.969)
    echo = beat("Victory", 0.243, 0.447, 0.517, 0.781)
    sink = beat("Yield", 0.061, 0.723)
    slack = beat("Yield", 0.253, 0.947)
    shift = V(
        (
            0.019 * sin(p) + 0.039 * walk * cos(p) - 0.116 * hit,
            0.026 * cos(p) + 0.097 * raise_head - 0.225 * bite + 0.047 * hit,
            0.024 * sin(2 * p)
            - 0.039 * walk * cos(2 * p)
            + 0.089 * raise_head
            - 0.087 * bite
            - 0.042 * hit
            + 0.077 * call
            - 0.163 * sink,
        )
    )
    key("Root", Q(), shift)
    for i, (a, k, q, h, d, s) in legs.items():
        phase = p + pi * ((i + i // 2) % 2) + 0.107 * (i // 2)
        target = (
            q
            + walk * (0.191 * cos(phase) * Y + 0.144 * max(0, sin(phase)) ** 2 * Z)
            + d * 0.137 * sink
        )
        u, v, slide = solve(a, k, q, a + shift, target, d + 0.347 * Z)
        key(f"Leg.{i}", u, slide)
        key(f"Shin.{i}", u.inverted() @ v)
        key(f"Spike.{i}", v.inverted())
        key(f"Tip.{i}", Q())
    tilt = Q(
        Z,
        0.103 * sin(p)
        + 0.287 * listen
        + 0.287 * hit
        - 0.183 * shake
        + 0.361 * call * sin(3 * p)
        + 0.167 * slack,
    ) @ Q(
        X,
        0.056 * cos(2 * p)
        - 0.206 * raise_head
        + 0.173 * bite
        - 0.341 * hit
        - 0.254 * echo
        + 0.172 * slack,
    )
    key("Head", tilt)
    key(
        "Helm",
        Q(
            Y,
            0.238 * sin(2 * p)
            + 0.186 * walk * cos(p)
            + 0.611 * raise_head
            - 0.419 * bite
            + 0.269 * reel
            - 0.453 * hit
            + 0.477 * call
            - 0.314 * sink,
        ),
    )
    for s in sides:
        key(
            f"Slat.{s}",
            Q(
                X,
                0.074 * sin(p + s)
                + 0.173 * walk * cos(p + s)
                + 0.366 * raise_head
                - 0.096 * bite
                + 0.274 * reel
                + 0.313 * hit
                + 0.219 * call
                - 0.123 * slack,
            ),
        )
    start = head + shift + tilt @ (mouth - head)
    key(
        "Thread",
        (mark - mouth).rotation_difference(mark - start),
        start - mouth - shift,
    )
    key("Stamp", Q(Z, 0.174 * sin(2 * p)), -shift)
    for n, scale in [
        ("Thread", (mark - start).length / (mark - mouth).length * cue(23, 43, 53, 69)),
        ("Stamp", cue(40, 43, 53, 66)),
    ]:
        b = rig.pose.bones[n]
        b.scale = (0.002 + 0.998 * scale,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
