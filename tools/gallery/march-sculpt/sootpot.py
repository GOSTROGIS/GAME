"""Sootpot Brute. Reopen the restored March candidate for each Blender 4.3 pass."""

from pathlib import Path
import bpy, sys, random
from math import sin, cos, pi, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from stride import plant
from portrait import material
from measured import paint

old = bpy.data.objects["geometry_0"]
assert len(old.data.vertices) == 55687
rig = old.find_armature()
base = Path(bpy.data.filepath).parent
front = paint("Clinker and iron scale", base / "march-concepts/sootpot_brute.webp")
rear = paint("Reverse boiler", base / "march-back-paintings/sootpot_brute-rear.webp")
for surface in (front, rear):
    shader = surface.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.58
    shader.inputs["Metallic"].default_value = 0.32

iron = material("Black casting", (0.046, 0.030, 0.024))
iron.metallic = 0.49
soot = material("Hearth recess", (0.009, 0.005, 0.004))
patina = material("Oxide", (0.135, 0.053, 0.025))
steel = material("Rubbed bronze", (0.235, 0.132, 0.066))
steel.metallic = 0.71
steel.roughness = 0.42


def glowing(name, rgb, power):
    m = material(name, rgb)
    m.use_nodes = True
    node = m.node_tree.nodes.get("Principled BSDF")
    node.inputs["Emission Color"].default_value = (*rgb, 1)
    node.inputs["Emission Strength"].default_value = power
    return m


coals = glowing("Ember", (0.65, 0.049, 0.004), 1.6)
flame = glowing("White heat", (1, 0.291, 0.023), 3.6)
heat = glowing("Coal seam", (0.28, 0.018, 0.001), 0.6)
atlas = [
    old.data.materials[0],
    front,
    rear,
    iron,
    soot,
    patina,
    steel,
    heat,
    coals,
    flame,
]

# The painting has no separate human head. Its flue looks over the firebox,
# and the grate opens on a hinge fastened to the moving boiler.
rng = random.Random(919)
tau = 2 * pi
origin = V((0, 0, 0.855))
center = V((0, 0, 1.232))
hinge = V((-0.164, -0.314, 1.138))
legs = {}
arms = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, a, b, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = a
    j.tail = b
    j.parent = bones[parent] if parent else None


joint("Root", origin, origin + Z * 0.13)
joint("Boiler", origin + Z * 0.075, center, "Root")
joint("Head", V((0, 0.02, 1.485)), V((0, 0.02, 1.772)), "Boiler")
joint("Grate", hinge, hinge + Z * 0.191, "Boiler")
for s in (-1, 1):
    a = V((0.153 * s, 0, 0.858))
    k = V((0.209 * s, -0.132, 0.528))
    h = V((0.266 * s, 0.028, 0.176))
    toe = h - Z * 0.116 - Y * 0.136
    label = "Hind." + str(s)
    legs[label] = (a, k, h, toe)
    joint(label, a, k, "Root")
    joint(label + ".Lower", k, h, label)
    joint(label + ".Foot", h, toe, label + ".Lower")
    shoulder = V((0.327 * s, 0.006, 1.405))
    elbow = V((0.508 * s, -0.04, 1.114))
    wrist = V((0.572 * s, -0.154, 0.856))
    fist = V((0.581 * s, -0.206, 0.692))
    arms[s] = (shoulder, elbow, wrist, fist)
    joint(f"Arm.{s}", shoulder, elbow, "Boiler")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, fist, f"Forearm.{s}")
bpy.ops.object.mode_set(mode="OBJECT")

vertices = []
tex = []
faces = []
surfaces = []
smooth = []
weights = {b.name: [] for b in rig.data.bones}


def vert(p, uv=(0, 0)):
    i = len(vertices)
    vertices.append(tuple(p))
    weights[bone].append(i)
    tex.append(uv)
    return i


def face(indices, m, rounding=True):
    faces.append(indices)
    surfaces.append(atlas.index(m))
    smooth.append(rounding)


