"""Yetta Crowl, map pin maker. Fitted on her studio skeleton."""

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
body.data = bpy.data.meshes.new("Map pin maker")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1703)
front = paint("Road", folder / "march-concepts/yetta_crowl.webp")
rear = paint("Turnpike", folder / "march-back-paintings/yetta_crowl-rear.webp")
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
    material("Wisps " + str(i), (0.113 * k, 0.088 * k, 0.069 * k))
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
    radius = r if callable(r) else lambda t: r
    if max(radius(0), radius(0.5), radius(1)) > 0.0037:
        brush.tube("Binding", fn, radius, mat, n)
        return
    # Four facets suffice for the fine silk net and goldwork threads.
    frames = []
    for i in range(n + 1):
        t = i / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def binding(u, v):
        x, y = frames[round(u * n)]
        return fn(u) + radius(u) * (x * cos(tau * v) + y * sin(tau * v))

    brush.grid("Thread", binding, n, 4, mat)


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


damask = material("Crimson damask", (0.129, 0.016, 0.022))
claret = material("Claret", (0.049, 0.008, 0.011))
jet = material("Jet", (0.011, 0.008, 0.009))
passement = material("Gold thread", (0.272, 0.153, 0.067))
arms = {}
pillow = pt(0.054, 0.408, 1.228)
for d in (-1, 1):
    arms[str(d)] = (
        pt(d * 0.197, 0.002, 1.457),
        pt(d * 0.311, 0.093, 1.198),
        pt(0.054 + d * 0.234, 0.332, 1.177),
        pillow + pt(d * 0.194, 0.029, -0.071),
    )
handles = {"-1": toward, "1": toward}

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


pocket = pt(-0.286, 0.107, 0.903)
place("Implement", pillow, pillow + toward * 0.141, "Hand.-1")
for i in range(4):
    p = pillow + pt(0.216 * (1 if i % 2 else -1), 0.169 * (1 if i < 2 else -1), 0)
    place(f"Tassel.{i}", p, p - Z * 0.122, "Implement")
for j in range(13):
    place(f"Light.{j}", pillow, pillow + Z * 0.094, "Implement")
place("Pouch", pocket + Z * 0.168, pocket - Z * 0.114, "Root")
place("Spare", pt(-0.111, 0.212, 1.104), pt(-0.169, 0.26, 0.742), "Root")
place("Apron", pt(0.031, 0.199, 1.124), pt(0.042, 0.288, 0.516), "Root")
place("Veil", pt(0.007, -0.114, 1.742), pt(0.003, -0.218, 1.346), "Head")
place("Mantle", pt(0.007, -0.108, 1.556), pt(0.005, -0.211, 1.277), "Spine")
for j in range(8):
    a = tau * j / 8
    p = pt(0.211 * sin(a), -0.199 * cos(a), 1.088)
    place(f"Rear drape.{j}", p, p - Z * 0.74, "Root")

bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before reposing the jaw around the upper spine.
view = Q(Z, 0.411) @ Q(Y, -0.061) @ Q(X, -0.184)
origin = pivot + pt(0.016, 0.08, 0.019)


