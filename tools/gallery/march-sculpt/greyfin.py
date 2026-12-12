"""Hetty Greyfin, keeper of the tide ovens. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 27616
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Tide baker")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(7341)
front = paint("Shore ovens", folder / "march-concepts/hetty_greyfin.webp")
rear = paint("Cliff", folder / "march-back-paintings/hetty_greyfin-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.221, 0.116, 0.075))
rose = material("Nail beds", (0.284, 0.152, 0.106))
wrinkle = material("Sun crease", (0.133, 0.062, 0.04))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.049 * k, 0.033 * k, 0.018 * k))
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

pearl = material("Linen", (0.432, 0.318, 0.214))
hemp = material("Flax", (0.204, 0.136, 0.091))
flour = material("Flour", (0.571, 0.447, 0.311))
fern = material("Oil green", (0.042, 0.041, 0.022))
bark = material("Madder", (0.078, 0.024, 0.016))
arms = {
    "-1": (
        pt(-0.208, 0.009, 1.463),
        pt(-0.329, 0.012, 1.203),
        pt(-0.367, 0.157, 0.993),
        pt(-0.385, 0.192, 0.921),
    ),
    "1": (
        pt(0.212, 0.006, 1.464),
        pt(0.447, 0.061, 1.296),
        pt(0.304, 0.094, 1.147),
        pt(0.247, 0.147, 1.163),
    ),
}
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
    foot = pt(sign * 0.184, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)


hand = arms["-1"][3]
pan = hand - Z * 0.338
place("Implement", hand, pan, "Hand.-1")
place("Flour knot", pt(0.109, 0.197, 1.123), pt(0.124, 0.259, 0.81), "Root")
place("Apron tails", pt(0.011, -0.212, 1.129), pt(0.043, -0.317, 0.665), "Root")
place("Kerchief", pt(-0.036, 0.161, 1.527), pt(-0.077, 0.214, 1.289), "Spine")
place("Lappet", pt(0.035, 0.192, 1.107), pt(0.012, 0.296, 0.564), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.233 * sin(a), -0.191 * cos(a), 1.095)
    place(f"Rear drape.{j}", p, p - Z * 0.611, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw towards the cliffs.
view = Q(Z, 0.398) @ Q(Y, 0.086) @ Q(X, -0.259)
origin = pivot + pt(0.017, 0.081, 0.017)


# Hetty watches the ovens through slightly hooded lids.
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
                x = gaze + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                z = r * v * sin(tau * u) + (0.00236 if mat == light else 0.00078)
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
        q.z *= 1.032
        q.y *= 0.896
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "hetty_greyfin",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.12,
    False,
    0.602,
    0.00391,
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
    target = V((329 + 11 * q, 660 - 71 - 9 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((337 + 9 * u, 618)), v)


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
        return painted(src.lerp(V((324 + 7 * v, 592 - 6 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.089 * s, 0.011 - 0.017 * s, -0.011)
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
            rng.choice(wisps + silver[:2]),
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
                0.00062 * j - 0.002 + 0.003 * sin(4 * t + j * 0.17) + 0.0016 * t,
            )

        tube(brow, lambda t: 0.00135 * sin(pi * t) ** 2 + 0.00031, wisps[j % 4], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00127, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00074, wrinkle),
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
    ([61, 40, 37, 0, 267, 270, 291], wrinkle, 0.00087),
    ([91, 181, 17, 405, 321], rose, 0.0011),
    ([90, 180, 83, 18, 313, 404, 320], wrinkle, 0.00044),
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


# Soft folds following the wing of the nose, lids and mouth.
for points in (
    [98, 165, 92, 186, 61],
    [327, 391, 322, 410, 291],
    [33, 130, 226],
    [263, 359, 446],
    [117, 118, 119, 120, 121],
    [346, 347, 348, 349, 350],
):

    def furrow(t):
        return wave([face[i] for i in points], t) + view @ toward * 0.00052

    tube(furrow, lambda t: 0.00034 * sin(t * pi) + 0.00008, wrinkle)
    tube(
        lambda t: furrow(t) - Z * 0.0011,
        lambda t: 0.00045 * sin(t * pi) + 0.00012,
        rose,
    )
for s in (-1, 1):
    p = face[33 if s < 0 else 263]
    for j in range(3):
        tube(
            lambda t: p
            + view
            @ pt(s * (0.003 + 0.016 * t), 0.002 - 0.016 * t, (-0.011 + 0.008 * j) * t),
            lambda t: 0.00041 - 0.00036 * t,
            wrinkle,
            11,
        )
for j in range(4):
    a = face[338]
    b = face[109]
    tube(
        lambda t: a.lerp(b, t)
        + view @ pt(0, 0.006 * sin(pi * t), -0.003 * j + 0.001 * sin(9 * t + j)),
        0.00023,
        wrinkle,
        18,
    )
# Salt-streaked hair, gathered unevenly into a high bun. Keep stray
# curls fine against the sky, and heavy around the temples.
cap = pt(0.003, -0.017, 1.747)
oval(cap, 0.103 * X, 0.112 * Y, 0.099 * Z, wisps[2], 35)
bun = pt(-0.029, -0.13, 1.75)
oval(bun, 0.085 * X, 0.082 * Y, 0.079 * Z, wisps[1], 26)
for j in range(52):
    a = tau * j / 52
    phase = rng.random() * tau

    def curl(t):
        b = pi * (1.49 * t - 0.142)
        p = pt(0.076 * cos(a) * sin(b), -0.079 * cos(b), 0.071 * sin(a) * sin(b))
        return (
            bun
            + p
            + pt(
                0.011 * sin(t * 27 + a),
                0.014 * sin(23 * t + phase),
                0.013 * cos(23 * t + phase),
            )
        )

    tube(curl, lambda t: 0.004 + 0.006 * sin(pi * t), rng.choice(wisps + reed[:4]), 32)
    tube(lambda t: curl(t) + Z * 0.007, 0.0017, rng.choice(silver + reed), 28)
for s in (-1, 1):
    for j in range(41):
        f = j / 40
        phase = tau * rng.random()
        h = 0.081 * cos(1.57 * f)
        lock = [
            pt(0.017, 0.049, 1.809),
            pt(0.024 + s * 0.029, 0.077 - 0.082 * f, 1.803 + 0.036 * f),
            pt(0.02 + s * 0.069, 0.072 - 0.116 * f, 1.791 + 0.045 * f),
            pt(0.011 + s * (0.101 - 0.043 * f), 0.046 - 0.123 * f, 1.748 + 0.065 * f),
            pt(0.106 * s, -0.054, 1.721 + 0.068 * f),
            bun,
        ]

        def stray(t):
            return wave(lock, t) + pt(
                0.008 * cos(24 * t + phase),
                0.007 * sin(28 * t + j),
                0.009 * cos(t * 24 + j * 0.72),
            )

        tube(
            stray,
            lambda t: 0.0037 + 0.0033 * sin(t * pi),
            rng.choice(wisps + reed[:3]),
            31,
        )
        tube(
            lambda t: stray(t) + pt(s * 0.004, 0.002, 0.006),
            0.00159,
            rng.choice(reed + silver[:2]),
            32,
        )
    for j in range(19):
        a = rng.random()
        phase = tau * rng.random()

        def loose(t):
            return pt(
                0.022 + s * (0.08 + 0.031 * a) * sin(t * 1.97) - 0.067 * t**3,
                0.04 + 0.052 * a - 0.161 * t + 0.016 * sin(21 * t + phase),
                1.824 - 0.163 * t + 0.019 * cos(21 * t + phase),
            )

        tube(loose, lambda t: 0.0032 - 0.0027 * t, rng.choice(wisps + silver[:2]), 32)

for j in range(43):
    a = (j / 42 - 0.5) * 2.581
    phase = rng.random() * tau

    def crown(t):
        b = -0.826 + 2.771 * t + 0.142 * cos(j)
        return (
            cap
            + smooth(t * 5)
            * pt(0.101 * sin(a), -0.113 * cos(a) * sin(b), 0.103 * cos(a) * cos(b))
            + pt(
                0.008 * sin(18 * t + phase),
                0.007 * cos(20 * t + j),
                0.007 * cos(22 * t + j),
            )
        )

    tube(
        crown, lambda t: 0.0038 + 0.0043 * sin(pi * t), rng.choice(wisps + reed[:3]), 34
    )
    tube(lambda t: crown(t) + Z * 0.006, 0.0017, rng.choice(reed + silver[:2]), 32)
for j in range(12):
    phase = tau * rng.random()
    a = j / 12

    def gust(t):
        return pt(
            -0.018 - 0.166 * t + 0.019 * cos(19 * t + phase),
            0.034 - 0.127 * t + 0.018 * sin(16 * t + phase),
            1.816 + 0.023 * sin(13 * t + phase) - 0.052 * a * t - 0.063 * t * t,
        )

    tube(
        gust, lambda t: 0.0018 - 0.00162 * t, rng.choice(wisps + reed + silver[:2]), 28
    )

for j in range(15):
    a = tau * j / 15

    def loop(t):
        b = t * tau
        return (
            bun
            + pt(0.081 * sin(b), 0.078 * cos(b) * cos(a), 0.085 * cos(b) * sin(a))
            + pt(0.008 * sin(b * 5 + j), 0.006 * cos(b * 6 + j), 0.011 * cos(3 * b + j))
        )

    tube(loop, 0.0061, rng.choice(wisps + reed[:3]), 38)
    tube(lambda t: loop(t) + Z * 0.005, 0.0016, rng.choice(silver[:2] + reed), 38)
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.005, 0.024, 1.703),
        lambda t, v: 0.071 + 0.004 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (329 + 6 * sin(tau * v), 112 - 19 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.212, 0.182, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.004 * cos(14 * a + 12 * v) + 0.003 * sin(9 * a - 17 * v)
    return pt((1.072 * w + r) * cos(a), (1.016 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (312 + 28 * cos(tau * u), 199 - 48 * v),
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


# Short green jacket cut away from the apron.
for s in (-1, 1):

    def jacket(u, v):
        a = 0.25 + s * (0.093 + 0.347 * u - 0.049 * v)
        return bodice(a, 0.927 - 0.92 * v) + pt(
            0.017 * s, 0.023 * cos(u * pi), 0.014 * (1 - v)
        )

    patch(
        "Seaweed wool", jacket, 43, 35, rear, lambda u, v: (305 + 58 * u, 156 + 57 * v)
    )
    for u in (0.001, 0.061):
        tube(lambda v: jacket(u, v), 0.0051, fern, 37)
    for j in range(5):
        p = jacket(0.043, 0.145 + 0.172 * j) + toward * 0.004
        ring(p, 0.016 * X, 0.016 * Z, 0.0031, iron)
        oval(p, 0.015 * X, 0.004 * Y, 0.015 * Z, oak)
        for k in (-1, 1):
            bead(p + pt(k * 0.005, 0.005, 0), 0.0027, hemp)

    def welt(u, v):
        return jacket(0.031 + 0.23 * u, 0.711 + 0.119 * v + 0.046 * cos(pi * u)) + pt(
            0.008 * s, 0.015 + 0.014 * sin(pi * v), 0
        )

    patch("Pocket", welt, 17, 11, rear, lambda u, v: (361 + 28 * u, 252 + 23 * v))


def vent(u, v):
    a = 0.75 + 0.341 * (u - 0.5)
    return bodice(a, 0.99 - 0.961 * v) + pt(0, -0.038 - 0.006 * cos(24 * u), 0)


patch("Coat back", vent, 42, 32, rear, lambda u, v: (287 + 93 * u, 166 + 45 * v))
for u in (0.067, 0.483, 0.514, 0.951):
    tube(lambda t: vent(u, t), 0.0041, fern, 36)
for i in range(7):
    p = vent(0.501, 0.266 + 0.109 * i) - toward * 0.004
    bead(p, 0.009, oak)
    bead(p - toward * 0.007, 0.0037, iron)
for j in range(3):

    def cowl(u, v):
        a = tau * u
        r = 0.096 + 0.019 * j + 0.027 * v + 0.009 * sin(7 * a + 4 * v)
        return pt(
            r * sin(a),
            0.018 + r * cos(a),
            1.591 - 0.021 * j - 0.046 * v - 0.048 * cos(2 * a) + 0.01 * sin(5 * a + v),
        )

    patch(
        "Rust kerchief",
        cowl,
        73,
        17,
        rear,
        lambda u, v: (314 + 22 * sin(u * tau), 113 + 19 * v),
    )
    tube(lambda t: cowl(t, 1), 0.004, bark, 74)
brush.bone = "Kerchief"
for j in (-1, 1):

    def tie(u, v):
        return pt(
            -0.036 + 0.05 * j * v + 0.051 * (u - 0.5),
            0.184 + 0.035 * v + 0.009 * cos(u * 9 + 7 * v),
            1.524 - v * (0.194 + 0.031 * j + 0.017 * sin(6 * u)),
        )

    patch("Neck tie", tie, 15, 24, front, lambda u, v: (297 + 6 * u, 149 + 21 * v))
    tufts(lambda u: tie(u, 1), 14, 0.001, [bark, oak])
oval(pt(-0.036, 0.177, 1.515), X * 0.033, Y * 0.033, Z * 0.026, bark)
for j in range(3):
    tube(
        lambda t: pt(
            -0.064 + 0.053 * t,
            0.18 + 0.026 * sin(pi * t),
            1.527 - 0.022 * t + 0.009 * j,
        ),
        0.005,
        reed[1],
    )
brush.bone = "Root"
oval(hip, 0.236 * X, 0.186 * Y, 0.167 * Z, reed[2], 25)
# Three petticoats and a short, split jacket skirt. Salt and flour
# collect beneath each hem. Give the inner cotton its own uneven edge.
for i in range(8):
    brush.bone = f"Rear drape.{i}"
    for j in range(4):

        def layer(u, v):
            a = tau * (i + 1.264 * (u - 0.5) - 0.107 * j) / 8
            h = (
                [0.793, 0.724, 0.601, 0.321][j]
                + 0.014 * cos(14 * a + j)
                + 0.012 * sin(33 * a)
                + 0.047 * sin(2 * a + 0.7 * j)
            )
            r = (
                0.198
                + 0.021 * j
                + v * (0.239 if j < 2 else 0.214 if j == 2 else 0.096)
                + 0.014 * cos(15 * a + 3 * v)
                + 0.009 * sin(31 * a - 6 * v)
            )
            return pt(r * sin(a), -0.876 * r * cos(a), 1.119 - v * h)

        x, y, d = [(308, 518, 25), (253, 423, 69), (375, 355, 62), (352, 246, 66)][j]
        patch("Bakery hem", layer, 28, 19, rear, lambda u, v: (x + 28 * u, y + d * v))
        tube(lambda u: layer(u, 0.98), 0.0031, fern if j == 3 else reed[j], 28)
        tufts(lambda u: layer(u, 1), 10, 0.0014, [oak, hemp, fern] if j == 3 else reed)
        if j == 3:
            tube(lambda t: layer(0.287, t), 0.0028, oak, 19)
            for k in range(9):
                bead(layer(0.309, 0.117 + 0.092 * k), 0.0024, hemp)
brush.bone = "Lappet"


def apron(u, v):
    a = 1.783 * (u - 0.5) - 0.12 * v
    r = (
        0.273
        + 0.179 * v
        + 0.059 * sin(v * pi)
        + 0.012 * cos(22 * u + 6 * v)
        + 0.009 * cos(41 * u - 8 * v)
    )
    return pt(
        r * sin(a),
        r * cos(a),
        1.119 - v * (0.607 + 0.038 * cos(4 * u) + 0.012 * sin(28 * u)),
    )


patch(
    "Salt-stained canvas",
    apron,
    51,
    41,
    front,
    lambda u, v: (271 + 79 * u, 264 + 177 * v),
)
tufts(lambda u: apron(u, 1), 44, 0.0017, [hemp, reed[3], cream])
for v in (0.942, 0.978):
    tube(lambda t: apron(t, v), 0.0024, hemp, 51)
repair(lambda t: apron(0.276 + 0.102 * t, 0.456 + 0.206 * t), 11, X, hemp)
brush.bone = "Root"
for j in range(3):

    def belt(u, v):
        a = tau * u
        return pt(
            0.269 * sin(a),
            0.244 * cos(a),
            1.074 + 0.031 * j + 0.037 * v + 0.012 * cos(4 * a + j),
        )

    patch(
        "Twisted leather",
        belt,
        66,
        9,
        front,
        lambda u, v: (286 + 31 * sin(u * tau), 216 + 6 * j + 4 * v),
    )
    tube(lambda t: belt(t, 0.984), 0.0031, reed[1], 63)
for s in (-1, 1):
    brush.bone = "Flour knot" if s == 1 else "Apron tails"
    p = pt(0.112 if s == 1 else 0.004, s * 0.234, 1.126)
    oval(p, X * 0.038, Y * 0.035, Z * 0.033, hemp)
    for k in (-1, 1):

        def twist(u, v):
            a = tau * u
            return p + pt(
                0.038 * cos(a),
                s * 0.039 * sin(a),
                k * 0.019 * (1 + cos(a)) + 0.021 * (v - 0.5) + k * 0.008 * sin(3 * a),
            )

        patch(
            "Tied apron",
            twist,
            31,
            7,
            rear,
            lambda u, v: (301 + 9 * sin(u * tau), 221 + 13 * v),
        )
        tube(lambda t: twist(t, 0.907), 0.0024, hemp, 29)
    for j in (-1, 1):

        def tail(u, v):
            return p + pt(
                0.093 * (u - 0.5) + 0.036 * j * v,
                s
                * (
                    0.012
                    + 0.162 * v
                    + 0.014 * cos(12 * u - 5 * v)
                    + 0.042 * sin(v * pi)
                ),
                -v * (0.322 + 0.052 * j + 0.018 * cos(6 * u) + (0.097 if s < 0 else 0)),
            )

        patch(
            "Bakery ribbon",
            tail,
            16,
            27,
            rear,
            lambda u, v: (309 + 16 * u, 259 + 67 * v),
        )
        tufts(lambda t: tail(t, 1), 16, 0.0015, [hemp, oak, cream])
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
    # when she sets the pan down.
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
        lambda u, v: (405 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (416 + 11 * sin(tau * u), 613 - 37 * v),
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
        "Green sleeve",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (394 + 10 * cos(tau * v), 158 + 56 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (403 + 11 * cos(tau * v), 162 + 24 * t),
    )
    oval(a, 0.079 * X, 0.079 * Y, 0.067 * Z, fern)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Pushed up wool",
            gather,
            12,
            42,
            rear,
            lambda u, v: (219 + 11 * sin(tau * v), 166 + 22 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, fern, 44)
    brush.bone = "Forearm." + s
    oval(e, 0.066 * X, 0.065 * Y, 0.07 * Z, fern, 17)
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
        lambda u, v: (441 - 27 * u + 3 * cos(v * tau), 223 + 27 * u),
    )
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Flour dust",
        lambda u, v: cuff(0.217 * u, v),
        11,
        39,
        front,
        lambda u, v: (443 + 12 * cos(tau * v), 197 + 14 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.076 + j * 0.113 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.188, v), 19, 0.001, [cream, hemp, reed[2]])
    for i in range(21):
        p = arm(rng.uniform(0.321, 0.851), rng.random())
        bead(p, rng.uniform(0.0014, 0.003), rng.choice([hemp, pearl, flour]))
    brush.bone = "Hand." + s
    oval(w, 0.036 * X, 0.036 * Y, 0.036 * Z, skin)
    if s == "-1":
        oval(
            hand + pt(-0.014, -0.021, 0.009), 0.037 * X, 0.023 * Y, 0.054 * Z, skin, 19
        )
    else:
        oval(h, 0.05 * X, 0.037 * Y, 0.048 * Z, skin, 19)
        oval(w.lerp(h, 0.613), 0.049 * X, 0.038 * Y, 0.037 * Z, skin, 17)
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        r = [0.0107, 0.011, 0.0101, 0.0093][j]
        z = 0.032 - j * 0.021
        if side == -1:
            end = 0.039 - 0.027 * j
            points = [
                pt(-0.031, -0.014, z),
                pt(-0.033, 0.009, z),
                pt(-0.021, 0.029, z + 0.003),
                pt(0.006, 0.031, z + 0.006),
                pt(0.026, 0.017, end + 0.004),
                pt(0.031 - 0.003 * j, -0.002, end),
            ]
            normal = pt(0.94, 0.32, 0)
        else:
            length = [0.084, 0.092, 0.079, 0.069][j]
            points = [
                pt(-0.005, 0.023, z),
                pt(-0.031, 0.043, z + 0.004),
                pt(-0.048, 0.064, z + 0.001),
                pt(-length + 0.01, 0.069, z - 0.012),
                pt(-length, 0.071, z - 0.021),
            ]
            normal = toward

        def finger(t):
            return h + wave(points, t)

        tube(
            finger,
            lambda t: r * (1.137 - 0.397 * t + 0.086 * cos(9 * t * pi)),
            skin,
            26,
        )
        for t in (0.193, 0.411, 0.62, 0.791, 1):
            bead(finger(t), r * (1.196 - 0.373 * t), skin)
        oval(
            finger(0.886) + normal * 0.008,
            normal.cross(Z) * 0.0064,
            0.002 * normal,
            Z * 0.0058,
            rose,
        )
    brush.bone = "Thumb." + s
    if side == -1:
        p = [
            pt(-0.019, -0.019, 0.041),
            pt(0.007, -0.023, 0.044),
            pt(0.027, -0.011, 0.039),
            pt(0.036, 0.011, 0.037),
            pt(0.021, 0.029, 0.029),
        ]
    else:
        p = [
            pt(0.014, 0, 0.024),
            pt(-0.011, -0.006, 0.043),
            pt(-0.034, 0.014, 0.067),
            pt(-0.061, 0.012, 0.073),
        ]
    tube(lambda t: h + wave(p, t), lambda t: 0.019 - 0.009 * t, skin, 27)
    bead(h + p[-1], 0.012, skin)
    oval(h + p[-1] + Z * 0.01, 0.0064 * X, 0.0061 * Y, Z * 0.002, rose)
brush.bone = "Implement"
black = material("Blued iron", (0.024, 0.019, 0.017))
black.metallic = 0.612
black.roughness = 0.524
tube(
    lambda t: hand + Z * (0.061 - 0.247 * t),
    lambda t: 0.016 + 0.004 * cos(pi * t),
    black,
    32,
)
for j in range(11):
    ring(
        hand + Z * (0.047 - 0.011 * j), 0.018 * X, 0.018 * Y, 0.006, reed[1 + j % 2], 19
    )
ring(hand + Z * 0.066, 0.018 * X, 0.023 * Z, 0.0065, black, 24)
for k in (-1, 1):
    tube(
        lambda t: hand + pt(k * (0.011 + 0.038 * t), -0.012 * t, -0.107 - 0.081 * t),
        0.0074,
        black,
    )
    bead(pan + pt(k * 0.036, 0.023, 0.152), 0.0085, brass)
for s in (-1, 1):

    def surface(u, v):
        a = tau * u
        return pan + pt(
            0.173 * v * cos(a),
            0.007 * s + 0.039 * smooth((v - 0.786) / 0.197),
            0.173 * v * sin(a),
        )

    patch(
        "Shore iron",
        surface,
        88,
        35,
        front if s == 1 else rear,
        (
            (
                lambda u, v: (
                    198 + 43 * v * cos(tau * u) + 6 * v * sin(tau * u),
                    449 - 49 * v * sin(tau * u),
                )
            )
            if s == 1
            else (
                lambda u, v: (
                    467 + 32 * v * cos(tau * u) - 6 * v * sin(tau * u),
                    449 - 49 * v * sin(tau * u),
                )
            )
        ),
    )
    for v in (0.593, 0.739, 0.851, 0.936, 0.995):
        tube(
            lambda t: surface(t, v),
            0.0021 if v < 0.937 else 0.0049,
            black if v > 0.8 else reed[1],
            72,
        )
    for j in range(91):
        p = surface(rng.random(), rng.random() ** 0.45)
        bead(
            p,
            rng.uniform(0.0008, 0.0027),
            rng.choice([reed[1], reed[2], iron, oak, black]),
        )
ring(pan + toward * 0.039, 0.174 * X, 0.174 * Z, 0.0072, black, 82)
ring(pan + toward * 0.049, 0.171 * X, 0.171 * Z, 0.0018, iron, 76)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    tread = stride**2
    breath = float(name == "Idle") * sin(p * 2)
    # Test the heat, inspect the char, glance back at the horizon.
    test = beat("Idle", 0.037, 0.252, 0.457, 0.729)
    palm = beat("Idle", 0.141, 0.346, 0.487, 0.662)
    glare = beat("Idle", 0.51, 0.697, 0.844, 0.997)
    # Tip the pan upright, draw the elbow back and drive off the heel.
    brace = beat("Attack", 0, 0.138, 0.236, 0.438)
    wind = beat("Attack", 0.091, 0.254, 0.293, 0.438)
    plant = beat("Attack", 0.207, 0.49, 0.687, 0.921)
    step = beat("Attack", 0.207, 0.331, 0.38, 0.49) + beat(
        "Attack", 0.687, 0.77, 0.82, 0.921
    )
    arc = beat("Attack", 0.256, 0.509, 0.551, 0.818)
    drive = beat("Attack", 0.343, 28 / 54, 28 / 54, 0.717)
    sweep = beat("Attack", 0.511, 0.659, 0.714, 0.809)
    clear = beat("Attack", 0.661, 0.798, 0.846, 0.988)
    recoil = beat("Hit", 0, 0.137, 0.252, 0.579)
    clutch = beat("Hit", 0.113, 0.321, 0.481, 0.792)
    recover = beat("Hit", 0.417, 0.633, 0.761, 0.991)
    # Flip the hot pan once and turn out an imaginary loaf.
    toss = beat("Victory", 0.023, 0.292, 0.571, 0.814)
    flip = beat("Victory", 0.254, 0.408, 0.427, 0.579)
    empty = beat("Victory", 0.49, 0.691, 0.714, 0.899)
    proud = beat("Victory", 0.591, 0.956)
    # Save her hands from the cold by tucking the loose one into the sash.
    turn = beat("Yield", 0.017, 0.317)
    sigh = beat("Yield", 0.173, 0.379, 0.483, 0.692)
    sink = beat("Yield", 0.197, 0.719)
    bow = beat("Yield", 0.538, 0.986)
    shift = pt(
        0.042 * stride
        - 0.066 * test
        + 0.021 * palm
        + 0.058 * glare
        - 0.051 * brace
        + 0.113 * wind
        - 0.081 * arc
        + 0.089 * drive
        + 0.084 * sweep
        - 0.039 * clear
        + 0.116 * recoil
        - 0.071 * recover
        - 0.054 * toss
        + 0.081 * flip
        - 0.031 * empty
        + 0.051 * proud
        + 0.063 * turn
        - 0.074 * sigh
        - 0.046 * sink,
        0.022 * tread
        + 0.032 * test
        + 0.041 * palm
        - 0.05 * glare
        + 0.029 * brace
        - 0.094 * wind
        + 0.158 * plant
        + 0.116 * drive
        + 0.079 * sweep
        - 0.092 * recoil
        + 0.054 * recover
        + 0.031 * toss
        - 0.054 * flip
        + 0.068 * empty
        - 0.028 * proud
        - 0.051 * turn
        + 0.043 * sigh
        - 0.063 * sink
        + 0.031 * bow,
        0.008 * breath
        - 0.041 * tread
        - 0.026 * test
        - 0.034 * palm
        - 0.014 * glare
        - 0.054 * brace
        - 0.036 * wind
        - 0.063 * plant
        - 0.039 * drive
        - 0.063 * sweep
        - 0.044 * clear
        - 0.074 * clutch
        - 0.037 * toss
        + 0.048 * flip
        - 0.043 * empty
        - 0.037 * turn
        - 0.073 * sigh
        - 0.135 * sink
        - 0.013 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.144 * stride
        - 0.163 * test
        - 0.207 * palm
        + 0.214 * glare
        - 0.141 * brace
        - 0.498 * wind
        + 0.363 * drive
        + 0.49 * sweep
        - 0.207 * clear
        + 0.433 * recoil
        - 0.164 * recover
        + 0.197 * toss
        - 0.093 * flip
        + 0.274 * empty
        - 0.181 * proud
        + 0.267 * turn
        - 0.174 * sigh
        + 0.206 * bow
    )
    pitch = (
        0.028 * breath
        + 0.074 * tread
        + 0.063 * test
        + 0.123 * palm
        - 0.091 * glare
        + 0.087 * brace
        - 0.138 * wind
        + 0.295 * drive
        + 0.173 * sweep
        + 0.121 * clear
        - 0.192 * recoil
        + 0.244 * clutch
        + 0.112 * toss
        - 0.187 * flip
        + 0.169 * empty
        - 0.043 * proud
        + 0.097 * turn
        + 0.169 * sigh
        + 0.196 * sink
        + 0.326 * bow
    )
    lean = (
        0.061 * stride
        - 0.098 * test
        - 0.07 * palm
        + 0.111 * glare
        - 0.094 * brace
        + 0.156 * wind
        - 0.123 * arc
        + 0.104 * drive
        + 0.114 * sweep
        - 0.124 * clear
        + 0.217 * recoil
        - 0.117 * recover
        - 0.131 * toss
        + 0.189 * flip
        - 0.084 * empty
        + 0.107 * proud
        + 0.128 * turn
        - 0.113 * sigh
        - 0.173 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.74 * yaw
            - 0.391 * walk
            - 0.519 * test
            - 0.168 * palm
            + 0.246 * glare
            - 0.623 * brace
            - 0.381 * wind
            - 0.329 * plant
            - 0.141 * sweep
            - 0.203 * clear
            + 0.137 * recoil
            - 0.313 * recover
            - 0.641 * toss
            + 0.219 * flip
            - 0.331 * empty
            + 0.173 * proud
            - 0.617 * turn
            + 0.153 * bow,
        )
        @ Q(
            X,
            -0.678 * pitch
            + 0.011 * breath
            + 0.118 * walk
            + 0.437 * test
            + 0.232 * palm
            - 0.101 * glare
            + 0.129 * brace
            + 0.21 * wind
            + 0.269 * drive
            + 0.137 * sweep
            - 0.153 * recoil
            + 0.244 * clutch
            + 0.391 * toss
            - 0.451 * flip
            + 0.346 * empty
            - 0.108 * proud
            + 0.299 * turn
            + 0.209 * sigh
            + 0.258 * sink
            + 0.197 * bow,
        )
        @ Q(
            Y,
            -0.673 * lean
            + 0.093 * test
            + 0.157 * glare
            + 0.1 * brace
            - 0.171 * sweep
            - 0.144 * recoil
            - 0.166 * empty
            + 0.128 * proud
            + 0.153 * bow,
        ),
    )
    drift = (
        0.041 * breath
        + 0.177 * stride
        + 0.113 * test
        - 0.062 * palm
        + 0.143 * glare
        - 0.097 * brace
        - 0.231 * wind
        + 0.217 * drive
        - 0.196 * sweep
        + 0.21 * clear
        + 0.197 * recoil
        - 0.213 * recover
        + 0.128 * toss
        - 0.234 * flip
        + 0.179 * empty
        - 0.164 * proud
        + 0.168 * sigh
        - 0.143 * bow
    )
    for j in range(8):
        a = tau * j / 8
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.177 * stride * sin(a)
                + 0.36 * drift
                - 0.161 * plant
                - 0.192 * drive
                - 0.169 * sweep
                - 0.119 * recover
                - 0.209 * sink
                + 0.174 * cos(a) * sink,
            )
            @ Q(
                Y,
                -0.036 * stride
                - sin(a)
                * (
                    0.092 * tread
                    + 0.134 * wind
                    + 0.162 * plant
                    + 0.099 * clutch
                    + 0.184 * sink
                ),
            ),
        )
    for i, n in enumerate(("Lappet", "Flour knot", "Apron tails")):
        k = [1, 1.32, -0.583][i]
        key(
            n,
            Q(
                X,
                (
                    0.508 * drift
                    - 0.179 * tread
                    - 0.143 * wind
                    - 0.27 * plant
                    - 0.193 * drive
                    - 0.141 * sweep
                    - 0.164 * clutch
                    - 0.427 * sink
                )
                * k,
            )
            @ Q(
                Y,
                (
                    0.103 * stride
                    + 0.117 * wind
                    + 0.133 * drive
                    - 0.139 * sweep
                    + 0.091 * flip
                    - 0.105 * sigh
                )
                * k,
            ),
        )
    key(
        "Kerchief",
        Q(X, -0.282 * drift - 0.132 * plant - 0.16 * empty - 0.129 * bow)
        @ Q(Y, -0.218 * yaw + 0.091 * tread),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.401 * plant, 0.069 * step) if s == "-1" else V())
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
    for s, (a, e, w, h) in arms.items():
        if s == "-1":
            # Outward carry leaves the rim clear of her wide skirts.
            z = (
                0.026 * breath
                + 0.039 * tread
                + 0.29 * test
                + 0.03 * palm
                + 0.064 * glare
                + 0.116 * brace
                + 0.247 * wind
                + 0.227 * arc
                + 0.138 * drive
                + 0.076 * sweep
                + 0.132 * clear
                + 0.149 * recoil
                + 0.203 * clutch
                + 0.256 * toss
                + 0.246 * flip
                + 0.113 * empty
                + 0.071 * proud
                + 0.112 * turn
                + 0.093 * sigh
                + 0.052 * sink
                + 0.127 * bow
            )
            goal = hand + pt(
                -0.083
                - 0.041 * stride
                - 0.104 * max(0, -stride)
                + 0.239 * test
                + 0.071 * palm
                - 0.057 * glare
                - 0.121 * brace
                - 0.201 * wind
                + 0.096 * arc
                + 0.266 * drive
                + 0.366 * sweep
                - 0.15 * clear
                - 0.119 * recoil
                - 0.036 * clutch
                + 0.191 * toss
                + 0.083 * flip
                + 0.084 * empty
                - 0.097 * proud
                - 0.077 * turn
                - 0.053 * sigh
                + 0.057 * bow,
                0.017
                + 0.127 * stride
                + 0.311 * test
                + 0.047 * palm
                - 0.053 * glare
                + 0.071 * brace
                + 0.024 * wind
                + 0.261 * arc
                + 0.471 * drive
                + 0.218 * sweep
                + 0.172 * clear
                - 0.054 * recoil
                + 0.229 * clutch
                + 0.328 * toss
                + 0.046 * flip
                + 0.146 * empty
                - 0.033 * proud
                + 0.074 * turn
                + 0.112 * sigh
                + 0.164 * sink
                + 0.174 * bow,
                z,
            )
            bearing = (
                0.086 * stride
                + 0.319 * test
                - 0.18 * glare
                - 0.389 * brace
                - 0.823 * wind
                + 0.099 * arc
                + 0.143 * drive
                + 0.951 * sweep
                - 0.584 * clear
                - 0.481 * recoil
                + 0.141 * clutch
                + 0.421 * toss
                - 0.327 * flip
                + 0.127 * empty
                - 0.201 * proud
                - 0.254 * sigh
                + 0.379 * bow
            )
            angle = (
                0.097
                + 0.261 * stride
                + 1.569 * test
                + 0.139 * palm
                + 0.196 * glare
                + 0.393 * brace
                + 1.958 * wind
                + 1.438 * arc
                + 0.061 * drive
                + 0.152 * sweep
                + 0.416 * clear
                + 0.656 * recoil
                + 1.118 * clutch
                + 1.371 * toss
                + 0.959 * flip
                + 0.318 * empty
                + 0.166 * proud
                + 0.449 * turn
                + 0.331 * sigh
                + 0.647 * sink
                + 0.151 * bow
            )
            roll = (
                -0.283
                + 0.079 * stride
                + 0.309 * test
                + 0.411 * glare
                + 0.541 * brace
                + 1.281 * wind
                + 1.447 * arc
                + 0.431 * drive
                - 0.632 * sweep
                + 0.19 * clear
                + 0.746 * recoil
                + 1.599 * clutch
                + 0.243 * toss
                + 0.517 * flip
                + 2.798 * empty
                + 0.349 * proud
                + 0.329 * turn
                + 0.142 * sigh
                + 0.532 * bow
            )
            orient = (
                Q(Y, 0.237 * max(0, -stride) + 0.451 * smooth((1.039 - angle) / 0.698))
                @ Q(Z, bearing)
                @ Q(X, -angle)
                @ Q(Z, roll)
            )
            target = hip + spine.inverted() @ (goal - orient @ (h - w) - hip)
            wrist = spine.inverted() @ orient
            guide = pt(-0.649, -0.324, -0.738)
        else:
            # Default hand rests on hip, opens toward the warmth and
            # counterbalances the long step.
            goal = h + pt(
                0.017 * stride
                - 0.291 * palm
                + 0.082 * glare
                + 0.197 * brace
                + 0.098 * wind
                + 0.217 * arc
                + 0.099 * drive
                + 0.041 * sweep
                + 0.128 * clear
                + 0.238 * recoil
                - 0.121 * clutch
                + 0.169 * recover
                - 0.197 * toss
                + 0.123 * flip
                - 0.054 * empty
                - 0.176 * turn
                + 0.027 * sigh
                - 0.073 * bow,
                0.025 * stride
                + 0.388 * palm
                + 0.086 * glare
                + 0.193 * brace
                + 0.211 * wind
                + 0.019 * arc
                - 0.231 * drive
                - 0.102 * sweep
                + 0.109 * clear
                + 0.082 * recoil
                + 0.201 * clutch
                + 0.148 * recover
                + 0.304 * toss
                + 0.108 * flip
                + 0.123 * empty
                + 0.159 * turn
                + 0.041 * sigh
                + 0.071 * bow,
                0.028 * stride
                + 0.286 * palm
                + 0.113 * glare
                + 0.231 * brace
                + 0.166 * wind
                + 0.041 * arc
                + 0.074 * drive
                + 0.207 * sweep
                + 0.184 * recoil
                + 0.281 * clutch
                + 0.157 * recover
                + 0.111 * toss
                + 0.232 * flip
                - 0.096 * empty
                + 0.172 * turn
                + 0.046 * sigh
                - 0.054 * bow,
            )
            wrist = (
                Q(
                    Z,
                    0.119 * stride
                    + 0.251 * palm
                    + 0.734 * brace
                    + 0.357 * wind
                    + 1.016 * arc
                    + 0.724 * drive
                    + 0.351 * sweep
                    + 0.387 * clear
                    + 1.312 * recoil
                    - 0.266 * clutch
                    + 0.45 * recover
                    + 0.191 * toss
                    + 0.211 * turn,
                )
                @ Q(
                    X,
                    -1.226 * palm
                    + 0.117 * glare
                    - 0.615 * brace
                    - 0.716 * wind
                    - 0.521 * arc
                    - 0.116 * drive
                    - 0.817 * sweep
                    - 0.228 * recoil
                    - 0.511 * clutch
                    - 1.341 * toss
                    - 0.439 * flip
                    - 0.28 * turn,
                )
                @ Q(
                    Y,
                    0.184 * stride
                    + 0.721 * palm
                    + 0.244 * brace
                    + 0.413 * arc
                    - 0.614 * recoil
                    + 0.461 * toss
                    + 0.213 * turn,
                )
            )
            target = goal - wrist @ (h - w)
            guide = pt(0.947, -0.137, -0.193)
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        normal = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + normal * sqrt(max(0.00009, (e - a).length_squared - length**2))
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
            0.028 * breath
            + 0.033 * stride
            + 0.091 * test
            + 0.097 * wind
            + 0.082 * drive
            + 0.123 * recoil
            - 0.064 * recover
            + 0.081 * flip
            + 0.061 * sigh
        )
        for j, d in enumerate(digits):
            spread = (
                (-0.273 + 0.16 * j) * (palm + brace + arc + recoil + toss)
                if s == "1"
                else 0
            )
            key(d + "." + s, Q(Y, spread) @ Q(Z, 0.301 * curl if s == "-1" else curl))
        key("Thumb." + s, Q(X, -0.625 * curl))
    key("Implement")


bake(rig, (110, 38, 54, 18, 72, 59), pose)
