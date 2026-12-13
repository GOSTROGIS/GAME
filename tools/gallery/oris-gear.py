"""Run Blender -b -t 1 -P this_file -- oris-clegg.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("3546c0f8e8dfc46273547e0f25c685617f4a561b50571f785437ed54047ac6ef")
cord = material("Tarred rope", (0.031, 0.017, 0.018), 0.079, 0.591)
hemp = material("New hemp", (0.368, 0.196, 0.069), 0.156, 0.478)
brass = material("Weathered brass", (0.481, 0.277, 0.089), 0.617, 0.28)
iron = material("Iron tyre", (0.051, 0.043, 0.051), 0.642, 0.364)
slate = material("Chapel slate", (0.144, 0.163, 0.162), 0.289, 0.515)
silver = material("Pewter inscription", (0.512, 0.492, 0.437), 0.638, 0.315)
red = material("Chestnut", (0.123, 0.034, 0.016), 0.149, 0.423)
flower = material("Forget-me-not", (0.082, 0.156, 0.461), 0.273, 0.31)


def blossom(p, h, x, y, z, r):
    for j in range(5):
        a = j * tau / 5
        d = x * cos(a) + y * sin(a)
        p.gem(
            h + d * r * 0.599,
            d * r * 0.559,
            z.cross(d) * r * 0.378,
            z * r * 0.217,
            flower,
            6,
        )
    p.bead(h + z * r * 0.213, r * 0.281, brass)


def wheel(p, h, x, y, z, r):
    for j in range(8):
        a = j * tau / 8
        p.bar(h, h + (x * cos(a) + y * sin(a)) * r, r * 0.056, hemp)
    p.gem(h, x * r * 0.239, y * r * 0.239, z * r * 0.224, red, 10)
    p.ring(h, x * r, y * r, r * 0.143, iron)
    p.ring(h + z * r * 0.116, x * r, y * r, r * 0.041, brass)
    p.bead(h + z * r * 0.226, r * 0.106, silver)


c = F * 0.021 + Z * 2.173
p = Mount("coil", "Head")


def loop(t, k):
    u = t * tau
    return (
        c
        + (X * 0.184 * sin(u) + F * 0.188 * cos(u)) * (1 + 0.054 * cos(19 * u + k))
        + Z * (0.011 * sin(19 * u + k) + 0.019 * cos(u))
    )


for k in range(3):
    p.line(lambda t: loop(t, tau * k / 3), 0.0113, hemp if k == 0 else cord, 143)
h = loop(0, 0)
blossom(p, h + F * 0.016, X, Z, F, 0.036)
p.done()
p = Mount("cairn", "Head")
top = p.crown(
    c,
    X * 0.184,
    F * 0.194,
    0.067,
    iron,
    brass,
    lambda u, v: (1 - 0.121 * v, v - 0.416 + 0.246 * cos(tau * u)),
)
for j in range(18):
    h = top(j / 18, 0.606)
    d = X * sin(j * tau / 18) + F * cos(j * tau / 18)
    x = Z.cross(d)
    p.gem(h, x * 0.028, Z * (0.038 + 0.014 * cos(j * tau / 3)), d * 0.024, slate, 7)
    if j % 3 == 0:
        blossom(p, h + d * 0.022, x, Z, d, 0.017)
    else:
        p.bar(h + d * 0.024 + Z * 0.014, h + d * 0.024 - Z * 0.014, 0.0027, silver)
p.done()
for sign in (-1, 1):
    arm = "Sleeve." + str(sign)
    wrist = "Forearm." + str(sign)
    b, d = joint(wrist), joint("Hand." + str(sign))
    # The hearing rope lies over the right clavicle. Turn that clasp outward.
    small = sign < 0
    q = (
        joint(arm)
        + X * sign * (0.168 if small else 0.122)
        + Z * (-0.003 if small else 0.06)
    )
    x = X if not small else (X + Z * 0.356).normalized()
    up = F.cross(x)
    width = 0.141 if small else 0.173
    p = Mount("braid", arm)
    top = p.plate(q, x * width, F * 0.178, up * 0.134, red)
    for j in range(3):

        def cable(t):
            n = tau * 19 * t + tau * j / 3
            return top(t, 0.573 + 0.039 * sin(n)) + (
                x * cos(tau * t) + F * sin(tau * t)
            ) * (0.009 + 0.008 * cos(n))

        p.line(cable, 0.0086, hemp if j else cord, 121, up)
    blossom(p, top(0.25, 0.573) + F * 0.027, x, up, F, 0.046)
    p.done()
    p = Mount("marker", arm)
    top = p.plate(q, x * width, F * 0.181, up * 0.152, iron)
    for t in (0.391, 0.668):
        p.rim(lambda u: top(u, t), 0.0063, brass)
    for j in range(9):
        t = j / 9 + 0.25
        h = top(t, 0.546)
        normal = x * cos(t * tau) + F * sin(t * tau)
        side = up.cross(normal)
        p.gem(h, side * 0.054, up * 0.073, normal * 0.024, slate)
        for k in range(3):
            at = h + normal * 0.024 + up * (0.023 - k * 0.013)
            p.bar(at - side * 0.027, at + side * (0.021 - 0.007 * k), 0.0031, silver)
        if j % 3 == 0:
            blossom(p, h + normal * 0.026 - up * 0.026, side, up, normal, 0.021)
    p.done()
    p = Mount("fob", wrist)
    h, u, v, z = p.sleeve(b, d, 0.106, 0.1, 0.746, sign, cord, hemp)

    def knot(t):
        a = tau * t
        return (
            h
            + u * 0.044 * sin(a)
            + v * 0.027 * sin(2 * a)
            + z * (0.009 + 0.007 * cos(a))
        )

    p.line(knot, 0.008, brass, 47, z)
    p.bead(h + z * 0.019, 0.013, hemp)
    p.done()
    p = Mount("hub", wrist)
    h, u, v, z = p.sleeve(b, d, 0.114, 0.158, 0.648, sign, red, brass)
    wheel(p, h + z * 0.011, u, v, z, 0.071)
    p.done()
finish("oris-gear.glb")
