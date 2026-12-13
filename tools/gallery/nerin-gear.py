"""Run Blender -b -t 1 -P this_file -- nerin-veil.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("cf98070d171c59fe6dcf73572c880215d6f666d40b4085d27cbedeadacfcda54")
opal = material("Dressmaker pearl", (0.759, 0.633, 0.443), 0.322, 0.231)
amber = material("Acacia spool", (0.282, 0.112, 0.037), 0.212, 0.401)
gold = material("Gold thread", (0.679, 0.391, 0.104), 0.704, 0.298)
thread = material("Mauve silk", (0.159, 0.049, 0.072), 0.198, 0.377)
silk = material("Watered rose", (0.426, 0.177, 0.159), 0.176, 0.363)
lac = material("Recess", (0.037, 0.004, 0.014))
silver = material("Darning silver", (0.498, 0.463, 0.401), 0.767, 0.287)
gossamer = material("Linen", (0.657, 0.438, 0.297))
c = F * 0.052 + Z * 2.106
p = Mount("loom", "Head")
for k in (1, -1):

    def silkcord(u):
        return (
            c
            + (X * 0.174 * sin(tau * u) + F * 0.174 * cos(tau * u))
            * (1 + 0.043 * k * cos(6 * tau * u))
            + Z * (k * 0.016 * sin(6 * tau * u) + 0.016 * cos(u * tau))
        )

    p.line(silkcord, 0.012, silk if k == 1 else thread, 111)
    p.line(lambda t: silkcord(t) + Z * 0.012, 0.0027, gold, 111)
for j in range(12):
    q = silkcord(j / 12)
    p.bead(q + Z * 0.006, 0.014, opal)
p.done()
p = Mount("mask", "Head")
p.crown(
    c, X * 0.179, F * 0.172, 0.053, thread, gold, lambda u, v: (1 - 0.079 * v, v - 0.32)
)
# A second face stitched onto the band, with a slit for its voice.
a = c + F * 0.171 + Z * 0.048


def linen(u, v):
    w, h = section(
        v,
        [
            (0.001, -0.099),
            (0.041, -0.077),
            (0.061, -0.031),
            (0.075, 0.017),
            (0.062, 0.074),
            (0.032, 0.096),
            (0.001, 0.099),
        ],
    )
    return a + X * w * sin(tau * u) + Z * h + F * 0.659 * w * cos(tau * u)


p.grid(linen, 32, 24, gossamer)
for k in (-1, 1):
    q = a + Z * 0.019 + X * 0.029 * k + F * 0.045
    p.line(
        lambda v: q + X * 0.021 * cos(v * pi) - Z * 0.006 * sin(v * pi), 0.0033, lac, 11
    )
    for j in range(4):
        stitch = q + X * (j - 1.5) * 0.009 - Z * 0.004
        p.bar(stitch - Z * 0.006, stitch + Z * 0.006, 0.0018, gold)
    p.ring(a + X * k * 0.071, Z * 0.034, X * 0.017, 0.0058, gold)
    p.bead(a + X * k * 0.071 - Z * 0.041, 0.013, opal)
p.gem(a + F * 0.046 - Z * 0.004, X * 0.012, Z * 0.024, F * 0.011, opal)
q = a + F * 0.035 - Z * 0.043
p.gem(q, X * 0.025, Z * 0.012, F * 0.006, lac)
p.ring(q + F * 0.006, X * 0.026, Z * 0.012, 0.0041, silk)
p.done()


def bobbin(p, q, x, y, z, r):
    for k in (-1, 1):
        cap = q + y * r * 0.84 * k
        p.gem(cap, x * r * 0.688, z * r * 0.688, y * r * 0.166, amber, 14)
        p.ring(cap + y * k * r * 0.113, x * 0.529 * r, z * 0.529 * r, 0.003, gold)
        p.bead(cap + y * k * r * 0.168, 0.137 * r, gold)
    p.gem(q, x * r * 0.514, z * r * 0.514, y * r, thread, 14)
    for j in range(7):
        p.ring(
            q + y * r * 0.186 * (j - 3), x * r * 0.528, z * r * 0.528, 0.0037, silk, 16
        )
    p.line(
        lambda t: q
        + y * r * (t - 0.5) * 1.36
        + r * 0.555 * (x * cos(tau * t) + z * sin(tau * t)),
        0.0033,
        gold,
        23,
        y,
    )


for s in (-1, 1):
    a = "Sleeve." + str(s)
    w = "Forearm." + str(s)
    q = joint(a) + X * s * 0.063 + Z * 0.024 + F * 0.062
    p = Mount("loops", a)
    top = p.plate(q, X * 0.193, F * 0.193, Z * 0.126, silk)
    for j in range(14):
        h = top(j / 14, 0.632)
        g = top((j + 1) / 14, 0.632)
        p.line(
            lambda t: h.lerp(g, t) - Z * 0.089 * sin(t * pi),
            0.0054,
            gold,
            13,
            X * s + F,
        )
        p.bead(h, 0.013, opal)
    p.rim(lambda t: top(t, 0.633), 0.0051, thread)
    p.done()
    p = Mount("spool", a)
    top = p.plate(q, X * 0.207, F * 0.204, Z * 0.131, thread)
    for v in (0.377, 0.647):
        p.rim(lambda t: top(t, v), 0.0053, gold)
    for j in range(16):
        p.bar(top(j / 16, 0.621), top((j + 0.62) / 16, 0.452), 0.0043, gossamer)
    bobbin(p, q + F * 0.196 + Z * 0.03, X, Z, F, 0.079)
    p.done()
    b = joint(w)
    d = joint("Hand." + str(s))
    p = Mount("hems", w)
    h, x, y, z = p.sleeve(b, d, 0.068, 0.067, 0.821, s, thread, gold)
    for j in range(3):
        p.bead(h + y * 0.019 * (j - 1), 0.0091, opal)
    p.done()
    p = Mount("needle", w)
    h, x, y, z = p.sleeve(b, d, 0.073, 0.108, 0.762, s, amber, gold)
    p.gem(h, x * 0.047, y * 0.062, z * 0.022, thread)
    for j in range(3):
        at = h + x * (j - 1) * 0.021 + z * 0.021
        p.bar(at - y * 0.057, at + y * 0.039, 0.0032, silver)
        p.ring(at + y * 0.046, x * 0.0057, y * 0.009, 0.0023, silver, 13)
    p.line(
        lambda t: h
        + x * 0.029 * cos(t * pi * 2)
        + y * 0.046
        + z * 0.019 * sin(t * pi * 2),
        0.0022,
        gold,
    )
    p.done()
finish("nerin-gear.glb")
