"""Run Blender -b -t 1 -P this_file -- gorath-of-the-glove.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("8b7952809a5c357b1fc338552c62978dd7c31273201c00396b2337d6be425495")
cloth = material("Funeral silk", (0.12, 0.013, 0.029))
iron = material("Funerary silver", (0.063, 0.062, 0.079), 0.711, 0.374)
gold = material("Gilt cord", (0.63, 0.307, 0.072), 0.731, 0.309)
bronze = material("Recast bells", (0.319, 0.176, 0.082), 0.711, 0.374)
cream = material("Old veil", (0.61, 0.482, 0.323))
jet = material("Jet", (0.009, 0.008, 0.017), 0.273, 0.238)


def bell(p, q, x, y, z, h):
    def cup(u, v):
        r, k = section(
            v,
            [
                (0.021, 1),
                (0.62, 0.78),
                (0.69, 0.24),
                (1, -0.67),
                (1.05, -0.77),
                (0.85, -0.77),
                (0.53, 0.23),
                (0.083, 0.67),
            ],
        )
        return q + h * (z * k + (x * cos(tau * u) + y * sin(tau * u)) * r * 0.765)

    p.grid(cup, 12, 7, bronze)
    p.ring(q - z * h * 0.65, x * 0.737 * h, y * 0.737 * h, 0.113 * h, gold, 12)
    p.bar(q, q - z * h * 0.95, 0.105 * h, jet)
    p.bead(q - z * h, 0.235 * h, gold)


# The loop and bell house sit on the ferrule. The face on the glove stays clear.
q = -X * 0.041 + F * 0.113 + Z * 1.533
x = (X + 0.22 * Z).normalized()
z = (Z - 0.22 * X).normalized()
p = Mount("loop", "Stump")
for j in range(3):

    def cord(t):
        a = t * tau
        return (
            q
            + (x * sin(a) + F * cos(a)) * (0.087 + 0.006 * cos(12 * a + j * tau / 3))
            + z * 0.009 * sin(12 * a + j * tau / 3)
        )

    p.line(cord, 0.0066, [gold, cream, cloth][j], 108, z)
for i in range(12):
    a = i * tau / 12
    e = x * cos(a) - F * sin(a)
    c = q + (x * sin(a) + F * cos(a)) * 0.092
    p.ring(c - z * 0.018, e * 0.014, z * 0.018, 0.003, gold, 12)
    p.gem(c - z * 0.043, e * 0.009, z * 0.018, (x * sin(a) + F * cos(a)) * 0.01, jet)
p.done()
p = Mount("tower", "Stump")
p.plate(q, x * 0.093, F * 0.093, z * 0.048, iron)
for i in range(6):
    a = i * tau / 6
    d = x * cos(a) + F * sin(a)
    e = -x * sin(a) + F * cos(a)
    base = q + d * 0.073 + z * 0.026
    p.bar(base, base + 0.104 * z, 0.011, bronze)
    p.line(
        lambda t: q
        + 0.073 * (x * cos(a + t * tau / 6) + F * sin(a + t * tau / 6))
        + z * (0.086 + 0.052 * sin(t * pi)),
        0.006,
        gold,
        16,
        d,
    )
bell(p, q + z * 0.086, x, F, z, 0.048)
p.grid(
    lambda u, v: q
    + z * (0.129 + 0.101 * v)
    + 0.097 * (1 - v) * (x * cos(u * tau) + F * sin(u * tau)),
    12,
    6,
    iron,
)
for i in range(6):
    a = i * tau / 6
    p.bar(q + 0.096 * (x * cos(a) + F * sin(a)) + 0.13 * z, q + 0.232 * z, 0.004, gold)
p.bead(q + 0.236 * z, 0.013, gold)
p.ring(q + 0.128 * z, 0.096 * x, 0.096 * F, 0.005, gold)
p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = "Glove" if s < 0 else "Hand.1"
    q = joint(a) + X * s * (0.034 if s < 0 else 0.072) + F * 0.029 + Z * 0.037
    r = 0.183 if s < 0 else 0.134
    for heavy in (False, True):
        p = Mount("peal" if heavy else "sash", a)
        shape = p.plate(q, X * s * r, F * r, Z * r * 0.683, iron if heavy else cloth)
        for v in (0.354, 0.573, 0.756):
            p.line(lambda t: shape(t, v), 0.0047, gold, 42)
        for i in range(9):
            u = i / 9
            x = X * s * cos(tau * u) + F * sin(tau * u)
            y = -X * s * sin(tau * u) + F * cos(tau * u)
            base = shape(u, 0.741)
            if heavy:
                p.line(lambda t: shape(u, 0.081 + t * 0.605), 0.006, bronze, 10, x)
                bell(
                    p, base + x * 0.012 - Z * 0.028, x, y, Z, 0.038 if s < 0 else 0.028
                )
            else:

                def ribbon(t, v):
                    return (
                        base
                        + x * (0.042 * v + 0.015 * sin(v * 8 + i))
                        + y * (t - 0.5) * 0.061
                        - Z * ((0.189 + 0.042 * sin(i * 7)) * v - 0.046 * v * (t - 0.5))
                    )

                p.grid(ribbon, 5, 13, cloth if i % 2 else cream, False)
                for t in (0.091, 0.91):
                    p.line(lambda v: ribbon(t, v), 0.002, gold, 12, x)
                p.bead(base + x * 0.012, 0.013, jet)
        p.done()
    for heavy in (False, True):
        p = Mount("toll" if heavy else "vow", b)
        r = 0.129 if s < 0 else 0.041
        m = 0.042 if s < 0 else 0.023
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            r,
            0.101 if heavy else 0.055,
            0.654,
            s,
            bronze if heavy else cloth,
            gold,
        )
        if heavy:
            p.ring(at, x * m, y * m, 0.005, gold)
            bell(p, at + z * m * 0.684, x, z, -y, m)
            for sign in (-1, 1):
                p.gem(
                    at + x * m * sign + z * 0.005,
                    x * m * 0.28,
                    y * m * 0.53,
                    z * 0.014,
                    jet,
                )
        else:
            for sign in (-1, 1):
                p.ring(
                    at + x * sign * 0.438 * m + z * 0.006,
                    x * m * 0.649,
                    (y + 0.283 * sign * z) * m * 0.649,
                    0.004,
                    gold if sign < 0 else cream,
                )
        p.done()
finish("gorath-gear.glb")
