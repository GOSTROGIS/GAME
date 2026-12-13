"""Run Blender -b -t 1 -P this_file -- maela-voss.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("30a1c9dfcbad40af20cd84c73221b0e9bd67887b1b78c8f00b36cfeaa4dddf7c")
black = material("Carbon black", (0.011, 0.009, 0.016), 0.367, 0.277)
ink = material("Indigo cloth", (0.028, 0.064, 0.116), 0.211, 0.376)
blue = material("Glazed ribbon", (0.068, 0.207, 0.264), 0.327, 0.211)
silver = material("Stamp silver", (0.391, 0.441, 0.48), 0.714, 0.27)
brass = material("Spine bands", (0.456, 0.249, 0.068), 0.738, 0.321)
parchment = material("Page edges", (0.612, 0.409, 0.232), 0.123, 0.577)
wine = material("Ox blood", (0.169, 0.026, 0.031), 0.134, 0.434)


def book(p, h, x, y, z, w):
    def cover(center, a, b, d, m):
        def facet(u, v):
            r, o = section(
                v,
                [(0.001, -1), (0.93, -1), (1, -0.76), (1, 0.76), (0.93, 1), (0.001, 1)],
            )

            def corner(k):
                return (1 if k > 0 else -1) * abs(k) ** 0.32

            return (
                center
                + d * o
                + r * (a * corner(cos(tau * u)) + b * corner(sin(tau * u)))
            )

        p.grid(facet, 20, 10, m)

    cover(h, x * w, y * w * 1.34, z * w * 0.26, parchment)
    for side in (-1, 1):
        cover(
            h + z * w * 0.27 * side, x * w * 1.081, y * w * 1.439, z * w * 0.068, wine
        )
    a = h - x * w * 1.03
    p.bar(a - y * w * 1.41, a + y * w * 1.41, 0.314 * w, wine)
    for j in (-1, 0, 1):
        p.ring(
            a + y * w * 1.146 * j, x * w * 0.323, z * w * 0.323, 0.064 * w, brass, 13
        )
    p.gem(h + z * w * 0.346, x * w * 0.367, y * w * 0.433, z * w * 0.077, brass, 4)


def nib(p, h, x, y, z, r):
    def cut(u, v):
        k, w = section(v, [(-1, 0.012), (-0.361, 0.518), (0.331, 0.412), (1, 0.27)])
        return (
            h + y * k * r + x * w * r * cos(tau * u) + z * w * r * 0.34 * sin(tau * u)
        )

    p.grid(cut, 8, 9, silver)
    p.bar(h - y * 0.831 * r + z * 0.083 * r, h + z * 0.17 * r, 0.056 * r, black)
    p.bead(h + z * 0.152 * r, 0.113 * r, black)


c = F * 0.039 + Z * 2.065
p = Mount("carbon", "Head")
for k in (-1, 1):

    def braid(t):
        return (
            c
            + (X * 0.124 * sin(tau * t) + F * 0.145 * cos(tau * t))
            * (1 + 0.046 * k * cos(tau * 9 * t))
            + Z * (0.01 * k * sin(tau * 9 * t) - 0.018 * cos(tau * t))
        )

    p.line(braid, 0.0093, ink if k == 1 else black, 123)
    p.line(lambda t: braid(t) + Z * 0.008, 0.0022, brass, 123)
nib(p, braid(0) + F * 0.011, X, Z, F, 0.029)
p.done()
p = Mount("quarto", "Head")
top = p.crown(
    c,
    X * 0.127,
    F * 0.146,
    0.052,
    black,
    brass,
    lambda u, v: (1 - 0.099 * v, v - 0.29 - 0.188 * cos(tau * u)),
)
for j in range(14):
    u = j / 14
    n = X * sin(tau * u) + F * cos(tau * u)
    h = top(u, 0.48)
    if j % 2 == 0:
        book(p, h + n * 0.007, Z.cross(n), Z, n, 0.021)
    else:
        nib(p, h + n * 0.005, Z.cross(n), Z, n, 0.024)
p.done()
for side in (-1, 1):
    arm = "Sleeve." + str(side)
    wrist = "Forearm." + str(side)
    b = joint(wrist)
    d = joint("Hand." + str(side))
    q = joint(arm) + X * side * 0.052 + Z * 0.063
    p = Mount("ribbon", arm)
    top = p.plate(q, X * 0.146, F * 0.152, Z * 0.112, ink)
    p.rim(lambda t: top(t, 0.586), 0.0048, brass)
    for i in range(9):
        a = tau * i / 9
        h = top(i / 9, 0.548)
        n = X * cos(a) + F * sin(a)
        x = Z.cross(n)

        def bookmark(u, v):
            w = 2 * u - 1
            return (
                h
                + x * 0.023 * w
                + n * (0.014 + 0.013 * sin(4 * v) + 0.004 * w * w)
                + Z * (0.011 - v * (0.103 + 0.027 * (i % 3) + 0.018 * abs(w)))
            )

        p.grid(bookmark, 6, 11, blue if i % 2 == 0 else wine, False)
        p.bar(bookmark(0.15, 0.23), bookmark(0.85, 0.23), 0.0029, brass)
        p.bead(h + n * 0.015, 0.0078, silver)
    p.done()
    p = Mount("folio", arm)
    top = p.plate(q, X * 0.159, F * 0.171, Z * 0.132, black)
    for v in (0.368, 0.665):
        p.rim(lambda t: top(t, v), 0.0051, brass)
    for k in range(7):
        a = tau * k / 7
        n = X * sin(a) + F * cos(a)
        h = q + n * 0.159 + Z * 0.042
        book(p, h, Z.cross(n), Z, n, 0.047)
    p.done()
    p = Mount("nib", wrist)
    h, x, y, z = p.sleeve(b, d, 0.077, 0.081, 0.71, side, ink, silver)
    for j in (-1, 0, 1):
        nib(p, h + x * j * 0.026 + z * 0.003, x, y, z, 0.031)
    p.done()
    p = Mount("register", wrist)
    h, x, y, z = p.sleeve(b, d, 0.082, 0.124, 0.619, side, black, brass)
    book(p, h + z * 0.011, x, y, z, 0.044)
    p.done()
finish("maela-gear.glb")