# Retain the two textured clenched fists and the two heavy, dissimilar boots.
# The decoded mesh duplicates seam vertices, so transport the original UVs.
coords = [Q(Z, -0.5) @ v.co for v in old.data.vertices]
uvs = old.data.uv_layers.active.data
for s in (-1, 1):
    for foot in (True, False):
        bone = f"Hind.{s}.Foot" if foot else f"Hand.{s}"
        pts = {
            i: p
            for i, p in enumerate(coords)
            if (
                (foot and p.z < 0.214 and p.x * s > 0)
                or (not foot and 0.42 < p.z < 0.914 and p.x * s > 0.423)
            )
        }
        # At this angle part of the lower leg projects into each palm mask.
        # Flood through coincident seam points to separate those little shards.
        links = {}
        coincident = {}
        for i, p in pts.items():
            nearby = coincident.setdefault(tuple(round(x, 5) for x in p), set())
            nearby.add(i)
            links[i] = nearby
        for edge in old.data.edges:
            i, j = edge.vertices
            if i in pts and j in pts:
                links[i].add(j)
                links[j].add(i)
        queue = [max(pts, key=lambda i: abs(pts[i].x))]
        remaining = set(pts)
        while queue:
            i = queue.pop()
            if i in remaining:
                remaining.remove(i)
                queue.extend(links[i] & remaining)
        for i in remaining:
            del pts[i]
        low = V(min(p[i] for p in pts.values()) for i in range(3))
        high = V(max(p[i] for p in pts.values()) for i in range(3))
        anchor = (legs[f"Hind.{s}"][2] - Y * 0.092 - Z * 0.069) if foot else arms[s][3]
        span = V((0.308, 0.386, 0.214)) if foot else V((0.34, 0.332, 0.393))
        mapped = {}
        boundary = {}
        for poly in old.data.polygons:
            if not all(i in pts for i in poly.vertices):
                continue
            ids = []
            for loop in poly.loop_indices:
                i = old.data.loops[loop].vertex_index
                uv = tuple(uvs[loop].uv)
                if (i, uv) not in mapped:
                    q = V(
                        (
                            (pts[i][j] - low[j]) / (high[j] - low[j]) - 0.5
                            for j in range(3)
                        )
                    )
                    # Draw the open edge in beneath the iron cuff.
                    taper = max(0, q.z - 0.227) ** 2
                    p = anchor + V(
                        (
                            q.x * span.x * (1 - 4.6 * taper),
                            q.y * span.y * (1 - 6 * taper),
                            q.z * span.z,
                        )
                    )
                    if foot:
                        p.y += 0.082 * taper * 12
                        if p.z < 0.024:
                            p.z = max(0, p.z - 0.009)
                    else:
                        p.y += 0.057 * taper * 12
                    mapped[i, uv] = vert(p, uv)
                ids.append(mapped[i, uv])
            face(tuple(ids), atlas[0])
            for j, a in enumerate(ids):
                b = ids[j - 1]
                edge = tuple(sorted((vertices[a], vertices[b])))
                if edge in boundary:
                    del boundary[edge]
                else:
                    boundary[edge] = (a, b)
        # Seal the exposed cut back into the moving joint under the ferrule.
        center_id = vert(anchor + Z * 0.072)
        for a, b in boundary.values():
            face((a, b, center_id), iron, False)
bpy.data.objects.remove(old, do_unlink=True)


def grid(n, k, point, mat, texture=None, reverse=False, rounding=True):
    start = len(vertices)
    for j in range(k + 1):
        for i in range(n + 1):
            u, v = i / n, j / k
            vert(point(u, v), texture(u, v) if texture else (0, 0))
    for j in range(k):
        for i in range(n):
            a = start + j * (n + 1) + i
            ids = (a, a + 1, a + n + 2, a + n + 1)
            face(ids[::-1] if reverse else ids, mat, rounding)


def basis(d):
    x = X if abs(d.dot(X)) < 0.83 else Y
    x = (x - d * x.dot(d)).normalized()
    return x, d.cross(x)


def radial(a, b, t):
    return a * cos(t) + b * sin(t)


def pipe(a, b, r, m=iron, n=9, end=None):
    d = (b - a).normalized()
    x, y = basis(d)
    if end is None:
        end = r
    grid(
        n, 1, lambda u, v: a.lerp(b, v) + radial(x, y, u * tau) * (r + (end - r) * v), m
    )
    for p, radius, rev in [(a, r, True), (b, end, False)]:
        c = vert(p)
        ring = [vert(p + radius * radial(x, y, i * tau / n)) for i in range(n)]
        for i in range(n):
            ids = (c, ring[i - 1], ring[i])
            face(ids[::-1] if rev else ids, m, False)


