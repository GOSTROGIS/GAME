"""Run Blender -b -t 1 -P this_file -- olan-vey.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("9400c002489b53e31b730fdf800278910d23d33e0f1501d2d95629b15c9704e3")
bronze = material("Hammered pans", (0.41, 0.208, 0.071), 0.765, 0.357)
tin = material("White brass", (0.641, 0.478, 0.293), 0.737, 0.286)
onyx = material("Touchstone", (0.032, 0.033, 0.042), 0.188, 0.258)
red = material("Assayer's wax", (0.323, 0.019, 0.021), 0.147, 0.361)
cord = material("Dyed flax", (0.119, 0.036, 0.014))
green = material("Malachite", (0.037, 0.221, 0.186), 0.283, 0.173)


# Counterweights are flat on the base, with a narrower neck beneath the loop.
def weight(p, c, x, y, z, r, mat):
    def shape(u, v):
        width, h = section(
            v,
            [
                (0.008, -1),
                (0.951, -1),
                (1, -0.899),
                (0.884, 0.115),
                (0.374, 0.497),
                (0.515, 0.837),
                (0.431, 0.946),
                (0.004, 0.947),
            ],
        )
        return c + r * ((x * cos(tau * u) + y * sin(tau * u)) * width + z * h)

    p.grid(shape, 10, 7, mat)
    p.ring(c - 0.789 * r * z, 0.975 * r * x, 0.975 * r * y, 0.097 * r, tin, 10)
    p.ring(c + 0.97 * r * z, 0.377 * r * x, 0.424 * r * z, 0.102 * r, bronze, 10)


q = F * 0.017 + Z * 2.122
p = Mount("plumb", "Head")


def chain(t):
    return (
        q
        + X * 0.139 * sin(t * tau)
        + F * 0.132 * cos(t * tau)
        - Z * 0.036 * cos(t * 3 * tau) ** 4
    )


p.line(chain, 0.004, bronze, 96)
for i in range(36):
    c = chain(i / 36)
    p.bead(c, 0.007 if i % 3 else 0.01, green if i % 3 == 0 else tin)
weight(p, chain(0) + F * 0.007 - 0.021 * Z, X, F, Z, 0.015, bronze)
p.done()
p = Mount("assay", "Head")
shape = p.crown(
    q,
    X * 0.141,
    F * 0.139,
    0.084,
    onyx,
    tin,
    lambda u, v: (
        1 - 0.096 * v,
        v * (0.661 + 0.338 * cos(u * tau * 8) ** 4) - 0.467 + 0.114 * cos(u * tau),
    ),
)
for i in range(16):
    u = i / 16
    x = X * cos(tau * u) - F * sin(tau * u)
    y = X * sin(tau * u) + F * cos(tau * u)
    a = shape(u, 0.494)
    if i % 2:
        for j in range(-2, 3):
            p.bar(
                a + x * (0.008 * j) - Z * 0.017,
                a + x * (0.008 * j) + Z * (0.01 if j == 0 else 0.001),
                0.002,
                tin,
            )
    else:
        p.gem(a + y * 0.009, x * 0.024, Z * 0.03, y * 0.019, bronze)
        p.gem(a + y * 0.023, x * 0.013, Z * 0.019, y * 0.009, green, 4)
p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * s * 0.051 + F * 0.014 + Z * 0.035
    r = 0.16 if s < 0 else 0.144
    for heavy in (False, True):
        p = Mount("pans" if heavy else "strings", a)
        shape = p.plate(q, X * s * r, F * r, Z * 0.096, bronze if heavy else cord)
        p.line(lambda u: shape(u, 0.715), 0.006, tin, 42)
        for j in range(2 if heavy else 4):
            p.line(
                lambda u: shape(
                    u, 0.27 + 0.091 * j + 0.043 * sin(6 * tau * u + j * pi)
                ),
                0.004,
                onyx if heavy else tin,
                84,
            )
        for i in range(-2, 3):
            u = i / 6
            x = X * s * cos(u * tau) + F * sin(u * tau)
            y = F * cos(u * tau) - X * s * sin(u * tau)
            pos = shape(u, 0.678)
            if heavy:
                pan = pos + x * 0.029 - Z * 0.112
                for j in (-1, 1):
                    p.bar(pos, pan + y * 0.056 * j, 0.003, tin)
                p.ring(pan, y * 0.055, x * 0.055, 0.004, tin, 18)
                p.grid(
                    lambda u, v: pan
                    + (x * cos(tau * u) + y * sin(tau * u)) * 0.056 * v
                    - Z * 0.027 * (1 - v * v),
                    18,
                    4,
                    bronze,
                )
                weight(p, pan - Z * 0.002, y, x, Z, 0.021, onyx)
            else:
                p.line(
                    lambda t: shape(u + t / 6, 0.697)
                    + x * 0.006
                    - Z * 0.081 * sin(pi * t),
                    0.003,
                    tin,
                )
                weight(p, pos + x * 0.013 - Z * 0.021, y, x, Z, 0.021, bronze)
        p.done()
    for heavy in (False, True):
        p = Mount("stone" if heavy else "scruple", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.078,
            0.105 if heavy else 0.064,
            0.681,
            s,
            onyx if heavy else cord,
            tin,
        )
        if heavy:
            weight(p, at + z * 0.031, x, y, z, 0.037, onyx)
            p.gem(at + z * 0.068, x * 0.016, y * 0.016, z * 0.008, red)
        else:
            for j in (-1, 0, 1):
                weight(
                    p,
                    at + z * (0.015 - 0.008 * abs(j)) + x * 0.032 * j,
                    x,
                    y,
                    z,
                    0.015,
                    bronze,
                )
        p.done()
finish("olan-gear.glb")
