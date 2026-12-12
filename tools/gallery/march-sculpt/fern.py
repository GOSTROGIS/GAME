"""Tollin Fern, saddle padding picker. Fitted on his studio skeleton."""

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
body.data = bpy.data.meshes.new("Saddle padding picker")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1702)
front = paint("Road", folder / "march-concepts/tollin_fern.webp")
rear = paint("Turnpike", folder / "march-back-paintings/tollin_fern-rear.webp")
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


burgundy = material("Riding check", (0.097, 0.027, 0.018))
hide = material("Saddle leather", (0.058, 0.024, 0.015))
chestnut = material("Chestnut", (0.21, 0.079, 0.026))
wool = [
    material("Wool " + str(k), (0.391 * k, 0.298 * k, 0.207 * k))
    for k in (0.416, 0.683, 0.911, 1.146, 1.419)
]
arms = {}
for d in (-1, 1):
    arms[str(d)] = (
        pt(d * 0.206, 0, 1.461),
        pt(d * 0.328, 0.094, 1.194),
        pt(0.046 + d * 0.177, 0.321, 1.343),
        pt(0.046 + d * 0.124, 0.384, 1.366),
    )
handles = {"-1": Z, "1": Z}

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


hand = arms["1"][3]
pull = arms["-1"][3]
pocket = pt(-0.247, 0.089, 0.91)
place("Implement", hand, hand + toward * 0.107, "Hand.1")
place("Pull", pull, pull - Z * 0.079, "Hand.-1")
for i in range(2):
    p = [hand, pull][i]
    place(f"Locks.{i}", p, p - Z * 0.206, ["Implement", "Pull"][i])
for i in range(9):
    place(f"Tuft.{i}", hand, hand + toward * 0.107, "Implement")
place("Pouch", pocket + Z * 0.161, pocket - Z * 0.107, "Root")
place("Pick", pt(-0.109, 0.186, 1.111), pt(-0.131, 0.266, 0.886), "Root")
place("Apron", pt(0.031, 0.191, 1.102), pt(0.042, 0.288, 0.63), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.201 * sin(a), -0.187 * cos(a), 1.098)
    place(f"Rear drape.{j}", p, p - Z * 0.56, "Root")

bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before reposing the jaw around the upper spine.
view = Q(Z, 0.452) @ Q(Y, 0.137) @ Q(X, 0.213)
origin = pivot + pt(0.016, 0.08, 0.019)


