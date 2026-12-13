"""Run Blender -b -t 1 -P this_file -- noll-ducket.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("d0c6e389f8193975ad47e7815563300ff8da61b65bc50b14f3e480748a95263b")
scarlet = material("Brace tape", (0.424, 0.041, 0.019))
wet = material("Rain-dark oak", (0.074, 0.034, 0.017), 0.078, 0.239)
pine = material("Fresh cut", (0.537, 0.303, 0.132))
grey = material("Tarnished gauge", (0.147, 0.152, 0.158), 0.632, 0.264)
brass = material("Joining brass", (0.529, 0.282, 0.068), 0.731, 0.214)
iron = material("Forged hooks", (0.047, 0.038, 0.029), 0.711, 0.369)


def gauge(p, c, x, y, z, r):
    p.tile(c, x * r * 0.077, y * 0.989 * r, z * 0.06 * r, grey)
    for j in range(12):
        at = c + x * 0.07 * r + y * r * (j * 0.103 - 0.639) + z * 0.061 * r
        p.bar(at, at - x * r * (0.12 if j % 3 == 0 else 0.069), 0.016 * r, iron)
    for sign in (-1, 1):
        at = c + y * r * (0.04 + 0.604 * sign)
        p.tile(at, x * 0.166 * r, y * 0.093 * r, z * 0.104 * r, brass)
        p.tile(at + x * 0.374 * r, x * 0.281 * r, y * 0.063 * r, z * 0.041 * r, grey)
        p.gem(
            at + x * 0.701 * r - y * sign * 0.071 * r,
            x * 0.107 * r,
            y * 0.133 * r,
            z * 0.084 * r,
            grey,
            4,
        )
        p.bead(at + z * 0.109 * r, 0.064 * r, iron)


def hook(p, c, x, y, z, r):
    def arc(t):
        a = pi * (0.937 + 1.329 * t)
        return c + r * (x * 0.53 * cos(a) + y * 0.543 * sin(a))

    p.line(arc, lambda u: (0.173 - 0.131 * u) * r, iron, 23, z)
    p.bar(arc(0), c - x * r * 0.456 + y * 0.881 * r, 0.132 * r, grey)
    p.ring(
        c - x * r * 0.476 + y * 0.964 * r,
        x * 0.187 * r,
        y * 0.193 * r,
        r * 0.074,
        brass,
        14,
    )


def beam(p, c, x, y, z, r):
    def plank(u, v):
        # Six old cuts, with the two shallow copies showing in lighter wood.
        w = abs(2 * v - 1)
        dent = (0.123 + 0.071 * sin(6 * tau * v)) * (1 - w * w)
        return c + r * (
            x * (u - 0.5) * 2
            + y * (v - 0.5) * 0.844
            + z
            * (
                0.17
                - 0.031 * cos(11 * v)
                + 0.009 * sin(7 * u + 24 * v)
                - dent * max(0, 1 - abs(u - 0.39) * 6)
            )
        )

    p.tile(c, x * r, y * r * 0.431, z * r * 0.017, wet)
    p.grid(
        plank,
        19,
        42,
        lambda u, v: pine if abs(u - 0.39) < 0.139 and 0.142 < v < 0.875 else wet,
        False,
    )
    for j in (-1, 1):
        q = c + x * j * r * 0.774
        p.tile(q, x * r * 0.061, y * r * 0.477, z * r * 0.237, grey)
        p.bead(q + z * 0.239 * r, 0.081 * r, brass)


q = Z * 2.088 + F * 0.137 - X * 0.024
for heavy in (False, True):
    p = Piece("jig" if heavy else "splint", "Head")
    band = p.crown(
        q,
        X * 0.177,
        F * 0.158,
        0.04,
        scarlet,
        brass,
        lambda u, v: (1 - 0.117 * v, v - 0.57 + 0.178 * cos(2 * tau * u)),
    )
    for j in range(15):
        t = j / 15
        x = X * cos(tau * t) - F * sin(tau * t)
        z = F * cos(tau * t) + X * sin(tau * t)
        at = band(t, 0.612)
        if heavy:
            p.bar(at - Z * 0.018, at + Z * 0.079, 0.011, wet)
            p.bead(at + Z * 0.081, 0.012, pine)
            p.bar(at + Z * 0.044, band((j + 1) / 15, 0.612) + Z * 0.044, 0.006, brass)
        else:
            p.tile(at, x * 0.017, Z * 0.027, z * 0.008, pine)
            p.bead(at + z * 0.009, 0.0061, iron)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "beam" if heavy else "hook",
            -0.042,
            0.145,
            X * s * 0.055 + Z * 0.067 + F * 0.021,
            wet,
            brass,
        )
        if heavy:
            for j in range(5):
                u = j / 5
                z = X * s * cos(u * tau) + F * sin(u * tau)
                beam(p, cap(u, 0.651) + z * 0.014 - Z * 0.017, Z.cross(z), Z, z, 0.097)
        else:
            for j in range(8):
                u = j / 8
                z = X * s * cos(u * tau) + F * sin(u * tau)
                at = cap(u, 0.617)
                x = Z.cross(z)
                p.ring(at, x * 0.021, Z * 0.023, 0.0051, scarlet, 16)
                hook(p, at + x * 0.019 - Z * 0.068 + z * 0.017, x, Z, z, 0.063)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "gauge" if heavy else "ring",
            0.084,
            0.117 if heavy else 0.069,
            0.649,
            scarlet,
            grey,
        )
        if heavy:
            gauge(p, c - x * 0.021 + z * 0.014, x, y, z, 0.084)
        else:
            for j in (-1, 0, 1):
                p.ring(
                    c + x * 0.019 * j + z * (0.011 - 0.003 * j * j),
                    (x + z * 0.47) * 0.018,
                    y * 0.022,
                    0.005,
                    grey if j else brass,
                    19,
                )
        p.done()
finish("ducket-gear.glb")
