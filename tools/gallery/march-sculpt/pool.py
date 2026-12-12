"""Gerrit Pool, bilge perfumer. Fitted on his studio skeleton."""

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
assert len(body.data.vertices) == 31117
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Bilge perfumer")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1479)
front = paint("Quayside", folder / "march-concepts/gerrit_pool.webp")
rear = paint("Harbour", folder / "march-back-paintings/gerrit_pool-rear.webp")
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

velvet = material("Rosewood", (0.093, 0.022, 0.018))
pewter = material("Hammered silver", (0.379, 0.356, 0.321))
pewter.metallic = 0.861
pewter.roughness = 0.247
mint = material("Mint", (0.177, 0.313, 0.216))
vapour = material("Vapour", (0.397, 0.639, 0.526))
arms = {
    "-1": (
        pt(-0.191, 0.004, 1.463),
        pt(-0.372, 0.096, 1.241),
        pt(-0.242, 0.236, 1.133),
        pt(-0.168, 0.25, 1.102),
    ),
    "1": (
        pt(0.189, 0.008, 1.461),
        pt(0.386, 0.217, 1.343),
        pt(0.263, 0.228, 1.571),
        pt(0.223, 0.182, 1.641),
    ),
}
handles = {"-1": Z, "1": X}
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
bulb = arms["-1"][3]
paper = hand + pt(-0.163, -0.039, 0.037)
flask = pt(0.132, 0.251, 0.963)
spout = flask + pt(0.008, 0.023, 0.159)
place("Implement", hand, paper, "Hand.1")
place("Press", bulb, bulb - Z * 0.082, "Hand.-1")
place("Atomizer", spout, flask, "Spine")
for i in range(12):
    p = spout + pt(0, 0.05, 0)
    place(f"Mint.{i}", p, p + toward * 0.062, "Spine")
