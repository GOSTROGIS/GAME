"""Otto Lint, brick seam listener. Fitted on his studio skeleton."""

from types import SimpleNamespace

import bpy, bmesh, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) > 10000
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Brick seam listener")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1672)
front = paint("Wet bricks", folder / "march-concepts/otto_lint.webp")
rear = paint("Corks", folder / "march-back-paintings/otto_lint-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.212, 0.102, 0.066))
rose = material("Nail beds", (0.284, 0.152, 0.106))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.049 * k, 0.028 * k, 0.019 * k))
    for i, k in enumerate((0.21, 0.51, 1, 1.91))
]
reed = [
    material("Raw umber " + str(i), (0.064 * k, 0.034 * k, 0.019 * k))
    for i, k in enumerate((0.24, 0.47, 0.69, 1, 1.66))
]
for cloth in (front, rear):
    shader = cloth.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.94
    shader.inputs["Specular IOR Level"].default_value = 0.135
toward = V((0, -1, 0))
right = Z.cross(toward)


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 660,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 660,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    brush.tube("Binding", fn, r if callable(r) else lambda t: r, mat, n)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


red = material("Sienna", (0.219, 0.033, 0.019))
brass = material("Buckle", (0.345, 0.21, 0.113))
brass.metallic = 0.61
indigo = material("Indigo", (0.018, 0.024, 0.048))
hip = pt(0, 0, 0.978)
pivot = pt(0.002, 0.019, 1.705)
tin = material("Pewter", (0.29, 0.247, 0.216))
tin.metallic = 0.683

cream = material("Parchment", (0.472, 0.327, 0.185))
ink = material("India ink", (0.009, 0.013, 0.021))
gilt = material("Star gold", (0.644, 0.391, 0.131))
gilt.metallic = 0.586
gilt.roughness = 0.321
sable = material("Agate", (0.029, 0.048, 0.087))
silver = [
    material("Pewter" + str(i), (0.117 * k, 0.091 * k, 0.071 * k))
    for i, k in enumerate([0.5, 1, 1.47, 2])
]


midnight = material("Tar", (0.009, 0.013, 0.024))
pearl = material("Nacre", (0.593, 0.438, 0.346))
pearl.metallic = 0.31
pearl.roughness = 0.236
sea = material("Oilskin", (0.032, 0.046, 0.077))
hemp = material("Hemp", (0.31, 0.213, 0.141))


russet = material("Ochre", (0.164, 0.044, 0.021))
hide = material("Aged leather", (0.061, 0.033, 0.021))
patina = material("Aged brass", (0.241, 0.128, 0.047))
patina.metallic = 0.676
patina.roughness = 0.351
warmth = material("Cork", (0.362, 0.223, 0.121))
umber = material("Dark wool", (0.067, 0.047, 0.029))
arms = {
    "-1": (
        pt(-0.189, 0.004, 1.462),
        pt(-0.293, 0.223, 1.337),
        pt(-0.166, 0.089, 1.621),
        pt(-0.162, 0.046, 1.691),
    ),
    "1": (
        pt(0.191, 0.018, 1.463),
        pt(0.336, 0.086, 1.215),
        pt(0.148, 0.314, 1.167),
        pt(0.069, 0.338, 1.176),
    ),
}
handles = {"-1": X, "1": toward}

digits = ("Index", "Middle", "Ring", "Little")
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


place("Root", hip - Z * 0.162, hip)
place("Spine", hip, pt(0, 0, 1.57), "Root")
place("Head", pivot - pt(0, 0.022, 0.106), pivot + Z * 0.101, "Spine")
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)

    axis = handles[s]
    for j, d in enumerate(digits):
        p = h + axis * (0.031 - 0.021 * j)
        place(d + "." + s, p, p + X * sign * 0.043, "Hand." + s)
    place(
        "Thumb." + s,
        h + pt(0.009 * sign, 0, 0.016),
        h + pt(-0.026 * sign, 0.026, 0.029),
        "Hand." + s,
    )
    top = hip + X * 0.096 * sign
    foot = pt(sign * 0.149, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)


hand = arms["-1"][3]
corks = arms["1"][3]
bell = hand - X * 0.173
place("Implement", hand, bell, "Hand.-1")
tie = bell + pt(0.041, 0, -0.082)
place("Hearing cord", tie, tie - Z * 0.233, "Implement")
place("Loop", tie - Z * 0.233, tie - Z * 0.536, "Hearing cord")
place("Corks", corks, corks + Z * 0.082, "Hand.1")
place("Hood", pt(0, -0.112, 1.568), pt(0, -0.212, 1.307), "Spine")
place("Tails", pt(0.037, -0.104, 1.744), pt(0.076, -0.139, 1.513), "Head")
place("Cork pouch", pt(0.21, 0.038, 1.133), pt(0.284, 0.086, 0.784), "Root")
place("Tassel", pt(-0.124, 0.192, 1.421), pt(-0.133, 0.251, 0.837), "Spine")
for j in range(8):
    a = tau * j / 8
    p = pt(0.214 * sin(a), -0.191 * cos(a), 1.077)
    place(f"Rear drape.{j}", p, p - Z * 0.753, "Root")

bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before reposing the jaw around the upper spine.
view = Q(Z, 0.374) @ Q(Y, -0.148) @ Q(X, -0.137)
origin = pivot + pt(0.016, 0.08, 0.019)


# Otto Lint has deep-set eyes under heavy brows.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    white = bpy.data.materials["Warm sclera"]
    iris.diffuse_color = (0.046, 0.021, 0.011, 1)
    lash.diffuse_color = (0.007, 0.004, 0.003, 1)
    light.diffuse_color = (0.716, 0.621, 0.462, 1)
    for mat in (iris, lash, white):
        mat.roughness = 0.881
    white.diffuse_color = (0.388, 0.291, 0.222, 1)
    for s, (i, j) in [(-1, (33, 133)), (1, (362, 263))]:
        a, b = [measured.vertices[k].co.copy() + view @ toward * 0.0026 for k in (i, j)]
        dx = (b - a).normalized()
        n = dx.cross(view @ Z).normalized()
        dz = n.cross(dx)
        w = (b - a).length

        def cornea(u, v):
            arc = sin(pi * u)
            return (
                a.lerp(b, u)
                + n * (0.00031 + 0.004 * arc * (1 - 0.279 * v * v))
                + dz * arc * (0.00023 + 0.001 * s * (u - 0.5) + v * opening)
            )

        brush.grid("Cornea", lambda t, v: cornea(t, 2 * v - 1), 36, 12, white)
        for r, d, mat in [
            (0.00637, 0.00022, lash),
            (0.00547, 0.00035, iris),
            (0.00384, 0.00061, lash),
            (0.00054, 0.00086, light),
        ]:

            def disk(u, v):
                x = (
                    gaze
                    - 0.019 * s
                    + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                )
                z = r * v * sin(tau * u) + (0.00197 if mat == light else 0.00043)
                return cornea(x, min(1, max(-1, z / (opening * sin(pi * x))))) + n * d

            brush.grid("Amber iris", disk, 34, 11, mat)
        for h in (-1, 1):
            tube(
                lambda t: cornea(t, h) + dz * h * 0.00085,
                lambda t: 0.00041 + 0.00114 * sin(pi * t),
                skin,
                31,
            )
        tube(
            lambda t: cornea(t, 1) + n * 0.0011,
            lambda t: 0.00029 + 0.00068 * sin(pi * t),
            lash,
            31,
        )
        tube(
            lambda t: cornea(t, 1) + dz * 0.003 + n * 0.0003,
            lambda t: 0.00017 + 0.00024 * sin(pi * t),
            shadow,
            27,
        )


