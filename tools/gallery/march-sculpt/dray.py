"""Vaila Dray, beach glass grader. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 53965
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Beach glass grader")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1040)
front = paint("Sea arch", folder / "march-concepts/vaila_dray.webp")
rear = paint("Jetty", folder / "march-back-paintings/vaila_dray-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.29, 0.137, 0.081))
rose = material("Nail beds", (0.372, 0.188, 0.129))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.103 * k, 0.024 * k, 0.008 * k))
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

plum = material("Aubergine", (0.076, 0.034, 0.069))
claret = material("Claret", (0.104, 0.045, 0.066))
algae = [
    material("Bottle green " + str(i), (0.026 * k, 0.072 * k, 0.069 * k))
    for i, k in enumerate((0.572, 0.91, 1.221, 1.749, 2.071, 2.822, 3.491))
]
for shard in algae:
    shard.metallic = 0.262
    shard.roughness = 0.237
tilt = Q(Y, -0.193) @ Q(X, 0.309)
across = tilt @ X
fwd = tilt @ toward
normal = tilt @ Z
sieve = pt(0.014, 0.428, 1.212)
arms = {}
for s in (-1, 1):
    h = sieve + s * 0.249 * across
    arms[str(s)] = (
        pt(0.189 * s, 0.007, 1.472),
        pt(0.331 * s, 0.121, 1.236 + 0.041 * s),
        h + s * 0.037 * across - 0.062 * fwd + 0.014 * normal,
        h,
    )
handles = {"-1": fwd, "1": fwd}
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
    foot = pt(sign * 0.157, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)


place("Implement", sieve, sieve + 0.219 * fwd, "Hand.-1")
for j in range(6):
    a = j * tau / 6
    p = sieve - 0.079 * normal + 0.088 * (cos(a) * across + sin(a) * fwd)
    place(f"Glass.{j}", p, p + 0.046 * normal, "Implement")
place("Net", pt(-0.189, 0.153, 1.081), pt(-0.287, 0.196, 0.634), "Root")
place("Bag", pt(-0.167, -0.166, 1.091), pt(-0.231, -0.226, 0.899), "Root")
place("Ponytail", pt(-0.036, -0.101, 1.684), pt(-0.065, -0.179, 1.482), "Head")
place("Curls", pt(-0.065, -0.179, 1.482), pt(-0.18, -0.201, 1.238), "Ponytail")
place("Apron", pt(0.028, 0.194, 1.111), pt(0.014, 0.247, 0.576), "Root")
place("Locket", pt(0, 0.239, 1.394), pt(0, 0.239, 1.317), "Spine")
for j in range(8):
    a = tau * j / 8
    p = pt(0.206 * sin(a), -0.192 * cos(a), 1.088)
    place(f"Rear drape.{j}", p, p - Z * 0.757, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw towards the green glass.
view = Q(Z, 0.354) @ Q(Y, 0.121) @ Q(X, 0.192)
origin = pivot + pt(0.012, 0.088, 0.026)


# Vaila examines a rough edge through slightly hooded lids.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    lid = material("Copper lids", (0.153, 0.062, 0.042))
    white = bpy.data.materials["Warm sclera"]
    white.diffuse_color = (0.193, 0.119, 0.081, 1)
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
                z = r * v * sin(tau * u) + (0.00134 if mat == light else 0.00015)
                return cornea(x, min(1, max(-1, z / (opening * sin(pi * x))))) + n * d

            brush.grid("Amber iris", disk, 34, 11, mat)
        for h in (-1, 1):
            tube(
                lambda t: cornea(t, h) + dz * h * 0.00085,
                lambda t: 0.00029 + 0.00082 * sin(pi * t),
                lid,
                31,
            )
        brush.grid(
            "Lowered lid",
            lambda t, v: cornea(t, 1)
            + n * (0.0012 - 0.0027 * v)
            + dz * (0.011 * v - 0.00093) * sin(pi * t),
            26,
            11,
            lid,
        )
        tube(
            lambda t: cornea(t, 1) + n * 0.0017 - dz * 0.00084 * sin(pi * t),
            lambda t: 0.00056 + 0.00087 * sin(pi * t),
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
        q.z *= 1.024
        q.y *= 0.945
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "vaila_dray",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.207,
    False,
    0.539,
    0.00393,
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
    target = V((326 + 7 * q, 660 - 94 - 6 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((346 + 7 * u, 589)), v)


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
        return painted(src.lerp(V((325 + 6 * v, 573 - 7 * v + 4 * u)), v**0.67))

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
            rng.choice(wisps + reed[2:]),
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
    ([61, 78, 81, 13, 311, 308, 291], 0.00089, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00077, shadow),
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
    ([91, 181, 17, 405, 321], rose, 0.00058),
    ([90, 180, 83, 18, 313, 404, 320], shadow, 0.00039),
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


# Copper hair drawn through a folded cap, knotted at the nape.
cap = pt(0.001, -0.008, 1.74)
oval(cap, X * 0.103, Y * 0.095, Z * 0.104, wisps[1], 33)
for s in (-1, 1):
    for j in range(29):
        f = j / 28
        lock = [
            pt(0.033, 0.036, 1.798),
            pt(0.022 + 0.04 * s, 0.076 - 0.034 * f, 1.803 + 0.018 * f),
            pt(0.081 * s + 0.018, 0.058 - 0.044 * f, 1.764 + 0.027 * f),
            pt(0.094 * s, 0.032 - 0.088 * f, 1.738 + 0.039 * f),
            pt(0.092 * s, -0.043, 1.706 + 0.033 * f),
            pt(0.037 * s, -0.123, 1.698),
        ]

        def plait(t):
            return wave(lock, t) + pt(
                0.009 * cos(t * 12 + j),
                0.008 * cos(t * 17 + j),
                0.009 * sin(t * 14 + j),
            )

        tube(
            plait,
            lambda t: 0.0027 + 0.0026 * sin(t * pi),
            rng.choice(wisps + reed[:3]),
            27,
        )
        tube(
            lambda t: plait(t) + pt(0.006 * s, 0.002, 0.003),
            0.0013,
            rng.choice(wisps + reed[2:]),
            26,
        )
    for j in range(13):
        a = rng.random()

        def loose(t):
            return pt(
                0.014 + s * (0.087 + 0.023 * a) * sin(t * 2.048),
                0.064 - 0.118 * t + 0.019 * sin(t * 18 + j),
                1.788 - 0.161 * t + 0.019 * cos(t * 18 + j),
            )

        tube(loose, lambda t: 0.0027 - 0.00232 * t, rng.choice(wisps), 31)


def linen(u, v):
    a = u * tau
    b = v * (1.384 + 0.121 * cos(a) - 0.224 * sin(a) + 0.042 * cos(5 * a))
    r = 0.127 + 0.005 * sin(19 * a + 0.7 * b) + 0.006 * sin(9 * a - 4 * b)
    return cap + pt(
        r * cos(a) * sin(b), 1.097 * r * sin(a) * sin(b) - 0.009, 0.128 * cos(b) - 0.002
    )


patch(
    "Linen snood",
    linen,
    77,
    36,
    front,
    lambda u, v: (315 + 29 * cos(tau * u) * v, 31 + 9 * sin(tau * u) + 3 * v),
)
for v in (0.783, 0.867, 0.956, 0.995):
    tube(lambda t: linen(t, v), 0.0041, hemp if v < 0.91 else pearl, 81)
for i in range(10):
    a = i * 0.142

    def curl(t):
        return pt(
            0.084 + 0.013 * sin(17 * t + a) + 0.026 * t,
            0.048 + 0.016 * cos(17 * t + a) - 0.017 * t,
            1.787 - (0.15 + 0.018 * sin(i)) * t + 0.014 * cos(14 * t + a),
        )

    tube(curl, lambda t: 0.00198 - 0.00163 * t, rng.choice(wisps), 29)
for j in range(9):

    def strand(t):
        return pt(
            -0.032 - 0.045 * sin(t * 2.137) + 0.011 * sin(17 * t + j * 0.181),
            0.081 - 0.087 * t + 0.016 * cos(15 * t + j * 0.181),
            1.797 - 0.17 * t + 0.012 * cos(t * 16 + j * 0.17),
        )

    tube(strand, lambda t: 0.0027 - 0.0022 * t, rng.choice(wisps), 26)
for i in range(23):
    a = i * tau / 23
    p = pt(-0.022, -0.131, 1.692)

    def knot(t):
        return p + pt(
            0.047 * cos(t * tau),
            0.039 * sin(t * tau) * cos(a),
            0.046 * sin(t * tau) * sin(a),
        )

    tube(knot, 0.0091, rng.choice([hemp, pearl, reed[4]]), 19)
path = [
    pt(-0.041, -0.104, 1.718),
    pt(-0.043, -0.172, 1.634),
    pt(-0.061, -0.188, 1.538),
    pt(-0.081, -0.216, 1.409),
    pt(-0.137, -0.233, 1.284),
    pt(-0.178, -0.218, 1.208),
]
for k in range(2):
    brush.bone = ("Ponytail", "Curls")[k]
    for j in range(34):
        a = j * tau / 34

        def curl(t):
            u = (t + k) * 0.5
            return wave(path, u) + pt(
                0.056 * cos(a) + 0.022 * sin((23 + 4 * sin(3 * j)) * u + 2 * j),
                0.042 * sin(a) + 0.021 * sin((19 + 6 * cos(7 * j)) * u + 6 * a),
                0.015 * cos(27 * u + 3 * j) + 0.046 * sin(a) * u,
            )

        tube(curl, lambda t: 0.0126 - 0.0057 * (t + k), rng.choice(wisps), 23)
        tube(lambda t: curl(t) + Y * 0.009, 0.00137, rng.choice(wisps + reed[2:]), 23)
for k in range(2):
    brush.bone = ("Ponytail", "Curls")[k]
    for j in range(14):
        phase = tau * rng.random()

        def fly(t):
            u = 0.5 * (k + t)
            return wave(path, u) + pt(
                0.074 * sin(phase) + 0.021 * sin(21 * u + j),
                -0.081 + 0.017 * sin(31 * u + phase),
                0.016 * cos(19 * u + phase),
            )

        tube(fly, lambda t: 0.0027 - 0.0011 * (k + t), rng.choice(wisps), 27)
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
    lambda t, v: (320 + 6 * sin(tau * v), 127 - 18 * t),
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
    return pt((1.027 * w + r) * cos(a), (0.968 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (324 + 14 * cos(tau * u), 189 - 37 * v),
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


# Bias cut corset panels, lacing from the waist up.
for j in range(17):

    def panel(u, v):
        a = (j + u) / 17
        return bodice(a, 0.056 + 0.774 * v) + pt(cos(tau * a), sin(tau * a), 0) * (
            0.013 + 0.007 * sin(pi * u)
        )

    patch(
        "Fitted stays", panel, 12, 26, rear, lambda u, v: (301 + 13 * u, 219 - 67 * v)
    )
    tube(lambda t: panel(0.015, t), 0.0027, reed[1], 24)
for s in (-1, 1):
    for i in (-1, 1):

        def strap(u, v):
            a = (0.25 if s == 1 else 0.75) + i * (0.129 - 0.042 * v + 0.052 * (u - 0.5))
            return bodice(a, 0.963 - 0.813 * v) + pt(
                0, (0.002 + 0.036 * v) * s, 0.002 * (1 - v)
            )

        patch(
            "Reinforced strap",
            strap,
            14,
            34,
            rear,
            lambda u, v: (288 + 7 * u, 124 + 67 * v),
        )
        for u in (0.038, 0.964):
            tube(lambda t: strap(u, t), 0.0046, claret, 31)
        for j in range(8):
            bead(strap(0.191, 0.119 + 0.103 * j), 0.0032, iron)
        ring(strap(0.5, 0.45) + toward * s * 0.008, X * 0.033, Z * 0.022, 0.0046, brass)
        tube(
            lambda t: strap(0.5, 0.45) + pt(0.021 * t, 0.011 * s, 0.024 * t),
            0.0029,
            brass,
        )
for j in range(8):
    for s in (-1, 1):

        def ridge(t):
            v = 0.176 + 0.084 * (t + j)
            a = 0.75 + 0.021 * s * (t * 2 - 1)
            return bodice(a, v) - toward * (0.021 + 0.005 * sin(t * pi) + s * 0.003)

        tube(ridge, 0.0029, hemp, 11)
        ring(ridge(0), 0.006 * X, 0.007 * Z, 0.0022, brass, 11)
for j in range(3):

    def collar(u, v):
        a = u * tau
        r = 0.081 + 0.013 * j + 0.038 * v + 0.007 * sin(13 * a + j)
        return pt(
            r * sin(a),
            0.016 + r * cos(a),
            1.56 - 0.011 * j - 0.039 * v + 0.008 * cos(9 * a + v) - 0.048 * cos(a),
        )

    patch(
        "Gathered collar",
        collar,
        71,
        16,
        rear,
        lambda u, v: (401 + 13 * sin(u * tau), 171 + 19 * v),
    )
    tube(lambda u: collar(u, 0.986), 0.003, hemp, 64)
oval(pt(0, 0.012, 1.523), 0.104 * X, 0.093 * Y, 0.036 * Z, reed[2], 21)
for j in range(2):

    def lace(u, v):
        a = u * tau
        r = 0.062 + 0.021 * j + 0.043 * v + 0.005 * sin(9 * a + 0.06 * v)
        return pt(
            r * cos(a),
            0.019 + r * sin(a),
            1.559 - 0.015 * j - 0.043 * v - 0.013 * sin(a) + 0.008 * cos(26 * a),
        )

    patch(
        "Collar ruffle",
        lace,
        81,
        12,
        front,
        lambda u, v: (266 + 8 * cos(tau * u), 178 + 13 * v),
    )
    tube(lambda t: lace(t, 0.947), 0.0028, hemp, 81)
for i in (-1, 1):

    def necklace(t):
        return wave(
            [
                pt(0.063 * i, -0.035, 1.55),
                pt(0.089 * i, 0.064, 1.544),
                pt(0.077 * i, 0.14, 1.498),
                pt(0.051 * i, 0.205, 1.441),
                pt(0, 0.239, 1.394),
            ],
            t,
        )

    tube(necklace, 0.0024, brass, 39)
    for j in range(15):
        bead(necklace((j + 0.5) / 15), 0.0037, gilt)
brush.bone = "Locket"
ring(pt(0, 0.239, 1.385), 0.009 * X, 0.011 * Z, 0.0031, brass)
oval(pt(0, 0.238, 1.355), 0.021 * X, 0.009 * Y, 0.032 * Z, brass)
ring(pt(0, 0.244, 1.355), 0.017 * X, 0.026 * Z, 0.0027, gilt)
oval(pt(0, 0.246, 1.355), 0.015 * X, 0.008 * Y, 0.024 * Z, algae[3])
brush.bone = "Root"
oval(hip, 0.218 * X, 0.191 * Y, 0.14 * Z, reed[2], 26)
# The inner tiers reach nearly to the shins. Lift them from the hip
# through the knee bend, keeping the waistband on the pelvis.
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(3):

        def layer(u, v):
            a = tau * (j + 1.274 * (u - 0.5) - 0.186 * k + 0.126 * v) / 8
            r = (
                0.192
                + 0.026 * k
                + 0.277 * v
                + 0.018 * sin(17 * a + 2 * v)
                + 0.012 * cos(27 * a - 5 * v)
            )
            length = (
                0.907
                - 0.081 * k
                + 0.013 * cos(15 * a)
                + 0.035 * sin(5 * a + k)
                + 0.012 * cos(43 * a)
            )
            return pt(r * sin(a), -0.856 * r * cos(a), 1.113 - v * length)

        x, y, l = [(287, 507, 63), (302, 392, 108), (344, 337, 146)][k]
        patch("Plum wool", layer, 33, 26, rear, lambda u, v: (x + 28 * u, y + l * v))
        tube(lambda t: layer(t, 0.957), 0.0027, plum if k else oak, 31)
        tufts(
            lambda u: layer(u, 1),
            13,
            0.0016,
            [plum, reed[2], claret] if k else reed[:4],
        )
        if k == 2:
            tube(lambda t: layer(0.206, t), 0.0031, claret, 31)
            repair(lambda t: layer(0.476 + 0.157 * t, 0.62 + 0.124 * t), 9, X, reed[3])
            for m in range(6):
                bead(layer(0.237, 0.111 + 0.093 * m), 0.0031, brass)
brush.bone = "Apron"


def wrap(u, v):
    a = 1.631 * (u - 0.5) + 0.363 * v
    r = 0.273 + 0.186 * v + 0.017 * cos(u * 23 - 4 * v) + 0.014 * sin(u * 33 + v * 7)
    return pt(
        r * sin(a),
        r * cos(a),
        1.116 - v * (0.418 + 0.059 * sin(7 * u) + 0.127 * u + 0.017 * cos(34 * u)),
    )


patch("Sackcloth", wrap, 53, 31, rear, lambda u, v: (284 + 46 * u, 293 + 76 * v))
tufts(lambda u: wrap(u, 1), 46, 0.0019, [hemp, oak, reed[1]])
tube(lambda t: wrap(t, 0.949), 0.0029, hemp, 51)
repair(lambda t: wrap(0.251 + 0.211 * t, 0.641 + 0.116 * t), 11, X, reed[3])
brush.bone = "Root"
for j in range(2):

    def belt(u, v):
        a = u * tau
        return pt(
            0.253 * sin(a),
            0.228 * cos(a),
            1.064 + 0.046 * v + 0.033 * j + 0.031 * sin(a + j),
        )

    patch(
        "Hip bands",
        belt,
        60,
        8,
        rear,
        lambda u, v: (329 + 23 * sin(tau * u), 221 + 8 * v),
    )
    for v in (0.031, 0.931):
        tube(lambda t: belt(t, v), 0.0037, reed[1], 59)
    ring(belt(0.551 + 0.097 * j, 0.5), 0.032 * X, 0.027 * Z, 0.0046, brass)
brush.bone = "Bag"
p = pt(-0.196, -0.182, 0.993)
oval(p, 0.099 * X, 0.071 * Y, 0.108 * Z, oak, 23)
for j in range(5):
    ring(p + Z * (0.054 + 0.009 * j), 0.084 * X, 0.059 * Y, 0.0064, reed[j], 29)
brush.bone = "Net"
netbase = pt(-0.342, 0.219, 0.739)
for j in range(45):
    a = tau * j / 13
    p = netbase + pt(0.066 * cos(a), 0.057 * sin(a), 0.198 * j / 45 - 0.084)
    oval(p, X * 0.036, Y * 0.036, Z * 0.026, rng.choice(algae), 10)


def mesh(t, a):
    radius = 0.017 + 0.113 * sin(pi * t) * (0.527 + 0.92 * t)
    return pt(
        -0.196 - 0.164 * t - 0.037 * sin(pi * t) + radius * sin(a),
        0.163 + 0.066 * t + 0.021 * sin(pi * t) + radius * cos(a),
        1.106 - 0.513 * t,
    )


for j in range(9):
    for s in (-1, 1):
        tube(lambda t: mesh(t, tau * (j / 9 + 0.641 * s * t)), 0.0034, hemp, 42)
ring(mesh(0, 0), X * 0.039, Z * 0.041, 0.0057, brass)
for i in range(3):
    ring(mesh(1, 0) - toward * 0.011 + Z * i * 0.006, X * 0.023, Y * 0.023, 0.0042, oak)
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
    # when she lowers the sieve.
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
        lambda u, v: (388 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (384 + 11 * sin(tau * u), 613 - 37 * v),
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
        lambda u, v: (408 + 10 * cos(tau * v), 158 + 56 * u),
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
            lambda u, v: (421 + 11 * sin(tau * v), 181 + 18 * u),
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
        lambda u, v: (296 + 44 * u + 5 * cos(v * tau), 214 + 8 * u),
    )
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.217 * u, v),
        11,
        39,
        front,
        lambda u, v: (260 + 9 * cos(tau * v), 184 + 14 * u),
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
    oval(w, X * 0.036, Y * 0.034, Z * 0.036, skin)
    oval(
        h + side * 0.009 * across + 0.023 * normal,
        0.029 * across,
        0.046 * fwd,
        0.028 * normal,
        skin,
        19,
    )
    oval(
        h.lerp(w, 0.5) + 0.015 * normal,
        0.032 * across,
        0.041 * fwd,
        0.032 * normal,
        skin,
    )
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        y = 0.032 - 0.0194 * j
        r = [0.0091, 0.00974, 0.00926, 0.00811][j]

        def knuckle(x, z, skew):
            return h + across * (side * x) + normal * z + fwd * (y + skew)

        points = [
            knuckle(0.017, 0.033, 0),
            knuckle(0.003, 0.037, 0.006),
            knuckle(-0.015, 0.026, 0.009),
            knuckle(-0.024, 0.007, 0.013),
            knuckle(-0.028, -0.015, 0.012),
            knuckle(-0.026, -0.033 + 0.002 * j, 0.007),
        ]

        def finger(t):
            return wave(points, t)

        tube(
            finger,
            lambda t: r * (1.146 - 0.384 * t + 0.064 * cos(10 * pi * t)),
            skin,
            26,
        )
        for t in (0.207, 0.411, 0.621, 0.801, 1):
            bead(finger(t), r * (1.187 - 0.357 * t), skin)
        oval(
            finger(0.894) - across * 0.007 * side,
            0.0061 * normal,
            0.002 * across,
            0.005 * fwd,
            rose,
        )
    brush.bone = "Thumb." + s
    control = [
        knuckle(0.026, 0.022, 0.041),
        knuckle(0.023, 0.019, 0.061),
        knuckle(0.021, 0.009, 0.071),
        knuckle(0.018, -0.008, 0.081),
        knuckle(0.013, -0.022, 0.085),
    ]
    tube(lambda t: wave(control, t), lambda t: 0.018 - 0.008 * t, skin, 22)
    bead(control[-1], 0.011, skin)
    oval(
        control[-1] + across * side * 0.01,
        0.006 * normal,
        0.002 * across,
        0.006 * fwd,
        rose,
    )

brush.bone = "Implement"


def rim(u, v):
    a = tau * u
    r = 0.251 - 0.018 * v + 0.002 * cos(43 * a + 4 * v)
    return sieve + r * (across * cos(a) + fwd * sin(a)) - 0.111 * v * normal


patch(
    "Bentwood", rim, 96, 17, front, lambda u, v: (424 + 22 * cos(u * tau), 258 + 8 * v)
)
for j in range(9):
    tube(
        lambda t: rim(t, j / 8),
        0.0049 if j not in (0, 8) else 0.0083,
        reed[(j + 2) % 5],
        81,
    )
for j in range(23):
    a = (j + 0.193) / 23
    tube(
        lambda t: rim(a + 0.007 * sin(pi * t), t),
        0.0037,
        iron if j % 3 == 1 else hemp,
        13,
    )
    bead(rim(a, 0.137), 0.0055, iron)
# Two perpendicular lengths of wire pass alternately over and under.
for k in range(-18, 19):
    x = k * 0.0125
    w = sqrt(0.234**2 - x * x)
    for s in (-1, 1):

        def row(t):
            y = w * (2 * t - 1)
            return (
                sieve
                + (x * across + y * fwd if s == 1 else y * across + x * fwd)
                - (0.108 + s * 0.0015 * cos(pi * (y / 0.0125 + k))) * normal
            )

        tube(row, 0.00134, iron if s == 1 else reed[3], 42)
# Six separately mobile heaps. Rounded edges, varying opacity in the
# mineral colour, and a thin edge reflection on the paler pieces.
for j in range(6):
    brush.bone = f"Glass.{j}"
    a = j * tau / 6
    for k in range(9):
        angle = a + 0.457 * sin(2.53 * k)
        r = 0.049 if k == 0 else 0.069 + 0.0111 * k
        p = (
            sieve
            + r * (across * cos(angle) + fwd * sin(angle))
            - normal * (0.089 - 0.014 * cos(2 * k + j))
        )
        width = rng.uniform(0.025, 0.046)
        height = rng.uniform(0.009, 0.018)
        orient = Q(normal, angle) @ Q(across, rng.uniform(-0.42, 0.42))

        def beach(u, v):
            b = tau * u
            q = width * (1 + 0.14 * cos(3 * b + j) + 0.07 * cos(5 * b + k))
            return p + orient @ (
                q * sin(v * pi) * (cos(b) * across + 0.776 * sin(b) * fwd)
                + height * cos(v * pi) * normal
            )

        # Seat each uneven shard on top of the wires.
        low = min(
            (beach(i / 13, l / 9) - sieve).dot(normal)
            for i in range(13)
            for l in range(10)
        )
        p += normal * (-0.105 - low + 0.006 * (k % 3))
        hue = rng.choice(algae)
        brush.grid("Tumbled glass", beach, 13, 9, hue)
        tube(lambda t: beach(0.217 + 0.3 * t, 0.293), 0.00136, algae[-1], 7)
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
    # Shake grit through the mesh twice. Follow a green shard as it rolls.
    sift = beat("Idle", 0.018, 0.167, 0.423, 0.579)
    shake = sift * sin(4 * p)
    grade = beat("Idle", 0.344, 0.579, 0.676, 0.883)
    search = beat("Idle", 0.611, 0.806, 0.837, 0.993)
    # Stand the sieve on its near edge, take one step and level it
    # with a single shove. The basket rebounds before the elbows fold.
    set_rim = beat("Attack", 0, 0.147, 0.223, 0.407)
    rock = beat("Attack", 0.112, 0.249, 0.31, 0.463)
    plant = beat("Attack", 0.199, 0.492, 0.672, 0.921)
    step = beat("Attack", 0.199, 0.315, 0.367, 0.492) + beat(
        "Attack", 0.672, 0.763, 0.811, 0.921
    )
    push = beat("Attack", 0.276, 0.488, 0.548, 0.714)
    drive = beat("Attack", 0.393, 31 / 60, 31 / 60, 0.666)
    bounce = beat("Attack", 0.517, 0.633, 0.659, 0.774)
    settle = beat("Attack", 0.648, 0.772, 0.83, 0.973)
    recoil = beat("Hit", 0.002, 0.144, 0.223, 0.549)
    brace = beat("Hit", 0.124, 0.352, 0.493, 0.83)
    mend = beat("Hit", 0.416, 0.661, 0.737, 0.983)
    # Show the glass from two sides and let it settle in the morning light.
    present = beat("Victory", 0.018, 0.262, 0.63, 0.879)
    left = beat("Victory", 0.126, 0.32, 0.381, 0.552)
    right = beat("Victory", 0.427, 0.571, 0.641, 0.837)
    shine = beat("Victory", 0.589, 0.894)
    # Let the rim down over one knee without spilling the catch.
    rest_rim = beat("Yield", 0.041, 0.346)
    stumble = beat("Yield", 0.107, 0.283, 0.416, 0.714)
    sink = beat("Yield", 0.181, 0.77)
    bow = beat("Yield", 0.591, 0.967)
    shift = pt(
        0.039 * stride
        + 0.04 * sift
        + 0.026 * shake
        - 0.071 * grade
        + 0.042 * search
        - 0.071 * set_rim
        + 0.089 * rock
        - 0.017 * plant
        + 0.061 * push
        - 0.047 * drive
        - 0.038 * bounce
        + 0.037 * settle
        + 0.122 * recoil
        - 0.067 * mend
        + 0.031 * present
        - 0.091 * left
        + 0.061 * right
        - 0.037 * shine
        - 0.068 * rest_rim
        + 0.081 * stumble
        - 0.052 * sink,
        0.014 * heel
        - 0.012 * sift
        + 0.043 * grade
        - 0.031 * search
        - 0.039 * set_rim
        - 0.041 * rock
        + 0.175 * plant
        + 0.088 * push
        + 0.109 * drive
        - 0.051 * bounce
        + 0.033 * settle
        - 0.066 * recoil
        + 0.041 * brace
        + 0.052 * present
        - 0.069 * shine
        + 0.024 * rest_rim
        - 0.077 * sink
        + 0.043 * bow,
        0.007 * breath
        - 0.036 * heel
        - 0.021 * sift
        + 0.012 * shake
        - 0.029 * grade
        + 0.009 * search
        - 0.038 * set_rim
        - 0.041 * rock
        - 0.062 * plant
        - 0.034 * push
        - 0.034 * drive
        - 0.036 * bounce
        - 0.039 * settle
        - 0.023 * recoil
        - 0.053 * brace
        - 0.027 * present
        - 0.013 * left
        - 0.023 * right
        + 0.009 * shine
        - 0.034 * rest_rim
        - 0.047 * stumble
        - 0.111 * sink
        - 0.016 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.131 * stride
        - 0.079 * sift
        + 0.081 * shake
        - 0.236 * grade
        + 0.221 * search
        - 0.348 * set_rim
        + 0.337 * rock
        + 0.146 * push
        - 0.173 * drive
        - 0.224 * bounce
        + 0.129 * settle
        + 0.451 * recoil
        - 0.186 * brace
        - 0.117 * mend
        - 0.123 * present
        - 0.339 * left
        + 0.497 * right
        + 0.214 * shine
        - 0.31 * rest_rim
        + 0.233 * stumble
        - 0.154 * bow
    )
    pitch = (
        0.018 * breath
        + 0.083 * heel
        + 0.092 * sift
        + 0.147 * grade
        - 0.122 * search
        + 0.148 * set_rim
        - 0.177 * rock
        + 0.161 * push
        + 0.209 * drive
        + 0.096 * bounce
        + 0.126 * settle
        - 0.261 * recoil
        + 0.221 * brace
        + 0.13 * present
        - 0.159 * shine
        + 0.166 * rest_rim
        + 0.137 * stumble
        + 0.211 * sink
        + 0.369 * bow
    )
    lean = (
        0.059 * stride
        + 0.081 * sift
        + 0.051 * shake
        - 0.14 * grade
        + 0.092 * search
        - 0.083 * set_rim
        + 0.186 * rock
        + 0.134 * push
        - 0.174 * drive
        - 0.161 * bounce
        + 0.114 * settle
        + 0.231 * recoil
        - 0.109 * mend
        + 0.144 * present
        - 0.227 * left
        + 0.112 * right
        - 0.131 * shine
        - 0.159 * rest_rim
        + 0.106 * stumble
        + 0.087 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.68 * yaw
            - 0.367 * walk
            - 0.224 * sift
            + 0.141 * shake
            - 0.691 * grade
            + 0.361 * search
            - 0.328 * set_rim
            - 0.411 * rock
            - 0.392 * push
            - 0.174 * bounce
            - 0.278 * settle
            + 0.238 * recoil
            - 0.423 * brace
            - 0.129 * present
            - 0.163 * left
            + 0.226 * right
            - 0.131 * shine
            - 0.671 * rest_rim
            + 0.167 * stumble
            + 0.218 * bow,
        )
        @ Q(
            X,
            -0.743 * pitch
            + 0.013 * breath
            - 0.193 * walk
            + 0.118 * sift
            + 0.164 * grade
            - 0.429 * search
            + 0.051 * set_rim
            - 0.369 * rock
            - 0.29 * push
            + 0.218 * bounce
            - 0.387 * recoil
            + 0.181 * brace
            - 0.249 * present
            - 0.233 * shine
            + 0.207 * rest_rim
            - 0.263 * stumble
            + 0.246 * bow,
        )
        @ Q(
            Y,
            -0.621 * lean
            + 0.124 * grade
            - 0.183 * search
            - 0.161 * rock
            + 0.133 * bounce
            + 0.119 * recoil
            + 0.159 * left
            - 0.191 * right
            + 0.111 * rest_rim
            - 0.097 * bow,
        ),
    )
    drift = (
        0.031 * breath
        + 0.146 * stride
        + 0.184 * shake
        - 0.101 * grade
        + 0.157 * search
        - 0.132 * set_rim
        + 0.174 * rock
        - 0.192 * push
        + 0.214 * drive
        - 0.241 * bounce
        + 0.187 * settle
        + 0.241 * recoil
        - 0.171 * brace
        + 0.214 * mend
        + 0.114 * present
        - 0.199 * left
        + 0.138 * right
        - 0.121 * shine
        + 0.114 * stumble
        - 0.139 * bow
    )
    gather = (
        0.043 * heel
        + 0.073 * plant
        + 0.066 * drive
        + 0.053 * brace
        + 0.093 * sink
        + 0.041 * bow
    )
    for j in range(8):
        a = tau * j / 8
        q = Q(
            X,
            0.127 * stride * sin(a)
            + 0.199 * drift
            - 0.093 * plant
            - 0.079 * push
            - 0.117 * drive
            - 0.11 * bow
            + cos(a) * gather,
        ) @ Q(
            Y,
            -0.038 * stride
            - sin(a)
            * (0.078 * heel + 0.097 * rock + 0.081 * plant + 0.073 * brace + gather),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ p).z for p in hem[n])
        )
        key(n, q, Z * max(0, 0.014 - height))
    key(
        "Apron",
        Q(
            X,
            0.224 * drift
            - 0.191 * heel
            - 0.247 * plant
            - 0.137 * push
            - 0.144 * drive
            - 0.101 * brace
            - 0.319 * sink,
        )
        @ Q(
            Y,
            0.106 * stride
            - 0.129 * grade
            + 0.151 * push
            - 0.09 * settle
            - 0.126 * stumble,
        ),
    )
    key(
        "Net",
        Q(
            X,
            0.588 * drift
            - 0.142 * heel
            - 0.166 * plant
            - 0.176 * drive
            - 0.171 * brace
            - 0.281 * sink,
        )
        @ Q(Y, 0.067 * stride + 0.144 * drive + 0.128 * recoil + 0.149 * sink),
    )
    key(
        "Bag",
        Q(
            X,
            0.327 * drift
            + 0.166 * heel
            + 0.173 * plant
            + 0.211 * drive
            + 0.138 * brace
            + 0.317 * sink,
        )
        @ Q(Y, 0.114 * stride + 0.096 * drive + 0.149 * sink),
    )
    key(
        "Locket",
        Q(X, -pitch * 0.778 - 0.174 * drift) @ Q(Y, -0.457 * lean + 0.183 * drift),
    )
    key(
        "Ponytail",
        Q(X, -0.227 * pitch + 0.113 * drift + 0.17 * plant + 0.199 * bow)
        @ Q(Z, -0.413 * yaw + 0.131 * left - 0.124 * right),
    )
    key(
        "Curls",
        Q(
            X,
            0.388 * drift
            + 0.186 * walk * cos(p)
            - 0.126 * push
            + 0.249 * bounce
            - 0.168 * brace
            + 0.176 * bow,
        )
        @ Q(Y, 0.369 * yaw - 0.112 * stride + 0.137 * stumble),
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
    # The two grips share a single frame. Project the rim back into
    # both arm workspaces before solving the elbows, so neither slips.
    orient = (
        Q(
            Z,
            0.093 * stride
            + 0.068 * shake
            - 0.193 * grade
            + 0.201 * search
            - 0.326 * set_rim
            + 0.219 * rock
            + 0.081 * push
            - 0.138 * drive
            - 0.221 * bounce
            + 0.133 * settle
            + 0.292 * recoil
            - 0.178 * brace
            - 0.378 * left
            + 0.479 * right
            + 0.196 * shine
            - 0.291 * rest_rim
            + 0.193 * stumble
            - 0.129 * bow,
        )
        @ Q(
            X,
            -0.098 * stride
            - 0.214 * sift
            + 0.061 * shake
            - 0.117 * grade
            + 0.184 * search
            - 0.41 * set_rim
            - 0.513 * rock
            - 0.253 * push
            + 0.047 * drive
            + 0.236 * bounce
            - 0.119 * settle
            - 0.279 * recoil
            + 0.126 * brace
            - 0.139 * present
            + 0.064 * right
            - 0.289 * shine
            - 0.296 * rest_rim
            + 0.169 * stumble
            - 0.118 * bow,
        )
        @ Q(
            Y,
            0.062 * stride
            + 0.203 * sift
            + 0.093 * shake
            - 0.186 * grade
            + 0.137 * search
            - 0.257 * set_rim
            + 0.421 * rock
            + 0.19 * push
            + 0.057 * drive
            + 0.361 * bounce
            - 0.097 * settle
            + 0.247 * recoil
            - 0.188 * brace
            + 0.257 * present
            - 0.239 * left
            + 0.156 * right
            + 0.11 * shine
            + 0.234 * rest_rim
            - 0.221 * stumble
            + 0.123 * bow,
        )
    )
    goal = sieve + pt(
        -0.062 * stride
        + 0.071 * shake
        - 0.131 * grade
        + 0.091 * search
        - 0.132 * set_rim
        + 0.166 * rock
        + 0.074 * push
        - 0.07 * drive
        - 0.118 * bounce
        + 0.091 * settle
        + 0.193 * recoil
        - 0.084 * brace
        + 0.093 * mend
        - 0.177 * left
        + 0.164 * right
        + 0.066 * shine
        - 0.103 * rest_rim
        + 0.126 * stumble
        - 0.074 * bow,
        0.039 * heel
        + 0.029 * sift
        + 0.039 * grade
        - 0.041 * search
        + 0.013 * set_rim
        + 0.067 * rock
        + 0.29 * push
        + 0.314 * drive
        + 0.079 * bounce
        + 0.041 * settle
        - 0.051 * recoil
        + 0.119 * brace
        + 0.089 * present
        + 0.046 * right
        + 0.074 * shine
        + 0.047 * rest_rim
        + 0.076 * sink
        + 0.134 * bow,
        0.019 * breath
        + 0.028 * heel
        + 0.059 * sift
        - 0.023 * shake
        + 0.061 * grade
        - 0.063 * search
        - 0.127 * set_rim
        + 0.194 * rock
        + 0.081 * push
        + 0.081 * drive
        + 0.109 * bounce
        - 0.113 * settle
        + 0.135 * recoil
        + 0.071 * brace
        - 0.046 * mend
        + 0.178 * present
        + 0.061 * right
        + 0.21 * shine
        - 0.061 * rest_rim
        + 0.06 * stumble
        - 0.117 * sink
        - 0.096 * bow,
    )
    for _ in range(9):
        for s, (a, e, w, h) in arms.items():
            delta = goal + orient @ (w - sieve) - (hip + spine @ (a - hip))
            excess = delta.length - (e - a).length - (w - e).length + 0.001
            if excess > 0:
                goal -= delta.normalized() * excess
    for s, (a, e, w, h) in arms.items():
        target = hip + spine.inverted() @ (goal + orient @ (w - sieve) - hip)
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
        curl = (
            0.031 * breath
            + 0.023 * stride
            + 0.057 * shake
            + 0.078 * rock
            + 0.087 * drive
            + 0.081 * recoil
            - 0.052 * mend
            + 0.041 * left
            + 0.069 * rest_rim
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(Y, int(s) * curl * (0.329 + 0.047 * j)))
        key("Thumb." + s, Q(X, -0.61 * curl))
    key("Implement")
    # Low travel over the wire. Fragments rise briefly at a reversal,
    # then run to the lower edge as each group runs out of room.
    acceleration = (
        0.293 * heel
        + 0.737 * abs(shake)
        + 0.627 * rock
        + 0.837 * bounce
        + 0.433 * recoil
        + 0.629 * mend
        + 0.467 * right
        + 0.39 * stumble
    )
    for j in range(6):
        a = tau * j / 6
        slide = across * (
            0.027 * drift
            + 0.016 * shake
            - 0.017 * set_rim
            + 0.014 * bounce
            + 0.013 * left
            - 0.015 * right
        ) + fwd * (
            0.011 * stride
            + 0.012 * sift
            - 0.016 * rock
            + 0.017 * drive
            - 0.013 * bounce
            + 0.014 * mend
            - 0.013 * shine
        )
        lift = (
            0.023
            * acceleration
            * (0.613 + 0.387 * cos(31 * t + a))
            * (1 - t if name == "Yield" else 1)
        )
        key(
            f"Glass.{j}",
            Q(normal, 0.119 * drift + 0.062 * shake - 0.067 * bounce + 0.038 * mend),
            slide * (0.501 + 0.107 * sin(a)) + lift * normal,
        )


bake(rig, (108, 40, 60, 19, 76, 64), pose)
