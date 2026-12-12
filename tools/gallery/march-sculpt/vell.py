"""Rem Vell. Fit a turned portrait, wire spectacles, case and books to the Abbey illuminator."""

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
assert len(body.data.vertices) == 23558
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Map illuminator")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(6459)
front = paint("Abbey", folder / "march-concepts/rem_vell.webp")
rear = paint("Night birds", folder / "march-back-paintings/rem_vell-rear.webp")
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
    material("Wisps " + str(i), (0.023 * k, 0.016 * k, 0.012 * k))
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
pivot = pt(0.002, 0.019, 1.722)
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
tube_axis = pt(0.626, 0.629, 0.46).normalized()
arms = {
    "-1": (
        pt(-0.187, 0.004, 1.462),
        pt(-0.389, 0.099, 1.174),
        pt(-0.283, 0.343, 1.206),
        pt(-0.181, 0.313, 1.249),
    ),
    "1": (
        pt(0.191, 0.013, 1.464),
        pt(0.466, 0.153, 1.377),
        pt(0.462, 0.25, 1.646),
        pt(0.459, 0.267, 1.741),
    ),
}
handles = {"-1": Z, "1": tube_axis}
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


scope = arms["1"][3]
book = pt(-0.194, 0.242, 1.268)
place("Implement", scope, scope + tube_axis * 0.194, "Hand.1")
place("Book", book, book + Z * 0.146, "Hand.-1")
place("Scrolls", pt(0.209, 0.014, 1.077), pt(0.234, 0.013, 0.856), "Root")
place("Atlas", pt(-0.198, 0.104, 1.09), pt(-0.216, 0.16, 0.743), "Root")
place("Flasks", pt(0.091, 0.172, 1.055), pt(0.123, 0.202, 0.861), "Root")
place("Apron", pt(0.044, 0.201, 1.093), pt(0.074, 0.267, 0.546), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.191 * sin(a), -0.174 * cos(a), 1.082)
    place(f"Rear drape.{j}", p, p - Z * 0.611, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# The painted eye line is only eleven pixels across in the 660 px study,
# with a seven-pixel rise. First recover a neutral facial frame from
# both sockets, the crown and chin; then fit the sitter's lifted gaze.
view = Q(Z, 0.257) @ Q(Y, -0.063) @ Q(X, -0.163)
origin = pivot + pt(0.011, 0.076, 0.023)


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
        # Preserve his long nose but compress the false chin depth.
        q.z *= 0.817
        q.y *= 0.861
        v.co = origin + view @ q
    brush.eyes(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "rem_vell",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    3.128,
    False,
    0.547,
    0.00534,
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
        1.652 + 0.048 * abs(2 * t - 1),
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
    target = V((326 + 14 * q, 660 - 75 - 8 * q))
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
            1.841 - 0.049 * abs(u - 0.5),
        ),
        v,
    )


def brow_paint(u, v):
    return skin_uv[rim[round(u * 14)]].lerp(V((329 + 9 * u, 611)), v)


def painted(co):
    return co.x, 660 - co.y


