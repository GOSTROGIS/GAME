"""Ash Ladle Golem. Run on the restored Cinderward blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi, atan2, acos
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 12
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7791)
tau = 2 * pi


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def smooth(line, t):
    n = len(line) - 1
    i = max(0, min(n - 1, int(t)))
    a, b, c, d = [line[min(n, max(j, 0))] for j in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


verts = []
weights = []
uvs = []
faces = []
indices = []
materials = []


def group(n):
    return ((n, 1),)


def mix(n, m, t):
    return ((n, 1 - t), (m, t))


def grid(rows, cols, sample, mat, reverse=False):
    base = len(verts)
    if mat not in materials:
        materials.append(mat)
    index = materials.index(mat)
    for i in range(rows + 1):
        for j in range(cols + 1):
            p, w, uv = sample(i / rows, j / cols)
            verts.append(p)
            weights.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


def oval(p, x, y, z, mat, w, n=14, m=9, patch=(0.453, 0.357)):
    def at(u, v):
        a = tau * v
        point = p + sin(u * pi) * (x * cos(a) + y * sin(a)) - z * cos(u * pi)
        return (
            point,
            w,
            (patch[0] + 0.023 * cos(a), patch[1] + 0.019 * sin(a) + 0.043 * (u - 0.5)),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def tube(curve, radius, w, mat, n=10, k=6, texture=None):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (curve(min(1, u + 0.0001)) - curve(max(0, u - 0.0001))).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def at(u, v):
        a, b = frames[round(u * n)]
        r = radius(u) if callable(radius) else radius
        weight = w(u) if callable(w) else w
        coords = texture(u, v) if texture else (u, v)
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, coords

    grid(n, k, at, mat)


F = Q(Z, 0.326) @ (-Y)
R = Q(Z, 0.326) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Cinderward", folder / "march-concepts/ash_ladle_golem.webp")
back = paint("Ash timbers", folder / "march-back-paintings/ash_ladle_golem-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Soot", (0.014, 0.011, 0.012))
umber = material("Sable", (0.039, 0.022, 0.019))
gloss = material("Scorched oak", (0.071, 0.041, 0.031))
chestnut = material("Casing", (0.098, 0.051, 0.033))
rust = material("Cinnamon", (0.16, 0.096, 0.061))
mink = material("Mink", (0.218, 0.153, 0.104))
silt = material("Cream", (0.379, 0.276, 0.187))
ivory = material("Quill", (0.541, 0.439, 0.342))
honey = material("Brown iris", (0.194, 0.093, 0.027))
jet = material("Cornea", (0.005, 0.003, 0.002))
shine = material("Reflection", (0.568, 0.497, 0.394))
for m in (front, back, seal, gloss, charcoal, jet, honey, ink, shine):
    value = 0.156 if m in (jet, honey, ink, shine) else 0.561
    m.roughness = value
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = value


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


def polished(name, tint, metal=0.24, rough=0.34):
    m = material(name, tint)
    m.metallic = metal
    m.roughness = rough
    return m


gold = polished("Worn gold", (0.406, 0.202, 0.059), 0.636)
brass = polished("Beaten brass", (0.262, 0.117, 0.032), 0.568)
bronze = polished("Dark bronze", (0.129, 0.055, 0.016), 0.43)
lacquer = polished("Black lacquer", (0.008, 0.006, 0.012), 0.419, 0.193)
plum = polished("Coal eye", (0.031, 0.019, 0.046), 0.317, 0.189)
lilac = polished("Amethyst glint", (0.067, 0.043, 0.094), 0.346, 0.258)
onyx = polished("Scale", (0.019, 0.016, 0.022), 0.328, 0.347)


def bead(p, r, w, mat):
    oval(p, X * r, Y * r, Z * r, mat, w, 9, 6)


def ridge(a, b, r, w, color):
    tube(lambda t: a.lerp(b, t), lambda t: r * (1 - 0.952 * t), w, color, 6, 5)


oxide = polished("Iron oxide", (0.209, 0.042, 0.019), 0.32, 0.533)
ochre = polished("Runny glaze", (0.356, 0.107, 0.027), 0.26, 0.237)
biscuit = polished("Biscuit", (0.521, 0.302, 0.167), 0.071, 0.566)
slag = polished("Slag", (0.045, 0.018, 0.013), 0.36, 0.398)
iron = paint(
    "Blackened iron", folder / "march-back-paintings/ash_ladle_golem-rear.webp"
)
metal = iron.node_tree.nodes["Principled BSDF"]
metal.inputs["Metallic"].default_value = 0.491
metal.inputs["Roughness"].default_value = 0.418


def incandescent(name, rgb, value):
    m = material(name, rgb)
    m.use_nodes = True
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = (*rgb, 1)
    node.inputs["Emission Strength"].default_value = value
    return m


fire = incandescent("Heartfire", (0.967, 0.099, 0.003), 2.18)
spark = incandescent("Hot cinder", (0.997, 0.363, 0.031), 2.319)
ember = incandescent("Banked coals", (0.665, 0.065, 0.006), 1.63)
rag = paint("Charred sackcloth", folder / "march-concepts/ash_ladle_golem.webp")
rag.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.862

root = P(0, 0, 1.639)
chest = P(0, 0, 1.928)
neck = P(0, 0.022, 2.815)
anchor = P(0.539, 0.011, 2.601)
elbow = P(0.83, -0.116, 1.861)
hinge = P(1.006, 0.203, 1.124)
ladle = P(0.493, 0.304, -0.527).normalized()
bowl = hinge + ladle * 0.697
mouth = (Z - ladle * ladle.z).normalized()
across = mouth.cross(ladle)
legs = {}
fingers = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = chest


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Chest", chest, neck, "Root")
joint("Head", neck, P(0, 0.011, 3.217), "Chest")
joint("Scoop", anchor, elbow, "Chest")
joint("Scoop.Lower", elbow, hinge, "Scoop")
joint("Scoop.Foot", hinge, bowl, "Scoop.Lower")
joint("Ladle", bowl, bowl + ladle * 0.429, "Scoop.Foot")
joint("Apron", P(0, 0.233, 1.701), P(0.156, 0.34, 1.054), "Root")
joint("Sash", P(-0.063, -0.215, 1.707), P(-0.064, -0.249, 1.168), "Root")
arms = {"Scoop": (anchor, elbow, hinge, bowl)}
for s in (-1, 1):
    n = "Leg." + str(s)
    a, k, h, toe = [
        P(s * x, d, z)
        for x, d, z in [
            (0.21, 0, 1.594),
            (0.294, 0.102, 0.919),
            (0.341, -0.018, 0.231),
            (0.364, 0.263, 0.043),
        ]
    ]
    legs[n] = (a, k, h, toe)
    joint(n, a, k, "Root")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, toe, n + ".Lower")

shoulder = P(-0.568, -0.017, 2.622)
crook = P(-0.993, 0.043, 1.979)
wrist = P(-1.081, 0.287, 1.438)
palm = P(-1.064, 0.318, 1.236)
joint("Arm", shoulder, crook, "Chest")
joint("Forearm", crook, wrist, "Arm")
joint("Hand", wrist, palm, "Forearm")
for j in range(5):
    x = (j - 1.5) * 0.066
    if j == 4:
        a, b, c = (
            P(-0.967, 0.336, 1.376),
            P(-0.851, 0.392, 1.267),
            P(-0.893, 0.431, 1.171),
        )
    else:
        a = palm + P(x, 0.004, 0.007 * abs(j - 1))
        b = a + P(x * 0.276, 0.047, -0.121 + 0.011 * abs(j - 1))
        c = b + P(0.039, 0.068, -0.057)
    fingers[j] = a, b, c
    joint("Finger%d" % j, a, b, "Hand")
    joint("Finger%d.Tip" % j, b, c, "Finger%d" % j)
bpy.ops.object.mode_set(mode="OBJECT")

# Hand-cut beams are keyed by the two widths of the stock. The
# exposed end grain is broken across a different plane on each end.
split = set()


def timber(a, b, x, y, w, mat, hot=False, flat=False, scar=True, metal=False):
    d = (b - a).normalized()
    if x.cross(y).dot(d) < 0:
        y = -y
    steps = [
        (-0.68, -1),
        (0.75, -1),
        (1, -0.692),
        (1, 0.752),
        (0.74, 1),
        (-0.783, 1),
        (-1, 0.688),
        (-1, -0.706),
    ]
    size = min(x.length, y.length)
    warp = [rng.uniform(-0.491, 0.416) * size for _ in steps]
    stretch = [rng.uniform(-0.41, 0.557) * size for _ in steps]
    seed = rng.random() * tau
    x0, y0 = (190, 52) if mat == front else ((263, 406) if metal else (224, 456))
    x0 += rng.uniform(-13, 13)

    def corner(t, i):
        u, v = steps[i]
        q = a.lerp(b, t)
        if not metal:
            q += d * ((1 - t) * warp[i] + t * stretch[i])
            q += x * 0.097 * sin(pi * t) * sin(seed + t * 7)
        r = 1 + 0.031 * sin(seed + i * 3 + t * 9) - 0.076 * t
        p = q + (x * u + y * v) * r
        if flat:
            p.z = max(0, p.z) if t < 1 else 0
        return p

    def point(t, v):
        g = v * 8
        j = int(g)
        return corner(t, j % 8).lerp(corner(t, (j + 1) % 8), g - j)

    def board(t, v):
        p = point(t, v)
        return (
            p,
            w,
            uv(
                x0 + 16 * sin(tau * v) + 3 * sin(t * 4),
                y0 + 54 * t + 3 * sin(2 * tau * v),
            ),
        )

    split.update(range(len(faces), len(faces) + 32))
    grid(4, 8, board, mat)
    for end in (0, 1):
        origin = b if end else a
        if flat and end:
            origin = V((b.x, b.y, 0))

        def cap(t, v):
            return origin.lerp(point(end, v), t), w, (t, v)

        grid(1, 8, cap, ember if hot and end else slag if metal else seal, not end)
    if not scar:
        return
    # Charred splits follow the grain toward the ragged ends. Raised
    # slivers break the otherwise straight silhouette of cut wood.
    if not flat and not metal and size > 0.035:
        for j in range(3):
            q = 0.059 + 0.321 * j + 0.035 * sin(seed + j)
            start = 0.323 + 0.21 * cos(seed + 3 * j)
            a0 = point(start, q)
            a1 = point(0.982, q + 0.025)
            outside = (a0 - a.lerp(b, start)).normalized()
            tube(
                lambda u: a0.lerp(a1, u) + outside * 0.003 * sin(9 * u),
                lambda u: size * (0.073 - 0.048 * u),
                w,
                ink,
                5,
                3,
            )
            if hot or j == 1:
                p = point(0.761, q)
                ridge(
                    p,
                    a1 + outside * size * 0.167 + d * 0.031,
                    size * 0.124,
                    w,
                    umber if j else ember,
                )

    for i in range(2 if hot else 1):
        v = (rng.randrange(4) * 2 + rng.uniform(0.12, 0.91)) / 8
        t0 = rng.uniform(0.16, 0.54)
        t1 = rng.uniform(0.751, 0.963)

        def fissure(t):
            u = t0 + (t1 - t0) * t
            q = v + 0.008 * sin(t * 8)
            return point(u, q)

        tube(
            fissure,
            lambda t: size * (0.123 if hot else 0.066) * (0.469 + 0.581 * sin(pi * t)),
            w,
            fire if hot and i == 0 else ink,
            7,
            3,
        )
        if hot:
            p = fissure(0.613)
            oval(p, X * 0.006, Y * 0.006, Z * 0.012, spark, w, 5, 4)


def axes(d):
    p = d.cross(F).normalized()
    return p, d.cross(p).normalized()


def bundle(a, b, r0, r1, count, w, hue=back, heat=0.25, flat=False):
    d = (b - a).normalized()
    u, v = axes(d)
    tube(
        lambda t: a.lerp(b, t),
        lambda t: (r0 * (1 - t) + r1 * t) * 0.689,
        w,
        onyx,
        9,
        11,
    )
    for i in range(count):
        q = i * tau / count
        out = u * cos(q) + v * sin(q)
        side = d.cross(out)
        radius = (r0 + r1) * 0.5
        tilt = side * rng.uniform(-0.138, 0.132) * radius
        start = (
            a
            + out * r0 * rng.uniform(0.647, 0.828)
            + tilt
            - d * rng.uniform(0.003, 0.073)
        )
        end = b + out * r1 * rng.uniform(0.653, 0.831) - tilt
        if flat:
            end.z = 0
        else:
            end += d * rng.uniform(0.001, 0.093)
        timber(
            start,
            end,
            out * radius * 0.293,
            side * radius * (2.636 / count),
            w,
            hue,
            rng.random() < heat,
            flat,
        )


def strap(origin, d, r, half, w, angle=0, n=12):
    u, v = axes(d)

    def belt(t, q):
        a = q * tau + angle
        p = origin + d * half * (2 * t - 1)
        return (
            p + (u * cos(a) + v * sin(a)) * r,
            w,
            uv(290 + 42 * sin(3 * a), 153 + 30 * t),
        )

    grid(3, n * 2, belt, iron)
    for j in (0, 1):
        tube(lambda q: belt(j, q)[0], 0.007, w, bronze, n * 2, 4)
    for i in range(n):
        p = belt(0.5, i / n)[0]
        bead(p, 0.016, w, slag)
        bead(origin + (p - origin) * 1.041, 0.011, w, brass)


base = group("Root")
torso = group("Chest")
skull = group("Head")
oval(root, R * 0.361, F * 0.249, Z * 0.244, back, base, 17, 12, uv(313, 174))
bundle(root - Z * 0.043, chest + Z * 0.209, 0.262, 0.281, 11, base)
# The hearth flares from the girdling hoop to an overhanging
# row of charred ribs; the wider upper ends hold an ember collar.
for i in range(17):
    a = tau * i / 17
    out = R * cos(a) + F * sin(a)
    side = Z.cross(out)
    p = chest + P(0.234 * cos(a), 0.176 * sin(a), -0.087 + rng.uniform(-0.021, 0.15))
    q = neck + P(0.481 * cos(a), 0.253 * sin(a), rng.uniform(-0.158, 0.012))
    timber(
        q,
        p,
        out * 0.064,
        side * 0.084,
        torso,
        front if sin(a) > 0 else back,
        i % 3 != 1,
    )
oval(P(0, 0, 2.362), R * 0.316, F * 0.158, Z * 0.43, back, torso, 19, 13, uv(324, 117))
strap(P(0, 0, 2.01), Z, 0.317, 0.067, torso)
band_start = len(verts)
strap(P(0, 0, 2.469), (Z - R * 0.298).normalized(), 0.422, 0.053, torso)
# Elliptical hoops need to sit over the timber along the short axis.
# Compress the front and back of the upper band toward the breast.
for i in range(band_start, len(verts)):

    if weights[i] == torso:
        verts[i] -= F * verts[i].dot(F) * 0.249

for s in (-1, 1):
    # Splintered shoulder fans are mounted to the yoke.
    p = P(s * 0.587, 0, 2.636)
    oval(p, R * 0.32, F * 0.268, Z * 0.264, iron, torso, 18, 11, uv(314, 134))
    for j in range(15):
        a = tau * j / 15
        out = F * cos(a) + P(s * 0.71, 0, 0.69) * sin(a)
        d = P(s * 0.65, -0.066, -0.78).normalized()
        a0 = p - d * rng.uniform(0.102, 0.391) + out * 0.191
        a1 = p + d * rng.uniform(0.292, 0.578) + out * 0.341
        timber(
            a0,
            a1,
            out * 0.081,
            d.cross(out) * 0.083,
            torso,
            front if j % 2 else back,
            j % 3 == 1,
        )
    n = "Leg." + str(s)
    a, k, h, tip = legs[n]
    for j, (p, q, part) in enumerate([(a, k, n), (k, h, n + ".Lower")]):
        d = (q - p).normalized()
        w = group(part)
        bundle(p, q, 0.184, 0.165, 10, w, back if j == 1 else front, 0.27)
        strap(p.lerp(q, 0.635 if j == 0 else 0.586), d, 0.196, 0.052, w, n=9)
        oval(p, R * 0.154, F * 0.16, Z * 0.164, iron, w, 12, 8, uv(267, 403))
    w = group(n + ".Foot")
    for j in range(11):
        a0 = tau * j / 11
        out = R * cos(a0) + F * sin(a0)
        side = Z.cross(out)
        q = h + P(0.167 * cos(a0), 0.104 + 0.229 * sin(a0), -h.z)
        timber(
            h + out * 0.12 + Z * 0.088,
            q,
            out * 0.063,
            side * 0.068,
            w,
            back,
            False,
            True,
            False,
        )
    oval(
        h + P(0, 0.068, -0.102),
        R * 0.179,
        F * 0.24,
        Z * 0.126,
        back,
        w,
        16,
        9,
        uv(241, 537),
    )
    strap(h + Z * 0.031, Z, 0.183, 0.047, w, n=9)
    tube(
        lambda t: h + P(0.191 * cos(pi * t), 0.21, -0.118 + 0.106 * sin(pi * t)),
        0.031,
        w,
        iron,
        16,
        7,
        patch(261, 445, 16, 19),
    )

# Bound left arm, jointed coal-black fingers and opposing thumb.
for a, b, r, n in [
    (shoulder, crook, 0.167, "Arm"),
    (crook, wrist, 0.183, "Forearm"),
    (anchor, elbow, 0.136, "Scoop"),
]:
    d = (b - a).normalized()
    w = group(n)
    bundle(a, b, r, r * 0.838, 9, w, front, 0.29)
    strap(a.lerp(b, 0.338), d, r * 1.095, 0.051, w, n=8)
    if n == "Forearm":
        strap(a.lerp(b, 0.854), d, 0.176, 0.042, w, n=9)
    oval(b, R * r * 0.75, F * r * 0.751, Z * r * 0.742, iron, w, 11, 8, uv(164, 317))
bundle(wrist, palm, 0.146, 0.117, 7, group("Hand"), back, 0.146)
for j, (a, b, c) in fingers.items():
    for k, (p, q) in enumerate([(a, b), (b, c)]):
        w = group("Finger%d" % j + (".Tip" if k else ""))
        bead(p, 0.033, w, slag)
        timber(p, q, R * 0.031, F * 0.039, w, back, j == 1 and k == 0)
        if k:
            ridge(q, q + P(0.021, 0.035, 0.019), 0.023, w, charcoal)

# The face is a mask of burnt vertical staves divided by coal-black
# slots with glowing eyes recessed beneath broken ash brows.
oval(neck + Z * 0.158, R * 0.148, F * 0.131, Z * 0.187, ink, skull, 22, 13)
for j in range(13):
    a = tau * j / 13
    out = F * cos(a) + R * sin(a)
    side = Z.cross(out)
    p = neck + out * 0.132 - Z * 0.052
    q = neck + out * 0.166 + Z * rng.uniform(0.329, 0.448)
    if j in (1, 12):
        timber(p, p.lerp(q, 0.536), out * 0.043, side * 0.038, skull, back, False)
        timber(q, q.lerp(p, 0.258), out * 0.036, side * 0.041, skull, front, False)
    else:
        timber(p, q, out * 0.046, side * 0.043, skull, back, j in (2, 7, 11))
for s in (-1, 1):
    out = (F + R * s * 0.336).normalized()
    side = (R - F * s * 0.336).normalized()
    p = neck + P(0.076 * s, 0.142, 0.211)
    oval(p, side * 0.047, out * 0.023, Z * 0.038, ink, skull, 17, 11)
    oval(p + out * 0.016, side * 0.019, out * 0.011, Z * 0.013, ember, skull, 13, 9)
    oval(p + out * 0.026, side * 0.011, out * 0.006, Z * 0.011, spark, skull, 11, 8)
    timber(
        p + P(-s * 0.046, 0.021, 0.019),
        p + P(s * 0.058, -0.017, 0.058),
        out * 0.027,
        Z * 0.015,
        skull,
        back,
        scar=False,
    )
    for j in range(3):
        q = p + P((j - 1) * s * 0.029, 0.011, -0.037)
        ridge(q, q + P(-0.019 * s, -0.004, -0.08 - 0.017 * j), 0.014, skull, umber)

for s in (-1, 1):
    for j in range(3):
        p = neck + P(s * (0.036 + 0.035 * j), 0.168 - 0.014 * j, 0.167 - 0.014 * j)
        q = p + P(-0.019 * s, 0.017, -0.153 + 0.014 * j)
        timber(p, q, R * 0.014, F * 0.017, skull, front, False)
    for j in range(8):
        p = neck + P(
            s * (0.047 + 0.013 * j), 0.144 - 0.009 * j, 0.287 + 0.015 * sin(3 * j)
        )
        q = p + P(-0.023 * s, 0.011, 0.104 + 0.061 * cos(5 * j))
        ridge(p, q, 0.014, skull, umber if j % 2 else charcoal)
        if j == 1:
            ridge(p, q, 0.007, skull, fire)
    for j in range(7):
        # Projecting stakes on the shoulder and their smouldering ends.
        a = 1.138 * j
        p = P(s * (0.581 + 0.194 * cos(a)), 0.161 * sin(a), 2.792)
        q = p + P(s * (0.229 + 0.135 * cos(3 * a)), 0.084, 0.132 * sin(5 * a) - 0.089)
        timber(p, q, F * 0.047, Z * 0.054, torso, back, j % 2 == 0)
# Frayed collar and hip wrappings. Separate central tabs lift clear
# of the thighs in motion. Notched hems break up the woven silhouette.
for collar in (False, True):
    w = torso if collar else base
    p = P(0, 0, 2.754 if collar else 1.697)
    rx, ry = (0.404, 0.324) if collar else (0.383, 0.302)
    for j in range(4):
        a0 = 1.51 * j

        def band(t, v):
            a = a0 + v * 2.13
            radius = 0.028 * sin(3 * a + 2 * t) + 0.008 * cos(27 * a + 9 * t)
            z = -0.086 * t + 0.073 * sin(3 * a + 1.3 * j) + 0.014 * cos(13 * a + 3 * t)
            pos = p + P((rx + radius) * sin(a), (ry + radius) * cos(a), z)
            return pos, w, uv(332 + 22 * t, 243 + 59 * v)

        grid(6, 21, band, rag, True)
        tube(lambda v: band(0.96, v)[0], 0.009, w, mink, 22, 4)
    count = 16 if collar else 18
    for j in range(count):
        angle = j * tau / count
        c = cos(angle)
        length = (
            rng.uniform(0.069, 0.152)
            if collar
            else rng.uniform(0.148, 0.378) + 0.371 * abs(c) ** 9
        )

        def flap(t, v):
            a = angle + 0.491 * (v - 0.5) + 0.042 * sin(pi * t)
            r = (
                0.019
                + 0.093 * t
                + 0.023 * sin(17 * v + t)
                + 0.013 * sin(18 * t + 5 * v)
            )
            z = (
                length
                * t
                * (1 - 0.162 * abs(v - 0.5) + 0.059 * sin(31 * v) + 0.073 * sin(12 * v))
            )
            q = p + P((rx + r) * sin(a), (ry + r) * cos(a), -z)
            weights = group("Chest" if collar else "Root")
            if not collar and abs(c) > 0.71:
                weights = mix("Root", "Apron" if c > 0 else "Sash", ease(t * 2.547))
            return q, weights, uv(344 + 18 * v + 6 * sin(3 * t), 258 + 77 * t)

        grid(12, 11, flap, rag, True)
        for i in range(4):
            q, weight, _ = flap(1, rng.random())
            ridge(q, q + P(0.014, 0, -rng.uniform(0.021, 0.076)), 0.004, weight, rust)

# Blackened scoop, broad riveted tang, hinged cheek plates and ash
# caked over the lip. All ladle parts are one rigid assembly in motion.
fore = group("Scoop.Lower")
grip = group("Scoop.Foot")
tool = group("Ladle")
d = (hinge - elbow).normalized()
u, v = axes(d)
timber(elbow, hinge, u * 0.071, v * 0.083, fore, iron, metal=True)
for j in range(5):
    p = elbow.lerp(hinge, (j + 0.5) / 5) - v * 0.075
    bead(p, 0.024, fore, bronze)
strap(elbow + d * 0.074, d, 0.132, 0.07, fore, n=7)
for s in (-1, 1):
    p = hinge + u * 0.074 * s
    timber(p - d * 0.153, p + d * 0.096, u * 0.023, v * 0.102, fore, iron, metal=True)
    bead(p + u * 0.032 * s, 0.052, fore, bronze)
    bead(p + u * 0.078 * s, 0.025, fore, slag)
timber(
    hinge, bowl - ladle * 0.282, across * 0.088, mouth * 0.049, grip, iron, metal=True
)
bead(hinge, 0.091, grip, slag)
start = len(verts)


def cup(t, q, inner=False):
    theta = tau * q
    level = pi * 0.505 * t
    r = (0.401 if inner else 0.433) * sin(level)
    offset = across * sin(theta) + ladle * cos(theta)
    p = bowl + offset * r - mouth * (0.383 if inner else 0.417) * cos(level)
    p += mouth * 0.007 * cos(theta * 12) * t**4
    return p, tool, uv(521 + 49 * sin(theta) * t, 412 + 39 * cos(theta) * t)


grid(24, 52, cup, front)
grid(19, 48, lambda t, v: cup(t, v, True), iron, True)


def edge(t, v):
    return cup(1, v)[0].lerp(cup(1, v, True)[0], t), tool, (t, v)


grid(2, 56, edge, bronze)
tube(lambda v: cup(1, v)[0], 0.009, tool, iron, 72, 6, patch(105, 312, 18, 30))
for j in range(15):
    p = cup(0.864, j / 15)[0]
    bead(p, 0.014, tool, bronze)
for j in range(47):
    v = rng.uniform(-0.124, 0.102)
    t = rng.uniform(0.824, 1)
    p = cup(t, v, j % 2 == 0)[0]
    r = rng.uniform(0.008, 0.031)
    oval(
        p,
        across * r,
        ladle * r * 0.68,
        mouth * r * 0.86,
        rng.choice([mink, rust, silt, gloss]),
        tool,
        8,
        5,
    )
    if j % 4 == 0:
        q = cup(1, v)[0]
        ridge(
            q, q - Z * rng.uniform(0.047, 0.139), 0.012, tool, silt if j % 3 else mink
        )
floor_points = [p - hinge for p in verts[start:]]
mesh = bpy.data.meshes.new("Burning timbers and slag")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Ash Ladle Golem · Cinderward", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = f.index not in split
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Shoulder sweep", "ARMATURE").object = rig


theta0 = acos(-ladle.z)
phi0 = atan2(ladle.dot(F), ladle.dot(R))


def orient(theta, phi):
    return Q(Q(Z, -phi) @ F, theta - theta0) @ Q(Z, phi0 - phi)


def aim(theta, phi):
    return P(sin(theta) * cos(phi), sin(theta) * sin(phi), -cos(theta))


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    run = float(name == "Move")
    breath = idle * sin(p * 2)
    step = run * sin(p)
    stride = run * cos(p)
    glance = beat("Idle", 0.109, 0.347, 0.521, 0.804)
    stoke = beat("Idle", 0.432, 0.641, 0.749, 0.979)

    def attack(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    wind = attack(0, 12, 13, 23)
    dig = attack(12, 23, 31, 40)
    strain = attack(23, 31, 33, 42)
    arc = attack(31, 43, 55, 75)
    strike = attack(34, 45, 45, 58)
    cross = attack(36, 53, 53, 74)
    follow = attack(45, 53, 54, 71)
    hurt = beat("Hit", 0, 0.213, 0.287, 0.719)
    recoil = beat("Hit", 0.179, 0.534, 0.593, 1)
    cheer = beat("Victory", 0.036, 0.428, 0.671, 0.949)
    pour = beat("Victory", 0.386, 0.617, 0.638, 0.917)
    proud = beat("Victory", 0.508, 0.756)
    sink = beat("Yield", 0.097, 0.619)
    bow = beat("Yield", 0.312, 0.882)
    shift = P(
        0.047 * step - 0.061 * hurt - 0.031 * sink,
        0.016 * breath - 0.104 * hurt + 0.046 * recoil - 0.221 * sink,
        0.013 * breath
        - 0.049 * run
        - 0.023 * run * cos(p * 2)
        - 0.076 * recoil
        - 0.439 * sink,
    )
    key("Root", Q(), shift)
    body = (
        Q(
            Z,
            0.047 * glance
            + 0.132 * stride
            + 0.192 * wind
            + 0.107 * dig
            - 0.284 * cross
            - 0.183 * hurt
            + 0.15 * recoil
            + 0.137 * cheer
            - 0.085 * bow,
        )
        @ Q(
            R,
            0.026 * breath
            + 0.073 * run
            + 0.107 * dig
            - 0.082 * strike
            - 0.141 * hurt
            + 0.074 * recoil
            - 0.116 * cheer
            + 0.366 * bow,
        )
        @ Q(
            F,
            0.054 * step
            + 0.051 * wind
            - 0.112 * dig
            + 0.071 * cross
            + 0.096 * hurt
            - 0.093 * bow,
        )
    )
    # The upper body rolls about the scoop shoulder throughout the
    # attack, so its world-space socket stays put even during recovery.
    adjust = anchor - chest - body @ (anchor - chest) if name == "Attack" else V()
    key("Chest", body, adjust)
    key(
        "Head",
        Q(
            Z,
            0.37 * glance
            - 0.196 * stoke
            - 0.169 * stride
            + 0.438 * wind
            + 0.283 * dig
            - 0.35 * cross
            - 0.19 * hurt
            + 0.24 * recoil
            + 0.326 * pour
            - 0.31 * proud
            - 0.274 * bow,
        )
        @ Q(
            R,
            -0.033 * breath
            + 0.098 * stoke
            - 0.062 * run
            + 0.339 * dig
            + 0.113 * strain
            - 0.153 * strike
            + 0.217 * hurt
            - 0.243 * cheer
            + 0.361 * bow,
        ),
    )
    key(
        "Sash",
        Q(R, 0.074 * breath - 0.208 * abs(step) - 0.312 * sink + 0.114 * cheer)
        @ Q(F, 0.115 * step + 0.149 * cross),
    )
    key(
        "Apron",
        Q(
            R,
            -0.056 * breath
            - 0.283 * abs(stride)
            - 0.218 * hurt
            - 0.431 * sink
            - 0.11 * dig,
        )
        @ Q(F, -0.123 * step - 0.182 * follow),
    )
    key(
        "Arm",
        Q(
            R,
            0.091 * breath
            - 0.416 * stride
            - 0.284 * wind
            - 0.372 * dig
            + 0.416 * strike
            + 0.328 * follow
            - 0.477 * hurt
            - 0.861 * cheer
            - 0.433 * sink,
        )
        @ Q(
            F,
            -0.166 * glance
            - 0.36 * wind
            - 0.242 * strike
            - 0.471 * recoil
            - 0.791 * cheer
            - 0.188 * sink,
        ),
    )
    key(
        "Forearm",
        Q(
            R,
            -0.143 * stoke
            - 0.12 * run
            - 0.176 * dig
            - 0.273 * strike
            - 0.241 * hurt
            - 0.676 * cheer
            - 0.419 * bow,
        ),
    )
    key(
        "Hand",
        Q(
            F,
            0.136 * stoke
            + 0.159 * step
            + 0.119 * dig
            - 0.259 * recoil
            - 0.332 * cheer
            - 0.239 * bow,
        ),
    )
    for j in range(5):
        curl = (
            0.112 * breath
            + 0.258 * stoke
            + 0.117 * run
            + 0.32 * strain
            + 0.471 * strike
            + 0.364 * hurt
            + 0.724 * cheer
            - 0.205 * bow
        )
        axis = R if j != 4 else Z
        key("Finger%d" % j, Q(axis, -(0.816 + 0.043 * j) * curl))
        key("Finger%d.Tip" % j, Q(axis, -0.612 * curl))

    shoulder_world = chest + shift + adjust + body @ (anchor - chest)
    # Each transition is a rigid turn of the complete wrist and bowl.
    # The dig clearance includes worn metal and the ash on the rim.
    if name == "Attack":
        theta = theta0 + 0.296 * wind
        phi = phi0 - 0.242 * wind
        pose_q = orient(theta, phi)
        hand = hinge + P(0.227 * wind, -0.285 * wind, 0.331 * wind)
        scrape = orient(0.244, 0.539)
        floor = -min((scrape @ q).z for q in floor_points)
        ground = P(1.101, 0.281, floor + 0.00015)
        hand = hand.lerp(ground, dig)
        pose_q = pose_q.slerp(scrape, dig)
        # Sweep from the outer right through the center then carry
        # the weight well across the left foot before drawing back.
        phase = ease((t * 76 - 31) / 22)
        phi = 0.284 + 2.304 * phase
        theta = 0.794 + 0.118 * strike + 0.149 * follow
        radius = 1.384 + 0.225 * strike + 0.076 * follow
        hand = hand.lerp(anchor + aim(theta, phi) * radius, arc)
        pose_q = pose_q.slerp(orient(theta, phi), arc)
    else:
        hand = shoulder_world + body @ (hinge - anchor)
        hand += P(
            0.079 * stoke + 0.127 * run + 0.362 * cheer + 0.185 * hurt + 0.241 * sink,
            -0.093 * glance
            + 0.356 * stride
            + 0.589 * cheer
            - 0.168 * hurt
            + 0.409 * bow,
            0.112 * stoke + 0.146 * run + 0.352 * hurt + 1.325 * cheer + 0.509 * sink,
        )
        pose_q = orient(
            theta0
            + 0.051 * breath
            + 0.227 * stoke
            + 0.117 * stride
            + 0.274 * hurt
            + 0.719 * cheer
            + 0.252 * bow,
            phi0 + 0.136 * glance + 0.211 * step - 0.331 * hurt + 0.283 * cheer,
        )
        pose_q = pose_q @ Q(ladle, -1.197 * pour + 0.271 * recoil)

    def grip(n, q):
        key(n, q @ body.inverted() @ pose_q if n == "Scoop.Foot" else q)

    plant(
        arms, grip, "Scoop", body.inverted() @ (hand - shoulder_world) + anchor - hinge
    )
    key("Ladle")
    for n, (a, k, h, toe) in legs.items():
        s = 1 if a.dot(R) > 0 else -1
        lift = max(0, s * step) ** 2
        goal = h + P(0.029 * s * lift, -s * 0.286 * stride, 0.174 * lift)

        def solve(part, q):
            key(part, q @ Q(R, -0.11 * lift) if part.endswith(".Foot") else q)

        plant(legs, solve, n, goal - h - shift)


bake(rig, (100, 38, 76, 21, 74, 58), pose)
