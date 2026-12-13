"""Run Blender -b -t 1 -P this_file -- bram-caul.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("a1bfe935950218d977999321c60c76bf4f350782ccfa920ea21ef333425f65b9")
tin = material("Salvaged mail", (0.28, 0.32, 0.349), 0.82, 0.31)
gold = material("Watch brass", (0.621, 0.3, 0.062), 0.744, 0.27)
iron = material("Blued steel", (0.039, 0.053, 0.073), 0.65, 0.347)
stitch = material("Waxed cord", (0.368, 0.172, 0.088))
welt = material("Burnished hide", (0.112, 0.04, 0.022))
red = material("Torn pennon", (0.307, 0.016, 0.012), 0.17, 0.42)
q = -X * 0.009 + Z * 2.05 + F * 0.041
p = Mount("guard", "Head")
for j in range(3):

    def braid(t):
        w = tau * t
        k = 15 * w + tau * j / 3
        return (
            q
            + (X * 0.115 * sin(w) + F * 0.126 * cos(w)) * (1 + 0.039 * sin(k))
            + Z * (0.011 * cos(k) - 0.015 * cos(w))
        )

    p.line(braid, 0.009, [gold, iron, red][j], 127)
p.gem(q + F * 0.127 - Z * 0.013, X * 0.034, Z * 0.028, F * 0.011, gold, 6)
p.flare(q + F * 0.137 - Z * 0.013, X * 0.024, Z * 0.025, F * 0.01, iron, 5)
p.done()
p = Mount("crest", "Head")
shape = p.crown(
    q,
    X * 0.127,
    F * 0.134,
    0.111,
    iron,
    gold,
    lambda u, v: (
        1 - 0.393 * v * v,
        v - 0.352 + 0.184 * cos(tau * u) ** 6 * (v - 0.83),
    ),
)
for i in range(16):
    u = i / 16
    p.line(lambda v: shape(u, v), 0.005, tin)
    p.bead(shape(u, 0.266), 0.009, gold)
for j in range(9):

    def plate(t, v):
        a = (j + t - 4.5) * 0.246
        return (
            q
            + F * (0.134 + 0.038 * v) * sin(a)
            + Z * (0.121 + 0.063 * v) * cos(a)
            + X * (0.016 * (1 - v))
        )

    fn = lambda t, v: plate(t, v) + X * 0.009
    p.grid(plate, 4, 4, red, False)
    p.grid(fn, 4, 4, red, False)
    p.line(lambda t: plate(0, t), 0.005, gold, 5, X)
    p.line(lambda t: plate(t, 1), 0.005, gold, 6, X)
p.plate(q + Z * 0.056, X * 0.089, F * 0.091, Z * 0.061, iron)
p.line(lambda t: plate(t, 0), 0.007, gold)
p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    d = "Hand." + str(s)
    q = joint(a) + X * s * 0.039 + Z * (0.082 if s > 0 else 0.051)
    r = 0.159 if s > 0 else 0.133
    for heavy in (False, True):
        p = Mount("ridge" if heavy else "flap", a)
        shape = p.plate(q, X * s * r, F * r, Z * 0.109, iron if heavy else welt)
        for v in (0.608, 0.734):
            p.line(lambda u: shape(u, v), 0.005, gold if heavy else stitch, 42)
        for j in range(12):
            u = j / 12
            x = X * s * cos(tau * u) + F * sin(tau * u)
            y = -X * s * sin(tau * u) + F * cos(tau * u)
            p.bead(shape(u, 0.685), 0.009, gold)
            if heavy:
                p.line(
                    lambda t: shape(u, 0.09 + 0.534 * t),
                    lambda t: 0.003 + 0.013 * sin(pi * t),
                    tin,
                    11,
                    y,
                )
            elif abs(j - 6) >= 3:
                # Keep the tabs short against the pole side.
                def tab(t, v):
                    l = (0.112 if s > 0 else 0.071) * (0.63 + 0.37 * sin(t * pi))
                    return (
                        shape(u, 0.722)
                        + y * 0.066 * (t - 0.5)
                        + x * 0.013 * sin(v * pi)
                        - Z * l * v
                    )

                p.grid(tab, 9, 6, welt, False)
                p.line(lambda t: tab(t, 0.869), 0.0034, stitch, 11)
                p.bar(tab(0.5, 0.27), tab(0.5, 0.691), 0.004, gold)
        p.done()
    for heavy in (False, True):
        p = Mount("scale" if heavy else "stud", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(d),
            0.078,
            0.143 if heavy else 0.076,
            0.643,
            s,
            iron if heavy else welt,
            gold,
        )
        if heavy:
            for i in range(4):
                for j in (-1, 0, 1):
                    c = (
                        at
                        + (i - 1.5) * 0.034 * y
                        + j * x * 0.039
                        + z * (0.008 - 0.009 * abs(j))
                    )
                    p.gem(
                        c,
                        x * 0.028,
                        y * 0.036,
                        z * 0.011 + y * 0.006,
                        tin if (i + j) % 2 else iron,
                        6,
                    )
                    p.bead(c + z * 0.013 - y * 0.012, 0.005, gold)
        else:
            for j in range(-2, 3):
                c = at + x * 0.023 * j - z * 0.0031 * j * j
                p.gem(c, x * 0.014, y * 0.021, z * 0.017, tin if j % 2 else gold, 4)
        p.done()
finish("bram-gear.glb")
