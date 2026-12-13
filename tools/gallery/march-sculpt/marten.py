"""Dripping Marten of Bel Surn. Blender -- model.glb, 24 fps."""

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
    "Russet fur",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/dripping_marten.png",
)
front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.684
rig = abbey.rig = bpy.data.objects.new("Ninth Hour", bpy.data.armatures.new("Bel Surn"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = abbey.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -68 * pi / 180)
R = abbey.R = turn @ X
F = abbey.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(437)


def uv(x, y):
    return x / 740, 1 - y / 493.333333


def tex(x, y, w, h):
    return lambda t, v: uv(x + w * t, y + v * h)


from harbor_mesh import ivory, jet, shine, sand, mink, honey

russet = material("Red undercoat", (0.27, 0.066, 0.018))
auburn = material("Ochre guard hair", (0.44, 0.148, 0.035))
soot = material("Burnt umber", (0.064, 0.026, 0.012))
mahogany = material("Sienna", (0.134, 0.037, 0.009))
char = material("Charred wick", (0.014, 0.011, 0.009))
pad = material("Leather", (0.097, 0.046, 0.036))
butter = material("Beeswax", (0.583, 0.297, 0.056))
wax = material("Cooling wax", (0.711, 0.471, 0.133))
clear = material("Liquid wax", (0.997, 0.781, 0.297))
for m in (butter, wax, clear):
    m.roughness = 0.311


def light(n, c, e):
    m = material(n, c)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*c, 1)
    shader.inputs["Emission Color"].default_value = (*c, 1)
    shader.inputs["Emission Strength"].default_value = e
    return m


catch = light("Chandler reflection", (0.981, 0.777, 0.462), 0.775)
blue = light("Blue flame", (0.006, 0.053, 0.795), 1.23)
aqua = light("Candle flame", (0.014, 0.373, 1), 1.36)
white = light("Candle heart", (0.467, 0.916, 1), 1.55)


