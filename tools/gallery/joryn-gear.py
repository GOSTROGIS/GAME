"""Run Blender -b -t 1 -P this_file -- fenn-joryn.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("550d51c956d77f41277f6793947090599a63f59a659eb0b6b234b63b79f4989a")
tar = material("Pitch", (0.04, 0.025, 0.021))
oak = material("Oiled oak", (0.168, 0.076, 0.021))
rope = material("Hemp hawser", (0.482, 0.298, 0.119))
brass = material("Pulley brass", (0.539, 0.261, 0.068), 0.692, 0.348)
verdigris = material("Green salt", (0.023, 0.153, 0.135), 0.418, 0.328)
steel = material("Lock iron", (0.226, 0.231, 0.243), 0.724, 0.261)
red = material("Signal red", (0.203, 0.023, 0.012))


def wheel(p, c, x, y, z, r):
    p.ring(c, x * r, y * r, r * 0.122, oak, 24)
    p.ring(c + z * r * 0.116, x * r, y * r, r * 0.045, brass, 28)
    for j in range(8):
        d = x * cos(j * tau / 8) + y * sin(j * tau / 8)
        p.bar(c, c + r * 1.322 * d, r * 0.069, oak)
        p.bead(c + d * r * 1.31, r * 0.115, brass)
    p.gem(c, x * r * 0.37, y * r * 0.37, z * r * 0.212, brass)
    p.bead(c + z * r * 0.195, r * 0.177, verdigris)


def key(p, c, x, y, z, r):
    p.ring(c, y * r * 0.202, x * r * 0.238, r * 0.054, brass, 14)
    p.bar(c + y * r * 0.197, c + y * r, r * 0.066, brass)
    p.bar(c + y * r * 0.883, c + y * r * 0.883 + x * r * 0.257, r * 0.072, brass)
    p.bar(c + y * r * 0.709, c + y * r * 0.709 + x * r * 0.138, r * 0.055, brass)
    p.gem(c, x * r * 0.141, y * r * 0.107, z * r * 0.078, verdigris, 5)


q = X * 0.011 + F * 0.03 + Z * 2.114
for heavy in (False, True):
    p = Mount("helm" if heavy else "rope", "Head")
    if heavy:
        shape = p.crown(
            q,
            X * 0.157,
            F * 0.164,
            0.073,
            verdigris,
            brass,
            lambda u, v: (1 - 0.114 * v, v - 0.474 - 0.089 * cos(6 * tau * u)),
        )
        for j in range(14):
            p.line(lambda t: shape((j + 0.5) / 14, t), 0.003, steel, 9)
            p.bead(shape((j + 0.5) / 14, 0.51), 0.011, brass)
        wheel(p, shape(0, 0.51) + F * 0.013, X, Z, F, 0.053)
    else:
        for j in range(3):

            def strand(t):
                a = tau * t
                k = a * 17 + j * tau / 3
                return (
                    q
                    + (X * 0.147 * sin(a) + F * 0.159 * cos(a)) * (1 + 0.038 * cos(k))
                    + Z * (0.011 * sin(k) - 0.014 * cos(a))
                )

            p.line(strand, 0.0079, [rope, red, tar][j], 141)
        for j in range(8):
            p.bead(strand(j / 8), 0.016, verdigris)
    p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + Z * 0.063 + F * 0.019 + X * s * 0.041
    for heavy in (False, True):
        p = Mount("pulley" if heavy else "hook", a)
        shape = p.plate(q, X * s * 0.164, F * 0.163, Z * 0.107, tar if heavy else oak)
        p.line(lambda t: shape(t, 0.741), 0.006, brass, 42)
        for j in range(7):
            u = (j - 3) / 8
            x = X * s * cos(tau * u) + F * sin(tau * u)
            y = F * cos(tau * u) - X * s * sin(tau * u)
            at = shape(u, 0.663)
            if heavy:
                mid = at + x * 0.021 - Z * 0.029
                p.gem(mid, y * 0.054, Z * 0.073, x * 0.021, brass)
                p.gem(mid + x * 0.021, y * 0.038, Z * 0.045, x * 0.021, oak)
                p.ring(mid + x * 0.026, y * 0.039, Z * 0.047, 0.007, rope)
                p.bead(mid + x * 0.043, 0.012, steel)
            else:
                for k in (0, 1):
                    p.line(
                        lambda t: shape(u + 0.125 * t, 0.657)
                        - Z * (0.082 + 0.021 * k) * sin(pi * t),
                        0.0054,
                        rope if not k else red,
                        21,
                        x,
                    )
                p.bead(at + x * 0.006, 0.013, brass)
        p.done()
    for heavy in (False, True):
        p = Mount("ring" if heavy else "tag", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.081,
            0.092 if heavy else 0.058,
            0.671,
            s,
            verdigris if heavy else tar,
            brass,
        )
        if heavy:
            p.ring(at - y * 0.022, x * 0.036, y * 0.027, 0.005, steel)
            for i in (-1, 0, 1):
                key(
                    p,
                    at + x * 0.021 * i - y * 0.019 + z * 0.012,
                    x,
                    y + x * 0.251 * i,
                    z,
                    0.057,
                )
        else:
            p.gem(at, x * 0.033, y * 0.025, z * 0.011, brass, 6)
            p.bar(at - x * 0.016 + z * 0.011, at + x * 0.017 + z * 0.011, 0.003, tar)
            p.bead(at + z * 0.011, 0.007, verdigris)
        p.done()
finish("joryn-gear.glb")