def orient(measured, **options):
    sides = {}
    for f in measured.polygons:
        a, b, c = f.vertices
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            sides.setdefault(tuple(sorted((i, j))), set()).add(k)
    pairs = {
        i: i
        for i in (0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 152)
    }
    for (i, j), edge in sides.items():
        if (
            i in pairs
            and j in pairs
            and len(edge) == 2
            and not edge.intersection(pairs)
        ):
            a, b = edge
            pairs[a], pairs[b] = b, a
    for _ in range(42):
        count = len(pairs)
        for (i, j), ends in sides.items():
            if i not in pairs or j not in pairs:
                continue
            across = sides.get(tuple(sorted((pairs[i], pairs[j]))), set())
            left = ends - pairs.keys()
            partner = across - pairs.keys()
            if len(left) == len(partner) == 1:
                a, b = left.pop(), partner.pop()
                pairs[a], pairs[b] = b, a
        if len(pairs) == count:
            break
    assert len(pairs) == 468 and all(pairs[b] == a for a, b in pairs.items())

    points = [v.co.copy() for v in measured.vertices]
    x = (points[263] - points[33]).normalized()
    z = points[10] - points[152]
    z = (z - x * x.dot(z)).normalized()
    front = x.cross(z)
    middle = (points[33] + points[263]) / 2

    def raw(i):
        d = points[i] - middle
        return pt(d.dot(x), d.dot(front), d.dot(z))

    for i, v in enumerate(measured.vertices):
        a = raw(i)
        b = raw(pairs[i])
        b.x *= -1
        q = a.lerp(b, 0.451)
        # Preserve the nose bridge but compress the false chin depth.
        q.z *= 1.017
        q.y *= 0.936
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "otto_lint",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    1.489,
    False,
    0.61,
    0.00433,
)
pairs = matches
measured = bpy.data.objects["Measured portrait"].data
face = [v.co.copy() for v in measured.vertices]
tex = measured.uv_layers.active.data
source = {loop.vertex_index: tex[loop.index].uv.copy() for loop in measured.loops}
for loop in measured.loops:
    i = loop.vertex_index
    j = pairs.get(i, i)
    if face[i].x > face[j].x:
        tex[loop.index].uv = source[j]
boundary = [
    127,
    234,
    93,
    132,
    58,
    172,
    136,
    150,
    149,
    176,
    148,
    152,
    377,
    400,
    378,
    379,
    365,
    397,
    288,
    361,
    323,
    454,
    356,
]

# Refit the jaw and temples to the new landmark rows.
for v in bpy.data.objects["Mandible return"].data.vertices:
    col = v.index % 23
    t = col / 22
    edge = face[boundary[col]]
    end = pt(
        0.042 * sin(pi * (t - 0.5)),
        -0.021 + 0.041 * cos(pi * (t - 0.5)),
        1.628 + 0.048 * abs(2 * t - 1),
    )
    u = (v.index // 23) / 9
    v.co = edge.lerp(end, u) + pt(
        0.019 * (2 * t - 1), -0.008, -0.017 + 0.011 * abs(2 * t - 1)
    ) * sin(pi * u)
jawmesh = bpy.data.objects["Mandible return"]
jawmesh.data.materials[0] = front
skin_uv = {
    loop.vertex_index: tex[loop.index].uv.copy() * 660 for loop in measured.loops
}


def jaw_paint(col, row):
    q = 1 - abs(col / 11 - 1)
    target = V((367 + 9 * q, 660 - 57 - 6 * q))
    return skin_uv[boundary[col]].lerp(target, (row / 9) ** 0.73)


uv(jawmesh, lambda i: jaw_paint(i % 23, i // 23) / 660)
# Extend the last measured brow row behind the hair part.
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    p = face[rim[round(u * (len(rim) - 1))]]
    return p.lerp(
        pt(
            0.058 * sin(pi * (u - 0.5)) + 0.005,
            0.061 * cos(pi * (u - 0.5)),
            1.821 - 0.049 * abs(u - 0.5),
        ),
        v,
    )


def brow_paint(u, v):
    return skin_uv[rim[round(u * 14)]].lerp(V((366 + 8 * u, 660 - 24)), v)


def painted(co):
    return co.x, 660 - co.y


bridge = patch(
    "Brow to hairline", temple, 14, 8, front, lambda u, v: painted(brow_paint(u, v))
)
surfaces = [jawmesh, bridge]
skull = pt(0, 0.002, 1.718)
shade.diffuse_color = (0.196, 0.091, 0.065, 1)
oval(skull - pt(0, 0.015, 0.004), X * 0.073, Y * 0.074, Z * 0.097, shade, 33)
for s in (-1, 1):
    # Join the exposed edge of the measured cheeks and jaw to the skull.
    # On the near side the plane between hair and earlobe is fully visible.
    jaw = bpy.data.objects["Mandible return"].data.vertices
    i = 0 if s < 0 else 22
    outline = [jaw[j * 23 + i].co.copy() for j in reversed(range(10))]
    outline.extend(temple(0 if s < 0 else 1, j / 8) for j in range(1, 9))

    def sidewall(u, v):
        p = outline[round(17 * u)]
        end = skull + pt(s * 0.068, -0.026, 0.134 * u - 0.061)
        return p.lerp(end, v) + pt(0.012 * s * sin(v * pi), -0.011 * sin(pi * v), 0)

    def side_paint(u, v):
        j = round(u * 17)
        src = (
            jaw_paint(i, 9 - j)
            if j <= 9
            else brow_paint(0 if s < 0 else 1, (j - 9) / 8)
        )
        return painted(src.lerp(V((366 + 5 * v, 660 - 48 - 3 * v + 4 * u)), v**0.67))

    surfaces.append(
        patch(
            "Temple return",
            sidewall,
            17,
            9,
            front,
            side_paint,
        )
    )
    # The painted far ear is occluded. Continue the sideburn through
    # the temple recess to soften the turn into the inferred profile.
    ear = skull + pt(0.081 * s, 0.009 - 0.032 * s, -0.011)
    for j in range(15):
        p = ear + pt(0.001 * s, 0.058 - 0.061 * j / 14, 0.064)
        q = ear + pt(
            -0.005 * s, 0.044 - 0.028 * j / 14, -0.013 - 0.012 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.003 * sin(t * pi) + 0.006 * cos(12 * t + j) - 0.013 * t),
                0.009 * sin(t * 8 + j * 0.42) + 0.008 * cos(j * 8 + t),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0019 - 0.0014 * t,
            rng.choice(wisps + reed[:2]),
            14,
        )

    oval(ear - X * s * 0.011, X * 0.023, Y * 0.019, Z * 0.028, skin, 18)
    # Rim and concha are visible edge-on over the cheek in profile.
    ring(ear + X * s * 0.012, Y * 0.015, Z * 0.024, 0.0031, skin)
    oval(ear + X * s * 0.013, 0.002 * X, 0.011 * Y, 0.019 * Z, shadow)
    ring(ear + X * s * 0.015, Y * 0.008, Z * 0.014, 0.0022, skin)
    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)


for indices in [(107, 66, 105, 63, 70), (336, 296, 334, 293, 300)]:
    for j in range(8):

        def brow(t):
            return V(at(t, [face[i] for i in indices])) + pt(
                0.0015 * j * t,
                0.004 + 0.001 * sin(6 * t + j),
                0.00062 * j - 0.002 + 0.003 * sin(4 * t + j * 0.17),
            )

        tube(brow, lambda t: 0.00135 * sin(pi * t) ** 2 + 0.00036, wisps[j % 3], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00135, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00111, shadow),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.0009,
        lambda t: 0.00026 + r * sin(pi * t),
        m,
        26,
    )
for i in (98, 327):
    oval(face[i] + pt(0, 0.001, 0.001), 0.004 * X, 0.002 * Y, 0.0018 * Z, shadow)

# The two planes of the upper lip and the small crease in the chin.
for line, hue, r in [
    ([61, 40, 37, 0, 267, 270, 291], red, 0.0012),
    ([91, 181, 17, 405, 321], rose, 0.0011),
    ([90, 180, 83, 18, 313, 404, 320], shadow, 0.0008),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.001,
        lambda t: r * sin(t * pi) ** 2 + 0.00019,
        hue,
    )


# Weld only the five contiguous face surfaces before adding the hair.
# Shared edge normals remove the hard diagonal from cheek to ear.
portrait_object = bpy.data.objects["Measured portrait"]
bpy.ops.object.select_all(action="DESELECT")
for section in [portrait_object] + surfaces:
    section.select_set(True)
bpy.context.view_layer.objects.active = portrait_object
bpy.ops.object.join()
bm = bmesh.new()
bm.from_mesh(portrait_object.data)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000005)
bm.verts.ensure_lookup_table()
edgepoints = [face[k] for k in boundary + rim]
edge = [v for v in bm.verts if any((v.co - p).length < 0.00001 for p in edgepoints)]
bmesh.ops.smooth_vert(
    bm, verts=edge, factor=0.224, use_axis_x=True, use_axis_y=True, use_axis_z=True
)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.normal_update()
if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
bm.to_mesh(portrait_object.data)
bm.free()
bpy.context.view_layer.objects.active = rig