place("Samples", pt(-0.195, 0.157, 1.056), pt(-0.223, 0.211, 0.721), "Root")
place("Cravat", pt(0.004, 0.143, 1.529), pt(0.011, 0.218, 1.292), "Spine")
place("Cape", pt(0, -0.129, 1.547), pt(0, -0.248, 1.212), "Spine")
for j in range(8):
    a = tau * j / 8
    p = pt(0.198 * sin(a), -0.194 * cos(a), 1.097)
    place(f"Rear drape.{j}", p, p - Z * 0.721, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before turning his nose toward the strip.
view = Q(Z, 0.586) @ Q(Y, -0.074) @ Q(X, -0.174)
origin = pivot + pt(0.016, 0.08, 0.019)


# Gerrit Pool takes in the mint through slightly hooded lids.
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
    "gerrit_pool",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.59,
    False,
    0.586,
    0.00402,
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
    q = view.inverted() @ (face[i] - origin)
    if q.z > 0.024 and abs(q.x) < 0.041:
        tex[loop.index].uv = tex[loop.index].uv.lerp(
            V(((371 + q.x * 62) / 660, 1 - (27 - q.z * 21) / 660)),
            smooth((q.z - 0.024) / 0.015),
        )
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
brush.bone = "Head"


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


# Receding salt-and-pepper curls, broad sideburns, iron grey beard.
cap = pt(-0.013, -0.027, 1.734)
oval(cap, X * 0.096, Y * 0.102, Z * 0.102, wisps[2], 26)
for j in range(74):
    a = tau * j / 74
    phase = tau * rng.random()

    def curl(t):
        b = t * (1.709 + 0.752 * cos(a) + 0.137 * sin(4 * a))
        r = 0.107 + 0.012 * sin(21 * t + phase)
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
            + pt(r * sin(a) * sin(b) - 0.039 * t * t, -r * cos(a) * sin(b), r * cos(b))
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
for j in range(109):
    u = j / 108
    a = wave([face[i] for i in (234, 205, 61, 84, 17, 314, 291, 425, 454)], u)
    b = wave([face[i] for i in (132, 172, 176, 148, 152, 377, 400, 397, 361)], u)
    d = 0.001 + rng.uniform(0, 0.0045)
    phase = rng.uniform(-pi, pi)
    length = rng.uniform(0.008, 0.023)
    curl = rng.uniform(0.001, 0.006)

    def beard(t):
        return a.lerp(b, t) + view @ pt(
            0.007 * (u - 0.5) + 0.003 * sin(14 * t + phase),
            d + 0.009 * sin(pi * t) + curl * sin(16 * t + phase),
            -length * t - 0.006 * t * t + 0.002 * cos(16 * t + phase),
        )

    tube(
        beard,
        lambda t: 0.0037 + 0.0024 * sin(t * pi) - 0.0034 * t,
        rng.choice(wisps + silver[:2]),
        16,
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
    lambda t, v: (364 + 5 * sin(tau * v), 82 - 15 * t),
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
    lambda u, v: (365 + 12 * cos(tau * u), 222 - 69 * v),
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
        a = 0.25 + s * (0.064 + 0.316 * u + 0.028 * v)
        return bodice(a, 0.943 - 0.941 * v) + pt(
            0.013 * s, 0.034 - 0.063 * u, 0.021 * (1 - v)
        )

    patch("Oiled hide", lapel, 31, 33, rear, lambda u, v: (296 + 32 * u, 126 + 88 * v))
    for u in (0.013, 0.083):
        tube(lambda t: lapel(u, t), 0.0044, reed[1], 34)
    for j in range(6):
        p = lapel(0.123, 0.121 + 0.156 * j)
        ring(p, 0.012 * X, 0.011 * Z, 0.0028, iron, 19)
        bead(p, 0.007, brass)

    def reverse(u, v):
        return pt(
            s * (0.057 + 0.149 * u + 0.031 * sin(v * pi)),
            0.07 + 0.149 * v - 0.033 * u + 0.019 * sin(6 * v + u),
            1.586 - 0.281 * v - 0.044 * u + 0.052 * sin(7 * v),
        )

    patch(
        "Broad reverse",
        reverse,
        18,
        27,
        front,
        lambda u, v: (302 + 21 * u, 123 + 58 * v),
    )
    tube(lambda t: reverse(1, t), 0.0051, reed[1], 28)
for j in range(3):

    def knot(u, v):
        a = tau * u
        r = 0.084 + 0.016 * j + 0.028 * v + 0.011 * cos(9 * a + 3 * v)
        return pt(
            r * cos(a),
            r * sin(a) + 0.014,
            1.595 - 0.021 * j - 0.047 * v - 0.036 * sin(a) + 0.008 * sin(7 * a + j),
        )

    patch(
        "Cravat",
        knot,
        57,
        15,
        front,
        lambda u, v: (377 + 7 * sin(tau * u), 107 + 14 * v),
    )
    tube(lambda t: knot(t, 1), 0.003, velvet, 56)
brush.bone = "Cravat"
for i in (-1, 1):

    def sash(u, v):
        return pt(
            0.047 * (u - 0.5) + 0.013 * i * v,
            0.147 + 0.079 * v + 0.012 * sin(11 * u + 6 * v) + i * 0.009,
            1.539 - v * (0.197 + 0.027 * i + 0.011 * sin(8 * u)),
        )

    patch("Folds", sash, 18, 29, front, lambda u, v: (374 + 11 * u, 104 + 32 * v))
    tufts(lambda t: sash(t, 1), 14, 0.0015, [velvet, hemp, oak])
brush.bone = "Cape"


def cape(u, v):
    a = (u - 0.5) * 4.113
    r = 0.157 + 0.234 * v + 0.016 * cos(13 * a + 2 * v) + 0.017 * sin(19 * a - 6 * v)
    return pt(
        r * sin(a),
        -0.793 * r * cos(a),
        1.578 - 0.271 * v + 0.031 * cos(3 * a) - 0.034 * v * cos(a),
    )


patch("Storm flap", cape, 79, 26, rear, lambda u, v: (243 + 176 * u, 121 + 59 * v))
for v in (0.917, 0.991):
    tube(lambda t: cape(t, v), 0.0036, reed[1], 78)
brush.bone = "Spine"
# A linked chain crosses the coat and returns around the far shoulder.
for s in (-1, 1):

    def chain(t):
        return pt(
            -0.149 + 0.312 * t,
            s * (0.086 + 0.163 * sin(t * 1.719) + 0.027 * sin(t * pi)),
            1.553 - 0.438 * t,
        )

    for j in range(27):
        t = (j + 0.47) / 27
        p = chain(t)
        axis = (chain(t + 0.012) - chain(t - 0.012)).normalized()
        side = axis.cross(Y).normalized()
        ring(
            p,
            0.015 * axis,
            0.009 * (side if j % 2 else side * 0.413 + Y * 0.791),
            0.0029,
            tin,
            12,
        )
brush.bone = "Atomizer"
p = flask
oval(p, 0.063 * X, 0.064 * Y, 0.077 * Z, pewter, 24)
for j in range(7):
    z = 0.017 * (j - 3)
    r = 0.064 * sqrt(1 - (z / 0.077) ** 2)
    ring(p + Z * z, r * X, r * Y, 0.0027, iron if j % 2 else tin)
for j in range(13):
    a = j * tau / 13
    tube(
        lambda t: p
        + pt(
            0.066 * sin(t * pi) * cos(a + 0.6 * t),
            0.066 * sin(t * pi) * sin(a + 0.6 * t),
            0.076 * cos(t * pi),
        ),
        0.0024,
        tin,
        21,
    )
tube(lambda t: p.lerp(spout, t), 0.018, pewter, 21)
for j in range(4):
    ring(
        p.lerp(spout, 0.497 + 0.137 * j),
        0.022 * X,
        0.021 * Y,
        0.004,
        brass if j == 1 else tin,
        19,
    )
tube(lambda t: spout + toward * 0.054 * t, 0.011, pewter)
ring(spout + toward * 0.056, 0.012 * X, 0.012 * Z, 0.003, brass, 17)
for j in range(12):
    brush.bone = f"Mint.{j}"
    origin_mist = spout + toward * 0.048
    bead(origin_mist, 0.011, vapour)
    for k in range(3):
        a = tau * (j / 12 + k / 3)
        bead(origin_mist + pt(0.012 * cos(a), 0.003 * k, 0.012 * sin(a)), 0.0049, mint)
brush.bone = "Root"
oval(hip, 0.201 * X, 0.177 * Y, 0.148 * Z, reed[1], 21)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(2):

        def coat(u, v):
            a = (j + 1.219 * (u - 0.5) - 0.114 * k) * 0.644 + (0.26 if j < 4 else 0.903)
            r = (
                0.209
                + 0.039 * k
                + 0.227 * v
                + 0.017 * cos(13 * a + 3 * v)
                + 0.009 * cos(26 * a - 7 * v)
            )
            h = 0.898 - 0.069 * k + 0.028 * sin(6 * a) + 0.018 * cos(29 * a)
            return pt(r * sin(a), -0.926 * r * cos(a), 1.104 - v * h)

        patch(
            "Long coat",
            coat,
            33,
            34,
            rear,
            lambda u, v: (274 + 39 * u + 8 * j, 271 + 253 * v),
        )
        tube(lambda t: coat(t, 0.984), 0.0042, reed[1], 34)
        tufts(lambda t: coat(t, 1), 13, 0.0015, reed)
        if k == 1:
            repair(lambda t: coat(0.292 + 0.124 * t, 0.67 + 0.114 * t), 7, X, reed[4])
brush.bone = "Rear drape.0"


def back(u, v):
    a = (u - 0.5) * 1.23
    r = 0.221 + 0.23 * v + 0.012 * sin(14 * a)
    return pt(
        r * sin(a), -r * 0.933 * cos(a), 1.093 - v * (0.891 + 0.019 * sin(18 * a))
    )


patch("Vent", back, 37, 32, rear, lambda u, v: (294 + 25 * u, 271 + 261 * v))
brush.bone = "Root"
for j in range(2):

    def belt(u, v):
        a = tau * u
        return pt(
            0.241 * cos(a),
            0.219 * sin(a),
            1.068 + 0.047 * v + 0.037 * j + 0.019 * sin(a + j),
        )

    patch(
        "Case belt",
        belt,
        57,
        11,
        front,
        lambda u, v: (339 + 11 * cos(tau * u), 227 + 22 * v),
    )
    tube(lambda t: belt(t, 0.972), 0.0041, oak, 55)
    ring(belt(0.216, 0.421), X * 0.034, Z * 0.021, 0.0041, iron, 16)
brush.bone = "Samples"


def bag(u, v):
    a = tau * u
    return pt(
        -0.211 - 0.038 * v + 0.104 * cos(a),
        0.183 + 0.073 * v + 0.059 * sin(a),
        0.796 - 0.157 * v + 0.016 * cos(3 * a),
    )


patch(
    "Blotter case",
    bag,
    36,
    19,
    front,
    lambda u, v: (302 + 11 * sin(u * tau), 423 + 17 * v),
)
oval(pt(-0.249, 0.256, 0.631), 0.099 * X, 0.067 * Y, 0.018 * Z, reed[1])
for i in (-1, 1):
    tube(
        lambda t: pt(
            -0.203 + 0.073 * i - 0.021 * t, 0.143 + 0.061 * t, 1.084 - 0.321 * t
        ),
        0.009,
        oak,
        19,
    )
for j in range(5):
    p = pt(-0.293 + 0.031 * j, 0.231, 0.751)
    q = p + pt(0.018 * (j - 2), 0.012, 0.111 + 0.026 * cos(4 * j))
    tube(lambda t: p.lerp(q, t), 0.0136, brass if j != 2 else mint)
    bead(q, 0.017, iron)
brush.bone = "Spine"
tube(lambda t: spout.lerp(pt(0.163, 0.249, 1.114), t), 0.004, iron)
tube(
    lambda t: wave(
        [
            bulb + Z * 0.051,
            pt(-0.097, 0.286, 1.091),
            pt(-0.007, 0.278, 1.032),
            pt(0.09, 0.296, 1.066),
            spout,
        ],
        t,
    ),
    0.0061,
    reed[1],
    29,
)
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
    # when the perfumer bows low.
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
        lambda u, v: (322 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (319 + 11 * sin(tau * u), 613 - 37 * v),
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
        "Heavy brown coat",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (417 + 9 * cos(tau * v), 158 + 56 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (412 + 8 * cos(tau * v), 162 + 24 * t),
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
            lambda u, v: (422 + 8 * sin(tau * v), 181 + 18 * u),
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
        lambda u, v: cuff(0.874 * u, v),
        11,
        39,
        front,
        lambda u, v: (419 + 7 * cos(tau * v), 243 + 18 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.68 + j * 0.134 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.788, v), 19, 0.001, [cream, hemp, reed[2]])
    brush.bone = "Hand." + s
    oval(w, 0.031 * X, 0.031 * Y, 0.031 * Z, skin)
    end = h + (pt(-0.029, -0.017, 0.008) if side < 0 else pt(0.019, 0.003, -0.024))
    tube(lambda t: w.lerp(end, t), lambda t: 0.03 + 0.002 * sin(pi * t), skin, 18)
    for j in range(3):
        tube(
            lambda t: w.lerp(end, t)
            + toward * (0.026 + 0.003 * sin(pi * t))
            + pt(0.003 * sin(7 * t), 0.002 * cos(11 * t), 0.009 * (j - 1)),
            0.0021,
            skin,
            13,
        )
    if side < 0:
        oval(h + pt(-0.027, -0.019, 0.006), 0.034 * X, 0.024 * Y, 0.051 * Z, skin, 17)
    else:
        oval(w.lerp(h, 0.562), 0.031 * X, 0.021 * Y, 0.043 * Z, skin, 19)
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        r = [0.0094, 0.0098, 0.0091, 0.0086][j]
        if side < 0:
            z = 0.031 - 0.021 * j
            points = [
                pt(-0.043, -0.006, z),
                pt(-0.042, 0.024, z + 0.004),
                pt(-0.023, 0.041, z + 0.003),
                pt(0.004, 0.043, z),
                pt(0.029, 0.033, z - 0.008),
                pt(0.041, 0.011, z - 0.011),
            ]
        else:
            z = 0.01 - 0.016 * j
            points = [
                pt(0.032 + 0.004 * j, 0.006, z - 0.021),
                pt(0.024 + 0.004 * j, 0.023 + 0.007 * j, z + 0.001),
                pt(0.003 + 0.006 * j, 0.024 + 0.007 * j, z + 0.009),
                pt(-0.011 + 0.009 * j, 0.007 + 0.009 * j, z + 0.008),
                pt(-0.013 + 0.01 * j, -0.009 + 0.009 * j, z + 0.001),
            ]

        def digit(t):
            return h + wave(points, t)

        tube(
            digit, lambda t: r * (1.186 - 0.392 * t + 0.083 * cos(9 * pi * t)), skin, 29
        )
        for t in (0.19, 0.4, 0.593, 0.816, 1):
            bead(digit(t), r * (1.216 - 0.364 * t), skin)
        oval(digit(0.861) + X * 0.007 * side, 0.0021 * X, 0.006 * Y, 0.005 * Z, rose)
    brush.bone = "Thumb." + s
    points = (
        [
            pt(-0.042, -0.013, 0.031),
            pt(-0.023, -0.036, 0.041),
            pt(0.004, -0.043, 0.036),
            pt(0.016, -0.032, 0.026),
        ]
        if side < 0
        else [
            pt(0.003, -0.021, -0.048),
            pt(-0.014, -0.022, -0.033),
            pt(-0.021, -0.026, -0.01),
            pt(-0.019, -0.014, 0.005),
        ]
    )
    tube(lambda t: h + wave(points, t), lambda t: 0.018 - 0.008 * t, skin, 19)
    bead(h + points[-1], 0.011, skin)
    oval(h + points[-1] + Z * 0.009, 0.0061 * X, 0.007 * Y, 0.002 * Z, rose)
brush.bone = "Press"
oval(bulb, 0.039 * X, 0.039 * Y, 0.053 * Z, velvet, 21)
for j in range(11):
    a = tau * j / 11
    tube(
        lambda t: bulb
        + pt(
            0.039 * sin(pi * t) * cos(a),
            0.039 * sin(pi * t) * sin(a),
            0.052 * cos(pi * t),
        ),
        0.0019,
        reed[1],
    )
ring(bulb + Z * 0.046, 0.019 * X, 0.019 * Y, 0.0036, brass, 22)
brush.bone = "Implement"
for i in (-1, 1):

    def strip(u, v):
        return hand.lerp(paper, v) + pt(
            0.003 * (u - 0.5), 0.004 * sin(v * pi) + 0.001 * i, 0.019 * (u - 0.5)
        )

    brush.grid("Scent paper", strip, 5, 16, cream if i < 0 else pearl)
for j in range(3):
    tube(lambda t: strip(t, 0.794 + 0.048 * j), 0.0011, hemp, 7)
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
    # Sample mint from each side of the paper. Wait, then fan the air.
    breathe = beat("Idle", 0.029, 0.193, 0.271, 0.46)
    sniff = beat("Idle", 0.217, 0.397, 0.517, 0.711)
    air = beat("Idle", 0.453, 0.663, 0.721, 0.951)
    fan = air * sin(4 * p)
    # Draw the scent strip outward and prime the bulb. One firm squeeze
    # sends the mist along the leading edge of the downward sweep.
    prime = beat("Attack", 0.019, 0.168, 0.241, 0.371)
    raise_arm = beat("Attack", 0.087, 0.282, 0.347, 0.523)
    plant = beat("Attack", 0.197, 0.477, 0.673, 0.919)
    step = beat("Attack", 0.197, 0.283, 0.356, 0.477) + beat(
        "Attack", 0.673, 0.758, 0.812, 0.919
    )
    pitch_in = beat("Attack", 0.291, 0.481, 0.548, 0.756)
    press = beat("Attack", 0.332, 0.439, 0.517, 0.643)
    hit = beat("Attack", 0.383, 32 / 62, 32 / 62, 0.698)
    passby = beat("Attack", 0.527, 0.653, 0.681, 0.846)
    withdraw = beat("Attack", 0.68, 0.807, 0.854, 0.979)
    recoil = beat("Hit", 0, 0.157, 0.213, 0.571)
    flinch = beat("Hit", 0.12, 0.331, 0.464, 0.843)
    recover = beat("Hit", 0.414, 0.689, 0.744, 0.992)
    # Write a flourish with the blotter. Hold out the scented end.
    write = beat("Victory", 0.031, 0.204, 0.511, 0.729)
    stroke = write * sin(2 * p)
    give = beat("Victory", 0.413, 0.793)
    nod = beat("Victory", 0.614, 0.803, 0.878, 0.996)
    # Press the paper to the heart and guard the last of the bottle.
    hide = beat("Yield", 0.017, 0.317)
    cough = beat("Yield", 0.157, 0.324, 0.389, 0.693)
    sink = beat("Yield", 0.186, 0.763)
    bow = beat("Yield", 0.516, 0.941)
    shift = pt(
        0.039 * stride
        + 0.022 * breathe
        - 0.041 * sniff
        + 0.061 * air
        + 0.028 * fan
        + 0.093 * prime
        - 0.114 * raise_arm
        - 0.043 * plant
        + 0.064 * hit
        + 0.038 * passby
        - 0.078 * withdraw
        - 0.129 * recoil
        + 0.057 * recover
        + 0.071 * stroke
        + 0.048 * give
        - 0.062 * hide
        + 0.064 * cough
        - 0.049 * sink,
        0.016 * heel
        - 0.037 * breathe
        + 0.041 * sniff
        - 0.033 * air
        - 0.063 * prime
        + 0.049 * raise_arm
        + 0.126 * plant
        + 0.063 * pitch_in
        + 0.072 * hit
        - 0.029 * passby
        - 0.079 * recoil
        + 0.036 * recover
        + 0.028 * write
        + 0.053 * give
        + 0.034 * nod
        - 0.031 * hide
        + 0.061 * cough
        - 0.048 * sink,
        0.008 * breath
        - 0.037 * heel
        + 0.009 * breathe
        - 0.029 * sniff
        - 0.017 * air
        - 0.047 * prime
        - 0.021 * raise_arm
        - 0.067 * plant
        - 0.031 * pitch_in
        - 0.039 * hit
        - 0.061 * passby
        - 0.023 * withdraw
        - 0.072 * flinch
        - 0.026 * write
        - 0.023 * give
        - 0.037 * nod
        - 0.039 * hide
        - 0.038 * cough
        - 0.134 * sink
        - 0.024 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.141 * stride
        + 0.079 * breathe
        - 0.163 * sniff
        + 0.247 * air
        + 0.084 * fan
        + 0.361 * prime
        - 0.489 * raise_arm
        - 0.047 * pitch_in
        - 0.104 * hit
        + 0.297 * passby
        + 0.196 * withdraw
        - 0.391 * recoil
        + 0.261 * flinch
        - 0.213 * write
        + 0.281 * stroke
        - 0.316 * give
        + 0.247 * hide
        - 0.131 * cough
        + 0.153 * bow
    )
    pitch = (
        0.019 * breath
        + 0.071 * heel
        - 0.108 * breathe
        + 0.114 * sniff
        - 0.082 * air
        + 0.142 * prime
        - 0.177 * raise_arm
        + 0.228 * pitch_in
        + 0.159 * hit
        + 0.244 * passby
        - 0.076 * withdraw
        - 0.263 * recoil
        + 0.261 * flinch
        - 0.041 * write
        + 0.114 * give
        + 0.144 * nod
        + 0.073 * hide
        + 0.174 * cough
        + 0.218 * sink
        + 0.294 * bow
    )
    lean = (
        0.053 * stride
        + 0.114 * breathe
        - 0.146 * sniff
        + 0.119 * air
        + 0.084 * fan
        + 0.123 * prime
        - 0.185 * raise_arm
        + 0.094 * pitch_in
        + 0.037 * hit
        + 0.136 * passby
        - 0.093 * withdraw
        - 0.236 * recoil
        + 0.147 * recover
        + 0.141 * stroke
        + 0.129 * give
        - 0.119 * hide
        + 0.123 * cough
        - 0.107 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.727 * yaw
            - 0.496 * walk
            - 0.071 * breathe
            + 0.114 * sniff
            + 0.163 * air
            - 0.512 * prime
            - 0.369 * raise_arm
            - 0.471 * pitch_in
            - 0.133 * passby
            - 0.139 * withdraw
            + 0.231 * recoil
            - 0.561 * flinch
            - 0.317 * write
            + 0.163 * stroke
            - 0.433 * give
            - 0.591 * hide
            + 0.176 * cough
            - 0.176 * bow,
        )
        @ Q(
            X,
            -0.526 * pitch
            + 0.143 * walk
            - 0.169 * breathe
            + 0.103 * sniff
            - 0.126 * air
            + 0.219 * prime
            - 0.121 * raise_arm
            + 0.116 * pitch_in
            + 0.274 * passby
            - 0.183 * recoil
            + 0.312 * flinch
            + 0.213 * write
            + 0.107 * give
            + 0.327 * nod
            + 0.331 * hide
            + 0.121 * cough
            + 0.328 * bow,
        )
        @ Q(
            Y,
            -0.602 * lean
            - 0.094 * breathe
            + 0.129 * sniff
            + 0.116 * prime
            - 0.168 * passby
            + 0.167 * recoil
            + 0.131 * write
            - 0.149 * give
            + 0.174 * bow,
        ),
    )
    drift = (
        0.049 * breath
        + 0.159 * stride
        + 0.117 * breathe
        - 0.134 * sniff
        + 0.146 * fan
        + 0.138 * prime
        - 0.241 * raise_arm
        + 0.196 * pitch_in
        - 0.163 * hit
        + 0.239 * passby
        - 0.219 * withdraw
        - 0.234 * recoil
        + 0.212 * flinch
        - 0.171 * recover
        + 0.157 * stroke
        - 0.163 * give
        + 0.127 * nod
        - 0.141 * cough
        + 0.119 * bow
    )
    for j in range(8):
        a = tau * j / 8
        q = Q(
            X,
            0.144 * stride * sin(a)
            + 0.21 * drift
            - 0.096 * plant
            - 0.097 * hit
            - 0.122 * passby
            - 0.137 * sink
            + 0.152 * cos(a) * sink,
        ) @ Q(
            Y,
            -0.043 * stride
            - sin(a)
            * (
                0.076 * heel
                + 0.114 * prime
                + 0.168 * plant
                + 0.128 * flinch
                + 0.173 * sink
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.014 - height))
    key(
        "Cape",
        Q(
            X,
            -0.193 * pitch
            + 0.193 * drift
            + 0.123 * heel
            + 0.117 * raise_arm
            + 0.109 * plant
            + 0.124 * sink,
        )
        @ Q(Z, -0.184 * yaw),
    )
    key(
        "Cravat",
        Q(X, -0.249 * drift - 0.311 * pitch) @ Q(Y, 0.221 * yaw - 0.131 * lean),
    )
    key(
        "Samples",
        Q(
            X,
            0.413 * drift
            - 0.216 * heel
            - 0.291 * plant
            - 0.174 * pitch_in
            - 0.19 * passby
            - 0.317 * sink,
        )
        @ Q(Y, 0.133 * stride + 0.081 * raise_arm + 0.126 * hit + 0.111 * cough),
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
    for s, (a, e, w, h) in arms.items():
        if s == "-1":
            target = w
            wrist = Q()
            guide = pt(-0.716, -0.334, -0.586)
        else:
            goal = h + pt(
                0.147 * walk
                + 0.063 * stride
                - 0.028 * breathe
                + 0.063 * sniff
                + 0.273 * air
                + 0.063 * fan
                + 0.187 * prime
                + 0.212 * raise_arm
                + 0.117 * pitch_in
                - 0.127 * hit
                - 0.204 * passby
                + 0.169 * withdraw
                + 0.257 * recoil
                - 0.181 * flinch
                + 0.146 * recover
                + 0.196 * write
                + 0.153 * stroke
                - 0.023 * give
                - 0.193 * hide
                - 0.021 * cough,
                0.146 * walk
                + 0.073 * stride
                + 0.041 * breathe
                + 0.071 * sniff
                + 0.169 * air
                + 0.113 * fan
                + 0.131 * prime
                + 0.183 * raise_arm
                + 0.342 * pitch_in
                + 0.061 * hit
                + 0.143 * passby
                + 0.131 * withdraw
                + 0.091 * recoil
                + 0.167 * flinch
                + 0.133 * recover
                + 0.163 * write
                + 0.142 * stroke
                + 0.354 * give
                + 0.091 * hide
                + 0.029 * cough,
                -0.347 * walk
                + 0.066 * stride
                + 0.042 * breathe
                - 0.059 * sniff
                - 0.071 * air
                - 0.043 * fan
                - 0.356 * prime
                + 0.209 * raise_arm
                - 0.284 * pitch_in
                - 0.139 * hit
                - 0.336 * passby
                - 0.181 * withdraw
                - 0.156 * recoil
                - 0.229 * flinch
                - 0.343 * recover
                - 0.064 * write
                + 0.117 * stroke
                - 0.227 * give
                - 0.311 * hide
                - 0.047 * cough,
            )
            wrist = (
                Q(
                    Z,
                    0.614 * stride
                    - 0.107 * sniff
                    + 0.401 * fan
                    + 0.436 * prime
                    - 0.239 * raise_arm
                    + 0.567 * pitch_in
                    + 0.513 * hit
                    + 0.418 * passby
                    - 0.291 * withdraw
                    - 0.331 * recoil
                    + 0.534 * flinch
                    + 0.751 * stroke
                    + 1.016 * give
                    + 0.317 * hide,
                )
                @ Q(
                    X,
                    0.548 * walk
                    - 0.121 * breathe
                    + 0.348 * air
                    + 0.672 * prime
                    - 0.693 * raise_arm
                    + 0.671 * pitch_in
                    + 0.164 * hit
                    + 0.491 * passby
                    - 0.411 * recoil
                    + 0.571 * flinch
                    + 0.366 * stroke
                    + 0.681 * give
                    + 0.592 * hide,
                )
                @ Q(
                    Y,
                    0.973 * walk
                    - 0.116 * sniff
                    + 0.427 * air
                    + 0.941 * prime
                    - 0.573 * raise_arm
                    + 0.614 * pitch_in
                    + 0.397 * hit
                    + 0.623 * passby
                    + 0.197 * withdraw
                    + 0.912 * recoil
                    - 0.114 * flinch
                    - 0.391 * write
                    + 0.294 * stroke
                    + 0.139 * give
                    - 0.477 * hide,
                )
            )
            target = goal - wrist @ (h - w)
            guide = pt(0.616, -0.314, -0.764)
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
            0.026 * breath
            + 0.029 * stride
            + 0.059 * sniff
            + 0.079 * fan
            + 0.067 * prime
            + 0.086 * pitch_in
            + 0.089 * recoil
            - 0.061 * recover
            + 0.052 * stroke
            + 0.061 * hide
        )
        for j, d in enumerate(digits):
            key(
                d + "." + s,
                (
                    Q(Z, curl * 0.631 - 0.233 * press)
                    if s == "-1"
                    else Q(Y, 0.53 * curl + 0.116 * j * (air + raise_arm + give))
                ),
            )
        key(
            "Thumb." + s,
            Q(X, -0.615 * curl - 0.213 * press if s == "-1" else -0.613 * curl),
        )
    key("Press")
    key("Implement")
    swivel = Q(X, -0.56 * pitch + 0.153 * drift) @ Q(Y, 0.137 * yaw - 0.091 * drift)
    key("Atomizer", swivel)
    # The fine mist begins in the nozzle and spreads in a shallow cone.
    center = hip + shift + spine @ (spout - hip)
    for j in range(12):
        a = j * tau / 12
        phase = beat(
            "Attack",
            0.314 + 0.006 * j,
            32 / 62 + 0.002 * j,
            0.557 + 0.003 * j,
            0.737 + 0.004 * j,
        )
        radius = (j % 4) * 0.051
        dest = pt(
            0.014 + radius * cos(a),
            1.557 - 0.018 * (j % 5),
            1.211 + radius * sin(a) + 0.033 * cos(a * 3),
        )
        delta = spine.inverted() @ (dest - center)
        origin = swivel @ (toward * 0.048)
        key(
            f"Mint.{j}",
            Q(X, 2 * pi * phase),
            origin.lerp(delta, phase) - toward * 0.048,
        )


bake(rig, (108, 36, 62, 19, 74, 57), pose)
