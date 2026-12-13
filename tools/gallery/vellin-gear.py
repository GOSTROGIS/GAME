"""Run Blender -b -t 1 -P this_file -- vellin-the-unwritten.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("7f295d13cf7124933419ea76af4403d4f2ced601a5488059cd7a43c55e718531")
honey = material("Brass rule", (0.359, 0.181, 0.047), 0.687, 0.414)
pale = material("Gilt marks", (0.683, 0.436, 0.157), 0.662, 0.403)
indigo = material("Peacock", (0.009, 0.081, 0.092), 0.211, 0.417)
ink = material("Midnight", (0.007, 0.018, 0.021))
green = material("Map thread", (0.059, 0.271, 0.207))
rust = material("Red chalk", (0.346, 0.043, 0.011))
vellum = material("Vellum", (0.396, 0.247, 0.133))
wood = material("Teak", (0.112, 0.041, 0.016))
dark = material("Lead", (0.06, 0.063, 0.066), 0.73, 0.382)
c = X * 0.057 + F * 0.034 + Z * 1.848


def compass(p, c, x, y, z, r):
    for k in (1, 0.831):
        p.ring(c, x * r * k, y * r * k, 0.0037, honey)
    for j in range(24):
        a = tau * j / 24
        axis = x * cos(a) + y * sin(a)
        p.bar(
            c + axis * r * 0.86,
            c + axis * r * (1.114 if j % 3 == 0 else 0.961),
            0.00172,
            pale,
        )
    p.flare(c, x * r * 0.867, y * r * 0.867, z * 0.006, pale, 8)
    p.gem(c + z * 0.008, x * r * 0.174, y * r * 0.917, z * 0.006, rust, 4)
    p.bead(c + z * 0.016, 0.0051, green)


p = Mount("quill", "Head")
band = p.crown(
    c,
    X * 0.139,
    F * 0.142,
    0.036,
    indigo,
    pale,
    lambda u, v: (1 - 0.04 * v + 0.031 * cos(26 * u + v * 3), v + 0.154 * sin(13 * u)),
)
for j in range(3):
    base = band(0.772, 0.154) + F * 0.023 * (j - 1)

    def spine(t):
        return (
            base
            - X * (0.072 * t + 0.037 * t * t)
            + Y * (0.094 * t + 0.036 * t * t)
            + Z * t * (0.162 + 0.039 * cos(j * 4))
        )

    for sign in (-1, 1):

        def feather(u, v):
            return (
                spine(v)
                + X * sign * 0.036 * u * sin(pi * v)
                + Y * 0.017 * u
                + Z * u * (0.021 + 0.004 * cos(v * 31))
            )

        p.grid(feather, 5, 31, green if sign > 0 else indigo, False)
        for k in range(7):
            p.line(
                lambda t: feather(t, 0.219 + 0.093 * k),
                0.00094,
                indigo if sign > 0 else green,
                6,
            )
    p.line(spine, 0.0025, pale, 19, F)
compass(p, band(0, 0.391) + F * 0.006, X, Z, F, 0.027)
p.done()
p = Mount("atlas", "Head")
rim = p.crown(
    c,
    X * 0.141,
    F * 0.143,
    0.038,
    honey,
    indigo,
    lambda u, v: (1 - 0.046 * v, v + 0.146 * cos(6 * tau * u)),
)
for i in range(47):
    p.bar(rim(i / 47, 0.15), rim(i / 47, 0.717 if i % 4 else 0.939), 0.0018, pale)
for a in (0, pi / 3, 2 * pi / 3):
    x = X * cos(a) + F * sin(a)
    p.line(
        lambda t: c + Z * (0.021 + 0.169 * sin(pi * t)) + x * 0.136 * cos(pi * t),
        0.0052,
        honey,
        29,
        x.cross(Z),
    )
    for j in range(10):
        p.bead(
            c + Z * (0.021 + 0.169 * sin(pi * j / 10)) + x * 0.136 * cos(pi * j / 10),
            0.0061,
            green,
        )
p.ring(c + Z * 0.091, X * 0.123, Y * 0.123, 0.0047, pale, 39)
p.gem(c + Z * 0.201, X * 0.021, Y * 0.021, Z * 0.033, indigo)
compass(p, rim(0, 0.811) + F * 0.004, X, Z, F, 0.042)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Sleeve.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    p = Mount("charts", arm)
    q = a + X * side * 0.064 + Z * 0.037
    p.plate(q, X * 0.123, F * 0.12, Z * 0.061, indigo)
    for j in range(3):
        center = q + Z * (0.026 - 0.039 * j) + X * side * (0.049 + 0.024 * j)
        length = 0.116 + 0.013 * cos(j)
        p.bar(center - F * length, center + F * length, 0.025, vellum)
        for i in (-1, 1):
            p.ring(center + F * i * 0.074, X * 0.025, Z * 0.025, 0.0042, wood)
            p.line(
                lambda t: center
                + F * i * length
                + (X * cos(t * 3 * tau) + Z * sin(t * 3 * tau)) * (0.025 - 0.021 * t),
                0.0017,
                wood,
                41,
                F,
            )
        p.bar(center - X * side * 0.037, center, 0.019, wood)
    p.done()
    p = Mount("horizon", arm)
    q = a + X * 0.093 * side + F * 0.011
    h = p.plate(q, X * 0.143, Y * 0.142, Z * 0.104, dark)
    for v in (0.483, 0.602, 0.732):
        p.rim(lambda t: h(t, v), 0.0045, honey)
    compass(p, q + F * 0.145 + X * 0.021 * side, X, Z, F, 0.062)
    p.bar(q + F * 0.071, q + F * 0.146, 0.038, indigo)
    for j in range(12):
        p.bead(h(j / 12, 0.412), 0.0074, green)
    p.done()
    p = Mount("rule", wrist)
    q, x, y, z = p.sleeve(b, d, 0.087, 0.097, 0.537, side, wood, honey)
    for j in (-1, 1):
        l = q + x * 0.013 * j + z * 0.002
        p.bar(l - y * 0.076, l + y * 0.076, 0.011, vellum)
        for k in range(11):
            t = l + y * (0.013 * k - 0.065) + z * 0.009
            p.bar(t - x * 0.006, t + x * (0.008 if k % 2 else 0.002), 0.0014, ink)
        p.bead(l + y * 0.077, 0.0119, honey)
    p.done()
    p = Mount("plumb", wrist)
    q, x, y, z = p.sleeve(b, d, 0.094, 0.144, 0.484, side, indigo, pale)
    p.ring(q + z * 0.009, x * 0.041, y * 0.063, 0.0042, honey)
    p.bar(q + z * 0.013 + y * 0.062, q + z * 0.013 - y * 0.019, 0.0029, pale)
    p.gem(q + z * 0.016 - y * 0.027, x * 0.021, y * 0.031, z * 0.017, dark, 6)
    p.ring(q + z * 0.016 - y * 0.027, x * 0.019, z * 0.016, 0.0027, honey)
    p.done()
finish("vellin-gear.glb")
