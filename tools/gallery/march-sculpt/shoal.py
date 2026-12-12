"""Brina Shoal, shell button driller. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 23216
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Shell button driller")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(4013)
front = paint("Sea arch", folder / "march-concepts/brina_shoal.webp")
rear = paint("Jetty", folder / "march-back-paintings/brina_shoal-rear.webp")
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
    material("Wisps " + str(i), (0.052 * k, 0.019 * k, 0.009 * k))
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
arms = {
    "-1": (
        pt(-0.181, 0.003, 1.456),
        pt(-0.332, 0.131, 1.239),
        pt(-0.189, 0.314, 1.281),
        pt(-0.126, 0.362, 1.279),
    ),
    "1": (
        pt(0.183, 0.006, 1.457),
        pt(0.324, 0.117, 1.211),
        pt(0.218, 0.301, 1.146),
        pt(0.168, 0.363, 1.154),
    ),
}
handles = {"-1": X, "1": Y}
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
tray = arms["1"][3]
drill = pt(0.093, 0.362, 1.175)
place("Implement", hand, hand + X * 0.348, "Hand.-1")
place("Tray", tray, drill, "Hand.1")
place("Spindle", drill, drill + Z * 0.247, "Tray")
place("Net", pt(-0.164, 0.147, 1.077), pt(-0.218, 0.201, 0.649), "Root")
place("Buttons", pt(0.139, 0.173, 1.091), pt(0.16, 0.181, 0.821), "Root")
place("Braid", pt(-0.074, -0.032, 1.679), pt(-0.122, 0.139, 1.512), "Head")
place("Plait", pt(-0.122, 0.139, 1.512), pt(-0.148, 0.208, 1.304), "Braid")
place("Tabard", pt(0.027, 0.174, 1.081), pt(0.013, 0.222, 0.612), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.191 * sin(a), -0.174 * cos(a), 1.082)
    place(f"Rear drape.{j}", p, p - Z * 0.611, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw towards the cliffs.
view = Q(Z, 0.389) @ Q(Y, 0.052) @ Q(X, -0.215)
origin = pivot + pt(0.018, 0.079, 0.019)


# Brina watches the gulls through slightly hooded lids.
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
                z = r * v * sin(tau * u) + (0.00251 if mat == light else 0.00094)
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
        q.z *= 0.973
        q.y *= 0.929
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "brina_shoal",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.289,
    False,
    0.628,
    0.00441,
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
    target = V((326 + 12 * q, 660 - 69 - 6 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((336 + 8 * u, 620)), v)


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
        return painted(src.lerp(V((323 + 7 * v, 595 - 3 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.085 * s, 0.008 + -0.013 * s, -0.011)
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


# Wind combs the forelock in two directions at the off-centre part.
cap = pt(0, -0.016, 1.741)
oval(cap, 0.103 * X, 0.114 * Y, 0.105 * Z, wisps[1], 32)
bun = pt(-0.032, -0.102, 1.727)
oval(bun, 0.071 * X, 0.079 * Y, 0.066 * Z, wisps[2], 22)
for j in range(22):
    a = j * tau / 22

    def loop(t):
        r = 0.056 + 0.015 * sin(t * tau * 3 + j)
        return bun + pt(
            r * cos(t * tau),
            -0.039 * sin(a) - 0.022 * sin(a + t * tau) + 0.018 * cos(t * tau),
            r * sin(t * tau),
        )

    tube(loop, 0.006 + (0.004 if j % 3 == 0 else 0), rng.choice(wisps + reed[:4]), 35)
for j in range(41):
    a = (j / 40 - 0.5) * 2.628

    def crown(t):
        b = -0.672 + 2.633 * t + 0.139 * cos(j * 3.831)
        return (
            cap
            + smooth(t * 6)
            * pt(0.102 * sin(a), -0.119 * cos(a) * sin(b), 0.11 * cos(a) * cos(b))
            + pt(
                0.006 * sin(12 * t + j),
                0.006 * sin(14 * t + j),
                0.004 * cos(16 * t + j),
            )
        )

    tube(crown, lambda t: 0.004 + 0.004 * sin(pi * t), rng.choice(wisps + reed[:3]), 41)
    tube(lambda t: crown(t) + Z * 0.008, 0.00145, rng.choice(reed), 35)
for s in (-1, 1):
    for i in range(37):
        f = i / 36
        wind = rng.uniform(-0.006, 0.006)
        lock = [
            pt(0.033 - 0.021 * f, 0.061 - 0.126 * f, 1.797 + 0.053 * sin(f * pi)),
            pt(0.025 + 0.03 * s, 0.085 - 0.086 * f, 1.831 - 0.032 * f + 0.017 * sin(i)),
            pt(s * 0.071 + 0.012, 0.091 - 0.083 * f, 1.801 + 0.036 * f + wind),
            pt(
                s * (0.087 + 0.018 * sin(f * pi)) + 0.003,
                0.057 - 0.101 * f,
                1.751 + 0.024 * f,
            ),
            pt(s * 0.098, 0.016 - 0.111 * f, 1.736 + 0.029 * f),
            pt(s * 0.082 - 0.034, -0.091, 1.697 + 0.067 * f),
            bun,
        ]

        def wisp(t):
            return wave(lock, t) + pt(
                0.008 * sin(t * 15 + i),
                0.007 * cos(t * 17 + i),
                0.008 * sin(t * 23 + i),
            )

        tube(
            wisp,
            lambda t: 0.0067 + 0.003 * sin(pi * t) - 0.006 * t**4,
            rng.choice(wisps + reed[:3]),
            37,
        )
        tube(lambda t: wisp(t) + Z * 0.006, 0.00136, rng.choice(reed), 37)
    for j in range(19):
        a = rng.random()

        def fly(t):
            return pt(
                0.036 + s * (0.083 + 0.024 * a) * sin(t * 2.133) - 0.204 * a * t**3,
                0.078 + 0.029 * cos(8 * t + j) - 0.11 * a * t,
                1.82 + 0.022 * a - 0.203 * t + 0.019 * sin(t * 17 + j),
            )

        tube(fly, lambda t: 0.0027 * (1 - 0.89 * t), rng.choice(wisps + reed), 41)
for j in range(23):
    lock = [
        pt(0.016, 0.076, 1.81),
        pt(0.023, 0.106, 1.815),
        pt(0.013, 0.116, 1.79),
        pt(-0.004, 0.123, 1.779),
        pt(-0.012, 0.122, 1.748),
    ]
    tube(
        lambda t: wave(lock, t)
        + pt(0.004 * cos(j + 7 * t), 0.003 * sin(j + 11 * t), 0.003 * sin(j * 0.315)),
        lambda t: 0.00134 - 0.0012 * t,
        rng.choice(wisps + reed),
        27,
    )
# Each over-under of the plait passes round the left side of the neck.
path = [
    bun,
    pt(-0.104, -0.054, 1.671),
    pt(-0.12, 0.053, 1.628),
    pt(-0.123, 0.151, 1.543),
    pt(-0.133, 0.202, 1.461),
    pt(-0.159, 0.228, 1.374),
    pt(-0.171, 0.235, 1.301),
]
for k in range(2):
    brush.bone = ("Braid", "Plait")[k]
    for j in range(3):

        def braid(t):
            f = 0.5 * (k + t)
            a = f * 23 + j * tau / 3
            return wave(path, f) + pt(
                0.022 * sin(a), 0.01 * cos(2 * a), 0.006 * cos(a)
            ) * (1 - 0.546 * f)

        tube(braid, lambda t: 0.019 - 0.005 * (k + t), wisps[j + 1], 53)
        for l in range(4):
            tube(
                lambda t: braid(t)
                + pt(
                    0.011 * sin(t * 17 + l),
                    0.015 - 0.003 * (k + t),
                    0.008 * cos(32 * t + l),
                ),
                0.00166,
                reed[l],
                47,
            )
ring(path[-1] + Z * 0.011, X * 0.022, Y * 0.016, 0.004, brass)
for j in range(14):
    tube(
        lambda t: path[-1] + pt(0.011 * cos(j + 0.9 * t), 0.011 * sin(j), -0.058 * t),
        lambda t: 0.004 - 0.0034 * t,
        rng.choice(wisps + reed),
        12,
    )
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.005, 0.024, 1.703),
        lambda t, v: 0.062 + 0.004 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (326 + 5 * sin(tau * v), 96 - 14 * t),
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
    return pt((0.881 * w + r) * cos(a), (0.843 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (339 + 10 * cos(tau * u), 227 - 73 * v),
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


for s in (-1, 1):

    def lapel(u, v):
        a = tau * (0.25 + 0.123 * s * (1 - v) + 0.254 * u * s)
        return bodice(a, 0.954 - 0.924 * v) + pt(
            0.013 * s, 0.039 - 0.034 * u, 0.016 * (1 - v)
        )

    patch(
        "Waxed cotton", lapel, 41, 31, rear, lambda u, v: (302 + 17 * u, 161 + 54 * v)
    )
    tube(lambda v: lapel(0.001, v), 0.006, sea, 33)
    for j in range(6):
        p = lapel(0.067, 0.174 + j * 0.142)
        bead(p, 0.0071, iron)

    def collar(u, v):
        return pt(
            s * (0.085 + 0.09 * u + 0.074 * sin(v * pi)),
            0.028 + 0.147 * v + 0.024 * sin(pi * u),
            1.602 - 0.289 * v - 0.059 * u + 0.056 * sin(2 * pi * v),
        )

    patch(
        "Turned collar",
        collar,
        21,
        39,
        front,
        lambda u, v: (368 + 18 * u, 125 + 62 * v),
    )
    tube(lambda v: collar(1, v), 0.0043, midnight, 42)


def hood(u, v):
    a = (u - 0.5) * pi
    return pt(
        0.246 * sin(a) * (1 - 0.193 * v),
        -0.026 - 0.167 * cos(a) - 0.042 * v + 0.013 * sin(18 * u + 3 * v),
        1.585 - 0.126 * abs(sin(a)) - 0.274 * v + 0.151 * v * abs(sin(a)),
    )


patch("Drenched hood", hood, 55, 35, rear, lambda u, v: (279 + 128 * u, 129 + 58 * v))
for v in (0.006, 0.987):
    patch(
        "Hood return",
        lambda u, t: hood(u, v).lerp(
            pt(0.175 * sin((u - 0.5) * pi), -0.073, 1.54 - 0.221 * v), t
        ),
        44,
        11,
        rear,
        lambda u, t: (322 + 33 * u, 175 + 15 * t),
    )
for v in (0.081, 0.16, 0.451, 0.989):
    tube(lambda u: hood(u, v), 0.008, sea, 55)
for j in range(3):

    def tie(u, v):
        a = u * tau
        r = 0.094 + 0.018 * j + 0.007 * sin(7 * a + j) + 0.023 * v + 0.012 * sin(pi * v)
        return pt(
            r * sin(a),
            r * cos(a) + 0.014,
            1.604
            - 0.016 * j
            - 0.052 * v
            + 0.019 * sin(a + 2 * j)
            - 0.044 * cos(a)
            + 0.006 * cos(6 * a - 4 * v),
        )

    patch(
        "Canvas scarf",
        tie,
        81,
        15,
        front,
        lambda u, v: (316 + 13 * sin(u * tau), 104 + 11 * v),
    )
    tube(lambda u: tie(u, 0.901), 0.0035, hemp, 78)
for s in (-1, 1):

    def loose(u, v):
        return pt(
            -0.032 + 0.046 * s * v + 0.05 * (u - 0.5),
            0.172 + 0.039 * v + 0.01 * sin(u * 7 + 4 * v),
            1.566 - v * (0.241 + 0.016 * sin(14 * u) - 0.052 * s),
        )

    patch("Kerchief", loose, 14, 27, front, lambda u, v: (305 + 7 * u, 132 + 35 * v))
    tufts(lambda u: loose(u, 1), 17, 0.0011, [straw, cream, hemp])
for j in range(3):

    def knot(u, v):
        a = u * tau
        return pt(
            -0.042 + 0.027 * cos(a) + 0.017 * (v - 0.5),
            0.175 + 0.028 * sin(a) + 0.005 * sin(3 * a),
            1.548 + 0.016 * (j - 1) + 0.024 * (v - 0.5) - 0.017 * cos(a),
        )

    patch(
        "Reef knot",
        knot,
        29,
        8,
        front,
        lambda u, v: (313 + 7 * sin(tau * u), 122 + 7 * v),
    )
    tube(lambda u: knot(u, 0.921), 0.0029, hemp, 31)
oval(pt(-0.042, 0.17, 1.549), X * 0.026, Y * 0.031, Z * 0.037, hemp, 14)
for i in range(3):
    tube(
        lambda t: pt(
            -0.066 + 0.05 * t,
            0.165 + 0.013 * i + 0.005 * sin(t * pi),
            1.571 - 0.021 * t + 0.017 * sin(pi * t),
        ),
        0.0041,
        hemp,
        19,
    )


def strap(u, v):
    return pt(
        0.129 - 0.277 * v + 0.051 * (u - 0.5),
        -0.112 - 0.128 * sin(pi * min(1, v * 1.31)) - 0.067 * v,
        1.548 - 0.462 * v,
    )


patch("Sling", strap, 11, 38, rear, lambda u, v: (366 - 31 * v + 8 * u, 144 + 87 * v))
for u in (0.021, 0.963):
    tube(lambda t: strap(u, t), 0.0035, reed[1], 39)
for i in range(6):
    bead(strap(0.472, 0.173 + i * 0.097) - toward * 0.002, 0.0041, iron)
ring(strap(0.5, 0.821), X * 0.029 + Z * 0.019, Z * 0.026 - X * 0.013, 0.004, brass)

brush.bone = "Root"
oval(hip, 0.187 * X, 0.17 * Y, 0.161 * Z, reed[1], 24)
# Eight gores open at the apron. The back hem hangs lower than the front.
for i in range(8):
    brush.bone = f"Rear drape.{i}"
    for j in range(2):

        def skirt(u, v):
            a = (i + 1.209 * (u - 0.5) - 0.085 * j) * 0.629 + (0.29 if i < 4 else 0.959)
            r = (
                0.18
                + 0.031 * j
                + 0.241 * v
                + 0.017 * cos(19 * a + 2 * v)
                + 0.012 * cos(37 * a - 7 * v)
            )
            drop = (
                0.714
                + 0.063 * cos(a)
                - 0.044 * j
                + 0.021 * sin(13 * a)
                + 0.013 * cos(56 * a)
            )
            return pt(r * sin(a), -r * 0.834 * cos(a), 1.124 - v * drop)

        patch(
            "Split storm coat",
            skirt,
            32,
            29,
            rear,
            lambda u, v: (312 + 19 * u + 11 * cos(i), 317 + 143 * v),
        )
        tube(lambda t: skirt(t, 1), 0.005, midnight, 34)
        tufts(lambda t: skirt(t, 1), 11, 0.0015, [midnight, sea, reed[2]])
        if j and i in (3, 4):
            tube(lambda t: skirt(1 if i == 3 else 0, t), 0.005, sea, 36)
            repair(lambda t: skirt(0.421 + 0.24 * t, 0.611 + 0.137 * t), 7, X, hemp)
brush.bone = "Rear drape.0"


def vent(u, v):
    a = (u - 0.5) * 1.206
    r = 0.194 + 0.226 * v + 0.018 * cos(17 * a + 4 * v) + 0.013 * cos(41 * a - 3 * v)
    return pt(
        r * sin(a),
        -r * 0.851 * cos(a),
        1.112 - v * (0.769 + 0.016 * sin(14 * a) + 0.01 * sin(51 * a)),
    )


patch("Storm flap", vent, 49, 31, rear, lambda u, v: (317 + 41 * u, 314 + 123 * v))
tube(lambda u: vent(u, 1), 0.004, midnight, 51)
tufts(lambda u: vent(u, 1), 24, 0.0014, [midnight, sea, reed[2]])
brush.bone = "Tabard"


def apron(u, v):
    a = 1.585 * (u - 0.5)
    r = 0.229 + 0.172 * v + 0.012 * sin(u * 25 + 4 * v)
    return pt(
        r * sin(a),
        r * cos(a),
        1.107 - v * (0.516 + 0.017 * sin(14 * u) + 0.008 * cos(44 * u)),
    )


patch("Calico apron", apron, 44, 31, front, lambda u, v: (316 + 76 * u, 358 + 63 * v))
tufts(lambda t: apron(t, 1), 33, 0.0014, [hemp, oak, reed[1]])
for u in (0.067, 0.109, 0.923):
    tube(lambda t: apron(u, t), 0.0021, oak, 28)
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(0.222 * cos(a), 0.213 * sin(a), 1.058 + 0.061 * v + 0.007 * cos(6 * a))


patch(
    "Hide belt",
    belt,
    61,
    13,
    rear,
    lambda u, v: (352 + 31 * sin(u * tau), 222 + 13 * v),
)
for v in (0.01, 0.983):
    tube(lambda u: belt(u, v), 0.0043, oak, 66)
ring(pt(-0.013, 0.219, 1.09), 0.046 * X, 0.031 * Z, 0.0062, brass)
tube(lambda t: pt(-0.061 + 0.051 * t, 0.222, 1.09), 0.0043, brass)


def shell(p, w, h, d):
    def fan(u, v):
        a = 1.98 * (u - 0.5)
        return (
            p
            + v * (w * sin(a) + h * cos(a))
            + d * (0.311 + 0.638 * sin(v * 2.71) + 0.114 * cos(u * 67)) * v
        )

    brush.grid("Scallop", fan, 36, 11, pearl)
    for i in range(10):
        tube(lambda v: fan(i / 9, v), lambda t: 0.00053 + 0.001 * t, rose, 9)
    tube(lambda t: fan(t, 1), 0.0017, cream, 39)


brush.bone = "Net"


def net(t, a):
    r = 0.016 + 0.044 * t + 0.022 * sin(t * pi * 3) ** 2
    return pt(
        -0.184 - 0.064 * t + r * sin(a),
        0.181 + 0.089 * t + r * cos(a),
        1.098 - 0.327 * t,
    )


for i in range(7):
    for s in (-1, 1):
        tube(lambda t: net(t, tau * (i / 7 + s * 0.831 * t)), 0.0021, hemp, 46)
for i in range(3):
    p = net(0.964, i * 2)
    shell(p, 0.069 * X, -Z * (0.071 + 0.013 * i), toward * 0.014)
tube(lambda t: pt(-0.171 + 0.087 * t, 0.21 + 0.096 * t, 1.081 - 0.231 * t), 0.002, hemp)
shell(pt(-0.084, 0.306, 0.85), 0.046 * X, -Z * 0.06, toward * 0.019)
brush.bone = "Buttons"


def pouch(u, v):
    a = tau * u
    return pt(
        0.142 + (0.111 + 0.009 * sin(8 * a + v)) * cos(a),
        0.223 + 0.064 * sin(a) + 0.031 * v,
        1.002 - 0.172 * v + 0.008 * sin(4 * a),
    )


patch(
    "Finds", pouch, 39, 22, front, lambda u, v: (343 + 16 * sin(tau * u), 313 + 29 * v)
)
for v in (0.02, 0.323, 0.962):
    tube(lambda u: pouch(u, v), 0.004, oak, 39)
oval(pt(0.14, 0.256, 0.837), 0.114 * X, 0.067 * Y, 0.023 * Z, reed[1])
for i in range(6):
    p = pt(0.066 + 0.029 * i, 0.236 + 0.029 * sin(i * 5), 1.031 + 0.021 * cos(i * 3))
    oval(p, 0.031 * X, 0.007 * Y, 0.03 * Z, pearl, 16)
    ring(p + toward * 0.006, 0.024 * X, 0.024 * Z, 0.0016, rose, 17)
    for s in (-1, 1):
        bead(p + pt(0.006 * s, 0.007, 0), 0.0031, ash)
for i in range(2):
    tube(
        lambda t: pt(0.119 + 0.052 * i, 0.284 + 0.043 * t, 0.98 - 0.151 * t), 0.008, oak
    )
    bead(pt(0.119 + 0.052 * i, 0.302, 0.94), 0.008, brass)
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
    # when she crouches over the spindle.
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
        lambda u, v: (419 + 11 * sin(tau * u), 613 - 37 * v),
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
    sign = int(s)
    brush.bone = "Arm." + s

    def linen(u, v):
        return (
            0.076
            + 0.019 * sin(pi * u)
            + 0.009 * sin(7 * v * tau + 13 * u)
            + 0.006 * cos(v * tau * 11 + 8 * u)
        )

    sleeve = arc(a + Z * 0.029, e - Z * 0.011, linen, Y)
    patch(
        "Blouse",
        sleeve,
        32,
        46,
        front,
        lambda u, v: (405 + 7 * sin(v * tau), 190 + 45 * u),
    )
    oval(a, 0.073 * X, 0.073 * Y, 0.076 * Z, reed[1])
    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (297 + 6 * sin(tau * v), 188 + 31 * t),
    )
    for j in range(2):

        def cuff(u, v):
            return (
                sleeve(0.689 + 0.112 * j + 0.14 * u + 0.054 * cos(tau * v * 3 + j), v)
                + 0.011 * sin(pi * u) * (sleeve(0.952, v) - e).normalized()
            )

        patch(
            "Gathered cuff",
            cuff,
            11,
            49,
            front,
            lambda u, v: (422 + 5 * cos(v * tau), 229 + 19 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.069 * X, 0.067 * Y, 0.069 * Z, sea, 19)
    patch(
        "Knotted wrist",
        arc(
            e,
            w,
            lambda t, v: 0.039
            + 0.006 * sin(t * 5)
            - 0.01 * t
            + 0.002 * sin(4 * tau * v + 5 * t),
            Y,
        ),
        24,
        31,
        front,
        lambda t, v: (403 + 4 * sin(v * tau) + 5 * t, 231 + 12 * t),
    )

    def cuff(u, v):
        return arc(e, w, lambda t, v: 0.077 + 0.009 * sin(26 * t + tau * v * 5), Y)(
            0.763 * u, v
        )

    patch(
        "Woven sleeve",
        cuff,
        16,
        33,
        front,
        lambda u, v: (428 + 6 * cos(v * tau), 226 + 19 * u),
    )
    tufts(lambda v: cuff(1, v), 17, 0.0018, [midnight, oak, straw])
    bracer = arc(e, w, lambda t, v: 0.037 + 0.004 * cos(44 * t + tau * v * 2), Y)
    for j in range(7):
        tube(
            lambda t: bracer(0.593 + j * 0.058 + 0.037 * cos(t * tau + 3 * j), t),
            0.005,
            [brass, oak, tin, reed[1], gilt, iron, brass][j],
            31,
        )
    brush.bone = "Hand." + s
    oval(w, X * 0.035, Y * 0.033, Z * 0.037, skin, 17)
    if sign == -1:
        oval(
            hand + pt(-0.018, -0.026, 0.013), X * 0.054, Y * 0.026, Z * 0.034, skin, 21
        )
    else:
        oval(
            tray + pt(0.012, -0.014, -0.001), X * 0.055, Y * 0.049, Z * 0.031, skin, 21
        )
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        r = [0.0098, 0.01017, 0.00956, 0.00859][j]
        if sign == -1:
            x = 0.031 - 0.021 * j
            control = [
                pt(x, -0.028, 0.023),
                pt(x + 0.001, -0.007, 0.037),
                pt(x + 0.003, 0.018, 0.028),
                pt(
                    x + 0.009 - 0.002 * j, 0.026 + 0.003 * sin(2 * j), 0.013 - 0.005 * j
                ),
                pt(x + 0.014 - 0.004 * j, 0.022, -0.011 - 0.002 * j),
                pt(x + 0.019 - 0.005 * j, 0.011 - 0.004 * j, -0.018 - 0.002 * j),
            ]
            n = toward * 0.738 - Z * 0.677
        else:
            y = 0.032 - 0.021 * j
            control = [
                pt(0.023, y, -0.003),
                pt(0.009, y, -0.01),
                pt(-0.021, y, -0.014),
                pt(-0.046, y, -0.007),
                pt(-0.072 + 0.003 * j, y + 0.004, 0.001),
                pt(-0.089 + 0.003 * j, y + 0.006, 0.011),
            ]
            n = -Z

        def finger(t):
            return h + wave(control, t)

        tube(
            finger,
            lambda t: r * (1.091 - 0.351 * t + 0.079 * cos(10 * pi * t)),
            skin,
            27,
        )
        for t in (0.18, 0.394, 0.6, 0.801, 1):
            bead(finger(t), r * (1.113 - 0.341 * t), skin)
        oval(
            finger(0.837) + n * 0.008, 0.0057 * X, 0.002 * n, 0.0061 * n.cross(X), rose
        )
    brush.bone = "Thumb." + s
    control = (
        [
            pt(-0.024, -0.038, 0),
            pt(0.006, -0.035, -0.007),
            pt(0.031, -0.025, -0.013),
            pt(0.052, -0.004, -0.016),
            pt(0.056, 0.013, -0.005),
        ]
        if sign == -1
        else [
            pt(0.012, 0.011, 0.001),
            pt(0.015, 0.026, 0.022),
            pt(0.003, 0.031, 0.042),
            pt(-0.019, 0.029, 0.048),
            pt(-0.036, 0.023, 0.043),
        ]
    )
    tube(lambda t: h + wave(control, t), lambda t: 0.019 - 0.009 * t, skin, 23)
    bead(h + control[-1], 0.011, skin)
    oval(h + control[-1] + Z * 0.01, 0.007 * X, 0.006 * Y, 0.002 * Z, rose)
brush.bone = "Tray"


# A saucer cut from an oyster shell, with alternating bands of nacre.
def saucer(u, v):
    a = tau * u
    r = 0.091 * v * (1 + 0.066 * sin(5 * a) + 0.026 * sin(24 * a))
    return drill + pt(
        0.967 * r * cos(a), 0.819 * r * sin(a), 0.026 * v * v + 0.004 * v * cos(a * 9)
    )


brush.grid("Oyster cup", saucer, 69, 19, pearl)
for v in (0.839, 0.925, 0.985):
    tube(lambda u: saucer(u, v), 0.00231, rose if v < 0.98 else cream, 71)
oval(drill - Z * 0.002, 0.082 * X, 0.069 * Y, 0.021 * Z, oak, 25)
for i in range(3):
    a = 2 * pi * i / 3 + 0.56
    p = drill + pt(0.049 * cos(a), 0.048 * sin(a), 0.014)
    oval(p, 0.021 * X, 0.021 * Y, 0.006 * Z, pearl, 17)
    for s in (-1, 1):
        bead(p + pt(s * 0.004, 0, 0.006), 0.0026, ash)
brush.bone = "Spindle"
tube(
    lambda t: drill + Z * 0.233 * t,
    lambda t: 0.008 + 0.004 * sin(5 * t * pi) ** 2,
    hemp,
    38,
)
for z in (0.028, 0.039, 0.071, 0.142, 0.193, 0.218):
    ring(drill + Z * z, X * 0.012, Y * 0.012, 0.0036, brass if z < 0.187 else oak, 16)
for i in range(2):
    tube(
        lambda t: drill
        + pt(
            0.011 * cos(t * tau + i * 3),
            0.011 * sin(t * tau + i * 3),
            0.152 + 0.041 * t,
        ),
        0.00191,
        reed[1],
        18,
    )
oval(drill + Z * 0.229, 0.016 * X, 0.016 * Y, 0.022 * Z, pearl, 19)
brush.bone = "Implement"


def bend(t):
    u = max(0, (t - 0.322) / 0.678)
    return hand + pt(-0.101 + 0.461 * t, -0.048 * sin(pi * u), 0.081 * sin(pi * u))


tube(bend, lambda t: 0.014 - 0.007 * t, oak, 61)
for j in range(6):
    a = j * tau / 6
    tube(
        lambda t: bend(t) + pt(0, cos(a + 3 * t), sin(a + 3 * t)) * (0.014 - 0.007 * t),
        0.00136,
        reed[j % 5],
        53,
    )
for i in range(16):
    p = bend(i * 0.019 + 0.024)
    ring(p, Y * 0.014, Z * 0.014, 0.004, brass if i in (0, 1, 15) else reed[i % 3], 17)
for t in (0, 1):
    bead(bend(t), 0.015 if not t else 0.012, brass)
# The cord slides parallel to its chord, tangent to the spindle drum.
tube(lambda t: hand + pt(0.04 + 0.32 * t, 0.011, 0), 0.0026, cream)
brush.bone = "Tray"
tube(
    lambda t: drill + pt(0.013 * sin(t * tau), 0.013 * cos(t * tau), 0.101 + 0.006 * t),
    0.0025,
    cream,
    27,
)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    tread = stride**2
    breath = float(name == "Idle") * sin(p * 2)
    # A gull's cry breaks the rhythm of her work. Check the coast.
    cut = beat("Idle", 0.021, 0.159, 0.46, 0.591)
    check = beat("Idle", 0.157, 0.369, 0.497, 0.693)
    watch = beat("Idle", 0.492, 0.701, 0.827, 0.997)
    # Pull the cord twice, turn the elbow out to lock the shell in
    # the palm, and step up behind both wrists on the next stroke.
    wind = beat("Attack", 0, 0.132, 0.223, 0.413)
    draw = beat("Attack", 0.106, 0.262, 0.299, 0.48)
    plant = beat("Attack", 0.253, 0.491, 0.681, 0.955)
    step = beat("Attack", 0.253, 0.352, 0.389, 0.491) + beat(
        "Attack", 0.681, 0.797, 0.831, 0.955
    )
    drive = beat("Attack", 0.302, 31 / 60, 31 / 60, 0.72)
    tail = beat("Attack", 0.513, 0.638, 0.682, 0.826)
    catch = beat("Attack", 0.677, 0.802, 0.831, 0.989)
    recoil = beat("Hit", 0, 0.144, 0.223, 0.581)
    brace = beat("Hit", 0.116, 0.37, 0.509, 0.849)
    restore = beat("Hit", 0.436, 0.719, 0.767, 0.986)
    # Polish the last button and turn the mother-of-pearl into the light.
    finish = beat("Victory", 0.016, 0.16, 0.292, 0.441)
    lift = beat("Victory", 0.272, 0.647)
    glint = beat("Victory", 0.483, 0.731, 0.819, 0.981)
    smile = beat("Victory", 0.667, 0.899)
    # Tuck the drill to the chest and stoop over the fragile shells.
    tuck = beat("Yield", 0.023, 0.249)
    sigh = beat("Yield", 0.121, 0.337, 0.411, 0.762)
    sink = beat("Yield", 0.271, 0.836)
    bow = beat("Yield", 0.622, 0.976)
    shift = pt(
        0.032 * stride
        - 0.019 * cut
        + 0.049 * check
        - 0.029 * watch
        - 0.072 * wind
        + 0.043 * draw
        - 0.022 * plant
        - 0.021 * drive
        + 0.057 * tail
        - 0.039 * catch
        - 0.107 * recoil
        + 0.042 * brace
        + 0.068 * restore
        - 0.046 * finish
        + 0.044 * lift
        - 0.038 * glint
        + 0.029 * tuck
        - 0.038 * sigh
        + 0.065 * sink,
        0.015 * tread
        + 0.026 * cut
        - 0.061 * watch
        - 0.044 * wind
        - 0.059 * draw
        + 0.133 * plant
        + 0.276 * drive
        + 0.061 * tail
        - 0.083 * recoil
        + 0.051 * restore
        + 0.042 * finish
        - 0.057 * lift
        + 0.034 * glint
        - 0.029 * tuck
        - 0.068 * sink
        + 0.039 * bow,
        0.007 * breath
        - 0.031 * tread
        - 0.029 * cut
        - 0.027 * check
        + 0.011 * watch
        - 0.094 * wind
        - 0.017 * draw
        - 0.066 * plant
        - 0.052 * drive
        - 0.074 * tail
        - 0.056 * catch
        - 0.029 * recoil
        - 0.089 * brace
        - 0.036 * finish
        + 0.011 * lift
        - 0.018 * smile
        - 0.048 * tuck
        - 0.049 * sigh
        - 0.18 * sink
        - 0.051 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.139 * stride
        - 0.083 * cut
        + 0.111 * check
        - 0.204 * watch
        - 0.223 * wind
        - 0.198 * draw
        + 0.136 * drive
        + 0.254 * tail
        - 0.154 * catch
        - 0.359 * recoil
        + 0.141 * brace
        + 0.176 * restore
        - 0.131 * finish
        + 0.23 * lift
        + 0.119 * glint
        + 0.17 * tuck
        - 0.191 * sigh
        + 0.129 * bow
    )
    pitch = (
        0.018 * breath
        + 0.064 * tread
        + 0.069 * cut
        + 0.101 * check
        - 0.085 * watch
        + 0.147 * wind
        - 0.204 * draw
        + 0.389 * drive
        + 0.304 * tail
        - 0.174 * recoil
        + 0.204 * brace
        + 0.118 * finish
        - 0.126 * lift
        + 0.072 * glint
        + 0.095 * tuck
        + 0.116 * sigh
        + 0.217 * sink
        + 0.313 * bow
    )
    lean = (
        0.049 * stride
        - 0.056 * cut
        + 0.091 * check
        - 0.108 * watch
        - 0.127 * wind
        - 0.068 * draw
        + 0.042 * drive
        + 0.134 * tail
        - 0.206 * recoil
        + 0.072 * restore
        - 0.092 * finish
        + 0.073 * lift
        - 0.107 * glint
        - 0.126 * tuck
        + 0.108 * sink
        + 0.067 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    target_head = (
        Q(
            Z,
            -0.375 * walk
            - 0.269 * cut
            - 0.466 * check
            - 0.803 * watch
            - 0.516 * wind
            - 0.238 * draw
            - 0.277 * plant
            - 0.166 * drive
            - 0.112 * tail
            - 0.463 * catch
            + 0.166 * recoil
            - 0.448 * brace
            - 0.401 * finish
            - 0.171 * lift
            + 0.268 * glint
            - 0.349 * tuck
            - 0.259 * sigh
            + 0.194 * bow,
        )
        @ Q(
            X,
            0.024 * breath
            + 0.139 * walk
            + 0.349 * cut
            + 0.456 * check
            - 0.139 * watch
            + 0.473 * wind
            + 0.318 * plant
            + 0.107 * drive
            + 0.256 * tail
            + 0.243 * catch
            - 0.161 * recoil
            + 0.511 * brace
            + 0.539 * finish
            + 0.064 * lift
            - 0.227 * glint
            + 0.094 * smile
            + 0.318 * tuck
            + 0.31 * sigh
            + 0.153 * sink
            + 0.371 * bow,
        )
        @ Q(
            Y,
            0.031 * stride
            + 0.099 * check
            - 0.128 * watch
            - 0.114 * wind
            + 0.086 * draw
            - 0.121 * recoil
            + 0.134 * glint
            - 0.207 * smile
            - 0.091 * bow,
        )
    )
    key("Head", spine.inverted() @ target_head)
    drift = (
        0.041 * breath
        + 0.196 * stride
        - 0.078 * cut
        + 0.061 * check
        - 0.104 * watch
        - 0.201 * wind
        + 0.163 * draw
        + 0.247 * drive
        - 0.274 * tail
        + 0.161 * catch
        - 0.209 * recoil
        + 0.194 * brace
        - 0.181 * restore
        + 0.149 * finish
        - 0.164 * lift
        + 0.193 * glint
        - 0.037 * smile
        + 0.089 * sigh
        - 0.139 * bow
    )
    for j in range(8):
        a = tau * j / 8
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.21 * stride * sin(a)
                + 0.46 * drift
                - 0.185 * plant
                - 0.161 * drive
                - 0.147 * tail
                - 0.106 * restore
                - 0.218 * sink
                + 0.212 * cos(a) * sink,
            )
            @ Q(
                Y,
                -0.054 * stride
                - sin(a)
                * (
                    0.092 * tread
                    + 0.118 * wind
                    + 0.192 * plant
                    + 0.097 * brace
                    + 0.16 * sink
                ),
            ),
        )
    key(
        "Tabard",
        Q(
            X,
            0.41 * drift
            - 0.198 * tread
            - 0.189 * wind
            - 0.254 * plant
            - 0.241 * drive
            - 0.197 * tail
            - 0.139 * brace
            - 0.481 * sink,
        )
        @ Q(
            Y,
            0.139 * stride
            + 0.13 * wind
            + 0.11 * drive
            - 0.145 * tail
            + 0.094 * finish
            - 0.099 * sigh,
        ),
    )
    key(
        "Net",
        Q(
            X,
            0.71 * drift
            - 0.18 * tread
            - 0.217 * wind
            - 0.312 * plant
            - 0.081 * drive
            - 0.176 * restore
            - 0.48 * sink,
        )
        @ Q(
            Y,
            0.089 * stride
            + 0.168 * drive
            - 0.106 * tail
            - 0.141 * recoil
            - 0.101 * sigh,
        ),
    )
    key(
        "Buttons",
        Q(
            X,
            0.491 * drift
            - 0.163 * tread
            - 0.141 * plant
            - 0.113 * drive
            - 0.162 * brace
            - 0.399 * sink,
        )
        @ Q(Y, 0.042 * stride - 0.102 * drive + 0.124 * tail + 0.136 * sigh),
    )
    key(
        "Braid",
        target_head.inverted()
        @ spine
        @ Q(X, -0.257 * drift - 0.062 * check - 0.126 * drive - 0.159 * bow)
        @ Q(Y, 0.037 * stride + 0.064 * plant),
    )
    key(
        "Plait",
        Q(
            X,
            -0.17 * walk * cos(p)
            + 0.159 * wind
            - 0.167 * draw
            + 0.242 * drive
            - 0.221 * tail
            + 0.153 * brace
            + 0.118 * glint
            - 0.132 * sigh,
        )
        @ Q(Y, 0.472 * drift + 0.077 * lift),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.468 * plant, 0.069 * step) if s == "-1" else V())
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
    # Solve both arms around one shared frame. Sliding the bow along
    # the cord changes spindle phase, never the distance to its rim.
    slide = (
        0.076 * cut * sin(4 * p)
        - 0.078 * wind
        + 0.092 * draw
        - 0.041 * drive
        - 0.086 * tail
        + 0.067 * catch
        + 0.039 * brace
        + 0.088 * finish * sin(4 * p)
        - 0.071 * lift
        - 0.071 * tuck
    )
    orient = (
        Q(
            Z,
            0.077 * stride
            + 0.11 * check
            - 0.117 * watch
            - 0.216 * wind
            - 0.289 * draw
            - 0.941 * drive
            - 0.181 * tail
            + 0.153 * catch
            - 0.224 * recoil
            + 0.303 * brace
            + 0.134 * finish
            + 0.291 * lift
            + 0.207 * glint
            - 0.249 * tuck
            + 0.118 * bow,
        )
        @ Q(
            X,
            0.051 * stride
            + 0.103 * check
            - 0.087 * wind
            - 0.268 * draw
            + 0.342 * drive
            + 0.263 * tail
            - 0.199 * recoil
            + 0.156 * brace
            - 0.209 * lift
            + 0.218 * glint
            - 0.093 * tuck
            + 0.224 * bow,
        )
        @ Q(
            Y,
            0.086 * stride
            - 0.053 * cut
            + 0.083 * check
            - 0.104 * watch
            - 0.212 * wind
            - 0.259 * draw
            + 0.182 * drive
            + 0.376 * tail
            - 0.269 * recoil
            + 0.18 * brace
            + 0.139 * lift
            - 0.274 * glint
            - 0.234 * tuck,
        )
    )
    center = pt(0, 0.362, 1.279)
    goal = center + pt(
        -0.085 * stride
        - 0.029 * cut
        + 0.046 * check
        - 0.071 * watch
        - 0.129 * wind
        - 0.071 * draw
        - 0.141 * drive
        + 0.124 * tail
        - 0.037 * catch
        - 0.116 * recoil
        + 0.141 * brace
        - 0.051 * finish
        + 0.093 * lift
        + 0.051 * glint
        - 0.078 * tuck
        + 0.069 * sink,
        0.063 * tread
        + 0.034 * cut
        + 0.069 * check
        - 0.049 * watch
        + 0.068 * wind
        + 0.061 * draw
        + 0.479 * drive
        + 0.192 * tail
        + 0.081 * catch
        - 0.061 * recoil
        + 0.112 * brace
        + 0.049 * finish
        + 0.092 * lift
        + 0.031 * glint
        - 0.037 * tuck
        + 0.136 * sink
        + 0.146 * bow,
        0.013 * breath
        + 0.026 * tread
        - 0.036 * cut
        + 0.091 * check
        - 0.103 * watch
        - 0.071 * wind
        + 0.218 * draw
        + 0.068 * drive
        - 0.086 * tail
        - 0.041 * catch
        + 0.124 * recoil
        + 0.088 * brace
        - 0.067 * restore
        - 0.049 * finish
        + 0.237 * lift
        + 0.086 * glint
        + 0.098 * tuck
        - 0.067 * sigh
        - 0.141 * sink
        - 0.201 * bow,
    )
    for _ in range(6):
        for s, (a, e, w, h) in arms.items():
            target = hip + spine @ (a - hip)
            delta = (
                goal + orient @ (w - center + X * (slide if s == "-1" else 0)) - target
            )
            excess = delta.length - (e - a).length - (w - e).length + 0.001
            if excess > 0:
                goal -= delta.normalized() * excess
    for s, (a, e, w, h) in arms.items():
        wrist = spine.inverted() @ orient
        target = hip + spine.inverted() @ (
            goal + orient @ (w - center + X * (slide if s == "-1" else 0)) - hip
        )
        guide = pt(0.706 * int(s), -0.261, -0.634)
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
            0.024 * breath
            + 0.049 * stride
            + 0.051 * check
            + 0.083 * draw
            + 0.068 * drive
            + 0.093 * recoil
            - 0.061 * restore
            + 0.053 * lift
            + 0.079 * tuck
        )
        for j, d in enumerate(digits):
            key(
                d + "." + s,
                Q(X, curl * (0.814 + 0.071 * j)) if s == "-1" else Q(Y, 0.689 * curl),
            )
        key("Thumb." + s, Q(X, -0.681 * curl))
    key("Implement")
    key("Tray")
    key("Spindle", Q(Z, -slide / 0.013))


bake(rig, (104, 36, 60, 17, 74, 56), pose)
