"""Rime Ferret · The thaw carried home. Blender 4.3 -- rime_ferret/model.glb."""

import bpy, sys, random
from math import sin, cos, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as abbey
from harbor_mesh import (
    P,
    grid,
    oval,
    tube,
    bead,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    solve,
    ink,
    umber,
    bronze,
    iron,
    ease,
)

front = abbey.front = paint(
    "Winter coat",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/winter_marrow/rime-ferret-v1.png",
)
front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.684
rig = abbey.rig = bpy.data.objects.new(
    "Rime Ferret", bpy.data.armatures.new("Winter Marrow")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = abbey.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 0)
R = abbey.R = turn @ X
F = abbey.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(942)


from harbor_mesh import ivory, jet, shine, sand, mink, honey

rf = rng.uniform


def uv(x, y):
    return x / 800, 1 - y / 450


def tint(name, rgb, rough=0.69, shine=0, alpha=1):
    m = material(name, rgb)
    m.roughness = rough
    if shine or alpha < 1:
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = shine
        b.inputs["Roughness"].default_value = rough
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            m.surface_render_method = "BLENDED"
    return m


snow = tint("Frost tips", (0.61, 0.575, 0.51))
ash = tint("Ash grey", (0.255, 0.234, 0.21))
cream = tint("Pale ruff", (0.419, 0.375, 0.331))
dusk = tint("Moult", (0.127, 0.099, 0.08))
pad = tint("Paw leather", (0.089, 0.043, 0.037))
blue = tint("Glacial bone", (0.103, 0.244, 0.406), 0.34)
navy = tint("Marrow core", (0.036, 0.079, 0.142), 0.47)
ice = tint("Ice edge", (0.419, 0.697, 0.819), 0.24, 0.096)
glint = tint("Snowsky", (0.891, 0.931, 0.996), 0.14, 0.46)
clear = tint("Meltwater", (0.109, 0.306, 0.536), 0.081, 0.023, 0.206)