def bolt(p, d, r=0.009):
    pipe(p - d * r * 0.48, p + d * r * 0.46, r, steel, 6, end=r * 0.81)


def bulb(p, r, m, n=12, k=7):
    grid(
        n,
        k,
        lambda u, v: p
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                -r[2] * cos(pi * v),
            )
        ),
        m,
    )


def ore(u, v):
    return (0.403 + 0.071 * u, 0.805 - 0.165 * v)


def cuff(p, d, r, w, count=9):
    x, y = basis(d)

    def ring(t):
        return radial(x, y, tau * t)

    grid(
        36,
        4,
        lambda u, v: p + d * ((v - 0.5) * w) + ring(u) * (r + 0.0018 * sin(31 * u)),
        front,
        ore,
    )
    for sign in (-1, 1):
        pos = p + d * sign * w * 0.47
        grid(
            36, 1, lambda u, v: pos + ring(u) * (r - 0.013 * v), iron, reverse=sign < 0
        )
        grid(36, 1, lambda u, v: pos + ring(u) * (r + 0.001) + d * 0.004 * v, patina)
    for i in range(count):
        v = ring(i / count)
        bolt(p + v * r, v, 0.0086 if r < 0.15 else 0.0106)


# Scales overlapped like broken plates on the shoulder and shin. Each is
# ridged, thick at the base and chipped into an uneven rim at the lower edge.
def scale(p, w, h, out, size, painted=front):
    j = rng.uniform(0.357, 0.391)
    k = rng.uniform(0.117, 0.145)
    if p.z < 0.85:
        j = rng.uniform(0.367, 0.392)
        k = rng.uniform(0.63, 0.671)
    corners = [
        (-0.7, 0.7),
        (-1, 0.1),
        (-0.94, -0.42),
        (-0.53, -0.64),
        (-0.45, -0.88),
        (0.03, -1.18),
        (0.49, -0.76),
        (0.81, -0.71),
        (1, 0.11),
        (0.58, 0.83),
        (-0.09, 1),
    ]

    def project(a, b):
        return (j + 0.039 * a, 1 - k + 0.032 * b)

    ids = []
    for x, y in corners:
        a, b = x + rng.uniform(-0.11, 0.11), y + rng.uniform(-0.13, 0.13)
        q = p + a * w + b * h
        dep = size * rng.uniform(-0.14, 0.13)
        ids.append(
            [vert(q + out * (dep + z * size), project(a, b)) for z in (-0.46, 0.29)]
        )
    high = vert(p + out * 0.95 * size, project(0.03, 0.15))
    low = vert(p - out * 0.77 * size, project(0, -0.19))
    flip = w.cross(h).dot(out) < 0
    for i, (a, b) in enumerate(ids):
        c, d = ids[i - 1]
        for tri, mat in [
            ((d, b, high), painted),
            ((c, a, b, d), iron),
            ((a, c, low), iron),
        ]:
            face(tri[::-1] if flip else tri, mat, False)


def sheathe(a, b, r, rows, count):
    d = (b - a).normalized()
    x, y = basis(d)
    for row in range(rows):
        for i in range(count):
            angle = tau * (i + row * 0.51 + rng.uniform(-0.088, 0.088)) / count
            out = radial(x, y, angle)
            p = a.lerp(b, (row + 0.49 + rng.uniform(-0.1, 0.1)) / rows) + out * r
            scale(
                p,
                d.cross(out) * (r * 3.94 / count),
                d * ((a - b).length * 0.73 / rows),
                out,
                0.032,
            )


# Fractured clinker. Rings contract unevenly around a raised charcoal ridge.
# Keep the variation independent of the rivet and boiler texture samples.
slag = random.Random(374)