def arc(points, r, w, m, n=10, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def lock(p, d, r, w, m, n=5):
    tube(
        lambda t: p + d * t + Z * r * 0.56 * sin(pi * t),
        lambda t: r * (0.076 + sin(t * pi) ** 0.757) * (1.041 - 0.715 * t),
        w,
        m,
        4,
        n,
    )


def taper(r):
    return lambda t: r * (1.034 - t * t)


def fleck(p, d, r, w, m):
    oval(p, d, r * R, r * Z, m, w, 7, 4)


root = P(0, 0, 0.45)
shoulder = P(0, 0.361, 0.453)
hip = P(0, -0.373, 0.426)
head = P(0, 0.643, 0.632)
look = Q(Z, 1.028)


def H(x, y, z):
    return head + look @ P(x, y, z)


L = look @ R
D = look @ F
abbey.root_at(root, head)
joint("Withers", shoulder, shoulder + F * 0.114, "Root")
joint("Haunch", hip, hip - F * 0.093, "Root")
joint("Jaw", H(0, 0.058, -0.072), H(0, 0.194, -0.134), "Head")
for s in sides:
    joint(f"Pinna.{s}", H(s * 0.101, 0.012, 0.082), H(s * 0.13, 0, 0.154), "Head")
    joint(f"Lid.{s}", H(s * 0.066, 0.126, 0.017), H(s * 0.067, 0.153, -0.024), "Head")
legs = {}
# The hooks of the hind feet brace the body while the outer hand tests the air.
for s in sides:
    for fore in (True, False):
        name = ("Fore" if fore else "Rear") + f".{s}"
        if fore:
            a = P(0.106 * s, 0.366, 0.438)
            k = P(0.133 * s, 0.305, 0.232)
            h = P(0.132 * s, 0.495, 0.063)
            if s < 0:
                k = P(s * 0.133, 0.224, 0.313)
                h = P(s * 0.132, 0.551, 0.329)
        else:
            a = P(s * 0.101, -0.331, 0.418)
            k = P(s * 0.137, -0.183, 0.218)
            h = P(s * 0.136, -0.793 if s > 0 else -0.337, 0.061)
            if s > 0:
                k = P(s * 0.136, -0.397, 0.228)
        legs[name] = (s, fore, a, k, h)
        joint(name, a, k, "Root")
        joint(name + ".Shin", k, h, name)
        joint(name + ".Paw", h, h + F * 0.127, name + ".Shin")
tail = [
    P(*p)
    for p in [
        (0, -0.474, 0.452),
        (0.014, -0.694, 0.401),
        (0.036, -0.904, 0.443),
        (0.054, -1.033, 0.57),
        (0.063, -1.058, 0.795),
        (0.054, -0.996, 0.956),
        (0.032, -0.874, 1.046),
        (0.023, -0.714, 1.084),
    ]
]
for i in range(7):
    joint(f"Brush.{i}", tail[i], tail[i + 1], "Haunch" if not i else f"Brush.{i-1}")
joint("Wick", tail[-1], tail[-1] + F * 0.16, "Brush.6")
joint("Tongue", tail[-1] + F * 0.115, tail[-1] + F * 0.272, "Wick")
abbey.sculpt()
# Raised shoulder line, hollow loin, high rump, and a true turn into the ruff.
ribs = [
    (-0.559, 0.438, 0.016, 0.026),
    (-0.514, 0.429, 0.107, 0.117),
    (-0.406, 0.437, 0.162, 0.169),
    (-0.294, 0.451, 0.154, 0.174),
    (-0.126, 0.456, 0.126, 0.16),
    (0.018, 0.456, 0.119, 0.131),
    (0.143, 0.442, 0.124, 0.149),
    (0.279, 0.451, 0.143, 0.163),
    (0.398, 0.483, 0.152, 0.167),
    (0.502, 0.54, 0.121, 0.155),
    (0.58, 0.599, 0.125, 0.113),
    (0.627, 0.64, 0.052, 0.061),
]


def rib(t, v):
    d, z, a, b = profile(ribs, t)
    return P(a * cos(v), d, z + b * sin(v)), (
        mix("Haunch", "Root", ease((d + 0.42) / 0.371))
        if d < 0
        else (
            mix("Root", "Withers", ease(d / 0.324))
            if d < 0.366
            else mix("Withers", "Head", 0.73 * ease((d - 0.366) / 0.258))
        )
    )


def fur(t, v):
    p, w = rib(t, v * tau)
    return p, w, uv(359 - p.dot(F) * 315, 400 - 330 * p.z)


grid(49, 36, fur, front)
for j in range(425):
    t = rng.uniform(0.064, 0.931)
    v = rng.uniform(0, tau)
    p, w = rib(t, v)
    m = rng.choice(
        (russet, mahogany, soot, mahogany, auburn)
        if sin(v) > -0.331
        else (soot, mahogany, soot, umber)
    )
    if t > 0.73 and sin(v) < -0.03:
        m = rng.choice((mink, honey, ivory))
    lock(
        p,
        P(0.009 * cos(v), -rng.uniform(0.036, 0.096), 0.013 * sin(v) - 0.014),
        rng.uniform(0.002, 0.006),
        w,
        m,
        4,
    )


# Poured wax grips the spine, runs around the ribs and gathers in a narrow meniscus.
def pour(t, v, s):
    p, w = rib(t, v if s == 1 else pi - v)
    return p + P(s * 0.007 * cos(v), 0, 0.007 * sin(v)), w


for s in sides:
    for i, (mid, width, stop) in enumerate(
        (
            (0.191, 0.129, -0.083),
            (0.471, 0.092, -0.371),
            (0.639, 0.058, 0.233),
            (0.788, 0.027, 0.117),
        )
    ):
        mid += rng.uniform(-0.02, 0.02)

        def waxline(t, u):
            v = (
                1.63
                + (
                    stop
                    + 0.386 * cos(t * tau * 3)
                    + 0.249 * sin(t * tau * 7)
                    + 0.944 * abs(2 * t - 1) ** 4
                    - 1.63
                )
                * u
            )
            p, w = pour(mid + width * (2 * t - 1) * (1 - 0.357 * u), v, s)
            return (
                p
                + P(s * cos(v), 0, sin(v))
                * (0.004 + 0.005 * sin(26 * t + u * 11))
                * sin(pi * t),
                w,
                uv(309 + t * 46, 208 + u * 31),
            )

        grid(25, 10, waxline, front, s > 0)
        for j in range(8):
            t = (j + 0.373) / 8
            a = mid + width * (2 * t - 1) * 0.884
            z = rng.uniform(0.027, 0.174)
            if j == 3 and i in (0, 1):
                z = 0.218
            v = rng.uniform(-0.351, 0.441)
            q, w = pour(a, v, s)
            z = min(z, q.z - 0.133)
            thick = rng.uniform(0.007, 0.017)
            if (i, j) in [
                (0, 1),
                (0, 2),
                (1, 6),
                (1, 5),
                (2, 3),
                (2, 4),
                (3, 1),
                (3, 6),
                (3, 5),
            ]:
                continue
            if i == 3:
                z *= 0.346

            def line(t):
                if t < 0.53:
                    return pour(
                        a - 0.023 * sin(8 * t + 2 * j) * (1 - t / 0.53),
                        1.495 + (v - 1.495) * t / 0.53,
                        s,
                    )[0]
                u = (t - 0.53) / 0.47
                return q + P(0.007 * s * min(u * 5, 1), 0.004 * sin(u * 9), -z * u)

            def radius(u):
                return thick * (
                    1.04 - 0.846 * ease((u - 0.452) / 0.383) + 0.141 * sin(19 * u) ** 2
                )

            tube(
                line,
                radius,
                w,
                butter if j % 5 == 0 else front,
                18,
                7,
                lambda u, v: uv(341 + v * 8, 214 + 41 * u),
            )
            tube(
                lambda u: line(u) + P(0.91 * s, 0, 0.19) * radius(u),
                lambda u: radius(u) * 0.106,
                w,
                wax,
                14,
                4,
            )
            bead(line(1), thick * 0.661, w, wax)
            if j == 3 and i == 1:
                b = line(1) - Z * 0.031
                oval(b, R * 0.011, F * 0.011, Z * 0.022, butter, w, 10, 6)
                bead(b + P(s * 0.011, 0, 0.002), 0.003, w, clear)


# The brush has a pliant seven-segment core. Guard hairs follow the same weights.
def tailat(t):
    return path(tail, t)


def tw(t):
    u = max(0, min(6, t * 7 - 0.5))
    j = min(5, int(u))
    return mix(f"Brush.{j}", f"Brush.{j+1}", u - j)


def surface(t, v):
    p = tailat(t)
    d = (tailat(min(1, t + 0.002)) - tailat(max(0, t - 0.002))).normalized()
    y = d.cross(R).normalized()
    x = y.cross(d)
    r = path([0.072, 0.096, 0.111, 0.126, 0.131, 0.113, 0.086, 0.017], t)
    return p + (x * cos(v) + y * sin(v)) * r


def brush(t, v):
    p = surface(t, tau * v)
    return p, tw(t), uv(370 - p.dot(F) * 304, 400 - p.z * 327)


grid(56, 28, brush, front)
for j in range(478):
    t = rng.uniform(0.026, 0.984)
    v = rng.uniform(0, tau)
    p = surface(t, v)
    q = surface(min(1, t + 0.041 + 0.058 * sin(j * 0.319) ** 2), v + 0.064 * sin(j))
    q += (p - tailat(t)).normalized() * (
        rng.uniform(0.006, 0.023) + 0.033 * max(0, cos(21 * t + 4 * v)) ** 2
    )
    lock(
        p,
        q - p,
        rng.uniform(0.003, 0.008),
        tw(t),
        rng.choice((soot, mahogany, mahogany, russet, auburn)),
        4,
    )
# Separate off-axis streams, including a white throat and tapering blue return.
for i in range(7):
    h = [0.258, 0.227, 0.173, 0.127, 0.109, 0.091, 0.146][i]

    def jetline(t):
        return tail[-1] + P(
            0.012 * sin(pi * t * 2 + i) * sin(pi * t) + 0.011 * cos(i * 2.53),
            h * t,
            0.024 * sin(t * 7.9 + i * 0.72) * sin(pi * t)
            + (0.051 + 0.044 * sin(i * 2.31)) * t
            + 0.023 * (i % 2),
        )

    def fire(t):
        return mix("Wick", "Tongue", ease((h * t - 0.061) / 0.112))

    tube(
        jetline,
        lambda t: (0.003 + 0.022 * sin((0.146 + 0.854 * t) * pi) ** 1.6)
        * (1 if i < 2 else 0.61),
        fire,
        [blue, blue, aqua, aqua, white, white, aqua][i],
        17,
        9,
    )
for i in range(149):
    s = rng.choice(sides)
    p, w = rib(
        rng.uniform(0.752, 0.92),
        rng.uniform(-1.431, -0.493) if s > 0 else rng.uniform(3.624, 4.724),
    )
    lock(
        p,
        P(0.012 * s, -0.026, -rng.uniform(0.021, 0.049)),
        rng.uniform(0.003, 0.007),
        w,
        rng.choice([mink, mink, honey, sand]),
        4,
    )

# Satellite drops around the pools, varied in size and separated by bare fur.
scatter = random.Random(331)
for s in sides:
    for i in range(18):
        t = scatter.choice([0.308, 0.379, 0.552, 0.708, 0.753]) + scatter.uniform(
            -0.047, 0.045
        )
        v = scatter.uniform(-0.754, 1.184)
        for j in range(scatter.choice([1, 2, 4])):
            p, w = pour(
                t + scatter.uniform(-0.029, 0.029),
                v + scatter.uniform(-0.191, 0.191),
                s,
            )
            r = scatter.uniform(0.004, 0.013)
            oval(
                p - R * s * 0.005, R * r, F * r * 1.113, Z * r * 1.436, butter, w, 8, 5
            )
            bead(p + R * s * (r - 0.005) + Z * r * 0.46, r * 0.173, w, clear)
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
        wide = [0.026, 0.081, 0.071, 0.072, 0.064, 0.049, 0.034, 0.019]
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
        wide = [0.039, 0.106, 0.109, 0.083, 0.064, 0.05, 0.038, 0.019]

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
        lambda t, v: uv((240 if fore else 487) + 22 * v, 266 + t * 67),
    )
    for j in range(66):
        t = rng.uniform(0.05, 0.818)
        v = rng.uniform(0, tau)
        d = (path(curve, t + 0.02) - path(curve, t - 0.02)).normalized()
        y = d.cross(R).normalized()
        p = path(curve, t) + path(wide, t) * (R * cos(v) + y * sin(v))
        lock(
            p,
            d * 0.052 + P(0.007 * cos(v), -0.016, -0.008),
            rng.uniform(0.002, 0.006),
            weights(t),
            rng.choice((mahogany, soot, soot, umber)),
            4,
        )
    start = len(abbey.verts)
    c = h + P(0, 0.03, -0.024 if fore else -0.022)
    oval(c, R * 0.052, F * 0.077, Z * 0.039, front, toes, 16, 10, uv(204, 378))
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
            uv(190 + j * 7, 386),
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
    # Every ankle has its own trickle. One hand bears a still molten glob.
    if fore and s < 0:
        arc(
            [
                c + Z * 0.042,
                c + P(0.028, 0.061, 0.019),
                c + P(0.033, 0.122, 0.012),
                c + P(0.033, 0.152, -0.021),
            ],
            taper(0.014),
            toes,
            butter,
        )
        bead(c + P(0.033, 0.152, -0.021), 0.009, toes, wax)
        for j in range(start, len(abbey.verts)):
            abbey.verts[j] = h + Q(R, 1.27) @ (abbey.verts[j] - h)
    if not fore:
        for j in range(4):
            t = 0.18 + 0.083 * j
            p = path(curve, t) + R * s * path(wide, t)
            end = p - Z * rng.uniform(0.061, 0.132)
            arc([p + Z * 0.024, p, end], taper(0.011), weights(t), butter)
            bead(end, 0.005, weights(t), wax)
