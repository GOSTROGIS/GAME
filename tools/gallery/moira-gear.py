"""Run Blender -b -t 1 -P this_file -- moira-quiet.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("97fadf4a7fcdebc61edc1c922aa12440c2da4b89ef4fa78eafeffb31e6474fb0")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

paper = material("Rag paper", (0.542, 0.444, 0.324))
ink = material("Iron gall", (0.018, 0.019, 0.021))
lilac = material("Bruised iris", (0.141, 0.103, 0.157))
brown = material("Oak gall", (0.189, 0.091, 0.044))


def vow(p, c, x, y, z, r, shade):
    p.gem(
        c,
        x * r * 0.361 + y * r * 0.682,
        x * r * 0.361 - y * r * 0.682,
        z * r * 0.069,
        paper,
        4,
    )
    for j in range(4):
        q = c + y * r * (0.368 - 0.113 * j) + z * r * 0.074
        p.bar(
            q - x * r * 0.213, q + x * r * (0.164 - 0.027 * (j % 3)), 0.019 * r, shade
        )
    p.gem(
        c - y * 0.249 * r + z * 0.081 * r,
        x * 0.142 * r,
        y * 0.142 * r,
        z * 0.05 * r,
        shade,
    )
    p.ring(
        c - y * 0.249 * r + z * 0.124 * r,
        x * 0.071 * r,
        y * 0.071 * r,
        0.016 * r,
        gold,
        12,
    )


def book(p, c, x, y, z, r, shade):
    p.gem(
        c,
        (x * 0.541 + y * 0.74) * r,
        (x * 0.541 - y * 0.74) * r,
        z * 0.161 * r,
        paper,
        4,
    )
    for j in (-1, 1):
        p.gem(
            c + z * j * 0.151 * r,
            (x * 0.59 + y * 0.791) * r,
            (x * 0.59 - y * 0.791) * r,
            z * 0.043 * r,
            shade,
            4,
        )
    p.bar(
        c - x * 0.524 * r - y * 0.729 * r,
        c - x * 0.524 * r + y * 0.729 * r,
        0.173 * r,
        shade,
    )
    for t in (-0.48, -0.261, 0.261, 0.48):
        p.ring(
            c - x * 0.524 * r + y * r * t,
            x * 0.173 * r,
            z * 0.169 * r,
            0.033 * r,
            gold,
            12,
        )
    vow(p, c + z * 0.21 * r, x, y, z, 0.692 * r, shade)
    for j in (1, 2):
        p.bar(
            c + y * 0.769 * r - x * 0.148 * r * j,
            c + y * 0.911 * r - x * 0.13 * r * j,
            0.031 * r,
            wool,
        )


def nib(p, c, x, y, z, r):
    p.gem(c, y * 0.812 * r, x * 0.258 * r, z * 0.113 * r, gold, 4)
    p.gem(c, x * 0.074 * r, y * 0.091 * r, z * 0.121 * r, ink)
    p.bar(c + z * 0.119 * r, c - y * 0.774 * r + z * 0.051 * r, 0.013 * r, ink)
    p.gem(c + y * 0.546 * r, x * 0.164 * r, z * 0.146 * r, y * 0.254 * r, leather)


q = F * 0.044 + Z * 2.052
for heavy in (False, True):
    p = Mount("vow" if heavy else "ink", "Head")
    band = p.crown(
        q,
        X * 0.121,
        F * 0.129,
        0.043 if heavy else 0.035,
        ink,
        steel,
        lambda u, v: (1 - 0.103 * v, v - 0.452 + 0.218 * cos(tau * u * 3)),
    )
    if heavy:
        for i, shade in enumerate((lilac, brown, ink)):
            u = 0.044 + (i - 1) * 0.074
            x = X * cos(u * tau) - F * sin(u * tau)
            z = F * cos(u * tau) + X * sin(u * tau)
            c = band(u, 0.511) + Z * 0.021 + z * 0.013
            vow(p, c, x, Z, z, 0.078, shade)
            p.bead(c + Z * 0.029 + z * 0.011, 0.006, gold)
    else:
        for i in range(24):
            u = i / 24
            p.bead(band(u, 0.516), 0.0063, lilac if i % 2 else paper)
        nib(p, band(0.061, 0.49) + F * 0.012, X, (Z + X * 0.63).normalized(), F, 0.051)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.042 + Z * 0.06
    for heavy in (False, True):
        p = Mount("stack" if heavy else "leaf", a)
        cap = p.plate(q, X * s * 0.148, F * 0.162, Z * 0.089, ink)
        for t in (0.362, 0.471, 0.619):
            p.line(lambda u: cap(u, t), 0.0031, gold if heavy else steel, 36)
        for i in range(9):
            u = i / 9
            x = F * cos(u * tau) - X * s * sin(u * tau)
            z = F * sin(u * tau) + X * s * cos(u * tau)
            c = cap(u, 0.61) + z * 0.012 - Z * 0.039
            shade = (lilac, brown, ink)[i % 3]
            if heavy:
                book(p, c, x, Z, z, 0.073, shade)
            else:
                for j in (-1, 1):
                    vow(p, c + x * j * 0.015 + z * j * 0.008, x, Z, z, 0.076, shade)
            p.bar(c + Z * 0.052, c + Z * 0.051 - z * 0.021, 0.0046, gold)
        p.done()
    for heavy in (False, True):
        p = Mount("seal" if heavy else "tip", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.082,
            0.099 if heavy else 0.071,
            0.672,
            s,
            lilac,
            gold,
        )
        if heavy:
            p.gem(c, x * 0.034, y * 0.039, z * 0.013, iron)
            for i in range(3):
                p.ring(
                    c + z * 0.014,
                    x * (0.018 + 0.009 * i),
                    y * (0.018 + 0.009 * i),
                    0.0023,
                    copper,
                    21,
                )
            p.gem(c + z * 0.023, x * 0.018, y * 0.023, z * 0.017, brown, 8)
            p.bead(c + z * 0.041, 0.0087, gold)
        else:
            for i in (-1, 0, 1):
                nib(p, c + x * 0.026 * i + z * 0.008, x, y, z, 0.041)
        p.done()

finish("moira-gear.glb")
