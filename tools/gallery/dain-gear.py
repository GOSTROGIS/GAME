"""Run Blender -b -t 1 -P this_file -- dain-coal.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("757e70d7a33b8ffdf5f1a2acb6163a51e124fc28cc80a7dc988b546454486c99")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

ash = material("Grey felt", (0.249, 0.221, 0.183))
clay = material("Covered jar", (0.311, 0.097, 0.038))


def sieve(p, c, x, y, z, r):
    p.gem(c, x * 0.956 * r, y * 0.956 * r, z * 0.026 * r, coal, 18)
    for j in (-1, 1):
        p.ring(
            c + z * r * 0.047 * j,
            x * r,
            y * r,
            0.068 * r,
            copper if j > 0 else steel,
            19,
        )
    for j in range(-4, 5):
        h = j * 0.2
        w = (1 - h * h) ** 0.5
        for a, b, d in ((x, y, 0.057), (y, x, 0.088)):
            p.bar(
                c + r * (a * h + b * w + z * d),
                c + r * (a * h - b * w + z * d),
                r * 0.018,
                steel,
            )
    for j in (-1, 1):
        p.bead(c + x * j * r + z * 0.083 * r, 0.092 * r, gold)


def flue(p, c, x, y, z, r):
    # Three stacked lips shield the opening and hold the gauze.
    for i in range(3):
        q = c + y * (i - 1) * 0.419 * r
        p.plate(
            q,
            x * 0.646 * r,
            z * 0.619 * r,
            y * 0.26 * r,
            iron if i % 2 else leather,
            18,
        )
        p.ring(q, x * 0.633 * r, z * 0.601 * r, 0.042 * r, steel, 17)
        for j in range(4):
            t = j * tau / 4
            k = q + (x * cos(t) + z * sin(t)) * 0.519 * r
            p.bar(k, k + y * 0.431 * r, 0.062 * r, copper)
    sieve(p, c + y * 0.891 * r, x, z, y, 0.514 * r)


def flask(p, c, x, y, z, r):
    def vessel(u, v):
        h, w = section(
            v,
            [
                (-0.791, 0.042),
                (-0.774, 0.448),
                (-0.557, 0.522),
                (0.331, 0.588),
                (0.521, 0.392),
                (0.632, 0.287),
                (0.688, 0.36),
                (0.697, 0.01),
            ],
        )
        return c + r * (y * h + (x * cos(tau * u) + z * sin(tau * u)) * w)

    p.grid(vessel, 17, 14, clay)
    for v in (0.176, 0.529, 0.813):
        p.line(lambda t: vessel(t, v), 0.054 * r, coal, 18, y)
    p.gem(c + y * 0.782 * r, x * 0.291 * r, z * 0.291 * r, y * 0.111 * r, ash)
    p.ring(c + y * 0.817 * r, x * 0.316 * r, z * 0.316 * r, 0.054 * r, gold)


q = Z * 2.049 + F * 0.046
for heavy in (False, True):
    p = Mount("hood" if heavy else "filter", "Head")
    band = p.crown(
        q,
        X * 0.108,
        F * 0.119,
        0.042,
        ash if heavy else iron,
        copper,
        lambda u, v: (1 - 0.094 * v, v - 0.56 + 0.093 * cos(3 * tau * u)),
    )
    if heavy:
        p.plate(q + Z * 0.028, X * 0.166, F * 0.166, Z * 0.049, iron)
        p.ring(q + Z * 0.035, X * 0.163, F * 0.163, 0.006, steel, 31)
        flue(p, q + Z * 0.105, X, Z, F, 0.071)
        for i in range(11):
            a = tau * i / 11
            d = X * cos(a) + F * sin(a)
            p.bar(q + d * 0.116, q + d * 0.053 + Z * 0.097, 0.0041, copper)
            p.bead(q + d * 0.139 + Z * 0.048, 0.0061, gold)
    else:
        for i in range(12):
            t = i / 12 + 0.037
            x = X * cos(t * tau) - F * sin(t * tau)
            z = F * cos(t * tau) + X * sin(t * tau)
            sieve(p, band(t, 0.471) + z * 0.006, x, Z, z, 0.029 if i == 0 else 0.019)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.046 + Z * 0.062
    for heavy in (False, True):
        p = Mount("flue" if heavy else "sieve", a)
        cap = p.plate(q, X * s * 0.151, F * 0.163, Z * 0.088, leather)
        for v in (0.309, 0.611):
            p.line(lambda t: cap(t, v), 0.0046, copper, 36)
        if heavy:
            for j in (-1, 0, 1):
                c = q + X * s * 0.058 + F * j * 0.079 + Z * 0.071
                flue(p, c, X, Z, F, 0.059 if j else 0.076)
                p.bar(c - Z * 0.061, c - Z * 0.105, 0.021, iron)
        for j in range(9):
            t = j / 9
            c = cap(t, 0.62)
            x = F * cos(t * tau) - X * s * sin(t * tau)
            z = F * sin(t * tau) + X * s * cos(t * tau)
            if heavy:
                p.gem(
                    c - Z * 0.014,
                    x * 0.051 - Z * 0.057,
                    x * 0.051 + Z * 0.057,
                    z * 0.011,
                    iron,
                    4,
                )
                p.bead(c + z * 0.014, 0.0079, copper)
            else:
                p.bar(c, c + z * 0.022 - Z * 0.019, 0.007, gold)
                sieve(p, c + z * 0.022 - Z * 0.019, x, Z, z, 0.045)
        p.done()
    for heavy in (False, True):
        p = Mount("jar" if heavy else "dust", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.082,
            0.108 if heavy else 0.065,
            0.67,
            s,
            wool,
            copper,
        )
        if heavy:
            flask(p, c + z * 0.034, x, y, z, 0.063)
            p.bar(c - x * 0.039, c + x * 0.039, 0.011, iron)
        else:
            p.gem(c, x * 0.032 + y * 0.032, x * 0.032 - y * 0.032, z * 0.012, ash, 4)
            sieve(p, c + z * 0.014, x, y, z, 0.03)
        p.done()

finish("dain-gear.glb")