# The eye sockets, brow pads, muzzle and jaw all turn with the neck.
skull = group("Head")
jaw = group("Jaw")
cranium = [
    (-0.132, 0.036, 0.013, 0.016),
    (-0.093, 0.036, 0.113, 0.104),
    (-0.021, 0.038, 0.141, 0.123),
    (0.051, 0.023, 0.131, 0.128),
    (0.103, 0.008, 0.114, 0.103),
    (0.133, -0.027, 0.089, 0.075),
    (0.151, -0.042, 0.064, 0.062),
    (0.189, -0.082, 0.049, 0.049),
    (0.214, -0.093, 0.029, 0.029),
]


def face(t, v):
    d, z, x, b = profile(cranium, t)
    a = tau * v
    u = x * cos(a)
    h = z + b * sin(a)
    socket = (
        ease((d - 0.07) / 0.052)
        * ease((0.174 - d) / 0.047)
        * ease(1 - abs(h + 0.014) / 0.042)
    )
    d -= 0.014 * socket * ease(1 - abs(abs(u) - 0.063) / 0.031)
    return H(u, d, h), skull, uv(139 + 172 * u, 181 - 249 * h)


grid(43, 42, face, front)
oval(H(0, 0.148, -0.109), L * 0.052, D * 0.071, Z * 0.026, ink, jaw, 16, 8)
oval(
    H(0, 0.153, -0.118),
    L * 0.054,
    D * 0.067,
    Z * 0.023,
    front,
    jaw,
    18,
    9,
    uv(129, 243),
)
oval(
    H(0, 0.194, -0.078),
    L * 0.036,
    D * 0.028,
    Z * 0.034,
    front,
    skull,
    14,
    8,
    uv(139, 222),
)
oval(H(0, 0.22, -0.093), L * 0.033, D * 0.023, Z * 0.022, char, skull, 20, 10)
for s in sides:
    ear = group(f"Pinna.{s}")
    lid = group(f"Lid.{s}")
    for j in range(62):
        t = rng.uniform(0.181, 0.481)
        v = rng.uniform(-0.155, 0.205) if s > 0 else rng.uniform(0.323, 0.707)
        p = face(t, v)[0]
        lock(
            p,
            s * L * 0.014 - D * 0.057 + Z * 0.012 * sin(tau * v),
            0.0025,
            skull,
            rng.choice((auburn, mahogany, mink, soot)),
            4,
        )

    # Rolled rims and deeply folded pinnae.
    def shell(t, v):
        a = v * tau
        r = sin(t * pi)
        u = 0.104 + 0.033 * t + 0.051 * cos(a) * r
        d = 0.021 + 0.036 * sin(a) * r - 0.052 * max(0, sin(a)) ** 2 * r**2
        z = 0.051 + 0.162 * t - 0.011 * cos(a) * r
        return H(s * u, d, z), ear, uv(139 + s * u * 315, 210 - z * 313)

    grid(15, 24, shell, front, s > 0)
    tube(
        lambda v: shell(
            0.514 + 0.462 * sin(tau * v), 0.019 if cos(tau * v) > 0 else 0.481
        )[0],
        0.007,
        ear,
        mink,
        29,
        7,
    )
    for j in range(27):
        p = shell(rng.uniform(0.254, 0.839), rng.choice([0.031, 0.426]))[0]
        lock(
            p,
            -L * s * 0.008 + Z * 0.027 + D * 0.018,
            0.003,
            ear,
            rng.choice([ivory, mink, umber]),
            4,
        )
    # A forward-facing almond with a separate upper lid, iris and wet lower edge.
    n = (D + L * (s * 0.47)).normalized()
    x = (L - D * (s * 0.47)).normalized()
    e = H(s * 0.063, 0.134, -0.012)
    oval(e, x * 0.027, n * 0.014, Z * 0.019, char, skull, 19, 12)
    oval(e + n * 0.008, x * 0.019, n * 0.012, Z * 0.017, honey, skull, 16, 10)
    oval(
        e + n * 0.014 - L * s * 0.002,
        x * 0.011,
        n * 0.008,
        Z * 0.014,
        jet,
        skull,
        16,
        10,
    )
    bead(e + n * 0.022 + Z * 0.006 - L * 0.004, 0.0049, skull, catch)
    bead(e + n * 0.019 - Z * 0.007 + L * 0.006, 0.0023, skull, shine)
    for side in sides:

        def lash(t):
            a = t * pi
            return (
                e
                + x * s * 0.027 * cos(a)
                + Z * (0.009 * cos(a) + side * 0.017 * sin(a))
                + n * (0.003 + 0.009 * sin(a))
            )

        tube(lash, 0.0041, skull, soot, 14, 5)
        if side > 0:
            tube(
                lambda t: lash(t) + Z * 0.005,
                0.005,
                lid,
                mahogany,
                17,
                7,
                tex(115, 193, 13, 4),
            )
        else:
            tube(lambda t: lash(t) - Z * 0.002 + n * 0.001, 0.0015, skull, mink, 12, 4)
    for j in range(15):
        p = e + Z * (0.031 + j * 0.001) + x * s * (-0.022 + j * 0.002)
        lock(
            p,
            x * s * 0.05 - D * 0.026 + Z * 0.019,
            0.004,
            skull,
            rng.choice((mahogany, russet, soot)),
        )
    oval(
        H(0.026 * s, 0.184, -0.091),
        L * 0.028,
        D * 0.034,
        Z * 0.026,
        front,
        skull,
        13,
        8,
        uv(141 + s * 12, 229),
    )
    oval(
        H(0.014 * s, 0.239, -0.093), L * 0.007, D * 0.004, Z * 0.005, jet, skull, 10, 7
    )
    bead(H(0.009 * s, 0.241, -0.085), 0.002, skull, sand)
    arc(
        [
            H(0.032 * s, 0.168, -0.112),
            H(0.034 * s, 0.172, -0.124),
            H(0.029 * s, 0.173, -0.145),
        ],
        taper(0.007),
        skull,
        ivory,
    )
    for j in range(8):
        p = H(s * (0.039 + 0.012 * sin(j)), 0.181 + j * 0.003, -0.101 + 0.003 * j)
        bead(p, 0.002, skull, soot)
        arc(
            [
                p,
                p + L * s * 0.061 + D * 0.023 + Z * 0.022,
                p
                + L * s * (0.117 + 0.051 * sin(j))
                + D * (0.019 + 0.017 * cos(j))
                + Z * (0.013 * j - 0.044),
            ],
            taper(0.0011),
            skull,
            mink if j % 2 else sand,
            11,
            4,
        )
