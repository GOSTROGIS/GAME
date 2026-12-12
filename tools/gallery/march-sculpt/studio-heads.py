"""Blender 4.3: run on restored joss_ell.blend or mavis_latch.blend with -- output.glb."""

import sys, random, bpy, bmesh
from math import sin, cos, pi
from mathutils import Matrix, Vector
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

o = max(
    (x for x in bpy.context.scene.objects if x.type == "MESH"),
    key=lambda x: len(x.data.vertices),
)
m = o.data
rig = o.find_armature()
mavis = o.name == "Painted hinged shutter"
if mavis:
    assert len(m.vertices) == 34446
    pivot = Vector((0.069, -0.012, 1.372))
    yaw, pitch = 0.06, 0.31
    hairline = (11616, 30372)
    neck = 34333
    color = (0.049, 0.023, 0.013)
else:
    assert o.name == "Measured portrait facial musculature" and len(m.vertices) == 25807
    pivot = Vector((-0.052, 0.148, 1.616))
    yaw, pitch = 0.59, 0.135
    hairline = (1964, 24950)
    neck = 25694
    color = (0.029, 0.015, 0.009)
up = Vector((0, 0, 1))
right = Vector((cos(yaw), sin(yaw), 0))
forward = Vector((sin(yaw), -cos(yaw), 0))
turn = Matrix.Rotation(pitch, 3, right)
# The far cheek sees almost no width in Joss's three-quarter concept.
# Reflect that patch across the face plane into the better exposed cheek,
# limiting reflection to the far side below the brow.
if not mavis:

    source = m.uv_layers.active.data

    center = (m.vertices[33].co + m.vertices[263].co) / 2
    axis = (m.vertices[263].co - m.vertices[33].co).normalized()
    for poly in m.polygons:
        if max(poly.vertices) >= 468:
            continue
        pt = poly.center
        if (pt - center).dot(axis) < 0.002 or pt.z > 1.649:
            continue
        for li in poly.loop_indices:
            co = m.vertices[m.loops[li].vertex_index].co
            mirror = co - 2 * axis * (co - center).dot(axis)
            source[li].uv = (
                0.5215 + 0.52 * mirror.x,
                0.9136 + 0.52 * (mirror.z - 1.615),
            )

for v in m.vertices:
    p = v.co - pivot
    if v.index >= neck:
        t = min(1, max(0, 1 + p.z / 0.17))
        v.co += forward * (0.026 * t) + up * (0.016 * t)
        v.co.y = pivot.y + 1.35 * (v.co.y - pivot.y)
    elif any(
        g.group == o.vertex_groups["Head"].index and g.weight > 0.5 for g in v.groups
    ):
        p -= forward * max(0, p.dot(forward) - 0.046) * max(0, min(0.29, -p.z * 5))
        v.co = pivot + turn @ p
m.update()
brush = portrait(rig)
brush.eyes(m, 622 if mavis else 0, 0.48 if mavis else 0.56, 0.004 if mavis else 0.00355)
bm = bmesh.new()
bm.from_mesh(m)
bmesh.ops.delete(
    bm,
    geom=[v for v in bm.verts if hairline[0] <= v.index < hairline[1]],
    context="VERTS",
)
bm.to_mesh(m)
bm.free()


def local(x, y, z):
    return pivot + turn @ (right * x + forward * y + up * z)


def scalp(t, v):
    a = 2 * pi * t
    b = v * (1.67 - 0.84 * cos(a) + 0.11 * cos(3 * a))
    return local(
        0.074 * sin(a) * sin(b), 0.079 * cos(a) * sin(b) - 0.005, 0.078 * cos(b) + 0.008
    )


hair = [
    material("Burnished strand " + str(i), tuple(k * x for x in color))
    for i, k in enumerate((0.28, 0.58, 0.98, 1.42, 1.88))
]
brush.grid("Hairline", scalp, 56, 26, hair[0])
rng = random.Random(81 if mavis else 126)
for i in range(88):
    t = i / 88
    phase = rng.random() * 2 * pi

    def wave(u):
        sweep = (0.08 if mavis else -0.15) * (1 - u)
        a = t + sweep + 0.021 * sin(13 * u + phase)
        return scalp(a, 0.05 + u) + turn @ up * (0.005 * sin(10 * u + phase))

    brush.tube(
        "Parted wave",
        wave,
        lambda u: 0.0006 + 0.007 * sin(pi * u) ** 0.5,
        rng.choice(hair[:4]),
        22,
    )