# Colour in face coordinates, so a painted tendril or the edge of a
# distant flag can never wrap around the temple. Reference points for
# the soft strokes are the actual measured landmarks of this portrait.
def complexion(mesh):
    import numpy as np

    n = 384
    size = 0.31
    inv = view.inverted()
    x, z = np.meshgrid(*[np.linspace(-size / 2, size / 2, n)] * 2)

    def point(i):
        p = inv @ (face[i] - origin)
        return np.array([p.x, p.z])

    def soft(p, w, h):
        return np.exp(-(((x - p[0]) / w) ** 2 + ((z - p[1]) / h) ** 2))[:, :, None]

    def dab(p, w, h, rgb, strength):
        factor = soft(p, w, h) * strength
        color[:] = color * (1 - factor) + np.array(rgb) * factor

    color = np.zeros((n, n, 3)) + [0.186, 0.087, 0.062]
    dab([0, -0.009], 0.079, 0.106, [0.213, 0.104, 0.076], 0.94)
    dab([0.006, 0.041], 0.039, 0.033, [0.261, 0.127, 0.081], 0.73)
    for a, b, c, d, cheek, brow, corner in [
        (33, 133, 98, 61, 117, 105, 234),
        (362, 263, 327, 291, 346, 334, 454),
    ]:
        eye = (point(a) + point(b)) * 0.5
        dab(eye, 0.028, 0.014, [0.083, 0.041, 0.034], 0.81)
        dab(eye + [0.001, 0.007], 0.021, 0.007, [0.05, 0.024, 0.017], 0.69)
        dab(point(brow), 0.021, 0.008, [0.124, 0.057, 0.036], 0.77)
        dab(eye - [0, 0.007], 0.016, 0.0027, [0.313, 0.166, 0.12], 0.54)
        dab(eye - [0, 0.012], 0.016, 0.0028, [0.137, 0.058, 0.043], 0.67)
        dab(point(cheek) - [0, 0.011], 0.028, 0.016, [0.317, 0.088, 0.062], 0.41)
        dab(point(cheek) + [0.001, 0.002], 0.016, 0.006, [0.346, 0.19, 0.097], 0.48)
        dab(point(c), 0.007, 0.0041, [0.089, 0.039, 0.025], 0.64)
        dab(point(c) + [0, 0.011], 0.006, 0.014, [0.176, 0.073, 0.041], 0.47)
        dab(point(d), 0.009, 0.006, [0.089, 0.039, 0.022], 0.71)
    dab(point(5), 0.005, 0.014, [0.436, 0.216, 0.147], 0.58)
    dab(point(1), 0.009, 0.006, [0.407, 0.176, 0.116], 0.61)
    dab(point(2), 0.015, 0.005, [0.098, 0.043, 0.037], 0.69)
    dab(point(0), 0.021, 0.0047, [0.163, 0.044, 0.037], 0.97)
    dab(point(17), 0.017, 0.0048, [0.246, 0.071, 0.041], 0.88)
    dab(point(18), 0.014, 0.004, [0.099, 0.037, 0.028], 0.76)
    dab(point(152) + [0, 0.011], 0.019, 0.009, [0.361, 0.203, 0.137], 0.59)
    # Sparse freckles across the nose and upper cheeks.
    noise = np.random.default_rng(1672)
    for j in range(71):
        p = noise.normal(0, 0.028), noise.normal(-0.02, 0.006)
        dab(p, 0.00079, 0.00064, [0.071, 0.027, 0.017], noise.uniform(0.12, 0.44))
    for sign in (-1, 1):
        ridge = 0.013 + sign * x * 0.142
        weight = np.exp(
            -(((z - ridge) / 0.00331) ** 2) - ((x - sign * 0.024) / 0.023) ** 2
        )[:, :, None]
        color *= 1 - 0.31 * weight
    for i in (1, 3, 5):
        dab(point(5) + [0, 0.005 * i], 0.007, 0.0012, [0.121, 0.054, 0.036], 0.46)
    grain = noise.normal(0, 0.005, (n, n, 1))
    rgba = np.ones((n, n, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(color + grain, 0, 1) ** (1 / 2.2)
    img = bpy.data.images.new("Underpass light", width=n, height=n, alpha=False)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    mat = material("Sallow", (0.211, 0.109, 0.062))
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    tree.links.new(tex.outputs[0], bsdf.inputs["Base Color"])
    mesh.materials.clear()
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.material_index = 0
    for loop in mesh.loops:
        p = inv @ (mesh.vertices[loop.vertex_index].co - origin)
        mesh.uv_layers.active.data[loop.index].uv = (0.5 + p.x / size, 0.5 + p.z / size)


complexion(portrait_object.data)
brush.bone = "Head"


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


# Matted charcoal curls under a rust headband, short greying beard.
cap = pt(-0.013, -0.027, 1.734)
oval(cap, X * 0.096, Y * 0.102, Z * 0.102, wisps[2], 26)
for j in range(74):
    a = tau * j / 74
    phase = tau * rng.random()

    def curl(t):
        b = t * (1.709 + 0.752 * cos(a) + 0.137 * sin(4 * a))
        r = 0.107 + 0.009 * sin(21 * t + phase)
        return (
            cap
            + pt(r * sin(a) * sin(b), -r * cos(a) * sin(b), r * cos(b))
            + pt(
                0.012 * sin(16 * t + j),
                0.014 * cos(14 * t + phase),
                0.009 * cos(19 * t + j),
            )
        )

    tube(curl, lambda t: 0.0111 - 0.0097 * t * t, rng.choice(wisps + reed[:3]), 31)
    tube(
        lambda t: curl(t) + Z * 0.009,
        lambda t: 0.0023 - 0.00197 * t,
        rng.choice(wisps + silver[:3]),
        32,
    )
for j in range(37):
    a = tau * j / 37

    def loose(t):
        b = t * (1.831 + 0.69 * cos(a))
        r = 0.112 + 0.019 * sin(19 * t + j)
        return (
            cap
            + pt(r * sin(a) * sin(b) - 0.017 * t * t, -r * cos(a) * sin(b), r * cos(b))
            + pt(
                0.011 * cos(24 * t + j),
                0.013 * cos(14 * t + j),
                0.014 * sin(17 * t + j),
            )
        )

    tube(loose, lambda t: 0.0024 - 0.00196 * t, rng.choice(wisps + silver), 29)
for lip in ([61, 40, 37, 0], [291, 270, 267, 0]):
    for j in range(16):

        def whisker(t):
            return wave([face[k] for k in lip], t) + view @ pt(
                0.001 * sin(j),
                0.004 + 0.006 * sin(pi * t),
                0.001 + 0.008 * (j / 16) + 0.003 * sin(t * 7 + j),
            )

        tube(
            whisker,
            lambda t: 0.00047 + 0.0018 * sin(pi * t),
            rng.choice(wisps + silver[:2]),
            19,
        )
for j in range(141):
    u = j / 140
    a = wave([face[i] for i in (234, 205, 61, 84, 17, 314, 291, 425, 454)], u)
    b = wave([face[i] for i in (132, 172, 176, 148, 152, 377, 400, 397, 361)], u)
    d = 0.0011 + rng.uniform(0, 0.0032)
    phase = rng.uniform(-pi, pi)
    length = rng.uniform(0.001, 0.011)
    curl = rng.uniform(0.0007, 0.0034)

    def beard(t):
        return a.lerp(b, t) + view @ pt(
            0.001 * (u - 0.5) + 0.003 * sin(14 * t + phase),
            d + 0.008 * sin(pi * t) + curl * sin(16 * t + phase),
            -length * t - 0.003 * t * t + 0.002 * cos(16 * t + phase),
        )

    tube(
        beard,
        lambda t: 0.0037 + 0.0024 * sin(t * pi) - 0.0034 * t,
        rng.choice(wisps + silver[:2]),
        18,
    )
    tube(
        lambda t: beard(t)
        + view
        @ pt(0.001 * sin(17 * t + j), 0.004 + 0.001 * cos(14 * t + j), -0.003 * t),
        lambda t: 0.00136 - 0.00111 * t,
        rng.choice(silver + reed),
        16,
    )
for s in (-1, 1):
    p = face[33 if s < 0 else 263]
    for j in range(4):
        tube(
            lambda t: p
            + view
            @ pt(s * (0.003 + 0.017 * t), 0.002 - 0.014 * t, (-0.014 + 0.007 * j) * t),
            lambda t: 0.00073 - 0.00063 * t,
            shadow,
            11,
        )
for pts in (
    [117, 118, 119, 120],
    [346, 347, 348, 349],
    [98, 165, 92, 186, 61],
    [327, 391, 322, 410, 291],
):
    tube(
        lambda t: wave([face[k] for k in pts], t) + view @ toward * 0.001,
        lambda t: 0.00012 + 0.00028 * sin(pi * t),
        shadow,
        13,
    )


def band(u, v):
    a = tau * u
    r = (
        0.115
        - 0.041 * v**2
        + 0.004 * cos(14 * a + 7 * v)
        + 0.004 * sin(11 * u + 11 * v)
    )
    return origin + view @ pt(
        r * cos(a),
        0.974 * r * sin(a) - 0.087,
        0.038 + 0.046 * v + 0.012 * sin(a + 0.146) - 0.006 * cos(2 * a),
    )


def tuck(u, v):
    return band(u, 0.981).lerp(
        cap + pt(0.021 * cos(u * tau), 0.019 * sin(u * tau), 0.044), v
    )


patch(
    "Rolled lining",
    tuck,
    61,
    9,
    front,
    lambda u, v: (272 + 8 * sin(u * tau), 61 + 4 * v),
)
patch("Rust band", band, 83, 19, front, lambda u, v: (257 + 43 * u, 69 - 12 * v))
for v in (0.012, 0.271, 0.879, 0.977):
    tube(lambda t: band(t, v), 0.0033, russet, 81)
for j in range(19):
    bead(band(0.053 * j, 0.421), 0.003, reed[4])
for s in (-1, 1):
    path = [
        face[k]
        for k in (
            [127, 234, 93, 132, 58, 172] if s < 0 else [356, 454, 323, 361, 288, 397]
        )
    ]
    for j in range(22):
        u = j / 21

        def beard_edge(t):
            return wave(path, 0.146 + 0.671 * t + 0.123 * u) + view @ pt(
                s * (0.004 + 0.005 * sin(t * pi) + 0.003 * cos(12 * t + j)),
                0.002 + 0.026 * u + 0.004 * sin(17 * t + j),
                -0.011 * t + 0.003 * cos(t * 13 + j),
            )

        tube(
            beard_edge,
            lambda t: 0.0027 + 0.0016 * sin(t * pi) - 0.00249 * t,
            rng.choice(wisps + silver[:2]),
            22,
        )
brush.bone = "Tails"
p = band(0.733, 0.443)
ring(p, 0.023 * X, 0.022 * Z, 0.015, russet)
for i in (-1, 1):

    def tail(u, v):
        return p + pt(
            0.049 * (u - 0.5) + i * 0.057 * v + 0.013 * sin(v * 7),
            -0.084 * v - 0.009 * cos(u * 7 + 4 * v),
            -(0.177 + 0.03 * i + 0.016 * cos(u * 7)) * v,
        )

    patch("Tie", tail, 17, 22, rear, lambda u, v: (406 + 9 * u, 109 + 19 * v))
    for k in range(14):
        tube(
            lambda t: tail(k / 14, 1) + pt(0.004 * sin(7 * t), -0.004 * t, -0.026 * t),
            0.0011,
            russet,
            9,
        )
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.003, 0.012, 1.683),
        lambda t, v: 0.059
        - 0.023 * t**4
        + 0.003 * sin(4 * tau * v + 3 * t)
        - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (289 + 5 * sin(tau * v), 168 - 10 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.178, 0.149, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.004 * cos(14 * a + 12 * v) + 0.003 * sin(9 * a - 17 * v)
    return pt((0.928 * w + r) * cos(a), (0.907 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (428 + 19 * cos(tau * u), 247 - 61 * v),
)


def tufts(fn, n, r, colors):
    for k in range(n):
        p = fn((k + rng.random()) / n)
        length = rng.uniform(0.013, 0.051)
        curl = rng.uniform(0.002, 0.009)
        tube(
            lambda t: p
            + pt(curl * sin(11 * t + k), curl * cos(9 * t + k), -t * length),
            lambda t: r * (1 - t) + 0.00033,
            rng.choice(colors),
            7,
        )


def repair(fn, n, side, mat):
    tube(fn, 0.0037, reed[1], 26)
    for j in range(n):
        p = fn((j + 0.43) / n)
        skew = side * 0.017 + 0.005 * pt(sin(j), 0, cos(j))
        tube(
            lambda t: p + skew * (2 * t - 1) + 0.004 * sin(pi * t) * pt(0.5, 1, 0.246),
            0.00194,
            mat,
            6,
        )


for j in range(4):

    def braid(u, v):
        a = u * tau
        r = 0.091 + 0.019 * j + 0.031 * v + 0.004 * sin(13 * a - 6 * v)
        return pt(
            r * sin(a),
            r * cos(a),
            1.533 - 0.091 * cos(a) - 0.024 * j - 0.046 * v + 0.008 * cos(5 * a + j),
        )

    patch(
        "Sacking",
        braid,
        82,
        11,
        rear,
        lambda u, v: (347 + 11 * sin(u * tau), 173 + 15 * v),
    )
    tube(lambda t: braid(t, 0.989), 0.0052, umber, 78)
    for k in range(16):
        bead(braid(k / 16, 0.516), 0.0051, reed[3])
for s in (-1, 1):

    def strap(u, v):
        a = (0.25 if s > 0 else 0.75) + s * (0.131 + 0.038 * (u - 0.5) - 0.241 * v)
        return bodice(a, 0.927 - 0.913 * v) + pt(
            0.023 * (1 - v), s * (0.021 + 0.009 * v), 0.021 * (1 - v)
        )

    patch("Cork strap", strap, 12, 32, rear, lambda u, v: (322 + 11 * u, 206 + 17 * v))
    for u in (0.01, 0.973):
        tube(lambda t: strap(u, t), 0.0041, hide, 31)
    p = strap(0.511, 0.417)
    ring(p, X * 0.033, Z * 0.026, 0.0038, iron)
    for j in range(7):
        bead(strap(0.46, 0.083 + 0.136 * j), 0.0041, brass)
brush.bone = "Tassel"
for s in (-1, 1):

    def tassel(u, v):
        return pt(
            -0.118 + 0.036 * (u - 0.5) + s * 0.028 * v - 0.031 * sin(v * 6),
            0.181 + 0.106 * v + 0.011 * sin(u * 8 + v * 7),
            1.462 - v * (0.533 + 0.064 * s + 0.016 * cos(9 * u)),
        )

    patch(
        "Stained ends", tassel, 13, 43, front, lambda u, v: (274 + 7 * u, 261 + 64 * v)
    )
    tufts(lambda t: tassel(t, 1), 16, 0.0014, [russet, umber, reed[1]])
brush.bone = "Hood"


def cape(u, v):
    a = (u - 0.5) * 3.826
    r = 0.136 + 0.118 * v + 0.011 * sin(16 * a + v * 7)
    return pt(
        1.169 * r * sin(a),
        -0.871 * r * cos(a),
        1.578 - v * (0.211 + 0.076 * cos(a * 2) + 0.029 * cos(a * 13)),
    )


patch("Crumbled cape", cape, 89, 31, rear, lambda u, v: (277 + 128 * u, 163 + 88 * v))
for u in (0.009, 0.984):
    tube(lambda t: cape(u, t), 0.0049, umber, 27)
for v in (0.164, 0.236, 0.31):
    tube(lambda t: cape(t, v), 0.007, reed[2], 71)
tufts(lambda t: cape(t, 1), 74, 0.0016, [reed[2], hemp, umber])
repair(lambda t: cape(0.366 + 0.164 * t, 0.531 + 0.171 * t), 11, Z, reed[3])
brush.bone = "Root"
oval(hip, 0.218 * X, 0.181 * Y, 0.157 * Z, umber, 24)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(2):

        def coat(u, v):
            a = tau * (j + 1.268 * (u - 0.5) - 0.137 * v + 0.066 * k) / 8
            r = (
                0.194
                + 0.026 * k
                + 0.117 * v
                + 0.019 * sin(13 * a - 6 * v)
                + 0.009 * sin(21 * a + 3 * v)
            )
            height = (
                0.721
                + 0.136 * cos(a)
                - 0.091 * k
                - 0.078 * sin(a) ** 2
                + 0.013 * sin(29 * a)
            )
            # The worn panels part above the forward knee.
            height -= 0.328 * max(0, -cos(a - 0.391)) ** 7
            a += 0.142 * v * (1 if j == 4 else -1 if j == 3 else 0)
            return pt(r * sin(a), -0.974 * r * cos(a), 1.11 - height * v)

        patch(
            "Slashed coat",
            coat,
            31,
            33,
            rear,
            lambda u, v: (248 + 37 * u + 7 * j, 245 + 169 * v),
        )
        tufts(lambda t: coat(t, 1), 24, 0.0017, [reed[2], umber, hemp])
        tube(lambda t: coat(t, 0.979), 0.0039, umber, 27)
    if j in (1, 6, 7):

        def darn(u, v):
            return coat(0.261 + 0.497 * u, 0.624 + 0.218 * v + 0.043 * u) + pt(
                0.007 * sin(tau * j / 8), -0.009 * cos(tau * j / 8), 0
            )

        patch(
            "Brick dust repair",
            darn,
            19,
            17,
            rear,
            lambda u, v: (301 + 33 * u, 387 + 49 * v),
        )
        for u in (0.011, 0.987):
            repair(lambda t: darn(u, t), 8, X, hemp)
        for v in (0.011, 0.987):
            repair(lambda t: darn(t, v), 11, Z, hemp)
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(0.233 * cos(a), 0.205 * sin(a), 1.067 + 0.063 * v + 0.012 * sin(a * 4))


patch(
    "Old belt", belt, 57, 11, rear, lambda u, v: (303 + 27 * sin(tau * u), 281 + 16 * v)
)
for v in (0.043, 0.948):
    tube(lambda t: belt(t, v), 0.0039, hide, 57)
ring(belt(0.209, 0.51), X * 0.031, Z * 0.024, 0.005, iron)
brush.bone = "Cork pouch"
p = pt(0.289, 0.066, 0.928)


def pouch(u, v):
    a = tau * u
    r = 0.083 + 0.006 * sin(7 * a + 6 * v)
    return p + pt(
        r * cos(a), r * 1.471 * sin(a), 0.094 - 0.212 * v + 0.012 * sin(3 * a)
    )


patch(
    "Weathered pouch",
    pouch,
    48,
    19,
    front,
    lambda u, v: (551 + 32 * cos(tau * u), 401 + 41 * v),
)
tube(lambda t: pouch(t, 0.029), 0.007, hide, 47)
oval(p - Z * 0.117, 0.086 * X, 0.126 * Y, 0.016 * Z, hide)
for i in (-1, 1):
    tube(lambda t: p + pt(-0.059 * t, 0.086 * i, 0.011 + 0.199 * t), 0.0093, hide)


def stopper(p, axis, height, r):
    x = axis.cross(X).normalized()
    y = x.cross(axis).normalized()

    def barrel(u, v):
        return (
            p
            + axis * height * u
            + r
            * (0.711 + 0.271 * u + 0.021 * sin(tau * v * 9))
            * (x * sin(v * tau) + y * cos(v * tau))
        )

    patch(
        "Cork",
        barrel,
        7,
        17,
        front,
        lambda u, v: (552 + 4 * sin(tau * v), 392 - 11 * u),
    )
    oval(p + axis * height, x * r, y * r, axis * 0.003, warmth)
    oval(p, x * r * 0.712, y * r * 0.712, axis * 0.003, straw)
    for u in (0.172, 0.812):
        tube(lambda t: barrel(u, t), 0.0014, straw, 18)


for i in range(7):
    q = p + pt(0.023 * cos(i * 3), 0.024 * (i - 3), 0.054)
    stopper(
        q,
        pt(0.141 * cos(i * 2), 0.033 * (i - 3), 1).normalized(),
        0.113 + 0.018 * sin(i),
        0.018,
    )
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.067 * X, 0.067 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.09 + 0.017 * v + 0.006 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
        return k.lerp(a, v) + pt(r * cos(q), r * sin(q), -0.046)

    patch(
        "Leather breeks",
        trousers,
        38,
        26,
        rear,
        lambda u, v: (385 + 11 * sin(tau * u), 519 - 58 * v),
    )

    # Close the gathered cloth under each kneecap. The cut is visible
    # when the listener kneels.
    def tucked(u, v):
        a = tau * u
        return trousers(u, 0).lerp(k - Z * 0.129, v) + pt(
            0.012 * cos(a), 0.012 * sin(a), -0.024
        ) * sin(pi * v)

    patch(
        "Roll",
        tucked,
        38,
        12,
        rear,
        lambda u, v: (283 + 14 * sin(tau * u), 514 - 28 * v),
    )
    for i in (0.057, 0.224):
        tube(lambda u: tucked(u, i), 0.0041, reed[2], 35)
    patch(
        "Seat",
        lambda u, v: trousers(u, 1).lerp(a + Z * 0.055, v),
        38,
        9,
        rear,
        lambda u, v: (277 + 21 * sin(tau * u), 433 - 33 * v),
    )
    brush.bone = "Shin." + s
    patch(
        "Gaiters",
        arc(h, k, lambda u, v: 0.051 + 0.009 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (414 + 7 * cos(v * tau), 495 - 38 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.054 + 0.012 * t
            return h.lerp(k, 0.047 + 0.78 * t) + pt(r * cos(b), r * sin(b), 0)

        tube(lace, 0.0043, reed[2], 60)
    brush.bone = "Foot." + s
    sole = h - Z * h.z

    def shoe(t, v):
        a = t * tau
        z, width, length, shift = at(
            v,
            [
                (0, 0.066, 0.126, 0.052),
                (0.025, 0.074, 0.146, 0.055),
                (0.065, 0.072, 0.142, 0.051),
                (0.089, 0.071, 0.107, 0.028),
                (0.119, 0.066, 0.071, 0),
                (0.175, 0.072, 0.071, 0),
            ],
        )
        return sole + pt(width * cos(a), shift + length * sin(a), z)

    patch(
        "Leather boot",
        shoe,
        46,
        25,
        front,
        lambda u, v: (431 + 11 * sin(tau * u), 613 - 37 * v),
    )
    oval(sole + pt(0, 0.052, 0.012), right * 0.066, toward * 0.132, Z * 0.012, ash, 18)
    for v in (0.15, 0.21, 0.72, 0.91):
        tube(lambda t: shoe(t, v), 0.006, oak if v > 0.31 else ash, 40)
    for j in range(3):
        p = h + pt(0, 0.063 - 0.015 * j, -0.034 + j * 0.021)
        tube(
            lambda t: p
            + pt(0.053 * (2 * t - 1), 0.037 * sin(pi * t), 0.01 * sin(pi * t)),
            0.006,
            reed[2],
            14,
        )

for s, (a, e, w, h) in arms.items():
    side = int(s)
    brush.bone = "Arm." + s
    sleeve = arc(
        a + Z * 0.023,
        e - Z * 0.011,
        lambda u, v: 0.074
        + 0.017 * sin(pi * u)
        + 0.009 * sin(tau * v * 8 + 14 * u)
        + 0.006 * cos(22 * u + 4 * tau * v),
        Y,
    )
    patch(
        "Woven sleeve",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (395 + 14 * cos(tau * v), 158 + 56 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (403 + 8 * cos(tau * v), 162 + 24 * t),
    )
    oval(a, 0.079 * X, 0.079 * Y, 0.067 * Z, hemp)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Creased sleeve",
            gather,
            12,
            42,
            rear,
            lambda u, v: (409 + 8 * sin(tau * v), 181 + 18 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, reed[1], 44)
    brush.bone = "Forearm." + s
    oval(e, 0.066 * X, 0.065 * Y, 0.07 * Z, oak, 17)
    arm = arc(
        e,
        w,
        lambda u, v: 0.047
        - 0.019 * u
        + 0.007 * sin(pi * u)
        + 0.002 * cos(13 * u + tau * v * 4),
        Y,
    )
    brush.grid("Forearm", arm, 29, 31, skin)
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.72 * u, v),
        11,
        39,
        front,
        lambda u, v: (367 + 14 * cos(tau * v), 243 + 18 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.557 + j * 0.124 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.671, v), 19, 0.001, [cream, hemp, reed[2]])
    brush.bone = "Hand." + s
    oval(w, X * 0.033, Y * 0.033, Z * 0.032, skin, 17)
    end = h + (pt(0, 0.019, -0.026) if side < 0 else pt(0.016, 0.009, 0))
    tube(lambda t: w.lerp(end, t), lambda t: 0.029 + 0.005 * sin(pi * t), skin)
    if side < 0:
        oval(end, 0.046 * X, 0.031 * Y, 0.033 * Z, skin, 18)
        for i, d in enumerate(digits):
            brush.bone = d + "." + s
            x = 0.033 - 0.021 * i
            path = [
                pt(x, 0.021, -0.031),
                pt(x, 0.031, -0.013),
                pt(x, 0.028, 0.014),
                pt(x, 0.009, 0.032),
                pt(x - 0.002, -0.013, 0.029),
                pt(x - 0.003, -0.021, 0.013),
            ]

            def finger(t):
                return (
                    h
                    + wave(path, t)
                    + pt(0.003 * i * t, 0.0013 * i, 0.001 * sin(8 * t + i))
                )

            tube(
                finger,
                lambda t: 0.0109 - 0.0031 * t + 0.0008 * cos(8 * pi * t),
                skin,
                24,
            )
            bead(finger(1), 0.0084, skin)
            oval(finger(0.854) + Z * 0.006, X * 0.006, Y * 0.007, Z * 0.002, rose)
        brush.bone = "Thumb." + s
        path = [
            pt(0.029, 0.013, -0.046),
            pt(0.044, -0.004, -0.027),
            pt(0.057, -0.016, -0.014),
            pt(0.052, -0.019, 0.006),
        ]
        tube(lambda t: h + wave(path, t), lambda t: 0.0167 - 0.0064 * t, skin, 21)
        bead(h + path[-1], 0.0113, skin)
    else:
        oval(h, 0.059 * X, 0.046 * Y, 0.028 * Z, skin, 18)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s
            y = 0.03 - 0.021 * j
            path = [
                pt(-0.026, y, -0.004),
                pt(-0.061, y - 0.003, 0.001),
                pt(-0.082, y, 0.016),
                pt(-0.091, y + 0.001, 0.037),
                pt(-0.083, y + 0.005, 0.054 - 0.006 * j),
            ]

            def digit(t):
                return h + wave(path, t) + X * 0.004 * j * t

            tube(
                digit, lambda t: 0.011 - 0.003 * t + 0.0008 * cos(6 * pi * t), skin, 23
            )
            bead(digit(1), 0.0081, skin)
            oval(digit(0.878) - X * 0.008, X * 0.002, Y * 0.005, Z * 0.007, rose)
        brush.bone = "Thumb." + s
        path = [
            pt(0.039, 0.022, 0.007),
            pt(0.016, 0.04, 0.024),
            pt(-0.001, 0.046, 0.038),
            pt(-0.029, 0.04, 0.052),
        ]
        tube(lambda t: h + wave(path, t), lambda t: 0.0157 - 0.0053 * t, skin)
        bead(h + path[-1], 0.011, skin)
brush.bone = "Corks"
for s in (-1, 1):
    stopper(
        corks + pt(-0.058, 0.017 * s, 0.031),
        pt(0.96, 0.038 * s, 0.123).normalized(),
        0.093,
        0.015,
    )
stopper(
    corks + pt(-0.027, 0.005, 0.036), pt(0.203, -0.127, 1).normalized(), 0.073, 0.014
)
# Open listening bell. Rolled lips, turned ridges and an unbroken,
# shadowed throat that can be seen from the courtyard.
brush.bone = "Implement"


def shell(u, v, inner=0):
    a = u * tau
    t = v**3
    r = 0.021 + 0.013 * v + 0.072 * t - 0.005 * inner
    return hand + pt(0.074 - 0.247 * v, r * cos(a), r * sin(a))


for inner in (0, 1):
    brush.grid(
        "Hollow listening cup",
        lambda u, v: shell(u, v, inner),
        44,
        29,
        reed[1] if inner else patina,
    )
    for v in (0.006, 0.992):
        tube(lambda t: shell(t, v, inner), 0.0046, brass, 49)
for v in (0.021, 0.102, 0.443, 0.49, 0.664, 0.892, 0.962):
    tube(lambda t: shell(t, v), 0.0034, iron if v < 0.384 else brass, 43)
oval(hand + X * 0.061, X * 0.004, Y * 0.018, Z * 0.018, ash, 16)
ring(tie, 0.013 * X, 0.018 * Z, 0.004, iron)
# Weight both sides of a continuous cord at the swivel and again at
# the lower bend. Gravity keeps the slack hanging below the cup.
brush.bone = "Implement"


def thread(u, v):
    phase = tau * u
    a = tau * v
    h = 0.251 * (1 - cos(a))
    return tie + pt(
        (0.059 + 0.004 * cos(phase)) * sin(a) * (1 + 0.17 * cos(4 * a)),
        0.012 * sin(a * 2) + 0.004 * sin(phase),
        -h + 0.004 * cos(phase) * cos(a),
    )


obj = brush.grid("Listening loop", thread, 7, 91, reed[3])
groups = [obj.vertex_groups["Implement"]] + [
    obj.vertex_groups.new(name=n) for n in ("Hearing cord", "Loop")
]
for v in obj.data.vertices:
    h = tie.z - v.co.z
    f = smooth(h / 0.08) + smooth((h - 0.156) / 0.17)
    for j, g in enumerate(groups):
        g.add([v.index], max(0, 1 - abs(j - f)), "REPLACE")
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)
# The cloak folds up at each panel as the listener lowers a knee.
hem = {f"Rear drape.{j}": [] for j in range(8)}
for v in body.data.vertices:
    if v.co.z > 0.929 or not v.groups:
        continue
    group = body.vertex_groups[v.groups[0].group].name
    if group in hem:
        hem[group].append(v.co.copy() - rig.data.bones[group].head_local)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    heel = stride**2
    breath = float(name == "Idle") * sin(p * 2)
    # Lower the ear to a seam. Freeze on the first knock, wait for a
    # second, then follow the noise along the brickwork before rising.
    crouch = beat("Idle", 0.011, 0.271, 0.669, 0.917)
    stepback = beat("Idle", 0.016, 0.101, 0.133, 0.242) + beat(
        "Idle", 0.702, 0.757, 0.81, 0.917
    )
    first = beat("Idle", 0.187, 0.252, 0.293, 0.396)
    again = beat("Idle", 0.347, 0.434, 0.481, 0.598)
    follow = beat("Idle", 0.466, 0.629, 0.744, 0.886)
    lift = beat("Idle", 0.683, 0.846, 0.881, 0.973)
    # Peel the cup away, show its dark interior, turn the shoulder,
    # punch it into the lane then wind the cord back to his ear.
    tilt = beat("Attack", 0.014, 0.136, 0.187, 0.271)
    open_cup = beat("Attack", 0.083, 0.233, 0.312, 0.48)
    draw = beat("Attack", 0.147, 0.306, 0.349, 0.482)
    plant = beat("Attack", 0.274, 0.472, 0.681, 0.891)
    step = beat("Attack", 0.274, 0.327, 0.389, 0.472) + beat(
        "Attack", 0.681, 0.742, 0.809, 0.891
    )
    play = beat("Attack", 0.311, 0.476, 0.576, 0.734)
    reach = beat("Attack", 0.371, 34 / 66, 34 / 66, 0.666)
    arc = beat("Attack", 0.546, 0.648, 0.69, 0.847)
    reel = beat("Attack", 0.692, 0.807, 0.871, 0.981)
    hit = beat("Hit", 0, 0.169, 0.233, 0.491)
    clutch = beat("Hit", 0.089, 0.33, 0.481, 0.737)
    drop = beat("Hit", 0.349, 0.664, 0.751, 0.981)
    # Knock twice with the cup. Open the cork hand to show all three.
    one = beat("Victory", 0.036, 0.163, 0.221, 0.314)
    two = beat("Victory", 0.232, 0.337, 0.383, 0.517)
    knock = one + two
    offer = beat("Victory", 0.339, 0.713)
    nod = beat("Victory", 0.546, 0.741, 0.817, 0.978)
    # Rest the cup on the bricks and shield the ear.
    start = beat("Yield", 0.013, 0.263)
    sink = beat("Yield", 0.177, 0.699)
    bow = beat("Yield", 0.44, 0.914)
    kneel = crouch + sink
    stepback += beat("Yield", 0.187, 0.311, 0.449, 0.651)
    shift = pt(
        0.044 * stride
        - 0.077 * kneel
        - 0.039 * first
        - 0.071 * again
        + 0.137 * follow
        + 0.061 * lift
        - 0.093 * tilt
        + 0.121 * open_cup
        - 0.147 * draw
        - 0.078 * plant
        + 0.083 * reach
        + 0.123 * arc
        - 0.077 * reel
        - 0.137 * hit
        + 0.113 * clutch
        - 0.081 * drop
        - 0.074 * knock
        + 0.084 * offer
        + 0.034 * nod
        - 0.071 * start
        + 0.087 * bow,
        0.013 * heel
        + 0.036 * kneel
        + 0.031 * first
        - 0.026 * again
        + 0.053 * follow
        - 0.029 * lift
        + 0.036 * tilt
        - 0.053 * open_cup
        - 0.061 * draw
        + 0.121 * plant
        + 0.119 * play
        + 0.074 * reach
        - 0.026 * arc
        - 0.03 * reel
        - 0.08 * hit
        + 0.057 * clutch
        - 0.027 * drop
        + 0.074 * knock
        + 0.039 * offer
        + 0.051 * nod
        - 0.041 * start
        + 0.061 * bow,
        0.006 * breath
        - 0.037 * heel
        - 0.359 * kneel
        - 0.014 * first
        - 0.016 * again
        + 0.013 * follow
        - 0.023 * lift
        - 0.022 * tilt
        - 0.019 * open_cup
        - 0.067 * draw
        - 0.069 * plant
        - 0.024 * play
        - 0.016 * reach
        - 0.051 * arc
        - 0.029 * reel
        - 0.046 * hit
        - 0.041 * clutch
        - 0.061 * drop
        - 0.066 * knock
        - 0.036 * offer
        - 0.031 * nod
        - 0.021 * start
        - 0.024 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.151 * stride
        - 0.113 * kneel
        - 0.137 * first
        - 0.176 * again
        + 0.321 * follow
        + 0.141 * lift
        - 0.236 * tilt
        + 0.191 * open_cup
        - 0.457 * draw
        + 0.316 * play
        + 0.13 * reach
        + 0.377 * arc
        - 0.294 * reel
        - 0.413 * hit
        + 0.347 * clutch
        - 0.211 * drop
        + 0.261 * knock
        - 0.334 * offer
        - 0.174 * nod
        + 0.271 * start
        + 0.134 * bow
    )
    pitch = (
        0.031 * breath
        + 0.067 * heel
        + 0.163 * kneel
        + 0.081 * first
        + 0.097 * again
        - 0.056 * follow
        - 0.077 * lift
        + 0.147 * tilt
        + 0.167 * open_cup
        - 0.189 * draw
        + 0.254 * play
        + 0.131 * reach
        + 0.213 * arc
        - 0.166 * reel
        - 0.241 * hit
        + 0.224 * clutch
        + 0.181 * drop
        + 0.141 * knock
        - 0.062 * offer
        + 0.164 * nod
        + 0.111 * start
        + 0.349 * bow
    )
    lean = (
        0.053 * stride
        - 0.168 * kneel
        - 0.087 * first
        - 0.114 * again
        + 0.213 * follow
        + 0.114 * lift
        - 0.183 * tilt
        + 0.143 * open_cup
        - 0.241 * draw
        + 0.097 * play
        + 0.037 * reach
        + 0.16 * arc
        - 0.143 * reel
        - 0.26 * hit
        + 0.174 * clutch
        - 0.131 * drop
        - 0.131 * knock
        + 0.161 * offer
        - 0.137 * start
        + 0.131 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.553 * yaw
            - 0.271 * walk
            - 0.133 * crouch
            - 0.092 * first
            + 0.111 * again
            + 0.16 * follow
            - 0.367 * tilt
            - 0.526 * open_cup
            - 0.33 * draw
            - 0.352 * play
            - 0.149 * arc
            - 0.313 * reel
            + 0.277 * hit
            - 0.517 * clutch
            - 0.231 * drop
            - 0.673 * knock
            - 0.197 * offer
            - 0.351 * start
            - 0.452 * bow,
        )
        @ Q(
            X,
            -0.449 * pitch
            + 0.087 * walk
            + 0.086 * crouch
            - 0.123 * first
            + 0.131 * again
            - 0.117 * follow
            + 0.221 * tilt
            + 0.196 * open_cup
            + 0.243 * draw
            + 0.177 * play
            + 0.23 * arc
            + 0.13 * reel
            - 0.113 * hit
            + 0.361 * clutch
            + 0.171 * drop
            + 0.337 * knock
            + 0.071 * offer
            + 0.437 * nod
            + 0.292 * start
            + 0.436 * bow,
        )
        @ Q(
            Y,
            -0.471 * lean
            - 0.071 * first
            + 0.073 * again
            + 0.086 * follow
            - 0.117 * tilt
            + 0.166 * open_cup
            - 0.11 * draw
            + 0.147 * arc
            - 0.157 * hit
            + 0.131 * knock
            - 0.197 * offer
            + 0.211 * bow,
        )
    )
    key("Head", head)
    drift = (
        0.039 * breath
        + 0.174 * stride
        - 0.097 * kneel
        - 0.111 * first
        + 0.113 * again
        + 0.163 * follow
        - 0.151 * lift
        - 0.146 * tilt
        + 0.137 * open_cup
        - 0.224 * draw
        + 0.246 * play
        - 0.14 * reach
        + 0.163 * arc
        - 0.249 * reel
        - 0.23 * hit
        + 0.161 * clutch
        - 0.233 * drop
        + 0.17 * knock
        - 0.18 * offer
        + 0.154 * nod
        - 0.14 * start
        + 0.116 * bow
    )
    for j in range(8):
        a = tau * j / 8
        q = Q(
            X,
            0.11 * stride * sin(a)
            + 0.18 * drift
            - 0.117 * plant
            - 0.088 * arc
            + 0.18 * kneel * cos(a),
        ) @ Q(
            Y,
            -0.044 * stride
            - sin(a)
            * (
                0.073 * heel
                + 0.117 * draw
                + 0.139 * plant
                + 0.142 * clutch
                + 0.137 * kneel
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.013 - height))
    key(
        "Hood",
        Q(
            X,
            -0.213 * pitch
            + 0.161 * drift
            + 0.146 * heel
            + 0.132 * plant
            + 0.127 * kneel,
        )
        @ Q(Z, -0.137 * yaw),
    )
    key(
        "Tails",
        Q(X, 0.616 * drift + 0.134 * kneel + 0.249 * play + 0.184 * reel)
        @ Q(Y, -0.194 * yaw + 0.142 * lean),
    )
    key(
        "Cork pouch",
        Q(X, 0.483 * drift - 0.317 * heel - 0.163 * play - 0.194 * kneel)
        @ Q(Y, -0.179 + 0.133 * stride - 0.128 * draw + 0.116 * arc),
    )
    key(
        "Tassel",
        Q(X, 0.387 * drift - 0.217 * heel - 0.339 * plant - 0.34 * kneel)
        @ Q(Y, 0.131 * yaw - 0.141 * lean),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.417 * plant, 0.069 * step) if s == "-1" else V())
            + (
                pt(-0.041 * kneel, -0.606 * kneel, 0.137 * kneel + 0.09 * stepback)
                if s == "-1"
                else pt(0.043 * kneel, 0.337 * kneel, 0)
            )
            - shift
        )
        # Keep both links at their cut length through the crouch.
        axis = (dest - a).normalized()
        pole = toward + X * int(s) * (0.124 + 0.31 * sink)
        plane = (pole - axis * axis.dot(pole)).normalized()
        half = (dest - a).length * 0.5
        knee = (dest + a) * 0.5 + plane * sqrt(
            max(0.000069, (k - a).length_squared - half**2)
        )
        upper = (k - a).rotation_difference(knee - a)
        lower = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, upper)
        key(
            "Shin." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (knee - a) - (k - a),
        )
        toe = Q(X, 1.121 * kneel if s == "-1" else 0)
        key(
            "Foot." + s,
            lower.inverted() @ toe,
            lower.inverted() @ (dest - knee) - (h - k),
        )
    for s, (a, e, w, h) in arms.items():
        if s == "-1":
            # Keep the receiver seated on the ear through both knocks,
            # then take it away without crossing the face.
            anchor = rig.data.bones["Head"].head_local
            ear = anchor + head @ (h - anchor)
            away = (
                walk
                + beat("Attack", 0.067, 0.219, 0.821, 0.972)
                + beat("Hit", 0.017, 0.231, 0.671, 0.977)
                + beat("Victory", 0.019, 0.167)
                + start
            )
            amount = (
                0.987 * walk
                + 0.694 * open_cup
                + 0.657 * draw
                + 1.304 * play
                + 0.271 * reach
                + 1.371 * arc
                + 0.957 * reel
                + 0.722 * hit
                + 0.931 * clutch
                + 1.13 * drop
                + 0.847 * knock
                + 0.984 * offer
                + 0.731 * start
                + 0.431 * bow
            )
            world = (
                Q(Z, amount)
                @ Q(
                    X,
                    0.182 * stride
                    + 0.21 * open_cup
                    - 0.274 * draw
                    - 0.111 * play
                    + 0.317 * arc
                    - 0.176 * reel
                    + 0.441 * hit
                    - 0.227 * clutch
                    + 0.131 * knock
                    - 0.351 * offer
                    + 0.276 * bow,
                )
                @ Q(
                    Y,
                    -0.262 * walk
                    + 0.113 * stride
                    - 0.036 * open_cup
                    + 0.263 * draw
                    - 0.157 * play
                    + 0.118 * reach
                    - 0.217 * arc
                    + 0.201 * reel
                    + 0.217 * hit
                    - 0.178 * clutch
                    - 0.096 * drop
                    - 0.227 * knock
                    + 0.367 * offer
                    - 0.306 * start
                    - 0.174 * bow,
                )
            )
            orient = (spine @ head).slerp(world, away)
            wrist = spine.inverted() @ orient
            goal = pt(
                -0.413
                - 0.043 * stride
                - 0.091 * open_cup
                - 0.09 * draw
                + 0.249 * play
                + 0.184 * reach
                + 0.474 * arc
                - 0.071 * reel
                - 0.123 * hit
                + 0.247 * clutch
                - 0.026 * drop
                + 0.139 * knock
                + 0.097 * offer
                + 0.141 * start
                + 0.081 * bow,
                0.28
                + 0.169 * stride
                + 0.024 * open_cup
                - 0.164 * draw
                + 0.277 * play
                + 0.174 * reach
                + 0.208 * arc
                + 0.069 * reel
                + 0.063 * hit
                + 0.109 * clutch
                + 0.063 * drop
                + 0.183 * knock
                + 0.089 * offer
                + 0.091 * start
                + 0.104 * bow,
                1.143
                + 0.061 * stride
                + 0.392 * open_cup
                + 0.074 * draw
                + 0.147 * play
                - 0.031 * reach
                + 0.26 * arc
                + 0.063 * reel
                + 0.56 * hit
                + 0.183 * clutch
                + 0.134 * drop
                + 0.09 * knock
                + 0.397 * offer
                + 0.146 * start
                - 0.154 * bow,
            )
            center = ear.lerp(hip + spine.inverted() @ (goal - hip), away)
            target = center - wrist @ (h - w)
            guide = pt(-0.543, 0.72, -0.607)
            sway = Q(X, 0.69 * drift + 0.139 * stride - 0.196 * reach) @ Q(
                Y, 0.483 * drift + 0.196 * arc + 0.157 * knock
            )
            key("Hearing cord", orient.inverted() @ sway)
            key(
                "Loop",
                Q(X, -0.369 * drift + 0.117 * heel + 0.211 * kneel)
                @ Q(Y, 0.137 * stride - 0.276 * arc),
            )
        else:
            goal = h + pt(
                0.186 * walk
                + 0.067 * stride
                + 0.146 * kneel
                - 0.033 * first
                + 0.036 * again
                - 0.114 * follow
                + 0.091 * lift
                + 0.121 * tilt
                - 0.117 * open_cup
                - 0.092 * draw
                + 0.237 * play
                + 0.054 * reach
                - 0.074 * arc
                + 0.141 * reel
                + 0.184 * hit
                - 0.11 * clutch
                + 0.171 * drop
                + 0.176 * knock
                - 0.067 * offer
                - 0.086 * start
                + 0.044 * bow,
                -0.036 * walk
                + 0.14 * stride
                + 0.096 * kneel
                + 0.083 * follow
                + 0.067 * lift
                + 0.087 * tilt
                + 0.057 * open_cup
                + 0.133 * draw
                - 0.246 * play
                - 0.13 * reach
                + 0.06 * arc
                + 0.079 * reel
                + 0.097 * hit
                + 0.077 * clutch
                + 0.114 * drop
                + 0.094 * knock
                + 0.227 * offer
                + 0.082 * start
                + 0.036 * bow,
                -0.114 * walk
                + 0.063 * stride
                - 0.046 * kneel
                + 0.036 * first
                + 0.031 * again
                + 0.074 * follow
                + 0.131 * lift
                + 0.094 * tilt
                + 0.189 * open_cup
                + 0.131 * draw
                - 0.13 * play
                + 0.114 * arc
                + 0.157 * reel
                + 0.213 * hit
                + 0.174 * clutch
                - 0.061 * drop
                + 0.074 * knock
                + 0.229 * offer
                - 0.064 * nod
                + 0.124 * start
                - 0.113 * bow,
            )
            wrist = (
                Q(
                    Z,
                    0.614 * walk
                    + 0.219 * stride
                    + 0.373 * kneel
                    - 0.447 * follow
                    + 0.613 * tilt
                    - 0.119 * draw
                    + 1.06 * play
                    + 0.511 * arc
                    + 0.921 * hit
                    - 0.227 * clutch
                    + 0.743 * knock
                    + 0.617 * offer
                    - 0.33 * start,
                )
                @ Q(
                    X,
                    -0.061 * stride
                    - 0.234 * kneel
                    + 0.16 * follow
                    - 0.217 * play
                    + 0.194 * hit
                    - 0.087 * clutch
                    - 0.18 * knock
                    - 0.031 * offer
                    - 0.18 * start,
                )
                @ Q(
                    Y,
                    0.097 * walk
                    + 0.047 * stride
                    + 0.074 * kneel
                    - 0.167 * draw
                    + 0.169 * reach
                    + 0.173 * hit
                    - 0.091 * knock
                    + 0.117 * offer
                    + 0.113 * bow,
                )
            )
            target = goal - wrist @ (h - w)
            guide = pt(0.716, -0.391, -0.698)
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        pole_axis = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + pole_axis * sqrt(max(0.00009, (e - a).length_squared - length**2))
        )
        upper = (e - a).rotation_difference(joint - a)
        lower = (w - e).rotation_difference(target - joint)
        key("Arm." + s, upper)
        key(
            "Forearm." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (joint - a) - (e - a),
        )
        key(
            "Hand." + s,
            lower.inverted() @ wrist,
            lower.inverted() @ (target - joint) - (w - e),
        )
        bend = (
            0.034 * breath
            + 0.073 * stride
            + 0.073 * first
            - 0.086 * again
            + 0.042 * follow
            + 0.113 * open_cup
            - 0.071 * draw
            + 0.123 * reach
            + 0.079 * hit
            - 0.059 * clutch
            + 0.071 * knock
            - 0.12 * offer
            + 0.093 * bow
        )
        for j, d in enumerate(digits):
            key(
                d + "." + s,
                (
                    Q(X, 0.463 * bend)
                    if s == "-1"
                    else Q(Y, 0.916 * bend + 0.085 * clutch - 0.096 * offer)
                ),
            )
        key("Thumb." + s, Q(Y, -0.561 * bend))
    key("Implement")
    key("Corks")


bake(rig, (112, 42, 66, 20, 82, 62), pose)