def clinker(p, normal, axis, width, length, depth, lit=False):
    n = normal.normalized()
    u = axis.cross(n).normalized()
    v = n.cross(u)
    count = slag.randint(6, 10)
    rim = []
    for i in range(count):
        angle = tau * (i + slag.uniform(-0.23, 0.23)) / count
        rim.append(
            (
                cos(angle) * slag.uniform(0.68, 1.16),
                sin(angle) * slag.uniform(0.72, 1.19),
            )
        )
    j, k = slag.uniform(0.245, 0.327), slag.uniform(0.408, 0.515)
    last = []
    for size, z in [(0.62, -0.82), (1, -0.12), (0.88, 0.27), (0.48, 0.81)]:
        ring = []
        for x, y in rim:
            a = x * size + slag.uniform(-0.1, 0.1) + 0.17 * z
            b = y * size + slag.uniform(-0.075, 0.075) - 0.28 * z
            q = (
                p
                + u * (a * width)
                + v * (b * length)
                + n * ((z + slag.uniform(-0.16, 0.16)) * depth)
            )
            ring.append(vert(q, (j + a * 0.043, 1 - k + b * 0.038)))
        if last:
            for i in range(count):
                side = front
                if z < 0:
                    side = coals if lit and i % 3 else soot
                elif z < 0.4 and slag.random() < 0.42:
                    side = iron
                face((last[i - 1], last[i], ring[i]), side, False)
                face(
                    (last[i - 1], ring[i], ring[i - 1]),
                    front if z > 0.4 else side,
                    False,
                )
        else:
            face(ring[::-1], soot, False)
        last = ring
    cap = vert(p + n * depth + u * width * 0.17 - v * length * 0.31, (j, 1 - k))
    for i in range(count):
        face((last[i - 1], last[i], cap), front, False)


def crust(a, b, r, count):
    axis = (b - a).normalized()
    x, y = basis(axis)
    for i in range(count):
        n = radial(x, y, tau * (i + slag.uniform(-0.22, 0.22)) / count)
        p = a.lerp(b, slag.uniform(0.29, 0.66)) + n * r
        clinker(
            p,
            n,
            axis,
            slag.uniform(0.041, 0.071),
            slag.uniform(0.054, 0.104),
            slag.uniform(0.024, 0.056),
            i % 4 == 0,
        )
        if i % 3:
            clinker(
                p + axis * 0.044 + n * 0.027 + n.cross(axis) * 0.031,
                n,
                axis,
                0.028,
                0.04,
                0.023,
            )


def struts(a, b, r):
    d = (b - a).normalized()
    x, y = basis(d)
    pipe(a, b, r * 0.72, soot, 12)
    for i in range(8):
        vec = radial(x, y, i * tau / 8)
        pipe(
            a + vec * r * 0.72,
            b + vec * r * 0.72,
            r * 0.264,
            iron if i % 3 else patina,
            6,
        )
    cuff(a.lerp(b, 0.16), d, r * 1.037, 0.053)
    cuff(a.lerp(b, 0.85), d, r * 1.073, 0.064)