for i in range(52):
    a = 2 * pi * (i + 0.5) / 52
    if cos(a) > 0.58:
        continue
    length = rng.uniform(0.124, 0.177) if mavis else rng.uniform(0.058, 0.089)
    phase = rng.random() * pi * 2

    def strand(u):
        # Longer weathered waves for Mavis, short spring curls for Joss.
        theta = a + (0.063 if mavis else 0.13) * sin(phase + u * 13)
        radius = 0.071 + 0.009 * sin(phase + u * 10) + 0.007 * u
        return local(
            radius * sin(theta),
            radius * cos(theta) - 0.005,
            0.053 - length * u + 0.005 * sin(phase + u * 12),
        )

    brush.tube(
        "Hanging locks",
        strand,
        lambda u: 0.00045 + 0.006 * (1 - u * u),
        rng.choice(hair),
        26,
    )
# The cutout torso ends in a sharp plane. Wrap it with overlapping wool folds,
# weighted to the spine so the jaw can turn independently inside the collar.
brush.bone = "Spine"
wool = (0.079, 0.013, 0.016) if mavis else (0.025, 0.038, 0.064)
cloth = [
    material("Wool fold " + str(i), tuple(k * x for x in wool))
    for i, k in enumerate((0.49, 0.74, 0.96, 1.21))
]
if not mavis:
    for v in bpy.data.objects["geometry_0"].data.vertices:
        if v.co.z > 1.467:
            v.co.z = 1.467 + (v.co.z - 1.467) * 0.26
    # Move the throat forward into the scarf and fill out the nape.
    for v in m.vertices:
        if (
            v.co.z < 1.57
            and v.co.z > 1.33
            and abs(v.co.x + 0.052) < 0.076
            and v.co.y > 0.085
        ):
            v.co.y -= 0.05 * min(1, (1.57 - v.co.z) / 0.09)


def fold(t, v):
    a = t * 2 * pi
    b = v * 2 * pi
    w = (0.167 if mavis else 0.195) - j * 0.014
    h = (1.219 if mavis else 1.451) + j * 0.021
    sag = 0.015 * (1 + cos(a)) if not mavis else 0.014 * cos(a)
    yoff = 0.009 if mavis else 0.031
    xoff = 0.063 if mavis else -0.021
    r = 0.028 * cos(b) + 0.006 * sin(7 * a + j)
    return Vector(
        (
            xoff + (w + r) * sin(a),
            yoff - (w * 0.89 + r) * cos(a),
            h + 0.024 * sin(b) + 0.016 * sin(a + j * 0.94) - sag,
        )
    )


for j in range(4):
    brush.grid("Draped wool", fold, 88, 16, cloth[j])
    brush.tube(
        "Rolled edge",
        lambda t: fold(t, 0.115),
        lambda u: 0.0026,
        cloth[(j + 1) % 4],
        100,
    )

if not mavis:
    # Nest an inner fold at the base of the neck.
    def lining(t, v):
        a, b = t * 2 * pi, v * 2 * pi
        w = 0.085 + 0.026 * cos(b)
        return Vector(
            (
                -0.044 + w * sin(a),
                0.115 - w * cos(a),
                1.504 + 0.024 * sin(b) - 0.026 * cos(a),
            )
        )

    brush.grid("Inner scarf", lining, 60, 16, cloth[1])

    # Round the upper shoulder instead of exposing the open concept cut.
    def mantle(t, v):
        a = t * 2 * pi
        w = 0.18 + 0.118 * sin(v * pi * 0.5)
        return Vector(
            (
                0.014 + w * sin(a),
                0.036 - (0.132 + 0.05 * v) * cos(a),
                1.446 - 0.11 * v * v + 0.009 * cos(10 * a),
            )
        )

    shoulder = brush.grid(
        "Shoulder lining",
        mantle,
        80,
        18,
        material("Umber lining", (0.065, 0.037, 0.024)),
    )

    shoulder.data.materials[0] = bpy.data.materials[
        "Reverse portrait, independent registration"
    ]
    layer = shoulder.data.uv_layers.new()
    for loop in shoulder.data.loops:
        j, i = divmod(loop.vertex_index, 81)
        layer.data[loop.index].uv = (
            0.374 + 0.068 * sin(i / 80 * pi * 4),
            0.772 - 0.107 * j / 18,
        )


# Register the reverse painting onto a continuous garment instead of the
# open strips in the source mesh. Each side uses its own UV island.
def drape(name, fn, uv, material_name, n=64, k=24):
    obj = brush.grid(name, fn, n, k, bpy.data.materials[material_name])
    mesh = obj.data
    layer = mesh.uv_layers.new()
    for loop in mesh.loops:
        j, i = divmod(loop.vertex_index, n + 1)
        layer.data[loop.index].uv = uv(i / n, j / k)
    return obj


