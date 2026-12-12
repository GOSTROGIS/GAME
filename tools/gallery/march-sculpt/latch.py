"""Mavis Latch. Paired knock, thrown shutters, second face and swaying keys."""

from pathlib import Path
import sys, bpy
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from performance import restore, bake, X, Y, Z, V, Q
from portrait import finish, material

assert Path(bpy.data.filepath).stem == "mavis_latch"
stage = restore("studio-heads.py")
rig, o, brush = [stage[k] for k in ("rig", "o", "brush")]
brass = material("Tarnished latch", (0.26, 0.117, 0.042))
cord = material("Worn cord", (0.104, 0.05, 0.028))
dark = material("Shadow linen", (0.037, 0.015, 0.012))
wine = material("Ox blood", (0.137, 0.028, 0.019))

# The interior backing repeats the painting of the little face when the doors
# open. Line the recess in pleated dark cloth below a curved lintel.
brush.bone = "Spine"


def recess(t, v):
    a = (t - 0.5) * pi
    return V(
        (
            0.078 + 0.224 * sin(a),
            -0.107 + 0.064 * (1 - cos(a)) + 0.005 * cos(48 * a),
            0.779 + 0.38 * v - 0.035 * sin(a) ** 2,
        )
    )


brush.grid("Lined recess", recess, 128, 18, dark)
for j in range(3):

    def arch(t):
        a = (t - 0.5) * pi
        return V(
            (
                0.078 + 0.204 * sin(a),
                -0.126 + 0.04 * (1 - cos(a)),
                1.156 - 0.016 * j - 0.038 * sin(a) ** 2,
            )
        )

    brush.tube(
        "Arched lintel",
        arch,
        lambda t: 0.005 if j == 2 else 0.012,
        brass if j == 2 else cord,
        54,
    )

# A gathered cowl spans the recess, moving with the inner face at its narrow end.
brush.bone = "Inner face"


def cowl(t, v):
    a = t * 2 * pi
    fold = 0.005 * sin(16 * a + 2 * v)
    return V(
        (
            0.09 + (0.044 + 0.054 * v + fold) * cos(a),
            -0.107 + v * 0.142 + 0.027 * sin(a),
            0.973 + (0.064 + 0.042 * v + fold) * sin(a) - 0.064 * v,
        )
    )


