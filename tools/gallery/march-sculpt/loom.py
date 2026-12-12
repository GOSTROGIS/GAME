"""Rush Loom Spider. Bound cane limbs and a flexible woven dorsal fan."""

from pathlib import Path
import bpy, sys, random
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv
from stride import plant

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 16836
rig = body.find_armature()
bpy.data.objects.remove(body, do_unlink=True)
bpy.data.objects.remove(bpy.data.objects["Icosphere"], do_unlink=True)
brush = portrait(rig)
rng = random.Random(455)
r = rng.uniform
front = paint("Striped reed", folder / "march-concepts/rush_loom_spider.webp")
back = paint(
    "Silt stained reverse", folder / "march-back-paintings/rush_loom_spider-rear.webp"
)
rust = material("Oxidation", (0.218, 0.064, 0.021))
rim = material("Dew on cane", (0.167, 0.107, 0.073))
rim.roughness = 0.3
rim.metallic = 0.08
ink = material("Umber", (0.032, 0.013, 0.007))
shell = material("Carapace", (0.123, 0.053, 0.025))
reed = material("Pondweed", (0.125, 0.108, 0.017))
eye = material("Jet", (0.009, 0.003, 0.002))
eye.roughness = 0.144
glint = material("Reflected reed", (0.95, 0.603, 0.246))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, a, b, parent):
    j = bones.get(n) or bones.new(n)
    j.use_connect = False
    j.head = a
    j.tail = b
    j.parent = bones[parent] if parent else None


center = V((0, 0, 0.374))
joint("Root", center, center + Z * 0.125, None)
joint("Head", (0, -0.072, 0.401), (0, -0.342, 0.339), "Root")
joint("Belly", (0, 0.053, 0.407), (0, 0.372, 0.468), "Root")
joint("Loom", (0, -0.031, 0.475), (0, -0.031, 0.817), "Root")
legs = {}
for s in (-1, 1):
    for j in range(4):
        n = f"Leg.{j}.{s}"
        y = (-0.171, -0.079, 0.032, 0.142)[j]
        a = V((s * 0.083, y, 0.36))
        k = V(
            (
                s * (0.21, 0.32, 0.331, 0.223)[j],
                (-0.336, -0.197, 0.182, 0.337)[j],
                (0.405, 0.518, 0.552, 0.439)[j],
            )
        )
        h = V(
            (
                s * (0.325, 0.543, 0.564, 0.374)[j],
                (-0.536, -0.314, 0.298, 0.565)[j],
                0.064,
            )
        )
        p = h - Z * 0.0637 + V((s * 0.019, h.y * 0.061, 0))
        legs[n] = (a, k, h, p)
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, p, n + ".Lower")
        bones.remove(bones[n + ".Tarsus"])
    joint(f"Palp.{s}", (s * 0.041, -0.311, 0.339), (s * 0.047, -0.397, 0.261), "Head")
    joint(
        f"Fang.{s}", (s * 0.047, -0.397, 0.261), (s * 0.031, -0.397, 0.189), f"Palp.{s}"
    )
for j in range(3):
    joint(f"Reed.{j}", (0, 0, 0.657), (0, -0.261, 0.657), "Root")
bpy.ops.object.mode_set(mode="OBJECT")


def tube(a, b, r0, r1, m, k=9, bend=V()):
    brush.tube(
        "Shaft",
        lambda t: a.lerp(b, t) + bend * sin(pi * t),
        lambda t: r0 * (1 - t) + r1 * t,
        m,
        k,
    )


def ball(c, radii, m):
    return brush.grid(
        "Bead",
        lambda u, v: c
        + V(
            (
                radii[0] * cos(tau * u) * sin(pi * v),
                radii[1] * sin(tau * u) * sin(pi * v),
                -radii[2] * cos(pi * v),
            )
        ),
        14,
        10,
        m,
    )


def grain(o, center, w=0.052, h=0.074):
    uv(
        o,
        lambda i: (
            center[0]
            + w * sin(o.data.vertices[i].co.x * 24 + o.data.vertices[i].co.y * 11),
            1
            - center[1]
            + h * sin(18 * o.data.vertices[i].co.z + 7 * o.data.vertices[i].co.y),
        ),
    )
    return o


def binding(c, d, size, m=ink):
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    brush.tube(
        "Hitch",
        lambda t: c + size * (x * cos(t * tau) + y * sin(t * tau)),
        lambda t: 0.0031,
        m,
        14,
    )


