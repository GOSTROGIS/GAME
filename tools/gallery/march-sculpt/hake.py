"""Enna Hake, quayside midwife. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 31244
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Quayside midwife")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1606)
front = paint("Quayside", folder / "march-concepts/enna_hake.webp")
rear = paint("Harbour", folder / "march-back-paintings/enna_hake-rear.webp")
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
    material("Wisps " + str(i), (0.026 * k, 0.018 * k, 0.012 * k))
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

leather = material("Waxed calf", (0.092, 0.048, 0.026))
leather.roughness = 0.342
leather.metallic = 0.197
plum = material("Heather", (0.093, 0.044, 0.053))
lace = material("Mauve wool", (0.161, 0.077, 0.074))
ashblue = material("Midnight", (0.021, 0.028, 0.042))
arms = {
    "-1": (
        pt(-0.186, 0.012, 1.46),
        pt(-0.318, 0.097, 1.228),
        pt(-0.377, 0.192, 0.989),
        pt(-0.393, 0.22, 0.915),
    ),
    "1": (
        pt(0.191, 0.013, 1.458),
        pt(0.338, 0.116, 1.231),
        pt(0.151, 0.264, 1.216),
        pt(0.083, 0.266, 1.198),
    ),
}
handles = {"-1": X, "1": Z}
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
satchel = hand - Z * 0.274
place("Implement", hand, hand - Z * 0.134, "Hand.-1")
place("Satchel", hand - Z * 0.134, satchel - Z * 0.136, "Implement")
place("Flap", satchel + pt(0, 0.078, 0.131), satchel + pt(0, 0.116, -0.031), "Satchel")
place("Shears", pt(0.132, 0.186, 1.089), pt(0.131, 0.223, 0.819), "Root")
place("Head tie", pt(0.039, -0.119, 1.713), pt(0.192, -0.146, 1.551), "Head")
place("Shawl", pt(0.002, -0.113, 1.573), pt(0.006, -0.198, 1.277), "Spine")
place("Fringe", pt(0.006, -0.198, 1.277), pt(0.006, -0.244, 0.782), "Shawl")
place("Apron", pt(0.031, 0.199, 1.12), pt(0.042, 0.288, 0.516), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.211 * sin(a), -0.199 * cos(a), 1.088)
    place(f"Rear drape.{j}", p, p - Z * 0.74, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw toward the quay.
view = Q(Z, 0.36) @ Q(Y, 0.012) @ Q(X, -0.143)
origin = pivot + pt(0.016, 0.08, 0.019)


# Enna Hake watches the harbour through slightly hooded lids.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    white = bpy.data.materials["Warm sclera"]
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
            (0.00334, 0.00056, lash),
            (0.00089, 0.00076, light),
        ]:

            def disk(u, v):
                x = (
                    gaze
                    - 0.019 * s
                    + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                )
                z = r * v * sin(tau * u) + (0.00239 if mat == light else 0.00048)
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
    "enna_hake",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.413,
    False,
    0.554,
    0.00395,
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
    target = V((344 + 9 * q, 660 - 62 - 6 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((351 + 8 * u, 660 - 32)), v)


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
        return painted(src.lerp(V((341 + 4 * v, 660 - 55 - 3 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.087 * s, 0.01 - 0.017 * s, -0.011)
    for j in range(15):
        p = ear + pt(0.001 * s, 0.058 - 0.061 * j / 14, 0.064)
        q = ear + pt(
            -0.005 * s, 0.044 - 0.028 * j / 14, -0.013 - 0.012 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.007 * sin(t * pi) + 0.004 * cos(12 * t + j)),
                0.009 * sin(t * 8 + j * 0.42),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0019 - 0.0014 * t,
            rng.choice(wisps + reed[:2]),
            14,
        )

    # Rim and concha are visible edge-on over the cheek in profile.
    ring(ear + X * s * 0.012, Y * 0.015, Z * 0.024, 0.0031, skin)
    oval(ear + X * s * 0.013, 0.002 * X, 0.011 * Y, 0.019 * Z, shadow)
    ring(ear + X * s * 0.015, Y * 0.008, Z * 0.014, 0.0022, skin)
    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)
    ring(ear + toward * 0.008 - Z * 0.024, 0.008 * X, 0.012 * Z, 0.0013, brass)
    bead(ear + pt(0, 0.008, -0.037), 0.0047, pearl)
for indices in [(107, 66, 105, 63, 70), (336, 296, 334, 293, 300)]:
    for j in range(8):

        def brow(t):
            return V(at(t, [face[i] for i in indices])) + pt(
                0.0015 * j * t,
                0.004 + 0.001 * sin(6 * t + j),
                0.00062 * j - 0.002 + 0.003 * sin(4 * t + j * 0.17),
            )

        tube(brow, lambda t: 0.00135 * sin(pi * t) ** 2 + 0.00031, wisps[j % 3], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00135, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00111, shadow),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.0009,
        lambda t: 0.00024 + r * sin(pi * t),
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
brush.bone = "Head"


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


# The crown cloth sits behind a receding, silvered part.
cap = pt(-0.009, -0.017, 1.735)
oval(cap, 0.102 * X, 0.104 * Y, 0.101 * Z, wisps[1], 28)
bun = pt(-0.047, -0.108, 1.693)
oval(bun, 0.054 * X, 0.058 * Y, 0.063 * Z, wisps[1], 23)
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
for s in (-1, 1):
    for j in range(9):
        u = j / 8
        line = [
            pt(0.031 + s * 0.051, 0.059, 1.789),
            pt(0.021 + s * 0.077, 0.076 - 0.031 * u, 1.75),
            pt(0.019 + s * 0.085, 0.041 - 0.021 * u, 1.722),
            pt(0.017 + s * 0.088, 0.052 - 0.04 * u, 1.685),
            pt(0.02 + s * 0.083, 0.046 - 0.058 * u, 1.655 - 0.027 * u),
        ]
        tube(
            lambda t: wave(line, t)
            + pt(
                0.005 * cos(13 * t + j),
                0.006 * sin(17 * t + j),
                0.007 * cos(18 * t + j),
            ),
            lambda t: 0.0036 - 0.0033 * t,
            rng.choice(wisps + silver[:2]),
            22,
        )


def scarf(u, v):
    a = u * tau
    b = v * (1.334 - 0.679 * sin(a) - 0.207 * cos(a) + 0.021 * cos(7 * a))
    r = 0.132 + 0.005 * cos(9 * a - 6 * b) + 0.005 * sin(17 * a + b)
    return cap + pt(
        r * cos(a) * sin(b), r * sin(a) * sin(b) - 0.031, 0.138 * cos(b) - 0.004
    )


patch(
    "Indigo cloth",
    scarf,
    79,
    31,
    rear,
    lambda u, v: (326 + 24 * cos(tau * u), 19 + 23 * v),
)
for v in (0.747, 0.873, 0.971):
    tube(lambda t: scarf(t, v), 0.0031, indigo, 74)
for j in range(17):
    p = scarf(j / 17, 0.821)
    bead(p, 0.0037, reed[3])
brush.bone = "Head tie"
for i in (-1, 1):

    def end(u, v):
        return pt(
            0.027 + 0.059 * (u - 0.5) + 0.091 * v + 0.061 * i * v,
            -0.121 - 0.078 * v + 0.021 * sin(8 * u + v),
            1.727 - v * (0.191 + 0.028 * cos(11 * u) + 0.043 * i),
        )

    patch("Knotted tails", end, 18, 27, rear, lambda u, v: (363 + 13 * u, 96 + 41 * v))
    tube(lambda t: end(t, 0.979), 0.0041, indigo, 19)
ring(pt(0.033, -0.137, 1.711), X * 0.032, Z * 0.026, 0.015, indigo, 23)
brush.bone = "Head"
for side in (-1, 1):
    p = face[33 if side < 0 else 263]
    for j in range(3):
        tube(
            lambda t: p
            + view
            @ pt(
                side * (0.003 + 0.016 * t), 0.0019 - 0.014 * t, (-0.012 + 0.008 * j) * t
            ),
            lambda t: 0.00061 - 0.00052 * t,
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
        lambda t: wave([face[k] for k in pts], t) + view @ toward * 0.00071,
        lambda t: 0.00018 + 0.00023 * sin(pi * t),
        shadow,
        13,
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
    lambda t, v: (351 + 4 * sin(tau * v), 95 - 17 * t),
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
    lambda u, v: (378 + 9 * cos(tau * u), 192 - 47 * v),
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


for j in range(3):

    def neck(u, v):
        a = u * tau
        r = 0.07 + 0.022 * j + 0.036 * v + 0.007 * sin(9 * a + 3 * v)
        return pt(
            r * cos(a),
            r * sin(a) + 0.006,
            1.585 - 0.018 * j - 0.027 * v - 0.066 * sin(a) + 0.009 * cos(6 * a),
        )

    patch(
        "Collar",
        neck,
        61,
        11,
        rear,
        lambda u, v: (316 + 13 * cos(tau * u), 107 + 6 * v),
    )
    tube(lambda t: neck(t, 0.932), 0.0043, plum, 62)
# The dark wrap opens over an ivory gathered front. Pin the lining
# into the two turned-out lapels where they meet the throat.
for s in (-1, 1):

    def lapel(u, v):
        return bodice(
            0.25 + s * (0.012 + 0.134 * (1 - v) + 0.058 * u), 0.943 - 0.712 * v
        ) + pt(0, 0.014 + 0.008 * u, 0.011 * (1 - v))

    patch(
        "Turned edges", lapel, 18, 36, front, lambda u, v: (310 + 13 * u, 184 + 24 * v)
    )
    for u in (0.017, 0.996):
        tube(lambda t: lapel(u, t), 0.0041, ashblue, 35)
    for k in range(5):
        bead(lapel(0.72, 0.117 + 0.163 * k), 0.0031, straw)


def pleat(u, v):
    return bodice(0.25 + (0.237 - 0.132 * v) * (u - 0.5), 0.896 - 0.763 * v) + pt(
        0, 0.01 + 0.005 * cos(27 * u + v), 0.003
    )


patch("Linen", pleat, 31, 27, front, lambda u, v: (373 + 16 * u, 142 + 23 * v))
tube(lambda t: pleat(t, 0.162 + 0.144 * sin(pi * t)), 0.0034, hemp, 37)
bead(pleat(0.5, 0.317), 0.011, brass)


# Hooked lace, knotted between rows. The lowest row continues to a
# triangular point in back which swings apart from the dress.
def shawl(u, v):
    a = (u - 0.5) * (4.761 - 0.491 * v)
    r = 0.109 + 0.163 * v + 0.004 * sin(14 * a + 6 * v) + 0.006 * cos(16 * a - 5 * v)
    return pt(
        (r + 0.062 * v) * sin(a),
        -(r - 0.044 * v) * cos(a) + 0.019 * sin(a) ** 2,
        1.595
        - 0.216 * v
        - 0.054 * v * cos(2 * a)
        - 0.077 * (u - 0.5) ** 2
        - 0.022 * v * sin(a) ** 2,
    )


brush.bone = "Shawl"
patch("Wool", shawl, 89, 26, rear, lambda u, v: (302 + 41 * u, 113 + 27 * v))
for j in range(6):
    tube(
        lambda t: shawl(t, 0.119 + 0.161 * j + 0.012 * sin(t * 57 + j)),
        0.004,
        rng.choice([plum, lace]),
        88,
    )
for side in (0, 1):
    for j in range(2):
        tube(
            lambda t: shawl(0.013 * j if not side else 1 - 0.013 * j, t),
            0.006,
            lace,
            29,
        )


def web(u, v):
    return shawl(u, 0.976) + pt(
        0.019 * v * sin((u - 0.5) * 5),
        -0.146 * v * cos((u - 0.5) * 5),
        -v * (0.091 + 0.298 * (1 - abs(2 * u - 1)) ** 3),
    )


for j in range(4):
    for side in (-1, 1):

        def crochet(t):
            return web(t, (j + 0.531 + 0.524 * side * cos(29 * t * tau)) / 4)

        tube(crochet, 0.0029, lace if j % 2 else plum, 261)
    if j == 0:
        brush.bone = "Fringe"
for j in range(30):
    u = j / 29
    for k in range(4):
        bead(web(u, (k + 0.5) / 4), 0.0042, plum)
    length = rng.uniform(0.041, 0.144) + 0.09 * sin(u * pi) ** 9
    for side in (-1, 1):

        def twist(t):
            return web(u, 1) + pt(
                0.004 * side * sin(14 * t + j) + 0.007 * sin(7 * t),
                0.003 * side * cos(14 * t + j) - 0.044 * t,
                -length * t,
            )

        tube(twist, lambda t: 0.0034 - 0.0026 * t, plum if j % 3 else lace, 17)
    bead(twist(0.582), 0.0049, lace)
for side in (-1, 1):
    p = shawl(0 if side < 0 else 1, 0.672)
    ring(p, 0.022 * X, 0.021 * Z, 0.005, plum)
    for j in range(4):
        tube(
            lambda t: p
            + pt(
                0.011 * sin(t * 7 + j) + 0.079 * side * t,
                0.091 * t + 0.014 * cos(t * 9 + j),
                -(0.153 + 0.022 * j) * t,
            ),
            0.0031,
            plum,
            18,
        )
brush.bone = "Root"
oval(hip, 0.208 * X, 0.174 * Y, 0.143 * Z, ashblue, 24)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(3):

        def fold(u, v):
            a = tau * (j + 1.273 * (u - 0.5) + 0.063 * k + 0.047 * v) / 8
            r = (
                0.169
                + 0.023 * k
                + 0.156 * v
                + 0.016 * cos(18 * a + v)
                + 0.013 * cos(32 * a - 3 * v)
            )
            rise = 0.177 * max(0, cos(a)) ** 5 if k == 2 else 0
            height = (
                0.86 - 0.048 * k + 0.026 * sin(4 * a + k) + 0.011 * cos(21 * a) - rise
            )
            return pt(r * sin(a), -0.944 * r * cos(a), 1.132 - v * height)

        x, y, l = [(309, 531, 32), (294, 456, 48), (313, 264, 173)][k]
        patch(
            "Quilted underskirt" if k < 2 else "Indigo print",
            fold,
            33,
            31,
            rear,
            lambda u, v: (x + 41 * u, y + l * v),
        )
        tufts(
            lambda t: fold(t, 1),
            13,
            0.0011,
            [reed[1], hemp] if k < 2 else [ashblue, indigo, oak],
        )
        tube(
            lambda t: fold(t, 0.983),
            0.0031,
            reed[1] if k == 0 else hemp if k == 1 else ashblue,
            31,
        )
        if k == 1:
            tube(lambda t: fold(t, 0.981 + 0.011 * sin(tau * 11 * t)), 0.0021, hemp, 63)
    if j == 7:
        patch(
            "Darn",
            lambda u, v: fold(0.281 + 0.318 * u, 0.537 + 0.191 * v) - Y * (-0.009),
            14,
            17,
            rear,
            lambda u, v: (253 + 13 * u, 383 + 41 * v),
        )
brush.bone = "Apron"


def apron(u, v):
    a = 1.758 * (u - 0.5) + 0.091 + 0.033 * cos(v * 8)
    r = 0.209 + 0.157 * v + 0.013 * sin(28 * u - 2 * v) + 0.016 * cos(34 * u + v * 3)
    return pt(
        r * sin(a),
        r * cos(a),
        1.121
        - v * (0.548 + 0.024 * cos(4 * a) + 0.017 * sin(8 * a) + 0.011 * cos(39 * a)),
    )


patch(
    "Bleached muslin", apron, 66, 46, front, lambda u, v: (379 + 32 * u, 247 + 181 * v)
)
for j in range(4):
    tube(
        lambda t: apron(t, 0.912 + j * 0.024 + 0.009 * sin(24 * t * tau + j)),
        0.0027,
        hemp,
        117,
    )
tufts(lambda t: apron(t, 1), 73, 0.0011, [hemp, reed[3], cream])
for u in (0.003, 0.992):
    tube(lambda t: apron(u, t), 0.0034, straw, 37)
repair(lambda t: apron(0.073 + 0.238 * t, 0.651 + 0.046 * t), 9, Z, hemp)
brush.bone = "Root"
for j in range(2):

    def belt(u, v):
        a = tau * u
        return pt(
            0.223 * sin(a),
            0.209 * cos(a),
            1.088 + 0.042 * j + 0.046 * v + 0.012 * sin(a * 3 + j),
        )

    patch(
        "Waist leather",
        belt,
        62,
        7,
        front,
        lambda u, v: (359 + 13 * cos(u * tau), 188 + 10 * v),
    )
    tube(lambda t: belt(t, 0.041), 0.0034, reed[2], 57)
    ring(belt(0.968, 0.56), 0.032 * X, 0.021 * Z, 0.0041, iron)
    tube(lambda t: belt(0.967, 0.56) + X * 0.034 * t, 0.0027, tin)
brush.bone = "Shears"
p = pt(0.132, 0.186, 1.089)
ring(p, X * 0.019, Z * 0.029, 0.0048, iron)
for s in (-1, 1):
    tube(lambda t: p + pt(s * 0.011, 0.101 * t, -0.157 * t), 0.0051, leather)
    ring(p + pt(0.021 * s, 0.106, -0.179), 0.018 * X, 0.027 * Z, 0.0037, tin)
    tube(
        lambda t: p + pt(0.022 * s * (1 - t), 0.102 + 0.012 * t, -0.204 - 0.055 * t),
        0.0041,
        iron,
    )
oval(p + pt(0, 0.117, -0.281), 0.016 * X, 0.014 * Y, 0.071 * Z, leather)
for k in range(3):
    ring(p + pt(0, 0.117, -0.237 - 0.015 * k), 0.015 * X, 0.014 * Y, 0.0029, brass)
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
    # as she crouches to shelter her bag.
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
        lambda u, v: (259 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (254 + 11 * sin(tau * u), 613 - 37 * v),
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
        "Print",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (413 + 9 * cos(tau * v), 158 + 56 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (401 + 9 * cos(tau * v), 162 + 24 * t),
    )
    oval(a, 0.079 * X, 0.079 * Y, 0.067 * Z, hemp)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Indigo roll",
            gather,
            12,
            42,
            rear,
            lambda u, v: (433 + 7 * sin(tau * v), 218 + 18 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, ashblue, 44)
    brush.bone = "Forearm." + s
    oval(e, 0.066 * X, 0.065 * Y, 0.07 * Z, ashblue, 17)
    arm = arc(
        e,
        w,
        lambda u, v: 0.047
        - 0.019 * u
        + 0.007 * sin(pi * u)
        + 0.002 * cos(13 * u + tau * v * 4),
        Y,
    )
    patch(
        "Forearm",
        arm,
        29,
        31,
        front,
        lambda u, v: (269 - 9 * u + 3 * cos(v * tau), 263 + 46 * u),
    )
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.217 * u, v),
        11,
        39,
        front,
        lambda u, v: (278 + 8 * cos(tau * v), 243 + 12 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.076 + j * 0.113 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.188, v), 19, 0.001, [cream, hemp, reed[2]])
    brush.bone = "Hand." + s
    oval(w, X * 0.033, Y * 0.033, Z * 0.033, skin)
    end = h + (pt(-0.003, -0.013, 0.023) if s == "-1" else pt(0.022, 0, 0.006))
    tube(lambda t: w.lerp(end, t), lambda t: 0.029 + 0.005 * sin(pi * t), skin, 18)
    if s == "-1":
        oval(
            h + pt(0.005 * side, -0.017, 0.022),
            0.048 * X,
            0.034 * Y,
            0.041 * Z,
            skin,
            21,
        )
        for j, d in enumerate(digits):
            brush.bone = d + "." + s
            x = side * (0.031 - j * 0.021)
            r = (0.0087, 0.0095, 0.0099, 0.0093)[j]
            points = [
                pt(x, -0.008, 0.038),
                pt(x + 0.004 * side, 0.018, 0.032),
                pt(x, 0.029, 0.012),
                pt(x + 0.001, 0.034, -0.007),
                pt(x + 0.004, 0.029, -0.024),
                pt(x + 0.009 - 0.003 * j, 0.013, -0.037 + 0.002 * j),
            ]

            def finger(t):
                return h + wave(points, t)

            tube(
                finger,
                lambda t: r * (1.19 - 0.41 * t + 0.063 * cos(8 * pi * t)),
                skin,
                25,
            )
            for t in (0.193, 0.418, 0.611, 0.786, 1):
                bead(finger(t), r * (1.196 - 0.377 * t), skin)
            oval(
                finger(0.871) + pt(0, 0.006, -0.004),
                X * 0.006,
                Y * 0.002,
                Z * 0.005,
                rose,
            )
        brush.bone = "Thumb." + s
        points = [
            pt(-0.017 * side, -0.034, 0.021),
            pt(-0.034 * side, -0.021, 0.017),
            pt(-0.044 * side, -0.011, 0.009),
            pt(-0.052 * side, 0.011, 0.002),
            pt(-0.052 * side, 0.024, -0.012),
        ]
        tube(lambda t: h + wave(points, t), lambda t: 0.018 - 0.008 * t, skin, 23)
        bead(h + points[-1], 0.01, skin)
        oval(h + points[-1] + toward * 0.009, 0.006 * X, 0.002 * Y, 0.006 * Z, rose)
    else:
        oval(h + pt(0.019, 0, 0.008), 0.062 * X, 0.028 * Y, 0.044 * Z, skin, 19)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s
            z = 0.03 - j * 0.021
            start = h + pt(-0.019, 0.006, z)

            def digit(t):
                return start + pt(
                    -t * (0.093 + 0.013 * sin(j * pi / 2)),
                    0.019 * sin(pi * t) - 0.018 * t * t,
                    -0.027 * t - 0.006 * j * t + 0.006 * sin(pi * t),
                )

            tube(
                digit,
                lambda t: 0.0111 - 0.0036 * t + 0.0008 * cos(t * 6 * pi),
                skin,
                23,
            )
            bead(digit(1), 0.0077, skin)
            oval(digit(0.914) + toward * 0.007, 0.008 * X, 0.002 * Y, 0.005 * Z, rose)
            for k in (0.316, 0.663):
                tube(
                    lambda t: digit(k + 0.009 * sin(t * pi))
                    + 0.009 * toward
                    + Z * (t - 0.5) * 0.009,
                    0.0007,
                    shadow,
                    7,
                )
        brush.bone = "Thumb." + s
        path = [
            pt(0.051, 0.005, 0.019),
            pt(0.022, 0.009, 0.043),
            pt(0.012, 0.013, 0.054),
            pt(-0.017, 0.011, 0.061),
            pt(-0.041, 0.002, 0.055),
        ]
        tube(lambda t: h + wave(path, t), lambda t: 0.018 - 0.008 * t, skin, 21)
        bead(h + path[-1], 0.01, skin)
        oval(h + path[-1] + 0.009 * toward, 0.007 * X, 0.002 * Y, 0.006 * Z, rose)
brush.bone = "Implement"


def grip(t):
    a = t * pi
    return hand + pt(0.128 * cos(a), 0, -0.12 * (1 - sin(a)))


tube(grip, 0.019, leather, 41)
tube(
    lambda t: grip(t)
    + pt(
        0.019 * cos(46 * pi * t) * cos(pi * t),
        0.019 * sin(46 * pi * t),
        0.019 * cos(46 * pi * t) * sin(pi * t),
    ),
    0.0043,
    hemp,
    161,
)
for i in (-1, 1):
    p = hand + pt(i * 0.128, 0, -0.12)
    ring(p, X * 0.022, Y * 0.022, 0.007, leather)
    ring(p - Z * 0.014, X * 0.021, Z * 0.021, 0.0043, brass)
brush.bone = "Satchel"
# Compress the corners near the clasp. Carry the oilcloth folds over
# the broad side gussets to give the bag a soft, weighted silhouette.
oil = paint("Glazed hide", folder / "march-concepts/enna_hake.webp")
oil.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.264


def soft(x):
    return (-1 if x < 0 else 1) * abs(x) ** 0.391


def bag(u, v):
    a = tau * u
    wr = (
        0.007 * cos(a * 9 + v * 7)
        + 0.005 * sin(17 * a - 4 * v)
        + 0.006 * cos(a * 3 - v * 11)
    )
    w, d, z = at(
        v,
        [
            (0.011, 0.009, -0.151),
            (0.186, 0.092, -0.147),
            (0.216, 0.104, -0.122),
            (0.218, 0.104, -0.066),
            (0.203, 0.097, 0.021),
            (0.189, 0.081, 0.107),
            (0.174, 0.069, 0.146),
            (0.017, 0.005, 0.147),
        ],
    )
    return satchel + pt(
        (w + wr) * soft(cos(a)), (d + wr) * soft(sin(a)), z + 0.006 * cos(8 * a + v)
    )


patch(
    "Satchel",
    bag,
    76,
    34,
    oil,
    lambda u, v: (236 + 39 * soft(cos(u * tau)), 485 - 81 * v),
)
tube(lambda t: bag(t, 0.199), 0.0061, leather, 77)
tube(lambda t: bag(t, 0.817), 0.0046, reed[4], 77)
for i in (0, 0.5):
    for s in (-1, 1):
        tube(
            lambda t: bag(i + s * (0.116 + 0.008 * sin(t * 4)), 0.217 + 0.592 * t),
            0.0052,
            leather,
            28,
        )
    p = bag(i, 0.772)
    ring(p, 0.018 * Y, 0.029 * Z, 0.0047, iron)
    tube(lambda t: p + pt(0, 0.024 * cos(t * pi), -0.111 * t), 0.008, leather)
for i in (-1, 1):
    for s in (-1, 1):
        p = satchel + pt(i * 0.128, 0, 0.139)
        tube(lambda t: p + pt(0, s * 0.068 * t, 0.006 - 0.013 * t), 0.009, leather)
        bead(p + pt(0, s * 0.066, -0.001), 0.0071, brass)
brush.bone = "Flap"


def cover(u, v):
    x = (2 * u - 1) * (0.195 + 0.008 * v - 0.037 * smooth((v - 0.772) / 0.228))
    return satchel + pt(
        x,
        0.077 + 0.039 * v + 0.007 * sin(u * 17 - v) + 0.009 * cos(27 * u + 7 * v),
        0.142 - (0.138 + 0.036 * sin(pi * u)) * v,
    )


patch("Flap", cover, 53, 27, oil, lambda u, v: (192 + 97 * u, 386 + 42 * v))
tube(lambda t: cover(t, 1), 0.0054, leather, 46)
for i in (0, 1):
    tube(lambda t: cover(i, t), 0.0042, reed[3], 25)
for i in (-1, 1):
    p = cover(0.5 + i * 0.233, 0.923) + 0.012 * toward

    def band(u, v):
        return p + pt(
            0.036 * (u - 0.5), 0.009 * sin(v * 7) - 0.014 * (1 - v), 0.101 - 0.206 * v
        )

    patch("Buckle tab", band, 6, 23, oil, lambda u, v: (209 + 5 * u, 444 + 29 * v))
    ring(p, 0.022 * X, 0.016 * Z, 0.0044, brass)
    for k in range(3):
        bead(band(0.5, 0.716 + 0.081 * k) + 0.001 * toward, 0.0031, ash)
    tube(lambda t: p + Z * 0.023 * t, 0.0034, iron)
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
    breath = float(name == "Idle") * sin(p * 2)
    # Pause at a knock, check the satchel's catch and follow the sound.
    listen = beat("Idle", 0.039, 0.176, 0.232, 0.434)
    check = beat("Idle", 0.214, 0.418, 0.557, 0.781)
    hear = beat("Idle", 0.552, 0.754, 0.851, 0.989)
    # Clear the oilcloth from the skirts, swing upward from a long
    # plant, let the bag lead the wrist into a lateral recovery.
    gather = beat("Attack", 0.013, 0.146, 0.193, 0.298)
    draw = beat("Attack", 0.098, 0.277, 0.299, 0.463)
    plant = beat("Attack", 0.213, 0.458, 0.686, 0.902)
    step = beat("Attack", 0.213, 0.297, 0.379, 0.458) + beat(
        "Attack", 0.686, 0.75, 0.821, 0.902
    )
    lunge = beat("Attack", 0.262, 0.474, 0.537, 0.731)
    swing = beat("Attack", 0.308, 29 / 56, 29 / 56, 0.76)
    snap = beat("Attack", 0.37, 29 / 56, 29 / 56, 0.69)
    follow = beat("Attack", 0.527, 0.657, 0.693, 0.859)
    haul = beat("Attack", 0.663, 0.787, 0.821, 0.981)
    shock = beat("Hit", 0, 0.191, 0.248, 0.47)
    guard = beat("Hit", 0.092, 0.379, 0.483, 0.728)
    turn = beat("Hit", 0.361, 0.606, 0.724, 0.986)
    # A slow cradle and a hand lifted to quiet the onlookers.
    lift = beat("Victory", 0.023, 0.427)
    cradle = beat("Victory", 0.252, 0.462, 0.544, 0.763)
    hush = beat("Victory", 0.526, 0.863)
    nod = beat("Victory", 0.621, 0.778, 0.856, 0.987)
    # Take the weight on the near knee and cover the bag with her body.
    crouch = beat("Yield", 0.027, 0.392)
    sink = beat("Yield", 0.317, 0.791)
    bow = beat("Yield", 0.471, 0.972)
    shift = pt(
        0.041 * stride
        + 0.061 * listen
        - 0.079 * check
        + 0.079 * hear
        + 0.087 * gather
        - 0.131 * draw
        - 0.076 * plant
        + 0.053 * swing
        + 0.119 * follow
        - 0.083 * haul
        + 0.084 * shock
        - 0.089 * guard
        + 0.114 * turn
        - 0.064 * lift
        + 0.091 * cradle
        + 0.059 * hush
        - 0.093 * crouch
        + 0.104 * sink
        - 0.063 * bow,
        0.022 * heel
        + 0.054 * listen
        - 0.025 * check
        + 0.051 * hear
        - 0.034 * gather
        - 0.056 * draw
        + 0.124 * plant
        + 0.117 * lunge
        + 0.028 * swing
        - 0.028 * follow
        - 0.036 * haul
        - 0.083 * shock
        + 0.057 * guard
        - 0.021 * turn
        + 0.034 * lift
        + 0.022 * hush
        + 0.038 * nod
        + 0.021 * crouch
        - 0.073 * sink
        + 0.048 * bow,
        0.006 * breath
        - 0.029 * heel
        - 0.029 * listen
        - 0.037 * check
        - 0.008 * hear
        - 0.039 * gather
        - 0.066 * draw
        - 0.064 * plant
        - 0.037 * lunge
        - 0.019 * swing
        - 0.058 * follow
        - 0.037 * haul
        - 0.049 * shock
        - 0.069 * guard
        - 0.036 * turn
        - 0.033 * lift
        + 0.019 * cradle
        + 0.017 * hush
        - 0.039 * nod
        - 0.069 * crouch
        - 0.106 * sink
        - 0.037 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.114 * stride
        + 0.176 * listen
        - 0.178 * check
        + 0.273 * hear
        + 0.126 * gather
        - 0.476 * draw
        + 0.256 * lunge
        + 0.263 * swing
        + 0.538 * follow
        - 0.264 * haul
        + 0.453 * shock
        - 0.366 * guard
        + 0.274 * turn
        + 0.261 * lift
        - 0.261 * cradle
        - 0.316 * hush
        - 0.186 * crouch
        + 0.227 * sink
        + 0.119 * bow
    )
    pitch = (
        0.023 * breath
        + 0.027 * heel
        + 0.137 * listen
        + 0.164 * check
        - 0.067 * hear
        + 0.147 * gather
        - 0.194 * draw
        + 0.147 * lunge
        + 0.149 * swing
        - 0.053 * follow
        + 0.237 * haul
        - 0.23 * shock
        + 0.162 * guard
        + 0.147 * turn
        - 0.062 * lift
        + 0.137 * cradle
        + 0.117 * nod
        + 0.169 * crouch
        + 0.186 * sink
        + 0.261 * bow
    )
    lean = (
        0.047 * stride
        + 0.124 * listen
        - 0.137 * check
        + 0.167 * hear
        + 0.174 * gather
        - 0.193 * draw
        + 0.106 * lunge
        - 0.129 * swing
        + 0.148 * follow
        - 0.118 * haul
        + 0.19 * shock
        - 0.166 * guard
        + 0.147 * turn
        - 0.074 * lift
        + 0.131 * cradle
        + 0.166 * hush
        - 0.094 * crouch
        + 0.146 * sink
        - 0.171 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.664 * yaw
            - 0.271 * walk
            + 0.174 * listen
            - 0.846 * check
            + 0.256 * hear
            - 0.47 * gather
            - 0.376 * draw
            - 0.314 * lunge
            - 0.137 * swing
            - 0.114 * follow
            - 0.416 * haul
            + 0.314 * shock
            - 0.561 * guard
            - 0.116 * turn
            - 0.217 * lift
            - 0.341 * cradle
            - 0.211 * hush
            - 0.613 * crouch
            - 0.116 * sink
            - 0.182 * bow,
        )
        @ Q(
            X,
            -0.394 * pitch
            + 0.13 * walk
            + 0.213 * listen
            + 0.531 * check
            - 0.119 * hear
            + 0.196 * gather
            + 0.217 * draw
            + 0.16 * lunge
            + 0.141 * swing
            + 0.27 * follow
            + 0.364 * haul
            - 0.291 * shock
            + 0.412 * guard
            + 0.13 * turn
            + 0.146 * lift
            + 0.471 * cradle
            - 0.167 * hush
            + 0.419 * nod
            + 0.321 * crouch
            + 0.189 * sink
            + 0.297 * bow,
        )
        @ Q(
            Y,
            -0.51 * lean
            + 0.136 * listen
            - 0.22 * check
            + 0.18 * draw
            - 0.135 * follow
            + 0.131 * shock
            - 0.19 * cradle
            + 0.138 * hush
            - 0.166 * bow,
        ),
    )
    drift = (
        0.034 * breath
        + 0.214 * stride
        + 0.147 * listen
        - 0.128 * check
        + 0.191 * hear
        - 0.137 * gather
        + 0.213 * draw
        - 0.148 * lunge
        - 0.111 * swing
        + 0.261 * follow
        - 0.217 * haul
        + 0.231 * shock
        - 0.216 * guard
        + 0.161 * turn
        - 0.176 * lift
        + 0.137 * cradle
        + 0.117 * hush
        - 0.137 * crouch
        + 0.119 * sink
        - 0.106 * bow
    )
    for j in range(8):
        a = tau * j / 8
        q = Q(
            X,
            0.144 * stride * sin(a)
            + 0.21 * drift
            - 0.096 * plant
            - 0.097 * swing
            - 0.122 * follow
            - 0.137 * sink
            + 0.152 * cos(a) * sink,
        ) @ Q(
            Y,
            -0.043 * stride
            - sin(a)
            * (
                0.076 * heel
                + 0.114 * draw
                + 0.168 * plant
                + 0.128 * guard
                + 0.173 * sink
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.014 - height))
    key(
        "Head tie",
        Q(X, 0.384 * drift + 0.127 * heel + 0.164 * swing + 0.179 * guard)
        @ Q(Z, -0.381 * yaw),
    )
    key(
        "Shawl",
        Q(X, 0.166 * drift + 0.113 * heel + 0.137 * plant) @ Q(Y, -0.113 * lean),
    )
    key(
        "Fringe",
        Q(X, 0.496 * drift + 0.157 * heel + 0.249 * plant + 0.191 * shock)
        @ Q(Y, 0.238 * yaw),
    )
    key(
        "Shears",
        Q(X, -0.248 - 0.741 * drift - 0.18 * heel - 0.16 * plant - 0.196 * sink)
        @ Q(Y, 0.146 * yaw),
    )
    key(
        "Apron",
        Q(X, -0.107 + 0.264 * drift - 0.114 * heel - 0.321 * plant - 0.173 * sink)
        @ Q(Y, 0.121 * yaw),
    )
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
        key("Foot." + s, lower.inverted(), lower.inverted() @ (dest - knee) - (h - k))
    # Keep the inner corner clear of the raised knee. Move the
    # supporting palm around the bag, then raise it after release.
    trail = walk * smooth(0.34 - stride)
    clearance = beat("Attack", 0.311, 0.348, 0.377, 0.451)
    return_arc = beat("Attack", 0.694, 0.751, 0.786, 0.841)
    cup = beat("Victory", 0.376, 0.542, 0.678, 0.824)
    for s, (a, e, w, h) in arms.items():
        if s == "-1":
            # Orient the grip in world space. Two rings at its base
            # take the delayed rotation of the weighted oilcloth case.
            tip = (
                0.034
                + 0.269 * stride
                + 0.116 * listen
                + 0.236 * check
                - 0.166 * hear
                + 0.177 * gather
                - 0.467 * draw
                + 0.481 * lunge
                + 0.916 * swing
                + 0.336 * follow
                - 0.283 * haul
                + 0.416 * shock
                - 0.127 * guard
                + 0.351 * turn
                + 0.291 * lift
                - 0.084 * cradle
                + 0.327 * crouch
                + 0.096 * sink
            )
            bank = (
                0.279
                + 0.079 * stride
                + 0.173 * trail
                + 0.166 * clearance
                + 0.139 * return_arc
                + 0.071 * listen
                - 0.114 * check
                + 0.136 * hear
                + 0.131 * gather
                + 0.314 * draw
                - 0.226 * lunge
                - 0.151 * swing
                + 0.164 * follow
                + 0.161 * haul
                + 0.138 * shock
                - 0.081 * guard
                + 0.149 * turn
                - 0.231 * lift
                - 0.164 * cradle
                + 0.113 * hush
                - 0.147 * crouch
                + 0.063 * sink
            )
            bearing = (
                -0.311
                - 0.081 * stride
                + 0.091 * check
                - 0.113 * hear
                - 0.163 * draw
                + 0.237 * lunge
                + 0.111 * swing
                + 0.636 * follow
                - 0.291 * haul
                + 0.137 * shock
                - 0.113 * guard
                + 0.224 * lift
                + 0.13 * cradle
                + 0.096 * crouch
            )
            orient = Q(Z, bearing) @ Q(X, -tip) @ Q(Y, bank)
            swing_lag = (
                -0.146 * stride
                - 0.117 * listen
                + 0.117 * check
                - 0.147 * gather
                + 0.221 * draw
                - 0.293 * lunge
                + 0.441 * snap
                + 0.361 * follow
                - 0.246 * haul
                - 0.319 * shock
                + 0.21 * guard
                - 0.177 * turn
                - 0.138 * lift
                + 0.117 * cradle
                - 0.224 * crouch
                + 0.177 * sink
            )
            key("Satchel", Q(X, -swing_lag) @ Q(Y, 0.279 * drift))
            key(
                "Flap",
                Q(
                    X,
                    -0.17 * heel
                    - 0.233 * check
                    - 0.141 * draw
                    - 0.274 * swing
                    - 0.133 * follow
                    - 0.167 * shock
                    - 0.126 * guard
                    - 0.271 * cradle
                    - 0.133 * sink,
                ),
            )
            wrist = spine.inverted() @ orient
            goal = pt(
                -0.423
                - 0.021 * stride
                - 0.108 * trail
                - 0.119 * clearance
                - 0.094 * return_arc
                - 0.04 * listen
                + 0.068 * check
                - 0.052 * hear
                - 0.016 * gather
                - 0.159 * draw
                + 0.223 * lunge
                + 0.243 * swing
                + 0.476 * follow
                - 0.091 * haul
                - 0.039 * shock
                + 0.063 * guard
                - 0.074 * turn
                + 0.273 * lift
                + 0.094 * cradle
                - 0.047 * hush
                + 0.127 * crouch
                + 0.061 * sink,
                0.278
                + 0.152 * stride
                + 0.067 * trail
                + 0.082 * return_arc
                + 0.095 * lift
                + 0.063 * listen
                + 0.224 * check
                - 0.063 * hear
                + 0.113 * gather
                - 0.506 * draw
                + 0.269 * lunge
                + 0.242 * swing
                + 0.204 * follow
                + 0.097 * haul
                + 0.121 * shock
                + 0.172 * guard
                - 0.134 * turn
                + 0.233 * lift
                + 0.024 * cradle
                + 0.031 * hush
                + 0.209 * crouch
                + 0.058 * sink,
                0.991
                + 0.014 * breath
                + 0.049 * heel
                + 0.074 * listen
                + 0.137 * check
                + 0.014 * hear
                + 0.104 * gather
                + 0.086 * draw
                + 0.103 * lunge
                + 0.261 * swing
                + 0.213 * follow
                + 0.029 * haul
                + 0.131 * shock
                + 0.166 * guard
                + 0.018 * turn
                + 0.306 * lift
                + 0.036 * cradle
                - 0.037 * hush
                + 0.063 * crouch
                + 0.043 * sink
                + 0.016 * bow,
            )
            target = hip + spine.inverted() @ (goal - orient @ (h - w) - hip)
            guide = pt(-0.761, -0.281, -0.477)
        else:
            goal = h + pt(
                0.194 * walk
                + 0.074 * stride
                + 0.183 * cup
                + 0.083 * listen
                - 0.171 * check
                + 0.126 * hear
                + 0.124 * gather
                - 0.077 * draw
                + 0.319 * lunge
                + 0.106 * swing
                + 0.143 * follow
                + 0.071 * haul
                + 0.133 * shock
                - 0.091 * guard
                + 0.14 * turn
                + 0.058 * lift
                - 0.036 * cradle
                + 0.147 * hush
                + 0.113 * crouch
                + 0.041 * sink,
                0.081 * walk
                + 0.115 * stride
                + 0.118 * listen
                + 0.151 * check
                + 0.061 * hear
                + 0.087 * gather
                + 0.203 * draw
                - 0.164 * lunge
                - 0.181 * swing
                + 0.087 * follow
                + 0.131 * haul
                + 0.197 * shock
                + 0.12 * guard
                + 0.177 * turn
                + 0.119 * lift
                + 0.064 * cradle
                - 0.084 * cup
                + 0.116 * hush
                + 0.111 * crouch
                + 0.087 * sink,
                -0.16 * walk
                + 0.046 * stride
                + 0.252 * listen
                - 0.124 * check
                + 0.346 * hear
                - 0.021 * gather
                + 0.113 * draw
                - 0.029 * lunge
                - 0.091 * swing
                + 0.183 * follow
                + 0.073 * haul
                + 0.314 * shock
                + 0.188 * guard
                - 0.026 * turn
                - 0.091 * lift
                - 0.066 * cradle
                + 0.081 * cup
                + 0.566 * hush
                - 0.149 * crouch
                - 0.137 * sink
                + 0.116 * bow,
            )
            wrist = (
                Q(
                    Z,
                    0.751 * walk
                    + 0.183 * stride
                    + 0.746 * listen
                    + 0.174 * check
                    + 0.477 * hear
                    + 0.263 * gather
                    + 0.331 * draw
                    + 0.091 * lunge
                    + 0.643 * follow
                    + 0.646 * shock
                    + 0.265 * guard
                    + 0.471 * turn
                    + 0.147 * lift
                    + 0.193 * cradle
                    + 0.737 * hush
                    + 0.236 * crouch
                    + 0.393 * sink,
                )
                @ Q(
                    X,
                    0.361 * walk
                    + 0.241 * stride
                    + 0.616 * listen
                    + 0.423 * check
                    + 0.817 * hear
                    + 0.621 * draw
                    + 0.513 * lunge
                    + 0.416 * follow
                    + 0.744 * shock
                    + 0.31 * guard
                    + 0.213 * turn
                    + 0.476 * lift
                    + 0.263 * cradle
                    + 0.083 * hush
                    + 0.518 * crouch,
                )
                @ Q(
                    Y,
                    -0.763 * walk
                    + 0.39 * stride
                    + 1.137 * listen
                    - 0.194 * check
                    + 1.271 * hear
                    - 0.261 * gather
                    + 0.233 * draw
                    - 0.788 * lunge
                    + 0.847 * follow
                    + 0.917 * shock
                    + 0.438 * guard
                    - 0.39 * turn
                    - 0.213 * lift
                    + 0.146 * cradle
                    + 1.717 * hush
                    - 0.649 * crouch
                    - 0.513 * sink,
                )
            )
            target = goal - wrist @ (h - w)
            guide = pt(0.711, -0.253, -0.723)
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
        curl = (
            0.037 * breath
            + 0.031 * stride
            + 0.049 * listen
            - 0.043 * check
            + 0.083 * hear
            + 0.057 * draw
            + 0.113 * lunge
            + 0.071 * follow
            + 0.091 * shock
            - 0.072 * guard
            - 0.073 * cradle
            + 0.084 * hush
            + 0.077 * sink
        )
        for j, d in enumerate(digits):
            key(
                d + "." + s,
                (
                    Q(X, 0.317 * curl)
                    if s == "-1"
                    else Q(
                        Z,
                        0.091 + 0.08 * j + 0.176 * curl - 0.244 * hush + 0.129 * check,
                    )
                    @ Q(Y, (j - 1.5) * (0.143 * hush + 0.094 * hear + 0.047 * shock))
                ),
            )
        key(
            "Thumb." + s,
            Q(
                Y,
                (
                    -0.356 * curl
                    if s == "-1"
                    else 0.53 * curl + 0.211 * hush - 0.214 * lift
                ),
            ),
        )
    key("Implement")


bake(rig, (102, 38, 56, 17, 76, 60), pose)
