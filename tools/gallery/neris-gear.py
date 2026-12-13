"""Run Blender -b -t 1 -P this_file -- neris-thorn.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("2d31055758ed9e84a7decb98092a86c8eb77ce8fd48d786268e9eccd8c863156")
iron = material("Causeway iron", (0.073, 0.082, 0.084), 0.718, 0.322)
brass = material("Spent shell", (0.499, 0.284, 0.101), 0.783, 0.31)
reed = material("Dried reed", (0.184, 0.153, 0.057))
twine = material("Rescue rope", (0.466, 0.301, 0.163))
oxide = material("Red wash", (0.238, 0.044, 0.013))
drop = material("Smoky glass", (0.103, 0.196, 0.232), 0.42, 0.116)
silver = material("Sight line", (0.506, 0.522, 0.51), 0.819, 0.209)


def peg(p, c, x, y, z, r):
    p.bar(c - y * r * 0.67, c + y * r * 0.67, r * 0.101, twine)
    p.gem(c + y * r * 0.7, x * r * 0.144, y * r * 0.235, z * r * 0.143, oxide)
    for j in (-1, 0, 1):
        p.ring(c + y * r * j * 0.236, x * r * 0.111, z * r * 0.111, r * 0.035, iron, 10)


def float_pin(p, c, x, y, z, r):
    p.gem(c, x * 0.502 * r, y * r, z * 0.502 * r, brass, 13)
    for sign in (-1, 1):
        p.bead(c + y * r * 0.859 * sign, 0.162 * r, oxide)
        p.ring(
            c + y * r * 0.197 * sign, x * 0.522 * r, z * 0.522 * r, 0.057 * r, iron, 16
        )
    p.ring(c + y * r, x * r * 0.189, y * r * 0.199, r * 0.059, silver, 13)


q = X * 0.011 + Z * 2.05 + F * 0.037
for heavy in (False, True):
    p = Mount("lens" if heavy else "reed", "Head")
    shape = p.crown(
        q,
        X * 0.145,
        F * 0.16,
        0.058 if heavy else 0.028,
        iron if heavy else reed,
        brass,
        lambda u, v: (1 - 0.071 * v, v - 0.443 + 0.091 * cos(tau * 3 * u)),
    )
    if heavy:
        at = shape(0.073, 0.483)
        x = (X * 0.919 - F * 0.39).normalized()
        w = (F * 0.919 + X * 0.39).normalized()
        p.gem(at, x * 0.052, Z * 0.052, w * 0.019, iron, 17)
        p.ring(at + w * 0.014, x * 0.045, Z * 0.045, 0.007, brass)
        p.gem(at + w * 0.02, x * 0.036, Z * 0.036, w * 0.023, drop, 16)
        for i in range(8):
            out = x * cos(tau * i / 8) + Z * sin(tau * i / 8)
            p.bead(at + out * 0.044 + w * 0.02, 0.004, silver)
        p.bar(at - x * 0.019 + w * 0.043, at + x * 0.018 + w * 0.043, 0.002, silver)
    else:
        for i in range(24):
            p.line(
                lambda t: shape((i + 0.9 * t) / 24, 0.521 + 0.384 * sin(tau * 0.5 * t))
                + 0.027 * Z * t,
                0.004,
                twine if i % 2 else reed,
                8,
            )
            p.bead(shape(i / 24, 0.47), 0.006, oxide)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * s * 0.054 + Z * 0.063
    for heavy in (False, True):
        p = Mount("pier" if heavy else "rush", a)
        guard = p.plate(q, X * s * 0.163, F * 0.159, Z * 0.104, iron)
        p.line(lambda t: guard(t, 0.724), 0.005, brass, 44)
        if heavy:
            # Trestles carry the vaulted deck between the two guard rims.
            p.line(lambda t: guard(t, 0.405), 0.007, oxide, 45)
            for i in range(13):
                u = i / 13
                x = F * sin(u * tau) + X * s * cos(u * tau)
                p.line(
                    lambda t: guard(u + t / 13, 0.733 - 0.274 * sin(t * pi))
                    + x * 0.007,
                    0.009,
                    brass,
                    17,
                )
                p.bar(guard(u, 0.746), guard(u, 0.746) - Z * 0.039, 0.013, iron)
                p.bead(guard(u, 0.706) + x * 0.011, 0.008, silver)
        else:
            for i in range(49):
                u = (i - 24) / 59
                at = guard(u, 0.69)
                x = F * sin(u * tau) + X * s * cos(u * tau)
                p.line(
                    lambda t: at
                    + 0.017 * x * sin(t * pi)
                    - Z * t * (0.096 + 0.029 * cos(13 * i)),
                    lambda t: 0.007 * (1 - 0.92 * t**3),
                    twine if i % 3 == 0 else reed,
                    9,
                    x,
                )
                if i % 7 == 0:
                    p.bead(at + x * 0.009, 0.01, oxide)
        p.done()
    for heavy in (False, True):
        p = Mount("buoy" if heavy else "peg", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.084,
            0.091 if heavy else 0.066,
            0.664,
            s,
            iron if heavy else oxide,
            brass,
        )
        if heavy:
            float_pin(p, at + z * 0.018, x, y, z, 0.048)
        else:
            for i in (-1, 0, 1):
                peg(p, at + x * i * 0.017, x, y, z, 0.046)
        p.done()
finish("neris-gear.glb")