def cane(a, b, w):
    d = b - a
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)

    def surf(u, v):
        return (
            a
            + d * v
            + w
            * (1 - 0.319 * v + 0.042 * cos(9 * tau * u))
            * (x * cos(tau * u) + y * sin(tau * u))
            + x * 0.015 * sin(pi * v)
        )

    rod = brush.grid("Reed", surf, 20, 13, back)
    uv(
        rod,
        lambda i: (0.683 + 0.037 * cos(tau * (i % 21) / 20), 0.761 - (i // 21) * 0.031),
    )
    for t in (0.08, 0.36, 0.682, 0.945):
        p = a + d * t + x * 0.015 * sin(pi * t)
        binding(p, d, w * (1 - 0.28 * t))
        binding(p + d.normalized() * 0.006, d, w * (1.032 - 0.28 * t), rim)
        tube(p + x * w, p + x * w * 1.68 - d * 0.083, 0.004, 0.0001, rim, 4)
    for j in range(3):
        brush.tube(
            "Grain",
            lambda t: surf(0.319 * j, t),
            lambda t: 0.0016,
            ink if j else rim,
            12,
        )


for n, (a, k, h, p) in legs.items():
    brush.bone = n
    cane(a, k, 0.025)
    grain(ball(k, (0.024, 0.024, 0.024), front), (0.456, 0.531))
    brush.bone = n + ".Lower"
    cane(k, h, 0.019)
    brush.bone = n + ".Foot"
    tube(h, p, 0.014, 0.00017, ink)
brush.bone = "Root"
base = grain(ball(center, (0.133, 0.201, 0.104), back), (0.511, 0.511))
brush.bone = "Belly"
bulb = V((0, 0.187, 0.438))
grain(ball(bulb, (0.164, 0.223, 0.163), back), (0.51, 0.491), 0.116, 0.113)
for j in range(8):
    for i in range(14):
        a = tau * (i + 0.5 * (j % 2)) / 14
        u = 0.34 + j * 0.262
        ray = V((cos(a), 0, sin(a)))
        p = bulb + ray * 0.161 * sin(u) + Y * 0.222 * cos(u)
        grain(
            ball(p, (0.034, 0.054, 0.025), back),
            (0.451 + i * 0.006, 0.442 + j * 0.014),
            0.033,
            0.027,
        )
        tube(p, p + Y * 0.064 + ray * 0.034, 0.004, 0.0002, rim, 5)
for s in (-1, 1):
    tube(
        bulb + Y * 0.194 + X * 0.036 * s,
        bulb + Y * 0.287 + X * 0.052 * s - Z * 0.064,
        0.024,
        0.001,
        ink,
    )
brush.bone = "Head"
grain(
    ball(V((0, -0.207, 0.377)), (0.129, 0.155, 0.096), front),
    (0.456, 0.408),
    0.068,
    0.047,
)
for s in (-1, 1):
    for j in range(4):
        p = V(
            (
                s * (0.018 + 0.027 * j),
                -0.359 + 0.006 * j * j,
                0.383 + 0.022 * sin(pi * j / 3),
            )
        )
        w = 0.018 - 0.0025 * j
        ball(p, (w * 1.32,) * 3, rim)
        ball(p - Y * 0.01, (w * 1.08,) * 3, eye)
        ball(p - Y * (w + 0.007) + Z * w * 0.48 - X * 0.004, (0.0036,) * 3, glint)
    for i in range(24):
        p = V((s * r(0.063, 0.119), r(-0.283, -0.18), r(0.35, 0.412)))
        tube(
            p,
            p + V((0.042 * s, -0.092, r(-0.063, 0.045))),
            0.004,
            0.0001,
            reed if i % 3 else rim,
            5,
            -Y * 0.012,
        )
    brush.bone = f"Palp.{s}"
    grain(
        ball(V((s * 0.046, -0.361, 0.296)), (0.037, 0.048, 0.053), front),
        (0.454, 0.501),
    )
    for i in range(8):
        a = tau * i / 8
        tube(
            V((s * 0.046, -0.369, 0.333)),
            V((s * 0.048, -0.392, 0.253)),
            0.004,
            0.002,
            rim,
            8,
            V((cos(a), sin(a), 0)) * 0.038,
        )
    brush.bone = f"Fang.{s}"
    tube(
        V((s * 0.047, -0.397, 0.261)),
        V((s * 0.02, -0.411, 0.187)),
        0.017,
        0.0002,
        ink,
        12,
        V((s * 0.01, -0.011, 0)),
    )
# Split rushes over a fan of curved ribs, woven over and under every other rib.
brush.bone = "Loom"


def sheet(u, v):
    spread = 0.038 + 0.284 * v
    return V(
        (
            (2 * u - 1) * spread + 0.085 * v * v,
            -0.051 + 0.315 * (1 - u) * v - 0.066 * sin(pi * v),
            0.458 + 0.424 * v + 0.106 * v * sin(u * pi) - 0.092 * v * u,
        )
    )


for j in range(13):
    u = j / 12
    brush.tube(
        "Warp",
        lambda t: sheet(u, t),
        lambda t: 0.009 - 0.005 * t,
        rim if j % 2 else shell,
        30,
    )
    if j % 3 == 0:
        p = sheet(u, 1)
        tube(
            p,
            p + V((0.184, 0.164, -0.126)),
            0.004,
            0.00014,
            reed,
            16,
            V((0.018, -0.04, 0.036)),
        )
for j in range(24):
    v = 0.12 + 0.037 * j

    def weave(t):
        return sheet(t, v) + Y * ((-1) ** j * 0.009 * cos(12 * pi * t))

    brush.grid(
        "Weft",
        lambda t, u: weave(t) + Z * ((2 * u - 1) * 0.006),
        60,
        2,
        (shell, reed, rim, ink)[j % 4],
    )
    brush.tube("Fibre", lambda t: weave(t) + Z * 0.005, lambda t: 0.0023, rim, 54)
    if j % 3 == 1:
        p = weave(1)
        tube(
            p,
            p + V((r(0.069, 0.197), 0.043, r(-0.123, 0.031))),
            0.004,
            0.0003,
            reed,
            17,
            Z * 0.026,
        )
for j in range(3):
    brush.bone = f"Reed.{j}"
    p = V((0, 0, 0.657))
    tube(p, p + Y * 0.214, 0.0004, 0.012, glint, 10)
    tube(p + Y * 0.099, p + Y * 0.265, 0.005, 0.0002, reed, 9, X * 0.005)
finish(base, rig, None)


def pose(name, t, p, key, beat):
    run = name == "Move"
    idle = (name == "Idle") * sin(p)
    load = beat("Attack", 0.01, 0.337, 0.373, 0.476)
    snap = beat("Attack", 0.377, 0.486, 0.557, 0.917)
    bow = beat("Yield", 0.073, 0.867)
    hit = beat("Hit", 0.01, 0.23, 0.34, 0.987)
    win = beat("Victory", 0.051, 0.365, 0.795, 0.999)
    shift = V(
        (
            0.017 * run * sin(p) - 0.051 * load,
            0.011 * idle + 0.058 * load + 0.044 * hit - 0.086 * snap,
            0.013 * idle
            + 0.021 * run * sin(2 * p)
            - 0.051 * load
            - 0.084 * snap
            - 0.035 * hit
            - 0.132 * bow
            + 0.044 * win,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(Z, 0.134 * idle - 0.291 * load)
        @ Q(X, 0.055 * idle + 0.173 * snap - 0.137 * hit - 0.253 * win + 0.19 * bow),
    )
    key(
        "Belly",
        Q(
            X,
            0.083 * idle
            + 0.097 * run * sin(p)
            + 0.34 * load
            - 0.2 * snap
            + 0.161 * hit
            - 0.143 * bow,
        ),
    )
    key(
        "Loom",
        Q(
            Y,
            0.076 * idle
            + 0.089 * run * sin(p)
            - 0.614 * load
            + 0.246 * snap
            - 0.392 * hit
            + 0.63 * bow
            + 0.39 * win * sin(3 * p),
        )
        @ Q(X, -0.231 * load + 0.454 * snap - 0.354 * bow),
    )
    b = rig.pose.bones["Loom"]
    b.scale = (1 - 0.48 * load + 0.21 * snap, 1, 1)
    b.keyframe_insert("scale", frame=round(68 * t) if name == "Attack" else 0)
    for s in (-1, 1):
        key(
            f"Palp.{s}",
            Q(Z, s * (0.432 * load + 0.251 * idle + 0.552 * win - 0.089 * bow)),
        )
        key(
            f"Fang.{s}",
            Q(X, 0.176 * idle + 0.473 * load - 0.362 * snap + 0.83 * bow + 0.417 * win),
        )
    for j in range(3):
        n = f"Reed.{j}"
        flight = beat("Attack", (30 + j) / 68, 41 / 68, 0.68, 0.83)
        f = beat("Attack", (28 + j) / 68, (31 + j) / 68, 40 / 68, 42 / 68)
        key(
            n,
            Q(Z, (j - 1) * 0.11),
            V(
                (
                    (j - 1) * 0.161 * flight,
                    -1.212 * flight,
                    (j - 1) * 0.088 * flight - 0.047 * flight,
                )
            ),
        )
        b = rig.pose.bones[n]
        b.scale = (0.0001 + 0.9999 * f,) * 3
        b.keyframe_insert("scale", frame=round(68 * t) if name == "Attack" else 0)
    for n, (_, _, h, _) in legs.items():
        i = int(n.split(".")[1])
        phase = p + pi * ((i % 2) == (h.x > 0))
        step = Y * (0.104 * run * cos(phase)) + Z * (
            0.093 * run * max(0, sin(phase)) ** 2
        )
        if i == 0:
            step += Z * (0.217 * load + 0.151 * win) - Y * (0.086 * snap + 0.074 * load)
        plant(legs, key, n, step - shift)


bake(rig, (96, 28, 68, 18, 70, 56), pose)
