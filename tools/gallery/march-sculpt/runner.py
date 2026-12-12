"""Rebind the painted Fence Runner. A lifted ruff throws five wooden barbs."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z
from portrait import portrait, finish, material
from measured import paint, uv
from stride import plant

body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 40481
rig = body.find_armature()
from reverse_paint import repaint

repaint(body, "fence_runner")
# The far rump has a dedicated UV island projected onto empty ground in
# the original reverse study. Keep its paint within the brush and haunch.
mesh = body.data
layer = mesh.uv_layers.active.data
for poly in mesh.polygons:
    if poly.material_index != 1:
        continue
    for l in poly.loop_indices:
        x, y, z = mesh.vertices[mesh.loops[l].vertex_index].co
        if x < -0.17:
            layer[l].uv = (
                0.652 - 0.284 * (z - 0.588) - 0.241 * (x + 0.47) + 0.092 * (y + 0.14),
                0.573 + 0.471 * (z - 0.588) + 0.23 * (y + 0.14) + 0.094 * (x + 0.47),
            )


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def limb(p):
    if p.x < 0.15 or p.y > 0.28:
        return "Hind.1" if p.y > 0.235 or p.x > -0.1 else "Hind.-1"
    return "Fore.-1" if p.y < -0.115 else "Fore.1"


legs = {
    "Fore.-1": (
        (0.312, -0.21, 0.624),
        (0.157, -0.156, 0.364),
        (0.421, -0.19, 0.083),
        (0.535, -0.17, 0.018),
    ),
    "Fore.1": (
        (0.331, 0.04, 0.636),
        (0.296, 0.055, 0.322),
        (0.514, -0.026, 0.082),
        (0.62, -0.025, 0.018),
    ),
    "Hind.-1": (
        (-0.181, 0.046, 0.634),
        (-0.416, 0.138, 0.295),
        (-0.388, 0.02, 0.073),
        (-0.348, 0.03, 0.012),
    ),
    "Hind.1": (
        (-0.072, 0.238, 0.642),
        (-0.104, 0.32, 0.276),
        (0.119, 0.338, 0.076),
        (0.193, 0.336, 0.015),
    ),
}
soles = {
    n: min(v.co.z for v in body.data.vertices if limb(v.co) == n and v.co.x > -0.45)
    for n in legs
}
print("Soles", soles)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, p, q, parent):
    b = bones.get(n) or bones.new(n)
    b.use_connect = False
    b.head = p
    b.tail = q
    b.parent = bones[parent]


for n, (a, b, c, d) in legs.items():
    joint(n, a, b, "Root")
    joint(n + ".Lower", b, c, n)
    joint(n + ".Foot", c, d, n + ".Lower")
joint("Tail", (-0.225, -0.07, 0.701), (-0.49, -0.22, 0.46), "Root")
joint("Brush", (-0.49, -0.22, 0.46), (-0.57, -0.32, 0.15), "Tail")
joint("Neck", (0.189, -0.071, 0.715), (0.44, -0.15, 0.68), "Root")
joint("Head", (0.418, -0.15, 0.673), (0.78, -0.162, 0.5), "Neck")
for s in [-1, 1]:
    joint(
        "Ear." + str(s),
        (0.533, -0.156 + s * 0.097, 0.759),
        (0.455, -0.156 + s * 0.172, 1.023),
        "Head",
    )
joint("Dorsal detail", (0.014, 0, 0.777), (-0.22, 0, 0.921), "Root")
quills = {}
for i in range(5):
    a = V((0.08 + 0.042 * i, (i - 2) * 0.069 - 0.06, 0.856 - abs(i - 2) * 0.028))
    d = V((-0.422 + 0.036 * i, 0.04 * (i - 2), 0.157 + 0.016 * i))
    quills["Briar." + str(i)] = (a, d)
    joint("Briar." + str(i), a, a + d, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
for o in list(bpy.context.scene.objects):
    if o.type != "MESH" or o.find_armature() != rig:
        continue
    o.vertex_groups.clear()
    groups = {b.name: o.vertex_groups.new(name=b.name) for b in rig.data.bones}
    for v in o.data.vertices:
        p = v.co
        x, y, z = p
        n = limb(p)
        tail = ease((-0.235 - x) / 0.226) * max(
            ease((z - 0.32) / 0.174), ease((0.012 - y) / 0.15)
        )
        tuft = ease((0.61 - z) / 0.27)
        face = ease((x - 0.298) / 0.224) * ease((z - 0.224) / 0.163)
        # Reduce the melted ears and muzzle to a core within the new skull.
        p += (V((0.479, -0.158, 0.632)) - p) * face * 0.84
        p.z -= soles[n] * ease((0.33 - z) / 0.15) * (1 - tail)
        p.z += tail * tuft * 0.073
        z = p.z
        lower = ease((0.446 - z) / 0.21)
        foot = ease((0.213 - z) / 0.123)
        leg = ease((0.635 - z) / 0.29) * (1 - tail) * (1 - face)
        neck = ease((x - 0.125) / 0.221) * (1 - face)
        parts = {
            n: leg * (1 - lower),
            n + ".Lower": leg * lower * (1 - foot),
            n + ".Foot": leg * lower * foot,
            "Head": face,
            "Tail": tail * (1 - tuft),
            "Brush": tail * tuft,
            "Neck": neck * (1 - leg),
            "Root": max(0, 1 - tail - leg) * (1 - face - neck),
        }
        pairs = sorted(parts.items(), key=lambda e: -e[1])[:4]
        for k, w in pairs:
            if w > 0:
                groups[k].add([v.index], w / sum(t for _, t in pairs), "REPLACE")

brush = portrait(rig)
rng = random.Random(153)
ink = material("Smoked black", (0.017, 0.009, 0.006))
wax = material("Chestnut", (0.293, 0.102, 0.024))
cream = material("Buff", (0.52, 0.376, 0.232))
rust = material("Russet", (0.172, 0.061, 0.014))
bark = material("Blackthorn", (0.078, 0.031, 0.012))
amber = material("Resin", (0.98, 0.314, 0.026))
light = material("Reflection", (1, 0.95, 0.8))
painted = paint(
    "Winter pelt", Path(bpy.data.filepath).parent / "march-concepts/fence_runner.webp"
)


def oval(n, c, r, mat):
    return brush.grid(
        n,
        lambda u, v: V(c)
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                -r[2] * cos(pi * v),
            )
        ),
        18,
        12,
        mat,
    )


def lock(a, d, r, m, bend=0.008):
    brush.tube(
        "Guard",
        lambda t: a + d * t + Z * bend * sin(pi * t),
        lambda t: r * (1 - t) ** 1.48 + 0.00014,
        m,
        6,
    )


# Forehead, cheek, taper of the bridge and paired whisker pads.
levels = [
    (0.334, 0.65, 0.104, 0.13),
    (0.435, 0.657, 0.161, 0.157),
    (0.518, 0.647, 0.167, 0.174),
    (0.594, 0.644, 0.154, 0.159),
    (0.643, 0.628, 0.127, 0.125),
    (0.692, 0.592, 0.082, 0.081),
    (0.754, 0.551, 0.058, 0.052),
    (0.801, 0.528, 0.041, 0.036),
    (0.814, 0.528, 0.004, 0.005),
]


def skull(u, v):
    x, z, r, h = levels[round(u * 8)]
    return V((x, -0.156 + r * cos(v * tau), z - h * sin(v * tau)))


face = brush.grid("Vulpine mask", skull, 8, 44, painted)


def pigment(i):
    p = face.data.vertices[i].co
    return (
        0.791 + (p.x - 0.553) * 0.23 + (p.y + 0.156) * 0.205,
        0.49 + 0.437 * (p.z - 0.65),
    )


uv(face, pigment)
oval("Leather nose", (0.805, -0.156, 0.534), (0.031, 0.041, 0.029), ink)
for s in (-1, 1):
    brush.bone = "Head"
    c = V((0.643, -0.156 + s * 0.099, 0.667))
    oval("Socket", c, (0.03, 0.026, 0.023), ink)
    optic = c + V((0.017, 0.012 * s, 0))
    oval("Honey iris", optic, (0.016, 0.014, 0.014), amber)
    oval("Slit", optic + V((0.013, 0.006 * s, 0)), (0.005, 0.005, 0.012), ink)
    oval("Glint", optic + V((0.014, 0.009 * s, 0.007)), (0.0036,) * 3, light)
    lock(
        c + V((0.038, -0.028 * s, 0.005)),
        V((-0.114, s * 0.085, 0.047)),
        0.014,
        bark,
        0.017,
    )
    for j in [-1, 1]:
        brush.tube(
            "Canthus",
            lambda t: c
            + V(
                (
                    0.034 - 0.061 * t,
                    s * (-0.032 + 0.072 * t),
                    0.028 * (t - 0.46) + j * 0.022 * sin(pi * t),
                )
            ),
            lambda t: 0.002 + 0.005 * sin(pi * t),
            ink if j < 0 else rust,
            14,
        )
    oval("Whisker bed", (0.752, -0.156 + s * 0.033, 0.526), (0.05, 0.029, 0.024), cream)
    brush.tube(
        "Lip",
        lambda t: V(
            (
                0.682 + 0.115 * t,
                -0.156 + s * (0.079 - 0.034 * t),
                0.546 - 0.085 * t + 0.05 * t * t,
            )
        ),
        lambda t: 0.0035 * sin(pi * t) + 0.0005,
        ink,
    )
    for j in range(7):
        lock(
            V((0.757, -0.156 + s * 0.056, 0.528 + rng.uniform(-0.014, 0.012))),
            V(
                (
                    rng.uniform(-0.15, -0.05),
                    s * rng.uniform(0.104, 0.172),
                    rng.uniform(-0.081, 0.01),
                )
            ),
            0.0008,
            cream,
        )
    for j in range(95):
        f = rng.random()
        lock(
            V(
                (
                    rng.uniform(0.52, 0.625),
                    -0.156 + s * rng.uniform(0.092, 0.127),
                    0.564 + 0.118 * f,
                )
            ),
            V(
                (
                    rng.uniform(-0.19, -0.073),
                    s * rng.uniform(0.05, 0.16),
                    -0.101 + 0.131 * f,
                )
            ),
            rng.uniform(0.004, 0.014),
            (
                rng.choice([cream, cream, rust])
                if f < 0.5
                else rng.choice([rust, wax, bark])
            ),
        )
    brush.bone = "Ear." + str(s)

    def ear(u, v, inner=False):
        w = 2 * v - 1
        return V(
            (
                0.527 - 0.075 * u + 0.048 * w * w + (0.012 if inner else 0),
                -0.156 + s * (0.096 + 0.083 * u + 0.09 * w * (1 - u**1.75)),
                0.724 + 0.304 * u - 0.016 * w * w,
            )
        )

    for i, m in enumerate([bark, cream, ink]):
        brush.grid(
            "Ear cup",
            lambda u, v: ear(
                0.06 * i + u * (1 - 0.104 * i), 0.094 * i + v * (1 - 0.188 * i)
            )
            + X * 0.006 * i,
            16,
            13,
            m,
        )
    for j in range(27):
        lock(
            ear(rng.uniform(0.11, 0.56), rng.random()),
            V((0.019, s * rng.uniform(-0.039, 0.04), 0.101)),
            0.007,
            rng.choice([cream, wax, bark]),
        )


# Blackthorn sprigs have alternating hooked branchlets and an exposed pale tip.
def sprig(a, d, r):
    lock(a, d, r, bark, 0.012)
    lock(a + d * 0.78 + Z * 0.007, d * 0.22, 0.0033, cream, 0)
    for j in range(4):
        t = 0.22 + 0.144 * j
        b = a + d * t + Z * 0.011
        h = V((0.039, (-1) ** j * 0.036, 0.057 - j * 0.005))
        lock(b, h, r * 0.37, rust)
        lock(b + h * 0.59, V((-0.034, 0.01, 0.037)), 0.003, bark)


brush.bone = "Dorsal detail"
for j in range(26):
    x = rng.uniform(-0.21, 0.3)
    y = rng.uniform(-0.18, 0.147)
    sprig(
        V((x, y, 0.741 + 0.108 * cos(5 * x) - 0.41 * abs(y))),
        V((rng.uniform(-0.454, -0.189), y * 0.51, rng.uniform(0.13, 0.294))),
        rng.uniform(0.007, 0.016),
    )
for k, (a, d) in quills.items():
    brush.bone = k
    sprig(a, d, 0.021)
for j in range(132):
    t = rng.random()
    brush.bone = "Tail" if t < 0.5 else "Brush"
    lock(
        V(
            (
                -0.344 - 0.229 * t,
                -0.171 - 0.111 * t + rng.uniform(-0.126, 0.126),
                0.75 - 0.402 * t,
            )
        ),
        V((rng.uniform(-0.242, -0.112), rng.uniform(-0.07, 0.07), -0.079 - 0.135 * t)),
        rng.uniform(0.008, 0.019),
        rng.choice([rust, bark, cream, wax]),
        0.034,
    )
finish(body, rig, None)
rig.rotation_mode = "XYZ"
rig.rotation_euler.z = -pi / 2

counts = {"Idle": 78, "Move": 22, "Attack": 52, "Hit": 16, "Victory": 62, "Yield": 48}


def pose(name, t, p, key, beat):
    run = name == "Move"
    idle = sin(p) * (name == "Idle")
    load = beat("Attack", 0.02, 0.301, 0.347, 0.474)
    flick = beat("Attack", 0.305, 0.452, 0.473, 0.643)
    recoil = beat("Attack", 0.443, 0.59, 0.646, 0.923)
    flinch = beat("Hit", 0.01, 0.27, 0.36, 0.99)
    sit = beat("Yield", 0.06, 0.845)
    listen = beat("Victory", 0.051, 0.382, 0.775, 0.989)
    shift = (
        Z
        * (
            0.012 * idle
            - 0.053 * run * (1 + cos(2 * p))
            - 0.089 * load
            - 0.084 * flick
            - 0.047 * recoil
            - 0.062 * flinch
            - 0.147 * sit
        )
        + X * (-0.084 * load + 0.106 * flick - 0.089 * flinch - 0.086 * sit)
        + Y * (0.032 * sin(p) * run + 0.044 * load)
    )
    key("Root", Q(), shift)
    key(
        "Neck",
        Q(
            Y,
            0.033 * idle
            + 0.184 * load
            + 0.402 * flick
            - 0.186 * recoil
            + 0.087 * run * sin(2 * p)
            - 0.428 * listen
            + 0.212 * sit,
        )
        @ Q(Z, -0.268 * load + 0.164 * flinch),
    )
    key(
        "Head",
        Q(Z, 0.208 * load + 0.297 * listen * cos(2 * p) + 0.076 * idle)
        @ Q(Y, 0.094 * flick - 0.126 * flinch - 0.096 * listen + 0.119 * sit)
        @ Q(X, 0.276 * listen + 0.191 * flinch),
    )
    for s in [-1, 1]:
        key(
            "Ear." + str(s),
            Q(Y, -0.33 * (run * abs(sin(p)) + load) - 0.832 * flick - 0.37 * sit)
            @ Q(
                X,
                s
                * (
                    0.154 * idle
                    + 0.35 * flinch
                    + 0.32 * recoil
                    + 0.213 * listen * sin(3 * p + s)
                ),
            ),
        )
    key(
        "Tail",
        Q(
            Z,
            0.18 * idle
            + 0.242 * run * sin(p)
            + 0.378 * load
            - 0.24 * recoil
            + 0.379 * flinch
            + 0.396 * listen * sin(2 * p),
        )
        @ Q(Y, 0.254 * run + 0.452 * flick + 0.236 * load + 0.49 * sit + 0.56 * listen),
    )
    key(
        "Brush",
        Q(
            Z,
            0.173 * idle
            + 0.29 * run * sin(p - 0.4)
            - 0.316 * flick
            + 0.26 * listen * sin(2 * p - 0.57),
        )
        @ Q(Y, 0.238 * flick + 0.229 * sit),
    )
    key(
        "Dorsal detail",
        Q(Y, 0.086 * idle + 0.594 * load - 0.081 * flick + 0.196 * flinch),
    )
    for j, (k, (a, d)) in enumerate(quills.items()):
        u = ease((t * 52 - 21 - 0.4 * j) / 9) if name == "Attack" else 0
        flight = max(0, (t * 52 - 21 - 0.4 * j) / 9) if name == "Attack" else 0
        rotate = beat("Attack", 0.261 + j * 0.005, 0.426 + j * 0.005, 0.815, 0.916)
        # The barbs fall behind the player and return under the ruff to reset.
        hide = beat("Attack", 0.659, 0.746, 0.911, 0.982)
        forward = flight * (1 - hide) if t < 0.78 else 0
        dest = V((1.566, 0.091 * (j - 2), 0.747 + 0.041 * j))
        offset = (dest - a) * forward + Z * (
            0.31 * 4 * u * (1 - u) * (1 - hide) - 0.196 * hide
        )
        key(k, Q(Y, 0.819 * load + 2.88 * rotate - 0.087 * idle), offset)
        thorn = rig.pose.bones[k]
        thorn.scale = (1 - 0.9999 * beat("Attack", 0.604, 0.661, 0.903, 0.989),) * 3
        thorn.keyframe_insert("scale", frame=round(t * counts[name]))
    for n in legs:
        fore = n.startswith("Fore")
        travel = V()
        if run:
            phase = p + pi * (fore == n.endswith(".1"))
            travel = X * (-0.118 * cos(phase)) + Z * (0.117 * max(0, sin(phase)) ** 2)
        if name == "Attack" and fore:
            start = 0.147 if n.endswith(".1") else 0.291
            travel = X * 0.141 * beat(
                "Attack", start, start + 0.205, 0.678, 0.953
            ) + Z * (
                0.084
                * beat("Attack", start, start + 0.09, start + 0.123, start + 0.205)
                + 0.063 * beat("Attack", 0.682, 0.79, 0.825, 0.949)
            )
        if fore:
            travel += X * 0.12 * sit
        plant(legs, key, n, travel - shift)


bake(rig, counts.values(), pose)
