"""Run Blender -b -t 1 -P this_file -- ysra-pell.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("881a6560e3944031e7d8d3b778b67e295146a640a6feafcd695225a953c42b42")
gold = material("Pollen brass", (0.51, 0.318, 0.081), 0.784, 0.25)
clay = material("Salve jars", (0.16, 0.033, 0.013))
glass = material("Bottle green", (0.025, 0.197, 0.093), 0.433, 0.15)
sage = material("Stitchwort", (0.076, 0.109, 0.037))
silk = material("Mallow", (0.37, 0.143, 0.122))
white = material("Lily", (0.627, 0.545, 0.438))
rush = material("Dried rushes", (0.325, 0.198, 0.079))
pelt = material("Sheepskin", (0.081, 0.047, 0.031))


def leaf(p, c, x, y, z, r, mat):
    # A high keel, a turned tip and a narrow gold vein.
    def surface(u, v):
        k = u * 2 - 1
        return c + r * (
            x * k * 0.263 * sin(v * pi) ** 0.74
            + y * v
            + z * (0.192 * sin(v * pi) + 0.167 * v**3 - 0.114 * abs(k) * sin(v * pi))
        )

    p.grid(surface, 6, 8, mat)
    p.line(lambda t: surface(0.5, t * 0.905), r * 0.022, gold, 8, x)


def flower(p, c, x, y, z, r):
    for h in range(2):
        for j in range(6):
            a = (j + h * 0.5) * tau / 6
            leaf(
                p,
                c + z * 0.101 * r * h,
                x * cos(a) - y * sin(a),
                y * cos(a) + x * sin(a) + z * 0.277 * h,
                z,
                r * (1 - 0.343 * h),
                white if h else silk,
            )
    p.gem(c + z * r * 0.299, x * r * 0.254, y * r * 0.254, z * r * 0.218, gold, 9)
    for j in range(5):
        a = j * tau / 5
        p.bead(
            c + (x * cos(a) + y * sin(a)) * r * 0.156 + z * r * 0.479, r * 0.066, rush
        )


def jar(p, c, x, y, z, r):
    def pottery(u, v):
        w, h = section(
            v,
            [
                (0.01, -0.82),
                (0.48, -0.79),
                (0.704, -0.58),
                (0.799, 0.035),
                (0.67, 0.343),
                (0.318, 0.53),
                (0.43, 0.649),
                (0.428, 0.79),
                (0.03, 0.81),
            ],
        )
        return c + r * (y * h + w * (x * cos(u * tau) + z * sin(u * tau)))

    p.grid(pottery, 14, 13, clay)
    for v in (0.222, 0.415, 0.806):
        p.line(lambda t: pottery(t, v), r * 0.057, gold, 16, y)
    p.gem(c + y * r * 0.861, x * r * 0.366, y * r * 0.195, z * r * 0.364, rush, 9)
    p.gem(c + z * r * 0.777, x * 0.326 * r, y * 0.292 * r, z * 0.085 * r, glass, 8)
    p.bead(c + z * r * 0.86, r * 0.062, white)


for heavy in (False, True):
    p = Mount("herb" if heavy else "bloom", "Head")
    q = X * 0.001 + Z * 2.049 + F * 0.037
    if heavy:
        loop = p.crown(
            q,
            X * 0.126,
            F * 0.146,
            0.048,
            pelt,
            gold,
            lambda u, v: (1 - 0.109 * v, v - 0.43 + 0.3 * sin(u * tau * 2)),
        )
        for j in range(19):
            a = j * tau / 19
            x = X * cos(a) - F * sin(a)
            z = F * cos(a) + X * sin(a)
            for k in (-1, 1):
                leaf(
                    p,
                    loop(j / 19, 0.365),
                    Z,
                    x + Z * 0.51 * k,
                    z,
                    0.059,
                    sage if k == 1 else rush,
                )
        flower(p, loop(0.061, 0.5) + F * 0.012, X, Z, F, 0.052)
    else:
        at = q - X * 0.085 + F * 0.102
        z = (F - X).normalized()
        x = (F + X).normalized()
        for k in (-1, 1):
            root = at + x * k * 0.047
            p.bar(root - z * 0.042, root + z * 0.01, 0.003, gold)
            leaf(p, at - z * 0.007, Z, x * k + Z * 0.6, z, 0.074, sage)
        flower(p, at, x, Z, z, 0.061)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * 0.039 * s + Z * 0.059
    for heavy in (False, True):
        p = Mount("balm" if heavy else "petals", a)
        pad = p.plate(q, X * s * 0.162, F * 0.176, Z * 0.082, pelt if heavy else sage)
        for j in range(12):
            u = j / 12
            p.line(
                lambda t: pad(u + 0.032 * sin(t * pi), 0.04 + t * 0.56),
                0.0025,
                rush if heavy else sage,
                14,
            )
            p.bead(pad(u, 0.423), 0.0056, gold)
        p.line(lambda t: pad(t, 0.423), 0.002, gold, 44)
        for v in (0.645, 0.751):
            p.line(lambda t: pad(t, v), 0.004, gold if heavy else rush, 44)
        for j in range(9):
            u = (j - 4) / 12
            x = X * s * cos(u * tau) + F * sin(u * tau)
            y = F * cos(u * tau) - X * s * sin(u * tau)
            at = pad(u, 0.63)
            if heavy:
                place = at + x * 0.02 - Z * 0.021
                jar(p, place, y, Z, x, 0.041)
                p.bar(place - Z * 0.031, place - Z * 0.031 - x * 0.032, 0.013, pelt)
            else:
                for k in (-1, 1):
                    leaf(p, at, y, -Z + x * 0.254 + y * 0.257 * k, x, 0.079, sage)
                if j % 2 == 0:
                    flower(p, at + x * 0.024 - Z * 0.022, y, Z, x, 0.051)
        p.done()
    for heavy in (False, True):
        p = Mount("lens" if heavy else "sprig", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.084,
            0.099 if heavy else 0.066,
            0.666,
            s,
            pelt if heavy else sage,
            gold,
        )
        if heavy:
            p.ring(at, x * 0.05, y * 0.05, 0.008, gold, 28)
            p.gem(at, x * 0.047, y * 0.047, z * 0.028, glass, 20)
            for j in range(7):
                d = x * cos(j * tau / 7) + y * sin(j * tau / 7)
                p.bar(at + z * 0.028, at + d * 0.037 + z * 0.015, 0.0016, rush)
                p.bead(at + d * 0.049 + z * 0.008, 0.0045, white)
        else:
            for k in (-1, 1):
                leaf(p, at, y, x * k + z * 0.024, z, 0.055, rush)
            flower(p, at + z * 0.006, x, y, z, 0.033)
        p.done()
finish("ysra-gear.glb")
