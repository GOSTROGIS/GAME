"""Restore the volume of the Drowned Parish floater. Pass -- original.glb model.glb."""

from pathlib import Path
from math import sin, cos, pi, tau
import bpy, sys

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(sys.argv[-2]).resolve()))
(body,) = [
    o for o in bpy.context.scene.objects if o.type == "MESH" and o.find_armature()
]
rig = body.find_armature()
rig.data.bones["mask"].name = "Head"


# Rails stay straight as they pierce the thorax. Fold the individual ribbons
# back in space with their original scalloped edges and longitudinal stitching.
def bend(name, p):
    x, y, z = p
    if name == "body":
        y = y * 1.91 + 0.024 * cos(6 * z)
    elif name == "neck":
        y *= 1.92
    elif name == "Head":
        y = 1.51 * y - 0.038
    elif name == "halo":
        y = y * 1.4 + 0.061
    elif name.startswith("pew"):
        y = y * 1.85 + 0.06 * (x + 0.58)
    elif name.startswith("ripple"):
        y += 0.144 * sin(3.8 * x + z)
    elif name.startswith("veil."):
        i = int(name.split(".")[1])
        f = max(0, x + 0.45)
        if i < 9:
            y += f * (0.27 + 0.245 * sin(i * 4.3)) + 0.06 * sin(7 * f + i)
            z += 0.028 * f * sin(5 * f + i)
        else:
            y -= 0.127 * max(0, 1.1 - z)
    elif name.startswith(("arm", "talon")):
        y = 1.34 * y - 0.34 * max(0, 1.21 - z)
    return V((x + 0.36, y, z))


for v in body.data.vertices:
    v.co = sum(
        (bend(body.vertex_groups[g.group].name, v.co) * g.weight for g in v.groups), V()
    )
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
saved = {b.name: (b.head.copy(), b.tail.copy()) for b in bones}
for b in bones:
    b.use_connect = False
for b in bones:
    b.head, b.tail = [bend(b.name, p) for p in saved[b.name]]
bpy.ops.object.mode_set(mode="OBJECT")

brush = portrait(rig)
pearl = material("Drowned silver", (0.31, 0.316, 0.267))
slate = material("Salt-black shell", (0.037, 0.052, 0.057))
bronze = material("Verdigris lip", (0.164, 0.109, 0.056))
ice = material("Brine", (0.129, 0.291, 0.342))
silk = material("Trailing black thread", (0.021, 0.024, 0.026))
# A split sternum on the reverse. Ribs curl toward a row of overlapping
# scales. The two middle gaps take the wooden boards.
brush.bone = "body"
for side in (-1, 1):
    for i in range(11):
        z = 0.724 + i * 0.051
        width = 0.104 + 0.074 * sin(pi * (i + 0.55) / 12)

        def curl(t):
            return V(
                (
                    -0.197 + side * width * cos(t * 1.46),
                    0.008 + (0.105 + 0.068 * sin(i * 0.29)) * sin(t * 1.6),
                    z + 0.042 * t + 0.013 * sin(pi * t),
                )
            )

        brush.tube(
            "Reverse rib",
            curl,
            lambda t: 0.0095 + 0.006 * sin(pi * t),
            bronze if i % 4 == 0 else slate,
            22,
        )
        brush.tube(
            "Wet rib seam",
            lambda t: curl(t) + Z * 0.009,
            lambda t: 0.002 * sin(pi * t),
            pearl,
            17,
        )
    for j in range(5):
        brush.tube(
            "Suspended weed",
            lambda t: V(
                (
                    -0.19 + side * (0.061 + 0.016 * j) + 0.2 * t * t,
                    0.121 + 0.01 * j + 0.035 * sin(j + 7 * t),
                    0.86 - t * (0.31 + 0.043 * j),
                )
            ),
            lambda t: 0.004 * (1 - t) + 0.00044,
            silk,
            26,
        )
for i in range(13):
    z = 0.714 + 0.045 * i
    brush.grid(
        "Clasp",
        lambda u, v: V(
            (
                -0.196 + 0.034 * cos(tau * u) * sin(pi * v),
                0.129 + 0.045 * sin(0.27 * i) + 0.023 * sin(tau * u) * sin(pi * v),
                z - 0.036 * cos(pi * v),
            )
        ),
        12,
        8,
        slate if i % 3 else bronze,
    )
