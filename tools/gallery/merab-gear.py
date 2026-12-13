"""Run Blender -b -t 1 -P this_file -- mera-bolt.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("3de3dca802b971e917bf750f3234c17aa6d93edf566419a67e6b5e288bcccb93")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

pitch = material("Black pitch", (0.017, 0.014, 0.012))
fibre = material("Greased hemp", (0.249, 0.143, 0.061))


def hexnut(p, c, x, y, z, r):
    def shape(u, v):
        k, h = section(
            v,
            [
                (0.432, -0.281),
                (0.889, -0.281),
                (1, -0.154),
                (1, 0.187),
                (0.87, 0.297),
                (0.432, 0.297),
                (0.432, -0.283),
            ],
        )
        return c + r * (z * h + k * (x * cos(u * tau) + y * sin(u * tau)))

    p.grid(shape, 6, 12, gold)
    p.ring(c + z * r * 0.151, x * r * 0.345, y * r * 0.345, 0.062 * r, coal, 13)


def chain(p, a, b, n, x, r):
    axis = (b - a).normalized()
    z = axis.cross(x).normalized()
    for i in range(n):
        t = (i + 0.5) / n
        p.ring(
            a.lerp(b, t),
            axis * r * 0.747,
            (x if i % 2 else z) * r * 0.381,
            0.137 * r,
            steel if i % 3 else copper,
            11,
        )


def winch(p, c, x, y, z, r, n):
    p.gem(c, x * r * 0.817, y * r * 0.817, z * r * 0.242, iron, 16)
    p.ring(c, x * r * 0.95, y * r * 0.95, 0.141 * r, fibre if n == 0 else gold, 21)
    for i in range(n):
        d = x * cos(tau * i / n) + y * sin(tau * i / n)
        k = d.cross(z)
        p.gem(
            c + d * r * 1.03,
            k * r * 0.156 + d * r * 0.068,
            d * r * 0.21,
            z * r * 0.162,
            steel,
            5,
        )
    for h in (-1, 1):
        p.ring(c + z * h * r * 0.293, x * 0.78 * r, y * 0.78 * r, r * 0.062, copper, 21)
        p.gem(
            c + z * h * r * 0.373, x * 0.253 * r, y * 0.97 * r, z * 0.096 * r, steel, 8
        )
    hexnut(p, c + z * r * 0.477, x, y, z, 0.318 * r)


q = F * 0.045 + Z * 2.046
for heavy in (False, True):
    p = Mount("plumb" if heavy else "clasp", "Head")
    band = p.crown(
        q,
        X * 0.109,
        F * 0.116,
        0.042 if heavy else 0.031,
        pitch,
        copper,
        lambda u, v: (1 - 0.099 * v, v - 0.51 + 0.213 * sin(2 * tau * u)),
    )
    for j in range(14):
        u = (j + 0.5) / 14
        x = X * cos(u * tau) - F * sin(u * tau)
        z = F * cos(u * tau) + X * sin(u * tau)
        c = band(u, 0.391)
        if j in (3, 10) and heavy:
            root = c + z * 0.029
            p.bar(c, root, 0.006, steel)
            chain(p, root, root - Z * 0.084, 6, x, 0.014)
            p.gem(root - Z * 0.103, x * 0.014, z * 0.014, Z * 0.027, gold, 7)
            p.ring(root - Z * 0.105, x * 0.014, z * 0.014, 0.0026, iron, 14)
        elif heavy:
            p.gem(c, x * 0.016, Z * 0.02, z * 0.007, steel, 5)
        else:
            hexnut(p, c + z * 0.004, x, Z, z, 0.011)
    root = band(0.037, 0.487) + F * 0.009
    p.bar(root - X * 0.039, root + X * 0.039, 0.0041, gold)
    for h in (-1, 1):
        a = root + X * 0.019 * h
        p.gem(a, X * 0.007, Z * 0.024, F * 0.011, steel, 5)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.041 + Z * 0.055
    for heavy in (False, True):
        p = Mount("block" if heavy else "lines", a)
        cap = p.plate(q, X * 0.141 * s, F * 0.147, Z * 0.083, leather)
        for v in (0.322, 0.673):
            p.line(lambda t: cap(t, v), 0.0041, copper, 34)
        for j in range(8):
            u = j / 8
            x = F * cos(tau * u) - X * s * sin(tau * u)
            z = F * sin(tau * u) + X * s * cos(tau * u)
            c = cap(u, 0.621)
            if heavy:
                p.bar(c, c + z * 0.021 - Z * 0.037, 0.014, iron)
                winch(p, c + z * 0.021 - Z * 0.037, x, Z, z, 0.044, 0)
                p.ring(
                    c - Z * 0.088 + z * 0.036, x * 0.014, Z * 0.021, 0.0034, steel, 12
                )
            else:
                hexnut(p, c, x, Z, z, 0.018)
                d = cap(u + 0.125, 0.621)
                low = (c + d) * 0.5 - Z * 0.055 + (x * 0.37 + z * 0.91) * 0.024
                chain(p, c, low, 5, z, 0.016)
                chain(p, d, low, 5, z, 0.016)
                p.bead(low, 0.008, copper)
        p.done()
    for heavy in (False, True):
        p = Mount("pawl" if heavy else "nuts", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.083,
            0.112 if heavy else 0.061,
            0.684,
            s,
            leather,
            iron,
        )
        if heavy:
            winch(p, c + z * 0.02, x, y, z, 0.043, 12)
            p.bar(
                c - x * 0.032 + y * 0.014 + z * 0.023,
                c - x * 0.064 - y * 0.042 + z * 0.01,
                0.008,
                gold,
            )
        else:
            for j in (-1, 0, 1):
                hexnut(
                    p, c + x * j * 0.033 + z * (0.007 - 0.005 * abs(j)), x, y, z, 0.017
                )
        p.done()

finish("merab-gear.glb")