for s in (-1, 1):
    bone = f"Hind.{s}"
    a, k, h, toe = legs[bone]
    struts(a, k, 0.108)
    sheathe(k.lerp(a, 0.21), a, 0.11, 2, 7)
    bulb(k, (0.103, 0.107, 0.103), iron)
    bone += ".Lower"
    struts(k, h, 0.108)
    sheathe(k.lerp(h, 0.49), k + Z * 0.027, 0.121, 1, 7)
    # A broader wedge in front of the shin, above the iron strapping.
    scale(k - Y * 0.103 - Z * 0.036, X * 0.104, Z * 0.122 + Y * 0.038, -Y, 0.06)
    scale(
        k - Y * 0.123 - Z * 0.071 + X * 0.034 * s,
        X * 0.073,
        Z * 0.072 + Y * 0.031,
        -Y,
        0.047,
    )
    cuff(h + Z * 0.036, Z, 0.137, 0.073)
    bone = f"Hind.{s}.Foot"
    bulb(h - Z * 0.013, (0.116, 0.12, 0.063), iron)
    for i in (-1, 0, 1):
        p = h + X * 0.071 * i - Y * (0.188 - 0.016 * abs(i)) - Z * 0.103
        scale(p, X * 0.051, Z * 0.05, -Y, 0.032)

    shoulder, elbow, wrist, fist = arms[s]
    bone = f"Arm.{s}"
    struts(shoulder, elbow, 0.101)
    bulb(shoulder, (0.149, 0.16, 0.144), iron)
    bulb(elbow, (0.098, 0.092, 0.096), iron)
    pipe(elbow - X * 0.108, elbow + X * 0.108, 0.052, iron, 14)
    bolt(elbow + X * 0.109 * s, X * s, 0.035)
    # Stagger the overlapping mantle so the shoulders break the drum outline.
    for row in (0, 1):
        for i in range(9):
            a = tau * (i + 0.43 * row) / 9
            out = radial(X, Y, a)
            q = (
                shoulder
                + Z * (0.037 + 0.069 * row + 0.021 * sin(a * 3))
                + out * (0.16 - 0.045 * row)
            )
            scale(
                q,
                Z.cross(out) * 0.086,
                Z * 0.083 - out * (0.038 + 0.038 * row),
                (out + Z * (0.55 + row * 0.48)).normalized(),
                0.047,
            )
    for i in range(4):
        v = V((s, -0.5 + i * 0.29, 0.37)).normalized()
        q = shoulder + v * 0.144 + Z * (0.076 - 0.025 * i)
        scale(q, Z.cross(v) * 0.083, Z * 0.111 - X * s * 0.054, v, 0.056)
    crust(shoulder, elbow, 0.09, 6 if s == 1 else 8)
    for i in range(8):
        a = tau * (i + slag.random() * 0.46) / 8
        normal = radial(X, Y, a)
        clinker(
            shoulder + normal * 0.168 + Z * slag.uniform(-0.042, 0.094),
            normal,
            Z,
            0.073,
            slag.uniform(0.065, 0.128),
            0.046,
        )
    bone = f"Forearm.{s}"
    struts(elbow, wrist, 0.116)
    sheathe(wrist, elbow.lerp(wrist, 0.48), 0.121, 1, 7)
    crust(elbow, wrist, 0.127, 9 if s == 1 else 7)
    bone = f"Hand.{s}"
    bulb(wrist, (0.129, 0.125, 0.085), iron)
    cuff(wrist, Z, 0.139, 0.063)
    for row in range(2):
        for i in range(10):
            a = tau * (i + row * 0.42 + slag.uniform(-0.18, 0.18)) / 10
            normal = radial(X, Y, a)
            p = (
                fist
                + normal * 0.132
                + Z * (0.091 - 0.092 * row + slag.uniform(-0.028, 0.026))
            )
            clinker(
                p,
                normal,
                Z,
                slag.uniform(0.044, 0.074),
                slag.uniform(0.051, 0.087),
                slag.uniform(0.027, 0.059),
                i % 3 != 0,
            )
            if (i + row) % 2:
                clinker(
                    p + normal * 0.035 + Z * 0.028 + normal.cross(Z) * 0.026,
                    normal,
                    Z,
                    0.032,
                    0.037,
                    0.027,
                    True,
                )
    for i in range(4):
        p = fist + X * (i - 1.5) * 0.064 - Y * 0.131 - Z * (0.068 + 0.018 * cos(i))
        scale(p, X * 0.042, Z * 0.067, -Y, 0.042)
        for j in range(2):
            v = p + V((0.027, 0.001, -0.043 + 0.037 * j))
            pipe(
                v,
                v + V((0.004, -0.004, 0.029)),
                0.0033,
                coals if (i + j) % 3 else heat,
                6,
            )

bone = "Root"
bulb(origin, (0.255, 0.216, 0.147), iron, 25, 14)
sheathe(origin - Z * 0.074, origin + Z * 0.105, 0.205, 1, 11)
bone = "Boiler"


# Barrel spun from the forged lip up to the domed shoulder. The back uses the
# second painting, registered to its own seam instead of mirroring the grate.
def radius(z):
    v = (z - 0.916) / 0.601
    return 0.278 + 0.043 * sin(v * pi) - 0.026 * max(0, 4 * v - 3) ** 2


def shell(angle, z, extra=0):
    r = (
        radius(z)
        + extra
        + 0.002 * sin(angle * 9 + z * 14)
        + 0.0019 * cos(angle * 17 - 11 * z)
    )
    return V((r * sin(angle), -0.931 * r * cos(angle), z))