abbey.finish("Dripping Marten")
counts = dict(Idle=96, Move=28, Attack=62, Hit=18, Victory=72, Yield=56)


def pose(name, t, phase, key, beat):
    f = round(counts[name] * t)

    def attack(a, b, c, d):
        return beat("Attack", a / 62, b / 62, c / 62, d / 62)

    air = sin(phase) if name == "Idle" else 0
    walk = name == "Move"
    stride = sin(phase) * walk
    brace = attack(7, 20, 23, 31)
    point = attack(5, 17, 25, 33)
    dash = attack(23, 38, 39, 58)
    run = attack(23, 29, 33, 38)
    recoil = attack(38, 43, 49, 57)
    hunt = attack(12, 26, 42, 59)
    snap = attack(29, 36, 37, 40)
    hit = beat("Hit", 0, 0.241, 0.26, 0.662)
    twist = beat("Hit", 0.24, 0.522, 0.522, 1)
    sink = beat("Yield", 0, 0.715)
    hush = beat("Yield", 0.315, 0.904)
    sniff = beat("Victory", 0.05, 0.208, 0.324, 0.436)
    call = beat("Victory", 0.35, 0.5, 0.782, 0.962)
    listen = beat("Idle", 0.113, 0.263, 0.463, 0.661)
    blink = beat("Idle", 0.522, 0.556, 0.561, 0.583) + hit + hush
    # Compress, spring in two bounds, then backstep away from the point of impact.
    distance = 1.571 * dash
    pace = 2 * dash if not walk else t
    bounce = cos(4 * pi * pace)
    shift = P(
        0.024 * stride + 0.029 * air - 0.032 * brace + 0.067 * hit - 0.037 * sink,
        distance - 0.066 * brace + 0.023 * stride - 0.051 * hit - 0.025 * sniff,
        -0.067 * brace
        - 0.026 * hit
        - 0.082 * sink
        - 0.036 * sniff
        - 0.037 * walk
        + 0.023 * (run + walk + recoil) * bounce,
    )
    key("Root", Q(), shift)
    breath = (
        0.016 * air
        + 0.016 * stride
        - 0.015 * brace
        - 0.047 * sink
        - 0.028 * sniff
        + 0.057 * call
    )
    key("Withers", Q(R, -0.091 * call + 0.103 * sniff + 0.156 * sink), Z * breath)
    key(
        "Haunch",
        Q(Z, -0.076 * stride - 0.071 * hit + 0.122 * sink),
        Z * (-0.014 * air + 0.014 * stride - 0.023 * call),
    )
    face = Q(
        Z,
        -1.028 * hunt
        - 0.913 * walk
        - 0.451 * listen
        + 0.194 * air
        - 0.427 * sniff
        - 0.323 * call
        + 0.359 * hit
        - 0.241 * twist
        + 0.344 * hush,
    ) @ Q(
        L,
        0.066 * air
        + 0.057 * walk * bounce
        + 0.116 * brace
        + 0.262 * dash
        - 0.147 * hit
        + 0.258 * twist
        + 0.48 * sniff
        - 0.374 * call
        + 0.309 * hush,
    )
    key(
        "Head",
        face,
        P(
            0,
            0.064 * dash - 0.054 * hit - 0.042 * sink,
            breath - 0.069 * dash - 0.064 * sink + 0.072 * call,
        ),
    )
    key(
        "Jaw",
        Q(
            L,
            0.047 * (1 + air)
            + 0.48 * snap
            + 0.178 * hit
            + 0.27 * call * (0.75 + 0.25 * sin(6 * phase)),
        ),
    )
    for s in sides:
        key(
            f"Pinna.{s}",
            Q(
                D,
                s
                * (
                    0.127 * air
                    + 0.328 * listen
                    + 0.45 * hunt
                    + 0.173 * walk * bounce
                    + 0.421 * hit
                    + 0.657 * hush
                    - 0.146 * call
                ),
            ),
        )
        key(f"Lid.{s}", Q(L, 0.296 * blink), Z * (-0.012 * blink))
    # The brush anticipates the strike, lags the sprint, then settles in a ripple.
    offset = 0
    for j in range(7):
        whip = attack(21 + j, 30 + j, 34 + j, 45 + j)
        yaw = (
            0.043 * sin(phase + 0.49 * j)
            + 0.055 * walk * sin(phase * 2 + 0.51 * j)
            + 0.052 * hit
            - 0.083 * twist
            + 0.145 * hush
            + 0.063 * call * sin(3 * phase - 0.46 * j)
        )
        pitch = (
            0.032 * sin(phase - 0.5 * j)
            + 0.051 * walk * sin(phase * 2 - 0.55 * j)
            + 0.064 * point
            - 0.126 * whip
            + 0.073 * recoil
            - 0.088 * sink
            + 0.044 * sniff
        )
        key(f"Brush.{j}", Q(Z, yaw) @ Q(R, pitch))
        offset += pitch
    # In still air the light rises. Against the gust it streams forward before launch.
    lean = (
        -1.008
        + 1.241 * point
        + 0.783 * run
        - 0.219 * recoil
        + 0.216 * sin(phase * 3)
        + 0.511 * walk
    )
    key("Wick", Q(R, lean - 0.84 * offset) @ Q(Z, 0.135 * sin(phase * 4) + 0.31 * hit))
    key(
        "Tongue",
        Q(R, 0.43 * sin(phase * 5) - 0.24 * point) @ Q(Z, 0.161 * cos(phase * 6)),
    )
    fire = rig.pose.bones["Wick"]
    fire.scale = (1 + 0.297 * point - 0.79 * hush,) * 3
    fire.keyframe_insert("scale", frame=f)
    for tag, (s, fore, a, k, h) in legs.items():
        test = fore and s < 0
        grounded = P(h.dot(R), h.dot(F), 0.063 if fore else 0.061)
        # Diagonal pairs alternate. The straight section cancels root travel at contact.
        loop = (pace + (0.5 if (fore == (s > 0)) else 0)) % 1
        step = (
            loop
            if loop < 0.25
            else loop - 1 if loop > 0.75 else loop - ease((loop - 0.25) * 2)
        )
        up = max(0, -cos(tau * loop)) ** 2
        active = walk or attack(18, 23, 58, 62)
        height = up * active * 0.107
        drag = -step * active * (0.62 if walk else 0.7855)
        center = (
            0
            if not active
            else active * (0.102 if not fore and s > 0 else -0.103 if fore else -0.018)
        )
        if test:
            raisehand = 1 - max(active, attack(5, 19, 58, 62), sink, hit, sniff)
            height += raisehand * (0.266 + 0.019 * air + 0.021 * call)
        else:
            raisehand = 0
        goal = grounded + P(0, distance + drag + center, height)
        top, bottom, extra = solve(
            a, k, h, a, goal - shift, P(0.165 * s, -1 if fore else 1, 0.164)
        )
        key(tag, top, extra)
        key(tag + ".Shin", top.inverted() @ bottom)
        paw = Q(R, 1.27 * (raisehand - int(test)) + 0.251 * up * active)
        key(tag + ".Paw", bottom.inverted() @ paw)


bake(rig, tuple(counts.values()), pose)