# Yetta Crowl has deep-set eyes under heavy brows.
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
    "yetta_crowl",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.419,
    False,
    0.543,
    0.00364,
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
    dab([0, -0.009], 0.079, 0.106, [0.312, 0.151, 0.114], 0.94)
    dab([0.006, 0.041], 0.039, 0.033, [0.347, 0.194, 0.132], 0.73)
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
        dab(point(cheek) - [0, 0.011], 0.028, 0.016, [0.396, 0.117, 0.083], 0.41)
        dab(point(cheek) + [0.001, 0.002], 0.016, 0.006, [0.346, 0.19, 0.097], 0.48)
        dab(point(c), 0.007, 0.0041, [0.089, 0.039, 0.025], 0.64)
        dab(point(c) + [0, 0.011], 0.006, 0.014, [0.176, 0.073, 0.041], 0.47)
        dab(point(d), 0.009, 0.006, [0.089, 0.039, 0.022], 0.71)
    dab(point(5), 0.005, 0.014, [0.436, 0.216, 0.147], 0.58)
    dab(point(1), 0.009, 0.006, [0.407, 0.176, 0.116], 0.61)
    dab(point(2), 0.015, 0.005, [0.098, 0.043, 0.037], 0.69)
    dab(point(0), 0.021, 0.0047, [0.163, 0.044, 0.037], 0.97)
    dab(point(17), 0.017, 0.0048, [0.324, 0.077, 0.061], 0.88)
    dab(point(18), 0.014, 0.004, [0.099, 0.037, 0.028], 0.76)
    dab(point(152) + [0, 0.011], 0.019, 0.009, [0.361, 0.203, 0.137], 0.59)
    # Sparse freckles across the nose and upper cheeks.
    noise = np.random.default_rng(1703)
    for j in range(71):
        p = noise.normal(0, 0.028), noise.normal(-0.02, 0.006)
        dab(p, 0.00079, 0.00064, [0.071, 0.027, 0.017], noise.uniform(0.12, 0.44))
    grain = noise.normal(0, 0.005, (n, n, 1))
    rgba = np.ones((n, n, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(color + grain, 0, 1) ** (1 / 2.2)
    img = bpy.data.images.new("Passing light", width=n, height=n, alpha=False)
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


# The crown cloth sits behind a receding, silvered part.
cap = pt(-0.009, -0.017, 1.735)
oval(cap, 0.102 * X, 0.104 * Y, 0.101 * Z, wisps[1], 28)
bun = pt(-0.016, -0.103, 1.788)
oval(bun, 0.068 * X, 0.063 * Y, 0.065 * Z, wisps[1], 23)
for j in range(19):
    a = tau * j / 19

    def lock(t):
        return (
            bun
            + pt(
                0.053 * sin(t * tau) * cos(a),
                0.06 * cos(t * tau),
                0.062 * sin(t * tau) * sin(a),
            )
            + pt(
                0.009 * cos(19 * t + j),
                0.006 * sin(11 * t + j),
                0.006 * cos(16 * t + j),
            )
        )

    tube(lock, 0.0052, rng.choice(wisps), 29)
    tube(lambda t: lock(t) + Z * 0.006, 0.0014, rng.choice(silver + wisps), 29)
for side in (-1, 1):
    for j in range(28):
        u = j / 27
        path = [
            pt(0.041, 0.039, 1.791),
            pt(0.026 + 0.036 * side, 0.078 - 0.062 * u, 1.81 + 0.02 * u),
            pt(0.018 + 0.083 * side, 0.071 - 0.068 * u, 1.77 + 0.042 * u),
            pt(0.11 * side, 0.046 - 0.072 * u, 1.744 + 0.031 * u),
            pt(0.091 * side, -0.067, 1.721),
            bun,
        ]

        def curl(t):
            return wave(path, t) + pt(
                0.009 * sin(t * 14 + j),
                0.007 * cos(t * 15 + j),
                0.007 * sin(t * 17 + j),
            )

        tube(
            curl,
            lambda t: 0.0039 + 0.0031 * sin(t * pi),
            rng.choice(wisps + reed[:2]),
            24,
        )
        tube(
            lambda t: curl(t) + pt(0.006 * side, 0.002, 0.004),
            0.0014,
            rng.choice(silver[:2] + wisps),
            25,
        )
    for j in range(12):
        a = rng.random()

        def wisp(t):
            return pt(
                0.031
                + side * (0.08 + 0.031 * a) * sin(t * 2.254)
                + 0.011 * sin(t * 21 + j),
                0.078 - 0.114 * t + 0.01 * sin(t * 14 + j),
                1.822 - 0.188 * t + 0.013 * cos(t * 16 + j),
            )

        tube(wisp, lambda t: 0.0026 - 0.00226 * t, rng.choice(wisps + silver[:2]), 28)
# Drooping outer eyelids, temple creases, smile lines running over
# a high cheekbone. Individual grey curls interrupt the lace edge.
for s in (-1, 1):
    p = face[33 if s < 0 else 263]
    for j in range(5):
        tube(
            lambda t: p
            + view
            @ pt(s * (0.003 + 0.017 * t), 0.001 - 0.017 * t, (-0.014 + 0.006 * j) * t),
            lambda t: 0.00068 - 0.00057 * t,
            shadow,
            13,
        )
    for j in range(14):
        u = j / 13
        line = [
            pt(0.008, 0.081, 1.805),
            pt(0.027 + s * 0.057, 0.091 - 0.031 * u, 1.784),
            pt(0.024 + s * 0.074, 0.076 - 0.027 * u, 1.747),
            pt(0.028 + s * 0.091, 0.063 - 0.021 * u, 1.721),
            pt(0.022 + s * 0.089, 0.014 - 0.047 * u, 1.682 - 0.049 * u),
        ]

        def curl(t):
            return wave(line, t) + pt(
                0.011 * sin(21 * t + j * 0.38),
                0.009 * cos(14 * t + j * 0.37),
                0.009 * sin(22 * t + j * 0.29),
            )

        tube(curl, lambda t: 0.0041 - 0.0039 * t, rng.choice(wisps), 32)
        tube(lambda t: curl(t) + Z * 0.004, 0.00077, rng.choice(silver), 31)
crease = material("Fine crease", (0.146, 0.063, 0.043))
for path in (
    [117, 118, 119, 120],
    [346, 347, 348, 349],
    [98, 165, 92, 186, 61],
    [327, 391, 322, 410, 291],
):
    tube(
        lambda t: wave([face[k] for k in path], t) + 0.00038 * (view @ toward),
        lambda t: 0.00014 + 0.00022 * sin(pi * t),
        crease,
        14,
    )
# Black felt rosettes on the crown circle a copper-wrapped plait.
for j in range(17):
    a = tau * j / 17
    p = pt(0.113 * cos(a), -0.044 + 0.116 * sin(a), 1.813 + 0.018 * sin(a))
    for k in range(5):
        b = tau * k / 5
        oval(
            p + pt(0.014 * cos(b), 0.011 * sin(b), 0.007 * cos(3 * b)),
            X * 0.014,
            Y * 0.015,
            Z * 0.017,
            jet if k % 2 else midnight,
            9,
        )
    bead(p + pt(0.023 * cos(a), 0.026 * sin(a), 0.009), 0.0061, brass)
for j in range(3):

    def plait(t):
        a = tau * t
        b = 11 * a + tau * j / 3
        r = 0.081 + 0.009 * cos(b)
        return bun + pt(r * cos(a), -0.049 + 0.012 * sin(b), r * sin(a))

    tube(plait, 0.011, jet if j else reed[2], 131)
    tube(lambda t: plait(t) - 0.01 * toward, 0.0016, passement, 131)
brush.bone = "Veil"


def lace(u, v):
    a = (u - 0.5) * (5.249 - 0.987 * v)
    r = 0.118 + 0.197 * v + 0.009 * cos(17 * a - 4 * v)
    return pt(
        r * sin(a),
        -0.838 * r * cos(a) - 0.025,
        1.821 - v * (0.476 - 0.179 * abs(2 * u - 1) + 0.014 * sin(32 * u)),
    )


for j in range(11):
    for s in (-1, 1):
        tube(
            lambda t: lace(t, (j + 0.52 + s * 0.51 * cos(32 * t * tau)) / 11),
            0.00104,
            jet,
            218,
        )
for j in range(33):
    u = j / 32
    for k in range(0, 11, 2):
        p = lace(u, k / 11)
        bead(p, 0.0049, jet)
    bead(lace(u, 1), 0.0054, brass if j % 5 == 0 else midnight)


def train(u, v):
    return lace(0.291 + 0.418 * u, v) + pt(
        0.018 * sin(23 * u), -0.031 - 0.011 * sin(21 * u + 7 * v), -0.073 * v
    )


patch("Ruched veil", train, 71, 39, rear, lambda u, v: (294 + 60 * u, 132 + 51 * v))
for i in (-1, 1):

    def ribbon(u, v):
        return train(0.477 + i * (0.051 + 0.183 * v + 0.074 * u), v) + pt(
            0, -0.021, 0.016
        )

    patch("Ribbon", ribbon, 12, 33, rear, lambda u, v: (314 + 7 * u, 95 + 54 * v))
    for j in range(7):
        bead(ribbon(0.5, 0.291 + 0.117 * j), 0.0041, brass)
    oval(ribbon(0.5, 1), 0.009 * X, 0.004 * Y, 0.018 * Z, passement)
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
    lambda t, v: (345 + 5 * sin(tau * v), 109 - 21 * t),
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
    return pt((0.963 * w + r) * cos(a), (0.946 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (354 + 13 * cos(tau * u), 186 - 38 * v),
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


# Trailing goldwork on the outer shawl and scalloped skirt panels.
def embroidery(fn, count, depth):
    tube(lambda t: fn(t, 1 - 0.023 * depth), 0.0025, jet, 54)
    tube(
        lambda t: fn(t, 1 - depth * (0.071 + 0.041 * cos(t * tau * count))),
        0.0017,
        passement,
        count * 9,
    )
    for j in range(count):
        u = (j + 0.5) / count
        p = fn(u, 1 - 0.103 * depth)
        q = fn(u, 1 - 0.224 * depth)
        tube(lambda t: p.lerp(q, t), 0.0013, passement, 7)
        for side in (-1, 1):
            r = fn(u + 0.314 * side / count, 1 - 0.207 * depth)
            tube(
                lambda t: p.lerp(r, t) + Z * 0.007 * sin(t * pi),
                lambda t: 0.0011 + 0.0023 * sin(t * pi),
                passement,
                6,
            )
        bead(q, 0.0032, brass)


for j in range(2):

    def neck(u, v):
        a = u * tau
        r = 0.061 + 0.019 * j + 0.031 * v + 0.006 * sin(9 * a + 3 * v)
        return pt(
            r * cos(a),
            r * sin(a) + 0.006,
            1.596 - 0.023 * j - 0.037 * v - 0.071 * sin(a) + 0.009 * cos(6 * a),
        )

    patch(
        "Collar",
        neck,
        61,
        11,
        rear,
        lambda u, v: (299 + 8 * cos(tau * u), 122 + 11 * v),
    )
    tube(lambda t: neck(t, 0.941), 0.0032, jet, 59)
brush.bone = "Mantle"
for k in range(3):

    def cape(u, v):
        a = (u - 0.5) * (6.369 - (1.668 + 0.23 * k) * v)
        r = (
            0.087
            + 0.018 * k
            + (0.209 - 0.01 * k) * v
            + 0.009 * cos(12 * a + 4 * v)
            + 0.007 * cos(21 * a - 4 * v)
            + 0.009 * sin(22 * v + 3 * a)
        )
        h = (
            0.181
            + 0.213 * (1 - k / 2)
            + (0.243 - 0.073 * k) * cos(a) ** 2
            + 0.043 * sin(3 * a)
            + 0.009 * cos(31 * a)
        )
        return pt(
            (r + 0.071 * v) * sin(a),
            -(r - 0.021 * v) * cos(a),
            1.621 - 0.012 * k - h * v - 0.136 * (u - 0.5) ** 2,
        )

    patch("Mantle", cape, 111, 38, rear, lambda u, v: (274 + 74 * u, 187 + 43 * v))
    embroidery(cape, 21, 0.931)
    tufts(lambda t: cape(t, 1), 68, 0.0014, [jet, reed[2], reed[1]])
    for i in (0, 1):
        tube(lambda t: cape(i, t), 0.0041, jet, 33)
brush.bone = "Spine"
for s in (-1, 1):

    def braid(t):
        return pt(
            s * 0.134 * (1 - t),
            0.086 + 0.136 * t + 0.029 * sin(pi * t),
            1.561 - 0.159 * t + 0.004 * sin(37 * t),
        )

    tube(braid, 0.0081, reed[2])
    tube(lambda t: braid(t) + toward * 0.008, 0.0021, passement, 31)
p = pt(0, 0.221, 1.41)
ring(p, X * 0.027, Z * 0.026, 0.0041, brass)
for j in range(8):
    a = tau * j / 8
    bead(p + pt(0.022 * cos(a), 0.007, 0.022 * sin(a)), 0.0053, gilt)
oval(p, X * 0.014, Y * 0.009, Z * 0.017, damask)
brush.bone = "Root"
oval(hip, 0.233 * X, 0.197 * Y, 0.193 * Z, jet, 24)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(3):

        def fold(u, v):
            a = tau * (j + 1.488 * (u - 0.5) + 0.058 * k + 0.043 * v) / 8
            r = (
                0.176
                + 0.028 * k
                + 0.153 * v
                + 0.016 * cos(17 * a + v)
                + 0.013 * cos(29 * a - 3 * v)
            )
            rise = 0.188 * max(0, -cos(a)) ** 4 if k == 2 else 0
            height = (
                0.935 - 0.093 * k + 0.028 * sin(4 * a + k) + 0.012 * cos(21 * a) - rise
            )
            return pt(r * sin(a), -1.012 * r * cos(a), 1.111 - v * height)

        x, y, l = [(286, 492, 57), (313, 417, 79), (266, 291, 98)][k]
        patch("Flounced silk", fold, 31, 31, rear, lambda u, v: (x + 31 * u, y + l * v))
        tufts(lambda t: fold(t, 1), 17, 0.0013, [jet, reed[1], claret])
        if k != 1:
            embroidery(fold, 6, 0.741)
        else:
            tube(lambda t: fold(t, 0.964), 0.0031, damask, 29)
brush.bone = "Apron"


def apron(u, v):
    a = 1.198 * (u - 0.5) + 0.152 + 0.036 * cos(v * 7)
    r = 0.216 + 0.191 * v + 0.017 * sin(26 * u + v) + 0.011 * cos(37 * u - 6 * v)
    return pt(
        r * sin(a), r * cos(a), 1.099 - v * (0.671 + 0.038 * u + 0.013 * cos(24 * u))
    )


patch("Printed linen", apron, 54, 39, front, lambda u, v: (365 + 36 * u, 391 + 106 * v))
tufts(lambda t: apron(t, 1), 54, 0.0014, [jet, hemp, reed[1]])
for s in (0, 1):
    tube(lambda t: apron(s, t), 0.0041, reed[2], 39)
embroidery(apron, 8, 0.691)
brush.bone = "Root"
for j in range(2):

    def belt(u, v):
        a = tau * u
        return pt(
            0.247 * sin(a),
            0.247 * cos(a),
            1.078 + 0.042 * j + 0.061 * v + 0.017 * sin(a * 2 + 1.318 * j),
        )

    patch(
        "Leather",
        belt,
        61,
        11,
        front,
        lambda u, v: (318 + 16 * cos(tau * u), 311 + 21 * v),
    )
    tube(lambda t: belt(t, 0.964), 0.0041, jet, 58)
    ring(belt(0.957, 0.5), 0.021 * X, 0.018 * Z, 0.0041, brass)
brush.bone = "Pouch"


def pouch(u, v):
    a = tau * u
    r = 0.109 + 0.014 * sin(v * pi) + 0.007 * cos(16 * a - 3 * v)
    return pocket + pt(
        0.893 * r * cos(a), r * sin(a), -0.104 + 0.209 * v + 0.012 * sin(5 * a)
    )


patch(
    "Map case",
    pouch,
    56,
    27,
    front,
    lambda u, v: (287 + 21 * cos(tau * u), 383 - 36 * v),
)
tube(lambda t: pouch(t, 1), 0.0061, reed[3], 56)
oval(pocket - Z * 0.08, 0.092 * X, 0.107 * Y, 0.071 * Z, reed[1], 18)
for i in (-1, 1):
    tube(lambda t: pouch(0.226 + 0.138 * i * t, 0.057 + 0.917 * t), 0.0041, oak, 17)
    for j in range(3):
        bead(pouch(0.235 + 0.119 * i, 0.235 + 0.287 * j), 0.0039, brass)
for j in range(3):
    p = pocket + pt(0.031 * (j - 1), 0.053 * cos(j * pi), 0.001)
    q = p + pt(0.041 * (j - 1), 0.061, 0.271 - 0.059 * j)
    patch(
        "Chart",
        arc(p, q, lambda u, v: 0.021 + 0.005 * j),
        22,
        24,
        front,
        lambda u, v: (281 + 6 * cos(v * tau), 331 - 37 * u),
    )
    ring(q, X * (0.021 + 0.005 * j), Y * (0.021 + 0.005 * j), 0.0031, hemp)
    ring(q, X * 0.013, Y * 0.013, 0.0027, cream)
brush.bone = "Spare"
p = pt(-0.111, 0.212, 1.104)
tube(lambda t: p + pt(-0.048 * t, 0.127 * t, -0.292 * t), 0.0061, reed[2])
for side in (-1, 1):
    ring(p + pt(0.022 * side, 0.057, -0.137), 0.018 * X, 0.032 * Z, 0.0034, brass)
    tube(
        lambda t: p
        + pt(0.022 * side * (1 - 2 * t), 0.057 + 0.037 * t, -0.169 - 0.119 * t),
        0.0049,
        brass,
    )
p += pt(-0.048, 0.127, -0.292)
oval(p, 0.057 * X, 0.056 * Y, 0.051 * Z, damask, 22)
for j in range(7):
    q = p + pt(0.014 * (j - 3), 0.014 * sin(j), 0.103 + 0.011 * cos(j))
    tube(lambda t: p.lerp(q, t), 0.0018, tin)
    bead(q, 0.0071, gilt)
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
    # when Yetta covers the pins.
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
        lambda u, v: (301 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (319 + 9 * sin(tau * u), 643 - 28 * v),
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
        lambda u, v: 0.081
        + 0.023 * sin(pi * u)
        + 0.008 * sin(tau * v * 8 + 14 * u)
        + 0.006 * cos(22 * u + 4 * tau * v),
        Y,
    )
    patch(
        "Jet", sleeve, 38, 47, rear, lambda u, v: (371 + 9 * cos(tau * v), 164 + 63 * u)
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (361 + 9 * cos(tau * v), 162 + 26 * t),
    )
    oval(a, 0.078 * X, 0.078 * Y, 0.071 * Z, jet, 17)
    brush.bone = "Forearm." + s
    oval(e, 0.081 * X, 0.086 * Y, 0.082 * Z, jet, 17)
    arm = arc(
        e,
        w,
        lambda u, v: 0.052
        - 0.024 * u
        + 0.009 * sin(pi * u)
        + 0.002 * cos(13 * u + tau * v * 4),
        Y,
    )
    brush.grid("Arm", arm, 31, 19, skin)
    for j in range(3):

        def cuff(u, v):
            return arc(
                e,
                w,
                lambda t, q: 0.071
                + 0.011 * j
                + 0.007 * sin(7 * q * tau + 9 * u)
                + 0.014 * u
                + 0.006 * sin(11 * q * tau - 16 * u),
                Y,
            )(0.018 + 0.868 * u - 0.197 * j, v)

        x, y = [(320, 244), (298, 237), (286, 212)][j]
        patch(
            "Lace cuff",
            cuff,
            21,
            58,
            front,
            lambda u, v: (x + 6 * cos(v * tau), y - 13 * u),
        )
        tube(lambda t: cuff(0.967, t), 0.0054, reed[1] if j else hemp, 52)
        tufts(
            lambda t: cuff(1, t),
            24,
            0.0012,
            [jet, claret, reed[2]] if j else [hemp, reed[4]],
        )
    brush.bone = "Hand." + s
    oval(w, X * 0.032, Y * 0.032, Z * 0.032, skin)
    tube(lambda t: w.lerp(h, t), lambda t: 0.029 + 0.005 * sin(pi * t), skin, 18)
    oval(h + pt(0.007 * side, 0, -0.009), 0.048 * X, 0.057 * Y, 0.023 * Z, skin, 21)
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        y = 0.034 - 0.022 * j
        points = [
            pt(0.007 * side, y, -0.01),
            pt(-0.024 * side, y, -0.023),
            pt(-0.061 * side, y + 0.006, -0.031),
            pt((-0.089 + 0.006 * j) * side, y + 0.008, -0.035),
            pt((-0.103 + 0.006 * j) * side, y + 0.008, -0.027),
        ]

        def finger(t):
            return h + wave(points, t)

        tube(
            finger, lambda t: 0.0107 - 0.0031 * t + 0.00081 * cos(8 * pi * t), skin, 23
        )
        bead(finger(1), 0.0076, skin)
        oval(finger(0.884) - Z * 0.007, X * 0.005, Y * 0.005, Z * 0.002, rose)
        for f in (0.311, 0.626):
            tube(
                lambda t: finger(f) - Z * 0.009 + toward * 0.011 * (t - 0.5),
                0.00068,
                shadow,
                6,
            )
    brush.bone = "Thumb." + s
    points = [
        pt(0.02 * side, 0.017, -0.008),
        pt(0.036 * side, 0.049, 0.007),
        pt(0.047 * side, 0.061, 0.032),
        pt(0.041 * side, 0.069, 0.057),
        pt(0.039 * side, 0.073, 0.074),
    ]
    tube(lambda t: h + wave(points, t), lambda t: 0.018 - 0.008 * t, skin, 19)
    bead(h + points[-1], 0.01, skin)
    oval(
        h + points[-1] + pt(0.007 * side, 0.006, 0),
        X * 0.004,
        Y * 0.004,
        Z * 0.006,
        rose,
    )
brush.bone = "Implement"


def soft(x):
    return (-1 if x < 0 else 1) * abs(x) ** 0.421


def cushion(u, v):
    a = tau * u
    z = cos(pi * v)
    r = max(0, sin(pi * v)) ** 0.831
    pleat = 0.009 * sin(31 * a + v * 3) * r + 0.005 * cos(48 * a - 4 * v)
    return pillow + pt(
        (0.213 + pleat) * r * soft(cos(a)),
        (0.168 + pleat) * r * soft(sin(a)),
        0.091 * z + 0.004 * r * cos(37 * a),
    )


patch(
    "Quilted damask",
    cushion,
    172,
    41,
    front,
    lambda u, v: (422 + 44 * soft(cos(tau * u)), 195 + 22 * v),
)
for i in (0, 1):
    tube(
        lambda t: cushion(t, 0.5 + 0.021 * sin(tau * 71 * t + pi * i)),
        0.0048,
        brass if i else passement,
        314,
    )
for j in range(21):
    u = j / 21
    tube(lambda t: cushion(u, t * 0.5), 0.0017, claret, 23)
    bead(cushion(u, 0.263), 0.0037, passement)
gems = [
    material("Enamel " + str(j), rgb)
    for j, rgb in enumerate(
        [
            (0.57, 0.071, 0.019),
            (0.057, 0.131, 0.167),
            (0.693, 0.362, 0.046),
            (0.421, 0.023, 0.042),
            (0.711, 0.521, 0.311),
        ]
    )
]
for m in gems:
    m.metallic = 0.32
    m.roughness = 0.224
for j in range(29):
    a = j * 2.39996
    r = sqrt((j + 0.21) / 29)
    p = pillow + pt(0.161 * r * cos(a), 0.124 * r * sin(a), 0.043)
    q = p + pt(0.056 * r * cos(a), 0.049 * r * sin(a), 0.121 + 0.069 * rng.random())
    tube(lambda t: p.lerp(q, t), 0.0024, tin, 8)
    bead(q, 0.0136, gems[j % len(gems)])
    bead(q - Z * 0.014, 0.0051, brass)
    bead(q + pt(-0.003, 0.009, 0.008), 0.0026, cream)
for i in range(4):
    brush.bone = f"Tassel.{i}"
    p = pillow + pt(0.216 * (1 if i % 2 else -1), 0.169 * (1 if i < 2 else -1), 0)
    tube(
        lambda t: p.lerp(cushion([0.375, 0.125, 0.625, 0.875][i], 0.5), t),
        0.0057,
        passement,
        7,
    )
    bead(p, 0.0093, gilt)
    oval(p - Z * 0.031, 0.013 * X, 0.013 * Y, 0.023 * Z, brass)
    for j in range(17):
        a = tau * j / 17
        tube(
            lambda t: p
            + pt(
                (0.009 + 0.013 * t) * sin(a) + 0.004 * sin(8 * t + j),
                (0.009 + 0.014 * t) * cos(a),
                -0.044 - (0.082 + 0.014 * sin(j)) * t,
            ),
            lambda t: 0.0042 - 0.0021 * t,
            gilt if j % 3 else passement,
            10,
        )
# Points of enamel light trace the traveller's path. The pins remain
# seated in the tufted top as each corresponding colour lifts away.
glow = []
for stone in gems:
    m = stone.copy()
    m.name = "Waylight"
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = stone.diffuse_color
    bsdf.inputs["Emission Color"].default_value = stone.diffuse_color
    bsdf.inputs["Emission Strength"].default_value = 2.163
    glow.append(m)
for j in range(13):
    brush.bone = f"Light.{j}"
    m = glow[j % 5]
    bead(pillow, 0.018, m)
    ring(pillow, 0.029 * X, 0.029 * Z, 0.0021, gilt, 16)
    for s in (-1, 1):
        tube(
            lambda t: pillow + pt(0.047 * s * t, 0, 0),
            lambda t: 0.007 - 0.006 * t,
            m,
            7,
        )
        tube(
            lambda t: pillow + pt(0, 0, 0.047 * s * t),
            lambda t: 0.007 - 0.006 * t,
            m,
            7,
        )
finish(body, rig, None)
# Gather the heavy skirt as the knees bend. Sample only its hem vertices
# so the lowest thread stays above the floor during the recovery.
hem = {f"Rear drape.{j}": [] for j in range(8)}
for v in body.data.vertices:
    if v.co.z > 0.353 or not v.groups:
        continue
    group = body.vertex_groups[v.groups[0].group].name
    if group in hem:
        hem[group].append(v.co.copy() - rig.data.bones[group].head_local)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    heel = stride**2
    breath = float(name == "Idle") * sin(2 * p)
    # Mark home, follow an imaginary route with her gaze, then pick
    # out the place her visitor means to reach.
    home = beat("Idle", 0.023, 0.182, 0.259, 0.461)
    follow = beat("Idle", 0.194, 0.437, 0.527, 0.684)
    arrive = beat("Idle", 0.466, 0.676, 0.798, 0.989)
    # Lay the pins broadside, gather the lights to the central pin,
    # then tip the cushion forward into the rising arc of the spell.
    dip = beat("Attack", 0.013, 0.114, 0.162, 0.312)
    charge = beat("Attack", 0.074, 0.264, 0.301, 0.481)
    brace = beat("Attack", 0.199, 0.381, 0.407, 0.576)
    plant = beat("Attack", 0.229, 0.447, 0.643, 0.914)
    step = beat("Attack", 0.229, 0.306, 0.369, 0.447) + beat(
        "Attack", 0.643, 0.704, 0.817, 0.914
    )
    thrust = beat("Attack", 0.317, 0.484, 0.536, 0.739)
    flash = beat("Attack", 0.419, 33 / 64, 33 / 64, 0.614)
    flare = beat("Attack", 0.516, 0.619, 0.688, 0.843)
    recoil = beat("Attack", 0.673, 0.783, 0.836, 0.974)
    strike = beat("Hit", 0, 0.153, 0.241, 0.453)
    rescue = beat("Hit", 0.123, 0.331, 0.442, 0.631)
    cover = beat("Hit", 0.382, 0.6, 0.746, 0.993)
    # Lift the home lights into a little constellation overhead.
    mark = beat("Victory", 0.027, 0.248, 0.352, 0.527)
    raise_up = beat("Victory", 0.237, 0.618)
    read = beat("Victory", 0.511, 0.731, 0.819, 0.978)
    honor = beat("Victory", 0.773, 0.983)
    # Protect the pins against her chest, then lower them in offering.
    hug = beat("Yield", 0.037, 0.334, 0.387, 0.739)
    sink = beat("Yield", 0.179, 0.753)
    bow = beat("Yield", 0.477, 0.978)
    shift = pt(
        0.041 * stride
        - 0.067 * home
        + 0.064 * follow
        + 0.066 * arrive
        + 0.067 * dip
        - 0.114 * charge
        + 0.058 * brace
        - 0.076 * plant
        + 0.047 * thrust
        + 0.049 * flash
        + 0.104 * flare
        - 0.124 * recoil
        - 0.121 * strike
        + 0.107 * rescue
        - 0.087 * cover
        + 0.069 * mark
        - 0.077 * raise_up
        + 0.113 * read
        + 0.084 * honor
        + 0.088 * hug
        - 0.123 * sink
        + 0.068 * bow,
        0.022 * heel
        + 0.043 * home
        - 0.036 * follow
        + 0.057 * arrive
        + 0.047 * dip
        - 0.097 * charge
        + 0.03 * brace
        + 0.141 * plant
        + 0.112 * thrust
        + 0.034 * flash
        - 0.063 * flare
        - 0.038 * recoil
        - 0.079 * strike
        + 0.068 * rescue
        - 0.034 * cover
        + 0.062 * mark
        - 0.043 * raise_up
        + 0.046 * read
        + 0.064 * honor
        - 0.057 * hug
        - 0.041 * sink
        + 0.123 * bow,
        0.007 * breath
        - 0.032 * heel
        - 0.037 * home
        + 0.011 * follow
        - 0.026 * arrive
        - 0.059 * dip
        - 0.049 * charge
        + 0.016 * brace
        - 0.061 * plant
        - 0.041 * thrust
        - 0.024 * flash
        - 0.039 * flare
        - 0.038 * recoil
        - 0.04 * strike
        - 0.068 * rescue
        - 0.037 * cover
        - 0.049 * mark
        - 0.024 * raise_up
        + 0.017 * read
        - 0.018 * honor
        - 0.074 * hug
        - 0.177 * sink
        - 0.044 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.164 * stride
        - 0.287 * home
        + 0.229 * follow
        + 0.266 * arrive
        + 0.233 * dip
        - 0.618 * charge
        + 0.116 * brace
        - 0.218 * plant
        + 0.179 * thrust
        + 0.142 * flash
        + 0.632 * flare
        - 0.164 * recoil
        - 0.491 * strike
        + 0.41 * rescue
        - 0.334 * cover
        + 0.329 * mark
        - 0.267 * raise_up
        + 0.344 * read
        + 0.28 * honor
        + 0.381 * hug
        - 0.396 * sink
        + 0.27 * bow
    )
    pitch = (
        0.026 * breath
        + 0.066 * heel
        + 0.131 * home
        - 0.138 * follow
        + 0.119 * arrive
        + 0.192 * dip
        - 0.167 * charge
        - 0.117 * brace
        + 0.317 * thrust
        + 0.148 * flash
        - 0.169 * flare
        + 0.147 * recoil
        - 0.238 * strike
        + 0.213 * rescue
        + 0.147 * cover
        + 0.191 * mark
        - 0.167 * raise_up
        - 0.14 * read
        + 0.147 * honor
        + 0.179 * hug
        + 0.201 * sink
        + 0.216 * bow
    )
    lean = (
        0.046 * stride
        - 0.126 * home
        + 0.137 * follow
        + 0.117 * arrive
        + 0.161 * dip
        - 0.183 * charge
        + 0.127 * brace
        + 0.166 * thrust
        - 0.137 * flash
        + 0.191 * flare
        - 0.164 * recoil
        - 0.246 * strike
        + 0.197 * rescue
        - 0.137 * cover
        + 0.14 * mark
        - 0.14 * raise_up
        + 0.191 * read
        + 0.116 * honor
        + 0.187 * hug
        - 0.148 * sink
        + 0.137 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.67 * yaw
            - 0.236 * walk
            - 0.554 * home
            + 0.319 * follow
            + 0.476 * arrive
            - 0.313 * dip
            - 0.557 * charge
            - 0.33 * brace
            - 0.191 * thrust
            - 0.206 * flash
            - 0.261 * flare
            - 0.37 * recoil
            - 0.314 * strike
            + 0.263 * rescue
            - 0.119 * cover
            + 0.176 * mark
            - 0.373 * raise_up
            + 0.311 * read
            - 0.291 * honor
            - 0.671 * hug
            - 0.214 * sink
            - 0.179 * bow,
        )
        @ Q(
            X,
            -0.394 * pitch
            + 0.14 * walk
            + 0.549 * home
            - 0.121 * follow
            + 0.467 * arrive
            + 0.531 * dip
            + 0.316 * charge
            - 0.111 * brace
            + 0.261 * thrust
            + 0.119 * flash
            - 0.213 * flare
            + 0.316 * recoil
            - 0.221 * strike
            + 0.493 * rescue
            + 0.31 * cover
            + 0.519 * mark
            - 0.189 * raise_up
            - 0.217 * read
            + 0.367 * honor
            + 0.471 * hug
            + 0.313 * sink
            + 0.291 * bow,
        )
        @ Q(
            Y,
            -0.47 * lean
            - 0.174 * home
            + 0.119 * arrive
            - 0.147 * charge
            + 0.134 * thrust
            - 0.146 * flare
            + 0.13 * strike
            + 0.161 * read
            - 0.111 * bow,
        ),
    )
    drift = (
        0.029 * breath
        + 0.213 * stride
        - 0.153 * home
        + 0.127 * follow
        + 0.187 * arrive
        + 0.183 * dip
        - 0.279 * charge
        + 0.159 * brace
        + 0.341 * thrust
        - 0.171 * flash
        + 0.239 * flare
        - 0.197 * recoil
        - 0.253 * strike
        + 0.224 * rescue
        - 0.181 * cover
        + 0.17 * mark
        - 0.19 * raise_up
        + 0.176 * read
        + 0.117 * honor
        + 0.179 * hug
        - 0.249 * sink
        + 0.17 * bow
    )
    lift = trail = 0
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.417 * plant, 0.069 * step) if s == "-1" else V())
            - shift
        )
        # Keep both links at their cut length through the crouch.
        axis = (dest - a).normalized()
        pole = toward + X * int(s) * (0.127 + 0.29 * sink)
        plane = (pole - axis * axis.dot(pole)).normalized()
        half = (dest - a).length * 0.5
        knee = (dest + a) * 0.5 + plane * sqrt(
            max(0.000069, (k - a).length_squared - half**2)
        )
        # Fold the overdress over the solved kneecap and swing the
        # train clear of the trailing heel. All coordinates are relative
        # to the shifted root, including the reduction in skirt height.
        from math import atan2

        lift = max(lift, atan2(knee.dot(toward) - 0.119, 1.088 - knee.z) + 0.041)
        trail = max(
            trail,
            atan2(-knee.dot(toward) - 0.119, 1.088 - knee.z) + 0.039,
            atan2(-dest.dot(toward) - 0.238, 1.088 - dest.z),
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
            0.137 * stride * sin(a)
            + 0.16 * drift
            - 0.209 * plant
            - 0.113 * thrust
            - 0.127 * sink
            + 0.17 * cos(a) * sink
        )
        if j in (3, 4, 5):
            swing = min(swing, -lift)
        elif j in (7, 0, 1):
            swing = max(swing, trail)
        else:
            swing = 0.41 * (trail - lift) + 0.076 * stride * sin(a)
        q = Q(X, swing) @ Q(
            Y,
            -0.041 * stride
            - sin(a)
            * (
                0.069 * heel
                + 0.11 * charge
                + 0.153 * plant
                + 0.136 * rescue
                + 0.157 * sink
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.012 - height))
    key(
        "Apron",
        Q(
            X,
            min(
                -lift - 0.046,
                -0.096 + 0.163 * drift - 0.117 * heel - 0.327 * plant - 0.214 * sink,
            ),
        )
        @ Q(Y, 0.121 * yaw),
    )
    key(
        "Veil",
        Q(
            X,
            max(
                -0.367,
                0.103
                + 0.129 * drift
                + 0.14 * heel
                + 0.066 * plant
                - 0.687 * pitch
                - 0.227 * home
                - 0.183 * arrive
                - 0.267 * dip
                - 0.184 * rescue
                - 0.167 * cover
                - 0.198 * mark
                - 0.227 * hug
                - 0.179 * sink
                - 0.163 * bow,
            ),
        )
        @ Q(Z, -0.319 * yaw),
    )
    key(
        "Mantle",
        Q(X, 0.139 * drift + 0.057 * heel + 0.093 * plant) @ Q(Y, -0.117 * lean),
    )
    key(
        "Pouch",
        Q(X, -0.171 + 0.519 * drift - 0.153 * heel - 0.273 * plant - 0.211 * sink)
        @ Q(Y, 0.361 + 0.317 * yaw + 0.19 * sink),
    )
    key(
        "Spare",
        Q(X, -0.296 - 0.514 * drift - 0.181 * heel - 0.394 * plant - 0.28 * sink)
        @ Q(Y, 0.137 + 0.247 * drift),
    )
    orient = (
        Q(
            Z,
            0.133 * stride
            - 0.317 * home
            + 0.231 * follow
            + 0.294 * arrive
            + 0.131 * dip
            - 0.586 * charge
            + 0.231 * brace
            - 0.083 * thrust
            + 0.346 * flare
            - 0.361 * recoil
            - 0.417 * strike
            + 0.197 * rescue
            - 0.133 * cover
            + 0.347 * mark
            - 0.164 * raise_up
            + 0.361 * read
            + 0.11 * honor
            - 0.376 * hug
            + 0.167 * sink
            - 0.284 * bow,
        )
        @ Q(
            X,
            -0.043 * stride
            - 0.286 * home
            + 0.193 * follow
            - 0.267 * arrive
            + 0.143 * dip
            - 0.389 * charge
            - 0.296 * brace
            + 0.947 * thrust
            + 0.248 * flash
            + 0.216 * flare
            - 0.243 * recoil
            + 0.387 * strike
            - 0.416 * rescue
            - 0.166 * cover
            - 0.319 * mark
            - 0.157 * raise_up
            - 0.194 * read
            + 0.323 * honor
            - 0.443 * hug
            + 0.173 * sink
            - 0.229 * bow,
        )
        @ Q(
            Y,
            0.089 * stride
            - 0.24 * home
            + 0.17 * follow
            + 0.27 * arrive
            + 0.196 * dip
            - 0.311 * charge
            + 0.259 * brace
            - 0.22 * thrust
            + 0.19 * flash
            + 0.33 * flare
            - 0.131 * recoil
            - 0.364 * strike
            + 0.294 * rescue
            - 0.18 * cover
            + 0.257 * mark
            - 0.193 * raise_up
            + 0.144 * read
            + 0.11 * honor
            + 0.291 * hug
            - 0.191 * sink
            + 0.214 * bow,
        )
    )
    goal = pillow + pt(
        0.037 * stride
        - 0.123 * home
        + 0.093 * follow
        + 0.131 * arrive
        + 0.066 * dip
        - 0.316 * charge
        + 0.086 * brace
        - 0.059 * thrust
        - 0.046 * flash
        + 0.19 * flare
        - 0.141 * recoil
        - 0.261 * strike
        + 0.147 * rescue
        - 0.11 * cover
        + 0.119 * mark
        - 0.174 * raise_up
        + 0.234 * read
        + 0.084 * honor
        + 0.143 * hug
        - 0.144 * sink
        + 0.011 * bow,
        0.037 * heel
        + 0.046 * home
        + 0.029 * follow
        + 0.047 * arrive
        + 0.076 * dip
        - 0.083 * charge
        + 0.073 * brace
        + 0.289 * thrust
        + 0.131 * flash
        + 0.034 * flare
        + 0.031 * recoil
        + 0.048 * strike
        + 0.119 * rescue
        + 0.096 * cover
        + 0.081 * mark
        + 0.067 * raise_up
        + 0.044 * read
        + 0.103 * honor
        - 0.037 * hug
        + 0.113 * sink
        + 0.177 * bow,
        0.013 * breath
        + 0.041 * heel
        + 0.113 * home
        + 0.171 * follow
        + 0.067 * arrive
        - 0.113 * dip
        + 0.134 * charge
        + 0.231 * brace
        + 0.121 * thrust
        + 0.053 * flash
        + 0.241 * flare
        + 0.059 * recoil
        + 0.171 * strike
        + 0.266 * rescue
        + 0.136 * cover
        + 0.126 * mark
        + 0.458 * raise_up
        + 0.167 * read
        - 0.169 * honor
        + 0.226 * hug
        - 0.093 * sink
        - 0.103 * bow,
    )
    # Solve both wrists on one plane. Clamp against each arm in
    # turn before committing either hand to the final pose.
    for _ in range(18):
        for s, (a, e, w, h) in arms.items():
            delta = goal + orient @ (w - pillow) - (hip + spine @ (a - hip))
            excess = delta.length - (e - a).length - (w - e).length + 0.001
            if excess > 0:
                goal -= delta.normalized() * excess
    for s, (a, e, w, h) in arms.items():
        target = hip + spine.inverted() @ (goal + orient @ (w - pillow) - hip)
        wrist = spine.inverted() @ orient
        guide = pt(0.647 * int(s), -0.193, -0.719)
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
            key(d + "." + s, Q(Y, int(s) * drift * (0.136 + 0.016 * j)))
        key("Thumb." + s, Q(Z, int(s) * drift * 0.191))
    key("Implement")
    for j in range(4):
        flap = beat(
            "Attack",
            0.242 + 0.02 * j,
            0.446 + 0.024 * j,
            0.518 + 0.021 * j,
            0.731 + 0.029 * j,
        )
        cloth = Q(
            X,
            0.216 * stride
            + 0.614 * drift
            + 0.867 * flap
            - 0.314 * flare
            - 0.343 * strike
            + 0.229 * rescue
            - 0.191 * raise_up,
        ) @ Q(Y, 0.341 * yaw + 0.311 * drift + 0.091 * (1 if j % 2 else -1))
        key(f"Tassel.{j}", orient.inverted() @ cloth)
    for j in range(13):
        a = j * 2.39996
        radius = 0.051 * (j % 4)
        approach = beat(
            "Attack",
            0.196 + 0.007 * j,
            0.324 + 0.006 * j,
            0.554 + 0.004 * j,
            0.771 + 0.007 * j,
        )
        release = beat(
            "Attack",
            0.334 + 0.004 * j,
            33 / 64 + 0.002 * j,
            0.531 + 0.006 * j,
            0.739 + 0.006 * j,
        )
        chart = beat(
            "Victory",
            0.287 + 0.016 * j,
            0.578 + 0.014 * j,
            0.761 + 0.008 * j,
            0.886 + 0.007 * j,
        )
        pin = pt(0.139 * cos(a), 0.103 * sin(a), 0.247) * approach
        end = pt(radius * cos(a), 1.627 - 0.021 * (j % 4), 1.249 + radius * sin(a))
        display = pt(0.346 * cos(a), 0.141 * sin(a), 0.441 + 0.191 * sin(a))
        # The leading star maps home. The other coloured points
        # arrive in its wake, then settle back into the pincushion.
        offset = (
            pin.lerp(orient.inverted() @ (end - goal - shift), release)
            + chart * display
        )
        key(f"Light.{j}", orient.inverted() @ Q(Y, tau * (chart + release)), offset)


bake(rig, (108, 38, 64, 20, 80, 62), pose)