brush.bone = "Head"
for side in (-1, 1):
    # Tarnished inlay follows the existing featureless mask.
    for j in range(3):
        brush.tube(
            "Shell tracer",
            lambda t: V(
                (
                    -0.249 + side * (0.019 + 0.008 * j + 0.034 * sin(t * pi)),
                    -0.096 + 0.034 * sin(t * pi) + 0.058 * t + 0.01 * j,
                    1.47 - 0.142 * t,
                )
            ),
            lambda t: 0.0026 * sin(pi * t),
            bronze if j else pearl,
            18,
        )
    brush.tube(
        "Brine tear",
        lambda t: V(
            (
                -0.249 + side * (0.027 + 0.015 * sin(t * 4)),
                -0.105 + 0.033 * t,
                1.416 - 0.201 * t,
            )
        ),
        lambda t: 0.002 * (1 - t) + 0.0003,
        ice,
    )
brush.bone = "halo"
for i in range(19):
    a = i * tau / 19
    d = V((cos(a), 0, sin(a)))
    center = V((-0.249, 0.104, 1.427))
    brush.tube(
        "Radiating pin",
        lambda t: center + d * (0.14 + 0.042 * t) + Y * (0.041 * sin(pi * t)),
        lambda t: 0.0027 + 0.002 * sin(pi * t),
        bronze,
        12,
    )
    if i % 3 == 0:
        brush.tube(
            "Silver drop",
            lambda t: center + d * 0.18 - Y * 0.005 - Z * t * (0.041 + 0.024 * cos(i)),
            lambda t: 0.001 + 0.002 * t**6,
            pearl,
            12,
        )
# Waterlogged pleats hug the suspended hips before the nine frayed tails.
# Each sheet shares the two pivots of its own embroidered edge.
for i in range(9):
    root = rig.data.bones[f"veil.{i}.0"].head_local.copy()
    end = rig.data.bones[f"veil.{i}.1"].head_local.copy()
    near = f"veil.{i}.0"
    far = f"veil.{i}.1"
    brush.bone = near

    def fold(u, v):
        reach = 1.57 + 0.18 * sin(i * 2.9) + 0.06 * cos(12 * v)
        t = reach * u
        q = root.lerp(end, t)
        q.y += (
            0.031 * sin(t * pi * 1.65 + 0.47 * i) + 0.025 * cos(tau * v) + 0.085 * t * t
        )
        q.z += 0.021 * sin(6 * t + i) + (0.5 - v) * (0.127 + 0.023 * sin(i)) * (
            1 - 0.48 * t
        )
        return q

    cloth = brush.grid("Drowned train", fold, 44, 12, slate if i % 3 else silk)
    second = cloth.vertex_groups.new(name=far)
    for vertex in cloth.data.vertices:
        u = (vertex.index % 45) / 44
        mix = min(1, max(0, (u - 0.49) / 0.24))
        second.add([vertex.index], mix, "REPLACE")
        cloth.vertex_groups[0].add([vertex.index], 1 - mix, "REPLACE")
    brush.tube(
        "Fold line",
        lambda t: fold(0.5 * t, 0.93),
        lambda t: 0.0019 * sin(pi * t),
        bronze,
        20,
    )
# Droplets cling under the projecting plank ends.
for i in range(2):
    brush.bone = f"pew.{i}"
    group = body.vertex_groups[brush.bone].index
    points = [
        v.co.copy()
        for v in body.data.vertices
        if any(g.group == group for g in v.groups)
    ]
    for s in (-1, 1):
        tip = max(points, key=lambda v: s * v.x)
        for j in range(4):
            drop = tip - X * (j * 0.021 * s)
            brush.tube(
                "Condensation",
                lambda t: drop - Z * t * (0.044 + 0.047 * (1 + sin(2 * j + i))),
                lambda t: 0.00083 + 0.0026 * t**12,
                ice,
                14,
            )
finish(body, rig, None)