# Tollin Fern has deep-set eyes under heavy brows.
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
    "tollin_fern",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.701,
    False,
    0.511,
    0.00369,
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
    ear = skull + pt(0.081 * s, 0.016 - 0.032 * s, -0.011)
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
    dab([0, -0.009], 0.079, 0.106, [0.261, 0.122, 0.061], 0.94)
    dab([0.006, 0.041], 0.039, 0.033, [0.301, 0.157, 0.087], 0.73)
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
    noise = np.random.default_rng(1702)
    for j in range(71):
        p = noise.normal(0, 0.028), noise.normal(-0.02, 0.006)
        dab(p, 0.00079, 0.00064, [0.071, 0.027, 0.017], noise.uniform(0.12, 0.44))
    grain = noise.normal(0, 0.005, (n, n, 1))
    rgba = np.ones((n, n, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(color + grain, 0, 1) ** (1 / 2.2)
    img = bpy.data.images.new("Paddock light", width=n, height=n, alpha=False)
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


# A brush of silvery curls over a clipped, darker beard.
cap = pt(-0.013, -0.027, 1.734)
oval(cap, X * 0.096, Y * 0.102, Z * 0.102, wisps[2], 26)
for j in range(74):
    a = tau * j / 74
    phase = tau * rng.random()

    def curl(t):
        b = t * (1.917 + 0.631 * cos(a) + 0.137 * sin(4 * a))
        r = 0.101 + 0.014 * sin(16 * t + phase)
        return (
            cap
            + pt(r * sin(a) * sin(b), -r * cos(a) * sin(b), r * cos(b))
            + pt(
                0.012 * sin(16 * t + j),
                0.014 * cos(14 * t + phase),
                0.009 * cos(19 * t + j),
            )
        )

    tube(curl, lambda t: 0.0086 - 0.0077 * t * t, rng.choice(wisps + silver[:3]), 31)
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
            + pt(r * sin(a) * sin(b) - 0.016 * t * t, -r * cos(a) * sin(b), r * cos(b))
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
            rng.choice(wisps + reed[:2]),
            19,
        )
for j in range(141):
    u = j / 140
    a = wave([face[i] for i in (234, 205, 61, 84, 17, 314, 291, 425, 454)], u)
    b = wave([face[i] for i in (132, 172, 176, 148, 152, 377, 400, 397, 361)], u)
    d = 0.0012 + rng.uniform(0, 0.0037)
    phase = rng.uniform(-pi, pi)
    length = rng.uniform(0.001, 0.007)
    curl = rng.uniform(0.0006, 0.0041)

    def beard(t):
        return a.lerp(b, t) + view @ pt(
            0.001 * (u - 0.5) + 0.003 * sin(14 * t + phase),
            d + 0.006 * sin(pi * t) + curl * sin(16 * t + phase),
            -length * t - 0.004 * t * t + 0.002 * cos(16 * t + phase),
        )

    tube(
        beard,
        lambda t: 0.0027 + 0.0024 * sin(t * pi) - 0.0024 * t,
        rng.choice(silver[:2] + wisps),
        16,
    )
    tube(
        lambda t: beard(t)
        + view
        @ pt(0.001 * sin(17 * t + j), 0.004 + 0.001 * cos(14 * t + j), -0.003 * t),
        lambda t: 0.00136 - 0.00111 * t,
        rng.choice(silver[:2] + wisps),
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
for s in (-1, 1):
    points = [
        face[k]
        for k in (
            [127, 234, 93, 132, 58, 172] if s < 0 else [356, 454, 323, 361, 288, 397]
        )
    ]
    for j in range(19):
        u = j / 18

        def cheek(t):
            return wave(points, 0.227 + 0.686 * t) + view @ pt(
                s * (0.003 + 0.004 * sin(t * pi) + 0.004 * cos(16 * t + j)),
                0.003 + 0.027 * u + 0.003 * sin(12 * t + j),
                -0.006 * t + 0.004 * cos(13 * t + j),
            )

        tube(
            cheek,
            lambda t: 0.00261 + 0.00096 * sin(t * pi) - 0.00241 * t,
            rng.choice(wisps + reed[:2]),
            18,
        )
# Long silver curls swept upwards from the brow. Part just to the
# right of centre and catch the wispy ends at the nape.
for side in (-1, 1):
    for j in range(32):
        u = j / 31
        rows = [
            pt(0.008, 0.067, 1.811),
            pt(0.029 * side, 0.097 - 0.08 * u, 1.837 + 0.02 * u),
            pt(0.081 * side, 0.073 - 0.107 * u, 1.79 + 0.042 * u),
            pt(0.117 * side, 0.032 - 0.091 * u, 1.762 + 0.033 * u),
            pt(0.086 * side, -0.044 - 0.043 * u, 1.708 + 0.021 * u),
            pt(0.091 * side, -0.039 - 0.034 * u, 1.674 + 0.037 * u),
        ]

        def sweep(t):
            return wave(rows, t) + pt(
                0.009 * cos(21 * t + j * 0.37) + 0.007 * cos(j * 3.4),
                0.011 * sin(16 * t + j * 0.41),
                0.01 * cos(19 * t + j * 0.34) + 0.005 * sin(j * 3.71),
            )

        tube(sweep, lambda t: 0.0061 - 0.0056 * t * t, rng.choice(wisps), 34)
        tube(
            lambda t: sweep(t) + pt(0.005 * side, 0.002, 0.004),
            lambda t: 0.00191 - 0.00173 * t,
            rng.choice(silver[1:] + wisps[1:]),
            29,
        )
for j in range(26):
    a = (j / 25 - 0.5) * 3.604

    def curl(t):
        return cap + pt(
            0.089 * sin(a) + 0.008 * sin(t * 13 + j),
            -0.097 * cos(a) + 0.011 * cos(t * 16 + j),
            0.007 - 0.112 * t + 0.013 * sin(t * 13 + j),
        )

    tube(curl, lambda t: 0.0081 - 0.0074 * t, rng.choice(wisps), 22)
    tube(
        lambda t: curl(t) + Z * 0.005,
        lambda t: 0.0023 - 0.0019 * t,
        rng.choice(wisps + silver),
        22,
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
    lambda t, v: (316 + 4 * sin(tau * v), 117 - 22 * t),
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
    lambda u, v: (317 + 9 * cos(tau * u), 172 - 22 * v),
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


for i in (-1, 1):

    def lapel(u, v):
        a = 0.25 + i * (0.062 - 0.057 * v + 0.047 * u)
        return bodice(a, 0.966 - 0.487 * v) + pt(
            0.031 * u * i, 0.034, 0.041 * (1 - v) * (1 - u) - 0.042 * u * (1 - v)
        )

    patch("Torn collar", lapel, 16, 23, front, lambda u, v: (269 + 8 * u, 116 + 29 * v))
    tube(lambda t: lapel(0.998, t), 0.0036, straw, 22)
    tufts(lambda t: lapel(t, 0.622), 9, 0.0012, [oak, reed[4]])
    for j in range(4):
        bead(lapel(0.091, 0.133 + 0.236 * j), 0.0031, iron)
# A crossed leather harness supports his long apron's weight.
for i in (-1, 1):

    def shoulder(u, v):
        a = 0.75 + i * (0.116 - 0.222 * v + 0.043 * (u - 0.5))
        return bodice(a, 0.964 - 0.916 * v) + pt(0, -0.011 - 0.016 * v, 0.004 * (1 - v))

    def brace(u, v):
        a = 0.25 - i * (0.116 - 0.053 * v + 0.043 * (u - 0.5))
        return bodice(a, 0.964 - 0.388 * v) + pt(0, 0.013, 0.004 * (1 - v))

    def bridge(u, v):
        return shoulder(u, 0).lerp(brace(u, 0), v) + Z * 0.005 * sin(pi * v)

    for fn in (shoulder, brace, bridge):
        patch(
            "Bridle leather", fn, 12, 32, rear, lambda u, v: (319 + 9 * u, 132 + 16 * v)
        )
        for u in (0, 1):
            tube(lambda t: fn(u, t), 0.0036, hide, 33)
    for j in range(7):
        bead(shoulder(0.5, 0.117 * j + 0.122), 0.0041, iron)
    ring(brace(0.5, 0.782), X * 0.021, Z * 0.017, 0.0041, brass)


def bib(u, v):
    return bodice(0.25 + 0.19 * (u - 0.5), 0.607 - 0.564 * v) + pt(
        0, 0.017 + 0.006 * cos(u * 19 + v), 0
    )


patch("Buckskin", bib, 34, 27, rear, lambda u, v: (259 + 51 * u, 324 + 86 * v))
tube(lambda t: bib(t, 0.036), 0.0041, hide, 39)
ring(shoulder(0.5, 0.518) - toward * 0.012, 0.031 * X, 0.032 * Z, 0.0052, brass)
brush.bone = "Root"
oval(hip, 0.217 * X, 0.192 * Y, 0.166 * Z, reed[1], 24)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(2):

        def tunic(u, v):
            a = tau * (j + 1.371 * (u - 0.5) + 0.063 * k - 0.078 * v) / 8
            r = (
                0.181
                + 0.026 * k
                + 0.122 * v
                + 0.012 * cos(16 * a + 4 * v)
                + 0.011 * sin(26 * a - v * 2)
            )
            h = (
                0.643
                + 0.034 * sin(3 * a + k)
                + 0.016 * cos(14 * a)
                + 0.009 * sin(31 * a)
                - 0.054 * k
            )
            if k:
                h -= 0.268 * max(0, -sin(a)) ** 3 * max(0, cos(a)) ** 2
            return pt(r * sin(a), -0.957 * r * cos(a), 1.103 - h * v)

        tex = (
            (lambda u, v: (269 + 31 * u, 323 + 111 * v))
            if k
            else (lambda u, v: (345 + 23 * u, 358 + 74 * v))
        )
        patch("Outer wrap" if k else "Dyed wool", tunic, 33, 38, rear, tex)
        tube(lambda t: tunic(t, 0.971), 0.0031, reed[3] if k else burgundy, 38)
        tufts(
            lambda t: tunic(t, 1),
            21,
            0.0016,
            [reed[2], reed[4], hemp] if k else [reed[2], burgundy],
        )
        if k and j % 2:
            repair(lambda t: tunic(0.217 + 0.27 * t, 0.816 - 0.133 * t), 7, Z, straw)
brush.bone = "Apron"


def apron(u, v):
    a = 0.144 + 1.323 * (u - 0.5) + 0.016 * sin(v * 7)
    r = 0.219 + 0.131 * v + 0.011 * sin(26 * u + 2 * v) + 0.009 * cos(23 * u - 3 * v)
    return pt(
        r * sin(a),
        r * cos(a),
        1.10 - v * (0.397 + 0.038 * u + 0.017 * cos(5 * a) + 0.008 * cos(24 * u)),
    )


patch("Picker's apron", apron, 55, 33, front, lambda u, v: (338 + 52 * u, 278 + 96 * v))
for u in (0, 1):
    tube(lambda t: apron(u, t), 0.0043, hide, 31)
    for j in range(11):
        bead(apron(0.96 * u + 0.021, j * 0.071 + 0.21), 0.0029, straw)
tube(lambda t: apron(t, 0.971), 0.0034, reed[1], 47)
tufts(lambda t: apron(t, 1), 57, 0.0011, [reed[2], hemp])
brush.bone = "Root"
for j in range(3):

    def belt(u, v):
        a = tau * u
        return pt(
            0.219 * sin(a),
            0.216 * cos(a),
            1.044 + 0.034 * j + 0.045 * v + 0.024 * sin(a * 2 + 1.21 * j),
        )

    patch(
        "Saddle belt",
        belt,
        67,
        9,
        rear,
        lambda u, v: (323 + 24 * cos(u * tau), 232 + 13 * v),
    )
    tube(lambda t: belt(t, 0.974), 0.0035, hide, 61)
    for i in (0, 0.5):
        ring(belt(i, 0.5), 0.023 * X, 0.015 * Z, 0.0037, iron)
        tube(lambda t: belt(i, 0.5) + X * 0.025 * t, 0.0027, tin)


def fleece(p, r, n):
    oval(p, X * r, Y * r, Z * r, wool[1], 14)
    for j in range(n):
        a = tau * j / n

        def lock(t):
            b = (t - 0.5) * pi
            return p + r * pt(
                cos(a) * cos(b) + 0.177 * sin(17 * t + j),
                sin(a) * cos(b) + 0.169 * cos(23 * t + j),
                sin(b) + 0.234 * sin(18 * t + j),
            )

        tube(
            lock,
            lambda t: r * (0.184 + 0.057 * cos(17 * t + j)),
            rng.choice(wool[1:]),
            14,
        )
        tube(lambda t: lock(t) + r * 0.127 * Z, 0.00154, rng.choice(wool), 11)


brush.bone = "Pouch"


def pouch(u, v):
    a = tau * u
    r = 0.089 + 0.017 * sin(v * pi) + 0.009 * cos(14 * a + v)
    return pocket + pt(
        0.891 * r * cos(a), r * sin(a), -0.11 + 0.206 * v + 0.011 * sin(5 * a)
    )


patch(
    "Snippings",
    pouch,
    56,
    24,
    rear,
    lambda u, v: (391 + 17 * cos(tau * u), 339 - 18 * v),
)
tube(lambda t: pouch(t, 1), 0.009, hide, 56)
oval(pocket - Z * 0.092, 0.082 * X, 0.096 * Y, 0.046 * Z, oak)
for j in range(6):
    fleece(
        pocket + pt(0.031 * sin(4 * j), 0.05 * cos(3 * j), 0.091 + 0.013 * j), 0.044, 13
    )
brush.bone = "Pick"
p = pt(-0.109, 0.186, 1.111)
ring(p, X * 0.017, Z * 0.021, 0.0041, tin)
tube(lambda t: p + pt(-0.023 * t, 0.093 * t, -0.174 * t), 0.015, hide)
for j in range(8):
    t = 0.146 + j * 0.099
    ring(
        p + pt(-0.023 * t, 0.093 * t, -0.174 * t),
        X * 0.016,
        Y * 0.017,
        0.0037,
        chestnut if j % 3 else hemp,
    )
tube(
    lambda t: p
    + pt(
        -0.023 - 0.014 * sin(pi * t), 0.093 + 0.031 * t, -0.174 - 0.114 * sin(t * 1.987)
    ),
    lambda t: 0.0079 - 0.0061 * t,
    tin,
    24,
)
fleece(p + pt(-0.015, 0.053, -0.069), 0.018, 9)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.067 * X, 0.067 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.064 + 0.014 * v + 0.006 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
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
    # when Tollin crouches by the basket.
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
        arc(h, k, lambda u, v: 0.051 + 0.008 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (263 + 7 * cos(v * tau), 536 - 29 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.058 + 0.003 * t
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
        lambda u, v: (251 + 11 * sin(tau * u), 619 - 33 * v),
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
        "Linen",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (393 + 8 * cos(tau * v), 147 + 28 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (398 + 9 * cos(tau * v), 136 + 31 * t),
    )
    oval(a, 0.079 * X, 0.079 * Y, 0.067 * Z, hemp)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Linen roll",
            gather,
            12,
            42,
            rear,
            lambda u, v: (398 + 10 * sin(tau * v), 168 + 15 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, hemp, 44)
    brush.bone = "Forearm." + s
    oval(e, 0.062 * X, 0.061 * Y, 0.065 * Z, skin, 17)
    arm = arc(
        e,
        w,
        lambda u, v: 0.054
        - 0.023 * u
        + 0.011 * sin(pi * u)
        + 0.002 * cos(13 * u + tau * v * 4),
        Y,
    )
    patch(
        "Forearm",
        arm,
        29,
        31,
        front,
        lambda u, v: (283 + 37 * u, 199 - 13 * u + 4 * cos(v * tau)),
    )
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.217 * u, v),
        11,
        39,
        front,
        lambda u, v: (248 + 8 * cos(tau * v), 153 + 11 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.076 + j * 0.113 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.188, v), 19, 0.001, [cream, hemp, reed[2]])
    # A double turn of horsehair secures the cuffs to his wrists.
    for j in range(2):
        tube(
            lambda t: arm(0.879 + 0.078 * j + 0.013 * sin(24 * t + j), t),
            0.0057,
            hide,
            41,
        )
        tube(
            lambda t: arm(0.88 + 0.079 * j + 0.014 * cos(19 * t + j), t)
            + 0.0049 * (arm(0.88, t) - e.lerp(w, 0.88)).normalized(),
            0.0019,
            straw,
            43,
        )
    brush.bone = "Hand." + s
    oval(w, X * 0.034, Y * 0.034, Z * 0.034, skin)
    end = h + X * side * 0.017
    tube(lambda t: w.lerp(end, t), lambda t: 0.031 + 0.004 * sin(pi * t), skin, 18)
    oval(end, 0.031 * X, 0.027 * Y, 0.051 * Z, skin, 23)
    # Separate fingertips fold inside each hank. A few fibres curl
    # through the space between thumb and forefinger.
    for j, digit in enumerate(digits):
        brush.bone = digit + "." + s
        z = 0.032 - j * 0.021
        r = (0.0104, 0.0111, 0.0108, 0.0097)[j]
        points = [
            pt(0.026 * side, 0.001, z),
            pt(0.012 * side, 0.024, z + 0.006),
            pt(-0.019 * side, 0.034, z + 0.009),
            pt(-0.042 * side, 0.022, z + 0.007),
            pt(-0.048 * side, 0.004, z + 0.005),
            pt(-0.044 * side, -0.012, z + 0.002),
        ]

        def finger(t):
            return h + wave(points, t) + X * (j * side * 0.0031 * t)

        tube(
            finger, lambda t: r * (1.2 - 0.467 * t + 0.078 * cos(8 * pi * t)), skin, 24
        )
        for t in (0.204, 0.407, 0.628, 0.998):
            bead(finger(t), r * (1.236 - 0.479 * t), skin)
        for f in (0.21, 0.41):
            tube(
                lambda t: finger(f) + toward * 0.011 + Z * 0.01 * (t - 0.5),
                0.00076,
                shadow,
                6,
            )
        oval(finger(0.834) - X * side * 0.007, X * 0.002, Y * 0.006, Z * 0.0057, rose)
    brush.bone = "Thumb." + s
    pts = [
        pt(0.026 * side, -0.018, 0.004),
        pt(0.013 * side, -0.032, 0.021),
        pt(-0.013 * side, -0.036, 0.033),
        pt(-0.036 * side, -0.031, 0.044),
        pt(-0.051 * side, -0.016, 0.046),
    ]
    tube(lambda t: h + wave(pts, t), lambda t: 0.019 - 0.0091 * t, skin, 22)
    bead(h + pts[-1], 0.011, skin)
    oval(h + pts[-1] + Z * 0.009, X * 0.007, Y * 0.005, Z * 0.002, rose)
    brush.bone = "Implement" if side > 0 else "Pull"
    oval(h - X * side * 0.021, 0.024 * X, 0.023 * Y, 0.064 * Z, wool[1])
    fleece(h + pt(-0.031 * side, 0, 0.059), 0.032, 13)
    brush.bone = f"Locks.{0 if side>0 else 1}"
    for j in range(21):
        a = j * tau / 21
        length = rng.uniform(0.136, 0.359)

        def skein(t):
            r = 0.018 + 0.042 * sin(pi * t)
            return h + pt(
                -0.028 * side + r * sin(a) + 0.019 * sin(16 * t + j) - 0.051 * side * t,
                0.009 + r * cos(a) + 0.014 * cos(19 * t + j),
                -0.022 - length * t + 0.011 * cos(17 * t + j),
            )

        tube(
            skein,
            lambda t: 0.0162 - 0.0137 * t * t + 0.0013 * sin(26 * t + j),
            rng.choice(wool),
            27,
        )
        tube(
            lambda t: skein(t) + pt(0.008 * sin(9 * t), 0.013, 0.006 * cos(17 * t)),
            lambda t: 0.0027 - 0.0021 * t,
            rng.choice(wool),
            15,
        )
for j in range(9):
    brush.bone = f"Tuft.{j}"
    fleece(
        hand
        + pt(-0.036 + 0.021 * cos(j * 1.9), 0.019 * sin(j * 2.61), 0.051 - 0.014 * j),
        0.016 + 0.004 * (j % 3),
        7,
    )
finish(body, rig, None)
# Gather the heavy skirt as the knees bend. Sample only its hem vertices
# so the lowest thread stays above the floor during the recovery.
hem = {f"Rear drape.{j}": [] for j in range(8)}
for v in body.data.vertices:
    if v.co.z > 0.535 or not v.groups:
        continue
    group = body.vertex_groups[v.groups[0].group].name
    if group in hem:
        hem[group].append(v.co.copy() - rig.data.bones[group].head_local)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    heel = stride**2
    breath = float(name == "Idle") * sin(2 * p)
    # Pull the clotted fleece apart twice and look for burrs.
    inspect = beat("Idle", 0.012, 0.223, 0.394, 0.553)
    tease = beat("Idle", 0.143, 0.284, 0.342, 0.494) + beat(
        "Idle", 0.369, 0.539, 0.646, 0.842
    )
    study = beat("Idle", 0.595, 0.769, 0.837, 0.986)
    # Pinch, flatten, snap the ends apart. The leading wrist
    # accelerates first, followed by the airborne locks.
    pinch = beat("Attack", 0.008, 0.131, 0.164, 0.297)
    draw = beat("Attack", 0.103, 0.274, 0.299, 0.461)
    split = beat("Attack", 0.227, 0.367, 0.426, 0.639)
    plant = beat("Attack", 0.183, 0.427, 0.638, 0.891)
    step = beat("Attack", 0.183, 0.261, 0.317, 0.427) + beat(
        "Attack", 0.638, 0.703, 0.785, 0.891
    )
    snap = beat("Attack", 0.312, 0.484, 0.515, 0.721)
    send = beat("Attack", 0.417, 31 / 58, 0.569, 0.694)
    settle = beat("Attack", 0.536, 0.677, 0.728, 0.883)
    gather = beat("Attack", 0.74, 0.867, 0.917, 0.992)
    jolt = beat("Hit", 0, 0.186, 0.237, 0.427)
    shield = beat("Hit", 0.116, 0.337, 0.403, 0.648)
    recover = beat("Hit", 0.399, 0.661, 0.731, 0.981)
    # Stretch his best fleece high to catch the light, then tuck
    # one hank against his chest for safekeeping.
    lift = beat("Victory", 0.027, 0.373)
    stretch = beat("Victory", 0.233, 0.511, 0.624, 0.886)
    tuck = beat("Victory", 0.554, 0.914)
    nod = beat("Victory", 0.727, 0.839, 0.887, 0.994)
    # Double over, stumble to a knee, cup the loose fibres.
    stumble = beat("Yield", 0.013, 0.293, 0.347, 0.651)
    sink = beat("Yield", 0.137, 0.684)
    bow = beat("Yield", 0.418, 0.977)
    shift = pt(
        0.036 * stride
        + 0.067 * inspect
        - 0.071 * tease
        - 0.047 * study
        + 0.071 * pinch
        - 0.113 * draw
        - 0.042 * split
        + 0.047 * plant
        + 0.039 * snap
        - 0.047 * send
        + 0.101 * settle
        - 0.063 * gather
        - 0.092 * jolt
        + 0.107 * shield
        - 0.107 * recover
        + 0.078 * lift
        - 0.119 * stretch
        + 0.091 * tuck
        + 0.046 * nod
        - 0.119 * stumble
        + 0.098 * sink
        - 0.077 * bow,
        0.016 * heel
        + 0.054 * inspect
        - 0.041 * tease
        + 0.046 * study
        + 0.027 * pinch
        - 0.111 * draw
        + 0.037 * split
        + 0.117 * plant
        + 0.103 * snap
        + 0.021 * send
        + 0.036 * settle
        - 0.051 * gather
        - 0.079 * jolt
        + 0.047 * shield
        - 0.041 * recover
        - 0.037 * lift
        + 0.074 * stretch
        + 0.023 * tuck
        + 0.037 * nod
        + 0.054 * stumble
        - 0.087 * sink
        + 0.063 * bow,
        0.008 * breath
        - 0.037 * heel
        - 0.043 * inspect
        + 0.014 * tease
        - 0.021 * study
        - 0.042 * pinch
        - 0.071 * draw
        + 0.037 * split
        - 0.069 * plant
        - 0.039 * snap
        - 0.018 * send
        - 0.041 * settle
        - 0.023 * gather
        - 0.047 * jolt
        - 0.064 * shield
        - 0.031 * recover
        - 0.031 * lift
        + 0.024 * stretch
        - 0.017 * tuck
        - 0.037 * nod
        - 0.071 * stumble
        - 0.231 * sink
        - 0.071 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.163 * stride
        + 0.261 * inspect
        - 0.334 * tease
        - 0.266 * study
        + 0.146 * pinch
        - 0.711 * draw
        + 0.138 * split
        + 0.269 * plant
        + 0.487 * snap
        + 0.286 * send
        - 0.214 * settle
        - 0.411 * gather
        - 0.394 * jolt
        + 0.431 * shield
        - 0.379 * recover
        + 0.176 * lift
        - 0.336 * stretch
        + 0.412 * tuck
        - 0.121 * nod
        - 0.519 * stumble
        + 0.361 * sink
        - 0.319 * bow
    )
    pitch = (
        0.019 * breath
        + 0.041 * heel
        + 0.136 * inspect
        - 0.137 * tease
        + 0.173 * study
        + 0.131 * pinch
        - 0.196 * draw
        + 0.11 * split
        + 0.178 * snap
        + 0.167 * send
        + 0.211 * settle
        - 0.144 * gather
        - 0.271 * jolt
        + 0.214 * shield
        + 0.14 * recover
        - 0.167 * lift
        - 0.157 * stretch
        + 0.213 * tuck
        + 0.164 * nod
        + 0.224 * stumble
        + 0.248 * sink
        + 0.364 * bow
    )
    lean = (
        0.046 * stride
        + 0.146 * inspect
        - 0.127 * tease
        + 0.126 * study
        + 0.137 * pinch
        - 0.176 * draw
        + 0.14 * split
        + 0.111 * snap
        - 0.251 * send
        + 0.17 * settle
        - 0.134 * gather
        - 0.223 * jolt
        + 0.196 * shield
        - 0.136 * recover
        + 0.14 * lift
        - 0.167 * stretch
        + 0.113 * tuck
        - 0.091 * nod
        - 0.246 * stumble
        + 0.178 * sink
        - 0.141 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.612 * yaw
            - 0.334 * walk
            + 0.191 * inspect
            - 0.433 * tease
            - 0.317 * study
            - 0.309 * pinch
            - 0.391 * draw
            - 0.321 * split
            - 0.41 * snap
            - 0.192 * send
            - 0.387 * settle
            - 0.17 * gather
            - 0.296 * jolt
            - 0.246 * shield
            - 0.169 * recover
            - 0.276 * lift
            + 0.369 * stretch
            - 0.241 * tuck
            - 0.479 * stumble
            - 0.217 * sink
            - 0.356 * bow,
        )
        @ Q(
            X,
            -0.341 * pitch
            - 0.306 * walk
            + 0.148 * inspect
            + 0.133 * tease
            + 0.197 * study
            + 0.139 * pinch
            - 0.189 * draw
            - 0.329 * split
            - 0.174 * snap
            - 0.124 * send
            + 0.13 * settle
            - 0.164 * gather
            - 0.486 * jolt
            - 0.196 * shield
            - 0.049 * recover
            - 0.367 * lift
            - 0.286 * stretch
            + 0.429 * tuck
            + 0.393 * nod
            + 0.161 * stumble
            + 0.13 * sink
            + 0.184 * bow,
        )
        @ Q(
            Y,
            -0.512 * lean
            + 0.119 * inspect
            - 0.157 * tease
            + 0.138 * draw
            - 0.163 * snap
            + 0.17 * jolt
            - 0.179 * stretch
            + 0.144 * tuck
            - 0.119 * bow,
        ),
    )
    drift = (
        0.017 * breath
        + 0.207 * stride
        + 0.171 * inspect
        - 0.216 * tease
        + 0.134 * study
        + 0.143 * pinch
        - 0.334 * draw
        + 0.129 * split
        + 0.261 * snap
        - 0.169 * send
        + 0.241 * settle
        - 0.211 * gather
        - 0.24 * jolt
        + 0.221 * shield
        - 0.184 * recover
        + 0.206 * lift
        - 0.176 * stretch
        + 0.194 * tuck
        - 0.113 * nod
        - 0.231 * stumble
        + 0.273 * sink
        - 0.172 * bow
    )
    front_lift = trail = 0
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(-0.022 * plant, 0.417 * plant, 0.069 * step) if s == "1" else V())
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
        # Fold the leather tunic over the solved kneecap and swing the
        # back panels clear of the trailing heel. All coordinates are relative
        # to the shifted root, including the reduction in skirt height.
        from math import atan2

        front_lift = max(
            front_lift, atan2(knee.dot(toward) - 0.091, 1.098 - knee.z) + 0.041
        )
        trail = max(
            trail,
            atan2(-knee.dot(toward) - 0.091, 1.098 - knee.z) + 0.039,
            atan2(-dest.dot(toward) - 0.238, 1.098 - dest.z),
        )
        upper = (k - a).rotation_difference(knee - a)
        lower = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, upper)
        key(
            "Shin." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (knee - a) - (k - a),
        )
        key("Foot." + s, lower.inverted(), lower.inverted() @ (dest - knee) - (h - k))
    for j in range(8):
        a = tau * j / 8
        swing = (
            0.196 * stride * sin(a)
            + 0.19 * drift
            - 0.141 * plant
            - 0.124 * snap
            - 0.169 * sink
            + 0.232 * cos(a) * sink
        )
        if j in (3, 4, 5):
            swing = min(swing, -front_lift)
        elif j in (7, 0, 1):
            swing = max(swing, trail)
        else:
            swing = 0.41 * (trail - front_lift) + 0.076 * stride * sin(a)
        q = Q(X, swing) @ Q(
            Y,
            -0.047 * stride
            - sin(a)
            * (
                0.077 * heel
                + 0.147 * draw
                + 0.207 * plant
                + 0.194 * shield
                + 0.297 * sink
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.014 - height))
    key(
        "Apron",
        Q(
            X,
            min(
                -front_lift - 0.066,
                -0.149 + 0.26 * drift - 0.124 * heel - 0.327 * plant - 0.329 * sink,
            ),
        )
        @ Q(Y, 0.176 * yaw),
    )
    key(
        "Pouch",
        Q(X, -0.127 + 0.847 * drift - 0.161 * heel - 0.337 * plant - 0.23 * sink)
        @ Q(Y, 0.341 + 0.264 * yaw + 0.216 * sink),
    )
    key(
        "Pick",
        Q(X, -0.29 - 0.491 * drift - 0.151 * heel - 0.384 * plant - 0.413 * sink)
        @ Q(Y, 0.117 + 0.397 * drift),
    )
    for s, (a, e, w, h) in arms.items():
        side = int(s)
        goal = h + pt(
            -0.016 * walk
            + 0.049 * stride
            + 0.061 * inspect
            - 0.07 * tease
            - 0.097 * study
            - 0.04 * pinch
            + 0.211 * draw
            + 0.019 * split
            - 0.221 * snap
            - 0.071 * send
            + 0.129 * settle
            + 0.141 * gather
            - 0.219 * jolt
            + 0.041 * shield
            + 0.17 * recover
            - 0.047 * lift
            + 0.072 * stretch
            - 0.06 * tuck
            - 0.17 * stumble
            + 0.084 * sink
            - 0.036 * bow
            + side
            * (
                0.16 * walk
                + 0.116 * tease
                + 0.053 * study
                - 0.059 * pinch
                + 0.171 * split
                + 0.117 * snap
                + 0.076 * settle
                - 0.044 * gather
                + 0.13 * jolt
                + 0.067 * shield
                + 0.069 * recover
                + 0.371 * stretch
                + 0.146 * tuck
                - 0.047 * bow
            ),
            -0.101 * walk
            + 0.136 * side * stride
            + 0.071 * inspect
            - 0.039 * tease
            + 0.061 * study
            + 0.047 * pinch
            - 0.097 * draw
            + 0.067 * split
            + 0.117 * snap
            + 0.036 * send
            + 0.024 * settle
            + 0.038 * gather
            + 0.061 * jolt
            + 0.072 * shield
            + 0.114 * recover
            + 0.039 * lift
            - 0.087 * stretch
            - 0.113 * tuck
            + 0.063 * stumble
            + 0.083 * sink
            + 0.177 * bow
            + side
            * (
                -0.076 * inspect
                + 0.103 * tease
                + 0.044 * study
                - 0.136 * draw
                + 0.296 * snap
                + 0.061 * send
                + 0.073 * settle
                - 0.104 * gather
                + 0.121 * jolt
                - 0.103 * shield
                + 0.07 * lift
                + 0.094 * stretch
                - 0.113 * tuck
                + 0.109 * stumble
                + 0.086 * sink
            ),
            0.013 * breath
            - 0.187 * walk
            + 0.063 * side * stride
            + 0.103 * inspect
            - 0.067 * tease
            + 0.076 * study
            + 0.07 * pinch
            - 0.153 * draw
            + 0.061 * split
            + 0.036 * snap
            - 0.024 * send
            - 0.183 * settle
            + 0.073 * gather
            + 0.124 * jolt
            + 0.179 * shield
            - 0.193 * recover
            + 0.307 * lift
            + 0.073 * stretch
            - 0.401 * tuck
            - 0.031 * nod
            - 0.077 * stumble
            - 0.163 * sink
            - 0.147 * bow
            + side
            * (
                0.058 * inspect
                + 0.057 * tease
                - 0.147 * study
                + 0.116 * draw
                + 0.097 * split
                + 0.067 * snap
                + 0.093 * settle
                + 0.137 * jolt
                - 0.046 * shield
                + 0.054 * lift
                + 0.163 * stretch
                + 0.201 * tuck
                + 0.127 * stumble
                - 0.113 * sink
                + 0.144 * bow
            ),
        )
        rot = (
            Q(
                Z,
                0.26 * yaw
                + side
                * (
                    0.316 * walk
                    + 0.317 * tease
                    + 0.396 * split
                    + 0.33 * snap
                    + 0.184 * jolt
                    - 0.377 * shield
                    + 0.671 * stretch
                    + 0.317 * tuck
                ),
            )
            @ Q(
                X,
                0.34 * walk
                + 0.17 * stride
                - 0.133 * inspect
                + 0.262 * tease
                - 0.243 * study
                + 0.347 * draw
                + 0.297 * snap
                + 0.369 * send
                + 0.134 * settle
                - 0.371 * jolt
                + 0.231 * shield
                - 0.453 * lift
                + 0.344 * tuck
                + 0.534 * sink,
            )
            @ Q(
                Y,
                side
                * (
                    0.136 * walk
                    + 0.179 * inspect
                    - 0.261 * tease
                    + 0.433 * split
                    + 0.71 * snap
                    + 0.197 * settle
                    - 0.293 * shield
                    - 0.619 * lift
                    + 0.617 * stretch
                    + 0.314 * bow
                ),
            )
        )
        guide = pt(0.71 * side, -0.34, -0.729)
        wrist = spine.inverted() @ rot
        target = hip + spine.inverted() @ (goal - rot @ (h - w) - hip)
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
        for j, d in enumerate(digits):
            key(
                d + "." + s,
                Q(
                    Z,
                    side * (0.107 * drift + 0.333 * send * (side > 0) - 0.179 * pinch),
                ),
            )
        key("Thumb." + s, Q(Y, side * (0.143 * drift - 0.196 * send * (side > 0))))
        key("Implement" if side > 0 else "Pull")
        key(
            "Locks.0" if side > 0 else "Locks.1",
            rot.inverted()
            @ Q(
                X,
                0.329 * stride * side
                - 0.467 * drift
                - 0.178 * split
                + 0.247 * snap
                - 0.581 * send
                - 0.279 * sink,
            )
            @ Q(
                Y,
                side
                * (
                    0.317 * drift
                    + 0.431 * split
                    - 0.476 * snap
                    + 0.346 * stretch
                    - 0.244 * tuck
                ),
            ),
        )
        if side < 0:
            continue
        # Use the solved hand anchor to send the loose fleece forward
        # in a spreading arc without introducing animation scale keys.
        origin = hip + shift + spine @ (target - hip) + rot @ (h - w)
        for j in range(9):
            a = tau * j / 9
            phase = beat(
                "Attack",
                0.368 + 0.007 * j,
                31 / 58 + 0.002 * j,
                0.55 + 0.004 * j,
                0.709 + 0.01 * j,
            )
            radius = 0.047 * (j % 4)
            dest = pt(radius * cos(a), 1.459 - 0.019 * (j % 4), 1.229 + radius * sin(a))
            offset = rot.inverted() @ (
                (dest - origin) * phase + Z * (0.147 + 0.077 * sin(a)) * sin(pi * phase)
            )
            key(f"Tuft.{j}", Q(X, phase * tau) @ Q(Z, phase * tau), offset)


bake(rig, (106, 34, 58, 19, 74, 60), pose)
