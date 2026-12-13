"""Run Blender -b -t 1 -P this_file -- iolan-reed.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("3881b8e3799b7d46e08d4af5b92dbbd8b4f14afd51b54d2b9d77d1c8b657dde2")
ivory = material("Ferry pearl", (0.617, 0.423, 0.302), 0.267, 0.281)
gold = material("Votive gold", (0.591, 0.298, 0.087), 0.709, 0.278)
leaf = material("Willow", (0.038, 0.103, 0.053))
umber = material("Husk", (0.121, 0.056, 0.028))
red = material("Garnet", (0.262, 0.041, 0.012), 0.341, 0.311)
bronze = material("Toll bowl", (0.246, 0.116, 0.031), 0.624, 0.394)
iron = material("Blackened bronze", (0.044, 0.026, 0.014), 0.703, 0.381)
teal = material("River blue", (0.012, 0.094, 0.103))
shine = material("Foam", (0.176, 0.419, 0.341), 0.227, 0.271)


def acorn(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * r * 1.33, bronze, 11)
    p.gem(c + z * r * 0.69, x * r * 1.077, y * r * 1.077, z * r * 0.577, gold, 10)
    for j in range(8):
        a = tau * j / 8
        p.bead(c + r * (x * cos(a) + y * sin(a) + z * 0.546), r * 0.16, umber)
    p.bar(c + z * r, c + z * r * 1.67, 0.0024, umber)


def oak(p, c, x, y, z, r):
    def shape(u, v):
        h = tau * u
        w = (1 + 0.177 * sin(v * pi * 9)) * sin(pi * v) ** 0.637
        return c + r * (
            v * y
            + x * 0.316 * w * cos(h)
            + z * (0.057 * w * sin(h) + 0.091 * sin(v * pi))
        )

    p.grid(shape, 9, 17, leaf)
    p.line(lambda t: shape(0.25, t), 0.00181, gold, 14)


# Keep the brow clear under the forked horn on his left.
c = F * 0.032 + Z * 1.858
p = Mount("bough", "Head")


def arch(u):
    a = u * tau
    return c + X * 0.111 * sin(a) + F * 0.121 * cos(a) + Z * 0.013 * cos(a)


for j in (-1, 1):
    p.line(lambda t: arch(t) + Z * 0.0047 * j, 0.0036, bronze, 54)
for j in range(15):
    q = arch(0.242 + j * 0.047)
    oak(p, q, X, F * 0.221 + Z * 0.876, X * -0.4 + F * 0.816, 0.048 + 0.023 * sin(j))
    p.bead(q, 0.0079, ivory)
acorn(p, arch(-0.066) + F * 0.009, X, F, Z, 0.015)
p.done()
p = Mount("payment", "Head")
band = p.crown(
    c,
    X * 0.112,
    F * 0.124,
    0.037,
    iron,
    gold,
    lambda u, v: (1 + 0.077 * v, v - 0.061 + 0.263 * cos(tau * u)),
)
for j in range(13):
    t = (j - 1) / 13
    h = band(t, 0.979)
    x = X * cos(tau * t) - F * sin(tau * t)
    y = X * sin(tau * t) + F * cos(tau * t)
    h += y * 0.008
    q = h + Z * (0.059 + 0.026 * cos(6 * tau * t))
    p.bar(h, q, 0.0051, bronze)
    for i in (-1, 1):
        p.line(lambda t: h.lerp(q, t) + x * i * 0.024 * sin(pi * t), 0.0031, gold, 9)
    p.gem(q, x * 0.009, y * 0.009, Z * 0.021, red)
acorn(p, band(0, 0.459) + F * 0.019, X, F, Z, 0.019)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    p = Mount("shell", arm)
    c = a + X * 0.059 * side + F * 0.017 + Z * 0.021
    shoulder = p.plate(c, X * 0.116, F * 0.119, Z * 0.087, teal)
    p.rim(lambda t: shoulder(t, 0.695), 0.0041, bronze)
    for j in range(12):
        angle = j / 12
        x = X * cos(angle * tau) + F * sin(angle * tau)
        y = x.cross(Z)
        q = shoulder(angle, 0.617)
        p.gem(q - Z * 0.011, y * 0.029, x * 0.016, Z * 0.049, ivory, 10)
        p.bead(q + x * 0.014, 0.0067, gold)
    p.done()
    p = Mount("portage", arm)
    c += X * side * 0.013 + Z * 0.036
    for j in range(3):
        h = c + X * side * 0.009 * j - Z * j * 0.033
        plate = p.plate(h, X * (0.13 + 0.007 * j), F * 0.126, Z * 0.081, iron)
        p.rim(lambda t: plate(t, 0.668), 0.0051, gold)
    q = c + F * 0.144 - Z * 0.027
    p.ring(q, X * 0.042, Z * 0.044, 0.0057, gold)
    acorn(p, q, X, F, Z, 0.027)
    for j in range(5):
        q = plate(j / 16 if side > 0 else 0.5 - j / 16, 0.479)
        oak(p, q, F, -Z, X * side, 0.086 + 0.037 * sin(j))
    p.done()
    p = Mount("current", wrist)
    q, x, y, z = p.sleeve(
        b - Z * 0.042, d - Z * 0.042, 0.111, 0.099, 0.671, side, teal, ivory
    )
    for i in (-1, 1):
        p.line(
            lambda t: q
            + x * 0.059 * (2 * t - 1)
            + y * 0.016 * (sin(5 * t) + i * 0.71)
            - z * 0.011 * (2 * t - 1) ** 2,
            0.0038,
            gold,
            15,
            z,
        )
    p.gem(q + z * 0.008, x * 0.014, y * 0.02, z * 0.014, shine, 9)
    p.done()
    p = Mount("fare", wrist)
    q, x, y, z = p.sleeve(
        b - Z * 0.042, d - Z * 0.042, 0.115, 0.146, 0.588, side, iron, bronze
    )
    for j in (-1, 1):
        p.bar(
            q + x * 0.048 * j - y * 0.059, q + x * 0.048 * j + y * 0.059, 0.0047, gold
        )
    p.gem(q, x * 0.053, y * 0.056, z * 0.014, bronze, 12)
    p.ring(q + z * 0.009, x * 0.048, y * 0.051, 0.0052, gold)
    acorn(p, q + z * 0.021, x, z, y, 0.021)
    p.done()
finish("iolan-gear.glb")