def arc(points, r, w, m, n=10, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def taper(r):
    return lambda t: r * (1.03 - t * t)


def lock(p, d, r, w, m, n=4):
    # Raked guard hairs, arched off the surface and tapering to a single fine tip.
    tube(
        lambda t: p + d * t + Z * r * 1.32 * sin(t * pi),
        lambda t: r * (1.035 - t) * (0.632 + 0.617 * sin(pi * t)),
        w,
        m,
        3,
        n,
    )


root = P(0, 0, 0.443)
shoulder = P(0, 0.367, 0.418)
hip = P(0, -0.345, 0.509)
head = P(0, 0.691, 0.669)
look = Q(Z, 0.263)


def H(x, y, z):
    return head + look @ P(x, y, z)


L = look @ R
D = look @ F
abbey.root_at(root, head)
joint("Withers", shoulder, shoulder + F * 0.13, "Root")
joint("Haunch", hip, hip - F * 0.108, "Root")
joint("Jaw", H(0, 0.061, -0.066), H(0, 0.22, -0.13), "Head")
lip = H(0, 0.216, -0.127)
joint("Melt", lip, lip - Z * 0.118, "Jaw")
for s in sides:
    joint(
        f"Pinna.{s}", H(s * 0.102, -0.005, 0.067), H(s * 0.155, -0.024, 0.141), "Head"
    )
    joint(f"Lid.{s}", H(s * 0.075, 0.123, 0.014), H(s * 0.083, 0.15, -0.017), "Head")
legs = {}
for s in sides:
    for fore in (True, False):
        name = ("Fore" if fore else "Rear") + f".{s}"
        if fore:
            a = P(0.108 * s, 0.362, 0.43)
            k = P(0.143 * s, 0.303 + 0.051 * s, 0.222)
            h = P(0.174 * s, 0.434 + 0.084 * s, 0.063)
        else:
            a = P(0.097 * s, -0.377, 0.47)
            k = P(0.132 * s, -0.245 - 0.029 * s, 0.251)
            h = P(0.139 * s, -0.501 - 0.052 * s, 0.061)
        legs[name] = (s, fore, a, k, h)
        joint(name, a, k, "Root")
        joint(name + ".Shin", k, h, name)
        joint(name + ".Paw", h, h + F * 0.127, name + ".Shin")
tail = [
    P(*p)
    for p in [
        (0, -0.502, 0.505),
        (-0.054, -0.691, 0.461),
        (-0.168, -0.847, 0.376),
        (-0.328, -0.928, 0.291),
        (-0.476, -0.909, 0.244),
        (-0.611, -0.806, 0.229),
        (-0.687, -0.64, 0.239),
        (-0.718, -0.455, 0.278),
    ]
]
for i in range(7):
    joint(f"Brush.{i}", tail[i], tail[i + 1], "Haunch" if not i else f"Brush.{i-1}")
abbey.sculpt()
ribs = [
    (-0.561, 0.482, 0.016, 0.026),
    (-0.503, 0.496, 0.114, 0.118),
    (-0.386, 0.511, 0.161, 0.155),
    (-0.257, 0.524, 0.149, 0.161),
    (-0.126, 0.507, 0.128, 0.149),
    (0.008, 0.467, 0.115, 0.137),
    (0.146, 0.421, 0.126, 0.151),
    (0.282, 0.404, 0.139, 0.159),
    (0.393, 0.428, 0.144, 0.157),
    (0.51, 0.508, 0.127, 0.156),
    (0.601, 0.588, 0.118, 0.145),
    (0.679, 0.651, 0.091, 0.097),
    (0.727, 0.66, 0.034, 0.041),
]


def rib(t, v):
    d, z, a, b = profile(ribs, t)
    w = (
        mix("Haunch", "Root", ease((d + 0.416) / 0.396))
        if d < 0
        else (
            mix("Root", "Withers", ease(d / 0.342))
            if d < 0.367
            else mix("Withers", "Head", ease((d - 0.367) / 0.305))
        )
    )
    return P(a * cos(v), d, z + b * sin(v)), w


def fur(t, v):
    p, w = rib(t, tau * v)
    d, z, a, b = profile(ribs, t)
    x = 268 + 294 * (d + 0.377)
    y = (
        path([149, 138, 127, 119, 124, 138, 167, 184, 185, 171, 149, 127, 121], t)
        - sin(tau * v) * 21
    )
    return p, w, uv(x, y)


grid(68, 44, fur, front)
for j in range(2430):
    t = rf(0.039, 0.943)
    v = rf(0, tau)
    p, w = rib(t, v)
    n = P(cos(v), 0, sin(v))
    flow = (rib(t - 0.035, v)[0] - p).normalized()
    m = rng.choice(
        (snow, cream, cream, ash, ash, dusk)
        if sin(v) > -0.4
        else (ash, dusk, dusk, cream)
    )
    lock(
        p - n * 0.002,
        flow * rf(0.032, 0.076) + n * rf(0.004, 0.015) - Z * rf(0.001, 0.017),
        rf(0.0014, 0.0048),
        w,
        m,
    )
# Twelve individually forked vertebral crests with a dark central keel and lit edge.
for i in range(12):
    t = 0.112 + i * 0.058
    p, w = rib(t, pi / 2)
    tangent = (rib(t + 0.008, pi / 2)[0] - rib(t - 0.008, pi / 2)[0]).normalized()
    up = tangent.cross(R)
    a = 0.385 + 0.699 * sin(pi * i / 12)

    def T(x, y, z):
        return p + (R * x + tangent * y + up * z) * a

    oval(p, T(0.026, 0, 0) - p, tangent * 0.063 * a, up * 0.031 * a, navy, w, 17, 8)
    for s in sides:
        arc(
            [
                T(0.027 * s, 0.051, 0.005),
                T(0.019 * s, 0, 0.044),
                T(0.012 * s, -0.044, 0.055),
                T(0, -0.071, 0.102),
            ],
            lambda t: 0.015 * a * (1.02 - t**3),
            w,
            blue,
            14,
            8,
        )
        arc(
            [
                T(0.037 * s, 0.033, 0.017),
                T(0.024 * s, 0, 0.052),
                T(0.012 * s, -0.046, 0.06),
                T(0, -0.071, 0.102),
            ],
            taper(0.003 * a),
            w,
            ice,
        )
        arc(
            [
                T(0, -0.033, 0.051),
                T(0.048 * s, -0.026, 0.033),
                T(0.085 * s, -0.039, 0.001),
                T(0.104 * s, -0.056, -0.031),
            ],
            taper(0.012 * a),
            w,
            blue,
        )
        arc(
            [
                T(0, -0.033, 0.063),
                T(0.048 * s, -0.026, 0.044),
                T(0.085 * s, -0.039, 0.01),
                T(0.104 * s, -0.056, -0.029),
            ],
            taper(0.0028 * a),
            w,
            ice,
        )
    arc(
        [T(0, 0.064, 0), T(0, 0.001, 0.031), T(0, -0.041, 0.049), T(0, -0.069, 0.097)],
        taper(0.022 * a),
        w,
        blue,
        13,
        8,
    )


def tw(t):
    u = max(0, min(6, 7 * t - 0.5))
    i = min(5, int(u))
    return mix(f"Brush.{i}", f"Brush.{i+1}", u - i)


def brush(t, v):
    p = path(tail, t)
    d = (path(tail, min(1, t + 0.001)) - path(tail, max(0, t - 0.001))).normalized()
    x = Z.cross(d).normalized()
    y = d.cross(x)
    r = path([0.062, 0.086, 0.091, 0.101, 0.102, 0.086, 0.067, 0.006], t)
    return (
        p + (x * cos(tau * v) + y * sin(tau * v)) * r,
        tw(t),
        uv(247 + 120 * t, 118 + 36 * v),
    )


grid(69, 36, brush, front)
for j in range(1290):
    t = rf(0.018, 0.986)
    v = rf(0, 1)
    p, w, _ = brush(t, v)
    n = (p - path(tail, t)).normalized()
    d = (p - brush(t - 0.018, v)[0]).normalized()
    lock(
        p - n * 0.003,
        d * rf(0.037, 0.107) + n * rf(0.009, 0.024),
        rf(0.0019, 0.0065),
        w,
        rng.choice(
            (snow, snow, cream) if t > 0.845 else (snow, cream, cream, ash, ash, dusk)
        ),
    )
for name, (s, fore, a, k, h) in legs.items():
    hi = name
    low = name + ".Shin"
    foot = name + ".Paw"
    toes = group(foot)

    # Broad upper joint, tucked elbow and a distinct backward break at the hock.
    if fore:
        curve = [
            a + Z * 0.093,
            a,
            (a + k) * 0.5,
            k,
            k.lerp(h, 0.28),
            k.lerp(h, 0.715),
            h,
            h - Z * 0.023,
        ]
        wide = [0.026, 0.078, 0.069, 0.055, 0.064, 0.049, 0.034, 0.019]
    else:
        curve = [
            a + Z * 0.133,
            a,
            (a + k) * 0.5,
            k,
            k.lerp(h, 0.3) - F * 0.039 + Z * 0.027,
            k.lerp(h, 0.631) - F * 0.055 + Z * 0.042,
            h,
            h - Z * 0.027,
        ]
        wide = [0.039, 0.098, 0.103, 0.083, 0.064, 0.05, 0.038, 0.019]

    def weights(t):
        if t < 0.345:
            return mix("Withers" if fore else "Haunch", hi, ease(t / 0.316))
        if t > 0.792:
            return mix(low, foot, ease((t - 0.792) / 0.222))
        return mix(hi, low, ease((t - 0.316) / 0.226))

    tube(
        lambda t: path(curve, t),
        lambda t: path(wide, t),
        weights,
        front,
        34,
        18,
        lambda t, v: uv(
            (439 if fore else 228) + 15 * v, (212 if fore else 149) + 95 * t
        ),
    )
    for j in range(155):
        t = rng.uniform(0.05, 0.818)
        v = rng.uniform(0, tau)
        d = (path(curve, t + 0.02) - path(curve, t - 0.02)).normalized()
        y = d.cross(R).normalized()
        p = path(curve, t) + path(wide, t) * (R * cos(v) + y * sin(v))
        lock(
            p,
            d * (0.052 - 0.024 * ease((t - 0.646) / 0.137))
            + P(0.007 * cos(v), -0.016, -0.008),
            rng.uniform(0.002, 0.006),
            weights(t),
            rng.choice((snow, ash, cream, dusk)),
            4,
        )
    start = len(abbey.verts)
    c = h + P(0, 0.03, -0.024 if fore else -0.022)
    oval(c, R * 0.052, F * 0.077, Z * 0.039, front, toes, 16, 10, uv(449, 331))
    oval(c - Z * 0.023, R * 0.036, F * 0.044, Z * 0.015, pad, toes, 12, 6)
    for j in range(-2, 3):
        toe = c + P(0.023 * j, 0.074 - 0.0065 * j * j, -0.011)
        oval(
            toe,
            R * 0.014,
            F * 0.037,
            Z * 0.026,
            front,
            toes,
            11,
            8,
            uv(452 + j * 3, 338),
        )
        oval(toe - Z * 0.014, R * 0.012, F * 0.017, Z * 0.013, pad, toes, 9, 5)
        arc(
            [
                toe + P(0, 0.021, 0.004),
                toe + P(0.002 * j, 0.039, -0.002),
                toe + P(0.004 * j, 0.048, -0.021),
            ],
            taper(0.0073),
            toes,
            sand,
            7,
            6,
        )
# Fur climbs from the low chin to the temples, leaving the orbital hollows dark.
rose = tint("Shell pink", (0.328, 0.148, 0.113), 0.46)
russet = tint("Ear fold", (0.155, 0.068, 0.042))
nostril = tint("Nostril", (0.038, 0.012, 0.009), 0.417)
skull = group("Head")
muzzle = [
    (-0.116, 0.016, 0.007, 0.016),
    (-0.063, 0.013, 0.103, 0.114),
    (0.005, 0.012, 0.135, 0.133),
    (0.063, 0.001, 0.128, 0.117),
    (0.117, -0.019, 0.107, 0.099),
    (0.152, -0.04, 0.083, 0.072),
    (0.19, -0.062, 0.068, 0.049),
    (0.219, -0.071, 0.048, 0.035),
    (0.242, -0.076, 0.018, 0.018),
]


def face(t, v):
    d, z, a, b = profile(muzzle, t)
    u = sin(tau * v)
    x = a * cos(tau * v)
    return H(x, d, z + b * u), skull, uv(602 + (d + 0.108) * 156, 113 - 19 * u + 32 * d)


grid(47, 40, face, front)
for i in range(1652):
    t = rf(0.054, 0.86)
    v = rf(0, 1)
    p = face(t, v)[0]
    n = L * cos(v * tau) + Z * sin(v * tau)
    d = (face(t - 0.042, v)[0] - p).normalized()
    lock(
        p - 0.002 * n,
        d * rf(0.017, 0.041) + n * rf(0.003, 0.009) * (1 - t),
        rf(0.0008, 0.0028),
        skull,
        rng.choice((snow, snow, cream, ash)),
    )
chin = group("Jaw")
oval(
    H(0, 0.144, -0.101),
    L * 0.059,
    D * 0.087 - Z * 0.019,
    Z * 0.026,
    front,
    chin,
    25,
    12,
    uv(637, 124),
)
oval(
    H(0, 0.183, -0.102),
    L * 0.061,
    D * 0.045 - Z * 0.009,
    Z * 0.011,
    nostril,
    skull,
    17,
    8,
)
for s in sides:
    # Cupped pinnae, rolled pale margins, shadowed inner tragus.
    ear = group(f"Pinna.{s}")
    e = H(s * 0.118, 0.004, 0.091)
    a = L * s * 0.049 + Z * 0.023 - D * 0.02
    b = Z * 0.059 - L * s * 0.014 - D * 0.018

    def shell(t, v):
        u = tau * v
        return (
            e
            + (a * cos(u) + b * sin(u)) * sin(pi * t * 0.55)
            + D * (0.036 * t**2 - 0.017),
            ear,
            (t, v),
        )

    grid(17, 26, shell, russet, s > 0)
    oval(e - D * 0.019, a, D * 0.013, b, front, ear, 22, 13, uv(616, 110))
    tube(lambda t: shell(1, t)[0], 0.009, ear, cream, 31, 7)
    arc(
        [
            e - a * 0.6 - D * 0.002,
            e - b * 0.48 + D * 0.003,
            e + a * 0.38,
            e + a * 0.57 + b * 0.23,
        ],
        taper(0.01),
        ear,
        rose,
    )
    for j in range(64):
        v = rf(0, 1)
        p = shell(0.98, v)[0]
        lock(
            p,
            (p - e) * rf(0.16, 0.42) - D * 0.016,
            0.0024,
            ear,
            rng.choice((cream, snow, ash)),
        )
    # Eye rims, warm irises and pinpoint reflections.
    n = (D * 0.616 + L * s * 0.788).normalized()
    axis = (L * s * 0.616 - D * 0.788).normalized()
    c = H(s * 0.089, 0.126, -0.012)
    oval(c - n * 0.009, axis * 0.047, n * 0.024, Z * 0.039, dusk, skull, 22, 11)
    oval(c, axis * 0.029, n * 0.023, Z * 0.023, jet, skull, 25, 13)
    oval(
        c + n * 0.016 + D * 0.002,
        axis * 0.022,
        n * 0.008,
        Z * 0.021,
        honey,
        skull,
        21,
        12,
    )
    oval(
        c + n * 0.02 + D * 0.003,
        axis * 0.0178,
        n * 0.006,
        Z * 0.018,
        jet,
        skull,
        21,
        12,
    )
    bead(c + n * 0.028 + Z * 0.008 - axis * 0.006, 0.0047, skull, glint)
    bead(c + n * 0.026 - Z * 0.009 + axis * 0.008, 0.002, skull, ice)
    for j in sides:
        rim = group(f"Lid.{s}") if j == 1 else skull
        arc(
            [
                c - axis * 0.036,
                c - axis * 0.019 + n * 0.017 + Z * 0.016 * j,
                c + n * 0.022 + Z * 0.019 * j,
                c + axis * 0.02 + n * 0.016 + Z * 0.016 * j,
                c + axis * 0.038 + Z * 0.007,
            ],
            0.0047,
            rim,
            ink,
            18,
            6,
        )
        arc(
            [
                c - axis * 0.04 - Z * 0.004,
                c + n * 0.019 + Z * 0.026 * j,
                c + axis * 0.056 + Z * 0.018,
            ],
            0.007,
            rim,
            cream,
            16,
            6,
        )
    for j in range(75):
        u = rf(-0.032, 0.039)
        p = (
            c
            + axis * u
            + n * (0.019 - 0.36 * abs(u))
            + Z * (0.031 - 0.44 * abs(u) + 0.113 * u + rf(-0.002, 0.005))
        )
        lock(
            p,
            axis * rf(0.018, 0.031) + Z * rf(0.002, 0.016),
            0.0022,
            skull,
            rng.choice((cream, dusk, ash, ash)),
        )
    # Paired whisker pads close into a single triangular nose.
    p = H(0.032 * s, 0.201, -0.077)
    oval(
        p,
        L * 0.034,
        D * 0.043 - Z * 0.008,
        Z * 0.026,
        front,
        skull,
        20,
        12,
        uv(650, 124),
    )
    for j in range(67):
        a = rf(0, pi / 2)
        q = p + 0.031 * L * s * cos(a) + D * 0.038 * sin(a) + Z * rf(-0.009, 0.011)
        lock(
            q,
            L * 0.009 * s - D * 0.024 + Z * rf(-0.009, 0.006),
            0.0017,
            skull,
            rng.choice((cream, snow, ash)),
        )
    for j in range(11):
        i = j % 4
        q = (
            p
            + L * s * (0.027 - 0.002 * i)
            + D * (0.008 + 0.006 * i)
            + Z * (0.006 * (j // 4) - 0.008)
        )
        bead(q, 0.0019, skull, dusk)
        arc(
            [
                q,
                q + L * s * 0.036 + D * 0.024 + Z * 0.004,
                q + L * s * 0.099 + D * rf(0.022, 0.061) + Z * (0.011 * j - 0.04),
                q
                + L * s * rf(0.131, 0.205)
                + D * rf(-0.024, 0.047)
                + Z * (0.019 * j - 0.116),
            ],
            taper(0.00104),
            skull,
            cream if j % 3 else snow,
            12,
            4,
        )
    for j in range(4):
        q = c + Z * 0.034 + axis * 0.009 * j
        arc(
            [
                q,
                q + n * 0.021 + Z * 0.038,
                q + L * s * rf(0.039, 0.08) + Z * rf(0.047, 0.082),
            ],
            taper(0.00097),
            skull,
            cream,
        )
nose = H(0, 0.24, -0.073)
oval(nose, L * 0.034, D * 0.018, Z * 0.018, rose, skull, 24, 13)
for s in sides:
    p = nose + s * 0.016 * L + 0.013 * D
    oval(p, L * 0.01 + s * 0.003 * Z, D * 0.006, Z * 0.005, nostril, skull, 17, 9)
    arc(
        [
            p - s * 0.008 * L - Z * 0.003,
            p + D * 0.004 + Z * 0.005,
            p + s * 0.013 * L + Z * 0.004,
        ],
        taper(0.0028),
        skull,
        rose,
    )
arc(
    [
        nose + D * 0.018,
        nose + D * 0.013 - Z * 0.013,
        H(0, 0.242, -0.098),
        H(0, 0.225, -0.111),
    ],
    0.0013,
    skull,
    russet,
)
# A transparent globe pinched beneath the chin. Reflected crescents and suspended bubbles
# keep the water readable against pale snow, even on a non-refractive game shader.
melt = group("Melt")
orb = lip - Z * 0.063
oval(orb, L * 0.059, D * 0.059, Z * 0.061, clear, melt, 34, 21)
arc([lip + Z * 0.008, lip, orb + Z * 0.049], 0.012, melt, clear)
arc(
    [orb - Z * 0.051, orb - Z * 0.067, orb - Z * 0.093],
    lambda t: 0.002 + 0.016 * (1 - t) ** 3,
    melt,
    clear,
)
oval(orb - Z * 0.097, L * 0.008, D * 0.008, Z * 0.011, clear, melt, 15, 9)
bead(orb - Z * 0.099 + D * 0.006, 0.0027, melt, glint)
for i in range(5):
    a = i * tau / 5

    def rim(t):
        b = 0.23 + 0.68 * t
        return (
            orb
            + 0.059 * (D * cos(a + b) * cos(b) + L * sin(a + b) * cos(b))
            + Z * 0.061 * sin(b)
        )

    tube(rim, taper(0.00142), melt, glint, 15, 5)
    tube(
        lambda t: orb
        + 0.059 * (L * sin(a + t) * 0.626 + D * cos(a + t) * 0.626)
        - Z * 0.047,
        taper(0.002),
        melt,
        ice,
    )
for i in range(23):
    a = rf(0, tau)
    p = (
        orb
        + (0.024 + 0.017 * sin(i)) * (L * sin(a) + D * cos(a))
        + Z * rf(-0.031, 0.037)
    )
    bead(p, rf(0.001, 0.0036), melt, ice if i % 2 else glint)
abbey.finish("The last thaw")
counts = dict(Idle=102, Move=30, Attack=72, Hit=19, Victory=83, Yield=54)


def pose(name, t, phase, key, beat):
    def at(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    idle = name == "Idle"
    walk = name == "Move"
    air = sin(phase) * idle
    stride = sin(phase) * walk
    back = at(2, 16, 22, 34)
    brace = at(9, 22, 25, 35)
    leap = at(23, 40, 42, 67)
    snap = at(33, 39, 41, 53)
    recoil = at(41, 46, 48, 59)
    shake = at(5, 11, 21, 27) * sin(phase * 8)
    hit = beat("Hit", 0, 0.218, 0.261, 0.691)
    twist = beat("Hit", 0.226, 0.467, 0.55, 0.953)
    sink = beat("Yield", 0.042, 0.604)
    hush = beat("Yield", 0.347, 0.977)
    listen = beat("Idle", 0.092, 0.29, 0.41, 0.71)
    blink = beat("Idle", 0.56, 0.602, 0.613, 0.653) + hit + hush
    sniff = beat("Victory", 0.03, 0.18, 0.259, 0.463)
    call = beat("Victory", 0.284, 0.536, 0.748, 0.954)
    distance = 1.327 * leap - 0.271 * back
    pace = t if walk else 2 * leap - 0.5 * back
    active = walk or at(0, 3, 66, 71)
    bounce = cos(4 * pi * pace)
    shift = P(
        0.018 * stride + 0.009 * air + 0.049 * hit - 0.022 * sink,
        distance - 0.044 * hit - 0.031 * sniff,
        -0.061 * brace
        - 0.041 * hit
        - 0.08 * sink
        - 0.032 * sniff
        - 0.027 * active
        + 0.024 * active * bounce,
    )
    key("Root", Q(), shift)
    breath = (
        0.014 * air
        + 0.01 * stride
        - 0.039 * sink
        - 0.027 * sniff
        + 0.058 * call
        - 0.033 * snap
    )
    key("Withers", Q(R, -0.107 * call + 0.122 * sniff + 0.171 * sink), Z * breath)
    key(
        "Haunch",
        Q(Z, -0.054 * stride - 0.061 * hit + 0.097 * sink),
        Z * (-0.012 * air + 0.012 * stride - 0.017 * call + 0.027 * brace),
    )
    face = Q(
        Z,
        -0.263 * leap
        - 0.225 * walk
        - 0.475 * listen
        + 0.177 * air
        - 0.317 * sniff
        + 0.346 * hit
        - 0.224 * twist
        + 0.375 * hush
        + 0.107 * shake,
    ) @ Q(
        L,
        0.052 * air
        + 0.053 * active * bounce
        - 0.114 * brace
        + 0.118 * snap
        - 0.124 * hit
        + 0.171 * twist
        + 0.271 * sniff
        - 0.411 * call
        + 0.17 * hush
        - 0.127 * recoil,
    )
    key(
        "Head",
        face,
        P(
            0,
            0.089 * leap - 0.044 * hit - 0.039 * sink,
            breath - 0.057 * snap - 0.068 * sink + 0.078 * call,
        ),
    )
    key("Jaw", Q(L, 0.027 * air + 0.073 * snap + 0.08 * hit + 0.06 * call))
    key(
        "Melt",
        Q(
            L,
            -0.133 * air
            - 0.309 * brace
            - 0.241 * snap
            + 0.441 * recoil
            + 0.141 * active * sin(phase * 2)
            + 0.259 * call
            - 0.117 * hush,
        )
        @ Q(D, 0.336 * shake + 0.18 * stride - 0.161 * twist + 0.137 * air),
    )
    for s in sides:
        key(
            f"Pinna.{s}",
            Q(
                D,
                s
                * (
                    0.126 * air
                    + 0.253 * listen
                    + 0.465 * leap
                    + 0.17 * walk * bounce
                    + 0.426 * hit
                    + 0.58 * hush
                    - 0.19 * call
                    + 0.171 * shake
                ),
            ),
        )
        key(f"Lid.{s}", Q(L, 0.24 * blink), Z * (-0.017 * blink))
    for j in range(7):
        whip = at(20 + j, 26 + j, 34 + j, 47 + j)
        yaw = (
            0.043 * sin(phase + 0.49 * j)
            + 0.043 * walk * sin(phase * 2 + 0.51 * j)
            + 0.047 * hit
            - 0.054 * twist
            + 0.046 * hush
            - 0.176 * whip
            + 0.053 * call * sin(3 * phase - 0.46 * j)
        )
        pitch = (
            0.015 * sin(phase - 0.5 * j)
            + 0.018 * walk * sin(phase * 2 - 0.55 * j)
            + 0.035 * back
            + 0.031 * whip
            + 0.027 * recoil
            + 0.028 * sink
            + 0.034 * call
        )
        key(f"Brush.{j}", Q(Z, yaw) @ Q(R, pitch))
    for tag, (s, fore, a, k, h) in legs.items():
        loop = (pace + (0.5 if fore == (s > 0) else 0)) % 1
        step = (
            loop
            if loop < 0.25
            else loop - 1 if loop > 0.75 else loop - ease((loop - 0.25) * 2)
        )
        up = max(0, -cos(tau * loop)) ** 2
        height = up * active * 0.098
        drag = -step * active * (0.574 if walk else 0.664)
        goal = h + P(0, distance + drag, height)
        top, bottom, extra = solve(
            a, k, h, a, goal - shift, P(0.161 * s, -1 if fore else 1, 0.126)
        )
        key(tag, top, extra)
        key(tag + ".Shin", top.inverted() @ bottom)
        key(tag + ".Paw", bottom.inverted() @ Q(R, 0.249 * up * active))


bake(rig, tuple(counts.values()), pose)