for back in (True, False):

    def wall(u, v):
        return shell((u - 0.5) * pi + (pi if back else 0), 0.916 + 0.601 * v)

    def wrap(u, v):
        if back:
            return (0.511 + 0.126 * sin((u - 0.5) * pi), 0.601 + 0.302 * v)
        return (0.389 + 0.099 * (1 - abs(2 * u - 1)), 0.678 + 0.189 * v)

    grid(60, 25, wall, rear if back else front, wrap)
pipe(origin + Z * 0.05, center + Z * 0.281, 0.256, iron, 48)
bulb(V((0, 0, 1.483)), (0.269, 0.253, 0.095), iron, 40, 12)
for i in range(13):
    a = i * tau / 13
    out = radial(X, Y, a)
    q = V((0, 0, 1.522)) + out * (0.168 + 0.016 * sin(5 * a))
    scale(
        q,
        Z.cross(out) * 0.068,
        Z * 0.04 - out * 0.093,
        (Z + out * 0.46).normalized(),
        0.034,
    )
for z in (0.927, 1.137, 1.459):
    # Break the lower two rings at the fire door.
    edge = 0.564 if z < 1.3 else 0

    def hoop(u, v):
        return shell(edge + u * (tau - 2 * edge), z + (v - 0.5) * 0.048, 0.016)

    grid(80, 5, hoop, front, ore)
    for off in (0, 1):
        grid(
            80,
            1,
            lambda u, v: shell(
                edge + u * (tau - 2 * edge), z + (off - 0.5) * 0.048, 0.017 * (1 - v)
            ),
            iron,
            reverse=not off,
        )
    for i in range(21):
        angle = edge + (tau - 2 * edge) * (i + 0.5) / 21
        bolt(shell(angle, z, 0.017), V((sin(angle), -cos(angle), 0)), 0.011)
# Hinged spine and irregular heat fractures.
for i in range(18):
    p = shell(pi, 0.944 + 0.029 * i, 0.006)
    q = shell(pi, 0.944 + 0.029 * (i + 1), 0.006)
    pipe(p, q, 0.007, iron, 8)
    if i % 3 == 1:
        pipe(p - X * 0.039, p + X * 0.039, 0.009, patina, 8)
        for j in (-1, 1):
            bolt(p + X * 0.033 * j, -Y if p.y < 0 else Y)
for a, z0 in [
    (-0.21, 1.46),
    (0.99, 1.446),
    (-1.35, 1.23),
    (2.68, 1.43),
    (3.42, 1.39),
    (4.02, 1.17),
]:
    p = shell(a, z0, 0.003)
    for j in range(7):
        a += rng.uniform(-0.138, 0.138)
        q = shell(a, z0 - 0.028 * (j + 1), 0.004)
        pipe(p, q, 0.005 * (1 - 0.05 * j), soot, 6)
        if j % 3 == 1:
            pipe(p - Y * 0.003, q - Y * 0.003, 0.002, heat, 5)
            pipe(q, shell(a + 0.17, q.z - 0.021, 0.002), 0.0027, soot, 5)
        p = q


# A dark recessed arch and fire bed behind the independently swinging bars.
def opening(u, v):
    return V(((u - 0.5) * 0.32, -0.304, 0.951 + v * (0.214 + 0.081 * sin(pi * u))))


grid(44, 22, opening, soot)
for i in range(16):
    p = opening((i + 0.5) / 16, 0)
    top = opening((i + 0.5) / 16, 0.64 + 0.26 * sin(i * 6.98) ** 2)
    pipe(p - Y * 0.002, top - Y * 0.002, 0.011, heat, 7, end=0.009)
for i in range(94):
    p = opening(rng.uniform(0.03, 0.97), rng.uniform(0.032, 0.69) ** 1.6) - Y * 0.01
    r = rng.uniform(0.006, 0.022)
    bulb(
        p, (r, 0.007, r * rng.uniform(0.6, 1.8)), rng.choice((flame, coals, heat)), 6, 4
    )
for i in (-1, 1):
    pipe(V((i * 0.166, -0.311, 0.936)), V((i * 0.166, -0.311, 1.184)), 0.024, iron, 8)
    for z in (1.015, 1.139):
        pipe(V((i * 0.158, -0.318, z)), V((i * 0.207, -0.185, z)), 0.017, patina, 6)
        bolt(V((i * 0.166, -0.336, z)), -Y, 0.014)
