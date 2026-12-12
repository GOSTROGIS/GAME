"""Alma's low rising sweep and Joss's glazier frame brace."""

import bpy, sys, bmesh
from pathlib import Path
from math import sin, cos

sys.path.insert(0, str(Path(__file__).parent))
from performance import restore, bake, X, Y, Z, V, Q

actor = Path(bpy.data.filepath).stem
assert actor in ("alma_tern", "joss_ell")
alma = actor == "alma_tern"
scene = restore("alma.py" if alma else "studio-heads.py")
rig = scene["rig"]
body = bpy.data.objects["Measured portrait facial musculature"]


def bind(o, v, name):
    for g in list(v.groups):
        o.vertex_groups[g.group].remove([v.index])
    (o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add(
        [v.index], 1, "REPLACE"
    )


if alma:
    # Both boots were bound to the shins, above the floor.
    for sign in [-1, 1]:
        group = body.vertex_groups["Shin." + str(sign)]
        vs = [
            v
            for v in body.data.vertices
            if any(g.group == group.index for g in v.groups)
        ]
        low = min(v.co.z for v in vs)
        for v in vs:
            v.co.z -= low
else:
    # Turn the opening back beneath the satchel where the lifted sash reveals it.
    scene["brush"].bone = "Spine"
    scene["drape"](
        "Turned coat edge",
        lambda t, v: scene["coat"](0.367 + 0.128 * t, v),
        lambda t, v: (0.397 + 0.09 * t, 0.827 - 0.598 * v),
        "Reverse portrait, independent registration",
    )
    # Discard the painted echo under the wooden frame. Separate the coat from
    # the step, including the rear boot that was pointing down in the rest pose.
    coat = bpy.data.objects["geometry_0"]
    bm = bmesh.new()
    bm.from_mesh(coat.data)
    weights = bm.verts.layers.deform.active
    sash = coat.vertex_groups["Glazier sash"].index
    bmesh.ops.delete(
        bm,
        geom=[
            v
            for v in bm.verts
            if v[weights].get(sash, 0) > 0.3
            or (v.co.x > 0 and v.co.z < 0.43 and v.co.y > 0)
        ],
        context="VERTS",
    )
    bm.to_mesh(coat.data)
    bm.free()
    for v in coat.data.vertices:
        if v.co.z < 0.245:
            v.co.z -= 0.02559
            bind(coat, v, "Foot.-1")
        elif v.co.z < 0.54:
            bind(coat, v, "Root")
    boot = body.vertex_groups["Foot.1"]
    for v in body.data.vertices:
        if any(g.group == boot.index for g in v.groups):
            v.co.z -= 0.23 * (v.co.y - 0.315 + 0.16)
            v.co.y -= 0.165
            v.co.z = max(0, v.co.z)


# Loft flexible cloth between the moving hard cuffs and shoulder pieces.
from portrait import material, finish
from math import pi

brush = scene["brush"]
linen = material("Scrubbed linen", (0.111, 0.063, 0.042))
suede = material("Oiled sleeve", (0.092, 0.048, 0.029))
seam = material("Gilt piping", (0.261, 0.145, 0.067))
skin = material("Throat", (0.158, 0.077, 0.044))
bridges = []


def bridge(start, end, a, b, r0, r1, mat, ridges=0):
    a, b = V(a), V(b)
    axis = (b - a).normalized()
    right = axis.orthogonal().normalized()
    across = axis.cross(right)

    def point(t, v):
        angle = t * 2 * pi
        r = (r0 * (1 - v) + r1 * v) * (
            1
            + ridges
            * (0.048 * sin(7 * angle + 3 * v) + 0.046 * cos(24 * v + 2 * sin(angle)))
        )
        return a.lerp(b, v) + r * (right * cos(angle) + across * sin(angle))

    brush.bone = start
    piece = brush.grid("Flexible lining", point, 36, 32, mat)
    if start != end:
        other = piece.vertex_groups.new(name=end)
        for vert in piece.data.vertices:
            v = (vert.index // 37) / 32
            f = v * v * (3 - 2 * v)
            other.add([vert.index], f, "REPLACE")
            piece.vertex_groups[start].add([vert.index], 1 - f, "REPLACE")
        bridges.append(piece)
    for v, center, joint in [(0, a, start), (1, b, end)]:
        brush.bone = joint
        bulge = axis * (0.009 if v else -0.011)
        brush.grid(
            "Rounded return",
            lambda t, u: point(t, v).lerp(center, u) + bulge * sin(u * pi / 2),
            36,
            6,
            mat,
        )
    if ridges:
        brush.bone = end
        for pos in [0.935, 0.988]:
            brush.tube("Cuff edge", lambda t: point(t, pos), lambda u: 0.003, seam, 32)


if alma:
    bridge(
        "Spine",
        "Head",
        (0.066, 0.02, 1.401),
        (0.056, -0.008, 1.556),
        0.061,
        0.046,
        skin,
    )
    bridge(
        "Spine",
        "Spine",
        (0.066, 0.02, 1.394),
        (0.056, 0.004, 1.472),
        0.114,
        0.079,
        suede,
        1,
    )
    bridge(
        "Spine",
        "Arm.-1",
        (-0.111, 0.015, 1.383),
        (-0.264, -0.089, 1.208),
        0.061,
        0.066,
        linen,
        1,
    )
    bridge(
        "Arm.-1",
        "Forearm.-1",
        (-0.263, -0.084, 1.201),
        (-0.273, -0.201, 1.326),
        0.069,
        0.055,
        suede,
        1,
    )
    bridge(
        "Forearm.-1",
        "Hand.-1",
        (-0.273, -0.185, 1.317),
        (-0.266, -0.255, 1.385),
        0.042,
        0.033,
        skin,
    )
else:
    bridge(
        "Spine",
        "Head",
        (-0.025, 0.082, 1.412),
        (-0.048, 0.132, 1.611),
        0.055,
        0.046,
        skin,
    )
    bridge(
        "Spine",
        "Spine",
        (-0.022, 0.056, 1.413),
        (-0.04, 0.088, 1.531),
        0.15,
        0.098,
        scene["cloth"][1],
        1,
    )
    bridge(
        "Spine",
        "Arm.1",
        (0.116, 0.031, 1.381),
        (0.253, 0.009, 1.341),
        0.108,
        0.089,
        suede,
        1,
    )
    bridge(
        "Arm.1",
        "Forearm.1",
        (0.237, 0.008, 1.341),
        (0.312, -0.173, 1.316),
        0.078,
        0.054,
        suede,
        1,
    )
    bridge(
        "Forearm.1",
        "Hand.1",
        (0.304, -0.155, 1.316),
        (0.337, -0.207, 1.302),
        0.037,
        0.026,
        skin,
    )
    # Carry the calf up behind the hem rather than leave a flat painted edge.
    bridge(
        "Foot.1",
        "Root",
        (0.166, 0.16, 0.185),
        (0.103, 0.023, 0.575),
        0.076,
        0.096,
        scene["leather"],
        0,
    )
    bridge(
        "Foot.1",
        "Foot.1",
        (0.166, 0.166, 0.223),
        (0.161, 0.15, 0.271),
        0.08,
        0.088,
        suede,
        1,
    )
    # Unbind the old planar fingertips and their duplicate in the painted sleeve.
    for mesh in (body, coat):
        old = {
            mesh.vertex_groups[n + ".1"].index
            for n in ("Thumb", "Index", "Middle", "Ring", "Little", "Hand")
            if mesh.vertex_groups.get(n + ".1")
        }
        bm = bmesh.new()
        bm.from_mesh(mesh.data)
        weights = bm.verts.layers.deform.active
        bmesh.ops.delete(
            bm,
            geom=[
                v
                for v in bm.verts
                if any(v[weights].get(i, 0) > 0.46 for i in old)
                or (
                    mesh == coat
                    and v.co.x > 0.274
                    and v.co.y < -0.135
                    and 1.17 < v.co.z < 1.35
                )
            ],
            context="VERTS",
        )
        bm.to_mesh(mesh.data)
        bm.free()
    nail = material("Horn nail", (0.331, 0.174, 0.118))
    # Four bent knuckles across the sloping rail, following the hand through the brace.
    brush.bone = "Hand.1"
    brush.tube(
        "Opposing thumb",
        lambda t: V((0.32 - 0.027 * sin(t * 2), -0.184 - 0.025 * t, 1.314 - 0.041 * t)),
        lambda t: 0.014 * (1 - t**7),
        skin,
        20,
    )
    for j in range(4):
        a = V((0.314 + 0.015 * j, -0.193 + 0.006 * j, 1.312 - 0.004 * j))
        b = a + V((0.003, -0.051, 0.033))
        c = b + V((0.005, -0.004, -0.049))
        d = c + V((-0.004, 0.012, -[0.037, 0.041, 0.036, 0.029][j]))

        def curve(u):
            m = a.lerp(b, u).lerp(b.lerp(c, u), u)
            n = b.lerp(c, u).lerp(c.lerp(d, u), u)
            return m.lerp(n, u)

        def radius(u):
            tip = max(0, (u - 0.935) / 0.065)
            return (0.0091 - 0.0034 * u + 0.00065 * cos(4 * pi * u)) * (
                (1 - tip * tip) ** 0.5 if tip < 1 else 0
            )

        brush.tube("Curled knuckle", curve, radius, skin, 30)

        def plate(t, v):
            u = 0.838 + 0.105 * v
            return (
                curve(u)
                + X * (0.0039 * (2 * t - 1) * sin(pi * v) ** 0.45)
                - Y * (radius(u) + 0.00027 - 0.001 * (2 * t - 1) ** 2)
            )

        brush.grid("Nail", plate, 8, 10, nail)
bpy.ops.object.select_all(action="DESELECT")
for piece in bridges:
    piece.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    idle = sin(p) * (name == "Idle")
    if alma:
        gather = beat("Attack", 0.03, 0.33, 0.34, 0.54)
        drive = beat("Attack", 0.32, 0.57, 0.61, 0.97)
        sweep = beat("Attack", 0.38, 0.59, 0.66, 0.95)
        step = beat("Attack", 0.27, 0.49, 0.73, 0.98)
        recoil = beat("Hit", 0, 0.28, 0.34, 1)
        proud = beat("Victory", 0.08, 0.48) - 0.34 * beat("Victory", 0.58, 0.87)
        weary = beat("Yield", 0.04, 0.86)
        yaw = -0.32 * gather + 0.38 * drive - 0.19 * recoil + 0.11 * proud
        lean = -0.06 * gather + 0.14 * drive - 0.12 * recoil + 0.19 * weary
        reach = Z * (
            0.138 * gather
            + 0.053 * drive
            + 0.22 * proud
            + 0.074 * recoil
            + 0.13 * weary
            + 0.045 * walk
        ) - Y * (0.128 * drive + 0.095 * weary)
        turn = Q(Y, 0.39 * gather - 0.29 * sweep + 0.18 * proud) @ Q(
            X,
            -0.21 * gather - 1.05 * sweep - 0.39 * proud - 0.37 * weary - 0.12 * stride,
        )
        key("Arm.-1", Q(), reach * 0.35)
        key("Forearm.-1", Q(), reach * 0.65)
        key("Hand.-1", turn)

    else:
        gather = beat("Attack", 0, 0.24, 0.3, 0.47)
        drive = beat("Attack", 0.27, 0.46, 0.53, 0.9)
        step = beat("Attack", 0.19, 0.42, 0.61, 0.92)
        recoil = beat("Hit", 0, 0.17, 0.3, 1)
        proud = beat("Victory", 0.13, 0.62) - 0.25 * beat("Victory", 0.68, 0.95)
        weary = beat("Yield", 0.1, 0.74)
        yaw = 0.25 * gather - 0.39 * drive + 0.21 * recoil - 0.16 * proud
        lean = 0.03 * gather + 0.107 * drive - 0.17 * recoil + 0.16 * weary
        # Bring the sash square before pushing, then let the far stile rebound.
        guard = beat("Attack", 0.04, 0.32, 0.56, 0.97)
        reach = -Y * (0.054 * guard + 0.143 * drive + 0.032 * recoil) + Z * (
            0.087 * guard + 0.148 * proud - 0.147 * weary
        )
        key("Arm.1", Q(), reach * 0.32)
        key("Forearm.1", Q(), reach * 0.68)
        key(
            "Hand.1",
            Q(Z, 0.53 * guard + 0.12 * recoil)
            @ Q(
                X,
                -0.29 * guard
                - 0.16 * drive
                - 0.15 * recoil
                + 0.05 * stride
                + 0.05 * idle,
            ),
        )
        key("Arm.-1", Q(X, 0.21 * drive - 0.16 * gather + 0.13 * stride - 0.14 * weary))
        key("Forearm.-1", Q(X, -0.43 * proud - 0.15 * recoil - 0.22 * gather))
        for j in range(5):
            key(
                "Rear drape." + str(j),
                Q(Z, (0.019 + j * 0.005) * stride - 0.044 * drive + 0.035 * gather),
            )
    key("Spine", Q(Z, yaw + 0.052 * stride + 0.024 * idle) @ Q(X, lean + 0.009 * idle))
    key(
        "Head",
        Q(Z, -0.69 * yaw + 0.19 * idle - 0.065 * stride)
        @ Q(
            X,
            -0.11 * proud
            + 0.32 * weary
            - 0.11 * recoil
            + 0.07 * gather
            + 0.025 * sin(2 * p),
        ),
    )
    bob = (
        0.006 * idle
        - 0.025 * stride**2
        - 0.038 * gather
        - 0.084 * weary
        - 0.018 * recoil
    )
    shift = 0.141 * drive - 0.065 * gather - 0.051 * recoil
    key("Root", Q(), Z * bob - Y * shift)
    for sign in [-1, 1]:
        lead = step if sign < 0 else 0
        height = 0.073 * max(0, sign * stride) ** 2 + 0.24 * lead * (1 - lead)
        offset = Z * (height - bob) + Y * (
            shift + sign * 0.112 * cos(p) * walk - 0.212 * lead
        )
        key(("Shin." if alma else "Foot.") + str(sign), Q(), offset)


bake(rig, (78, 26, 38, 15, 46, 38) if alma else (70, 24, 32, 14, 50, 34), pose)
