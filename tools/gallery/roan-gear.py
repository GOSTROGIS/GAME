"""Run Blender -b -t 1 -P this_file -- roan-drel.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("c1c705b67748bcc4f15a593d87470b437ba5a7cb8b91fc0db44cbc103c256043")
bronze = material("Oxidised bronze", (0.106, 0.176, 0.144), 0.689, 0.421)
gold = material("River gold", (0.446, 0.273, 0.077), 0.736, 0.301)
shell = material("Reed shell", (0.527, 0.423, 0.234))
salt = material("Pearl", (0.561, 0.635, 0.534), 0.241, 0.187)
water = material("Deep water", (0.023, 0.106, 0.154), 0.484, 0.139)
rope = material("Wet jute", (0.228, 0.143, 0.061))
skin = material("Eel hide", (0.051, 0.079, 0.061))
reed = material("Marsh straw", (0.387, 0.244, 0.112))


def conch(p, c, x, y, z, r):
    # Whorls expand continuously towards the open, flared lip.
    def path(t):
        a = t * tau * 2.58 - 0.84
        return c + r * (
            (x * cos(a) + y * sin(a)) * (0.039 + 0.532 * t * t)
            + z * (0.258 - 0.212 * t)
        )

    def tube(u, t):
        a = t * tau * 2.58 - 0.84
        d = x * cos(a) + y * sin(a)
        w = 0.046 + 0.254 * t**1.37 + 0.086 * t**14
        return path(t) + (d * cos(u * tau) + z * sin(u * tau)) * r * w * (
            1 + 0.036 * cos(t * tau * 34)
        )

    p.grid(tube, 13, 78, shell)
    for j in range(10):
        v = 0.63 + j * 0.039
        p.line(lambda t: tube(t, v), r * 0.021, bronze if j % 3 == 0 else salt, 16, z)
    a = 2.58 * tau - 0.84
    d = x * cos(a) + y * sin(a)
    k = y * cos(a) - x * sin(a)
    p.ring(path(1), d * 0.376 * r, z * 0.376 * r, r * 0.054, gold, 24)
    p.gem(
        path(1) - k * r * 0.019, d * r * 0.354, z * r * 0.354, k * r * 0.062, water, 15
    )
    p.bead(path(0), r * 0.119, salt)
    p.bead(path(1) + k * 0.06 * r - z * 0.11 * r, r * 0.171, salt)


def floatglass(p, c, x, y, z, r):
    p.gem(c, x * r * 0.669, y * r * 0.848, z * r * 0.659, water, 14)
    for i in range(5):
        a = i * tau / 5
        d = x * cos(a) + z * sin(a)
        p.line(
            lambda t: c + r * (d * 0.697 * sin(t * pi) + y * 0.865 * cos(t * pi)),
            r * 0.043,
            rope,
            16,
            x,
        )
    p.ring(c, x * r * 0.683, z * r * 0.679, 0.057 * r, gold, 21)
    p.ring(c + y * 0.861 * r, x * r * 0.162, y * r * 0.218, 0.071 * r, bronze, 13)
    p.bead(c + z * 0.574 * r + y * 0.339 * r - 0.181 * x * r, r * 0.081, salt)


def ripple(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * r * 0.272, water, 18)
    for j, v in enumerate((0.293, 0.449, 0.737, 0.989)):
        p.ring(
            c + z * r * (0.284 - 0.042 * j),
            x * r * v,
            y * r * v,
            r * 0.035,
            salt if j % 2 == 0 else gold,
            22,
        )
    p.bead(c + z * r * 0.404, 0.17 * r, salt)


for heavy in (False, True):
    p = Mount("echo" if heavy else "shell", "Head")
    # Roan holds the carved shell at his right ear. The matching piece
    # goes over the opposite temple, leaving the listening pose clear.
    if heavy:
        q = X * 0.002 + F * 0.045 + Z * 2.052
        loop = p.crown(
            q,
            X * 0.139,
            F * 0.147,
            0.051,
            skin,
            gold,
            lambda u, v: (1 - 0.117 * v, v - 0.523 + 0.226 * sin(3 * u * tau)),
        )
        for j in range(24):
            p.bead(
                loop(j / 24, 0.489), 0.011 if j % 2 else 0.006, salt if j % 2 else gold
            )
        ripple(p, loop(0, 0.522) + F * 0.012, X, Z, F, 0.043)
        for h in (-1, 1):
            conch(p, loop(0.106 * h, 0.6) + F * 0.009, X * h, Z, F, 0.044)
    else:
        c = X * 0.094 + F * 0.138 + Z * 2.045
        z = (X + F).normalized()
        x = (X - F).normalized()
        p.bar(c - z * 0.048 - X * 0.021, c + z * 0.012, 0.006, bronze)
        p.plate(c, x * 0.054, Z * 0.052, z * 0.013, skin)
        conch(p, c + z * 0.011, x, Z, z, 0.059)
        for j in range(5):
            p.bead(c + x * 0.033 + Z * (0.011 * j - 0.028), 0.006, salt)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    q = joint(a) + X * s * 0.054 + Z * 0.079
    for heavy in (False, True):
        p = Mount("spiral" if heavy else "float", a)
        cap = p.plate(
            q, X * s * 0.179, F * 0.176, Z * 0.088, bronze if heavy else skin, 42
        )
        for v in (0.479, 0.641, 0.722):
            p.line(lambda t: cap(t, v), 0.004, reed if heavy else rope, 49)
        for j in range(11):
            u = (j - 5) / 13
            x = F * cos(tau * u) - X * s * sin(tau * u)
            z = X * s * cos(tau * u) + F * sin(tau * u)
            at = cap(u, 0.626)
            p.line(
                lambda t: cap(u + t * 0.086, 0.024 + 0.568 * t),
                0.0032,
                gold if heavy else reed,
                14,
                x,
            )
            p.bead(at, 0.009, gold)
            if heavy:
                c = at + z * 0.019 - Z * 0.019
                p.bar(c - z * 0.032, c, 0.011, bronze)
                conch(p, c, x, Z, z, 0.063)
            else:
                p.bar(at, at + z * 0.009 - Z * 0.023, 0.004, gold)
                floatglass(p, at + z * 0.009 - Z * 0.042, x, Z, z, 0.035)
        p.bead(q + Z * 0.088, 0.014, salt)
        p.done()
    for heavy in (False, True):
        p = Mount("glass" if heavy else "drops", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint(hand),
            0.084,
            0.103 if heavy else 0.057,
            0.681,
            s,
            skin if heavy else rope,
            bronze,
        )
        if heavy:
            ripple(p, c + z * 0.007, x, y, z, 0.057)
        else:
            for j in (-1, 0, 1):
                at = c + x * j * 0.021 - z * 0.004 * abs(j)
                p.ring(at, x * 0.012, y * 0.016, 0.003, gold, 15)
                p.gem(at, x * 0.009, y * 0.013, z * 0.009, water if j else salt, 8)
        p.done()
finish("roan-gear.glb")
