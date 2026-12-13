"""Chapel Echo. Run on the restored Hollow Abbey blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 9
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(19237)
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


def grid(rows, cols, sample, mat, reverse=False, holes=()):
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
            if i < rows and j < cols and (i, j) not in holes:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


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


F = Q(Z, 0.737) @ (-Y)
R = Q(Z, 0.737) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


linen = paint("Pall", folder / "march-concepts/chapel_echo.webp")
reverse = paint(
    "Reverse and shoulder", folder / "march-back-paintings/chapel_echo-rear.webp"
)
for m in [linen, reverse]:
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.857
black = material("Empty chapel", (0.002, 0.001, 0.002))
lining = material("Wine lining", (0.064, 0.007, 0.009))
thread = material("Ivory thread", (0.531, 0.397, 0.294))
dust = material("Flax", (0.309, 0.216, 0.147))
russet = material("Oxidised silk", (0.159, 0.026, 0.014))
ruby = material("Crimson thread", (0.269, 0.044, 0.026))


def breath_material(name, alpha, emission):
    m = material(name, (0.569, 0.516, 0.479))
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Alpha"].default_value = alpha
    bs.inputs["Emission Color"].default_value = (0.474, 0.413, 0.374, 1)
    bs.inputs["Emission Strength"].default_value = emission
    return m


air = breath_material("Standing air", 0.017, 0.15)
edge = breath_material("Refracted rim", 0.112, 0.237)
lace = breath_material("Harmonic", 0.064, 0.197)
gleam = breath_material("Broken wave", 0.284, 0.502)

root = P(0, 0, 1.643)
chest = P(0, 0.021, 1.982)
neck = P(0, 0.103, 2.126)
layers = []
rings = [(2.185, 0.577), (1.929, 0.773), (1.36, 0.983), (0.787, 1.036)]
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
joint("Head", neck, P(0, 0.107, 2.466), "Chest")
for i, (z, r) in enumerate(rings):
    p = P(0, 0.013 - 0.071 * i, z)
    joint("Rib.%d" % i, p, p + Z * 0.141, "Root")


def ribbon_spine(i, t):
    a, length, radial, trail, swirl, flare, wine = layers[i]
    theta = a + swirl * t + 0.164 * sin(i * 3.67 + t * 5.838) * t
    out = R * sin(theta) + F * cos(theta)
    drift = trail * t * t * (0.713 + 0.287 * t)
    r = (
        0.162
        + radial * t
        + 0.071 * sin(t * pi)
        + flare * max(0, sin(t * pi * 0.733)) ** 3
    )
    return (
        out * r + P(0.096 * sin(4 * t + i) * t, 0.036 - drift, 2.056 - length * t),
        out,
        theta,
    )


for i in range(18):
    # The red inner turn falls nearly vertically before the cut ends
    # stream away. The upper strips lift as two empty sleeves.
    wine = i < 6
    sleeve = i in (15, 16, 17)
    a = (i if wine else i - 6) * tau / (6 if wine else 9) + (0.176 if wine else 0.058)
    length = rng.uniform(1.606, 1.788) if wine else rng.uniform(1.148, 1.677)
    radial = rng.uniform(0.079, 0.141) if wine else rng.uniform(0.281, 0.417)
    trail = rng.uniform(0.579, 0.937)
    swirl = rng.uniform(-0.86, -0.491)
    flare = 0
    if sleeve:
        a = [1.31, 4.928, 3.896][i - 15]
        length = [0.822, 0.766, 1.123][i - 15]
        radial = 0.391
        flare = 0.319
        trail = [0.411, 0.433, 0.621][i - 15]
        swirl = 0.53 if i == 15 else -0.279
    if i in (7, 11, 13):
        flare = 0.123
        trail += 0.296
    layers.append((a, length, radial, trail, swirl, flare, wine))
    points = [ribbon_spine(i, t)[0] for t in (0, 0.351, 0.661, 1)]
    for j in range(3):
        joint(
            "Train%d.%d" % (i, j),
            points[j],
            points[j + 1],
            "Chest" if j == 0 else "Train%d.%d" % (i, j - 1),
        )
bpy.ops.object.mode_set(mode="OBJECT")


# Looser weave near the edges and tips of the outer train.
gauze = []
for name, opacity in [("Spun linen", 0.83), ("Thin warp", 0.59), ("Last fibres", 0.32)]:
    m = reverse.copy()
    m.name = name
    m.surface_render_method = "BLENDED"
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = opacity
    gauze.append(m)
    materials.append(m)


def hem(rows, cols, holes, fn, mat, reverse=False, stitch=thread, thickness=0.002):
    # Missing cells are actual open holes, narrow braids trace the
    # longer runs of ripped warp and weft along the exposed edges.
    first = len(indices)
    grid(rows, cols, fn, mat, reverse, holes)
    if mat.name == "Reverse and shoulder" and rows == 39:
        for row in range(rows):
            for col in range(cols):
                if (row, col) in holes:
                    continue
                fringe = abs(2 * (col + 0.5) / cols - 1)
                thin = (
                    (row + 0.5) / rows
                    + 0.36 * fringe**4
                    + 0.07 * sin(row * 0.51 + col * 0.6)
                )
                if thin > 0.37:
                    indices[first] = materials.index(
                        gauze[int(thin > 0.68) + int(thin > 0.93)]
                    )
                first += 1
    for j in [0, 1]:
        tube(lambda t: fn(t, j)[0], thickness, lambda t: fn(t, j)[1], stitch, rows, 4)
    runs = []
    for i, j in sorted(holes):
        if (i, j - 1) not in holes and j > 0:
            runs.append((i, j, 1, 0))
        if (i, j + 1) not in holes and j + 1 < cols:
            runs.append((i, j + 1, 1, 0))
        if (i - 1, j) not in holes and i > 0:
            runs.append((i, j, 0, 1))
        if (i + 1, j) not in holes and i + 1 < rows:
            runs.append((i + 1, j, 0, 1))
    for i, j, di, dj in runs:
        if rng.random() > 0.389:
            continue

        def seam(t):
            return fn((i + di * t) / rows, (j + dj * t) / cols)

        tube(
            lambda u: seam(u)[0], thickness * 0.832, lambda u: seam(u)[1], stitch, 2, 3
        )


def ragged(rows, cols, n):
    holes = set()
    for j in range(n):
        u = int(rng.uniform(0.467, 0.996) * rows)
        v = rng.randrange(1, cols - 1)
        holes.add((u, v))
        if u < rows - 1 and rng.random() < 0.571:
            holes.add((u + 1, v))
    return holes


def fray(p, w, drift, r, shade):
    bend = R * rng.uniform(-0.019, 0.019) + F * rng.uniform(-0.021, 0.021)
    tube(
        lambda t: p + t * drift + bend * sin(pi * t),
        lambda t: r * (1 - 0.906 * t),
        w,
        shade,
        6,
        3,
    )


# Loose and individually torn vertical panels. A fixed longitudinal
# seam and a second rippling crease keep each strip legible in profile.
for i, (_, length, _, _, _, _, wine) in enumerate(layers):
    shade = ruby if wine else (dust if i % 3 else thread)
    width = rng.uniform(0.097, 0.157) if wine else rng.uniform(0.128, 0.193)
    if i > 14:
        width = 0.151

    def panel(t, v):
        f = 2 * v - 1
        p, d, theta = ribbon_spine(i, t)
        x = R * cos(theta) - F * sin(theta)
        # Two low-frequency folds twisted together, with frayed tips.
        g = 6.291 * v + 0.809 * i + 5.27 * t
        span = width * (0.596 + 0.481 * sin(pi * t) + 0.227 * t)
        p += x * f * span
        p += d * (
            0.028 * sin(g) + 0.016 * cos(3 * g + t) + 0.008 * sin(43 * v + i - 7 * t)
        )
        p += Z * (
            0.061 * f * sin(4 * t + i) * t
            - (0.065 * sin(13 * v + i) + 0.039 * sin(29 * v)) * (t**6)
        )
        if t < 0.142:
            w = mix("Chest", "Train%d.0" % i, ease(t / 0.142))
        elif t < 0.527:
            w = mix("Train%d.0" % i, "Train%d.1" % i, ease((t - 0.213) / 0.271))
        else:
            w = mix("Train%d.1" % i, "Train%d.2" % i, ease((t - 0.537) / 0.236))
        if wine:
            coords = uv(365 + 14 * v + 4 * sin(3 * t + i), 223 + 132 * t)
        else:
            coords = uv(268 + 32 * v + 23 * sin(t * 5 + i * 0.211), 132 + 176 * t)
        return p, w, coords

    # Use the reverse painting's long strips for the outer shroud.
    hem(39, 16, ragged(39, 16, 19), panel, linen if wine else reverse, True, shade)
    for j in range(7):
        v = rng.uniform(0.026, 0.981)
        p, w, _ = panel(1, v)
        vector = P(
            rng.uniform(-0.071, 0.061),
            rng.uniform(-0.137, -0.044),
            rng.uniform(-0.141, -0.033),
        )
        fray(p, w, vector, rng.uniform(0.002, 0.005), shade)
    for j in range(8):
        t, v = rng.uniform(0.467, 0.983), rng.choice([0, 1])
        p, w, _ = panel(t, v)
        fray(p, w, P(0.018 * (2 * v - 1), -0.034, -0.081), 0.0027, shade)

# Ragged shoulder mantle. A dark oxblood chasuble peeks out through
# the tears and the cowl falls in three loose diagonal folds.
torso = group("Chest")
skull = group("Head")
for under in (True, False):

    def cape(t, v):
        a = v * tau
        width = 0.153 + 0.267 * sin(pi * t * 0.473) - 0.021 * under
        depth = 0.106 + 0.166 * sin(pi * t * 0.427) - 0.024 * under
        z = 2.216 - (0.243 + 0.116 * cos(a) ** 2 + 0.012 * under) * t
        z += 0.021 * sin(6 * a) * t + 0.017 * sin(24 * a) * t**5 - 0.028 * under
        out = R * sin(a) + F * cos(a)
        p = P(sin(a) * width, 0.054 + depth * cos(a), z)
        p += out * (0.023 * sin(9 * a + 4 * t) * t + 0.011 * sin(17 * a - t))
        p += Z * 0.017 * cos(13 * a + 2 * t) * t
        coords = (
            uv(354 + 10 * sin(a), 176 + 104 * t)
            if under
            else uv(292 + 64 * sin(a), 77 + 48 * t + 10 * cos(a))
        )
        return p, torso, coords

    hem(
        15,
        106,
        ragged(15, 106, 59),
        cape,
        linen if under else reverse,
        True,
        ruby if under else thread,
        0.0025,
    )
    for j in range(62):
        p, w, _ = cape(1, rng.random())
        fray(
            p,
            w,
            P(0.018, -0.028, -rng.uniform(0.024, 0.081)),
            0.003,
            ruby if under else thread,
        )

for i in range(3):

    def cowl(t, v):
        a = v * tau
        d = R * sin(a) + F * cos(a)
        r = 0.188 + 0.031 * i + 0.042 * sin(pi * t) + 0.021 * cos(4 * a + 2 * i + t)
        p = P(
            0,
            0.057,
            2.247
            - 0.042 * i
            - 0.089 * t
            - 0.063 * cos(a - i * 0.622)
            + 0.034 * sin(3 * a + 2 * t),
        )
        p += d * r + R * sin(a) * 0.034 + Z * 0.021 * sin(7 * a + 3 * t)
        return (
            p,
            mix("Chest", "Head", ease((1 - t) * 0.831)),
            uv(281 + 25 * sin(a), 84 + 28 * t + 7 * cos(a)),
        )

    grid(13, 73, cowl, reverse, True)
    tube(lambda v: cowl(0.57, v)[0], 0.003, lambda v: cowl(0.57, v)[1], dust, 74, 4)

# A real opening in the hood. The rear crown rounds over into a
# pointed brow, and two turned facings frame a receding dark vault.
profile_rows = [
    (-0.211, 0.021, 0.035, 2.466),
    (-0.153, 0.118, 0.132, 2.435),
    (-0.072, 0.17, 0.208, 2.373),
    (0.019, 0.188, 0.236, 2.367),
    (0.13, 0.183, 0.249, 2.358),
    (0.223, 0.171, 0.241, 2.362),
    (0.281, 0.152, 0.217, 2.369),
    (0.318, 0.124, 0.195, 2.372),
]


def arch(t, v, inset=0):
    depth, x, z, h = profile(profile_rows, t)
    a = tau * v
    tip = max(0, cos(a)) ** 7
    opening = 0.934 - 0.226 * cos(a)
    dx = (x - inset) * sin(a) * opening
    dz = (z - inset) * cos(a)
    d = depth + 0.027 * cos(a) * t + 0.034 * tip * t * t - 0.029 * max(0, -cos(a)) * t
    p = P(dx, d, h + dz + 0.035 * tip * t)
    out = R * sin(a) + Z * cos(a)
    p += out * (
        0.008 * cos(7 * a + 3 * t)
        + 0.005 * sin(12 * a - 4 * t)
        + 0.003 * cos(21 * a + t)
    )
    p += R * (0.017 * sin(3 * t + 0.4))
    return p


for j in range(2):

    def face(t, v):
        a = tau * v
        u = t if j == 0 else 0.991 - 0.616 * t
        p = arch(u, v, 0.017 * j)
        if j:
            coords = uv(342 + 12 * sin(a), 68 + 7 * cos(a) + 13 * t)
        else:
            coords = uv(312 + 25 * sin(a) + 11 * sin(6 * t), 45 - 19 * cos(a) + 21 * t)
        return p, skull, coords

    grid(39, 68, face, reverse if j == 0 else linen, j == 0)


def facing(t, v):
    return arch(0.994 - 0.115 * t, v, 0.018 + 0.004 * sin(pi * t)), skull, (t, v)


grid(5, 68, facing, lining)
tube(lambda v: facing(0.16, v)[0], 0.0035, skull, ruby, 80, 5)


def opening(t, v):
    p = arch(0.551 + 0.067 * t, v, 0.029)
    p = p.lerp(P(0, -0.045, 2.346), 1 - t)
    return p, skull, (t, v)


grid(13, 61, opening, black)


def border(t, v):
    a = tau * v
    p = arch(0.923 + 0.077 * t, v)
    p += F * t * (0.009 * sin(33 * a) + 0.004 * cos(17 * a))
    p += (R * sin(a) + Z * cos(a)) * (0.006 - 0.016 * t * t)
    return p, skull, uv(311 + 16 * sin(a), 78 - 13 * cos(a) + 5 * t)


hem(7, 88, ragged(7, 88, 21), border, linen, True, thread, 0.0018)
for j in range(61):
    v = rng.random()
    p, w, _ = border(1, v)
    fray(
        p,
        w,
        P(rng.uniform(-0.012, 0.012), 0.007, rng.uniform(-0.029, -0.009)),
        0.0017,
        thread if j % 2 else russet,
    )
for j in range(14):
    a = j / 14
    tube(
        lambda t: arch(t, a) + P(0.004 * sin(a * tau), 0, 0.004 * cos(a * tau)),
        0.0023,
        skull,
        dust if j % 3 else thread,
        26,
        4,
    )

# Pointed crimson crown fold and two split tails at the nape.
for s in [-1, 1]:

    def tab(t, v):
        p = P(
            s * (0.049 + 0.107 * v) * (1 - 0.446 * t),
            -0.083 - 0.163 * t,
            2.473 + 0.082 * v - 0.041 * t,
        )
        p += P(
            0.013 * sin(t * 6 + s),
            -0.015 * sin(v * 13),
            0.043 * sin(t * pi) - 0.039 * sin(v * 7) * t,
        )
        return p, skull, uv(284 + 14 * v, 37 + 16 * t)

    hem(9, 10, ragged(9, 10, 6), tab, linen, s < 0, ruby)
    p, w, _ = tab(1, 0.588)
    fray(p, w, P(0, -0.02, -0.072), 0.0028, ruby)

# Transparent shells and broken interference lines. These are closed
# 3D circles, with a light rib tracing each leading edge and fine
# arc fragments suspended above and below their surfaces.
for i, (z, r) in enumerate(rings):
    c = P(0, 0.013 - 0.071 * i, z)
    w = group("Rib.%d" % i)

    def wave(t, v):
        a = tau * v
        out = R * cos(a) + F * sin(a)
        radius = r - 0.088 * t + 0.004 * sin(7 * a + 3 * i + t)
        p = c + out * radius
        p += Z * (
            0.084 * t
            + 0.014 * sin(3 * a + i)
            + 0.012 * cos(5 * a + 2 * t)
            + 0.004 * cos(13 * a)
        )
        return p, w, (t, v)

    grid(5, 104, wave, air)
    for j in range(3):
        tube(
            lambda v: wave(j * 0.5, v)[0],
            0.0031 if j == 0 else 0.0013,
            w,
            edge if j == 0 else lace,
            104,
            4,
        )
    for j in range(26):
        a = rng.random()
        d = rng.uniform(0.019, 0.124)
        h = rng.uniform(-0.027, 0.027)
        u = rng.uniform(0.03, 0.959)
        tube(
            lambda t: wave(u + 0.14 * sin(t * pi), a + d * t)[0] + Z * h,
            lambda t: 0.0023 * (0.133 + sin(pi * t)),
            w,
            gleam if j % 3 == 0 else lace,
            10,
            3,
        )
mesh = bpy.data.meshes.new("Frayed linen and resonance")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Chapel Echo · Hollow Abbey", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = True
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Last footfall", "ARMATURE").object = rig

counts = dict(
    zip(
        ("Idle", "Move", "Attack", "Hit", "Victory", "Yield"), (112, 42, 72, 20, 78, 64)
    )
)


def pose(name, t, p, key, beat):
    flying = name == "Move"
    waiting = name == "Idle"
    wind = 1 if flying or waiting else (1 - cos(p)) * 0.5

    def stroke(frame):
        return beat(
            "Attack", (frame - 9) / 72, frame / 72, (frame + 1) / 72, (frame + 11) / 72
        )

    def draw(frame):
        return beat(
            "Attack",
            (frame - 22) / 72,
            (frame - 12) / 72,
            (frame - 9) / 72,
            (frame - 2) / 72,
        )

    left, right = stroke(26), stroke(45)
    inhale = draw(26) + draw(45)
    call = left + 1.19 * right
    flinch = beat("Hit", 0, 0.226, 0.276, 0.713)
    recoil = beat("Hit", 0.293, 0.582, 0.613, 1)
    rise = beat("Victory", 0.023, 0.326, 0.514, 0.864)
    toll = beat("Victory", 0.36, 0.615, 0.655, 1)
    part = beat("Victory", 0.487, 0.906)
    crumble = beat("Yield", 0, 0.214, 0.314, 0.667)
    fall = beat("Yield", 0.219, 0.926)
    # Even on approach its missing feet have a cadence. The shoulder
    # dips before the sleeve, the torn ends catch up a beat later.
    gait = flying * sin(p)
    listen = waiting * sin(p)
    pulse = wind * sin(2 * p)
    shift = P(
        0.093 * gait + 0.052 * listen + 0.102 * (right - left) - 0.121 * flinch,
        0.053 * pulse
        + 0.294 * call
        - 0.148 * inhale
        - 0.229 * flinch
        - 0.112 * rise
        + 0.131 * toll,
        wind * 0.112
        + 0.087 * waiting
        + 0.068 * pulse
        + 0.032 * beat("Attack", 0.726, 0.803, 0.866, 0.993)
        + 0.021 * part
        + 0.201 * inhale
        - 0.106 * call
        + 0.219 * rise
        + 0.164 * flinch
        + 0.214 * crumble
        - 0.091 * fall,
    )
    key("Root", Q(), shift)
    yaw = (
        0.177 * gait
        + 0.101 * listen
        + 0.231 * (right - left)
        - 0.279 * flinch
        + 0.316 * rise
        - 0.456 * toll
        + 0.197 * part
        - 0.428 * fall
    )
    pitch = (
        0.183 * flying
        + 0.042 * pulse
        + 0.281 * call
        - 0.105 * inhale
        - 0.153 * flinch
        + 0.12 * recoil
        - 0.157 * rise
        + 0.233 * toll
        - 0.134 * crumble
        + 0.436 * fall
    )
    roll = (
        0.092 * gait
        + 0.062 * listen
        + 0.125 * (left - right)
        - 0.193 * flinch
        - 0.14 * part
        + 0.228 * fall
    )
    key("Chest", Q(Z, yaw) @ Q(R, pitch) @ Q(F, roll))
    key(
        "Head",
        Q(F, -roll * 0.7 + 0.129 * listen + 0.122 * crumble)
        @ Q(Z, 0.279 * listen - 0.164 * gait - 0.72 * yaw + 0.233 * flinch)
        @ Q(
            R,
            0.085 * pulse
            - 0.144 * flying
            + 0.282 * call
            - 0.151 * inhale
            - 0.269 * flinch
            + 0.161 * recoil
            - 0.24 * rise
            + 0.107 * part
            + 0.389 * fall,
        ),
    )
    for i in range(18):
        arm = i in (15, 16)
        s = 1 if i == 15 else -1
        for j in range(3):
            phase = 0.881 * i - 0.892 * j
            beatlag = wind * sin(p + phase)
            gust = wind * sin(2 * p + phase)
            wave = 0.072 * gust + 0.031 * beatlag + 0.038 * flying
            fan = 0.061 * beatlag + 0.066 * wind * sin(p - 0.742 * j)
            turn = (
                0.108 * gust - 0.127 * gait + 0.123 * rise - 0.239 * toll + 0.178 * fall
            )
            if not j:
                wave += (
                    0.065 * call
                    + 0.073 * inhale
                    + 0.084 * flinch
                    + 0.128 * rise
                    - 0.214 * fall
                )
                if arm:
                    extend = right if s == 1 else left
                    fan += (
                        s
                        * (
                            0.327 * inhale
                            + 0.682 * rise
                            + 0.397 * part
                            + 0.197 * flinch
                            + 0.529 * extend
                            - 0.249 * fall
                        )
                        + 0.212 * gait
                    )
                    turn -= s * (
                        0.683 * extend
                        - 0.341 * inhale
                        + 0.156 * toll
                        + 0.237 * s * gait
                    )
            else:
                wave += 0.097 * call + 0.12 * toll + 0.052 * flinch
                fan += 0.196 * sin(3 * p + phase) * wind * arm
            key("Train%d.%d" % (i, j), Q(Z, turn) @ Q(R, wave) @ Q(F, fan))
    # Two distinct waves gather, strike at ground level and rebound.
    # Compensate for the shoulder lunge so neither impact overshoots.
    for i, (z, r) in enumerate(rings):
        n = "Rib.%d" % i
        drop = charge = shock = 0
        delta = P(0, 0, 0)
        if i in (2, 3):
            hit = 26 if i == 3 else 45
            charge = draw(hit)
            drop = beat("Attack", (hit - 12) / 72, hit / 72, hit / 72, (hit + 16) / 72)
            shock = beat(
                "Attack",
                (hit - 4) / 72,
                (hit + 2) / 72,
                (hit + 3) / 72,
                (hit + 10) / 72,
            )
            delta = (
                P(-0.17 if i == 3 else 0.17, 1.607, 0.149)
                - P(0, 0.013 - 0.071 * i, z)
                - shift
            )
        breath = wind * sin(2 * p - 0.842 * i)
        sway = wind * sin(p - 0.627 * i)
        sinking = beat("Yield", 0.164 + 0.095 * (3 - i), 0.668 + 0.089 * (3 - i))
        off = P(
            0.041 * sway,
            0.04 * breath - 0.042 * flying * i,
            0.061 * breath + 0.159 * charge + 0.11 * rise * (2 - i),
        )
        off = off.lerp(P(0, -0.116, 0.16 + 0.056 * (3 - i) - z) - shift, sinking)
        tilt = 0.062 * sway + 0.064 * gait + 0.183 * flinch + 0.171 * toll
        bank = 0.058 * breath + 0.086 * rise + 0.081 * call
        spin = (-1) ** i * (
            p if flying or waiting else 1.717 * wind + 1.029 * part + 1.113 * fall
        )
        q = (
            Q(Z, spin)
            @ Q(R, tilt * (1 - drop) * (1 - sinking))
            @ Q(F, bank * (1 - drop) * (1 - sinking))
        )
        key(n, q, off.lerp(delta, drop))
        size = (
            1
            + 0.055 * breath
            - 0.337 * charge
            + 0.22 * rise
            - 0.212 * flinch
            + 0.116 * part
        )
        size = (
            size * (1 - drop) + (0.578 if i == 3 else 0.759) * drop + 0.221 * shock
        ) * (1 - 0.596 * sinking)
        rib = rig.pose.bones[n]
        rib.scale = V((size,) * 3)
        rib.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
