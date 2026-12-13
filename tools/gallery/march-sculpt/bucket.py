"""Mire Bucket Crab. Rebuild the missing undercarriage and hanging paddle."""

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
assert len(body.data.vertices) == 48528
rig = body.find_armature()
bpy.data.objects.remove(body, do_unlink=True)
brush = portrait(rig)
rng = random.Random(455)
r = rng.uniform
front = paint("Patina", folder / "march-concepts/mire_bucket_crab.webp")
back = paint(
    "Silt stained reverse", folder / "march-back-paintings/mire_bucket_crab-rear.webp"
)
rust = material("Oxidation", (0.218, 0.064, 0.021))
rim = material("Wet metal", (0.167, 0.107, 0.073))
rim.roughness = 0.3
rim.metallic = 0.52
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


center = V((0, 0, 0.287))
joint("Root", center, center + Z * 0.104, None)
joint("Head", (0, -0.127, 0.272), (0, -0.247, 0.239), "Root")
joint("Bucket", center, center + Z * 0.332, "Root")
lean = Q(Y, -0.197) @ Q(X, -0.314)


def pail(u, v):
    a = tau * u
    radius = (
        0.259 - 0.084 * v + 0.004 * cos(11 * a + 2 * v) + 0.002 * sin(53 * a + 4 * v)
    )
    return center + lean @ V(
        (
            radius * cos(a),
            radius * sin(a),
            0.067 + 0.281 * v + 0.012 * cos(19 * a) * (1 - v) ** 6,
        )
    )


# The swinging bail pivots on the line between the two rusty pins.
a = pail(0.656, 0.644) - Y * 0.026
b = pail(0.844, 0.644) - Y * 0.026
joint("Handle", a, b, "Bucket")
bail_axis = (b - a).normalized()
root = pail(0.637, 0.958)
joint("Kelp", root, root - Z * 0.21, "Bucket")
legs = {}
for s in (-1, 1):
    for j in range(4):
        n = f"Leg.{j}.{s}"
        a = V((s * 0.126, -0.078 + 0.054 * j, 0.232))
        k = V((s * (0.301 - 0.01 * j), -0.221 + 0.166 * j, 0.285 - 0.017 * j))
        h = V(
            (
                s * (0.359 - 0.017 * j + 0.064 * sin(pi * j / 3)),
                -0.301 + 0.24 * j,
                0.032,
            )
        )
        p = h - X * s * 0.017 - Z * 0.0316
        legs[n] = (a, k, h, p)
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, p, n + ".Lower")
        bones.remove(bones[n + ".Tarsus"])
    n = "Palp." + str(s)
    joint(n, (s * 0.145, -0.128, 0.265), (s * 0.318, -0.228, 0.291), "Root")
    joint(n + ".Grip", (s * 0.318, -0.228, 0.291), (s * 0.307, -0.412, 0.213), n)
    joint(
        "Jaw." + str(s), (s * 0.051, -0.21, 0.221), (s * 0.031, -0.291, 0.159), "Head"
    )
    joint(
        "Eye." + str(s), (s * 0.078, -0.183, 0.309), (s * 0.126, -0.286, 0.344), "Head"
    )
joint("Paddle", (0.307, -0.412, 0.213), (0.23, -0.718, 0.164), "Palp.1.Grip")
joint("Nip", (-0.307, -0.412, 0.213), (-0.238, -0.536, 0.153), "Palp.-1.Grip")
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


