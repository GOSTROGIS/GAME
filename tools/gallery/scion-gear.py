"""Run Blender -b -t 1 -P this_file -- oathless-scion.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material

actor("f4719ca3b10186ce9a0255c7e63518a854239e7e2b15e374cb56900e56a932d6")
gold = material("Tarnished gilt", (0.393, 0.214, 0.076), 0.67, 0.33)
iron = material("Ash iron", (0.047, 0.039, 0.059), 0.61, 0.449)
velvet = material("Mulberry velvet", (0.133, 0.013, 0.046))
wine = material("Garnet", (0.389, 0.011, 0.022), 0.234, 0.154)
silver = material("Mercury", (0.37, 0.363, 0.383), 0.73, 0.321)
plum = material("Fig silk", (0.237, 0.039, 0.088), 0.036, 0.41)
bone = material("Horn", (0.349, 0.251, 0.169), 0.259, 0.57)
c = Z * 1.857 + F * 0.036


def sun(c, x, y, z, r):
    p.flare(c, x * r, y * r, z * 0.004, gold, 9)
    p.ring(c + z * 0.003, x * r * 0.478, y * r * 0.478, 0.0027, silver)
    p.gem(c + z * 0.006, x * r * 0.344, y * r * 0.344, z * 0.006, wine)


# A mourning ribbon carries a tiny enamelled star beneath a pair
# of folded streamers, one longer to fall over the right temple.
p = Mount("vowband", "Head")
band = p.crown(
    c,
    X * 0.101,
    F * 0.104,
    0.033,
    velvet,
    gold,
    lambda u, v: (
        1 - 0.038 * v + 0.027 * sin(24 * u + 7 * v),
        v + 0.17 * cos(4 * pi * u),
    ),
)
for j in range(23):
    p.bead(band(j / 23, 0.441), 0.0036, plum)
sun(band(0, 0.38) + F * 0.002, X, Z, F, 0.024)
for i in (-1, 1):
    start = band(0.207, 0.51)

    def ribbon(u, v):
        return (
            start
            + X * (0.019 * v + 0.007 * sin(11 * v))
            + Y * (u * 0.021 + i * 0.016 * v + 0.011 * sin(v * 4))
            - Z * ((0.169 + i * 0.039) * v + 0.014 * u * v)
        )

    p.grid(ribbon, 5, 21, plum if i < 0 else velvet, False)
    p.line(lambda t: ribbon(0.19, t), 0.0018, gold, 21, X)
p.done()
p = Mount("exile", "Head")
rim = p.crown(
    c - Z * 0.011,
    X * 0.104,
    F * 0.107,
    0.046,
    iron,
    gold,
    lambda u, v: (1 + 0.013 * sin(24 * tau * u), v + 0.11 * cos(12 * tau * u)),
)
for j in range(12):
    a = j * tau / 12
    out = X * sin(a) + F * cos(a)
    x = X * cos(a) - F * sin(a)
    root = rim(j / 12, 0.669)
    h = [0.089, 0.061, 0.071, 0.043, 0.054, 0.034][min(5, min(j, 12 - j))]
    p.gem(root + Z * h * 0.369, x * 0.025, out * 0.009, Z * h * 0.641, silver, 6)
    p.bar(root, root + Z * h, 0.003, gold)
    p.bead(root + Z * h, 0.0055, wine)
    sun(root + out * 0.008, x, Z, out, 0.019 if j else 0.027)
p.done()
for i in (-1, 1):
    arm = f"Arm.{i}"
    wrist = f"Forearm.{i}"
    a, b, d = map(joint, (arm, wrist, f"Hand.{i}"))
    p = Mount("braids", arm)

    foundation = p.plate(
        a + X * i * 0.061 + F * 0.044 - Z * 0.018,
        X * i * 0.086 - Z * 0.051,
        F * 0.099,
        Z * 0.066 + X * i * 0.015,
        velvet,
    )
    p.rim(lambda t: foundation(t, 0.67), 0.0028, gold)

    def braid(u, j):
        return (
            a
            + X * i * (0.049 + 0.09 * u)
            + F * (0.148 - 0.067 * u - 0.009 * j)
            + Z * (0.001 - 0.119 * u + 0.013 * j - 0.041 * sin(u * pi))
        )

    for j in range(4):
        p.line(lambda t: braid(t, j), 0.0078, plum if j % 2 else velvet, 21)
        p.line(lambda t: braid(t, j) + F * 0.007, 0.0019, gold, 21)
        p.bar(braid(0, j), a, 0.0082, velvet)
    for j in range(11):
        h = braid(j / 10, 0)
        end = h - Z * (0.039 + 0.039 * j / 10)
        p.bar(h, end, 0.0021, gold)
        p.gem(end, X * 0.006, Y * 0.006, Z * 0.012, wine)
    sun(braid(0.183, 2) + F * 0.013, X, Z, F, 0.037)
    p.done()
    p = Mount("eclipse", arm)
    for k in range(3):
        center = a + X * i * (0.059 + 0.031 * k) + F * 0.034 - Z * (0.039 * k)
        x = X * i * (0.122 - 0.023 * k) - Z * 0.038
        y = F * (0.141 - 0.016 * k)
        z = Z * (0.079 - 0.014 * k) + X * i * 0.031
        plate = p.plate(center, x, y, z, iron)
        for v in (0.442, 0.763):
            p.rim(lambda t: plate(t, v), 0.0041, silver)
        for j in range(14):
            p.bead(plate(j / 14, 0.61), 0.0053, gold)
        p.gem(center + z, x * 0.23, y * 0.14, z * 0.117, gold)
    sun(a + X * i * 0.124 + F * 0.163 - Z * 0.034, X, Z, F, 0.039)
    p.done()
    p = Mount("relic", wrist)
    q, x, y, z = p.sleeve(b, d, 0.054, 0.089, 0.382, i, velvet, gold)
    for j in (-1, 1):
        p.ring(q + y * 0.029 * j, x * 0.017, y * 0.011, 0.0026, silver)
    sun(q + z * 0.003, x, y, z, 0.023)
    p.done()
    p = Mount("crest", wrist)
    q, x, y, z = p.sleeve(b, d, 0.069, 0.123, 0.53, i, iron, silver)
    p.gem(q, x * 0.049, y * 0.079, z * 0.014, gold, 6)
    p.gem(q + z * 0.006, x * 0.043, y * 0.073, z * 0.016, iron, 6)
    sun(q + z * 0.022, x, y, z, 0.032)
    for j in (-1, 1):
        p.bead(q + z * 0.015 + y * 0.048 * j, 0.0061, wine)
    p.done()
finish("scion-gear.glb")
