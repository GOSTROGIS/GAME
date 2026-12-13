"""Run Blender -b -t 1 -P this_file -- seln-clause.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("3bdb3852e88a6570d063f7e03528298f8372adfc215599625272b46599ee7ad6")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

bone = material("Archival horn", (0.534, 0.431, 0.313))
ink = material("Court seal", (0.201, 0.031, 0.023))
slate = material("Sealing slate", (0.025, 0.022, 0.019))
red = material("Erased word", (0.391, 0.073, 0.036))


def clause(p, c, x, y, z, r):
    p.gem(
        c,
        (x * 0.29 + y * 0.681) * r,
        (x * 0.29 - y * 0.681) * r,
        z * 0.091 * r,
        bone,
        4,
    )
    p.bar(
        c + y * r * 0.494 - x * 0.179 * r + z * 0.089 * r,
        c + y * r * 0.494 + x * 0.177 * r + z * 0.089 * r,
        0.031 * r,
        iron,
    )
    p.ring(
        c - y * r * 0.488 + z * 0.089 * r,
        x * 0.064 * r,
        y * 0.067 * r,
        0.019 * r,
        gold,
        11,
    )
    p.bead(c + z * r * 0.117 + y * r * 0.567, 0.058 * r, ink)


def frame(p, c, x, y, z, r):
    for i in (-1, 1):
        q = c + x * 0.461 * r * i
        p.bar(q - y * 0.592 * r, q + y * 0.648 * r, 0.063 * r, steel)
        p.bar(
            q + y * 0.648 * r, q + y * 0.648 * r - x * 0.181 * r * i, 0.072 * r, copper
        )
        p.bead(q - y * 0.597 * r, 0.098 * r, gold)
    p.bar(
        c - x * 0.477 * r - y * 0.591 * r,
        c + x * 0.477 * r - y * 0.591 * r,
        0.072 * r,
        copper,
    )


def box(p, c, x, y, z, r):
    p.gem(
        c,
        (x * 0.546 + y * 0.699) * r,
        (x * 0.546 - y * 0.699) * r,
        z * 0.207 * r,
        ink,
        4,
    )
    for j in (-1, 1):
        q = c + x * j * 0.337 * r + z * 0.184 * r
        p.bar(q - y * 0.599 * r, q + y * 0.599 * r, 0.039 * r, gold)
        p.bead(q + y * 0.251 * r, 0.069 * r, steel)
    p.bar(
        c + y * 0.279 * r + z * 0.204 * r - x * 0.511 * r,
        c + y * 0.279 * r + z * 0.204 * r + x * 0.511 * r,
        0.041 * r,
        leather,
    )
    clause(p, c + z * 0.235 * r, x, y, z, 0.598 * r)


q = F * 0.044 + Z * 2.048
for heavy in (False, True):
    p = Mount("bind" if heavy else "blank", "Head")
    band = p.crown(
        q,
        X * 0.117,
        F * 0.13,
        0.046 if heavy else 0.032,
        slate if heavy else wool,
        steel,
        lambda u, v: (1 - 0.116 * v, v - 0.442 + 0.111 * cos(3 * tau * u)),
    )
    for j in range(12):
        u = j / 12 + 0.034
        x = X * cos(u * tau) - F * sin(u * tau)
        z = F * cos(u * tau) + X * sin(u * tau)
        c = band(u, 0.513) + z * 0.006
        if heavy:
            frame(p, c + Z * 0.021, x, Z, z, 0.061)
            p.gem(c + z * 0.004, x * 0.018, Z * 0.011, z * 0.01, ink)
        else:
            clause(p, c, x, Z, z, 0.032)
            p.bar(c - Z * 0.014 - x * 0.023, c - Z * 0.014 + x * 0.023, 0.0026, gold)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.043 + Z * 0.059
    for heavy in (False, True):
        p = Mount("rack" if heavy else "line", a)
        cap = p.plate(q, X * s * 0.153, F * 0.164, Z * 0.089, slate)
        for t in (0.355, 0.614):
            p.line(lambda u: cap(u, t), 0.0041, steel, 36)
        for i in range(8):
            u = i / 8
            x = F * cos(u * tau) - X * s * sin(u * tau)
            z = F * sin(u * tau) + X * s * cos(u * tau)
            c = cap(u, 0.599) + z * 0.01
            if heavy:
                frame(p, c - Z * 0.034, x, Z, z, 0.099)
                p.bar(c - x * 0.051, c + x * 0.051, 0.006, iron)
                for j in (-1, 1):
                    clause(p, c - Z * 0.046 + x * 0.019 * j + z * 0.009, x, Z, z, 0.057)
            else:
                for j in range(3):
                    p.line(
                        lambda t: cap(u + 0.125 * t, 0.581)
                        - Z * (0.019 + 0.024 * j) * sin(t * pi)
                        + z * 0.011,
                        0.0036,
                        ink if j % 2 else copper,
                        14,
                        z,
                    )
                p.bead(c, 0.011, gold)
        p.done()
    for heavy in (False, True):
        p = Mount("case" if heavy else "rub", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.082,
            0.105 if heavy else 0.069,
            0.674,
            s,
            leather,
            steel,
        )
        if heavy:
            box(p, c + z * 0.019, x, y, z, 0.074)
        else:
            p.gem(c, x * 0.032 + y * 0.023, x * 0.032 - y * 0.023, z * 0.015, ink, 4)
            for j in (-1, 0, 1):
                p.bar(
                    c + x * j * 0.016 - y * 0.02 + z * 0.011,
                    c + x * j * 0.016 + y * 0.02 + z * 0.011,
                    0.005,
                    bone,
                )
        p.done()

finish("seln-gear.glb")