if not mavis:

    def coat(t, v):
        a = 2 * pi * t
        flare = max(0, (v - 0.36) / 0.64)
        w = 0.244 - 0.055 * sin(pi * v) + 0.072 * flare
        r = 0.197 - 0.026 * sin(pi * v) + 0.07 * flare
        pleat = (0.008 + 0.013 * flare) * sin(15 * a + v * 3)
        return Vector(
            (
                0.015 - 0.045 * v + (w + pleat) * sin(a),
                0.037 + (r + pleat) * cos(a),
                1.411 - 0.967 * v + 0.025 * v * sin(7 * a + v),
            )
        )

    for s in [-1, 1]:
        # Preserve the painted front satchel and expose the reverse straps.
        def panel(t, v):
            return coat(s * t * 0.37, v)

        def uv(t, v):
            return (
                0.534 - s * 0.158 * sin(t * 1.56) * (0.81 + 0.19 * v),
                0.838 - 0.602 * v,
            )

        drape("Coat side", panel, uv, "Reverse portrait, independent registration")
        brush.tube(
            "Felled hem",
            lambda t: panel(t, 1),
            lambda t: 0.006,
            material("Worn seam", (0.064, 0.034, 0.016)),
            62,
        )

    # Interrupted edges and the hanging end of the indigo scarf.
    def tail(t, v):
        return Vector(
            (
                0.154 + 0.126 * v + 0.097 * t,
                0.183 - 0.073 * v + 0.018 * cos(13 * t),
                1.461 - v * (0.37 + 0.042 * sin(18 * t)),
            )
        )

    drape(
        "Frayed scarf",
        tail,
        lambda t, v: (0.585 + 0.062 * t + 0.057 * v, 0.815 - 0.165 * v),
        "Reverse portrait, independent registration",
        36,
        20,
    )

if mavis:
    # Retire the original fused lower silhouette before fitting boots.
    bpy.data.objects.remove(bpy.data.objects["geometry_0"], do_unlink=True)
    # Clear the ankles beneath three layers of torn fabric.
    for vtx in m.vertices:
        if vtx.co.z < 0.38:
            vtx.co.z += 0.112 * (1 - vtx.co.z / 0.38)
else:
    # Replace only the unpainted trailing foot. Keep the foreground boot.
    body = bpy.data.objects["geometry_0"].data
    bm = bmesh.new()
    bm.from_mesh(body)
    bmesh.ops.delete(
        bm, geom=[v for v in bm.verts if v.co.x > 0 and v.co.z < 0.252], context="VERTS"
    )
    bm.to_mesh(body)
    bm.free()


leather = material("Oiled boot leather", (0.054, 0.028, 0.017))
sole = material("Welt", (0.021, 0.012, 0.008))


def fit_boot(sign):
    brush.bone = "Foot." + str(sign)
    ankle = rig.data.bones[brush.bone].head_local.copy()
    if not mavis:
        ankle.x = 0.166
        ankle.y = 0.315

    def boot(t, v):
        a = t * 2 * pi
        # A straight heel and a taper through the ankle to a rounded toe.
        sections = [
            (0, 0.065, 0.128, -0.03),
            (0.025, 0.067, 0.13, -0.03),
            (0.057, 0.068, 0.125, -0.029),
            (0.09, 0.063, 0.095, -0.009),
            (0.13, 0.057, 0.073, 0.015),
            (0.19, 0.065, 0.078, 0.02),
            (0.27, 0.068, 0.08, 0.023),
        ]
        idx = min(5, int(v * 6))
        f = v * 6 - idx
        z, w, d, y = [l + (r - l) * f for l, r in zip(sections[idx], sections[idx + 1])]
        if not mavis:
            z += 0.23 * (y - d * cos(a) + 0.16)
            w *= 1.16
            y -= max(0, z - 0.17) * 0.43
        return Vector(
            (
                ankle.x + w * sin(a) + sign * 0.021 * cos(a),
                ankle.y + y - d * cos(a),
                z,
            )
        )

    brush.grid("Laced boot", boot, 36, 18, leather)
    for h in (0.04, 0.61, 0.71, 0.81):
        brush.tube("Welt and binding", lambda t: boot(t, h), lambda t: 0.006, sole, 40)
    for h in (0.5, 0.57, 0.64, 0.71, 0.78):
        brush.tube(
            "Cross lace",
            lambda t: boot(0.13 * (t - 0.5), h + 0.04 * t),
            lambda t: 0.003,
            cloth[1],
            10,
        )


if mavis:
    fit_boot(-1)
fit_boot(1)
finish(o, rig, Path(sys.argv[-1]).resolve() if "--" in sys.argv else None)
