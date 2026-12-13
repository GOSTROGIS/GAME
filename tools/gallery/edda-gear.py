"""Run Blender -b -t 1 -P this_file -- edda-quill.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("d64b3624b45c73ce9ecabc5848822d64e4bff3d26bceba987252ea069b0fdf07")
iron = material("Bell metal", (0.122, 0.084, 0.063), 0.726, 0.31)
black = material("Scorched rim", (0.019, 0.016, 0.023), 0.511, 0.427)
gold = material("Polished stamp", (0.656, 0.303, 0.066), 0.748, 0.271)
green = material("Patina", (0.046, 0.193, 0.161), 0.423, 0.461)
brass = material("Untarnished", (0.377, 0.218, 0.083), 0.647, 0.286)
tin = material("Solder", (0.494, 0.464, 0.416), 0.716, 0.234)
red = material("Furnace", (0.287, 0.029, 0.016), 0.347, 0.239)
x = X * 0.875 + F * 0.484
n = F * 0.875 - X * 0.484


def stamp(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.012, brass, 10)
    p.ring(c + z * 0.013, x * r * 0.814, y * r * 0.814, 0.0027, tin)
    # Two crossed strokes, a tally to identify the mould in the bell yard.
    for s in (-1, 1):
        p.bar(
            c + x * r * s * 0.47 + y * r * 0.417 + z * 0.014,
            c - x * r * s * 0.471 - y * r * 0.417 + z * 0.014,
            0.0034,
            black,
        )
    p.bead(c + z * 0.015, 0.0063, red)


def bell(p, c, x, y, z, r, m):
    def shape(u, v):
        d, h = section(
            v,
            [
                (0.01, 1.32),
                (0.433, 1.111),
                (0.67, 0.853),
                (0.74, -0.157),
                (1, -0.736),
                (0.83, -0.749),
                (0.563, -0.133),
                (0.41, 0.641),
                (0.01, 0.864),
            ],
        )
        return c + z * r * h + r * d * (x * cos(tau * u) + y * sin(tau * u))

    p.grid(shape, 19, 16, m)
    p.ring(c - z * r * 0.619, x * r * 0.941, y * r * 0.941, r * 0.087, gold, 19)
    p.ring(c + z * r * 0.97, x * r * 0.567, y * r * 0.567, r * 0.071, tin, 16)
    p.bar(c + z * r * 0.864, c - z * r * 0.732, r * 0.091, iron)
    p.bead(c - z * r * 0.816, r * 0.232, gold)


c = Z * 2.071 + F * 0.002
p = Mount("wire", "Head")
for s in (-1, 1):

    def coil(t):
        r = 0.132 + 0.006 * s * cos(27 * tau * t)
        return (
            c
            + r * (x * sin(t * tau) + n * cos(t * tau))
            + Z * (0.009 * s * sin(27 * tau * t) + 0.017 * cos(tau * t))
        )

    p.line(coil, 0.0071, tin if s == 1 else brass, 186)
stamp(p, c + n * 0.137 + Z * 0.015, x, Z, n, 0.024)
p.done()
p = Mount("foundry", "Head")
edge = p.crown(
    c,
    x * 0.137,
    n * 0.138,
    0.068,
    black,
    brass,
    lambda u, v: (1 - 0.123 * v, v - 0.297 + 0.081 * cos(tau * 5 * u)),
)
for j in range(12):
    a = tau * j / 12
    h = edge(j / 12, 0.504)
    normal = x * sin(a) + n * cos(a)
    if j % 3 == 0:
        bell(p, h + normal * 0.023, Z.cross(normal), normal, Z, 0.03, green)
    else:
        p.gem(h, Z.cross(normal) * 0.017, Z * 0.024, normal * 0.013, gold, 4)
p.done()
for sign in (-1, 1):
    arm = "Arm." + str(sign)
    w = "Forearm." + str(sign)
    q = joint(arm) + x * sign * 0.068 + Z * 0.019 + n * 0.011
    b, d = joint(w), joint("Hand." + str(sign))
    p = Mount("patina", arm)
    top = p.plate(q, x * 0.163, n * 0.169, Z * 0.118, iron)
    p.rim(lambda t: top(t, 0.661), 0.0053, gold)
    for j in range(14):
        a = j * tau / 14
        normal = x * cos(a) + n * sin(a)
        h = top(j / 14, 0.594)
        p.gem(h, Z.cross(normal) * 0.041, Z * 0.056, normal * 0.019, green, 6)
        p.bead(h + normal * 0.018 + Z * 0.017, 0.0063, gold)
    p.done()
    p = Mount("mould", arm)
    top = p.plate(q, x * 0.171, n * 0.178, Z * 0.131, black)
    for v in (0.366, 0.684):
        p.rim(lambda t: top(t, v), 0.0069, tin)
    for j in range(7):
        a = tau * j / 7
        h = top(j / 7, 0.564)
        normal = x * cos(a) + n * sin(a)
        bell(p, h + normal * 0.022, Z.cross(normal), normal, Z, 0.044, iron)
    p.done()
    # Keep the stamp on the outer flank so the shell can pass inside both fists.
    for item, r, length, t, metal in [
        ("stamp", 0.081, 0.081, 0.736, green),
        ("anvil", 0.085, 0.141, 0.65, black),
    ]:
        p = Mount(item, w)
        p.sleeve(b, d, r, length, t, sign, metal, brass)
        along = (d - b).normalized()
        outside = Z.cross(along).normalized() * sign
        up = outside.cross(along) * sign
        h = b.lerp(d, t) + outside * r * 0.956
        if item == "stamp":
            stamp(p, h, along, up, outside, 0.039)
        else:
            p.gem(h, along * 0.079, up * 0.058, outside * 0.018, iron, 8)
            for s in (-1, 1):
                for k in (-1, 1):
                    p.bead(
                        h + along * s * 0.049 + up * k * 0.024 + outside * 0.016,
                        0.0085,
                        tin,
                    )
            stamp(p, h + outside * 0.019, along, up, outside, 0.031)
        p.done()
finish("edda-gear.glb")
