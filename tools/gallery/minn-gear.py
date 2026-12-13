"""Run Blender -b -t 1 -P this_file -- minn-ash.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("87a3e9d314e0640776dc659f4674e5a7c0e289238ccc9e3421557966f8a383fd")
silk = material("Evening blue", (0.024, 0.046, 0.107))
velvet = material("Midnight", (0.014, 0.016, 0.034))
brass = material("Worn gilt", (0.346, 0.168, 0.054), 0.656, 0.366)
gilt = material("Gilt bead", (0.59, 0.361, 0.131), 0.63, 0.328)
silver = material("Grey metal", (0.138, 0.173, 0.219), 0.661, 0.37)
amber = material("Ferry light", (0.924, 0.324, 0.032), 0.261, 0.23)
white = material("Milk glass", (0.571, 0.608, 0.764), 0.217, 0.317)
iron = material("Burnt iron", (0.041, 0.033, 0.028), 0.647, 0.411)


def lamp(p, c, r):
    p.gem(c, X * r, F * r, Z * r * 1.384, amber, 8)
    for k in (-1, 1):
        h = c + Z * k * r
        p.ring(h, X * r * 0.957, F * r * 0.957, r * 0.154, brass, 19)
        p.gem(h + Z * k * r * 0.241, X * r, F * r, Z * r * 0.42, iron)
        p.bead(h + Z * k * r * 0.73, r * 0.237, gilt)
    for k in range(8):
        a = tau * k / 8
        d = X * sin(a) + F * cos(a)
        p.line(
            lambda t: c + Z * r * (2 * t - 1) + d * r * (0.963 + 0.209 * sin(pi * t)),
            r * 0.076,
            brass,
            7,
        )


p = Mount("lantern", "Head")
c = F * (-0.006) + Z * 2.153
band = p.crown(
    c,
    X * 0.151,
    F * 0.166,
    0.033,
    silk,
    silver,
    lambda u, v: (1 - 0.039 * v, v + 0.411 * cos(2 * tau * u)),
)
for j in range(18):
    h = band(j / 18, 0.51)
    p.bead(h, 0.0056, gilt)
for side in (-1, 1):
    h = band(side * 0.217, 0.412)
    p.ring(h - Z * 0.041, X * 0.013, F * 0.016, 0.004, gilt)
    p.bar(h - Z * 0.048, h, 0.004, brass)
    lamp(p, h - Z * 0.082, 0.019)
    for j in range(2):
        q = h - F * j * 0.016
        p.line(
            lambda t: q
            + X * side * 0.019 * sin(t * pi)
            + Z * t * (0.117 - 0.031 * j)
            - F * t * 0.021,
            0.0037,
            gilt,
        )
        p.gem(
            q + Z * (0.121 - 0.031 * j) - F * 0.021,
            X * 0.014,
            F * 0.013,
            Z * 0.026,
            white,
        )
p.done()
p = Mount("canopy", "Head")


def canopy(u, v):
    a = tau * u
    r, h = section(
        v,
        [
            (1.671, 0.003),
            (1.434, 0.021),
            (1, 0.069),
            (0.709, 0.117),
            (0.257, 0.154),
            (0.004, 0.157),
        ],
    )
    return (
        c
        + (X * 0.152 * sin(a) + F * 0.154 * cos(a)) * (r + 0.018 * sin(16 * a))
        + Z * (h + 0.012 * sin(8 * a) * (1 - v))
    )


p.grid(canopy, 96, 16, lambda u, v: silk if int(u * 16) % 2 == 0 else velvet, False)
for j in range(16):
    p.line(lambda t: canopy(j / 16, t), 0.0033, brass, 18)
    p.bead(canopy(j / 16, 0.078), 0.0061, gilt)
    if j in (3, 4, 5, 11, 12, 13):
        h = canopy(j / 16, 0.018)
        p.bar(h, h - Z * 0.047, 0.0034, brass)
        p.gem(h - Z * 0.061, X * 0.011, F * 0.011, Z * 0.024, amber)
p.rim(lambda t: canopy(t, 0.017), 0.004, gilt, 96)
p.gem(c + Z * 0.173, X * 0.026, F * 0.026, Z * 0.039, amber)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    normal = (X * side * 0.824 + F * 0.565).normalized()
    tangent = normal.cross(Z)
    p = Mount("hours", arm)
    q = a + X * side * 0.112 + Z * 0.047
    shelf = p.plate(q, X * 0.134, F * 0.172, Z * 0.087, velvet)
    p.rim(lambda t: shelf(t, 0.528), 0.005, gilt, 46)
    for j in range(11):
        t = (j - 5) / 25
        h = shelf(t if side > 0 else t + 0.5, 0.613)
        length = 0.123 + 0.043 * cos(j * 2.57)

        def ribbon(u, v):
            return (
                h
                + F * 0.033 * (u - 0.5)
                - Z * length * v
                + X * side * (0.044 * v + 0.013 * sin(pi * v * 1.5))
            )

        p.grid(ribbon, 6, 13, silk if j % 2 else velvet, False)
        p.line(lambda t: ribbon(0.117, t), 0.0019, silver, 13)
        p.bead(ribbon(0.5, 0.861), 0.0068, gilt)
    p.done()
    p = Mount("lamps", arm)
    q = a + X * side * 0.133 + Z * 0.031
    for i in range(2):
        plate = p.plate(
            q - Z * i * 0.061 + X * side * i * 0.027,
            X * 0.148,
            F * 0.183,
            Z * 0.102,
            silver if i else iron,
        )
        p.rim(lambda t: plate(t, 0.643), 0.0063, brass, 46)
    q += F * 0.176 + X * side * 0.026
    p.bar(q, q - F * 0.139, 0.032, iron)
    lamp(p, q, 0.038)
    p.done()
    p = Mount("cord", wrist)
    h, x, y, z = p.sleeve(b, d, 0.083, 0.141, 0.609, side, silk, silver)
    for i in (-1, 0, 1):
        f = h + x * i * 0.023
        p.line(
            lambda t: f + y * 0.041 * cos(pi * t) + z * 0.017 * sin(pi * t),
            0.0033,
            gilt,
            17,
            x,
        )
        p.gem(f - y * 0.047, x * 0.012, y * 0.019, z * 0.012, amber)
    p.done()
    p = Mount("lens", wrist)
    h, x, y, z = p.sleeve(b, d, 0.096, 0.191, 0.526, side, iron, brass)
    for j in range(3):
        r = 0.048 - 0.008 * j
        p.ring(h + z * 0.009 * j, x * r, y * r, 0.0061, gilt, 24)
    p.gem(h + z * 0.021, x * 0.031, y * 0.031, z * 0.013, amber, 12)
    for j in (-1, 1):
        p.flare(h + y * 0.069 * j, x * 0.014, y * 0.02, z * 0.009, silver, 4)
    p.done()
finish("minn-gear.glb")
