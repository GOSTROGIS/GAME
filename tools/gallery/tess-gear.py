"""Run Blender -b -t 1 -P this_file -- tess-fen.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("47cd28012d89098dd3c978704bd23530f66c7d84792edb45e575b5e48c9028a3")
gold = material("Bell bronze", (0.497, 0.283, 0.084), 0.819, 0.232)
silver = material("Widow silver", (0.364, 0.401, 0.392), 0.741, 0.289)
glass = material("Marsh amber", (0.419, 0.124, 0.018), 0.32, 0.21)
satin = material("Burial satin", (0.027, 0.016, 0.034), 0.322, 0.374)
jet = material("Jet beads", (0.012, 0.008, 0.013), 0.562, 0.187)
wood = material("Well willow", (0.14, 0.057, 0.026))
bone = material("Chalk dust", (0.571, 0.497, 0.384))
cream = material("Wing lining", (0.343, 0.247, 0.165))


def moth(p, c, x, y, z, r):
    for h in (-1, 1):
        for tier in range(2):

            def wing(u, v):
                along = v * (1.06 - 0.37 * tier)
                edge = (0.236 + 0.217 * v + 0.617 * sin(pi * v) ** 0.71) * (
                    0.91 + 0.09 * cos(7 * pi * v)
                )
                dx = 0.055 + 0.112 * sin(pi * u) * v + along * 0.911 - 0.106 * tier * v
                dy = (u - 0.52) * 0.88 * edge + v * (0.362 - 0.901 * tier)
                return c + r * (
                    x * h * dx + y * dy + z * (0.11 + 0.063 * sin(v * pi) + v * 0.137)
                )

            p.grid(wing, 9, 12, cream if tier else satin)
            for t in (0.18, 0.56, 0.843):
                p.line(lambda v: wing(t, v), 0.017 * r, gold, 12, z)
            p.line(lambda u: wing(u, 1), 0.023 * r, silver, 9, z)
            eye = wing(0.592, 0.727)
            p.gem(eye, x * r * 0.138, y * r * 0.171, z * r * 0.042, gold, 9)
            p.bead(eye + z * 0.04 * r, 0.079 * r, jet)
        p.line(
            lambda t: c
            + x * h * r * t * 0.321
            + y * r * (0.411 + t * 0.368)
            + z * 0.16 * r,
            0.019 * r,
            gold,
            9,
            z,
        )
    p.gem(c, x * 0.147 * r, y * 0.553 * r, z * 0.197 * r, silver, 11)
    p.bead(c + y * 0.401 * r, 0.162 * r, gold)


def toll(p, c, x, y, z, r):
    def shape(u, v):
        w, h = section(
            v,
            [
                (0.04, 0.944),
                (0.331, 0.833),
                (0.499, 0.431),
                (0.56, -0.103),
                (0.796, -0.547),
                (0.704, -0.633),
                (0.343, 0.103),
                (0.022, 0.121),
            ],
        )
        return c + r * (y * h + w * (x * cos(tau * u) + z * sin(tau * u)))

    p.grid(shape, 18, 15, gold)
    for t in (0.293, 0.56):
        p.line(lambda u: shape(u, t), 0.05 * r, jet, 19, y)
    p.bar(c + y * r * 0.19, c - y * 0.719 * r, 0.056 * r, jet)
    p.bead(c - y * r * 0.703, 0.163 * r, silver)
    p.ring(c + y * 0.988 * r, x * 0.157 * r, y * 0.209 * r, r * 0.057, silver, 14)


def coffin(p, c, x, y, z, r):
    sides = [
        (-0.333, 0.66),
        (0.333, 0.66),
        (0.52, 0.357),
        (0.328, -0.704),
        (-0.328, -0.704),
        (-0.52, 0.357),
        (-0.333, 0.66),
    ]

    def case(u, v):
        a, b = section(u, sides)
        w, h = section(
            v, [(0, -0.15), (1, -0.15), (1, 0.031), (0.846, 0.124), (0.01, 0.136)]
        )
        return c + r * (w * (x * a + y * b) + z * h)

    p.grid(case, 18, 8, wood)
    for v in (0.468, 0.722):
        p.line(lambda t: case(t, v), 0.027 * r, gold, 18, z)
    for a, b in sides[:-1]:
        p.bead(c + r * (x * a + y * b + z * 0.04), r * 0.048, silver)
    p.gem(
        c + z * r * 0.149,
        (x + y) * 0.225 * r,
        (x - y) * 0.225 * r,
        z * r * 0.046,
        jet,
        4,
    )
    p.gem(c + z * r * 0.193, y * r * 0.167, x * r * 0.139, z * r * 0.04, glass, 6)


q = F * 0.045 + Z * 2.055
for heavy in (False, True):
    p = Mount("bell" if heavy else "lace", "Head")
    loop = p.crown(
        q,
        X * 0.126,
        F * 0.131,
        0.042 if heavy else 0.032,
        satin,
        gold if heavy else silver,
        lambda u, v: (1 - 0.132 * v, v - 0.53 + 0.24 * sin(2 * tau * u)),
    )
    for j in range(18):
        u = j / 18
        x = X * cos(tau * u) - F * sin(tau * u)
        z = F * cos(tau * u) + X * sin(tau * u)
        at = loop(u, 0.467)
        p.bead(at, 0.007, jet if heavy else silver)
        if heavy and j % 3 == 0:
            base = at + z * 0.016
            p.bar(at, base, 0.004, silver)
            toll(p, base - Z * 0.019, x, Z, z, 0.024)
        elif not heavy:
            p.ring(at - Z * 0.009, x * 0.022, Z * 0.013, 0.0023, jet, 13)
    moth(p, loop(0.088, 0.662) + F * 0.013, X, Z, F, 0.043 if heavy else 0.034)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    q = joint(a) + X * 0.043 * s + Z * 0.073
    for heavy in (False, True):
        p = Mount("lid" if heavy else "moth", a)
        cap = p.plate(q, X * s * 0.157, F * 0.173, Z * 0.09, satin)
        for v in (0.379, 0.478, 0.71):
            p.line(lambda t: cap(t, v), 0.003, gold if heavy else silver, 46)
        for j in range(8):
            u = (j - 3.5) / 11
            x = F * cos(u * tau) - X * s * sin(u * tau)
            z = X * s * cos(u * tau) + F * sin(u * tau)
            c = cap(u, 0.643)
            p.bead(c, 0.009, gold)
            if heavy:
                coffin(p, c + z * 0.011 - Z * 0.034, x, Z, z, 0.084)
                p.bar(c - Z * 0.092, c - Z * 0.121, 0.003, gold)
                p.bead(c - Z * 0.118, 0.008, jet)
            elif j % 2:
                moth(p, c + z * 0.009 - Z * 0.022, x, Z, z, 0.072)
                p.bar(c, c + z * 0.019 - Z * 0.024, 0.005, silver)
            else:
                for k in (-1, 1):
                    p.line(
                        lambda t: c
                        + x * k * 0.03 * sin(pi * t)
                        - Z * 0.087 * t
                        + z * 0.017 * t,
                        0.004,
                        jet,
                        9,
                        x,
                    )
                p.bead(c - Z * 0.087 + z * 0.017, 0.009, silver)
        p.done()
    for heavy in (False, True):
        p = Mount("lock" if heavy else "cord", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint(hand),
            0.084,
            0.098 if heavy else 0.056,
            0.677,
            s,
            satin,
            silver,
        )
        if heavy:
            coffin(p, c + z * 0.007, x, y, z, 0.081)
        else:
            for h in (-1, 1):
                p.ring(c + x * h * 0.025, x * 0.028, y * 0.02, 0.005, cream, 13)
            p.gem(c, x * 0.019, y * 0.024, z * 0.011, bone, 6)
            p.bar(c - y * 0.011 + z * 0.01, c + y * 0.009 + z * 0.01, 0.002, jet)
        p.done()
finish("tess-gear.glb")
