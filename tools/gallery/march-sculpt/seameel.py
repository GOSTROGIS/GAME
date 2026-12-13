"""Seam Eel · Heth’s slipping knot.
blender -b -t 1 -P seameel.py -- /tmp/seam_eel/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1237)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/seam_eel.png"
h.front = scale = paint("Unlit silk", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
eye = ink("Cardinal eye", (0.924, 0.086, 0.018), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 760, 1 - v / 1140


arm = bpy.data.armatures.new("Unravelled")
rig = h.rig = bpy.data.objects.new("Seam Eel", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return x * X + d * F + z * Z


# The centreline follows the S of the painting in profile. Alternating
# bends in depth keep each turn visible when seen down the snout.
guide = [
    P(-0.039, -0.102, 0.017),
    P(0.092, 0.171, 0.136),
    P(0.139, 0.172, 0.236),
    P(0.097, 0.034, 0.302),
    P(-0.066, -0.164, 0.328),
    P(-0.187, -0.29, 0.418),
    P(-0.262, -0.271, 0.512),
    P(-0.151, -0.119, 0.602),
    P(0.219, 0.108, 0.621),
    P(0.176, 0.277, 0.678),
    P(0.144, 0.314, 0.781),
    P(0.136, 0.207, 0.871),
    P(-0.016, 0.024, 0.883),
    P(-0.219, -0.183, 0.901),
    P(-0.289, -0.287, 1.009),
    P(-0.164, -0.198, 1.104),
    P(-0.078, -0.009, 1.162),
    P(0.034, 0.211, 1.207),
]
# Resample by arc length to avoid stretching joints around tight bends.
samples = [path(guide, j / 500) for j in range(501)]
dist = [0]
for a, b in zip(samples, samples[1:]):
    dist.append(dist[-1] + (b - a).length)
from bisect import bisect_right


def line(t):
    d = min(1, max(0, t)) * dist[-1]
    i = min(499, bisect_right(dist, d) - 1)
    return samples[i].lerp(samples[i + 1], (d - dist[i]) / (dist[i + 1] - dist[i]))


def axes(t):
    forward = (line(t + 0.003) - line(t - 0.003)).normalized()
    normal = -(X - forward * forward.x).normalized()
    normal = Q(forward, 0.52 * sin(t * 15 - 0.26)) @ normal
    return forward, normal, forward.cross(normal)


def size(t):
    return h.smooth(
        [0.006, 0.021, 0.062, 0.071, 0.083, 0.067, 0.091, 0.085, 0.089, 0.053, 0.014],
        t * 10,
    )


N = 32
points = [line(i / N) for i in range(N + 1)]


def name(j):
    return "Head" if j >= N - 1 else f"Seam.{j:02d}"


for j in range(N):
    joint(name(j), points[j], points[j + 1], name(j - 1) if j else "Root")


def bind(t):
    j = max(1, min(N - 1, round(t * N)))
    return mix(name(j - 1), name(j), ease((t * N - j + 0.471) / 0.942))


eyes = []
# Sixteen real blinking eyes, a single row following one selvage.
for i, j in enumerate([8, 9, 10, 11, 12, 13, 14, 15, 22, 23, 24, 25, 26, 27, 28, 29]):
    t = (j + 0.5) / N
    f, n, u = axes(t)
    n = Q(f, 0.377) @ n
    u = f.cross(n)
    q = line(t) + n * size(t) * 0.487 + u * 0.012
    label = f"Eye.{i:02d}"
    joint(label, q, q + u * 0.024, name(j))
    eyes.append((t, q, f, n, u, label))
needle = points[-1]
axis = (F + X * 0.074 + Z * 0.147).normalized()
metal = (X - axis * axis.x).normalized()
tall = axis.cross(metal)
joint("Needle", needle, needle + axis * 0.234, "Head")
bobbin = needle + axis * 0.14
joint("Knot", bobbin, bobbin - Z * 0.068, "Needle")
for i in range(6):
    q = line(0.156 + i * 0.143)
    joint(f"Silk.{i}", q, q - F * 0.116, name(int((0.156 + i * 0.143) * N)))
loop = P(0, 0.011, 0.048)
joint("Loop", loop, loop + Y * 0.09, "Root")
joint("Pull", loop, loop + Z * 0.081, "Root")
joint("Tie", loop + Y * 0.016, loop + Y * 0.016 + Z * 0.04, "Root")
for i in range(4):
    q = bobbin.lerp(loop, 0.24 + 0.18 * i)
    joint(f"Filament.{i}", q, q + Z * 0.047, "Root")
h.sculpt()
scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.339
oil = layer("Black satin", 0.287, 0.211)
edge = layer("Frayed edge", 0.497, 0.137)
red = ink("Cochineal", (0.317, 0.009, 0.003), 0.379, 0.134, 0.121)
burn = ink("Taut loop", (0.969, 0.019, 0.006), 0.341, 0.129, 1.073)
cord = ink("Thread", (0.612, 0.021, 0.006), 0.391, 0.203, 0.287)
ox = ink("Garnet", (0.093, 0.004, 0.002), 0.426)
stitch = ink("Gold stitch", (0.317, 0.148, 0.052), 0.296, 0.451)
lid = ink("Lash", (0.059, 0.019, 0.011), 0.47)
white = ink("Eye white", (0.451, 0.274, 0.141), 0.318)
honey = ink("Honey iris", (0.557, 0.187, 0.019), 0.244, 0.287, 0.18)
shaft = ink("Silver needle", (0.648, 0.537, 0.404), 0.245, 0.791)
pewter = ink("Needle shadow", (0.154, 0.108, 0.061), 0.274, 0.696)
shine = ink("Reflected red", (0.516, 0.159, 0.031), 0.243, 0.473, 0.243)
drop = ink("Tear", (0.521, 0.391, 0.181), 0.203, 0.52, 0.04, 0.659)


# Elliptical bellies with a narrow doubled edge and combed black sheen.
def field(t, v):
    f, n, u = axes(t)
    r = size(t)
    a = v * tau
    x = 0.471 * cos(a) * r
    z = sin(a) * r
    flutter = 0.036 * sin(39 * a + 149 * t) + 0.018 * sin(67 * a + 21 * t)
    p = line(t) + (n * x + u * z) * (1 + flutter)
    return (
        p,
        bind(t),
        uv(278 + 69 * sin(t * 11) + 18 * cos(a), 213 + 54 * sin(a) + 28 * cos(t * 31)),
    )


grid(168, 41, field, scale)
for k in range(36):
    v = (k + 0.5) / 36
    t0 = rf(0.026, 0.186)
    tube(
        lambda t: field(t0 + (1 - t0) * t, v + 0.011 * sin(28 * t + k))[0],
        lambda t: 0.0015 * sin(t * pi) ** 0.61,
        lambda t: bind(t0 + (1 - t0) * t),
        oil,
        93,
        4,
        lambda t, v: uv(337 + 31 * cos(tau * v), 191 + 46 * t),
    )
for s in sides:
    for i in range(3):
        v = 0.25 * s + 0.033 * i
        tube(
            lambda t: field(t, v)[0],
            lambda t: 0.0024 * sin(t * pi) ** 0.39,
            bind,
            red if i == 0 else ox,
            96,
            5,
        )
# A butted seam zigzags down the reverse edge opposite the eyes.
for i in range(75):
    a = 0.083 + i * 0.0117

    def seam(t):
        return field(a + 0.011 * t, 0.5 + 0.062 * sin(t * tau))[0] - axes(a)[1] * 0.002

    tube(seam, 0.002, lambda t: bind(a + 0.011 * t), ox if i % 3 else red, 11, 4)
    bead(seam(0.247), 0.0034, bind(a), stitch, 6)
# Brocade around each eyelid remains full size when the bright part blinks.
for i, (t, q, f, n, u, label) in enumerate(eyes):
    w = group(label)
    back = group(name(int(t * N)))
    oval(q - n * 0.004, f * 0.049, n * 0.016, u * 0.028, lid, back, 21, 10)
    oval(q + n * 0.009, f * 0.041, n * 0.014, u * 0.023, white, w, 19, 10)
    oval(q + n * 0.017, f * 0.021, n * 0.012, u * 0.021, honey, w, 20)
    ring(q + n * 0.021, f * 0.021, u * 0.021, 0.0023, w, bronze, 19, 5)
    for j in range(13):
        v = f * cos(j * tau / 13) + u * sin(j * tau / 13)
        tube(lambda a: q + n * 0.026 + v * (0.009 + 0.01 * a), 0.00084, w, shine, 3, 4)
    oval(q + n * 0.028, f * 0.012, n * 0.005, u * 0.012, pupil, w, 13, 8)
    bead(q + n * 0.032 - f * 0.005 + u * 0.008, 0.0037, w, sun)
    bead(q + n * 0.032 + f * 0.007 - u * 0.004, 0.0019, w, white)
    for s in sides:
        for j in range(3):

            def brow(a):
                return (
                    q
                    + f * (a - 0.5) * 0.096
                    + u * s * (0.023 + j * 0.006) * sin(a * pi)
                    + n * (0.006 + 0.014 * sin(pi * a) - 0.005 * j)
                )

            tube(
                brow,
                lambda a: 0.0042 + 0.0021 * sin(a * pi),
                w if not j else back,
                red if j == 0 else lid,
                14,
                6,
            )
        for j in range(5):
            p = brow(0.283 + 0.103 * j)
            arc(
                [p, p + u * s * 0.006 + n * 0.003, p + u * s * 0.012 - f * 0.006],
                0.0011,
                back,
                stitch if j % 2 else ox,
                5,
                4,
            )
    p = q - u * 0.024 + n * 0.021
    arc([p, p - Z * 0.018 + n * 0.006, p - Z * 0.042 + n * 0.008], 0.0011, back, drop)
    oval(p - Z * 0.043 + n * 0.008, X * 0.002, Y * 0.002, Z * 0.004, stitch, back, 6, 4)
# Thin translucent fans of stitches with long independent flyaway threads.
for j in range(6):
    t0 = 0.156 + j * 0.143
    parent = f"Silk.{j}"
    for side in sides:
        for i in range(16):
            a = t0 + (i - 8) * 0.0063
            f, n, u = axes(a)
            q = field(a, 0.25 * side)[0]
            span = rf(0.104, 0.279) if j else rf(0.024, 0.056)
            tip = (
                q
                - f * span
                + u * side * rf(0.043, 0.093)
                + n * rf(-0.043, 0.056)
                - Z * (0.062 if j in (1, 4) else 0.028)
            )
            if j == 0:
                tip.z = max(0.138, tip.z)
            pts = [
                q,
                q + u * side * 0.034 - f * 0.024,
                q + u * side * 0.061 - f * span * 0.67 + n * 0.008,
                tip,
            ]

            def fringe(t):
                return path(pts, t) + n * 0.007 * t * sin(14 * t + i)

            def hinge(t):
                w = ease((t - 0.076) * 1.42)
                return tuple((b, m * (1 - w)) for b, m in bind(a)) + ((parent, w),)

            tube(
                fringe,
                lambda t: rf(0.0028, 0.0041) * (1 - t) ** 0.72,
                hinge,
                cord if i % 4 == 0 else ox if i % 3 else red,
                15,
                4,
            )
    for j0 in range(3):
        q = line(t0) + X * 0.023
        d = rf(0.141, 0.238) if j else 0.052
        pts = [
            q,
            q - Z * d * 0.79 + X * 0.011,
            q - Z * d + Y * 0.047,
            q - Z * d * 0.88 + Y * 0.131 + X * 0.021,
            q - Z * d * 0.41 + Y * 0.153,
        ]
        arc(pts, 0.0017, group(parent), red if j0 else cord, 18, 4)
# The hollow eye is a continuous, oval slot, threaded through from the near side.
nw = group("Needle")
tube(
    lambda t: needle + axis * (t * 0.111 - 0.008),
    lambda t: 0.014 - 0.006 * t,
    nw,
    shaft,
    9,
    13,
)
ring(bobbin, axis * 0.041, tall * 0.012, 0.0041, nw, shaft, 36, 7)
ring(bobbin, axis * 0.038, tall * 0.009, 0.0013, nw, pewter, 36, 5)
tube(
    lambda t: needle + axis * (0.177 + 0.087 * t),
    lambda t: 0.0071 * (1 - t),
    nw,
    shaft,
    12,
    11,
)
for j in range(6):
    r = 0.0136 - 0.00082 * j
    ring(needle + axis * (0.006 * j), tall * r, metal * r, 0.002, nw, brass, 16, 5)
knot = group("Knot")
for i in range(3):
    ring(
        bobbin - tall * 0.011 + axis * (i - 1) * 0.0041,
        metal * 0.013,
        tall * 0.014,
        0.0019,
        knot,
        cord,
    )
# A strand from the eye to the back edge of the noose. Four guide
# joints let the loose thread trail the moving tip.
leaders = ["Knot"] + [f"Filament.{i}" for i in range(4)] + ["Tie"]
for s in sides:

    def lead(t):
        return bobbin.lerp(loop + Y * 0.016, t) + X * s * 0.011 * sin(pi * t)

    def weight(t):
        j = min(4, int(t * 5))
        return mix(leaders[j], leaders[j + 1], 5 * t - j)

    tube(lead, 0.0019, weight, cord if s == 1 else red, 49, 5)
lw = group("Loop")
for i in range(3):
    r = 0.016 - 0.00032 * i
    tube(
        lambda t: loop
        + X * r * cos(t * tau)
        + Y * r * sin(t * tau)
        + Z * 0.00017 * sin(t * 37 * tau + i * tau / 3),
        0.00014,
        lw,
        burn if i == 0 else red,
        120,
        5,
    )
for i in range(16):
    n = Q(Z, i * tau / 16) @ X
    ring(loop + n * 0.016, n * 0.00079, n.cross(Z) * 0.00047, 0.0001, lw, cord, 11, 4)
# Twelve crossing filaments draw toward the exact centre of the knot.
for j in range(12):
    u = j * tau / 12

    def pull(t):
        a = u + 0.716 * t
        d = 0.015 * (1 - t)
        return loop + P(cos(a) * d, sin(a) * d, 0.0027 * sin(t * pi) + 0.003 * t)

    tube(
        pull,
        lambda t: 0.000122 * (1 - 0.69 * t),
        group("Pull"),
        burn if j % 2 else cord,
        13,
        5,
    )
# Loose red scraps contact the road at the tail.
for j in range(10):
    pts = [points[0], points[0] + P(rf(-0.09, 0.09), rf(-0.042, 0.126), -0.013)]
    for i in range(10):
        a = tau * (i / 8) + 0.55 * j
        pts.append(
            P(
                0.07 * cos(a) + 0.114 * sin(0.64 * j),
                0.092 * sin(a) - 0.141 + 0.097 * cos(j),
                0.0046 + 0.0017 * (1 + sin(i)),
            )
        )
    arc(pts, 0.0014, group("Root"), red if j % 3 else cord, 36, 4)
oval(points[0] - Z * 0.0085, X * 0.021, Y * 0.026, Z * 0.008, ox, group("Root"))
h.finish("A voice in the hem")
counts = (88, 38, 78, 22, 94, 66)


def pose(clip, t, p, key, beat):
    def at(*f):
        return beat("Attack", *(v / 78 for v in f))

    def scaled(label, q, shift, size):
        key(label, q, shift)
        bone = rig.pose.bones[label]
        bone.scale = size
        bone.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(clip)
                ]
            ),
        )

    rest = clip == "Idle"
    drift = beat("Idle", 0.178, 0.347, 0.476, 0.771)
    move = clip == "Move"
    draw = at(0, 19, 25, 38)
    cast = at(4, 22, 41, 67)
    snap = at(29, 41, 41, 53)
    quiet = at(43, 52, 59, 74)
    hurt = beat("Hit", 0, 0.164, 0.229, 0.574)
    recoil = beat("Hit", 0.172, 0.466, 0.528, 1)
    show = beat("Victory", 0.068, 0.343, 0.514, 0.803)
    bow = beat("Victory", 0.456, 0.726, 0.817, 0.977)
    fall = beat("Yield", 0.031, 0.591)
    fray = beat("Yield", 0.322, 0.757)
    still = beat("Yield", 0.624, 0.936)
    air = sin(p) * rest
    key(
        "Root",
        Q(
            Z,
            0.074 * air
            + 0.134 * sin(p) * move
            - 0.147 * draw
            + 0.167 * hurt
            + 0.229 * show
            - 0.177 * fray,
        ),
    )
    # Work in absolute angles and propagate the change between adjacent
    # links. This maintains each segment length through the swimming wave.
    previous = Q(
        Z,
        0.074 * air
        + 0.134 * sin(p) * move
        - 0.147 * draw
        + 0.167 * hurt
        + 0.229 * show
        - 0.177 * fray,
    )
    previousRoot = previous
    pos = previous @ points[0]
    for i in range(N):
        u = (i + 0.5) / N
        a = sin(p - 9 * u) * rest
        swim = sin(p * 2 - 11 * u) * move
        ripple = sin(p - 13 * u) * move
        lag = sin(u * 8)
        forward = (
            0.067 * a
            + 0.107 * swim
            + 0.038 * ripple
            + 0.076 * drift
            - 0.141 * draw
            + 0.249 * cast
            + 0.297 * snap
            - 0.157 * quiet
            - 0.296 * hurt
            + 0.196 * recoil
            - 0.139 * show
            + 0.351 * bow
            + 0.482 * fall
            + 0.229 * fray
        )
        sideways = (
            0.097 * a
            + 0.145 * ripple
            + 0.081 * swim
            + 0.116 * drift
            - 0.124 * draw
            - 0.083 * cast
            + 0.081 * snap
            + 0.296 * hurt
            - 0.186 * recoil
            - 0.28 * show
            + 0.191 * bow
            + 0.233 * fray
        )
        twist = (
            0.128 * a
            + 0.156 * ripple
            + 0.09 * swim
            + 0.126 * drift
            - 0.176 * draw
            + 0.097 * cast
            - 0.267 * snap
            + 0.134 * quiet
            + 0.112 * recoil
            - 0.196 * show
            + 0.167 * fray
        )
        gain = ease(u * 5)
        q = (
            Q(Z, twist * gain)
            @ Q(Y, sideways * gain)
            @ Q(X, forward * gain + 0.199 * lag * (fray + hurt + show))
        )
        key(name(i), previous.inverted() @ q)
        pos += q @ (points[i + 1] - points[i])
        previous = q
    shaftQ = Q(
        Z,
        0.17 * air
        + 0.162 * drift
        + 0.156 * move * sin(p)
        - 0.187 * draw
        + 0.173 * hurt
        - 0.136 * show
        - 0.09 * fray,
    ) @ Q(
        X,
        0.059 * air
        + 0.041 * move * sin(p * 2)
        + 0.12 * draw
        + 0.284 * cast
        + 0.334 * snap
        - 0.42 * hurt
        + 0.281 * recoil
        - 0.179 * show
        + 0.323 * bow
        + 0.298 * fray,
    )
    rot = previous.inverted() @ shaftQ
    key("Needle", rot)
    key(
        "Knot",
        Q(
            Y,
            0.417 * air
            + 0.537 * move * sin(p)
            + 0.376 * draw
            - 0.732 * snap
            + 0.477 * hurt
            + 0.197 * show
            + 0.67 * fray,
        ),
    )
    for i, (u, q, f, n, v, label) in enumerate(eyes):
        frame = 8 + 3 * (i // 2)
        ordinary = beat(
            "Idle",
            0.089 + 0.019 * i,
            0.134 + 0.019 * i,
            0.159 + 0.019 * i,
            0.221 + 0.019 * i,
        )
        if i % 4 == 0:
            ordinary += beat("Idle", 0.709, 0.746, 0.787, 0.869)
        shut = (
            at(frame - 4, frame, 45 + i, 51 + i)
            + ordinary
            + hurt
            + 0.447 * recoil
            + bow * 0.59
            + still
        )
        aperture = max(
            0.047, 1 - 0.953 * shut - 0.117 * (sin(p * 2 + u * 12) + 1) * move
        )
        scaled(label, Q(), V(), (1, aperture, 1))
    for i in range(6):
        key(
            f"Silk.{i}",
            Q(
                Y,
                0.094 * sin(p - i) * rest
                + 0.206 * sin(p * 2 - i) * move
                + 0.271 * draw
                - 0.216 * cast
                + 0.267 * quiet
                - 0.245 * hurt
                + 0.181 * show
                + 0.131 * fray,
            )
            @ Q(
                X,
                -0.079 * air
                + 0.119 * drift
                + 0.016 * move
                + 0.113 * snap
                + 0.131 * hurt
                + 0.214 * show
                - 0.111 * still,
            ),
        )
    # The marked circle reaches full size before the last pair closes.
    # The thread passes the perimeter, then cinches onto its centre.
    extend = at(3, 22, 44, 67)
    close = at(30, 41, 61, 71)
    breadth = 0.016 * (1 - extend) + 0.758 * extend * (1 - close) + 0.044 * close
    target = loop.lerp(P(0, 2.16, 0.066), extend)
    scaled(
        "Loop",
        previousRoot.inverted(),
        previousRoot.inverted() @ target - loop,
        (breadth / 0.016,) * 3,
    )
    pull = 0.092 + 46 * at(31, 37, 38, 43)
    scaled(
        "Pull",
        previousRoot.inverted(),
        previousRoot.inverted() @ target - loop,
        (pull,) * 3,
    )
    tied = target + Y * breadth
    key(
        "Tie",
        previousRoot.inverted(),
        previousRoot.inverted() @ tied - (loop + Y * 0.016),
    )
    end = pos + shaftQ @ (bobbin - needle)
    for i in range(4):
        u = (i + 1) * 0.2
        origin = bobbin.lerp(loop, 0.24 + 0.18 * i)
        point = end.lerp(tied, u) + sin(pi * u) * P(
            0.082 * sin(u * 7 + p) * (1 - snap),
            0.087 * (1 - extend),
            -0.096 * (1 - extend),
        )
        point.z = max(point.z, 0.049)
        key(
            f"Filament.{i}",
            previousRoot.inverted(),
            previousRoot.inverted() @ point - origin,
        )


bake(rig, counts, pose)
