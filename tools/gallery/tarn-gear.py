"""Run Blender -b -t 1 -P this_file -- tarn-widow.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("658b0ed478b936dcacf8b7e2bb78fbe2ba5412053b22c842732dce756f133722")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

jet = material("Blue-black forge glass", (0.014, 0.021, 0.024), 0.547, 0.236)
rust = material("Lamp wick", (0.394, 0.123, 0.042), 0.276, 0.347)


def wheel(p, c, x, y, z, r):
    p.ring(c, x * r, y * r, 0.128 * r, copper)
    for j in range(6):
        d = x * cos(j * tau / 6) + y * sin(j * tau / 6)
        p.bar(c, c + d * r * 0.911, 0.061 * r, steel)
        p.bead(c + d * r * 1.034, 0.146 * r, gold)
    p.gem(c, x * 0.281 * r, y * 0.281 * r, z * 0.211 * r, iron, 6)
    p.gem(c + z * 0.219 * r, x * 0.127 * r, y * 0.127 * r, z * 0.084 * r, gold, 6)


def key(p, c, x, y, z, r):
    p.ring(c + y * r * 0.441, x * 0.192 * r, y * 0.22 * r, r * 0.052, gold, 14)
    p.bar(c + y * r * 0.28, c - y * r * 0.684, 0.067 * r, steel)
    for j in (1, 2):
        t = c - y * r * (0.237 + 0.181 * j)
        p.bar(t, t + x * r * (0.191 + 0.061 * j), 0.058 * r, gold)
    p.gem(c + y * r * 0.181, x * 0.11 * r, y * 0.082 * r, z * 0.099 * r, iron)


def token(p, c, x, y, z, r):
    p.gem(c, x * r * 0.79, y * r, z * r * 0.194, copper, 6)
    p.gem(c + z * r * 0.178, x * r * 0.626, y * r * 0.804, z * r * 0.057, jet, 6)
    p.ring(c + z * r * 0.239, x * r * 0.244, y * r * 0.311, 0.039 * r, gold, 12)
    for j in (-1, 1):
        p.bead(c + z * r * 0.211 + y * r * 0.554 * j, 0.08 * r, steel)


q = F * 0.042 + Z * 2.047
for heavy in (False, True):
    p = Mount("keeper" if heavy else "duty", "Head")
    band = p.crown(
        q,
        X * 0.122,
        F * 0.129,
        0.042 if heavy else 0.031,
        jet,
        gold,
        lambda u, v: (1 - 0.101 * v, v - 0.42 + 0.119 * sin(tau * u * 2)),
    )
    for j in range(17):
        t = j / 17
        x = X * cos(t * tau) - F * sin(t * tau)
        z = F * cos(t * tau) + X * sin(t * tau)
        c = band(t, 0.571)
        if heavy:
            for h in (-1, 1):
                a = (Z + x * h * 0.839).normalized()
                p.gem(
                    c + z * 0.01 + Z * 0.017 + x * h * 0.017,
                    a.cross(z) * 0.012,
                    a * 0.036,
                    z * 0.009,
                    jet if h < 0 else iron,
                    6,
                )
                p.bar(c + z * 0.016, c + z * 0.019 + a * 0.046, 0.0019, copper)
        p.bead(c + z * 0.009, 0.0065, rust if heavy else steel)
    t = 0.047
    if heavy:
        wheel(p, band(t, 0.517) + F * 0.024 + Z * 0.013, X, Z, F, 0.032)
    else:
        token(p, band(t, 0.517) + F * 0.014, X, Z, F, 0.026)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.049 + Z * 0.061
    for heavy in (False, True):
        p = Mount("grate" if heavy else "token", a)
        cap = p.plate(q, X * 0.147 * s, F * 0.16, Z * 0.093, iron)
        for v in (0.388, 0.646):
            p.line(lambda t: cap(t, v), 0.004, copper, 36)
        for k in range(9):
            t = k / 9
            z = X * s * cos(t * tau) + F * sin(t * tau)
            x = X * s * sin(t * tau) - F * cos(t * tau)
            c = cap(t, 0.593)
            if heavy:
                q0 = c - Z * 0.031
                p.gem(
                    q0, x * 0.062 + Z * 0.074, x * 0.062 - Z * 0.074, z * 0.014, coal, 4
                )
                for i in range(5):
                    t0 = q0 + z * 0.016 + x * 0.017 * (i - 2)
                    p.bar(
                        t0 - Z * 0.04, t0 + Z * 0.037, 0.0041, steel if i % 2 else iron
                    )
                for j in (-1, 1):
                    t0 = q0 + z * 0.016 + Z * 0.039 * j
                    p.bar(t0 - x * 0.039, t0 + x * 0.039, 0.005, copper)
                p.bead(q0 - Z * 0.058, 0.0073, rust)
            else:
                p.ring(c + z * 0.014, x * 0.016, Z * 0.013, 0.0041, steel, 13)
                token(p, c - Z * 0.046 + z * 0.014, x, Z, z, 0.041)
        p.done()
    for heavy in (False, True):
        p = Mount("wheel" if heavy else "key", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.084,
            0.102 if heavy else 0.075,
            0.676,
            s,
            jet,
            copper,
        )
        if heavy:
            p.gem(c, x * 0.031, y * 0.031, z * 0.023, iron, 6)
            wheel(p, c + z * 0.021, x, y, z, 0.048)
        else:
            key(p, c + z * 0.009, x, y, z, 0.064)
        p.done()

finish("tarn-gear.glb")
