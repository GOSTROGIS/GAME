"""Run Blender -b -t 1 -P this_file -- dilla-crimp.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("d22f51f8aa9c3afdea0be4f9cf8058756d69ec429b847e0e0ec14ae6a22d9d46")
red = material("Baked apple", (0.389, 0.046, 0.017), 0.044, 0.279)
green = material("Orchard green", (0.102, 0.214, 0.047), 0.146, 0.371)
gold = material("Russet", (0.644, 0.359, 0.092), 0.611, 0.257)
brass = material("Draught stop", (0.331, 0.15, 0.036), 0.761, 0.294)
iron = material("Stove plate", (0.054, 0.061, 0.071), 0.633, 0.346)
tile = material("Enamel", (0.093, 0.289, 0.257), 0.242, 0.142)
ash = material("Cold ash", (0.142, 0.131, 0.111))
ember = material("Cherry glow", (0.763, 0.095, 0.012), 0.187, 0.196)
coal = material("Apple charcoal", (0.013, 0.009, 0.009))
x = X * 0.95106 - F * 0.30902
n = F * 0.95106 + X * 0.30902


def leaf(p, h, u, v, w, r):
    def blade(a, t):
        width = sin(pi * t) ** 0.766 * (1 + 0.069 * cos(36 * t)) * 0.386 * r
        return (
            h
            + u * width * cos(a * tau)
            + v * r * t
            + w * (0.147 * width * sin(a * tau) + 0.221 * r * sin(t * pi))
        )

    p.grid(blade, 8, 16, green)
    p.line(lambda t: blade(0.25, t), r * 0.024, gold, 13, u)


def apple(p, h, u, v, w, r):
    def fruit(a, t):
        b = t * pi
        width = r * sin(b) * (1 + 0.165 * cos(b) + 0.031 * sin(5 * tau * a))
        return (
            h
            + v * (r * 0.837 * cos(b) - 0.176 * r * cos(3 * b))
            + width * (u * cos(a * tau) + w * sin(a * tau))
        )

    p.grid(fruit, 15, 13, red)
    p.bar(h + v * r * 0.634, h + v * r * 1.29 + u * r * 0.162, 0.091 * r, coal)
    leaf(p, h + v * r * 1.113, u * 0.7 - v * 0.71, u * 0.71 + v * 0.7, w, r * 1.096)


def damper(p, h, u, v, w, r):
    p.gem(h, u * r, v * r, w * 0.012, iron, 13)
    p.ring(h + w * 0.012, u * r * 0.941, v * r * 0.941, 0.0043, brass)
    for j in (-1, 0, 1):
        t = h + u * j * 0.384 * r + w * 0.013
        p.bar(t - v * 0.588 * r, t + v * 0.588 * r, 0.071 * r, ember)
    p.bar(h - u * 0.664 * r + w * 0.014, h + u * 0.664 * r + w * 0.014, 0.092 * r, coal)
    p.bead(h + w * 0.021, 0.141 * r, gold)


c = Z * 2.046 + n * 0.01
p = Mount("pip", "Head")


def band(t):
    return (
        c
        + x * 0.122 * sin(tau * t)
        + n * 0.124 * cos(tau * t)
        + Z * 0.018 * cos(tau * t)
    )


p.line(band, 0.0096, green, 63)
p.line(lambda t: band(t) + Z * 0.007, 0.0034, gold, 63)
for j in range(12):
    d = x * sin(tau * j / 12) + n * cos(tau * j / 12)
    if not j % 3:
        apple(p, band(j / 12) + d * 0.009, Z.cross(d), Z, d, 0.021)
    else:
        p.gem(band(j / 12), Z.cross(d) * 0.009, Z * 0.017, d * 0.013, gold, 6)
p.done()
p = Mount("stove", "Head")
top = p.crown(
    c,
    x * 0.129,
    n * 0.132,
    0.049,
    iron,
    gold,
    lambda u, v: (1 - 0.196 * v, v - 0.419 + 0.294 * cos(tau * u)),
)
for j in range(12):
    d = x * sin(tau * j / 12) + n * cos(tau * j / 12)
    h = top(j / 12, 0.501) + d * 0.008
    if j % 3 == 0:
        damper(p, h, Z.cross(d), Z, d, 0.027)
    else:
        p.gem(h, Z.cross(d) * 0.014, Z * 0.019, d * 0.013, tile, 4)
p.done()
for sign in (-1, 1):
    arm = "Arm." + str(sign)
    wrist = "Forearm." + str(sign)
    b, d = joint(wrist), joint("Hand." + str(sign))
    q = joint(arm) + x * sign * 0.074 + Z * 0.013
    p = Mount("leaf", arm)
    top = p.plate(q, x * 0.129, n * 0.138, Z * 0.093, green)
    p.rim(lambda t: top(t, 0.603), 0.0041, gold)
    for j in range(10):
        a = tau * j / 10
        normal = x * cos(a) + n * sin(a)
        h = top(j / 10, 0.549)
        leaf(p, h, Z.cross(normal), -Z, normal, 0.103)
        if j % 2 == 0:
            apple(p, h + normal * 0.029, Z.cross(normal), Z, normal, 0.021)
    p.done()
    p = Mount("tile", arm)
    top = p.plate(q, x * 0.15, n * 0.148, Z * 0.109, iron)
    for v in (0.456, 0.668):
        p.rim(lambda t: top(t, v), 0.0059, gold)
    for j in range(13):
        a = tau * j / 13
        normal = x * cos(a) + n * sin(a)
        h = top(j / 13, 0.554)
        p.gem(h, Z.cross(normal) * 0.037, Z * 0.039, normal * 0.016, tile, 4)
        p.bead(h + normal * 0.016, 0.0079, gold)
    p.done()
    p = Mount("twig", wrist)
    h, u, v, w = p.sleeve(b, d, 0.082, 0.091, 0.706, sign, green, gold)
    for j in (-1, 0, 1):
        q = h + u * j * 0.023 + w * 0.004
        p.bar(q - v * 0.048, q + v * 0.044, 0.011, coal)
        p.bead(q + v * 0.043, 0.009, ash if j else ember)
    p.bar(h - u * 0.041 + w * 0.013, h + u * 0.041 + w * 0.013, 0.005, red)
    p.done()
    p = Mount("grate", wrist)
    h, u, v, w = p.sleeve(b, d, 0.088, 0.159, 0.596, sign, iron, gold)
    damper(p, h, u, v, w, 0.051)
    p.done()
finish("dilla-gear.glb")
