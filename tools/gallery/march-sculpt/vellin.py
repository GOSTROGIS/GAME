"""Vellin, surveyor of omitted roads. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import bpy, json, hashlib, random, sys
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import Q, V, X, Y, Z, bake
from measured import paint, uv
from portrait import portrait, finish

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "8420c48bc1eb81cbafd242b78eb23bba79bd05f1140772f2957290b354d55edd"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
# Verify the fused scan and preserve the scale of the painted silhouette.
legacy = next(o for o in bpy.context.scene.objects if o.type == "MESH")
assert legacy.find_armature() and len(legacy.data.vertices) > 29000
height = legacy.dimensions.z
assert 0.98 < height < 1.09, height
bpy.ops.wm.read_factory_settings(use_empty=True)
here = Path(__file__).resolve()
rng = random.Random(9712)
rand = rng.uniform
front = paint(
    "Unwritten roads",
    here.parents[3]
    / "assets/characters/npcs/unwritten-roads/vellin-the-unwritten-v1.png",
)
shader = front.node_tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.921
shader.inputs["Specular IOR Level"].default_value = 0.136
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Vellin the Unwritten"
bones = rig.data.edit_bones
bones.remove(bones[0])


def hinge(name, p, parent="Spine"):
    global joint
    joint = name
    b = bones.new(name)
    b.head = p
    b.tail = p + 0.046 * Z
    if parent:
        b.parent = bones[parent]


def bind(name):
    global joint
    joint = name


def image(x, y):
    return x / 1024, 1 - y / 1536


def patch(x, y, w, h):
    return lambda u, v: image(x + w * u, y + h * v)


def coord(u, v, y):
    return V(((u - 514) * 0.001358, y, (1488 - v) * 0.001358))


def pigment(n, c, r=0.68):
    mat = bpy.data.materials.new(n)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = r
    return mat


def blend(x, a, b):
    f = min(1, max(0, (x - a) / (b - a)))
    return f * f * (3 - 2 * f)


def spline(rows, t):
    u = t * (len(rows) - 1)
    i = min(len(rows) - 2, max(0, int(u)))
    a, b, c, d = [rows[min(len(rows) - 1, max(0, k))] for k in range(i - 1, i + 3)]
    u -= i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


vs = []
faces = []
slots = []
groups = {}
texels = []
mats = []


def surface(fn, cols, rows, mat, reverse=False, uv=None):
    k = len(vs)
    if mat not in mats:
        mats.append(mat)
    slot = mats.index(mat)
    for j in range(rows + 1):
        for i in range(cols + 1):
            u, v = i / cols, j / rows
            p = fn(u, v)
            vs.append(p)
            texels.append(uv(u, v) if uv else (0.5 + p.x * 0.5, 0.5 * p.z))
            if j < rows and i < cols:
                a = len(vs) - 1
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                slots.append(slot)
    groups.setdefault(joint, []).extend(range(k, len(vs)))


def oval(p, x, y, z, c, n=14):
    surface(
        lambda u, v: p
        - z * cos(pi * v)
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u)),
        n,
        n // 2 + 1,
        c,
        x.cross(y).dot(z) < 0,
    )


def bead(p, r, c, n=10):
    oval(p, r * X, r * Y, r * Z, c, n)


def tube(fn, r, c, m=12, n=7):
    frames = []
    for i in range(m + 1):
        u = i / m
        d = (fn(u + 0.00001) - fn(u - 0.00001)).normalized()
        if i == 0:
            x = d.orthogonal().normalized()
        y = d.cross(x).normalized()
        x = y.cross(d)
        frames.append((x, y))

    def section(u, v):
        x, y = frames[round(v * m)]
        return fn(v) + (r(v) if callable(r) else r) * (
            x * cos(tau * u) + y * sin(tau * u)
        )

    surface(section, n, m, c)


def line(ps, r, c, m=12, n=6):
    tube(
        lambda t: spline(ps, t),
        lambda t: r * (0.035 + 0.965 * sin(pi * t) ** 0.52),
        c,
        m,
        n,
    )


def ring(p, x, y, r, c, n=24):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, c, n, 6)


def column(rows, c, n=28, m=24, fold=0, tex=None):
    def point(u, v):
        x, y, z, rx, ry = (spline(vals, v) for vals in zip(*rows))
        a = tau * u
        frill = fold * (
            sin(a * 7 + v * 3) + 0.64 * sin(a * 11 - v) + 0.329 * sin(a * 19 + v * 4)
        )
        return V((x + (rx + frill) * sin(a), y - (ry + frill) * cos(a), z))

    surface(point, n, m, c, rows[0][2] > rows[-1][2], tex)
    return point


ink = pigment("Felt", (0.018, 0.014, 0.012))
umber = pigment("Glove leather", (0.046, 0.023, 0.013), 0.571)
hide = pigment("Burnished calf", (0.094, 0.048, 0.025), 0.482)
hem = pigment("Welt", (0.159, 0.086, 0.044), 0.71)
weave = pigment("Coal twill", (0.031, 0.026, 0.023))
smoke = pigment("Worn piping", (0.061, 0.052, 0.047))
stitch = pigment("Waxed linen", (0.393, 0.269, 0.139))
vellum = pigment("Chart", (0.391, 0.265, 0.148))
gold = pigment("Brass", (0.474, 0.247, 0.069), 0.358)
oxide = pigment("Oxide", (0.153, 0.076, 0.022), 0.452)
light = pigment("Worn edge", (0.746, 0.451, 0.192), 0.323)
for m in [gold, oxide, light]:
    m.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value = 0.754
skin = pigment("Sienna", (0.209, 0.105, 0.061))
knuckle = pigment("Joint", (0.159, 0.071, 0.042))
nail = pigment("Nail", (0.361, 0.208, 0.136))
red = pigment("Red twine", (0.207, 0.034, 0.021))
locks = [
    pigment("Lock " + str(i), tuple(c * k for c in (0.042, 0.024, 0.016)))
    for i, k in enumerate((0.27, 0.46, 0.98, 1.571, 3.26))
]
chalk = pigment("Lime", (0.81, 0.758, 0.613))
chalk.node_tree.nodes.get("Principled BSDF").inputs["Emission Color"].default_value = (
    0.863,
    0.762,
    0.582,
    1,
)
chalk.node_tree.nodes.get("Principled BSDF").inputs[
    "Emission Strength"
].default_value = 0.581
root = V((0, 0, 0.994))
spine = V((0.011, 0, 1.154))
neck = V((0.031, -0.035, 1.583))
head = V((0.056, -0.048, 1.754))
hinge("Body", root, None)
hinge("Spine", spine, "Body")
hinge("Neck", neck)
hinge("Head", head, "Neck")
# The portrait coordinates are 468 measured points of the painting
# in pixels, with camera-relative depth. Keep the turned cheek rather
# than painting a second hairline across the near eye.
measured = """
582.71 206.72 -13.87
585.43 188.01 -21.27
583.01 193.77 -12.27
580.03 175.21 -14.89
585.57 183.61 -22.04
584.69 178.61 -19.64
581.87 166.59 -6.88
548.37 164.00 2.35
580.73 155.43 -2.45
580.75 149.71 -2.24
579.60 129.93 5.96
582.69 208.03 -13.60
582.47 209.16 -12.48
582.09 210.06 -10.83
582.29 210.46 -10.83
582.52 211.91 -11.61
582.69 213.78 -12.88
582.55 215.79 -13.09
582.29 221.95 -10.43
584.66 190.85 -19.51
580.08 191.43 -14.97
527.49 147.66 20.64
560.88 167.24 0.08
556.79 167.76 -0.54
552.43 167.95 -0.23
545.93 165.82 2.17
564.21 166.34 1.53
553.96 154.19 -0.92
559.30 154.81 0.25
549.00 155.13 -0.68
545.67 157.18 0.22
542.23 169.03 3.17
564.92 231.04 -10.05
546.37 162.76 3.40
524.71 167.63 18.20
536.17 166.08 6.72
559.42 186.60 -6.82
577.68 205.82 -14.39
577.72 209.08 -12.91
572.20 207.42 -13.51
568.07 209.01 -11.82
573.19 209.61 -12.39
569.37 210.32 -10.69
560.79 215.66 -8.45
581.98 188.00 -21.49
581.49 183.71 -22.23
539.99 154.47 0.81
567.88 175.29 -4.12
569.91 188.18 -13.66
569.10 186.07 -12.27
544.92 186.89 -4.57
580.77 179.05 -19.28
551.51 149.80 -2.98
544.95 151.22 -1.45
534.93 139.90 15.22
571.52 153.77 -2.91
563.62 157.07 2.05
557.18 211.65 -7.57
523.95 213.86 21.48
572.85 190.71 -11.82
576.21 192.11 -11.68
562.33 211.72 -7.36
563.38 211.54 -7.93
542.32 148.53 0.61
569.29 190.58 -11.76
560.13 150.29 -3.44
559.54 146.63 -3.73
555.67 131.03 5.53
538.89 144.21 6.86
558.03 138.67 0.73
536.67 152.72 4.03
532.26 150.39 11.96
577.72 207.63 -14.15
572.83 208.62 -13.20
568.78 209.60 -11.61
573.74 191.77 -10.80
562.89 211.63 -7.62
565.38 212.03 -9.76
563.98 211.50 -7.95
575.73 188.44 -16.82
569.67 210.74 -9.95
573.49 210.17 -10.82
577.70 209.96 -11.33
576.60 221.92 -11.21
577.35 215.59 -13.80
577.55 213.49 -13.67
577.65 211.78 -12.23
577.80 210.26 -11.40
569.69 210.76 -10.09
569.05 211.53 -10.93
568.41 212.56 -11.93
567.86 213.78 -11.76
563.78 203.19 -10.58
518.96 189.29 30.23
583.77 192.54 -14.68
566.68 211.16 -8.98
566.13 211.64 -9.52
577.24 193.83 -12.30
570.41 193.50 -8.94
576.76 193.03 -12.00
563.10 177.95 -4.17
555.93 181.09 -4.81
568.10 188.39 -10.43
544.17 134.35 9.63
547.42 140.40 3.31
549.89 146.43 -1.86
565.10 218.27 -10.20
570.20 148.24 -3.77
568.98 138.87 0.17
567.30 129.79 4.30
548.54 167.40 0.83
537.25 172.43 4.14
566.48 165.30 2.68
541.23 159.94 2.44
571.21 172.54 -4.61
573.08 185.91 -16.77
531.13 176.24 6.59
541.29 175.49 0.46
547.86 176.88 -2.25
556.65 175.75 -2.38
562.67 173.64 -1.76
567.15 171.64 -1.52
577.81 167.39 -6.31
532.00 186.10 4.04
537.50 159.73 3.75
582.69 190.69 -19.76
568.86 179.54 -6.32
519.60 167.73 31.00
570.78 169.42 -0.96
567.19 188.91 -6.55
543.61 163.10 3.68
572.31 183.45 -14.95
520.30 201.25 26.79
566.29 163.81 3.92
576.53 180.65 -17.89
539.89 223.79 1.81
537.38 230.17 7.57
523.90 188.04 16.80
532.76 217.91 6.37
528.07 158.22 16.27
563.38 236.65 -8.97
582.34 192.42 -14.66
564.91 183.11 -6.01
531.42 167.04 9.65
553.06 165.16 0.67
556.66 165.17 0.34
564.73 212.85 -9.47
532.15 195.88 3.98
572.03 242.91 -7.53
554.81 238.53 -1.53
546.73 235.38 2.42
580.26 139.51 1.66
581.73 242.98 -6.98
559.98 164.79 0.95
562.98 164.33 2.19
565.16 164.13 3.52
533.39 159.10 7.40
562.75 160.01 2.18
559.34 158.24 1.06
555.69 157.87 0.48
551.81 158.73 0.56
549.23 160.14 1.25
522.59 156.60 26.79
550.42 164.71 1.47
582.70 198.00 -11.98
568.52 200.24 -11.31
573.17 189.67 -12.93
577.26 198.24 -12.95
580.87 161.52 -3.12
547.60 229.11 -1.73
554.92 233.13 -5.23
572.73 238.66 -11.70
530.01 223.56 14.56
565.17 162.36 3.19
575.53 173.65 -9.33
582.48 239.04 -10.94
563.27 241.11 -5.52
524.66 198.93 14.83
573.54 210.44 -10.93
573.03 211.50 -11.90
572.59 212.99 -13.14
572.24 214.91 -13.22
570.40 220.58 -11.51
566.08 210.92 -9.31
565.39 210.71 -9.58
564.67 210.41 -9.72
559.86 207.10 -9.22
540.15 197.57 -2.74
574.53 169.65 -5.17
570.28 160.76 2.66
567.03 160.94 3.27
566.68 211.16 -8.83
537.66 209.93 0.92
575.78 161.65 -1.65
567.20 225.80 -10.51
583.72 174.62 -15.16
578.96 171.56 -10.87
582.77 170.86 -10.88
572.61 180.13 -10.79
582.59 233.68 -12.23
582.46 227.58 -11.18
575.13 227.38 -11.68
555.66 218.31 -7.17
563.07 192.66 -6.98
560.80 222.87 -8.91
552.08 192.40 -7.46
558.72 197.42 -8.14
547.42 200.49 -6.26
573.74 233.37 -12.71
569.49 182.86 -8.82
550.67 222.82 -4.91
557.52 227.56 -7.10
551.81 212.86 -6.60
532.60 204.41 4.30
544.65 214.59 -3.74
527.05 209.09 11.83
554.60 203.89 -7.96
572.20 176.47 -7.68
574.62 187.66 -17.60
571.32 189.43 -13.91
577.25 184.49 -19.80
566.87 156.32 1.17
559.68 153.23 -0.68
553.12 152.59 -1.77
547.57 153.64 -1.49
543.47 156.07 -0.07
540.49 164.53 4.66
523.81 177.70 17.45
545.25 170.76 1.31
550.35 171.87 -0.35
556.42 171.46 -0.93
561.76 170.24 -0.41
565.73 168.81 0.68
568.63 167.55 1.26
519.01 178.32 31.87
571.11 191.04 -12.06
576.39 177.19 -13.05
578.58 187.56 -20.07
580.30 190.20 -18.36
578.05 188.57 -18.28
572.00 192.67 -10.66
581.24 190.47 -19.29
581.07 191.99 -14.79
567.93 164.02 3.78
570.99 165.26 1.89
573.43 166.29 -0.84
547.66 161.45 2.14
543.63 159.89 1.85
586.73 175.23 -13.06
604.67 165.17 15.55
586.67 191.51 -13.53
612.33 150.10 40.77
594.48 167.98 8.59
598.16 168.61 9.68
601.65 168.81 11.61
605.63 166.89 16.14
591.16 167.01 8.25
601.79 155.57 9.67
596.98 156.03 8.62
605.65 156.58 11.64
607.71 158.57 13.55
607.87 169.74 18.24
595.94 229.77 -3.74
605.87 163.91 17.22
613.97 168.55 39.06
611.04 166.95 23.70
599.14 186.54 1.65
587.00 205.66 -12.20
586.11 208.94 -10.92
590.41 206.87 -8.94
592.86 208.50 -5.51
588.85 209.38 -8.47
591.21 209.88 -5.40
597.59 215.02 -0.23
588.23 188.06 -20.29
588.89 183.84 -20.83
611.46 155.93 16.74
591.16 175.45 1.43
593.61 187.95 -8.33
593.43 185.87 -6.82
608.96 186.76 9.56
587.84 179.02 -17.47
604.94 151.52 7.97
609.21 152.91 12.30
610.13 142.57 33.28
589.00 154.47 0.67
592.59 157.96 8.87
600.38 210.91 2.38
611.41 211.82 40.26
590.64 190.49 -7.86
588.14 191.86 -9.70
595.35 211.70 1.26
594.45 211.46 -0.41
610.33 150.49 15.31
592.99 190.19 -6.57
598.42 151.71 4.08
599.23 148.28 4.07
599.18 133.07 15.85
610.02 146.41 23.17
598.92 140.43 9.77
612.51 154.19 21.28
612.40 152.33 30.51
586.71 207.56 -11.98
589.65 208.25 -8.93
592.08 209.24 -5.86
589.63 191.39 -7.59
595.01 211.57 0.32
593.76 212.10 -3.08
594.06 211.38 -0.64
590.43 188.60 -13.14
590.45 210.35 -4.95
588.21 209.97 -7.13
585.49 209.91 -9.29
587.03 221.50 -9.22
586.79 215.53 -11.68
586.74 213.51 -11.46
586.36 211.74 -10.08
585.65 210.44 -9.37
590.62 210.75 -5.03
591.50 211.51 -5.88
592.23 212.63 -6.73
592.86 213.77 -6.11
596.90 202.59 -3.25
612.78 189.22 51.22
592.23 211.05 -2.55
592.93 211.62 -3.11
587.56 193.60 -10.37
591.17 192.98 -4.84
587.84 192.86 -10.08
594.87 178.03 3.21
600.93 181.21 5.23
593.55 188.06 -4.83
606.01 136.95 24.37
605.75 142.58 16.41
605.91 148.41 9.78
594.96 217.56 -3.50
590.62 149.14 0.20
590.44 139.81 4.86
590.57 130.84 9.52
604.22 168.26 14.03
610.75 173.00 20.93
589.13 165.95 8.67
609.71 161.17 17.78
588.75 172.70 -0.15
592.60 185.97 -12.44
614.16 176.58 25.83
609.48 175.91 16.23
606.04 177.34 11.08
599.54 176.20 7.75
594.37 174.13 5.90
590.57 172.05 4.25
585.06 167.46 -4.40
614.56 185.92 23.00
611.49 161.01 20.64
586.18 190.71 -18.79
591.53 179.54 -0.98
612.69 168.83 52.53
587.96 169.84 3.46
593.34 188.61 -1.06
607.40 164.31 18.23
592.15 183.41 -10.58
612.56 200.28 46.95
588.61 164.42 10.19
590.26 180.69 -14.69
609.45 221.80 15.99
607.75 227.47 21.89
615.44 187.62 37.64
612.20 215.91 23.02
613.30 159.81 36.16
597.05 235.04 -2.11
585.02 192.39 -14.08
594.47 183.01 0.56
612.65 167.81 28.56
601.36 166.10 12.24
598.43 166.01 10.60
594.35 212.76 -2.28
614.26 195.11 22.18
590.07 241.86 -3.87
600.07 236.39 7.80
603.89 232.88 14.12
595.07 165.57 9.72
591.90 165.06 9.79
589.74 164.73 10.29
612.87 160.48 25.53
592.54 161.20 9.84
596.12 159.67 9.93
599.75 159.25 10.82
602.78 159.97 12.38
604.61 161.43 13.90
613.09 158.48 47.93
603.32 165.81 14.09
593.62 199.73 -5.76
591.02 189.58 -9.20
587.60 198.07 -10.65
605.49 227.04 9.90
601.53 231.14 4.01
590.66 237.81 -7.99
609.86 221.01 31.29
589.95 163.08 10.05
587.85 173.76 -6.32
595.79 239.41 1.37
615.04 197.93 34.70
588.51 210.46 -7.24
589.31 211.61 -8.04
589.99 213.11 -9.11
590.33 214.83 -8.97
591.62 219.96 -6.72
593.01 210.75 -2.63
593.74 210.44 -2.24
594.43 210.16 -1.87
599.28 206.58 -0.01
611.18 196.90 12.64
586.83 169.77 -2.01
587.15 161.31 6.66
588.91 161.60 9.01
592.09 210.83 -2.47
611.49 208.68 16.59
584.53 162.03 0.69
593.82 224.78 -5.15
585.97 171.64 -9.24
590.51 180.05 -6.65
588.46 226.92 -9.10
601.42 217.23 2.37
596.49 192.26 -0.03
597.99 221.62 -1.41
604.88 192.13 3.50
600.27 196.97 0.64
607.60 199.81 6.34
590.07 232.68 -9.25
591.94 182.73 -3.87
604.55 221.29 6.09
600.47 225.95 1.33
604.20 211.78 4.87
613.61 203.19 21.77
608.44 213.20 9.48
614.13 207.44 30.71
602.89 203.32 2.52
589.57 176.49 -3.43
591.54 187.72 -13.64
592.55 189.28 -9.40
591.06 184.55 -16.65
590.87 157.09 6.64
597.62 154.42 7.32
603.24 154.11 8.75
607.29 155.18 11.32
609.46 157.47 14.32
608.88 165.59 20.20
614.93 178.04 38.80
606.58 171.53 15.46
603.40 172.50 11.95
598.85 172.12 9.18
594.19 170.85 7.54
590.64 169.40 6.71
588.17 168.10 6.16
612.46 178.89 53.43
591.90 190.68 -7.69
588.88 177.15 -9.91
590.10 187.62 -17.57
587.48 190.23 -16.88
589.37 188.76 -15.71
590.54 192.23 -6.99
587.08 190.50 -18.12
586.02 192.11 -13.80
587.67 164.56 9.01
586.43 165.78 5.67
585.95 166.78 2.33
605.42 162.74 15.40
608.42 161.17 16.00
"""
measurement = [tuple(map(float, row.split())) for row in measured.splitlines() if row]
portrait_points = [
    head
    + V(((x - 566) * 0.001527, (d - 8) * 0.001402 - 0.081, (165 - y) * 0.00153 + 0.022))
    for x, y, d in measurement
]


def at(i):
    return portrait_points[i]


def complexion(i, v):
    x, y, d = measurement[i]
    # The painted three-quarter profile ends at x=610 on the near beard.
    # Tuck the UV seam under the lit whiskers before wrapping the jaw.
    x -= blend(y, 162, 201) * blend(x, 586, 610) * (9 + 4 * v)
    return image(x, y - 2 * v)


def skinfold(i):
    return complexion(i, 0)


contour = [
    10,
    338,
    297,
    332,
    284,
    251,
    389,
    356,
    454,
    323,
    361,
    288,
    397,
    365,
    379,
    378,
    400,
    377,
    152,
    148,
    176,
    149,
    150,
    136,
    172,
    58,
    132,
    93,
    234,
    127,
    162,
    21,
    54,
    103,
    67,
    109,
    10,
]


def edgeface(u, v):
    i = round(u * 36)
    q = at(contour[i])
    a = tau * u
    target = head + V((0.086 * sin(a), 0.003, 0.117 * cos(a) + 0.006))
    return q.lerp(target, v) + sin(pi * v) * V((0.012 * sin(a), -0.003, 0.018 * cos(a)))


surface(
    edgeface, 36, 12, front, False, lambda u, v: complexion(contour[round(u * 36)], v)
)
oval(head + Y * 0.027 + Z * 0.011, X * 0.091, Y * 0.086, Z * 0.118, knuckle, 32)
for side, temple in [(-1, 234), (1, 454)]:
    ear = at(temple) + V((0.004 * side, 0.002, -0.011))
    oval(ear, X * 0.016, Y * 0.018, Z * 0.031, skin)
    oval(ear + X * side * 0.011 - Y * 0.008, X * 0.007, Y * 0.012, Z * 0.019, knuckle)
    line(
        [
            ear + V((0.013 * side, y, z))
            for y, z in [
                (-0.008, -0.018),
                (0.006, -0.015),
                (0.011, 0.018),
                (0.001, 0.029),
                (-0.015, 0.019),
                (-0.01, 0.003),
            ]
        ],
        0.0046,
        skin,
        16,
    )
    line(
        [
            ear + X * side * 0.013 - Z * 0.014,
            ear + X * side * 0.018,
            ear + X * side * 0.016 - Y * 0.006 + Z * 0.013,
        ],
        0.003,
        knuckle,
    )
    for i in range(36):
        p = ear + V((side * 0.003, 0.023, rand(0.016, 0.059)))
        line(
            [
                p,
                p + V((side * rand(0.009, 0.031), 0.006, -0.041)),
                p + V((side * 0.021, 0.037, -0.066)),
                p + V((side * rand(-0.006, 0.012), 0.069, -rand(0.071, 0.121))),
            ],
            rand(0.00074, 0.0036),
            rng.choice(locks[:4]),
            11,
            5,
        )
    # Five rows of stubble grow out from the painted jawline.
    for j in range(7):
        a = 18 + (j if side == -1 else -j)
        b = a + (1 if side == -1 else -1)
        for i in range(23):
            u = rand(0, 1)
            v = rand(0, 0.461)
            p = edgeface((a / 36), v).lerp(edgeface(b / 36, v), u)
            d = V((rand(-0.002, 0.002) + side * 0.001, -0.0018, -rand(0.002, 0.006)))
            line([p - d * 0.33, p, p + d], 0.00061, rng.choice(locks), 4, 4)
for chin in ((61, 78, 82, 13, 312, 308, 291), (78, 87, 14, 317, 308)):
    line([at(i) - Y * 0.00072 for i in chin], 0.00071, locks[1], 15)
for brow in ((70, 63, 105, 66, 107), (336, 296, 334, 293, 300)):
    for i in range(10):
        line(
            [at(j) - Y * rand(0.0005, 0.0021) + Z * 0.00052 * (i - 5) for j in brow],
            rand(0.00061, 0.00116),
            rng.choice(locks[:3]),
            11,
            5,
        )
for i in (98, 327):
    oval(at(i) - Y * 0.00054, X * 0.0036, Y * 0.001, Z * 0.0023, locks[0], 10)


def cap(u, t):
    a = tau * u + 0.203
    b = t * (1.963 - 0.971 * cos(tau * u) + 0.087 * sin(8 * tau * u))
    return head + V(
        (
            0.102 * cos(pi * 0.5 - a) * sin(b),
            0.021 - 0.129 * cos(a) * sin(b),
            0.137 * cos(b) + 0.018,
        )
    )


surface(cap, 43, 28, locks[1], True)


def wave(path, n, width, color):
    def curl(u, v):
        p = spline(path, v)
        d = (spline(path, v + 0.001) - p).normalized()
        across = d.cross(n).normalized()
        return p + width * (across * cos(tau * u) + n * 0.42 * sin(tau * u)) * (
            0.014 + sin(pi * v) ** 0.62
        ) * (1 - 0.341 * v)

    surface(curl, 6, 12, color, True)


for side in (-1, 1):
    for j in range(75):
        u = j / 75
        begin = rand(0.002, 0.067)
        path = []
        for t in (0, 0.18, 0.427, 0.639, 0.856, 1):
            a = side * (begin + (0.202 + 0.247 * u) * t + 0.021 * sin(8 * t + j))
            v = 0.862 - 0.741 * u + 0.138 * sin(pi * t) + (0.181 + 0.528 * u) * t
            p = cap(a, v)
            n = (p - head).normalized()
            path.append(
                p
                + n * (rand(0.002, 0.022) * sin(pi * t) - 0.005 * cos(pi * 2 * t))
                + X * 0.008 * sin(t * tau + j)
            )
        n = (path[2] - head).normalized()
        wave(path, n, rand(0.004, 0.013), rng.choice(locks[:4]))
        line(
            [p + n * 0.0036 for p in path],
            rand(0.00052, 0.0014),
            rng.choice(locks),
            15,
            4,
        )
    for j in range(26):
        start = cap(side * rand(0.016, 0.102), 0.777)
        q = at(127 if side < 0 else 356)
        line(
            [
                start,
                head + V((side * 0.048, -0.086, rand(0.069, 0.123))),
                q - Y * 0.015 + Z * 0.048,
                q + X * side * rand(0.002, 0.026) - Y * 0.008 + Z * 0.021,
                q + X * side * 0.018 + Y * 0.012 - Z * 0.029,
            ],
            rand(0.00064, 0.0027),
            rng.choice(locks),
            16,
            5,
        )
# Comb from the crown down past the nape in uneven partings.
for j in range(112):
    u = 0.178 + 0.614 * j / 111
    a = 0.074 * rand(0.12, 1.12)
    path = []
    for t in (0, 0.146, 0.333, 0.513, 0.711, 0.869, 1):
        point = cap(u + 0.014 * sin(j + 7 * t), a + t * rand(0.931, 1.043))
        d = (point - head).normalized()
        path.append(
            point
            + d * (rand(0.005, 0.023) * sin(pi * t) - 0.001)
            + X * 0.006 * cos(11 * t + j)
            - Z * 0.021 * t**4
        )
    n = (path[2] - head).normalized()
    wave(path, n, rand(0.007, 0.017), rng.choice(locks[:4]))
    line(
        [p + n * 0.0064 for p in path], rand(0.00054, 0.0013), rng.choice(locks), 16, 4
    )
    if j % 3 == 0:
        line(
            [p + n * 0.0093 + X * 0.003 for p in path],
            0.00051,
            rng.choice(locks),
            21,
            4,
        )
for j in range(9):
    line(
        [
            cap(-0.062, 0.748),
            at(10) + V((-0.031, -0.008, 0.019)),
            at(10) + V((-0.014, -0.018, -0.013)),
            at(10) + V((-0.015 - 0.002 * j, -0.019, -0.025)),
        ],
        0.0014,
        locks[j % 4],
        16,
        5,
    )
bind("Neck")
column(
    [
        (0.05, -0.024, 1.783, 0.044, 0.049),
        (0.046, -0.027, 1.684, 0.071, 0.064),
        (0.028, -0.027, 1.584, 0.074, 0.072),
        (0.018, -0.022, 1.511, 0.122, 0.088),
    ],
    front,
    26,
    18,
    0.0016,
    patch(534, 224, 19, 64),
)
# Tapering blue-black surveyor's frock, broad fall collar and scarf.
bind("Spine")
body = column(
    [
        (0.03, 0, 1.632, 0.072, 0.079),
        (0.018, 0.003, 1.549, 0.218, 0.124),
        (0.013, 0.004, 1.432, 0.245, 0.149),
        (0.0, 0.011, 1.262, 0.211, 0.14),
        (0.0, 0.011, 1.131, 0.193, 0.134),
        (0.0, 0.017, 1.038, 0.212, 0.141),
        (0.0, 0.022, 1.004, 0.137, 0.112),
    ],
    front,
    51,
    28,
    0.0041,
    lambda u, v: image(517 + 73 * sin(tau * u), 298 + 335 * v),
)
for s in (-1, 1):

    def lapel(u, v):
        a = s * (0.691 + 0.289 * u + 0.06 * sin(v * pi) - 0.449 * (1 - v) ** 3)
        return (
            body(a / tau, 0.121 + 0.811 * v)
            - Y * (0.016 + 0.014 * sin(pi * u))
            + X * s * (0.079 * sin(pi * u) * (1 - v))
        )

    surface(
        lapel,
        19,
        28,
        front,
        s > 0,
        lambda u, v: image(493 + s * (71 + 42 * u + 21 * sin(v * pi)), 301 + 324 * v),
    )
    for j in (0.014, 0.963):
        tube(lambda t: lapel(j, t), 0.0044, smoke, 23)
    for j in range(21):
        tube(
            lambda t: lapel(0.072, (j + 0.633 * t) / 21) - Y * 0.003, 0.00131, hem, 4, 4
        )
    q = lapel(0.49, 0.246)
    oval(q, X * 0.012, Y * 0.008, Z * 0.012, oxide)
    ring(q - 0.006 * Y, X * 0.009, Z * 0.009, 0.0018, gold, 16)
for j in range(6):
    p = body(-0.011, 0.346 + j * 0.094) - Y * 0.009
    line(
        [p - 0.049 * X + Z * 0.014, p - Z * 0.008, p + 0.039 * X - Z * 0.002],
        0.0058,
        umber,
    )
    oval(p + X * 0.025, X * 0.008, Y * 0.007, Z * 0.008, oxide)
    bead(p + X * 0.026 - Y * 0.005, 0.0045, gold, 8)
for i in range(4):

    def scarf(u, v):
        a = tau * u
        dr = 0.009 * sin(pi * v) + 0.006 * cos(7 * a + 2 * v)
        return V(
            (
                0.026 + (0.114 + dr - 0.005 * i) * sin(a),
                -0.034 - (0.105 + dr - 0.005 * i) * cos(a),
                1.488
                + 0.031 * i
                + 0.061 * v
                - 0.033 * cos(a)
                + 0.024 * sin(a + 1.077 * i),
            )
        )

    surface(
        scarf,
        39,
        9,
        front,
        False,
        lambda u, v: image(525 + 31 * sin(u * tau), 247 + 46 * v),
    )
    tube(lambda t: scarf(t, 0.996), 0.0033, smoke, 36)


def collar(u, v):
    a = 0.97 + 4.37 * u
    return V(
        (
            0.017 + (0.127 + 0.048 * v) * sin(a),
            (0.131 + 0.044 * v) * -cos(a),
            1.47 + v * (0.181 - 0.048 * cos(a)) + 0.008 * cos(11 * a),
        )
    )


surface(collar, 51, 15, front, False, patch(407, 323, 56, -67))
tube(lambda t: collar(t, 1), 0.0053, hem, 49)
# Crossed survey straps, one with a square buckle.
for s in (-1, 1):

    def brace(t):
        return V(
            (
                s * (0.196 - 0.355 * t),
                -0.144
                + 0.091 * max(0, 1 - 5 * t) ** 2
                - 0.053 * max(0, sin(pi * t)) ** 0.53,
                1.556 - 0.464 * t,
            )
        )

    # Sample the strap face separately to preserve its width.
    def band(u, v):
        return brace(v) + (0.017 - u * 0.034) * V((0.789, 0, -s * 0.614))

    surface(band, 4, 25, hide)
    for j in (0, 1):
        tube(lambda t: band(j, t), 0.0032, umber, 23)
    for j in range(21):
        tube(
            lambda t: band(0.131, (j + 0.566 * t) / 21) - Y * 0.0017,
            0.00095,
            stitch,
            3,
            4,
        )
    q = brace(0.32) - 0.004 * Y
    i = V((0.789, 0, -s * 0.614)) * 0.023
    k = V((s * 0.614, 0, 0.789)) * 0.034
    for sign in (-1, 1):
        tube(lambda t: q + i * sign + k * (t * 2 - 1), 0.0039, oxide, 3)
        tube(lambda t: q + k * sign + i * (t * 2 - 1), 0.0039, gold, 3)
bind("Body")
oval(root, 0.213 * X, 0.139 * Y, 0.148 * Z, weave, 24)
strap = column(
    [
        (0, 0.01, 1.122, 0.201, 0.146),
        (0, 0.01, 1.101, 0.205, 0.152),
        (0, 0.01, 1.036, 0.222, 0.163),
        (0, 0.01, 1.021, 0.219, 0.157),
    ],
    umber,
    41,
    9,
    0.001,
)
for v in (0.153, 0.883):
    tube(lambda t: strap(t, v), 0.0041, hem, 39)
for j in range(15):
    p = strap((j - 7) / 29, 0.531)
    bead(p, 0.0064, oxide, 8)
q = V((-0.016, -0.156, 1.071))
for j in (-1, 1):
    tube(lambda t: q + j * 0.049 * X + (0.036 - 0.072 * t) * Z, 0.0055, gold, 4)
    tube(lambda t: q + j * 0.033 * Z + (0.052 - 0.104 * t) * X, 0.005, oxide, 4)
tube(lambda t: q + X * (0.047 - 0.075 * t), 0.0042, gold, 4)


def roll(p, d, r, n):
    axis = d.normalized()
    i = axis.cross(Z).normalized()
    j = axis.cross(i)
    tube(lambda t: p + d * t, r, vellum, 9, 20)
    for side in (0, 1):
        base = p + d * side
        a = 1 if side else -1
        oval(base, r * 0.994 * i, r * 0.994 * j, axis * 0.003, hem, 18)
        oval(
            base + axis * 0.003 * a,
            r * 0.58 * i,
            r * 0.58 * j,
            axis * 0.0024,
            umber,
            18,
        )
        tube(
            lambda t: base
            + axis * 0.005 * a
            + (i * cos(4 * tau * t) + j * sin(4 * tau * t)) * (r * (0.593 + 0.403 * t)),
            0.0018,
            stitch,
            49,
            5,
        )
    for t in (0.175, 0.79):
        ring(p + d * t, r * i, r * j, 0.0057, umber)
        ring(p + d * t + axis * 0.006, r * i, r * j, 0.0026, oxide)
    tube(lambda t: p + d * t + i * r, 0.00144, hem, 7, 4)


roll(V((-0.227, -0.116, 1.127)), V((0.136, -0.118, -0.058)), 0.034, 0)
roll(V((-0.204, -0.141, 1.154)), V((0.151, -0.113, -0.057)), 0.031, 1)
# Four independent, split coat tails.
for s in (-1, 1):
    for back in (False, True):
        h = ("Train." if back else "Lap.") + str(s)
        hinge(h, V((0.119 * s, 0.021, 1.024)), "Body")

        def fall(u, v):
            a = (
                s * (0.084 + 1.608 * u + (0.035 + 0.047 * s) * v)
                if not back
                else s * (1.433 + 1.786 * u)
            )
            dr = 0.011 * sin(15 * u + v * 2.7) + 0.008 * sin(27 * u - v * 3.25)
            flare = sin(pi * v) if not back else 0
            width = 0.226 + (0.113 + 0.042 * s) * v + dr + 0.059 * flare
            z = (
                1.059
                - (0.73 + 0.046 * s + 0.031 * back) * v
                + (0.079 * cos(6 * u + 1) + 0.018 * sin(53 * u)) * v**5
            )
            return V(
                (
                    width * sin(a),
                    0.014
                    + 0.097 * v
                    - (0.177 + 0.198 * v + dr + 0.079 * flare) * cos(a)
                    - 0.02 * flare,
                    z,
                )
            )

        surface(
            fall,
            34,
            26,
            front,
            s > 0,
            lambda u, v: image(
                (605 if s > 0 else 392) + s * (71 * u + 117 * v), 671 + 535 * v
            ),
        )
        for k in (0, 1):
            tube(lambda t: fall(k, t), 0.0041, smoke, 33, 6)
        tube(lambda t: fall(t, 0.977), 0.0032, hem, 42, 5)
        for j in range(23):
            p = fall(j / 23, 1)
            line(
                [p + 0.005 * Z, p - 0.011 * Z + 0.005 * X, p - Z * rand(0.017, 0.057)],
                0.00188,
                smoke if j % 4 else hem,
                5,
                4,
            )
        if not back:
            for j in range(27):
                tube(
                    lambda t: fall(0.039, (j + 0.617 * t) / 27) - 0.003 * Y,
                    0.00154,
                    hem,
                    3,
                    4,
                )
            for k in (0.133, 0.287, 0.442):
                bead(fall(0.117, k) - Y * 0.004, 0.0076, oxide, 9)
            if s > 0:
                line(
                    [
                        fall(0.342, 0.11),
                        fall(0.42, 0.295) - Y * 0.051,
                        fall(0.454, 0.433) - Y * 0.054,
                    ],
                    0.0095,
                    hide,
                )
                roll(
                    fall(0.454, 0.433) - Y * 0.055, V((0.136, 0.064, -0.055)), 0.045, 2
                )
            else:
                bag = fall(0.793, 0.152) - V((0.044, 0.029, 0))
                oval(bag - Z * 0.084, X * 0.081, Y * 0.062, Z * 0.125, umber, 20)
                oval(
                    bag - Y * 0.027 - Z * 0.036,
                    X * 0.083,
                    Y * 0.051,
                    Z * 0.073,
                    hide,
                    17,
                )
                line(
                    [
                        bag + 0.006 * X + Z * 0.091,
                        bag - Y * 0.067,
                        bag - Y * 0.079 - Z * 0.087,
                    ],
                    0.016,
                    umber,
                )
                bead(bag - Y * 0.084 - Z * 0.078, 0.011, gold)
# Frayed drawing canvas folded into the open mortised frame.
hinge("Frame", V((0, 0.212, 1.323)))
corner = V((-0.032, 0.213, 1.815))
right = V((0.579, 0.012, -0.24))
down = V((-0.279, 0.032, -0.669))
for j in range(4):
    axis = right if j % 2 == 0 else down
    other = down if j % 2 == 0 else right
    a = corner + (other if j >= 2 else V())
    i = axis.normalized()
    k = i.cross(Y).normalized()

    def rail(t, u, v):
        return a + axis * t + k * u + Y * v

    for c, start, end, width, depth in [
        (hide, -0.023, 1.023, 0.017, 0.015),
        (umber, 0, 1, 0.008, 0.017),
    ] + [
        (m, t, t + w, 0.02, 0.019)
        for m, t, w in [
            (oxide, -0.041, 0.086),
            (gold, 0.063, 0.008),
            (gold, 0.929, 0.008),
            (oxide, 0.954, 0.091),
        ]
    ]:

        def bar(u, v):
            def bevel(w):
                return (1 if w > 0 else -1) * abs(w) ** 0.36

            return rail(
                start + (end - start) * v,
                width * bevel(cos(tau * u)),
                depth * bevel(sin(tau * u)),
            )

        surface(bar, 16, 3, c, True)
        for t in (start, end):
            oval(rail(t, 0, 0), k * width * 1.09, Y * depth * 1.09, 0.0031 * i, c)
    for v in (-1, 1):
        for t in (0, 0.034, 0.977, 1.022):
            bead(rail(t, 0, 0.019 * v), 0.0053, gold, 9)
        for b in (-1, 1):
            tube(lambda t: rail(t, b * 0.012, 0.0148 * v), 0.0013, hem, 7, 4)
    for b in range(29):
        tube(
            lambda t: rail(
                0.086 + 0.028 * b, -0.015 + t * (0.011 if b % 5 else 0.021), 0.0158
            ),
            0.00098,
            stitch,
            2,
            4,
        )

    def remnant(u, v):
        w = (
            0.082
            + 0.102 * sin(6 * u + j)
            + 0.072 * cos(18 * u)
            + 0.02 * sin(139 * u)
            + (0.072 if j == 3 else 0)
        ) * v
        return (
            a
            + axis * u
            + (other if j < 2 else -other) * max(0.006, w)
            + Y * 0.011 * sin(31 * u + v)
        )

    surface(remnant, 88, 5, front, j in (1, 2), patch(734, 298, 74, 54))
    for x in range(29):
        u = rand(0.029, 0.972)
        p = remnant(u, 1)
        d = (p - remnant(u, 0)) * 0.376
        line(
            [p - d * 0.071, p + d + X * 0.011, p + 2 * d - Z * 0.013],
            0.00149,
            stitch,
            6,
            4,
        )
for s in (-1, 1):
    line(
        [
            V((0.161 * s, 0.093, 1.511)),
            V((0.179 * s, 0.147, 1.458)),
            V((0.145 * s, 0.202, 1.368)),
            V((0.098 * s, 0.171, 1.127)),
        ],
        0.029,
        umber,
    )
legs = {}
for s in (-1, 1):
    h = str(s)
    a = V((s * 0.109, 0.011, 0.956))
    b = V((s * 0.153, -0.106 + s * 0.019, 0.532))
    c = V((s * 0.176, s * 0.037, 0.127))
    legs[s] = a, b, c

    def row(p, rx, ry):
        return (*p, rx, ry)

    hinge("Thigh." + h, a, "Body")
    thigh = column(
        [
            row(a + 0.068 * Z, 0.079, 0.083),
            row(a, 0.113, 0.107),
            row(a.lerp(b, 0.433), 0.101, 0.109),
            row(b + 0.042 * Z, 0.082, 0.085),
            row(b, 0.075, 0.072),
            row(b - Z * 0.052, 0.061, 0.052),
        ],
        weave,
        34,
        24,
        0.004,
    )
    for j in range(6):
        line(
            [
                thigh(u, 0.543 + j * 0.073 + 0.032 * sin(18 * u + j))
                for u in (-0.27, -0.16, -0.042, 0.09, 0.17, 0.26)
            ],
            0.0081,
            ink,
        )
    hinge("Shin." + h, b, "Thigh." + h)
    oval(b, 0.081 * X, 0.079 * Y, 0.09 * Z, weave, 16)
    calf = column(
        [
            row(b, 0.081, 0.08),
            row(b.lerp(c, 0.232), 0.079, 0.081),
            row(b.lerp(c, 0.343), 0.083, 0.09),
            row(b.lerp(c, 0.776), 0.061, 0.063),
            row(c, 0.057, 0.061),
        ],
        front,
        33,
        27,
        0.0035,
        patch(327, 1138, 56, 216),
    )
    tube(lambda t: calf(t, 0.168), 0.0082, umber, 31)
    for i in range(2):

        def wrap(u, v):
            t = 0.149 + 0.694 * u + 0.043 * v
            return calf((1 if i == 0 else -1) * 4.87 * u, t) + V(
                (sin(4.87 * tau * u) * (1 if i == 0 else -1), -cos(4.87 * tau * u), 0)
            ) * (0.004 + 0.002 * i)

        surface(wrap, 128, 3, umber if i else hide, i == 0)
        tube(lambda t: wrap(t, 0.871), 0.00196, hem, 112, 4)
    hinge("Foot." + h, c, "Shin." + h)

    def foot(x, d, z):
        return c + Q(Z, s * 0.273) @ V((x, -d, z - 0.127))

    def shoe(u, v):
        a = tau * u
        d, r, z, w = (
            spline(vals, v)
            for vals in (
                (0.059, 0.06, 0.064, 0.091),
                (0.141, 0.151, 0.148, 0.081),
                (0.024, 0.057, 0.087, 0.114),
                (0.072, 0.079, 0.073, 0.028),
            )
        )
        return foot(
            (w + 0.009 * cos(a)) * sin(a), d + r * cos(a), z - 0.014 * v * cos(a)
        )

    surface(shoe, 36, 15, front, False, patch(281, 1399, 99, 39))
    for k in (0.003, 0.084, 0.254):
        tube(lambda t: shoe(t, k), 0.00575, hem if k == 0.254 else ink, 43)
    for j in range(3):

        def tread(u, v):
            a = tau * u
            return (
                foot(
                    (0.074 + 0.009 * cos(a)) * sin(a), 0.062 + 0.146 * cos(a), v * 0.035
                )
                if j == 0
                else foot(
                    (0.073 + 0.009 * cos(a)) * v * sin(a),
                    0.062 + 0.146 * v * cos(a),
                    0.035 * (j - 1),
                )
            )

        surface(tread, 39, 3, ink, j == 2)
    for j in range(31):
        tube(lambda t: shoe((j + 0.577 * t) / 31, 0.291), 0.0018, stitch, 3, 4)
    oval(foot(0, 0.011, 0.116), 0.07 * X, 0.079 * Y, 0.1 * Z, umber, 21)
    oval(foot(0, 0.076, 0.098), 0.052 * X, 0.066 * Y, 0.051 * Z, hide)
    for j in range(4):
        for k in (-1, 1):
            p = foot(0.036 * k, 0.109 - 0.012 * j, 0.127 + 0.013 * j)
            bead(p, 0.0047, oxide, 8)
            line(
                [
                    p,
                    foot(0, 0.124 - 0.013 * j, 0.144 + 0.011 * j),
                    foot(-0.037 * k, 0.097 - 0.012 * j, 0.139 + 0.013 * j),
                ],
                0.0037,
                hem,
                9,
                6,
            )
    ring(foot(0, 0, 0.195), 0.07 * X, 0.074 * Y, 0.0115, hide)
# Pleated sleeves, fingerless gloves, compass bowl and tapering chalk.
arms = {}
for s in (-1, 1):
    h = str(s)
    a = V((0.206 * s, 0.012, 1.511))
    b = V((0.329 * s, -0.094, 1.247))
    c = V((-0.407, -0.259, 1.519) if s < 0 else (0.364, -0.343, 1.231))
    arms[s] = a, b, c
    for j, (p, q) in enumerate(((a, b), (b, c))):
        hinge(
            ("Sleeve." if j == 0 else "Forearm.") + h,
            p,
            "Spine" if j == 0 else "Sleeve." + h,
        )
        axis = (q - p).normalized()
        x = axis.cross(X).normalized()
        y = axis.cross(x)

        def cloth(u, v):
            angle = tau * u
            r = (
                (0.094 if j == 0 else 0.086)
                - v * (0.015 if j == 0 else 0.019)
                + 0.004 * sin(11 * angle + 3 * v)
                + 0.0047 * sin(34 * v + 3 * sin(angle))
            )
            return p.lerp(q, v) + (x * cos(angle) + y * sin(angle)) * r

        surface(cloth, 36, 23, front, False, patch(368, 294, 39, 167))
        for k in range(4):
            tube(
                lambda t: cloth(t, 0.21 + 0.16 * k + 0.044 * sin(t * tau + k)),
                0.0034,
                weave,
                26,
                5,
            )
        if j == 0:
            oval(p, X * 0.104, Y * 0.106, Z * 0.094, weave, 22)
            tube(lambda t: cloth(t, 0.123), 0.0065, hem, 32)
            for i in range(11):
                tube(
                    lambda t: cloth((i + t * 0.659) / 13, 0.141), 0.00186, stitch, 4, 4
                )
        else:
            oval(p, X * 0.082, Y * 0.084, Z * 0.085, weave, 16)
            oval(q, 0.055 * X, 0.055 * Y, 0.055 * Z, umber, 17)
            for k, r in [
                (0.114, 0.006),
                (0.711, 0.012),
                (0.766, 0.009),
                (0.913, 0.005),
                (0.988, 0.007),
            ]:
                tube(
                    lambda t: cloth(t, k),
                    r,
                    red if k == 0.913 else hide if r > 0.008 else hem,
                    34,
                )
            for i in range(5):
                bead(cloth(i * 0.195, 0.746), 0.0071, oxide)
    hinge("Hand." + h, c, "Forearm." + h)
    if s < 0:
        palm = c + V((-0.007, -0.048, 0.049))
        oval(palm, X * 0.054, Y * 0.036 - Z * 0.029, Z * 0.049 + Y * 0.036, umber, 21)
        for i in range(4):
            kn = palm + V((-0.047 + 0.022 * i, -0.018, 0.009 + 0.009 * i))
            rel = V((0.006, -0.037, 0.031))
            a1 = kn + rel
            end = (
                a1 + V((0.027, 0.006, -0.023))
                if i < 3
                else c + V((-0.031, -0.099, 0.142))
            )
            path = [
                kn - rel * 0.66,
                kn,
                a1,
                a1.lerp(end, 0.61) - Y * 0.004 + Z * 0.006,
                end,
            ]
            hinge("Curl." + str(i), kn, "Hand.-1")
            tube(lambda t: spline(path, t), lambda t: 0.0136 - 0.0036 * t, skin)
            tube(lambda t: spline(path, 0.445 * t), 0.0143, ink, 8, 9)
            bead(end, 0.0097, knuckle)
            oval(
                end + V((-0.003, -0.008, 0.004)),
                0.0063 * X,
                0.0023 * Y,
                0.0063 * Z,
                nail,
                11,
            )
        bind("Hand.-1")
        thumb = c + V((-0.003, -0.127, 0.124))
        path = [
            palm + 0.023 * X,
            palm + 0.041 * X + 0.018 * Z,
            thumb + 0.026 * X - 0.012 * Z,
            thumb,
        ]
        tube(lambda t: spline(path, t), lambda t: 0.018 - 0.005 * t, skin)
        tube(lambda t: spline(path, 0.546 * t), 0.0186, ink, 9, 9)
        bead(thumb, 0.013, skin)
        oval(thumb - Y * 0.011, X * 0.008, Y * 0.003, Z * 0.007, nail)
        for j in range(4):
            p = palm + V((-0.036, -0.021, -0.029 + j * 0.011))
            line(
                [p, p - Y * 0.014 + X * 0.023, p - Y * 0.009 + X * 0.059],
                0.00181,
                hide,
                8,
                4,
            )
        tip = c + V((-0.045, -0.129, 0.166))
        hinge("Chalk", tip, "Hand.-1")
        chalkaxis = V((0.067, 0.033, -0.075))
        tube(
            lambda t: tip + t * chalkaxis,
            lambda t: 0.005 + 0.007 * blend(t, 0, 0.218),
            chalk,
            11,
            11,
        )
        bead(tip + chalkaxis, 0.0117, chalk)
        for k in range(8):
            hinge(
                "Line" if k == 0 else f"Dash.{k}",
                tip - Y * 0.085 * k,
                "Chalk" if k == 0 else "Line" if k == 1 else f"Dash.{k-1}",
            )
            for j in range(2):
                p = tip - Y * (0.085 * k + 0.0425 * j)
                line(
                    [
                        p,
                        p - Y * 0.018 + Z * 0.001,
                        p - Y * (0.037 if j == 0 else 0.027),
                    ],
                    0.00229,
                    chalk,
                    5,
                    5,
                )
                bead(p - Y * 0.038, 0.00149, chalk, 6)
        hinge("Mark", tip - 0.68 * Y, "Dash.7")
        bead(tip - 0.68 * Y, 0.0053, chalk)
    else:
        palm = c + V((-0.005, -0.063, 0.008))
        oval(palm, 0.064 * X, 0.079 * Y, 0.032 * Z, umber, 21)
        for i in range(4):
            kn = palm + V((-0.041 + 0.026 * i, -0.032, 0.004))
            hinge("Grip." + str(i), kn, "Hand.1")
            p = kn + V((0.003 * (i - 1), -0.067, 0.061 - 0.007 * abs(i - 1)))
            path = [kn + 0.029 * Y, kn, kn - 0.054 * Y, p - 0.021 * Z - 0.006 * Y, p]
            tube(lambda t: spline(path, t), lambda t: 0.014 - 0.003 * t, skin)
            tube(lambda t: spline(path, 0.61 * t), 0.0158, ink)
            bead(p, 0.0111, skin)
            oval(p - 0.0104 * Y, 0.007 * X, 0.003 * Y, 0.008 * Z, nail, 10)
        bind("Hand.1")
        path = [
            palm,
            palm - X * 0.064,
            palm - X * 0.088 - Y * 0.032 + Z * 0.031,
            palm - X * 0.085 - Y * 0.059 + Z * 0.067,
        ]
        tube(lambda t: spline(path, t), 0.016, skin)
        tube(lambda t: spline(path, t * 0.517), 0.0192, ink)
        bead(path[-1], 0.016, skin)
        center = palm - Y * 0.019 + Z * 0.061
        hinge("Compass", center, "Hand.1")
        oval(center, 0.09 * X, 0.09 * Y, 0.034 * Z, oxide, 32)
        oval(center + 0.032 * Z, 0.081 * X, 0.081 * Y, 0.006 * Z, vellum, 32)
        for k, r in enumerate((0.045, 0.073, 0.087, 0.09)):
            ring(
                center + Z * (0.039 if k < 3 else 0.013),
                r * X,
                r * Y,
                0.0015 + 0.001 * k,
                ink if k == 0 else gold,
                36,
            )
        for j in range(48):
            d = Q(Z, j * tau / 48) @ X
            line(
                [
                    center + Z * 0.038 + d * 0.073,
                    center + Z * 0.039 + d * 0.065,
                    center + Z * 0.039 + d * (0.052 if j % 4 else 0.023),
                ],
                0.00136,
                ink,
                4,
                4,
            )
        hinge("Needle", center + 0.041 * Z, "Compass")
        for s1 in (-1, 1):
            line(
                [
                    center + Z * 0.042,
                    center + Z * 0.046 + s1 * X * 0.016,
                    center + Z * 0.043 + s1 * X * 0.059,
                ],
                0.005,
                red if s1 == 1 else ink,
            )
        bead(center + Z * 0.05, 0.006, light)
        lid = center + Y * 0.084 + Z * 0.039
        hinge("Sight", lid, "Compass")
        tube(lambda t: lid + X * (t - 0.5) * 0.141, 0.0098, oxide)
        for j in (-1, 1):
            p = lid + j * 0.061 * X
            tube(lambda t: p + Z * 0.046 * t, 0.0046, gold)
            bead(p, 0.012, gold)
        p = lid + Z * 0.093
        for r in (0.073, 0.085):
            ring(p, X * r, Z * r, 0.0041, gold, 37)
        for j in range(8):
            d = Q(Y, tau * j / 8) @ X
            bead(p + d * 0.08, 0.006, light)
            tube(lambda t: p + d * 0.07 * t, 0.00142, oxide, 3, 4)
        ring(p, X * 0.011, Z * 0.011, 0.002, light)
bpy.ops.object.mode_set(mode="OBJECT")


def skinned(mesh, binding):
    o = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(o)
    o.parent = rig
    o.modifiers.new("Skin", "ARMATURE").object = rig
    for n, ids in binding.items():
        o.vertex_groups.new(name=n).add(ids, 1, "REPLACE")
    for f in mesh.polygons:
        f.use_smooth = True
    mesh.update()
    return o


detail = bpy.data.meshes.new("Chartmaker")
detail.from_pydata(vs, [], faces)
for m in mats:
    detail.materials.append(m)
detail.polygons.foreach_set("material_index", slots)
uv_layer = detail.uv_layers.new(name="UVMap")
uv_layer.data.foreach_set("uv", [x for f in faces for idx in f for x in texels[idx]])
actor = skinned(detail, groups)
tri = json.loads(here.with_name("bodil-face.json").read_text())["triangles"]
mesh = bpy.data.meshes.new("Portrait")
mesh.from_pydata(portrait_points, [], [f[::-1] for f in tri])
mesh.materials.append(front)
face = skinned(mesh, {"Head": list(range(468))})
uv(face, skinfold)
brush = portrait(rig)
brush.eyes(mesh, 0, 0.61, 0.00471)
finish(actor, rig, None)
counts = dict(Idle=112, Move=38, Attack=72, Hit=22, Victory=96, Yield=64)


def pose(name, t, phase, key, beat):
    def pulse(action, a, b, c, d):
        rate = counts[action]
        return beat(action, a / rate, b / rate, c / rate, d / rate)

    look = pulse("Idle", 9, 23, 42, 62)
    read = pulse("Idle", 50, 69, 84, 107) + pulse("Attack", 2, 12, 17, 29)
    gait = name == "Move"
    walk = sin(phase) * gait
    draw = pulse("Attack", 7, 24, 27, 38)
    sweep = pulse("Attack", 21, 32, 33, 39)
    thrust = pulse("Attack", 30, 39, 39, 53)
    check = pulse("Attack", 39, 45, 46, 61)
    stagger = pulse("Hit", 0, 5, 7, 15)
    shake = pulse("Hit", 6, 13, 13, 22)
    rise = pulse("Victory", 0, 19, 63, 95)
    flourish = pulse("Victory", 15, 41, 43, 68)
    drop = beat("Yield", 0.108, 0.689)
    wilt = beat("Yield", 0.372, 0.956)
    breath = sin(phase * 2) * (1 - wilt) * (1 - thrust)
    q = (
        Q(
            Z,
            0.092 * look
            + 0.129 * walk
            - 0.204 * draw
            + 0.131 * thrust
            - 0.125 * stagger
            - 0.114 * rise,
        )
        @ Q(
            X,
            0.023 * breath
            + 0.021 * read
            - 0.066 * draw
            + 0.149 * thrust
            + 0.061 * check
            - 0.211 * stagger
            + 0.117 * shake
            + 0.167 * drop,
        )
        @ Q(Y, 0.036 * walk + 0.044 * look - 0.074 * stagger + 0.125 * wilt)
    )
    shift = V(
        (
            0.026 * look
            + 0.041 * walk
            + 0.047 * stagger
            + 0.057 * thrust
            - 0.056 * wilt,
            0.075 * draw
            - 0.288 * thrust
            - 0.09 * check
            + 0.09 * stagger
            - 0.061 * shake
            - 0.098 * drop,
            -0.015
            + 0.009 * breath
            - 0.028 * walk**2
            - 0.056 * draw
            - 0.079 * thrust
            - 0.042 * check
            - 0.039 * stagger
            - 0.085 * shake
            + 0.012 * rise
            - 0.284 * drop,
        )
    )
    key("Body", q, shift)
    sq = Q(
        Z,
        0.127 * look
        - 0.1 * read
        - 0.191 * walk
        - 0.204 * draw
        + 0.311 * thrust
        + 0.131 * check
        - 0.168 * stagger
        + 0.117 * shake
        + 0.193 * flourish
        + 0.223 * wilt,
    ) @ Q(
        X,
        0.018 * breath
        + 0.085 * read
        - 0.054 * draw
        + 0.165 * thrust
        + 0.147 * check
        + 0.106 * shake
        - 0.092 * rise
        + 0.31 * wilt,
    )
    key("Spine", sq)
    key(
        "Neck",
        Q(Z, 0.091 + 0.122 * look + 0.116 * read + 0.119 * draw - 0.232 * thrust)
        @ Q(X, -0.052 + 0.126 * read - 0.113 * thrust + 0.19 * wilt),
    )
    key(
        "Head",
        Q(
            Z,
            0.242 * look
            + 0.263 * read
            + 0.155 * walk
            + 0.195 * draw
            - 0.224 * thrust
            + 0.263 * stagger
            - 0.133 * shake
            - 0.16 * flourish
            - 0.26 * wilt,
        )
        @ Q(
            X,
            0.032 * breath
            + 0.305 * read
            + 0.024 * walk
            - 0.127 * thrust
            - 0.19 * stagger
            + 0.194 * shake
            - 0.174 * flourish
            + 0.212 * wilt,
        )
        @ Q(Y, 0.071 * read + 0.065 * draw + 0.13 * stagger - 0.133 * wilt),
    )
    key(
        "Frame",
        Q(
            Y,
            0.056 * walk
            + 0.046 * draw
            - 0.074 * thrust
            + 0.122 * stagger
            - 0.055 * shake,
        )
        @ Q(X, -0.014 * breath - 0.043 * walk**2 - 0.094 * check - 0.069 * drop),
    )
    for s in (-1, 1):
        h = str(s)

        def reach(path, label, lower_label, end, goal, orientation, pole, arm=False):
            a, b, c = path
            hip = (
                root
                + shift
                + q @ (spine - root + sq @ (a - spine) if arm else a - root)
            )
            parent = q @ sq if arm else q
            axis = goal - hip
            u = b - a
            v = c - b
            d = axis.normalized()
            length = min(
                u.length + v.length - 0.002,
                max(abs(u.length - v.length) + 0.003, axis.length),
            )
            extra = V() if arm else axis - d * length
            axis = d * length
            pole = (pole - d * d.dot(pole)).normalized()
            along = (u.length_squared - v.length_squared + length * length) / (
                2 * length
            )
            k = d * along + pole * max(0, u.length_squared - along**2) ** 0.5
            upper = u.rotation_difference(k)
            lower = v.rotation_difference(axis - k)
            key(label + h, parent.inverted() @ upper, parent.inverted() @ extra)
            key(lower_label + h, upper.inverted() @ lower)
            key(end + h, lower.inverted() @ orientation)
            return lower

        lift = max(0, s * cos(phase)) ** 2 * gait
        lunge = pulse("Attack", 23, 37, 49, 66) if s < 0 else 0
        step = (
            (pulse("Attack", 23, 30, 30, 37) + pulse("Attack", 49, 57, 57, 66))
            if s < 0
            else 0
        )
        settle = pulse("Yield", 6, 17, 18, 29) if s > 0 else 0
        foot = legs[s][2] + V(
            (
                s * 0.036 * (lunge + drop),
                -0.229 * s * walk - 0.459 * lunge + (0.227 if s > 0 else -0.216) * drop,
                0.117 * lift + 0.103 * step + 0.106 * settle,
            )
        )
        reach(
            legs[s],
            "Thigh.",
            "Shin.",
            "Foot.",
            foot,
            Q(X, 0.23 * lift + 0.16 * step + 0.234 * settle),
            -Y + 0.281 * s * X,
        )
        key(
            "Lap." + h,
            Q(Y, s * (-0.121 * lift - 0.213 * drop - 0.105 * draw - 0.088 * stagger))
            @ Q(
                X,
                0.295 * s * walk
                - 0.553 * lunge
                - 0.093 * step
                - 0.965 * drop
                + 0.079 * shake
                - 0.148 * check,
            ),
        )
        key(
            "Train." + h,
            Q(
                X,
                0.051 * breath
                + 0.136 * s * walk
                + 0.211 * thrust
                + 0.136 * stagger
                - 0.119 * shake
                + 0.867 * drop
                + 0.139 * draw,
            )
            @ Q(Y, s * (-0.168 * thrust - 0.343 * drop - 0.11 * stagger)),
        )
        goal = (
            arms[s][2]
            + shift
            + V(
                (
                    s
                    * (0.019 * breath + 0.025 * walk - 0.032 * look + 0.081 * stagger),
                    s * 0.106 * walk - 0.017 * breath + 0.027 * look - 0.073 * stagger,
                    0.018 * breath
                    + 0.069 * s * walk
                    + 0.037 * look
                    + 0.094 * stagger
                    - 0.111 * shake,
                )
            )
        )
        if s < 0:
            goal += V(
                (
                    0.064 * read
                    - 0.138 * draw
                    + 0.084 * sweep
                    + 0.137 * check
                    + 0.211 * flourish,
                    -0.022 * read
                    - 0.031 * draw
                    - 0.161 * sweep
                    - 0.066 * check
                    - 0.108 * flourish,
                    -0.128 * read
                    + 0.121 * draw
                    + 0.059 * sweep
                    - 0.179 * check
                    + 0.139 * rise
                    - 0.046 * flourish,
                )
            )
            goal = goal.lerp(V((0.045, -0.965, 1.031)), thrust).lerp(
                V((-0.324, -0.353, 0.461)), drop
            )
            orientation = (
                Q(Z, 0.149 * walk - 0.313 * draw + 0.081 * stagger)
                @ Q(
                    Y,
                    0.086 * breath
                    - 0.121 * look
                    - 0.241 * sweep
                    + 0.197 * check
                    + 0.376 * flourish,
                )
                @ Q(
                    X,
                    0.041 * breath
                    + 0.121 * walk
                    + 0.153 * read
                    - 0.197 * draw
                    - 0.266 * stagger
                    + 0.331 * shake
                    + 0.142 * check
                    + 1.467 * drop,
                )
            )
            orientation = orientation.slerp(Q(), thrust)
            for i in range(4):
                key(
                    "Curl." + str(i),
                    Q(
                        X,
                        (3 - i)
                        * (
                            0.026 * breath
                            + 0.086 * draw
                            - 0.126 * thrust
                            + 0.126 * check
                            - 0.171 * wilt
                        ),
                    ),
                )
            prior = orientation
            # One curve guided by eight local tangents, uncoiling to exact length.
            for i in range(8):
                angle = (
                    2.811
                    - 0.496 * i
                    + 0.094 * breath
                    + 0.213 * draw
                    - 0.212 * sweep
                    - 0.257 * check
                    - 1.104 * flourish
                    - 0.306 * i * flourish
                )
                direction = V((cos(angle), -0.292 - 0.066 * walk, sin(angle)))
                rotation = (-Y).rotation_difference(direction).slerp(Q(), thrust)
                key("Line" if i == 0 else f"Dash.{i}", prior.inverted() @ rotation)
                prior = rotation
        else:
            goal += V(
                (
                    -0.198 * read - 0.13 * draw + 0.107 * thrust - 0.13 * rise,
                    -0.053 * read - 0.063 * draw + 0.319 * thrust + 0.022 * rise,
                    0.16 * read
                    + 0.129 * draw
                    + 0.038 * sweep
                    + 0.012 * thrust
                    + 0.105 * rise,
                )
            )
            goal = goal.lerp(V((0.327, -0.297, 0.562)), drop)
            orientation = Q(
                Z, -0.26 * read - 0.11 * draw + 0.251 * thrust + 0.144 * walk
            ) @ Q(
                X,
                0.301
                + 0.081 * breath
                - 0.631 * read
                - 0.143 * draw
                + 0.132 * thrust
                + 0.14 * stagger
                - 0.116 * shake
                + 0.31 * wilt,
            )
            key(
                "Needle",
                Q(
                    Z,
                    0.21 * breath
                    + 0.366 * read
                    + 1.168 * draw
                    - 1.971 * thrust
                    + 0.812 * check
                    + 0.322 * walk
                    + 0.741 * stagger
                    - 0.88 * shake
                    + 4.31 * flourish,
                ),
            )
            key(
                "Sight",
                Q(
                    X,
                    -0.333
                    - 0.147 * breath
                    + 0.25 * read
                    + 0.302 * draw
                    - 0.357 * thrust
                    - 0.241 * stagger
                    + 1.662 * wilt,
                ),
            )
            for i in range(4):
                key(
                    "Grip." + str(i),
                    Q(X, 0.034 * breath - 0.064 * thrust + 0.047 * read + 0.055 * wilt),
                )
        reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orientation,
            s * X * 0.627 - Z + 0.237 * Y,
            True,
        )


bake(rig, tuple(counts.values()), pose)