bone = "Grate"
for i in range(6):
    p = opening(i / 5, 0) - Y * 0.028
    q = opening(i / 5, 1) - Y * 0.028
    pipe(p, q, 0.015 if i % 5 else 0.022, iron, 10)
    pipe(p - Y * 0.015, q - Y * 0.015, 0.0042, patina, 6)
for i in range(28):
    p = opening(i / 28, 1) - Y * 0.03
    q = opening((i + 1) / 28, 1) - Y * 0.03
    pipe(p, q, 0.024, iron, 9)
    if i % 4 == 1:
        bolt(p - Y * 0.024, -Y, 0.01)
pipe(opening(0, 0) - Y * 0.03, opening(1, 0) - Y * 0.03, 0.021, iron, 10)
for i in range(6):
    bolt(opening(i / 5, 0) - Y * 0.051, -Y, 0.008)
for z in (0.991, 1.117):
    pipe(V((-0.167, -0.332, z)), V((-0.167, -0.332, z + 0.048)), 0.024, patina, 9)
bone = "Head"
pipe(V((0, 0.02, 1.514)), V((0, 0.02, 1.607)), 0.106, iron, 24)
grid(
    42,
    12,
    lambda u, v: V(
        (0.079 * cos(u * tau), 0.02 + 0.079 * sin(u * tau), 1.573 + 0.184 * v)
    ),
    rear,
    lambda u, v: (0.477 + u * 0.063, 0.894 + 0.08 * v),
)
grid(
    42,
    4,
    lambda u, v: V((0.07 * cos(u * tau), 0.02 + 0.07 * sin(u * tau), 1.61 + 0.147 * v)),
    soot,
    reverse=True,
)
for z in (1.601, 1.753):
    cuff(V((0, 0.02, z)), Z, 0.087, 0.029)
for i in range(7):
    a = tau * i / 7
    p = V((0, 0.02, 1.671)) + radial(X, Y, a) * 0.078
    bulb(p, (0.01, 0.01, 0.027), soot, 8, 5)

mesh = bpy.data.meshes.new("Sootpot casting")
mesh.from_pydata(vertices, [], faces)
mesh.update()
for m in atlas:
    mesh.materials.append(m)
o = bpy.data.objects.new("Sootpot Brute", mesh)
bpy.context.collection.objects.link(o)
o.parent = rig
o.modifiers.new("Bellows and plates", "ARMATURE").object = rig
layer = mesh.uv_layers.new()
for f, m, s in zip(mesh.polygons, surfaces, smooth):
    f.material_index = m
    f.use_smooth = s
for l in mesh.loops:
    layer.data[l.index].uv = tex[l.vertex_index]
for b, ids in weights.items():
    if ids:
        o.vertex_groups.new(name=b).add(ids, 1, "REPLACE")


