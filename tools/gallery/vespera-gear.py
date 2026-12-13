"""Run Blender -b -t 1 -P this_file -- saint-vespera.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("e77235475385360f57188eebee29c4ae1f1b33645ec6ab2c9f2f6a2642894145")
moon = material("Moonstone", (0.531, 0.512, 0.447), 0.321, 0.221)
gold = material("Mullions", (0.681, 0.428, 0.151), 0.762, 0.271)
brass = material("Old gold", (0.349, 0.167, 0.047), 0.726, 0.362)
lavender = material("Vespers", (0.121, 0.139, 0.271))
pearl = material("Pearl", (0.653, 0.641, 0.589))
black = material("Eclipse", (0.013, 0.011, 0.017), 0.478, 0.32)
jet = material("Black jet", (0.069, 0.041, 0.089), 0.558, 0.209)
rose = material("Rose glass", (0.34, 0.066, 0.03), 0.212, 0.171)


def arch(p, c, x, y, z, h):
    def boundary(t):
        w, r = section(
            t,
            [
                (-0.391, -0.513),
                (-0.391, 0.193),
                (-0.316, 0.413),
                (0, 0.684),
                (0.316, 0.413),
                (0.391, 0.193),
                (0.391, -0.513),
            ],
        )
        return c + h * (x * w + y * r)

    def door(u, v):
        return boundary(0.5 * u).lerp(boundary(1 - 0.5 * u), v)

    p.grid(door, 13, 6, black, False)
    p.line(boundary, 0.043 * h, gold, 24, z)
    p.bar(boundary(0), boundary(1), 0.039 * h, brass)
    p.line(lambda t: boundary(t).lerp(c, 0.179) + z * 0.003, 0.017 * h, brass, 19, z)
    p.bead(c + z * 0.002, 0.094 * h, rose)
    p.bar(c, c - y * 0.218 * h, 0.027 * h, gold)


def crescent(p, c, x, y, z, r):
    def horn(u, v):
        a = (v - 0.5) * 4.286
        w = r * (0.012 + 0.212 * sin(pi * v))
        d = x * cos(a) + y * sin(a)
        return c - d * r + z * w * cos(tau * u) + d * w * sin(tau * u)

    p.grid(horn, 11, 32, moon)
    p.line(lambda t: horn(0.024, t), 0.033 * r, gold, 33, z)
    p.gem(c + x * 0.074 * r, x * 0.296 * r, y * 0.296 * r, z * 0.127 * r, jet)
    p.bead(c + z * 0.136 * r, 0.091 * r, gold)


c = X * 0.003 + F * 0.001 + Z * 2.239
p = Mount("crescent", "Head")
band = p.crown(
    c,
    X * 0.151,
    F * 0.177,
    0.032,
    lavender,
    brass,
    lambda u, v: (1 + 0.021 * v, v + 0.091 * sin(u * tau * 5)),
)
crescent(p, band(0.026, 0.659) + F * 0.017, X, Z, F, 0.042)
for side in (-1, 1):
    q = band(0.223 * side, 0.41)
    for k in range(3):
        h = q + F * 0.019 * k
        p.line(
            lambda t: h
            - Z * t * (0.104 - 0.034 * cos(k))
            + X * side * 0.011 * sin(t * pi),
            0.0031,
            gold,
            16,
        )
        p.gem(h - Z * (0.108 - 0.034 * cos(k)), X * 0.009, F * 0.009, Z * 0.023, jet)
p.done()
p = Mount("doors", "Head")
band = p.crown(
    c,
    X * 0.156,
    F * 0.182,
    0.053,
    jet,
    brass,
    lambda u, v: (1 + 0.044 * v, v + 0.173 * cos(tau * u)),
)
for j in range(13):
    a = tau * j / 13
    n = X * sin(a) + F * cos(a)
    x = X * cos(a) - F * sin(a)
    h = band(j / 13, 0.833)
    arch(p, h + n * 0.014 + Z * 0.02, x, Z, n, 0.068)
    p.bead(h + Z * 0.077, 0.0095, pearl)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    q = a + X * side * 0.072 + Z * 0.069
    p = Mount("twilight", arm)
    edge = p.plate(q, X * 0.141, F * 0.146, Z * 0.084, lavender)
    for k in range(8):
        p.line(lambda t: edge(k / 8, 0.721 * t), 0.0034, moon)
    for i in range(12):
        y = edge(i / 12, 0.681)
        p.bead(y, 0.0089, gold)

        def loops(t):
            return y.lerp(edge((i + 1) / 12, 0.681), t) - Z * 0.059 * sin(pi * t)

        p.line(loops, 0.0028, brass, 17)
        p.bead(loops(0.5), 0.0082, jet)
    crescent(p, q + F * 0.157, X * side, Z, F, 0.049)
    p.done()
    p = Mount("chapel", arm)
    for k in range(3):
        h = q + X * side * 0.017 * k - Z * 0.042 * k
        plate = p.plate(h, X * 0.171, F * 0.154, Z * 0.127, black if k != 1 else jet)
        p.rim(lambda t: plate(t, 0.631), 0.0049, gold)
    for j in range(5):
        theta = (j - 2) * 0.402
        n = X * side * sin(theta) + F * cos(theta)
        x = F * sin(theta) - X * side * cos(theta)
        h = q + n * 0.174 - Z * 0.043
        arch(p, h, x, Z, n, 0.069)
        p.bar(h, h - n * 0.064, 0.008, brass)
    p.done()
    p = Mount("dusk", wrist)
    h, x, y, z = p.sleeve(b, d, 0.076, 0.113, 0.621, side, lavender, moon)
    for j in range(2):
        p.line(
            lambda t: h
            + x * 0.058 * (2 * t - 1)
            + y * 0.019 * cos(pi * 2 * t + j * pi)
            - z * 0.021 * (2 * t - 1) ** 2,
            0.0031,
            gold,
            17,
            z,
        )
    p.gem(h + z * 0.009, x * 0.013, y * 0.02, z * 0.009, jet)
    p.done()
    p = Mount("lock", wrist)
    h, x, y, z = p.sleeve(b, d, 0.083, 0.182, 0.511, side, black, gold)
    arch(p, h + z * 0.012, x, y, z, 0.084)
    for j in (-1, 1):
        p.bar(
            h + x * 0.043 * j - y * 0.069 - z * 0.008,
            h + x * 0.043 * j + y * 0.069 - z * 0.008,
            0.004,
            brass,
        )
    p.done()
finish("vespera-gear.glb")
