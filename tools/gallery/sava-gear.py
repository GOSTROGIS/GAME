"""Run Blender -b -t 1 -P this_file -- sava-quench.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("18099126565198cfcd6cd7f732a9199474cf18d2af4137a5603572e272835b3e")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

blue = material("Deep cooling glaze", (0.045, 0.157, 0.181), 0.36, 0.231)
salt = material("Copper salts", (0.184, 0.369, 0.432), 0.171, 0.281)
chalk = material("Pipe clay", (0.582, 0.523, 0.448))
wet = material("Wet wax", (0.029, 0.039, 0.041), 0.411, 0.362)


def basin(p, c, x, y, z, r):
    def form(u, v):
        w, h = section(
            v,
            [
                (0.041, -0.268),
                (0.546, -0.235),
                (0.953, 0.191),
                (1, 0.362),
                (0.913, 0.347),
                (0.866, 0.21),
                (0.481, -0.15),
                (0.013, -0.158),
            ],
        )
        return c + r * (z * h + (x * cos(tau * u) + y * sin(tau * u)) * w)

    p.grid(form, 24, 14, copper)
    p.line(lambda t: form(t, 0.403), 0.054 * r, gold, 25, z)
    p.plate(c + z * 0.092 * r, x * 0.733 * r, y * 0.733 * r, z * 0.141 * r, blue)
    for j in (1, 2):
        p.ring(
            c + z * 0.222 * r, x * 0.225 * j * r, y * 0.225 * j * r, 0.024 * r, salt, 16
        )


def basket(p, c, x, y, z, r):
    for i in range(9):
        a = tau * i / 9
        d = x * cos(a) + z * sin(a)
        p.bar(
            c + d * r * 0.296 - y * r * 0.423,
            c + d * r * 0.386 + y * r * 0.422,
            r * 0.026,
            copper,
        )
    for j in range(5):
        t = j / 4
        w = r * (0.296 + 0.09 * t)
        p.ring(
            c + y * r * 0.845 * (t - 0.5),
            x * w,
            z * w,
            0.032 * r,
            gold if j in (0, 4) else iron,
            17,
        )
    p.gem(c - y * r * 0.391, x * r * 0.276, z * r * 0.276, y * r * 0.042, copper)
    p.line(
        lambda t: c + r * (x * cos(t * pi) * 0.39 + y * (0.415 + 0.246 * sin(t * pi))),
        0.039 * r,
        copper,
        12,
        z,
    )
    for j in range(6):
        d = x * cos(j * 2.39) + z * sin(j * 2.39)
        p.gem(
            c + d * r * 0.158 + y * r * (0.13 + 0.039 * j),
            d * r * 0.139,
            d.cross(y) * r * 0.171,
            (y + d * 0.215) * r * 0.25,
            salt if j % 3 else chalk,
            4,
        )


def flask(p, c, x, y, z, r):
    def geometry(u, v):
        h, w = section(
            v,
            [
                (-0.73, 0.033),
                (-0.69, 0.427),
                (-0.51, 0.516),
                (0.26, 0.514),
                (0.441, 0.226),
                (0.719, 0.217),
                (0.762, 0.248),
                (0.763, 0.031),
            ],
        )
        return c + r * (y * h + w * (x * cos(u * tau) + z * sin(u * tau)))

    p.grid(geometry, 18, 14, copper)
    for t in (0.19, 0.36, 0.65, 0.816):
        p.line(lambda u: geometry(u, t), 0.041 * r, blue, 21, y)
    p.gem(c + y * 0.789 * r, x * 0.192 * r, z * 0.192 * r, y * 0.132 * r, chalk)
    p.ring(c + y * 0.969 * r, y * 0.19 * r, x * 0.17 * r, 0.048 * r, gold, 16)


q = F * 0.044 + Z * 2.046
for heavy in (False, True):
    p = Mount("salt" if heavy else "steam", "Head")
    band = p.crown(
        q,
        X * 0.122,
        F * 0.133,
        0.048 if heavy else 0.037,
        blue,
        copper,
        lambda u, v: (1 - 0.139 * v, v - 0.434 + 0.207 * cos(3 * tau * u)),
    )
    for j in range(21):
        t = j / 21
        x = X * cos(t * tau) - F * sin(t * tau)
        z = F * cos(t * tau) + X * sin(t * tau)
        c = band(t, 0.511)
        if heavy:
            h = 0.027 + 0.023 * cos(tau * t * 3) ** 4
            p.gem(
                c + Z * 0.014 + z * 0.009,
                x * 0.018,
                z * 0.012,
                (Z + z * 0.331 + x * 0.152) * h,
                salt if j % 4 else chalk,
                5,
            )
            p.ring(c + z * 0.016, x * 0.011, Z * 0.008, 0.0024, copper, 11)
        else:
            p.line(
                lambda u: c
                + x * (u - 0.5) * 0.039
                + z * 0.006
                + Z * 0.011 * sin(tau * u),
                0.003,
                salt,
                12,
                z,
            )
            p.bead(c + z * 0.008, 0.0045, gold)
    if not heavy:
        # Beaded veil laid along the back of her head.
        for j in range(6):
            p.line(
                lambda t: band(0.293 + t * 0.414, 0.246)
                + Z * (-0.052 - j * 0.016) * sin(t * pi)
                + Y * 0.038 * sin(t * pi),
                0.0027,
                blue if j % 2 else copper,
                22,
            )
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.041 + Z * 0.061
    for heavy in (False, True):
        p = Mount("basket" if heavy else "dish", a)
        cap = p.plate(q, X * s * 0.154, F * 0.163, Z * 0.089, wet)
        for v in (0.411, 0.59, 0.695):
            p.line(lambda t: cap(t, v), 0.0043, copper if v != 0.59 else blue, 38)
        for j in range(7):
            t = (j - 1) / 9
            c = cap(t, 0.618)
            z = X * s * cos(t * tau) + F * sin(t * tau)
            x = X * s * sin(t * tau) - F * cos(t * tau)
            if heavy:
                p.bar(c, c + z * 0.037, 0.013, iron)
                basket(p, c - Z * 0.038 + z * 0.037, x, Z, z, 0.102)
            else:
                basin(p, c + z * 0.009, x, Z, z, 0.046)
                p.bead(c - z * 0.003 + Z * 0.067, 0.0067, gold)
        p.done()
    for heavy in (False, True):
        p = Mount("flask" if heavy else "tile", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.083,
            0.109 if heavy else 0.068,
            0.669,
            s,
            wet,
            copper,
        )
        if heavy:
            flask(p, c + z * 0.029, x, y, z, 0.071)
            p.bar(c - x * 0.047, c + x * 0.047, 0.008, iron)
        else:
            for j in (-1, 0, 1):
                k = c + x * 0.027 * j - z * 0.004 * abs(j)
                p.gem(
                    k, x * 0.016 + y * 0.024, x * 0.016 - y * 0.024, z * 0.012, chalk, 4
                )
                p.gem(
                    k + z * 0.009,
                    x * 0.014 + y * 0.02,
                    x * 0.014 - y * 0.02,
                    z * 0.005,
                    (blue, salt, wet)[j],
                    4,
                )
                p.bead(k + y * 0.012 + z * 0.013, 0.0029, copper)
        p.done()

finish("sava-gear.glb")