def pose(name, t, p, key, beat):
    rest = sin(p) if name == "Idle" else 0
    walk = name == "Move"
    # The two rises get separate metallic replies. Briefly hold both wrists
    # overhead before the grate kicks open on the downswing.
    one = beat("Attack", 0.016, 0.201, 0.447, 0.58)
    two = beat("Attack", 0.209, 0.398, 0.455, 0.57)
    knock = beat("Attack", 0.164, 0.21, 0.212, 0.257) + beat(
        "Attack", 0.359, 0.401, 0.404, 0.451
    )
    recoil = beat("Attack", 0.205, 0.255, 0.262, 0.307) + beat(
        "Attack", 0.397, 0.447, 0.453, 0.49
    )
    drop = beat("Attack", 0.435, 0.557, 0.599, 0.827)
    catch = beat("Attack", 0.557, 0.643, 0.667, 0.818)
    hurl = beat("Attack", 0.46, 0.551, 0.643, 0.926)
    hit = beat("Hit", 0, 0.201, 0.234, 0.83)
    ring = beat("Hit", 0.134, 0.365, 0.421, 1)
    proud = beat("Victory", 0.058, 0.62)
    vent = beat("Victory", 0.281, 0.434, 0.473, 0.68) + beat(
        "Victory", 0.641, 0.758, 0.797, 0.992
    )
    spent = beat("Yield", 0.023, 0.78)
    settle = beat("Yield", 0.52, 0.72, 0.777, 0.989)
    tilt = (
        0.012 * rest
        + 0.026 * sin(p * 2) * walk
        + 0.192 * drop
        - 0.069 * catch
        - 0.173 * hit
        + 0.103 * ring
        - 0.107 * proud
        + 0.426 * spent
    )
    lean = 0.044 * (one - two) - 0.07 * hit + 0.037 * sin(p) * walk + 0.113 * spent
    twist = (
        0.043 * rest
        + 0.093 * (one - two)
        + 0.14 * hit
        - 0.064 * ring
        + 0.085 * cos(p) * walk
        - 0.097 * spent
    )
    lift = (
        0.008 * rest
        + 0.012 * (one + two)
        - 0.115 * drop
        + 0.018 * catch
        - 0.059 * hit
        - 0.025 * vent
        + 0.016 * proud
        - 0.224 * spent
        - 0.023 * settle
    )
    shift = V(
        (
            0.069 * sin(p) * walk + 0.028 * (one - two) + 0.048 * hit,
            -0.098 * drop + 0.037 * hit + 0.062 * spent,
            lift - 0.041 * cos(p) ** 2 * walk,
        )
    )
    key("Root", Q(), shift)
    key("Boiler", Q(Z, twist) @ Q(X, tilt) @ Q(Y, lean))
    key(
        "Head",
        Q(
            X,
            0.057 * rest
            + 0.091 * sin(2 * p - 0.77) * walk
            + 0.18 * knock
            - 0.106 * recoil
            + 0.243 * drop
            - 0.177 * catch
            - 0.175 * hit
            + 0.136 * ring
            - 0.124 * proud
            + 0.184 * vent
            + 0.29 * spent,
        )
        @ Q(Y, -0.11 * hit + 0.108 * settle),
    )
    key(
        "Grate",
        Q(
            Z,
            (
                -0.025 * (1 + rest)
                if name == "Idle"
                else -0.067 * sin(p) ** 2 * walk
                - 0.38 * knock
                - 0.107 * recoil
                - 0.294 * drop
                - 0.145 * hit
                - 0.24 * ring
                - 0.412 * vent
                - 0.668 * spent
                - 0.114 * settle
            ),
        ),
    )
    for s in (-1, 1):
        label = f"Hind.{s}"
        phase = sin(p) * s if walk else 0
        foot = Y * (0.134 * s * cos(p) * walk) + Z * (0.092 * max(0, phase) ** 2)
        # Brace with the left foot before the weight transfers.
        if s < 0:
            brace = beat("Attack", 0.319, 0.496, 0.735, 0.926)
            foot += -Y * 0.133 * brace + Z * 0.066 * sin(pi * brace)
        plant(legs, key, label, foot - shift)
        raised = one if s < 0 else two
        swing = 0.292 * s * cos(p) * walk
        arm = (
            -1.754 * raised
            - 0.773 * hurl
            + 0.155 * catch
            + 0.246 * hit
            - 0.18 * ring
            - 0.722 * proud
            - 0.119 * vent
            - 0.257 * spent
        )
        spread = (
            0.097 * raised + 0.036 * rest + 0.249 * hit + 0.196 * proud + 0.106 * spent
        )
        key(
            f"Arm.{s}",
            Q(Y, -s * spread)
            @ Q(X, arm + swing)
            @ Q(Z, s * (0.161 * raised - 0.264 * hurl)),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.041 * rest
                - 0.61 * raised
                - 0.193 * hurl
                + 0.123 * catch
                - 0.246 * hit
                + 0.214 * ring
                - 0.746 * proud
                - 0.166 * vent
                + 0.25 * spent
                - 0.129 * walk * max(0, phase),
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                X,
                -0.061 * rest
                + 0.206 * raised
                + 0.235 * hurl
                - 0.272 * catch
                + 0.293 * ring
                - 0.114 * proud
                + 0.193 * settle
                + 0.11 * walk * phase,
            )
            @ Q(Y, s * (0.107 * raised - 0.094 * hurl)),
        )


bake(rig, (84, 34, 70, 19, 60, 52), pose)