hood = brush.grid("Gathered lining", cowl, 64, 14, dark)
base = hood.vertex_groups.new(name="Spine")
for v in hood.data.vertices:
    t = (v.index // 65) / 14
    base.add([v.index], t, "REPLACE")
    hood.vertex_groups["Inner face"].add([v.index], 1 - t, "REPLACE")


# Tuck a pleated bib under the collar and stitch its far edge to the lintel.
def pleat(t, v):
    a = (t - 0.5) * pi
    ridge = 0.008 * cos(12 * a + 0.5 * sin(pi * v))
    return V(
        (
            0.091 + (0.054 + 0.053 * v) * sin(a),
            -0.103 - (0.039 + ridge) * cos(a) + 0.032 * v,
            0.92 - 0.144 * v + 0.018 * sin(2 * a) * (1 - v),
        )
    )


panel = brush.grid("Pleated bib", pleat, 60, 16, wine)
for piece in [panel]:
    fixed = piece.vertex_groups.new(name="Spine")
    for v in piece.data.vertices:
        f = (v.index // 61) / 16
        fixed.add([v.index], f, "REPLACE")
        piece.vertex_groups["Inner face"].add([v.index], 1 - f, "REPLACE")
# Fold into the moving chest mesh with both groups intact.
bpy.ops.object.select_all(action="DESELECT")
hood.select_set(True)
panel.select_set(True)
o.select_set(True)
bpy.context.view_layer.objects.active = o
bpy.ops.object.join()
for j in range(5):

    def bib(t):
        a = t * 2 * pi
        return V(
            (
                0.091 + (0.047 + j * 0.004) * sin(a),
                -0.095 - (0.031 + j * 0.003) * cos(a),
                0.951 - j * 0.008 - 0.014 * cos(a) + 0.006 * sin(3 * a + j * 0.6),
            )
        )

    brush.tube(
        "Cowl binding", bib, lambda t: 0.008, [wine, dark, cord, dark, wine][j], 36
    )
for sign in [-1, 1]:
    brush.bone = "Shutter." + str(sign)
    x = -0.154 if sign < 0 else 0.325
    y = -0.202 if sign < 0 else -0.185

    # Bowed drop handle returns to the outer rail above and below the fingers.
    def pull(t):
        return V(
            (
                x - sign * 0.024 * cos(2 * pi * t),
                y + 0.094 * abs(2 * t - 1) ** 5,
                0.894 + 0.192 * t,
            )
        )

    brush.tube("Door pull", pull, lambda t: 0.0085 + 0.002 * sin(pi * t), brass)
    for j in range(9):
        p = pull(0.29 + 0.05 * j)
        brush.tube(
            "Braided leather",
            lambda u: p + 0.011 * (X * cos(2 * pi * u) + Y * sin(2 * pi * u)),
            lambda u: 0.0028,
            cord,
            14,
        )
    for z in (0.896, 1.084):
        brush.tube(
            "Escutcheon",
            lambda t: V(
                (
                    x - sign * 0.024 + 0.017 * cos(2 * pi * t),
                    -0.116,
                    z + 0.021 * sin(2 * pi * t),
                )
            ),
            lambda t: 0.004,
            brass,
            18,
        )
finish(o, rig, None)


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    stride = sin(p) * (name == "Move")
    knock = beat("Attack", 0, 0.08, 0.08, 0.16) + beat("Attack", 0.16, 0.24, 0.24, 0.31)
    draw = beat("Attack", 0.23, 0.38, 0.38, 0.52)
    thrust = beat("Attack", 0.37, 0.53, 0.61, 0.99)
    shock = beat("Hit", 0, 0.2, 0.23, 0.97)
    welcome = beat("Victory", 0.11, 0.55) - 0.42 * beat("Victory", 0.62, 0.97)
    hide = beat("Yield", 0.07, 0.89)
    step = 0.146 * thrust - 0.035 * draw
    bob = 0.008 * idle - 0.021 * stride**2 - 0.115 * hide - 0.04 * shock
    key("Root", Q(), Z * bob - Y * step)
    key(
        "Spine",
        Q(
            X,
            0.119 * thrust
            - 0.071 * draw
            - 0.13 * shock
            - 0.067 * welcome
            + 0.21 * hide,
        )
        @ Q(Z, 0.045 * stride + 0.089 * shock),
    )
    key(
        "Head",
        Q(Z, 0.106 * idle + 0.04 * stride - 0.26 * shock + 0.141 * welcome)
        @ Q(
            X,
            0.12 * knock
            - 0.18 * thrust
            - 0.112 * welcome
            + 0.36 * hide
            + 0.066 * sin(p),
        ),
    )
    reveal = (
        beat("Attack", 0.34, 0.48, 0.6, 0.74)
        + 0.64 * welcome
        - 0.24 * hide
        - 0.12 * shock
    )
    key(
        "Inner face",
        Q(X, -0.15 * reveal + 0.14 * hide + 0.04 * sin(p))
        @ Q(Z, -0.23 * welcome + 0.09 * idle),
        -Y * (0.076 * reveal + 0.004 * idle),
    )
    key(
        "Keeper keys",
        Q(
            Y,
            0.15 * idle
            + 0.35 * stride
            + 0.44 * shock
            - 0.34 * thrust
            + 0.22 * sin(3 * p) * thrust,
        )
        @ Q(X, 0.14 * reveal - 0.18 * hide),
    )
    for sign in [-1, 1]:
        k = str(sign)
        angle = sign * (
            1.1 * reveal
            - 0.1 * knock
            + 0.031 * idle
            + 0.042 * stride * sign
            + 0.063 * thrust * sin(4 * p)
        )
        hinge = rig.data.bones["Shutter." + k].head_local
        swing = Q(Z, angle)
        key("Shutter." + k, swing)
        # Move the wrist on the same arc as its handle. Share reach with the elbow.
        wrist = rig.data.bones["Hand." + k].head_local
        travel = hinge + swing @ (wrist - hinge) - wrist
        key("Arm." + k, Q(), travel * 0.18)
        key("Forearm." + k, Q(), travel * 0.37)
        key("Hand." + k, swing, travel * 0.45)
        amount = max(0, sign * stride) ** 2
        lead = beat("Attack", 0.31, 0.52, 0.73, 0.98) if sign < 0 else 0
        lift = 4 * lead * (1 - lead)
        key(
            "Foot." + k,
            Q(),
            Y * (0.093 * sign * cos(p) * (name == "Move") + step - 0.187 * lead)
            + Z * (0.052 * amount + 0.061 * lift - bob),
        )
    for j in range(3):
        key(
            "Skirt fold." + str(j),
            Q(Z, 0.042 * stride + 0.03 * welcome - 0.032 * shock),
            Z * (0.061 * hide + 0.013 * stride**2),
        )


bake(rig, (88, 32, 44, 17, 60, 42), pose)
