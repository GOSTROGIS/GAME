"""Run Blender -b -t 1 -P this_file -- nabroth.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("24ef855bab38f1613a8d0dee032445d103531446a5324ea14fc42ab8cbe6f65e")
# Keep all six saved item IDs from the travelling outfit.
gilt = material("Lost fares", (0.601, 0.364, 0.112), 0.804, 0.232)
oak = material("Stained oak", (0.12, 0.047, 0.022))
silt = material("Tar", (0.026, 0.013, 0.013), 0.238, 0.386)
rope = material("Ferry rope", (0.399, 0.271, 0.157))
sage = material("Salt verdigris", (0.068, 0.134, 0.091), 0.764, 0.42)
rush = material("Oak leaf", (0.179, 0.211, 0.056))
iron = material("Chain iron", (0.091, 0.093, 0.083), 0.68, 0.361)
hide = material("Coin purses", (0.118, 0.027, 0.016))


def acorn(p, c, x, y, z, r):
    p.gem(c, x * 0.529 * r, y * 0.733 * r, z * 0.531 * r, oak, 11)
    p.gem(c + y * r * 0.39, x * 0.628 * r, y * 0.431 * r, z * 0.627 * r, gilt, 12)
    p.ring(c + y * r * 0.266, x * 0.611 * r, z * 0.613 * r, r * 0.067, sage, 18)
    p.bar(c + y * r * 0.673, c + y * r * 0.994 + x * r * 0.188, r * 0.076, gilt)
    for j in range(8):
        d = x * cos(j * tau / 8) + z * sin(j * tau / 8)
        p.bead(c + y * r * 0.527 + d * r * 0.533, r * 0.088, sage)


def leaf(p, c, x, y, z, r):
    def lobes(u, v):
        k = 2 * u - 1
        w = (0.24 + 0.09 * sin(v * tau * 4)) * sin(pi * v) ** 0.54
        return c + r * (
            x * k * w + y * v + z * (0.14 * sin(v * pi) - 0.088 * k * k * sin(pi * v))
        )

    p.grid(lobes, 6, 20, rush)
    p.line(lambda t: lobes(0.5, t), 0.017 * r, gilt, 14, x)
    for h in (-1, 1):
        for j in range(3):
            p.line(
                lambda t: lobes(0.5 + h * 0.42 * t, 0.17 + j * 0.219 + 0.093 * t),
                0.011 * r,
                rope,
                5,
                z,
            )


def fare(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * r * 0.198, gilt, 19)
    for k in (0.787, 0.915):
        p.ring(c + z * r * 0.115, x * k * r, y * k * r, r * 0.043, sage, 23)
    p.gem(c + z * r * 0.189, x * r * 0.619, y * r * 0.614, z * r * 0.062, silt, 11)
    # A boat without its far bank.
    p.bar(
        c + z * r * 0.26 - x * r * 0.392 - y * r * 0.176,
        c + z * r * 0.26 + x * r * 0.393 - y * r * 0.176,
        r * 0.057,
        gilt,
    )
    p.gem(
        c + z * r * 0.255 + y * r * 0.169,
        x * r * 0.219,
        y * r * 0.286,
        z * r * 0.055,
        gilt,
        3,
    )


def purse(p, c, x, y, z, r):
    def bag(u, v):
        w, h = section(
            v,
            [
                (0.03, -0.76),
                (0.491, -0.686),
                (0.679, -0.146),
                (0.609, 0.193),
                (0.21, 0.632),
                (0.375, 0.843),
                (0.01, 0.863),
            ],
        )
        return (
            c
            + y * h * r
            + r
            * w
            * (1 + 0.071 * cos(u * tau * 7))
            * (x * cos(u * tau) + z * sin(u * tau))
        )

    p.grid(bag, 28, 12, hide)
    p.ring(c + y * r * 0.621, x * r * 0.248, z * r * 0.248, 0.061 * r, rope, 18)
    fare(p, c + z * r * 0.687 - y * r * 0.088, x, y, z, 0.462 * r)


for heavy in (False, True):
    p = Mount("daywheel" if heavy else "plumes", "Head")
    q = joint("Head") - F * 0.014 + Z * 0.181
    loop = p.crown(
        q,
        X * 0.253,
        F * 0.236,
        0.101 if heavy else 0.052,
        silt if heavy else sage,
        gilt,
        lambda u, v: (1 - 0.214 * v, v - 0.48 + 0.057 * cos(u * tau * 9)),
    )
    for j in range(16):
        u = j / 16
        z = F * cos(u * tau) + X * sin(u * tau)
        x = X * cos(u * tau) - F * sin(u * tau)
        at = loop(u, 0.5)
        if heavy:
            fare(p, at + z * 0.015 + Z * 0.016, x, Z, z, 0.058 if j % 2 == 0 else 0.039)
            if j % 2 == 0:
                p.bar(at, at + Z * 0.104 - z * 0.012, 0.009, sage)
                p.bead(at + Z * 0.107 - z * 0.012, 0.018, gilt)
        else:
            leaf(p, at + z * 0.009, Z, x + Z * 0.444, z, 0.122)
            p.bead(at, 0.009, gilt)
    if not heavy:
        acorn(p, loop(0, 0.5) + F * 0.014, X, Z, F, 0.048)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * s * 0.097 + Z * 0.124
    for heavy in (False, True):
        p = Mount("pavise" if heavy else "silkmoth", a)
        plate = p.plate(q, X * s * 0.26, F * 0.295, Z * 0.154, silt if heavy else oak)
        for j in range(10):
            u = (j - 4.5) / 13
            z = X * s * cos(tau * u) + F * sin(tau * u)
            x = F * cos(tau * u) - X * s * sin(tau * u)
            at = plate(u, 0.648)
            if heavy:
                p.bar(at - Z * 0.096, at + Z * 0.119, 0.016, iron)
                p.bead(at + Z * 0.119, 0.023, gilt)
                p.bar(at - Z * 0.078, at - Z * 0.078 + z * 0.027, 0.014, gilt)
                if j % 2:
                    p.ring(
                        at - Z * 0.121 + z * 0.024,
                        x * 0.024,
                        Z * 0.045,
                        0.008,
                        gilt,
                        16,
                    )
            else:
                p.bar(plate(u, 0.028), at, 0.009, rope)
                p.gem(
                    at - Z * 0.039 + z * 0.013, x * 0.059, Z * 0.093, z * 0.022, oak, 8
                )
                p.bar(
                    at + z * 0.032 + Z * 0.017, at + z * 0.032 - Z * 0.109, 0.006, sage
                )
                p.bead(at + z * 0.035, 0.013, gilt)
        for v in (0.586, 0.736):
            p.line(lambda t: plate(t, v), 0.008, rope, 46)
        if heavy:
            for h in (0.063, 0.102):
                p.line(
                    lambda t: plate((9 * t - 4.5) / 13, 0.648) + Z * h, 0.009, sage, 42
                )
        p.done()
    for heavy in (False, True):
        p = Mount("tideclock" if heavy else "waxseal", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.173,
            0.187 if heavy else 0.146,
            0.592,
            s,
            iron if heavy else silt,
            gilt,
        )
        if heavy:
            purse(p, at + z * 0.055, x, y, z, 0.11)
            for k in (-1, 1):
                fare(p, at + x * 0.091 * k, x, y, z, 0.032)
        else:
            acorn(p, at + z * 0.021, x, y, z, 0.074)
            for k in (-1, 1):
                leaf(p, at, x * 0.18 + y, x * k - z * 0.295, z, 0.094)
        p.done()
finish("nabroth-gear.glb")
