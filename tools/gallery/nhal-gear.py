"""Run Blender -b -t 1 -P this_file -- gatewarden-nhal.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("02b26c60c00f6814688bfd0dc7265351b35f10061956762afd42592744e30a68")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
brass = material("Gate brass", (0.311, 0.177, 0.046), 0.766, 0.334)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

green = material("Gate patina", (0.069, 0.132, 0.114), 0.592, 0.379)
black = material("Doorway", (0.013, 0.017, 0.018), 0.478, 0.158)
rain = material("Roof rain", (0.164, 0.277, 0.326), 0.234, 0.118)
silver = material("Deep rain", (0.439, 0.564, 0.583), 0.69, 0.213)


def drop(p, c, x, y, z, r):
    def water(u, v):
        h, w = section(
            v,
            [
                (-0.69, 0.01),
                (-0.582, 0.266),
                (-0.359, 0.449),
                (-0.128, 0.416),
                (0.27, 0.195),
                (0.927, 0.012),
            ],
        )
        return c + r * (h * y + w * (x * cos(u * tau) + z * sin(u * tau)))

    p.grid(water, 11, 10, rain)
    p.gem(
        c + z * 0.399 * r - x * r * 0.126 - y * 0.223 * r,
        x * 0.061 * r,
        y * 0.164 * r,
        z * 0.051 * r,
        silver,
        6,
    )


def arch(p, c, x, y, z, r):
    for h in (-1, 1):

        def edge(t):
            return c + r * (
                x * h * (0.527 - 0.527 * t**3)
                + y * (t * 1.69 - 0.73)
                + z * 0.056 * sin(t * pi)
            )

        for j in (0, 1):
            p.line(
                lambda t: edge(t) + x * h * j * 0.124 * r - y * j * 0.116 * r,
                0.066 * r,
                gold if j else green,
                15,
                z,
            )
        for j in range(5):
            p.bead(edge(0.21 * j) + z * 0.037 * r, 0.051 * r, silver)
        p.bar(edge(0) - x * r * 0.139, edge(0) + x * r * 0.317 * h, 0.099 * r, iron)
    p.ring(c + y * 0.401 * r, x * r * 0.276, y * r * 0.276, 0.046 * r, green, 18)
    p.bar(c + y * 0.928 * r, c + y * 0.244 * r, 0.023 * r, brass)
    drop(p, c - y * 0.016 * r, x, y, z, 0.354 * r)


def lock(p, c, x, y, z, r):
    p.gem(c, (x + y) * 0.616 * r, (x - y) * 0.616 * r, z * 0.211 * r, green, 4)
    p.line(
        lambda u: c + r * (x * 0.39 * cos(pi * u) + y * (0.49 + 0.519 * sin(pi * u))),
        r * 0.085,
        silver,
        14,
        z,
    )
    p.gem(
        c + y * r * 0.096 + z * 0.209 * r,
        x * 0.194 * r,
        y * 0.191 * r,
        z * 0.057 * r,
        black,
    )
    p.gem(
        c - y * r * 0.141 + z * 0.219 * r,
        x * 0.082 * r,
        y * 0.161 * r,
        z * 0.041 * r,
        black,
        4,
    )
    for a in (-1, 1):
        for b in (-1, 1):
            p.bead(c + r * (x * a * 0.429 + y * b * 0.43 + z * 0.164), 0.057 * r, gold)


def basin(p, c, x, y, z, r):
    def cast(u, v):
        w, h = section(
            v,
            [
                (0.068, -0.479),
                (0.524, -0.39),
                (0.912, -0.018),
                (1, 0.211),
                (0.826, 0.238),
                (0.599, -0.144),
                (0.012, -0.164),
            ],
        )
        return c + r * (h * y + w * (x * cos(tau * u) + z * sin(tau * u)))

    p.grid(cast, 18, 12, green)
    p.line(lambda t: cast(t, 0.516), 0.051 * r, gold, 17, y)
    p.plate(c + y * 0.048 * r, x * 0.774 * r, z * 0.774 * r, y * 0.108 * r, rain, 21)
    p.ring(c + y * 0.144 * r, x * 0.432 * r, z * 0.432 * r, 0.028 * r, silver, 14)
    p.bead(c - y * r * 0.468, 0.168 * r, brass)


# Leave the hollow face and rain slit entirely open.
q = F * 0.028 + Z * 2.1
for heavy in (False, True):
    p = Mount("gate" if heavy else "rain", "Head")
    band = p.crown(
        q,
        X * 0.125,
        F * 0.14,
        0.051,
        green,
        brass,
        lambda u, v: (1 - 0.188 * v, v - 0.419 + 0.116 * cos(3 * tau * u)),
    )
    for j in range(12):
        u = j / 12
        d = X * sin(u * tau) + F * cos(u * tau)
        x = X * cos(u * tau) - F * sin(u * tau)
        at = band(u, 0.433)
        if heavy and not j % 2:
            p.bar(at, at + Z * 0.052, 0.0082, brass)
            arch(p, at + d * 0.014 + Z * 0.084, x, Z, d, 0.083)
        else:
            p.line(
                lambda t: at + Z * 0.085 * t - d * (0.051 * t * t), 0.0059, silver, 8, x
            )
            p.bead(at, 0.009, gold)
            drop(p, at + d * 0.009 - Z * 0.021, x, Z, d, 0.024)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.052 + Z * 0.067
    for heavy in (False, True):
        p = Mount("roof" if heavy else "tear", a)
        cap = p.plate(q, X * s * 0.148, F * 0.168, Z * 0.103, iron)
        for v in (0.437, 0.643):
            p.line(lambda t: cap(t, v), 0.0043, gold if heavy else copper, 31)
        if heavy:
            for i in range(4):
                radius = 0.186 - i * 0.036

                def tile(u, v):
                    d = X * cos(u * tau) + F * sin(u * tau)
                    return (
                        q
                        + d * (radius - 0.061 * v)
                        + Z * (i * 0.041 + 0.059 * v + 0.018 * sin(7 * u * tau))
                    )

                p.grid(tile, 56, 5, green)
                p.line(lambda t: tile(t, 0.031), 0.0042, brass, 51)
            p.gem(q + Z * 0.237, X * 0.026, F * 0.026, Z * 0.068, gold, 6)
        for j in range(7):
            t = j / 7
            x = X * s * sin(t * tau) - F * cos(t * tau)
            z = F * sin(t * tau) + X * s * cos(t * tau)
            c = cap(t, 0.643)
            if heavy:
                p.bar(c - Z * 0.059, c + Z * 0.009, 0.0041, brass)
                drop(p, c - Z * 0.072, x, Z, z, 0.031)
            else:
                p.bar(c, c + z * 0.029, 0.007, steel)
                basin(p, c + z * 0.038, x, Z, z, 0.049)
        p.done()
    for heavy in (False, True):
        p = Mount("ward" if heavy else "link", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.084,
            0.112 if heavy else 0.063,
            0.681,
            s,
            black,
            brass,
        )
        if heavy:
            lock(p, c + z * 0.008, x, y, z, 0.068)
        else:
            for j in range(7):
                a = (j - 3) * 0.219
                d = z * cos(a) + x * sin(a)
                t = x * cos(a) - z * sin(a)
                h = c - z * 0.081 + d * 0.089
                p.ring(h, t * 0.015, (d * (j % 2) + y) * 0.012, 0.0036, steel, 11)
                if j % 2 == 0:
                    p.gem(h + y * 0.016, t * 0.009, y * 0.021, d * 0.006, gold, 5)
        p.done()

finish("nhal-gear.glb")