def pose(name, t, p, key, beat):
    cycle = name in ("Idle", "Move")
    phase = p if cycle else t * 4 * pi
    wave = sin(phase) * cycle
    rush = name == "Move"
    pull = beat("Attack", 0.04, 0.34, 0.38, 0.54)
    crash = beat("Attack", 0.394, 36 / 64, 0.612, 0.912)
    struck = beat("Hit", 0, 0.24, 0.34, 0.93)
    crown = beat("Victory", 0.05, 0.51, 0.74, 1)
    sink = beat("Yield", 0.045, 0.89)
    key(
        "body",
        Q(Z, 0.035 * wave + 0.148 * pull - 0.136 * crash)
        @ Q(
            X,
            0.042 * wave
            + 0.19 * pull
            - 0.321 * crash
            + 0.35 * struck
            - 0.113 * sink
            + 0.12 * crown,
        ),
        V(
            (
                0.038 * wave,
                -0.082 * rush * wave + 0.19 * pull - 0.712 * crash + 0.12 * struck,
                0.038 * wave
                + 0.123 * pull
                + 0.152 * crown
                - 0.058 * crash
                - 0.112 * sink,
            )
        ),
    )
    key("neck", Q(Y, 0.085 * wave - 0.4 * struck + 0.43 * sink))
    key(
        "Head",
        Q(X, 0.18 * pull + 0.207 * crash - 0.37 * sink + 0.23 * crown + 0.056 * wave)
        @ Q(Z, 0.1 * wave + 0.217 * struck),
    )
    key(
        "halo",
        Q(
            Y,
            phase * cycle
            + pi * 0.31 * pull
            - pi * 0.82 * crash
            + tau * crown
            + 0.31 * sink,
        ),
        Y * (0.055 * pull - 0.04 * crash),
    )
    for i in range(2):
        side = 2 * i - 1
        key(
            f"ripple.{i}",
            Q(Z, 0.043 * wave + 0.093 * side * pull - 0.13 * side * crash),
            V(
                (
                    0.115 * wave * side,
                    -0.88 * crash + 0.084 * pull,
                    0.061 * wave * side - 0.12 * i * sink,
                )
            ),
        )
        key(
            f"pew.{i}",
            Q(Z, side * (0.025 * wave + 0.16 * pull - 0.222 * crash + 0.11 * struck))
            @ Q(Y, side * (0.031 * wave + 0.127 * crown + 0.094 * struck)),
        )
        key(
            f"arm.{i}.0",
            Q(
                X,
                -0.11 * wave
                + 0.31 * pull
                - 0.838 * crash
                - 0.27 * struck
                + 0.19 * sink,
            )
            @ Q(
                Y,
                side
                * (
                    0.092 * wave
                    - 0.36 * pull
                    + 0.326 * crash
                    - 0.675 * crown
                    + 0.392 * sink
                ),
            ),
        )
        key(
            f"arm.{i}.1",
            Q(
                X,
                -0.125 * wave - 0.4 * pull + 0.12 * crash - 0.51 * crown + 0.196 * sink,
            ),
        )
        key(
            f"arm.{i}.2",
            Q(Y, side * (0.16 * wave + 0.611 * pull - 0.18 * crash + 0.271 * sink)),
        )
        for j in range(4):
            key(
                f"talon.{i}.{j}",
                Q(X, 0.2 * wave - 0.611 * pull + 0.222 * crash - 0.4 * sink)
                @ Q(
                    Y, side * (j - 1.5) * (0.065 * wave + 0.144 * crash + 0.21 * crown)
                ),
            )
    for i in range(11):
        for j in range(2):
            lag = 0.037 * j + 0.006 * i
            echo = beat("Attack", 0.46 + lag, 0.59 + lag, 0.643 + lag, 0.892 + lag)
            swish = sin(phase - 0.51 * i - 0.79 * j) * cycle
            key(
                f"veil.{i}.{j}",
                Q(
                    Z,
                    (0.12 + 0.12 * rush) * swish
                    + 0.21 * echo
                    + 0.145 * pull
                    - 0.12 * struck
                    + 0.151 * crown
                    + 0.19 * sink,
                )
                @ Q(Y, 0.048 * swish - 0.057 * echo - 0.061 * sink),
            )


bake(rig, (100, 36, 64, 18, 72, 56), pose)