def shellpiece(a, b, width):
    axis = b - a
    x = axis.orthogonal().normalized()
    y = axis.normalized().cross(x)

    def surface(u, v):
        angle = u * tau
        return a.lerp(b, v) + (x * cos(angle) + y * sin(angle)) * width * (
            0.509
            + 0.482 * sin(pi * v) ** 0.59
            + 0.068 * sin(15 * angle + 6 * v)
            + 0.072 * sin(31 * v)
        )

    obj = brush.grid("Shell", surface, 28, 14, back)
    uv(
        obj,
        lambda i: (
            0.434 + 0.065 * sin(tau * (i % 29) / 28),
            0.38 + 0.164 * (i // 29) / 14,
        ),
    )
    for k in range(6):
        p = surface(r(0, 1), r(0.1, 0.88))
        tube(p, p + Z * r(0.009, 0.028), 0.008, 0.0001, shell, 5)


# The bucket and rim lean as a unit. Half cylinders use separate paintings.
brush.bone = "Bucket"
for j in range(2):
    obj = brush.grid(
        "Flaked pail",
        lambda u, v: pail((u + j) * 0.5, v),
        112,
        46,
        front if j else back,
    )

    def at(i):
        u = (i % 113) / 112
        v = (i // 113) / 46
        if j:
            return (
                0.46 + 0.139 * cos(pi * (u + 1)) - 0.046 * v,
                0.638 + 0.15 * v + 0.035 * sin(pi * u),
            )
        return (0.524 + 0.155 * cos(pi * u), 0.584 + 0.191 * v)

    uv(obj, at)
    if not j:
        base = obj
for v in (0, 0.046, 0.55, 0.993):
    brush.tube(
        "Hoop", lambda u: pail(u, v), lambda u: 0.007 if v != 0.55 else 0.003, rim, 122
    )
grain(
    brush.grid(
        "Dished lid",
        lambda u, v: pail(u, 1).lerp(center + lean @ Z * 0.34, v)
        + lean @ Z * (0.006 * sin(9 * pi * v)),
        80,
        22,
        back,
    ),
    (0.5, 0.307),
    0.08,
    0.041,
)
for j in range(126):
    v = r(0, 0.98) ** 1.86
    u = r(0, 1)
    p = pail(u, v)
    size = r(0.001, 0.009)
    ball(p, (size,) * 3, rng.choice([ink, rust, rim]))
for s in (-1, 1):
    p = pail(0.75 + s * 0.094, 0.644)
    tube(p, p - Y * 0.026, 0.019, 0.015, rim)
    ball(p - Y * 0.026, (0.012,) * 3, rust)
brush.bone = "Handle"
a = pail(0.656, 0.644) - Y * 0.026
b = pail(0.844, 0.644) - Y * 0.026


def arch(t):
    return a.lerp(b, (1 - cos(pi * t)) / 2) + lean @ Z * (0.286 * sin(pi * t))


brush.tube("Bail", arch, lambda t: 0.009 + 0.001 * sin(82 * t), rim, 66)
for j in range(11):
    q = 0.371 + j * 0.024
    tube(arch(q), arch(q + 0.019), 0.013, 0.013, ink, 5)
brush.bone = "Kelp"
for j in range(16):
    p = pail(0.637 + r(-0.036, 0.034), 0.958)
    d = V((r(-0.124, -0.056), r(-0.134, -0.046), -r(0.167, 0.359)))
    brush.grid(
        "Leaves",
        lambda t, u: p
        + t * d
        + V(
            (
                0.013 * sin(j + 16 * t) + 0.008 * (2 * u - 1) * sin(pi * t),
                -0.036 * sin(pi * t) + 0.004 * cos(t * 17 + u),
                0.005 * sin(t * 25),
            )
        ),
        19,
        4,
        reed if j % 3 else ink,
    )
brush.bone = "Root"
grain(ball(center, (0.243, 0.216, 0.148), back), (0.477, 0.51), 0.144, 0.073)
for j in range(4):
    grain(
        ball(
            center + Y * (0.107 + 0.027 * j) - Z * (0.114 - 0.031 * j),
            (0.162 - j * 0.016, 0.041, 0.039),
            back,
        ),
        (0.494, 0.543),
    )
for n, (a, k, h, p) in legs.items():
    brush.bone = n
    shellpiece(a, k, 0.041)
    ball(k, (0.042,) * 3, ink)
    brush.bone = n + ".Lower"
    shellpiece(k, h, 0.034)
    brush.bone = n + ".Foot"
    tube(h, p, 0.021, 0.00013, ink)
for s in (-1, 1):
    t = "." + str(s)
    brush.bone = "Head"
    grain(
        ball(V((s * 0.072, -0.159, 0.262)), (0.103, 0.087, 0.071), front),
        (0.523, 0.458),
        0.068,
        0.035,
    )
    brush.bone = "Eye" + t
    p = V((s * 0.126, -0.286, 0.344))
    tube(V((s * 0.058, -0.186, 0.284)), p, 0.021, 0.012, shell)
    # Growth bands taper towards the polished cornea.
    stalk = V((s * 0.058, -0.186, 0.284))
    for ring in range(5):
        band = 0.32 + ring * 0.116
        tube(
            stalk.lerp(p, band),
            stalk.lerp(p, band + 0.035),
            0.020 - 0.006 * band,
            0.019 - 0.006 * band,
            ink,
            8,
        )
    ball(p, (0.025, 0.024, 0.025), rim)
    ball(p - Y * 0.005, (0.021, 0.023, 0.022), rust)
    ball(p - Y * 0.008, (0.018, 0.021, 0.018), eye)
    ball(p - Y * 0.026 - X * 0.004 + Z * 0.008, (0.004,) * 3, glint)
    for j in range(3):
        tube(
            p - Y * 0.009 + Z * 0.013,
            p + V((s * (0.04 + 0.022 * j), -0.076, 0.061 - 0.021 * j)),
            0.0028,
            0.00025,
            rim,
            12,
            Z * -0.013,
        )
    brush.bone = "Jaw" + t
    for j in range(6):
        point = V((s * (0.022 + j * 0.011), -0.218, 0.259))
        tube(
            point,
            V((s * (0.012 + j * 0.008), -0.294, 0.172 + j * 0.005)),
            0.012,
            0.0015,
            ink if j % 2 else rim,
            14,
            V((s * 0.017, -0.014, 0.02)),
        )
    n = "Palp" + t
    brush.bone = n
    a = V((s * 0.145, -0.128, 0.265))
    k = V((s * 0.318, -0.228, 0.291))
    h = V((s * 0.307, -0.412, 0.213))
    shellpiece(a, k, 0.053)
    ball(k, (0.051,) * 3, shell)
    brush.bone = n + ".Grip"
    shellpiece(k, h, 0.069)
    grain(ball(h, (0.068, 0.076, 0.061), back), (0.467, 0.535))
    tube(h, h + V((s * 0.018, -0.152, -0.113)), 0.046, 0.002, shell, 14, X * s * 0.033)
    if s < 0:
        brush.bone = "Nip"
        tube(h, h + V((0.041, -0.149, -0.097)), 0.038, 0.0012, rim, 14, -X * -0.053)
brush.bone = "Paddle"
a = V((0.307, -0.412, 0.213))


def leaf(u, v):
    z = max(0, sin(pi * v)) ** 0.67
    return a + V(
        (
            -0.076 * v - 0.102 * z * cos(tau * u),
            -0.307 * v,
            -0.057 * v + 0.024 * z * sin(tau * u) + 0.057 * z * cos(tau * u),
        )
    )


blade = brush.grid("Ragged fan", leaf, 52, 30, front)
uv(
    blade,
    lambda i: (
        0.791 - 0.086 * (i // 53) / 30 + 0.043 * cos(tau * (i % 53) / 52),
        0.405 - 0.15 * (i // 53) / 30 + 0.033 * cos(tau * (i % 53) / 52),
    ),
)
for j in range(21):
    angle = 0.014 + 0.476 * j / 20
    brush.tube(
        "Ridge",
        lambda t: leaf(angle, t) + Z * 0.002,
        lambda t: 0.003 * (1 - 0.76 * t),
        rim if j % 3 else rust,
        18,
    )
    p = leaf(angle, 0.828)
    tube(p, p - Y * r(0.035, 0.068) - Z * 0.014, 0.006, 0.0003, ink)
finish(base, rig, None)
counts = (96, 26, 56, 18, 63, 52)


def pose(name, t, p, key, beat):
    run = name == "Move"
    idle = (name == "Idle") * sin(p)
    tuck = beat("Attack", 0.012, 0.266, 0.327, 0.486)
    swipe = beat("Attack", 0.341, 0.641, 0.681, 0.958)
    step = beat("Attack", 0.281, 0.511, 0.643, 0.925)
    hit = beat("Hit", 0.003, 0.266, 0.32, 0.991)
    raise_up = beat("Victory", 0.067, 0.372, 0.82, 0.999)
    hide = beat("Yield", 0.037, 0.875)
    shift = V(
        (
            0.027 * idle + 0.033 * run * sin(p) - 0.037 * tuck + 0.037 * swipe,
            -0.094 * step + 0.043 * hit,
            0.008 * idle
            - 0.023 * run * cos(p * 2)
            - 0.033 * run
            - 0.042 * tuck
            - 0.048 * step
            - 0.047 * hit
            - 0.092 * hide,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            X,
            0.051 * idle
            + 0.066 * run * sin(p)
            - 0.204 * hit
            + 0.232 * tuck
            - 0.176 * swipe
            - 0.25 * raise_up
            + 0.349 * hide,
        )
        @ Q(Z, 0.152 * idle + 0.198 * swipe),
    )
    key(
        "Bucket",
        Q(
            Y,
            0.065 * idle
            + 0.068 * run * sin(p)
            + 0.184 * hit
            - 0.132 * tuck
            + 0.147 * swipe
            + 0.234 * hide,
        )
        @ Q(X, 0.163 * step + 0.076 * raise_up),
    )
    key(
        "Handle",
        Q(
            bail_axis,
            0.14
            + 0.075 * idle
            + 0.136 * run * sin(p)
            + 0.37 * hit
            + 0.46 * tuck
            + 0.225 * swipe
            + 0.314 * hide,
        ),
    )
    key(
        "Kelp",
        Q(
            X,
            0.117 * idle
            + 0.303 * run * sin(p)
            - 0.303 * tuck
            + 0.376 * swipe
            + 0.174 * hit,
        ),
    )
    for s in (-1, 1):
        n = "Palp." + str(s)
        key(
            "Eye." + str(s),
            Q(
                X,
                0.052 * idle + 0.383 * hit + 0.269 * tuck - 0.27 * swipe + 0.561 * hide,
            )
            @ Q(Y, s * 0.14 * idle),
        )
        key(
            "Jaw." + str(s),
            Q(
                X,
                0.162 * sin(4 * p) * idle
                + 0.228 * run * sin(2 * p)
                + 0.243 * step
                + 0.352 * hit
                + 0.381 * raise_up,
            ),
        )
        key(
            n,
            Q(
                X,
                -0.031 * idle
                - 0.171 * run * sin(p) * s
                - 0.164 * tuck
                - 0.09 * step
                - 0.219 * hit
                - 0.411 * raise_up
                - 0.079 * hide,
            )
            @ Q(
                Z,
                s * (0.087 * idle + 0.528 * hit + 0.249 * raise_up)
                + (0.399 * tuck - 0.318 * swipe if s > 0 else -0.394 * swipe),
            ),
        )
        key(
            n + ".Grip",
            Q(X, -0.474 * tuck + 0.122 * swipe - 0.128 * hit - 0.179 * raise_up)
            @ Q(Z, (+0.232 * tuck - 0.035 * swipe) if s > 0 else 0.277 * swipe),
        )
    key(
        "Paddle",
        Q(Z, 0.106 * idle + 0.527 * tuck + 0.349 * step - 0.597 * swipe)
        @ Q(
            Y,
            0.104 * idle - 0.633 * tuck + 0.168 * step + 0.512 * hit + 0.583 * raise_up,
        ),
    )
    key("Nip", Q(Z, -0.182 * idle + 0.333 * step - 0.342 * hit - 0.716 * raise_up))
    for n, (a, k, h, tip) in legs.items():
        phase = p + pi * ((int(n.split(".")[1]) % 2) == (h.x > 0))
        travel = X * (0.087 * run * cos(phase)) + Z * (
            0.083 * run * max(0, sin(phase)) ** 2
        )
        if name == "Attack" and int(n.split(".")[1]) < 2:
            travel.y = -0.124 * step
            travel.z = 0.078 * beat(
                "Attack", 0.281, 0.387, 0.407, 0.511
            ) + 0.052 * beat("Attack", 0.643, 0.75, 0.78, 0.926)
        plant(legs, key, n, travel - shift)


bake(rig, counts, pose)