bridge = patch(
    "Brow to hairline", temple, 14, 8, front, lambda u, v: painted(brow_paint(u, v))
)
surfaces = [jawmesh, bridge]
skull = pt(0, 0.002, 1.74)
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
        return painted(src.lerp(V((323 + 5 * v, 589 - 6 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.089 * s, 0.012 + -0.021 * s, -0.011)
    for j in range(21):
        p = ear + pt(0.001 * s, 0.058 - 0.061 * j / 20, 0.064)
        q = ear + pt(
            -0.005 * s, 0.044 - 0.028 * j / 20, -0.013 - 0.012 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.007 * sin(t * pi) + 0.004 * cos(12 * t + j)),
                0.009 * sin(t * 8 + j * 0.42),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0025 - 0.0016 * t,
            rng.choice(wisps + silver[:2]),
            14,
        )

    # Rim and concha are visible edge-on over the cheek in profile.
    ring(ear + X * s * 0.012, Y * 0.016, Z * 0.024, 0.0038, skin)
    oval(ear + X * s * 0.013, 0.002 * X, 0.011 * Y, 0.019 * Z, shadow)
    ring(ear + X * s * 0.015, Y * 0.009, Z * 0.014, 0.0028, skin)
    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)
    ring(ear + toward * 0.011, 0.011 * X, 0.022 * Z, 0.0033, skin)
    oval(ear + toward * 0.017, 0.009 * X, 0.004 * Y, 0.014 * Z, shadow)
for indices in [(107, 66, 105, 63, 70), (336, 296, 334, 293, 300)]:
    for j in range(8):

        def brow(t):
            return V(at(t, [face[i] for i in indices])) + pt(
                0.0015 * j * t,
                0.004 + 0.001 * sin(6 * t + j),
                0.00062 * j - 0.002 + 0.003 * sin(4 * t + j * 0.17),
            )

        tube(brow, lambda t: 0.0017 * sin(pi * t) ** 2 + 0.00031, wisps[j % 3], 14)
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
# Planished oval frames sit on the bridge; the fine inner rings and
# slivers of light describe the lens without obscuring either iris.
Rx, Fw, Uz = view @ X, view @ toward, view @ Z


def lens(s, t):
    a = t * tau
    return (
        origin
        + Rx * (0.035 * s + 0.029 * cos(a))
        + Fw * (0.029 - 0.002 * s * cos(a))
        + Uz * (0.023 * sin(a) - 0.002)
    )


for s in (-1, 1):
    tube(lambda t: lens(s, t), 0.0025, ash, 37)
    tube(lambda t: lens(s, t) + Fw * 0.0018, 0.00073, brass, 39)
    tube(
        lambda t: lens(s, 0.192 + t * 0.13) + Fw * 0.0024,
        lambda t: 0.0009 * sin(t * pi),
        silver[3],
        14,
    )
    hinge = lens(s, 0.5 if s == -1 else 0)
    bead(hinge, 0.0043, brass)
    ear = skull + pt(0.089 * s, 0.012 - 0.021 * s, -0.011)
    tube(
        lambda t: hinge.lerp(ear + Z * 0.011, t)
        + pt(0.008 * s * sin(pi * t), 0, 0.012 * sin(pi * t)),
        0.0027,
        ash,
        21,
    )
tube(
    lambda t: lens(-1, 0).lerp(lens(1, 0.5), t)
    + Fw * 0.011 * sin(t * pi)
    + Uz * 0.008 * sin(t * pi),
    0.002,
    brass,
)
# Dark stubble lies against both cheeks. Leave the chin point and
# both corners of the lip exposed between the short hooked curls.
for s in (-1, 1):
    jaw = [234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152]
    lip = [2, 97, 40, 39, 61, 146]
    if s == 1:
        jaw = [pairs[i] for i in jaw]
        lip = [pairs[i] for i in lip]
    for j in range(88):
        u = j / 87
        p = V(at(u, [face[i] for i in jaw]))
        root = p + pt(-0.006 * s, 0.003 + 0.004 * u, 0.012 + 0.007 * sin(j * 7))
        tube(
            lambda t: root.lerp(p, t)
            + pt(
                s * 0.005 * sin(pi * t),
                0.009 * sin(pi * t) + 0.002 * cos(9 * t + j),
                -0.017 * t + 0.003 * sin(7 * t + j),
            ),
            lambda t: 0.0029 - 0.002 * t,
            rng.choice(wisps if j % 6 else silver[:2]),
            9,
        )
    for j in range(19):
        tube(
            lambda t: V(at(t, [face[i] for i in lip]))
            + pt(
                s * t * j * 0.00077,
                0.005 + 0.004 * sin(t * pi),
                -0.00046 * j - 0.014 * t * t + 0.002 * cos(j + 6 * t),
            ),
            lambda t: 0.0021 - 0.0017 * t,
            rng.choice(wisps),
            14,
        )


# A left part, flyaways at the ear and loose waves behind the collar.
def crown(u, v):
    a = u * tau
    b = (1.943 - 1.055 * cos(a - 0.214) + 0.039 * sin(3 * a)) * v
    return skull + pt(
        0.101 * sin(b) * sin(a), 0.108 * sin(b) * cos(a) - 0.012, 0.123 * cos(b)
    )


brush.grid("Sable", crown, 46, 26, wisps[1])
for j in range(141):
    u = rng.random()
    phase = rng.random() * tau

    def lock(t):
        a = t * 10 + phase
        p = crown(u - 0.122 * (1 - t) ** 2 + 0.026 * sin(a), 0.031 + 0.95 * t)
        n = (p - skull).normalized()
        return (
            p
            + n * (0.009 + 0.012 * sin(a * 1.46) + 0.006 * cos(a * 2))
            + pt(0.007 * sin(a * 3), 0.007 * cos(a), 0.012 * sin(4 * a) * t)
        )

    tube(
        lock,
        lambda t: (0.0053 if j < 99 else 0.0014) * (0.687 + 0.471 * sin(pi * t)),
        rng.choice(wisps if j % 12 else silver[:2]),
        24,
    )
for s in (-1, 1):
    for j in range(37):
        u = j / 36
        p = crown(0.216 * s, 0.619)
        q = skull + pt(
            (0.091 + 0.009 * cos(13 * u)) * s,
            -0.009 - 0.064 * u,
            -0.087 - 0.026 * sin(j),
        )
        tube(
            lambda t: p.lerp(q, t)
            + pt(
                0.019 * sin(14 * t + 5 * u),
                0.018 * cos(13 * t + j),
                0.007 * sin(17 * t + j),
            ),
            lambda t: 0.0051 - 0.0039 * t,
            rng.choice(wisps),
            19,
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
    lambda t, v: (318 + 6 * sin(tau * v), 115 - 23 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.199, 0.167, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.004 * cos(14 * a + 12 * v) + 0.003 * sin(9 * a - 17 * v)
    return pt((0.881 * w + r) * cos(a), (0.843 * d + r) * sin(a), z)


patch(
    "Astronomer smock",
    bodice,
    67,
    34,
    rear,
    lambda u, v: (340 + 41 * cos(tau * u), 220 - 91 * v),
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


# A compass embroidered around the wearer's shoulder strap. Work in
# cylindrical cloth coordinates so the chart follows the pleats.
def chart(u, r):
    a = u * tau
    return bodice(0.75 + r * 0.108 * cos(a), 0.495 + r * 0.31 * sin(a)) - toward * 0.005


for r in (0.061, 0.419, 0.827, 0.896):
    tube(lambda t: chart(t, r), 0.0021 if r < 0.85 else 0.0031, brass, 58)
for i in range(32):
    u = i / 32
    tube(lambda t: chart(u, 0.794 + 0.091 * t), 0.0018, straw, 5)
    if i % 4:
        continue
    for s in (-1, 1):
        tube(lambda t: chart(u + s * 0.041 * t, 0.788 - 0.707 * t), 0.0023, brass)
    bead(chart(u, 0.567), 0.005, gilt)
for i in range(18):
    bead(chart(i / 18, 0.382 + 0.286 * sin(i * 7)), 0.0029, gilt)
for s in (-1, 1):

    def lapel(u, v):
        return bodice(
            0.25 + s * (0.01 + 0.111 * v + 0.048 * u), 0.269 + 0.573 * v
        ) + pt(0, 0.008 + 0.012 * sin(u * pi), 0.021 * u)

    patch("Lapel", lapel, 9, 28, front, lambda u, v: (375 + 8 * u, 213 - 71 * v))
    tube(lambda v: lapel(0.122, v), 0.0038, indigo, 32)
    for j in range(8):
        bead(lapel(0.247, 0.094 + j * 0.105), 0.0043, brass)

    def collar(u, v):
        a = u * pi
        r = 0.077 + 0.037 * v + 0.009 * sin(5 * a)
        return pt(
            s * r * sin(a),
            r * cos(a) + 0.019,
            1.567 - 0.053 * cos(a) - v * (0.04 + 0.079 * max(0, cos(a)) ** 4),
        )

    patch(
        "High collar",
        collar,
        32,
        11,
        front,
        lambda u, v: (315 + 8 * sin(tau * u), 122 + 8 * v),
    )
    tube(lambda u: collar(u, 0.025), 0.0038, cream, 32)
    tube(
        lambda t: pt(0.071 * s * t, 0.139 - 0.02 * t, 1.458 + 0.026 * cos(pi * t)),
        0.005,
        red,
    )
for s in (-1, 1):

    def strap(t, v):
        a = (0.25 if s > 0 else 0.75) + s * (0.311 * (t - 0.5) + 0.024 * (v - 0.5))
        return bodice(a, 0.872 - 0.767 * t) + toward * s * 0.019

    patch(
        "Travelling strap",
        strap,
        43,
        6,
        rear,
        lambda u, v: (309 + 7 * v, 144 + 12 * cos(tau * u)),
    )
    for v in [0.031, 0.968]:
        tube(lambda t: strap(t, v), 0.0037, oak, 46)
    for i in range(11):
        bead(strap(0.013 + 0.091 * i, 0.511) + toward * 0.003 * s, 0.0039, iron)
    ring(
        strap(0.691, 0.5) + toward * 0.006 * s,
        pt(0.019, 0, -s * 0.015),
        pt(0.013, 0, s * 0.018),
        0.0031,
        brass,
    )
brush.bone = "Root"
oval(hip, X * 0.189, Y * 0.17, Z * 0.144, indigo, 23)
for i in range(8):
    brush.bone = f"Rear drape.{i}"

    def skirt(u, v):
        a = tau * (i + 1.169 * (u - 0.5)) / 8
        r = (
            0.191
            + 0.141 * v
            + 0.011 * cos(17 * a + 5 * v)
            + 0.007 * sin(23 * a - 3 * v)
        )
        return pt(
            r * sin(a),
            -0.913 * r * cos(a),
            1.117
            - v * (0.629 + 0.043 * cos(a) + 0.035 * sin(4 * a) + 0.014 * sin(19 * a)),
        )

    patch(
        "Tailed smock",
        skirt,
        25,
        29,
        rear,
        lambda u, v: (
            (263 + 39 * u, 292 + 144 * v) if i % 3 else (400 + 29 * u, 342 + 99 * v)
        ),
    )
    tube(lambda u: skirt(u, 0.954), 0.0041, indigo, 29)
    tube(lambda u: skirt(u, 0.917), 0.0017, straw, 27)
    tufts(lambda u: skirt(u, 1), 14, 0.0017, [indigo, ink, oak])
    for j in range(3):
        u = (j + 0.48) / 3
        p = skirt(u, 0.869)
        for k in range(4):
            a = tau * k / 4
            tube(
                lambda t: p + pt(0.011 * t * cos(a), 0, 0.011 * t * sin(a)),
                lambda t: 0.0029 - 0.002 * t,
                brass,
                5,
            )
        bead(p, 0.0038, straw)
brush.bone = "Apron"


def apron(u, v):
    return pt(
        0.033 + (u - 0.5) * (0.132 + 0.062 * v) - 0.019 * v,
        0.197 + 0.157 * v + 0.013 * sin(tau * (2 * u + v)),
        1.099 - 0.578 * v + 0.027 * cos(4 * u),
    )


patch("Splattered bib", apron, 26, 29, rear, lambda u, v: (321 + 41 * u, 297 + 135 * v))
tube(lambda u: apron(u, 0.964), 0.0026, oak, 31)
tufts(lambda u: apron(u, 1), 21, 0.0018, [cream, straw, oak])
for j in range(26):
    r = 0.002 + 0.007 * rng.random() ** 5
    oval(
        apron(rng.random(), 0.19 + 0.764 * rng.random()) + toward * 0.003,
        X * r,
        Y * 0.002,
        Z * r * 1.28,
        ink,
        6,
    )
brush.bone = "Root"
for j in range(2):

    def belt(u, v):
        a = u * tau
        return pt(
            0.204 * cos(a),
            0.209 * sin(a),
            1.061 + 0.051 * j + 0.048 * v + 0.013 * cos(4 * a + 0.7 * j),
        )

    patch(
        "Two belts",
        belt,
        68,
        8,
        rear,
        lambda u, v: (316 + 16 * cos(tau * u), 265 - 9 * v),
    )
    for v in (0, 1):
        tube(lambda u: belt(u, v), 0.0047, oak, 65)
    for i in range(23):
        bead(belt(i / 23, 0.5), 0.004, iron)
    for u in (0.22, 0.749):
        ring(belt(u, 0.512), X * 0.032, Z * 0.026, 0.0041, brass)


def roll(base, axis, h, r):
    x = axis.cross(X).normalized()
    y = x.cross(axis)
    patch(
        "Scroll",
        arc(base, base + axis * h, lambda u, v: r),
        15,
        26,
        rear,
        lambda u, v: (253 + 5 * cos(v * tau), 249 + 21 * u),
    )
    for t in (0.23, 0.61):
        ring(base + axis * h * t, r * x, r * y, 0.0032, oak)
    oval(base + axis * h, r * x, r * y, 0.001 * axis, straw, 17)
    oval(base, r * x, r * y, 0.001 * axis, oak, 17)
    tube(
        lambda t: base
        + axis * (h + 0.001)
        + r * (0.14 + 0.89 * t) * (x * sin(tau * 3 * t) + y * cos(tau * 3 * t)),
        0.0017,
        cream,
        43,
    )


brush.bone = "Scrolls"
for j in range(3):
    roll(
        pt(0.234 + 0.021 * j, -0.045 + 0.041 * j, 0.974),
        pt(0.15 + j * 0.104, -0.14 + j * 0.111, 0.99).normalized(),
        0.196 + 0.033 * sin(j * 6),
        0.021,
    )
oval(pt(0.226, 0, 0.979), 0.072 * X, 0.083 * Y, 0.093 * Z, oak, 21)
oval(pt(0.251, 0, 1.002), 0.066 * X, 0.086 * Y, 0.044 * Z, reed[1], 21)
bead(pt(0.314, 0, 0.996), 0.013, brass)
brush.bone = "Atlas"
atlas = pt(-0.253, 0.084, 0.702)
roll(atlas, pt(0.049, 0, 0.999), 0.317, 0.039)
for i in (0.014, 0.212):
    ring(atlas + pt(0.049 * i, 0, i), X * 0.042, Y * 0.042, 0.009, oak)
tube(lambda t: atlas + pt(0.054 * t, 0.006, 0.219 + 0.193 * t), 0.015, reed[1])
brush.bone = "Flasks"
for i in range(2):
    p = pt(0.097 + 0.059 * i, 0.209, 0.923 + 0.017 * i)

    def flask(u, v):
        a = u * tau
        z, r = at(
            v,
            [
                (0, 0.008),
                (0.012, 0.025),
                (0.072, 0.027),
                (0.085, 0.015),
                (0.097, 0.013),
            ],
        )
        return p + pt(r * cos(a), r * sin(a), z)

    brush.grid("Blue ink", flask, 24, 12, sable)
    for v in (0.146, 0.713, 0.94):
        tube(lambda u: flask(u, v), 0.0037, brass, 23)
    bead(p + Z * 0.099, 0.013, oak)
    tube(lambda t: p + pt(-0.006 * t, -0.036 * t, 0.081 + 0.09 * t), 0.0039, oak)
# Split the case strap under his elbow, capturing the belt on each side.
brush.bone = "Atlas"
for s in (-1, 1):
    tube(
        lambda t: atlas + pt(0.016 + 0.059 * t, 0.031 * s, 0.261 + 0.137 * t),
        0.009,
        oak,
    )
    ring(atlas + pt(0.054, 0.031 * s, 0.348), X * 0.014, Z * 0.017, 0.003, brass)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.092 * X, 0.096 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.103 + 0.009 * v + 0.012 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
        return k.lerp(a, v) + pt(r * cos(q), r * sin(q), -0.046)

    patch(
        "Leather breeks",
        trousers,
        38,
        26,
        rear,
        lambda u, v: (279 + 22 * sin(tau * u), 519 - 58 * v),
    )

    # Close the gathered cloth under each kneecap. The cut is visible
    # both in his long uphill step and when the pack brings him low.
    def tucked(u, v):
        a = tau * u
        return trousers(u, 0).lerp(k - Z * 0.129, v) + pt(
            0.028 * cos(a), 0.028 * sin(a), -0.024
        ) * sin(pi * v)

    patch(
        "Roll",
        tucked,
        38,
        12,
        rear,
        lambda u, v: (276 + 18 * sin(tau * u), 514 - 28 * v),
    )
    for i in (0.057, 0.224):
        tube(lambda u: tucked(u, i), 0.0041, reed[2], 35)
    patch(
        "Seat",
        lambda u, v: trousers(u, 1).lerp(a + Z * 0.055, v),
        38,
        9,
        rear,
        lambda u, v: (273 + 23 * sin(tau * u), 433 - 33 * v),
    )
    brush.bone = "Shin." + s
    patch(
        "Gaiters",
        arc(h, k, lambda u, v: 0.055 + 0.017 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (256 + 11 * cos(v * tau), 562 - 36 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.058 + 0.009 * t
            return h.lerp(k, 0.047 + 0.78 * t) + pt(r * cos(b), r * sin(b), 0)

        tube(lace, 0.0043, reed[2], 60)
    brush.bone = "Foot." + s
    sole = h - Z * h.z

    def shoe(t, v):
        a = t * tau
        z, width, length, shift = at(
            v,
            [
                (0, 0.066, 0.131, 0.052),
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
        lambda u, v: (249 + 11 * sin(tau * u), 633 - 59 * v),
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
            0.074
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
        lambda u, v: (425 + 13 * sin(v * tau), 169 + 33 * u),
    )
    oval(a, 0.089 * X, 0.089 * Y, 0.074 * Z, indigo)
    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (252 + 12 * sin(tau * v), 157 + 37 * t),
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
            lambda u, v: (250 + 11 * cos(v * tau), 226 + 29 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.051 * X, 0.051 * Y, 0.052 * Z, skin, 16)
    patch(
        "Knotted wrist",
        arc(
            e,
            w,
            lambda t, v: 0.046
            + 0.006 * sin(t * 5)
            - 0.01 * t
            + 0.002 * sin(4 * tau * v + 5 * t),
            Y,
        ),
        24,
        31,
        front,
        lambda t, v: (458 + 4 * t + 4 * sin(v * tau), 136 - 39 * t),
    )
    brush.bone = "Hand." + s
    oval(w, X * 0.032, Y * 0.031, Z * 0.034, skin)
    if sign == -1:
        # Keeping four dog-eared corners flat across the open palm.
        oval(w.lerp(h, 0.51), X * 0.071, Y * 0.032, Z * 0.044, skin, 19)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s

            def finger(t):
                x, y, z = at(
                    t,
                    [
                        (-0.223, 0.316, 0.037),
                        (-0.161, 0.319, 0.029),
                        (-0.113, 0.309, 0.037),
                        (-0.086, 0.291, 0.046),
                    ],
                )
                return pt(
                    x - 0.005 * j, y - 0.002 * j, 1.235 + z - 0.019 * j - 0.009 * j * t
                )

            tube(finger, lambda t: 0.0117 - 0.0026 * t, skin, 17)
            for v in (0.314, 0.644, 1):
                bead(finger(v), 0.0121 - 0.0024 * v, skin)
            oval(finger(0.918) + toward * 0.009, X * 0.007, Y * 0.002, Z * 0.006, rose)
            tube(
                lambda t: w.lerp(finger(0.22), t) + toward * 0.024 * sin(t * pi),
                0.0021,
                skin,
                8,
            )
        brush.bone = "Thumb.-1"

        def thumb(t):
            return pt(
                -0.232 + 0.077 * t,
                0.316 - 0.021 * t,
                1.254 + 0.083 * t + 0.004 * sin(t * 6),
            )

        tube(thumb, lambda t: 0.017 - 0.006 * t, skin)
        bead(thumb(1), 0.011, skin)
        oval(thumb(0.947) + toward * 0.009, X * 0.006, Y * 0.002, Z * 0.008, rose)
    else:
        b = tube_axis
        across = b.cross(Z).normalized()
        upright = across.cross(b)
        oval(w.lerp(h, 0.417), b * 0.067, across * 0.042, upright * 0.041, skin, 19)
        for j, d in enumerate(digits):
            brush.bone = d + ".1"
            p = h + b * (0.035 - 0.022 * j)

            def finger(t):
                a = t * 3.006 - 0.217
                return (
                    p
                    + (0.048 - 0.003 * t) * (across * sin(a) - upright * cos(a))
                    + b * 0.003 * sin(t * 5)
                )

            tube(finger, lambda t: 0.0125 - 0.0037 * t, skin, 18)
            for v in (0.37, 0.711, 1):
                bead(finger(v), 0.0127 - 0.0032 * v, skin)
            oval(
                finger(0.928) + upright * 0.008,
                b * 0.006,
                across * 0.007,
                upright * 0.002,
                rose,
            )
            tube(
                lambda t: w.lerp(finger(0.092), t) - upright * 0.023 * sin(pi * t),
                0.002,
                skin,
                9,
            )
        brush.bone = "Thumb.1"

        def thumb(t):
            a = 0.034 + 2.119 * t
            return (
                h
                - 0.05 * across * sin(a)
                - 0.047 * upright * cos(a)
                + b * (0.054 - 0.009 * t)
            )

        tube(thumb, lambda t: 0.016 - 0.004 * t, skin)
        bead(thumb(1), 0.012, skin)
# Two distinct leather folios. Narrow mitred corners, rag paper,
# a broken spine and slips of marker ribbon.
brush.bone = "Book"


def panel(p, x, y, texture=None, mat=front):
    def square(u, v):
        return p + x * (2 * u - 1) + y * (2 * v - 1)

    if texture:
        patch("Cover", square, 12, 14, mat, texture)
    else:
        brush.grid("Leaf block", square, 8, 11, mat)


for j in range(2):
    p = book + pt(-0.012 * j, 0.05 * j - 0.032, 0.024 * j)
    for s in (-1, 1):
        panel(
            p + toward * 0.024 * s,
            0.099 * X,
            0.132 * Z,
            lambda u, v: (253 + 28 * u, 210 - 31 * v),
        )
        panel(p + X * 0.097 * s, Y * 0.024, Z * 0.131, mat=cream if s == 1 else oak)
        panel(p + Z * 0.13 * s, X * 0.098, Y * 0.022, mat=straw)
        tube(lambda t: p + pt(0.099 * s, 0.023, 0.131 * (2 * t - 1)), 0.004, reed[1])
        tube(lambda t: p + pt(0.099 * (2 * t - 1), 0.024, 0.131 * s), 0.004, reed[1])
        for k in range(5):
            tube(
                lambda t: p
                + pt(
                    0.094 * (2 * t - 1),
                    0.009 * k - 0.019,
                    0.132 * s + 0.003 * sin(pi * t * 3 + k),
                ),
                0.0022,
                cream,
                18,
            )
    for i in range(5):
        tube(
            lambda t: p + pt(-0.098, -0.027 + 0.054 * t, 0.048 * (i - 2)),
            0.006,
            reed[2],
        )
        bead(p + pt(-0.093, 0.027, 0.048 * (i - 2)), 0.004, brass)
    for k in range(4):
        q = p + pt(-0.073 + k * 0.041, 0.008, 0.136)
        patch(
            "Marker",
            lambda u, v: q
            + pt(
                0.024 * u - 0.014, 0.007 * sin(v * pi), 0.037 * v + 0.011 * cos(k + u)
            ),
            6,
            7,
            rear,
            lambda u, v: (269 + 7 * u, 271 + 15 * v),
        )
    ring(p + toward * 0.027, 0.044 * X, 0.057 * Z, 0.0028, brass)
    for i in range(8):
        a = tau * i / 8
        bead(p + pt(0.044 * cos(a), 0.027, 0.057 * sin(a)), 0.004, brass)
# Revolve a worked brass chart case around his raised hand. The end
# disks carry an embossed eight-point star with alternating facets.
brush.bone = "Implement"
axis = tube_axis
x = axis.cross(Z).normalized()
z = x.cross(axis)


def shaft(u, v):
    a = tau * u
    h, r = at(
        v,
        [
            (-0.162, 0.039),
            (-0.15, 0.042),
            (-0.147, 0.036),
            (-0.113, 0.031),
            (-0.102, 0.037),
            (-0.091, 0.037),
            (-0.088, 0.032),
            (0.08, 0.034),
            (0.147, 0.041),
            (0.155, 0.049),
            (0.179, 0.049),
        ],
    )
    return scope + axis * h + r * (x * cos(a) + z * sin(a))


patch(
    "Map case",
    shaft,
    42,
    40,
    front,
    lambda u, v: (441 + 32 * v + 3 * cos(tau * u), 58 - 19 * v + 4 * sin(tau * u)),
)
for t in (0.021, 0.087, 0.386, 0.524, 0.631, 0.79, 0.917, 0.975):
    tube(lambda u: shaft(u, t), 0.0037, brass if t < 0.87 else gilt, 43)
for j in range(23):
    tube(lambda t: shaft(j / 23, 0.717 + 0.089 * t), 0.0017, brass, 8)
for v in (0, 1):
    p = scope + axis * (0.179 if v else -0.162)
    brush.grid("Cap", lambda u, t: shaft(u, v).lerp(p, t), 44, 8, ink)
    k = 0.039 if v else 0.031
    ring(p, x * k, z * k, 0.0028, gilt)
    n = axis * (1 if v else -1)

    def star(i):
        a = tau * i / 16
        r = k * (0.314 if i % 2 else 0.722 if i % 4 else 0.961)
        return p + r * (x * cos(a) + z * sin(a)) + n * (0.008 if i % 2 == 0 else 0.003)

    for i in range(16):
        brush.grid(
            "Wind rose",
            lambda u, t: star(i).lerp(star(i + 1), u).lerp(p + n * 0.018, t),
            2,
            3,
            gilt if i % 2 else brass,
        )
    bead(p + n * 0.018, 0.006, gilt)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = sin(p) * walk
    stepdown = sin(p) ** 2 * walk
    breath = float(name == "Idle") * sin(p * 2)
    # Follow a distant bird, compare the notes held across his heart,
    # then shade his gaze with the case.
    track = beat("Idle", 0.03, 0.234, 0.301, 0.536)
    study = beat("Idle", 0.361, 0.633, 0.738, 0.97)
    check = beat("Idle", 0.471, 0.664, 0.75, 0.919)
    # Clear the raised case to the outside, aim the wind rose, make
    # one committed step, then tuck the atlas back into its cradle.
    tilt = beat("Attack", 0, 0.184, 0.239, 0.476)
    gather = beat("Attack", 0.119, 0.333, 0.368, 0.503)
    drive = beat("Attack", 0.366, 33 / 64, 33 / 64, 0.734)
    plant = beat("Attack", 0.233, 0.47, 0.643, 0.957)
    step = beat("Attack", 0.233, 0.341, 0.366, 0.47) + beat(
        "Attack", 0.643, 0.788, 0.802, 0.957
    )
    drop = beat("Attack", 0.518, 0.603, 0.643, 0.847)
    draw = beat("Attack", 0.602, 0.751, 0.798, 0.99)
    hurt = beat("Hit", 0, 0.171, 0.206, 0.634)
    recoil = beat("Hit", 0.102, 0.381, 0.419, 0.832)
    recover = beat("Hit", 0.31, 0.573, 0.69, 1)
    # Trace a constellation, extending the last point into a salute.
    trace = beat("Victory", 0.038, 0.193, 0.648, 0.86)
    high = beat("Victory", 0.417, 0.643, 0.739, 0.956)
    sweep = trace * sin(2 * p)
    nod = beat("Victory", 0.61, 0.809, 0.849, 0.984)
    hold = beat("Victory", 0.738, 0.964)
    letgo = beat("Yield", 0.023, 0.329)
    dip = beat("Yield", 0.097, 0.287, 0.343, 0.598)
    sink = beat("Yield", 0.261, 0.727)
    bow = beat("Yield", 0.619, 0.976)
    shift = pt(
        0.04 * stride
        + 0.021 * track
        - 0.028 * study
        + 0.038 * tilt
        - 0.069 * gather
        + 0.019 * drive
        + 0.041 * plant
        - 0.031 * drop
        + 0.042 * draw
        + 0.09 * hurt
        - 0.048 * recover
        + 0.032 * sweep
        - 0.034 * high
        - 0.079 * dip
        + 0.063 * sink,
        0.017 * stepdown
        + 0.018 * study
        - 0.047 * tilt
        - 0.042 * gather
        + 0.157 * drive
        + 0.078 * plant
        + 0.044 * drop
        - 0.029 * draw
        - 0.074 * hurt
        - 0.03 * high
        + 0.052 * nod
        - 0.084 * sink,
        0.009 * breath
        - 0.034 * stepdown
        - 0.019 * study
        + 0.012 * tilt
        - 0.088 * gather
        - 0.044 * plant
        - 0.047 * drive
        - 0.059 * drop
        - 0.031 * draw
        - 0.068 * recoil
        - 0.018 * trace
        - 0.052 * nod
        - 0.081 * dip
        - 0.212 * sink
        - 0.084 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.117 * stride
        + 0.161 * track
        - 0.164 * study
        + 0.212 * tilt
        + 0.224 * gather
        - 0.309 * drive
        - 0.17 * drop
        + 0.113 * draw
        + 0.326 * hurt
        - 0.177 * recover
        + 0.193 * sweep
        - 0.243 * high
        - 0.169 * hold
        - 0.196 * dip
        + 0.144 * sink
    )
    pitch = (
        0.026 * breath
        + 0.052 * stepdown
        - 0.061 * track
        + 0.123 * study
        - 0.084 * tilt
        + 0.176 * gather
        + 0.269 * drive
        + 0.174 * drop
        + 0.122 * draw
        - 0.242 * hurt
        + 0.162 * recover
        - 0.135 * high
        + 0.169 * nod
        - 0.082 * letgo
        + 0.393 * sink
        + 0.177 * bow
    )
    lean = (
        0.071 * stride
        + 0.067 * track
        - 0.071 * study
        - 0.138 * tilt
        + 0.148 * gather
        + 0.089 * drive
        + 0.133 * drop
        - 0.064 * draw
        + 0.244 * hurt
        - 0.119 * recover
        + 0.06 * sweep
        - 0.144 * high
        + 0.061 * nod
        - 0.166 * dip
        + 0.179 * sink
    )
    key("Spine", Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean))
    key(
        "Head",
        Q(
            Z,
            -0.651 * yaw
            + 0.274 * track
            - 0.444 * study
            + 0.148 * tilt
            - 0.18 * drive
            + 0.078 * draw
            + 0.16 * hurt
            + 0.163 * sweep
            + 0.11 * high
            - 0.218 * hold
            - 0.14 * letgo
            - 0.26 * bow,
        )
        @ Q(
            X,
            -0.669 * pitch
            + 0.016 * breath
            - 0.096 * track
            + 0.467 * study
            - 0.055 * tilt
            + 0.132 * gather
            + 0.122 * drop
            + 0.172 * recover
            - 0.271 * high
            + 0.24 * nod
            + 0.069 * hold
            + 0.142 * letgo
            + 0.223 * bow,
        )
        @ Q(
            Y,
            -0.712 * lean
            + 0.089 * track
            - 0.097 * study
            + 0.194 * hurt
            + 0.091 * hold
            + 0.114 * bow,
        ),
    )
    drift = (
        0.031 * breath
        + 0.117 * stride
        - 0.083 * study
        + 0.14 * tilt
        - 0.217 * gather
        + 0.176 * drive
        - 0.224 * drop
        + 0.168 * draw
        + 0.229 * hurt
        - 0.191 * recover
        + 0.158 * sweep
        - 0.221 * high
        + 0.128 * nod
        + 0.117 * dip
        - 0.154 * bow
    )
    for j in range(8):
        a = tau * j / 8
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.129 * stride * sin(a)
                + 0.441 * drift
                - 0.119 * plant
                - 0.184 * drive
                - 0.098 * drop
                - 0.109 * recover
                - 0.186 * sink
                + 0.177 * cos(a) * sink,
            )
            @ Q(
                Y,
                -0.044 * stride
                - sin(a)
                * (
                    0.067 * stepdown
                    + 0.099 * gather
                    + 0.147 * plant
                    + 0.126 * recoil
                    + 0.104 * high
                    + 0.143 * sink
                ),
            ),
        )
    key(
        "Apron",
        Q(
            X,
            0.31 * drift
            - 0.184 * stepdown
            - 0.171 * plant
            - 0.169 * drive
            - 0.082 * drop
            - 0.139 * recover
            - 0.381 * sink,
        )
        @ Q(
            Y,
            0.1 * stride
            + 0.068 * tilt
            - 0.117 * drive
            + 0.082 * draw
            + 0.094 * sweep
            - 0.177 * dip,
        ),
    )
    key(
        "Scrolls",
        Q(X, -0.67 * drift + 0.162 * drive + 0.123 * recover + 0.081 * sink)
        @ Q(
            Y,
            -0.056 * stride - 0.131 * drive - 0.133 * hurt - 0.106 * nod - 0.144 * bow,
        ),
    )
    key(
        "Atlas",
        Q(X, drift - 0.187 * plant - 0.128 * drive - 0.193 * sink)
        @ Q(Y, 0.047 * stride + 0.147 * gather + 0.151 * recoil + 0.191 * sink),
    )
    key(
        "Flasks",
        Q(
            X,
            0.71 * drift
            - 0.176 * stepdown
            - 0.217 * plant
            - 0.16 * drive
            - 0.09 * recover
            - 0.39 * sink,
        )
        @ Q(
            Y,
            -0.078 * stride - 0.093 * drive + 0.094 * drop - 0.145 * hurt - 0.182 * dip,
        ),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.344 * plant, 0.069 * step) if s == "1" else V())
            - shift
        )
        # Keep both links at their cut length as the illuminator kneels.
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
        sign = int(s)
        if sign > 0:
            target = w + pt(
                0.039 * stride
                + 0.048 * track
                + 0.051 * study
                + 0.091 * tilt
                + 0.106 * gather
                - 0.249 * drive
                - 0.147 * drop
                + 0.122 * draw
                + 0.157 * hurt
                - 0.112 * recover
                + 0.129 * sweep
                - 0.104 * high
                + 0.063 * hold
                + 0.103 * dip
                - 0.024 * sink,
                -0.114 * stride
                + 0.014 * breath
                + 0.077 * track
                - 0.091 * study
                - 0.087 * tilt
                + 0.061 * gather
                + 0.424 * drive
                + 0.239 * drop
                + 0.031 * draw
                - 0.084 * hurt
                + 0.104 * recover
                + 0.116 * trace
                - 0.031 * high
                + 0.071 * hold
                + 0.139 * letgo
                - 0.112 * dip
                + 0.043 * sink,
                0.063 * stepdown
                + 0.016 * breath
                + 0.096 * track
                - 0.374 * study
                + 0.138 * tilt
                - 0.222 * gather
                - 0.214 * drive
                - 0.417 * drop
                - 0.378 * draw
                - 0.149 * hurt
                - 0.186 * recoil
                - 0.183 * recover
                + 0.07 * trace * cos(3 * p)
                + 0.162 * high
                - 0.072 * hold
                - 0.45 * letgo
                - 0.167 * dip
                - 0.139 * sink,
            )
            swing = (
                Q(
                    Z,
                    0.076 * stride
                    + 0.118 * track
                    + 0.285 * study
                    + 0.171 * tilt
                    - 0.199 * gather
                    - 0.517 * drive
                    - 0.249 * drop
                    + 0.192 * draw
                    + 0.261 * hurt
                    - 0.163 * recover
                    + 0.284 * sweep
                    - 0.19 * high
                    + 0.181 * hold
                    - 0.102 * letgo,
                )
                @ Q(
                    X,
                    0.041 * breath
                    - 0.113 * track
                    + 0.371 * study
                    - 0.12 * tilt
                    + 0.514 * gather
                    + 0.519 * drive
                    + 0.641 * drop
                    + 0.187 * draw
                    - 0.227 * hurt
                    + 0.297 * recover
                    + 0.141 * sweep
                    - 0.412 * high
                    + 0.043 * hold
                    + 0.724 * letgo
                    + 0.477 * bow,
                )
                @ Q(
                    Y,
                    0.119 * stride
                    - 0.17 * study
                    - 0.211 * tilt
                    + 0.123 * gather
                    + 0.148 * drive
                    + 0.131 * drop
                    + 0.182 * hurt
                    - 0.18 * recover
                    + 0.219 * trace * cos(3 * p)
                    - 0.39 * high
                    + 0.167 * dip
                    + 0.47 * sink,
                )
            )
            guide = pt(0.43 + 0.124 * tilt, -0.134, -0.81 + 0.51 * draw)
        else:
            target = w + pt(
                -0.012 * stride
                - 0.022 * track
                + 0.045 * study
                - 0.071 * tilt
                - 0.056 * gather
                - 0.094 * drive
                - 0.073 * drop
                + 0.028 * draw
                - 0.107 * hurt
                - 0.064 * recover
                - 0.059 * sweep
                - 0.072 * high
                + 0.021 * nod
                - 0.094 * dip
                + 0.043 * sink,
                0.006 * breath
                + 0.012 * stride
                + 0.141 * study
                + 0.016 * tilt
                + 0.029 * gather
                + 0.062 * drive
                + 0.039 * drop
                + 0.016 * draw
                + 0.073 * hurt
                + 0.026 * recoil
                + 0.011 * trace
                + 0.047 * nod
                + 0.049 * letgo
                + 0.124 * sink,
                0.008 * breath
                + 0.023 * stride
                - 0.022 * track
                + 0.103 * study
                + 0.038 * check
                + 0.031 * tilt
                - 0.064 * gather
                + 0.047 * drive
                - 0.034 * drop
                + 0.024 * draw
                - 0.079 * hurt
                + 0.091 * recover
                + 0.049 * high
                - 0.064 * nod
                - 0.043 * letgo
                - 0.027 * sink,
            )
            swing = (
                Q(
                    Z,
                    0.044 * stride
                    + 0.144 * study
                    - 0.106 * tilt
                    - 0.151 * drive
                    - 0.176 * hurt
                    + 0.07 * recover
                    + 0.044 * high
                    - 0.113 * dip
                    + 0.108 * sink,
                )
                @ Q(
                    X,
                    0.029 * breath
                    + 0.189 * study
                    + 0.042 * check
                    + 0.084 * gather
                    - 0.09 * drive
                    + 0.079 * drop
                    - 0.136 * hurt
                    + 0.104 * recover
                    + 0.048 * nod
                    + 0.077 * letgo
                    - 0.339 * sink,
                )
                @ Q(
                    Y,
                    0.056 * stride
                    + 0.197 * study
                    - 0.11 * gather
                    - 0.133 * drive
                    - 0.177 * hurt
                    + 0.143 * recover
                    + 0.036 * sweep
                    - 0.139 * letgo
                    + 0.106 * sink,
                )
            )
            guide = pt(-0.71, 0.072, -0.49)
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
            lower.inverted() @ swing,
            lower.inverted() @ (target - joint) - (w - e),
        )
        curl = (
            0.029 * breath
            + 0.042 * stride
            - 0.107 * study
            + 0.078 * check
            + 0.074 * gather
            + 0.097 * drive
            + 0.111 * hurt
            + 0.131 * recover
            - 0.039 * trace
            + 0.101 * high
            - 0.052 * letgo
            + 0.108 * bow
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(handles[s], curl * (0.431 + 0.049 * j)))
        key("Thumb." + s, Q(X, -0.54 * curl))
    key("Book")
    key("Implement")


bake(rig, (108, 32, 64, 18, 76, 59), pose)
