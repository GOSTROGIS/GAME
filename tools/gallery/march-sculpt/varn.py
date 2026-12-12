"""Kito Varn, fog mirror cleaner. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 17839
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Fog mirror cleaner")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(903)
front = paint("Sea arch", folder / "march-concepts/kito_varn.webp")
rear = paint("Jetty", folder / "march-back-paintings/kito_varn-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.188, 0.088, 0.051))
rose = material("Nail beds", (0.224, 0.132, 0.086))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.014 * k, 0.011 * k, 0.009 * k))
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

crystal = material("Amber phial", (0.331, 0.184, 0.063))
crystal.metallic = 0.27
crystal.roughness = 0.132
oxblood = material("Shoe red", (0.092, 0.018, 0.016))
arms = {
    "-1": (
        pt(-0.196, 0.004, 1.456),
        pt(-0.298, 0.011, 1.207),
        pt(-0.352, 0.116, 0.982),
        pt(-0.362, 0.141, 0.912),
    ),
    "1": (
        pt(0.202, 0.008, 1.456),
        pt(0.313, 0.017, 1.211),
        pt(0.354, 0.113, 0.971),
        pt(0.367, 0.124, 0.901),
    ),
}
handles = {"-1": Y, "1": Y}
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
rag = arms["-1"][3]
hang = hand - Z * 0.071
bottle = hang - Z * 0.121
place("Implement", hand, hang, "Hand.1")
place("Phial", hang, bottle, "Implement")
place("Oil", bottle, bottle - Z * 0.051, "Phial")
place("Chamois", rag, rag - Z * 0.167, "Hand.-1")
place("Fold", rag, rag - Z * 0.168, "Chamois")
place("Hem", rag - Z * 0.167, rag - Z * 0.383, "Fold")
place("Whisk", pt(0.198, 0.152, 1.066), pt(0.231, 0.197, 0.738), "Root")
place("Bells", pt(0.137, 0.204, 1.097), pt(0.127, 0.246, 0.837), "Root")
place("Kerchief", pt(-0.037, 0.157, 1.522), pt(-0.261, 0.091, 1.427), "Spine")
place("Dust rag", pt(-0.049, 0.197, 1.071), pt(-0.067, 0.247, 0.759), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.183 * sin(a), -0.164 * cos(a), 1.086)
    place(f"Rear drape.{j}", p, p - Z * 0.556, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw towards the cliffs.
view = Q(Z, 0.396) @ Q(Y, 0.079) @ Q(X, -0.169)
origin = pivot + pt(0.017, 0.079, 0.019)


# Kito compares the incoming light through slightly hooded lids.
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
                    - 0.022 * s
                    + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                )
                z = r * v * sin(tau * u) + (0.00239 if mat == light else 0.00053)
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
        q.z *= 0.998
        q.y *= 0.977
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "kito_varn",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.437,
    False,
    0.601,
    0.00428,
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
    target = V((321 + 12 * q, 660 - 62 - 6 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((327 + 9 * u, 624)), v)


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
        return painted(src.lerp(V((312 + 7 * v, 601 - 2 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.088 * s, 0.008 - 0.013 * s, -0.011)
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
            rng.choice(wisps),
            14,
        )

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

        tube(brow, lambda t: 0.00135 * sin(pi * t) ** 2 + 0.00031, wisps[j % 3], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00135, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00111, shadow),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.0009,
        lambda t: 0.00019 + r * sin(pi * t),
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


# Curls collect at the nape and break apart over the brows.
cap = pt(-0.001, -0.019, 1.734)
oval(cap, 0.101 * X, 0.112 * Y, 0.109 * Z, wisps[1], 32)
for j in range(73):
    a = tau * j / 73
    phase = tau * rng.random()
    length = 1.817 + 0.673 * cos(a) + 0.272 * cos(11 * a)

    def curl(t):
        b = length * t
        side = 0.029 * cos(b * 4 + phase) + 0.013 * sin(3 * a)
        return (
            cap
            + pt(
                (0.097 + 0.019 * cos(a)) * sin(a) * sin(b)
                + 0.014 * cos(17 * t + phase),
                -0.105 * cos(a) * sin(b) + 0.017 * cos(14 * t + phase),
                0.109 * cos(b) + 0.011 * sin(19 * t + j),
            )
            + X * side
        )

    tube(curl, lambda t: 0.0113 * (1 - 0.981 * t**3), rng.choice(wisps[:3]), 28)
    for k in (-1, 1):
        tube(
            lambda t: curl(t)
            + pt(0.01 * cos(t * 17 + phase), 0.006 * k, 0.008 * sin(19 * t + j)),
            lambda t: 0.00234 - 0.00218 * t,
            rng.choice(wisps + reed[:1]),
            31,
        )
for j in range(24):
    phase = rng.uniform(0, tau)
    side = (-1) ** j

    def wisp(t):
        return pt(
            0.022 + side * (0.082 * t + 0.019 * cos(11 * t + phase)),
            0.082 + 0.031 * sin(pi * t) - 0.039 * t + 0.012 * sin(17 * t + phase),
            1.829 - 0.12 * t + 0.019 * cos(13 * t + phase),
        )

    tube(wisp, lambda t: 0.0034 - 0.00323 * t, rng.choice(wisps), 29)
for lip in ([61, 40, 37, 0], [291, 270, 267, 0]):
    for j in range(16):

        def moustache(t):
            return wave([face[k] for k in lip], t) + view @ pt(
                0.001 * sin(j),
                0.001 + 0.003 * sin(pi * t),
                0.001 + 0.006 * (j / 16) + 0.002 * sin(t * 7 + j),
            )

        tube(
            moustache,
            lambda t: 0.0003 + 0.00104 * sin(pi * t),
            rng.choice(wisps[:3]),
            21,
        )
# Goatee conforms to the chin instead of a floating oval.
for j in range(49):
    u = j / 48
    p = wave([face[i] for i in (176, 148, 152, 377, 400)], u)
    q = wave([face[i] for i in (181, 84, 17, 314, 405)], u)

    def chin(t):
        return q.lerp(p, t) + view @ pt(
            0.002 * sin(j + 9 * t),
            0.004 + 0.008 * sin(pi * t) + 0.003 * cos(11 * t + j),
            -0.007 + 0.006 * t - 0.002 * cos(14 * u),
        )

    tube(chin, lambda t: 0.00052 + 0.00201 * sin(pi * t), rng.choice(wisps), 18)

for j in range(49):
    a = tau * j / 49
    phi = tau * rng.random()

    def stray(t):
        b = t * (1.88 + 0.411 * cos(a))
        r = 0.119 + 0.017 * cos(14 * t + phi)
        return cap + pt(
            r * sin(a) * sin(b) - 0.033 * t**2,
            -r * cos(a) * sin(b) + 0.011 * cos(15 * t + a),
            r * cos(b) + 0.013 * sin(17 * t + phi),
        )

    tube(stray, lambda t: 0.00183 - 0.00168 * t, rng.choice(wisps + reed[:1]), 34)
for s in (-1, 1):
    for j in range(22):
        a = tau * rng.random()

        def nape(t):
            return cap + pt(
                (0.079 + 0.013 * sin(14 * t + a)) * s,
                -0.064 + 0.021 * sin(12 * t + a),
                0.064 - 0.174 * t + 0.009 * sin(9 * t + j),
            )

        tube(nape, lambda t: 0.0079 - 0.0074 * t, rng.choice(wisps), 26)
    for j in range(24):
        a = face[172 if s < 0 else 397]
        b = face[148 if s < 0 else 377]
        p = a.lerp(b, j / 24)
        tube(
            lambda t: p
            + view @ pt(0.006 * s, 0.001 + 0.008 * sin(pi * j / 24), -0.008 * t),
            lambda t: 0.0012 - 0.001 * t,
            rng.choice(wisps),
            5,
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
    lambda t, v: (318 + 5 * sin(tau * v), 94 - 16 * t),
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
    rear,
    lambda u, v: (337 + 17 * cos(tau * u), 211 - 88 * v),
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


# Quilted wrap, double shoulder yokes and the two rear adjusters.
for k in range(20):

    def panel(u, v):
        a = (k + u) / 20
        p = bodice(a, 0.048 + 0.848 * v)
        return p + pt(cos(tau * a), sin(tau * a), 0) * (
            0.016 + 0.008 * sin(pi * u) + 0.005 * cos(5 * tau * v)
        )

    patch("Quilted vest", panel, 9, 27, rear, lambda u, v: (314 + 15 * u, 213 - 97 * v))
    tube(lambda v: panel(0.031, v), 0.002, reed[1], 23)
for s in (-1, 1):
    for i in (-1, 1):

        def yoke(u, v):
            a = 0.25 if s == 1 else 0.75
            pos = (1 if s < 0 else -1) * i * (0.117 - 0.061 * v + 0.039 * (u - 0.5))
            return bodice(a + pos, 0.914 - 0.811 * v) + pt(
                0, 0.039 * s, 0.018 * (1 - v)
            )

        patch(
            "Bridle leather",
            yoke,
            12,
            34,
            rear,
            lambda u, v: (365 + 6 * u, 124 + 64 * v),
        )
        for u in (0.053, 0.935):
            tube(lambda t: yoke(u, t), 0.0035, reed[1], 33)
        for j in range(9):
            bead(yoke(0.211, 0.163 + 0.091 * j), 0.0049, iron)
        p = yoke(0.5, 0.304) + s * toward * 0.006
        ring(p, 0.031 * X, 0.028 * Z, 0.005, brass)
        tube(lambda t: p + Z * (0.027 - 0.031 * t), 0.0039, brass)
        for j in range(5):

            def bridge(u, v):
                a = (j + u) * pi / 5
                return pt(
                    (0.177 + 0.059 * (v - 0.5)) * i,
                    0.103 * cos(a),
                    1.443 + 0.095 * sin(a) + 0.011 * sin(pi * u),
                )

            patch(
                "Padded shoulder",
                bridge,
                11,
                15,
                rear,
                lambda u, v: (353 + 13 * j / 5 + 8 * v, 113 + 21 * u),
            )
            tube(lambda t: bridge(0.914, t), 0.003, reed[2], 17)
    for j in range(3):

        def band(u, v):
            a = (0.25 if s == 1 else 0.75) + 0.533 * (u - 0.5)
            return bodice(a, 0.154 + 0.208 * j + 0.098 * v) + pt(
                0.011 * cos(a * tau), s * 0.046 * sin(u * pi), 0
            )

        patch(
            "Breast strap",
            band,
            35,
            11,
            rear,
            lambda u, v: (319 + 47 * u, 212 + 12 * v),
        )
        tube(lambda t: band(t, 0.041), 0.0031, oak, 31)
oval(pt(0, -0.201, 1.381), 0.067 * X, 0.012 * Y, 0.082 * Z, oak, 26)
ring(pt(0, -0.215, 1.381), 0.067 * X, 0.082 * Z, 0.0047, brass)
for j in range(7):
    bead(
        pt(0.061 * cos(tau * j / 7), -0.217, 1.381 + 0.076 * sin(tau * j / 7)),
        0.0065,
        iron,
    )
# The cliff arch in the reference is painted into the silvering. A
# separate thin wet line catches moving light around the wiped patch.
frame = pt(0, 0.231, 1.318)
oval(frame - toward * 0.039, 0.129 * X, 0.051 * Y, 0.206 * Z, reed[1], 34)
oval(frame, 0.151 * X, 0.031 * Y, 0.231 * Z, reed[1], 41)


def mirror(u, v):
    a = u * tau
    return frame + pt(
        0.134 * v * cos(a), 0.035 + 0.011 * (1 - v * v), 0.205 * v * sin(a)
    )


glass = front.copy()
glass.name = "Reflected sea arch"
glass.metallic = 0.32
glass.roughness = 0.189
patch(
    "Silvered glass",
    mirror,
    73,
    21,
    glass,
    lambda u, v: (
        307 + 27 * v * cos(tau * u) + 4 * v * sin(tau * u),
        193 - 55 * v * sin(tau * u),
    ),
)
for i in range(4):
    ring(
        frame + toward * (0.034 - 0.005 * i),
        X * (0.134 + 0.006 * i),
        Z * (0.205 + 0.007 * i),
        0.0056,
        [tin, brass, reed[2], iron][i],
        66,
    )
for i in range(16):
    a = i * tau / 16
    p = frame + pt(0.145 * cos(a), 0.031, 0.219 * sin(a))
    bead(p, 0.0056, iron)
    if i % 4 == 0:
        oval(p, X * 0.02, Y * 0.008, Z * 0.021, brass)
        ring(p + toward * 0.009, 0.013 * X, 0.014 * Z, 0.0029, reed[1])
        bead(p + toward * 0.009, 0.0054, iron)
for j in range(28):
    a = rng.random() * 0.36 + 0.072
    v = rng.uniform(0.791, 0.957)
    bead(mirror(a, v), rng.uniform(0.001, 0.004), tin)
for j in range(3):

    def ascot(u, v):
        a = u * tau
        r = 0.086 + 0.016 * j + 0.026 * v + 0.009 * cos(4 * a + j)
        return pt(
            r * cos(a),
            r * sin(a) + 0.012,
            1.586 - 0.021 * j - 0.052 * v - 0.017 * sin(3 * a + j * 0.7),
        )

    patch(
        "Dried madder",
        ascot,
        62,
        14,
        rear,
        lambda u, v: (312 + 16 * cos(tau * u), 87 + 8 * v),
    )
    tube(lambda u: ascot(u, 0.94), 0.0031, oxblood, 61)
oval(pt(0, 0.016, 1.557), 0.097 * X, 0.103 * Y, 0.025 * Z, oxblood, 24)
brush.bone = "Kerchief"


def streamer(u, v):
    return pt(
        -0.049 - 0.225 * v + 0.053 * (u - 0.5),
        0.168 - 0.112 * v + 0.014 * cos(u * 7 + v * 6),
        1.54 - 0.077 * v + 0.034 * sin(v * 6 + u),
    )


patch("Knotted end", streamer, 14, 23, rear, lambda u, v: (338 + 13 * u, 83 + 9 * v))
tufts(lambda u: streamer(u, 1), 14, 0.0015, [reed[1], oxblood])
mist = glass.copy()
mist.name = "Film of condensation"
mist.roughness = 0.771
mist.metallic = 0.017


def wet(u, v):
    return u * 0.364 + 0.062, 0.667 + 0.302 * v + 0.024 * cos(11 * u)


patch(
    "Unwiped edge",
    lambda u, v: mirror(*wet(u, v)) + toward * 0.00072,
    31,
    9,
    mist,
    lambda u, v: (
        307
        + 27 * wet(u, v)[1] * cos(tau * wet(u, v)[0])
        + 4 * wet(u, v)[1] * sin(tau * wet(u, v)[0]),
        193 - 55 * wet(u, v)[1] * sin(tau * wet(u, v)[0]),
    ),
)
brush.bone = "Root"
oval(hip, 0.181 * X, 0.154 * Y, 0.162 * Z, reed[2], 26)
for i in range(8):
    brush.bone = f"Rear drape.{i}"

    def kilt(u, v):
        a = tau * (i + 1.126 * (u - 0.5) + 0.137 * v) / 8
        r = 0.181 + 0.094 * v + 0.014 * cos(9 * a + 7 * v) + 0.007 * cos(19 * a - 4 * v)
        drop = (
            0.471
            + 0.121 * cos(a)
            + 0.064 * sin(a)
            + 0.019 * sin(7 * a)
            + 0.015 * cos(17 * a)
        )
        return pt(r * sin(a), -0.91 * r * cos(a), 1.072 - v * drop)

    patch("Torn linen", kilt, 29, 24, rear, lambda u, v: (349 + 31 * u, 305 + 78 * v))
    tube(lambda u: kilt(u, 1), 0.0034, reed[1], 28)
    tufts(lambda u: kilt(u, 1), 22, 0.0017, [hemp, oak, reed[2]])
    repair(lambda t: kilt(0.439 + 0.13 * t, 0.72 + 0.153 * t), 6, X, hemp)
brush.bone = "Root"
for j in range(2):

    def belt(u, v):
        a = tau * u
        return pt(
            (0.206 + 0.016 * j) * cos(a),
            (0.203 + 0.019 * j) * sin(a),
            1.051 + 0.072 * v + 0.039 * j + 0.044 * j * sin(a + 1),
        )

    patch(
        "Oil belt",
        belt,
        65,
        12,
        rear,
        lambda u, v: (311 + 31 * cos(u * tau), 211 + 12 * v),
    )
    for v in (0.014, 0.981):
        tube(lambda t: belt(t, v), 0.0042, reed[1], 63)
    for i in range(29):
        bead(belt(i / 29, 0.231), 0.0048, iron)
    p = belt(0.761 if j == 0 else 0.204, 0.5)
    ring(p, X * 0.042, Z * 0.033, 0.0053, brass)
    tube(lambda t: p + X * 0.042 * t, 0.0031, iron)


def pouch(u, v):
    a = tau * u
    return pt(
        -0.103 + (0.101 + 0.011 * sin(6 * a + v)) * sin(a),
        -0.174 - 0.069 * cos(a) - 0.047 * v,
        1.062 - 0.213 * v + 0.017 * sin(2 * a),
    )


patch(
    "Instrument pouch",
    pouch,
    42,
    27,
    rear,
    lambda u, v: (354 + 21 * sin(tau * u), 273 + 48 * v),
)
for v in (0.047, 0.426, 0.941):
    tube(lambda t: pouch(t, v), 0.0052, oak, 42)
oval(pt(-0.102, -0.213, 0.857), 0.118 * X, 0.074 * Y, 0.023 * Z, reed[1], 24)
for u in (0.072, 0.907):
    tube(lambda t: pouch(u, t), 0.011, oak, 17)
    p = pouch(u, 0.578)
    ring(p, 0.017 * X, 0.018 * Z, 0.004, iron)
brush.bone = "Dust rag"
for s in (-1, 1):

    def hem(u, v):
        return pt(
            -0.061 + 0.071 * (u - 0.5) + s * 0.037 * v,
            0.211 + 0.058 * v + 0.019 * sin(12 * u + 7 * v),
            1.087 - v * (0.294 + 0.037 * s + 0.033 * sin(6 * u)),
        )

    patch("Lens cloth", hem, 24, 23, front, lambda u, v: (299 + 8 * u, 321 + 55 * v))
    tufts(lambda u: hem(u, 1), 19, 0.0014, [hemp, cream, reed[1]])
brush.bone = "Whisk"


def handle(t):
    return pt(0.178 + 0.049 * t, 0.162 + 0.026 * t, 1.072 - 0.383 * t)


tube(handle, 0.0091, oak)
ring(handle(0.062), X * 0.021, Z * 0.024, 0.0044, brass)
ring(handle(0.821), X * 0.019, Z * 0.024, 0.0041, iron)
p = handle(1)
oval(p, X * 0.075, Y * 0.027, Z * 0.018, oak, 16)
for i in range(31):
    f = i / 30 - 0.5
    tube(
        lambda t: p
        + pt(
            0.123 * f * (1 + 0.29 * t), 0.013 * sin(i * 5), -0.067 * t - 0.014 * abs(f)
        ),
        0.0054,
        rng.choice([hemp, cream, reed[4]]),
        8,
    )
brush.bone = "Bells"
for j in range(2):
    p = pt(0.124 - j * 0.051, 0.229, 0.882 + 0.073 * j)
    tube(lambda t: p.lerp(pt(0.121, 0.215, 1.097), t), 0.0047, oak)
    tube(lambda t: p - Z * 0.054 * t, lambda t: 0.011 + 0.016 * t * t, brass)
    ring(p - Z * 0.054, X * 0.027, Y * 0.027, 0.0036, iron, 19)
    bead(p - Z * 0.059, 0.0083, brass)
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
    # when Kito kneels to catch the light.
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
        lambda u, v: (381 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (371 + 9 * sin(tau * u), 616 - 41 * v),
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
        "Loft linen",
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
    oval(a, 0.079 * X, 0.079 * Y, 0.067 * Z, hemp)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Pushed up linen",
            gather,
            12,
            42,
            rear,
            lambda u, v: (414 + 11 * sin(tau * v), 181 + 18 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, hemp, 44)
    brush.bone = "Forearm." + s
    oval(e, 0.066 * X, 0.065 * Y, 0.07 * Z, hemp, 17)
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
        lambda u, v: (408 - 4 * u + 4 * cos(v * tau), 249 + 41 * u),
    )
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.217 * u, v),
        11,
        39,
        front,
        lambda u, v: (405 + 11 * cos(tau * v), 223 + 11 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.076 + j * 0.113 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.188, v), 19, 0.001, [cream, hemp, reed[2]])
    for j in range(3):
        tube(
            lambda t: arm(0.866 + 0.051 * j + 0.021 * cos(t * tau + 2 * j), t),
            0.0058,
            reed[1] if j != 1 else iron,
            34,
        )
    brush.bone = "Hand." + s
    oval(w, 0.032 * X, 0.032 * Y, 0.036 * Z, skin, 16)
    oval(h + pt(0.014 * side, 0, 0.027), 0.024 * X, 0.047 * Y, 0.047 * Z, skin, 21)
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        y = 0.029 - 0.0195 * j
        r = [0.0093, 0.0099, 0.0095, 0.00851][j]
        points = [
            pt(0.021 * side, y, 0.031),
            pt(0.032 * side, y, 0.011),
            pt(0.031 * side, y + 0.002, -0.008),
            pt(0.017 * side, y + 0.004, -0.023),
            pt(-0.003 * side, y + 0.005, -0.022),
            pt(-0.017 * side, y + 0.008, -0.007 - 0.002 * j),
        ]

        def finger(t):
            return h + wave(points, t)

        tube(
            finger,
            lambda t: r * (1.156 - 0.391 * t + 0.063 * cos(10 * pi * t)),
            skin,
            25,
        )
        for t in (0.196, 0.414, 0.594, 0.807, 1):
            bead(finger(t), r * (1.181 - 0.391 * t), skin)
        oval(
            finger(0.888) + pt(-side * 0.007, 0, -0.003),
            X * 0.002,
            Y * 0.005,
            Z * 0.0062,
            rose,
        )
    brush.bone = "Thumb." + s
    points = [
        pt(-0.002 * side, 0.014, 0.051),
        pt(-0.023 * side, 0.024, 0.026),
        pt(-0.021 * side, 0.038, 0.011),
        pt(-0.011 * side, 0.043, -0.004),
        pt(0.006 * side, 0.044, -0.017),
    ]
    tube(lambda t: h + wave(points, t), lambda t: 0.019 - 0.009 * t, skin, 26)
    bead(h + points[-1], 0.011, skin)
    oval(h + points[-1] + toward * 0.01, 0.007 * X, 0.002 * Y, 0.005 * Z, rose)
brush.bone = "Implement"
tube(lambda t: hand + Y * (0.051 - 0.102 * t), 0.009, oak)
ring(hand - Z * 0.032, 0.051 * Y, 0.042 * Z, 0.0054, brass, 37)
for k in (-1, 1):
    bead(hand + Y * 0.051 * k, 0.012, iron)
brush.bone = "Phial"
ring(hang, 0.016 * X, 0.017 * Z, 0.004, iron, 19)
tube(lambda t: hang - Z * t * 0.062, 0.019, brass)
for j in range(3):
    ring(
        hang - Z * (0.022 + j * 0.012),
        0.022 * X,
        0.022 * Y,
        0.0044,
        reed[1] if j == 1 else brass,
        23,
    )
# Transparent glass sides over the swinging oil and its meniscus.
bottle_glass = material("Flask", (0.332, 0.396, 0.451))
bottle_glass.metallic = 0.144
bottle_glass.roughness = 0.131
bottle_glass.diffuse_color = (0.366, 0.417, 0.457, 0.355)
bottle_glass.use_nodes = True
bottle_glass.surface_render_method = "BLENDED"
flask = bottle_glass.node_tree.nodes.get("Principled BSDF")
flask.inputs["Base Color"].default_value = (0.287, 0.334, 0.389, 1)
flask.inputs["Alpha"].default_value = 0.214
flask.inputs["Metallic"].default_value = 0.161
flask.inputs["Roughness"].default_value = 0.131
oval(bottle, 0.069 * X, 0.069 * Y, 0.073 * Z, bottle_glass, 35)
for k in range(4):
    a = k * pi / 2
    tube(
        lambda t: bottle
        + pt(
            0.071 * sin(t * pi) * cos(a),
            0.071 * sin(t * pi) * sin(a),
            0.072 * cos(t * pi),
        ),
        0.0022,
        iron,
        29,
    )
ring(bottle - Z * 0.052, 0.047 * X, 0.047 * Y, 0.0046, brass)
for i in range(5):
    bead(
        bottle + pt(0.031 - 0.006 * i, 0.051 + 0.003 * i, 0.036 - 0.003 * i),
        0.004 - i * 0.00061,
        pearl,
    )
brush.bone = "Oil"
brush.grid(
    "Tincture",
    lambda u, v: bottle
    + pt(
        0.064 * sin(v * pi / 2) * cos(tau * u),
        0.064 * sin(v * pi / 2) * sin(tau * u),
        -0.067 * cos(v * pi / 2),
    ),
    39,
    16,
    crystal,
)
oval(bottle, X * 0.064, Y * 0.064, Z * 0.003, gilt, 29)
for j in range(12):
    a = j * tau / 12
    bead(bottle + pt(0.056 * sin(a), 0.056 * cos(a), 0.003), 0.0028, brass)
brush.bone = "Chamois"
oval(rag, X * 0.017, Y * 0.054, Z * 0.012, hemp)
for j in range(3):
    brush.bone = "Fold"

    def chamois(u, v):
        a = pi * (u - 0.5)
        return rag + pt(
            (j - 1) * (0.023 + 0.041 * v) + 0.014 * sin(17 * u + 8 * v),
            (0.052 + 0.084 * v) * sin(a) - 0.026 * cos(a) + 0.011 * cos(14 * u - 6 * v),
            -0.009 - v * (0.342 + 0.063 * cos(4 * u + 2 * j) + 0.019 * sin(17 * u)),
        )

    cloth = patch(
        "Chamois", chamois, 31, 29, front, lambda u, v: (219 + 14 * u, 377 + 51 * v)
    )
    tail = cloth.vertex_groups.new(name="Hem")
    for v in cloth.data.vertices:
        weight = smooth((v.index // 32 / 29 - 0.231) / 0.473)
        tail.add([v.index], weight, "REPLACE")
        cloth.vertex_groups["Fold"].add([v.index], 1 - weight, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    cloth.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    brush.bone = "Hem"
    tufts(lambda u: chamois(u, 1), 18, 0.0015, [cream, hemp, reed[2]])
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    heel = stride**2
    breath = float(name == "Idle") * sin(2 * p)
    # Wipe a semicircle, leave the top in fog. Compare the two halves.
    raise_rag = beat("Idle", 0.015, 0.207, 0.481, 0.682)
    wipe = raise_rag * sin(2 * p)
    inspect = beat("Idle", 0.253, 0.479, 0.619, 0.826)
    look = beat("Idle", 0.597, 0.792, 0.849, 0.989)
    # Pull the phial past the hip, snap the ring forward and let the
    # weight overtake the wrist. Shoulder leads, fluid lags farthest.
    draw = beat("Attack", 0, 0.163, 0.219, 0.408)
    turn = beat("Attack", 0.061, 0.254, 0.313, 0.523)
    plant = beat("Attack", 0.178, 0.457, 0.687, 0.962)
    step = beat("Attack", 0.178, 0.283, 0.342, 0.457) + beat(
        "Attack", 0.687, 0.764, 0.833, 0.962
    )
    snap = beat("Attack", 0.207, 0.493, 0.537, 0.764)
    drive = beat("Attack", 0.349, 26 / 50, 26 / 50, 0.711)
    whip = beat("Attack", 0.339, 26 / 50, 0.544, 0.771)
    coast = beat("Attack", 0.513, 0.666, 0.713, 0.867)
    recover = beat("Attack", 0.711, 0.815, 0.873, 0.991)
    recoil = beat("Hit", 0, 0.161, 0.247, 0.556)
    cover = beat("Hit", 0.127, 0.362, 0.482, 0.831)
    reset = beat("Hit", 0.437, 0.634, 0.728, 0.979)
    # Look through the bottle and turn the silvering towards the sun.
    read = beat("Victory", 0.029, 0.289, 0.425, 0.653)
    rise = beat("Victory", 0.226, 0.47, 0.726, 0.937)
    flash = beat("Victory", 0.361, 0.567, 0.649, 0.803)
    greet = beat("Victory", 0.603, 0.92)
    # Shield the glass from drifting sand and settle on the rear leg.
    hug = beat("Yield", 0.014, 0.293)
    sag = beat("Yield", 0.119, 0.347, 0.486, 0.742)
    sink = beat("Yield", 0.236, 0.78)
    bend = beat("Yield", 0.462, 0.943)
    shift = pt(
        0.038 * stride
        - 0.053 * raise_rag
        + 0.027 * wipe
        + 0.033 * inspect
        - 0.032 * look
        - 0.061 * draw
        + 0.086 * turn
        + 0.041 * plant
        - 0.094 * drive
        - 0.059 * coast
        + 0.042 * recover
        - 0.119 * recoil
        + 0.082 * reset
        + 0.039 * read
        - 0.053 * rise
        + 0.048 * flash
        + 0.063 * greet
        - 0.072 * hug
        + 0.048 * sag
        + 0.067 * sink,
        0.019 * heel
        + 0.026 * raise_rag
        + 0.017 * inspect
        - 0.034 * look
        - 0.069 * draw
        - 0.034 * turn
        + 0.151 * plant
        + 0.111 * drive
        + 0.061 * coast
        - 0.061 * recoil
        + 0.026 * cover
        + 0.031 * reset
        + 0.028 * read
        - 0.048 * rise
        + 0.047 * flash
        - 0.041 * greet
        + 0.043 * hug
        - 0.047 * sink
        + 0.014 * bend,
        0.009 * breath
        - 0.033 * heel
        - 0.023 * raise_rag
        - 0.027 * inspect
        + 0.011 * look
        - 0.051 * draw
        - 0.059 * turn
        - 0.049 * plant
        - 0.058 * drive
        - 0.041 * coast
        - 0.046 * recover
        - 0.03 * recoil
        - 0.081 * cover
        - 0.024 * read
        + 0.016 * rise
        - 0.043 * flash
        - 0.016 * greet
        - 0.031 * hug
        - 0.049 * sag
        - 0.223 * sink
        - 0.038 * bend,
    )
    key("Root", Q(), shift)
    yaw = (
        0.173 * stride
        + 0.124 * raise_rag
        + 0.041 * wipe
        + 0.207 * inspect
        - 0.239 * look
        + 0.269 * draw
        + 0.287 * turn
        - 0.291 * snap
        - 0.143 * drive
        - 0.391 * coast
        + 0.231 * recover
        - 0.442 * recoil
        + 0.124 * cover
        + 0.147 * reset
        - 0.174 * read
        - 0.169 * rise
        + 0.575 * flash
        - 0.136 * greet
        + 0.264 * hug
        - 0.216 * sag
        + 0.188 * bend
    )
    pitch = (
        0.027 * breath
        + 0.076 * heel
        + 0.074 * raise_rag
        + 0.132 * inspect
        - 0.086 * look
        - 0.083 * draw
        + 0.221 * turn
        + 0.256 * drive
        + 0.124 * coast
        + 0.113 * recover
        - 0.249 * recoil
        + 0.262 * cover
        + 0.124 * read
        - 0.187 * rise
        - 0.109 * flash
        + 0.071 * greet
        + 0.126 * hug
        + 0.169 * sag
        + 0.151 * sink
        + 0.288 * bend
    )
    lean = (
        0.067 * stride
        - 0.092 * raise_rag
        + 0.074 * wipe
        + 0.139 * inspect
        - 0.123 * look
        - 0.138 * draw
        + 0.19 * turn
        + 0.078 * snap
        - 0.157 * drive
        - 0.178 * coast
        + 0.137 * recover
        - 0.215 * recoil
        + 0.131 * reset
        + 0.116 * read
        - 0.107 * rise
        + 0.161 * flash
        + 0.088 * greet
        - 0.106 * hug
        + 0.119 * sag
        + 0.091 * bend
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.76 * yaw
            - 0.367 * walk
            - 0.451 * raise_rag
            - 0.171 * wipe
            - 0.193 * inspect
            - 0.876 * look
            - 0.52 * draw
            - 0.173 * turn
            - 0.452 * snap
            - 0.166 * coast
            - 0.186 * recover
            + 0.168 * recoil
            - 0.582 * cover
            + 0.27 * read
            + 0.214 * rise
            - 0.617 * flash
            - 0.243 * greet
            - 0.512 * hug
            - 0.261 * bend,
        )
        @ Q(
            X,
            -0.43 * pitch
            + 0.021 * breath
            + 0.108 * walk
            + 0.429 * raise_rag
            + 0.246 * inspect
            - 0.093 * look
            + 0.102 * draw
            + 0.184 * turn
            + 0.121 * snap
            + 0.236 * coast
            - 0.149 * recoil
            + 0.216 * cover
            + 0.364 * read
            - 0.313 * rise
            - 0.116 * flash
            + 0.18 * greet
            + 0.272 * hug
            + 0.116 * sag
            + 0.177 * sink
            + 0.201 * bend,
        )
        @ Q(
            Y,
            -0.719 * lean
            + 0.123 * inspect
            - 0.157 * look
            + 0.104 * turn
            - 0.126 * recoil
            + 0.209 * read
            - 0.127 * flash
            - 0.167 * greet
            + 0.132 * bend,
        ),
    )
    drift = (
        0.041 * breath
        + 0.138 * stride
        - 0.13 * raise_rag
        + 0.129 * wipe
        + 0.147 * look
        + 0.156 * draw
        - 0.183 * turn
        + 0.241 * drive
        - 0.289 * coast
        + 0.157 * recover
        - 0.216 * recoil
        + 0.157 * cover
        - 0.174 * reset
        + 0.131 * read
        - 0.199 * rise
        + 0.167 * flash
        - 0.174 * greet
        + 0.139 * sag
        - 0.114 * bend
    )
    for j in range(8):
        a = tau * j / 8
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.197 * stride * sin(a)
                + 0.331 * drift
                - 0.176 * plant
                - 0.145 * drive
                - 0.147 * coast
                - 0.181 * sink
                + 0.161 * cos(a) * sink,
            )
            @ Q(
                Y,
                -0.049 * stride
                - sin(a)
                * (
                    0.094 * heel
                    + 0.162 * turn
                    + 0.131 * plant
                    + 0.121 * cover
                    + 0.133 * sink
                ),
            ),
        )
    key(
        "Whisk",
        Q(
            X,
            -0.753 * drift
            - 0.223 * heel
            - 0.171 * plant
            - 0.151 * drive
            - 0.302 * sink,
        )
        @ Q(
            Y,
            -0.079 * stride
            - 0.179 * turn
            - 0.116 * snap
            - 0.111 * cover
            - 0.149 * sink,
        ),
    )
    key(
        "Bells",
        Q(
            X,
            0.427 * drift
            - 0.142 * heel
            - 0.238 * plant
            - 0.149 * drive
            - 0.221 * coast
            - 0.391 * sink,
        )
        @ Q(
            Y,
            -0.109 * stride
            + 0.131 * turn
            + 0.174 * drive
            - 0.181 * coast
            + 0.151 * sag,
        ),
    )
    key(
        "Dust rag",
        Q(
            X,
            0.277 * drift
            - 0.201 * heel
            - 0.189 * turn
            - 0.216 * plant
            - 0.189 * drive
            - 0.129 * coast
            - 0.433 * sink,
        )
        @ Q(
            Y,
            0.137 * stride - 0.123 * turn - 0.136 * drive + 0.124 * reset - 0.156 * sag,
        ),
    )
    key(
        "Kerchief",
        Q(Y, 0.141 * stride + 0.291 * drift - 0.161 * rise + 0.183 * bend)
        @ Q(Z, -0.397 * yaw + 0.144 * heel),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(-0.023 * plant, 0.393 * plant, 0.069 * step) if s == "1" else V())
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
            goal = h + pt(
                -0.041
                + 0.021 * stride
                + 0.301 * raise_rag
                + 0.098 * wipe
                + 0.052 * inspect
                - 0.063 * look
                + 0.114 * draw
                - 0.096 * turn
                - 0.121 * plant
                - 0.103 * drive
                - 0.091 * coast
                + 0.082 * recover
                - 0.126 * recoil
                + 0.284 * cover
                - 0.051 * reset
                + 0.111 * read
                - 0.107 * rise
                - 0.151 * flash
                - 0.061 * greet
                + 0.346 * hug
                + 0.061 * sag
                + 0.051 * bend,
                -0.121 * stride
                + 0.268 * raise_rag
                + 0.043 * inspect
                + 0.024 * look
                + 0.251 * draw
                + 0.091 * turn
                - 0.157 * plant
                - 0.082 * drive
                + 0.051 * coast
                + 0.104 * recoil
                + 0.308 * cover
                + 0.089 * reset
                + 0.214 * read
                + 0.117 * rise
                + 0.134 * flash
                + 0.081 * greet
                + 0.254 * hug
                + 0.047 * sag
                + 0.021 * bend,
                0.019 * heel
                + 0.528 * raise_rag
                + 0.063 * wipe
                + 0.051 * inspect
                + 0.071 * look
                + 0.323 * draw
                + 0.121 * turn
                + 0.196 * plant
                + 0.123 * drive
                + 0.106 * coast
                + 0.093 * recover
                + 0.239 * recoil
                + 0.443 * cover
                + 0.117 * reset
                + 0.249 * read
                + 0.127 * rise
                + 0.24 * flash
                + 0.082 * greet
                + 0.484 * hug
                + 0.047 * sag
                - 0.046 * bend,
            )
            wrist = (
                Q(
                    Z,
                    0.14 * stride
                    + 0.264 * wipe
                    + 0.276 * draw
                    - 0.364 * drive
                    + 0.349 * cover
                    + 0.417 * read
                    + 0.29 * hug,
                )
                @ Q(
                    X,
                    -0.272 * stride
                    - 1.187 * raise_rag
                    - 0.87 * draw
                    - 0.349 * turn
                    + 0.297 * drive
                    - 0.316 * coast
                    - 0.423 * recoil
                    - 1.047 * cover
                    - 0.449 * read
                    - 0.391 * flash
                    - 1.126 * hug,
                )
                @ Q(
                    Y,
                    -0.171 * stride
                    - 0.819 * raise_rag
                    - 0.416 * draw
                    + 0.281 * plant
                    + 0.315 * drive
                    + 0.216 * recoil
                    - 0.913 * cover
                    - 0.321 * read
                    + 0.428 * flash
                    - 0.916 * hug,
                )
            )
            target = goal - wrist @ (h - w)
            guide = pt(-0.626, -0.164, -0.707)
            cotton = (
                Q(Z, 0.49 * drift - 0.212 * wipe + 0.261 * flash)
                @ Q(
                    X,
                    -0.242 * stride
                    + 0.151 * wipe
                    + 0.301 * turn
                    - 0.491 * drive
                    + 0.426 * coast
                    + 0.346 * reset
                    - 0.183 * sag
                    + 0.139 * bend,
                )
                @ Q(
                    Y,
                    0.217 * stride
                    - 0.239 * turn
                    + 0.423 * drive
                    + 0.178 * recoil
                    + 0.209 * flash,
                )
            )
            key("Chamois")
            key("Fold", (spine @ wrist).inverted() @ cotton)
            key(
                "Hem",
                Q(
                    X,
                    0.629 * drift
                    + 0.237 * walk * cos(p)
                    - 0.321 * plant
                    + 0.293 * recover
                    + 0.141 * rise
                    - 0.174 * bend,
                )
                @ Q(Y, -0.426 * drift + 0.168 * coast + 0.169 * cover + 0.153 * sag),
            )
        else:
            goal = h + pt(
                0.048
                + 0.026 * stride
                + 0.047 * raise_rag
                + 0.071 * look
                + 0.124 * draw
                + 0.187 * turn
                - 0.187 * snap
                - 0.161 * drive
                - 0.342 * coast
                + 0.123 * recover
                + 0.153 * recoil
                + 0.088 * cover
                + 0.107 * reset
                - 0.141 * read
                + 0.018 * rise
                + 0.083 * flash
                + 0.142 * greet
                + 0.063 * hug
                + 0.102 * sink
                - 0.046 * bend,
                0.137 * stride
                + 0.029 * raise_rag
                - 0.057 * inspect
                + 0.069 * look
                - 0.207 * draw
                + 0.075 * turn
                + 0.296 * snap
                + 0.511 * drive
                + 0.329 * coast
                + 0.159 * recover
                + 0.121 * recoil
                + 0.169 * cover
                + 0.172 * reset
                + 0.317 * read
                + 0.241 * rise
                + 0.115 * flash
                + 0.117 * greet
                + 0.109 * hug
                + 0.176 * sink
                + 0.116 * bend,
                0.031 * heel
                + 0.017 * breath
                + 0.051 * inspect
                + 0.038 * look
                + 0.167 * draw
                + 0.193 * turn
                + 0.324 * snap
                + 0.146 * drive
                + 0.201 * coast
                + 0.104 * recover
                + 0.296 * recoil
                + 0.123 * cover
                + 0.127 * reset
                + 0.556 * read
                + 0.738 * rise
                + 0.091 * flash
                + 0.153 * greet
                + 0.135 * hug
                + 0.131 * sag
                + 0.043 * sink
                + 0.136 * bend,
            )
            orient = (
                Q(
                    Z,
                    -0.127 * stride
                    + 0.22 * turn
                    - 0.361 * drive
                    - 0.51 * coast
                    + 0.34 * reset
                    + 0.19 * flash,
                )
                @ Q(
                    X,
                    -0.368 * stride
                    + 0.71 * draw
                    - 0.391 * turn
                    - 0.856 * snap
                    - 0.586 * drive
                    - 0.64 * coast
                    - 0.261 * recover
                    - 0.618 * recoil
                    - 0.397 * reset
                    - 1.181 * read
                    - 1.688 * rise
                    - 0.467 * greet
                    - 0.209 * hug
                    - 0.303 * sink,
                )
                @ Q(
                    Y,
                    -0.19 * stride
                    - 0.497 * turn
                    + 0.166 * drive
                    + 0.793 * coast
                    - 0.479 * recoil
                    + 0.326 * read
                    - 0.319 * rise
                    - 0.257 * flash
                    - 0.263 * sink,
                )
            )
            wrist = spine.inverted() @ orient
            target = hip + spine.inverted() @ (goal - orient @ (h - w) - hip)
            guide = pt(0.714, -0.201, -0.741)
            swing = Q(
                Y,
                -0.137 * stride
                + 0.164 * draw
                - 0.291 * turn
                + 0.041 * drive
                + 0.874 * coast
                - 0.364 * recover
                - 0.412 * recoil
                + 0.223 * reset
                + 0.169 * rise
                - 0.336 * flash
                - 0.109 * sink,
            ) @ Q(
                X,
                -0.601 * stride
                + 0.071 * inspect
                - 0.177 * look
                + 0.764 * draw
                + 0.396 * turn
                - 1.646 * whip
                - 0.346 * coast
                + 0.392 * recover
                - 0.641 * recoil
                + 0.597 * cover
                - 0.473 * reset
                - 0.321 * read
                - 0.627 * rise
                - 0.314 * flash
                + 0.291 * greet
                - 0.196 * hug
                + 0.287 * sag
                - 0.231 * bend,
            )
            key("Implement")
            key("Phial", orient.inverted() @ swing)
            key(
                "Oil",
                swing.inverted()
                @ Q(X, -0.483 * drift - 0.216 * drive + 0.148 * coast + 0.197 * rise)
                @ Q(Y, 0.302 * drift + 0.209 * turn - 0.231 * coast),
            )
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
            + 0.034 * stride
            + 0.057 * raise_rag
            + 0.084 * turn
            + 0.091 * drive
            + 0.093 * recoil
            - 0.057 * reset
            + 0.069 * rise
            + 0.061 * hug
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(Y, int(s) * curl * (0.417 + 0.062 * j)))
        key("Thumb." + s, Q(X, -0.518 * curl))


bake(rig, (102, 32, 50, 16, 70, 54), pose)
