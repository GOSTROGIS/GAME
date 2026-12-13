"""Run Blender -b -t 1 -P this_file -- dessa-mirel.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("c13769dd179823ebebf883a6a258212d480d4653aa79c25446053f0652bd3bad")
umber = material("Dark saddle leather", (0.072, 0.026, 0.017), 0.066, 0.478)
leather = material("Cognac", (0.253, 0.068, 0.029), 0.168, 0.431)
brass = material("Bowed brass", (0.588, 0.287, 0.071), 0.764, 0.274)
steel = material("Blackened iron", (0.069, 0.071, 0.084), 0.692, 0.327)
silver = material("Worn edges", (0.458, 0.448, 0.411), 0.721, 0.264)
garnet = material("Garnet", (0.241, 0.011, 0.019), 0.37, 0.23)
pitch = material("Keyhole", (0.004, 0.003, 0.002))


def key(p, q, x, y, z, r, m):
    p.ring(q, x * r, y * r, 0.234 * r, m, 17)
    p.bar(q - y * r, q - y * r * 5.6, r * 0.307, m)
    for t in (1.43, 5.11):
        p.ring(q - y * r * t, x * r * 0.409, z * r * 0.409, 0.174 * r, silver, 12)
    for j, w in enumerate((1.43, 0.71, 1.21)):
        h = q - y * r * (3.53 + 0.462 * j)
        p.bar(h, h + x * r * w, 0.241 * r, m)


def ward(p, h, x, y, z, r):
    p.gem(h, x * r, y * r, z * r * 0.289, brass, 12)
    p.ring(h + z * r * 0.284, x * r * 0.821, y * r * 0.821, 0.074 * r, silver)
    p.gem(
        h + y * r * 0.19 + z * r * 0.291,
        x * r * 0.317,
        y * r * 0.317,
        z * r * 0.039,
        pitch,
        10,
    )
    p.bar(h + z * r * 0.22, h + z * r * 0.22 - y * r * 0.471, r * 0.183, pitch)


c = Z * 2.088 + X * 0.003 - F * 0.011
p = Mount("chain", "Head")


def strap(t):
    return (
        c
        + X * 0.154 * sin(tau * t)
        + F * 0.164 * cos(tau * t)
        + Z * 0.014 * cos(tau * t)
    )


p.line(strap, 0.012, umber, 64)
for j in range(31):
    a = tau * j / 31
    x = X * cos(a) - F * sin(a)
    d = F * cos(a) + X * sin(a)
    p.ring(
        strap(j / 31) + d * 0.011,
        x * 0.022,
        (Z + 0.56 * (-1) ** j * d) * 0.011,
        0.0039,
        brass if j % 2 else silver,
        14,
    )
p.done()
p = Mount("vault", "Head")
top = p.crown(
    c,
    X * 0.159,
    F * 0.166,
    0.059,
    steel,
    brass,
    lambda u, v: (1 - 0.16 * v, v - 0.224 + 0.218 * cos(tau * u)),
)
for j in range(16):
    t = (j / 16 - 0.048) % 1
    up = X * sin(tau * t) + F * cos(tau * t)
    h = top(t, 0.512)
    if j % 4 == 0:
        ward(p, h + up * 0.007, Z.cross(up), Z, up, 0.034)
    else:
        p.gem(h + up * 0.004, Z.cross(up) * 0.016, Z * 0.024, up * 0.011, garnet, 4)
        p.bead(top(t, 1), 0.0069, silver)
p.done()
across = X * 0.944 + F * 0.33
normal = F * 0.944 - X * 0.33
for s in (-1, 1):
    arm = "Arm." + str(s)
    wrist = "Forearm." + str(s)
    b = joint(wrist)
    d = joint("Hand." + str(s))
    q = joint(arm) + across * s * 0.065 + Z * 0.015
    p = Mount("keys", arm)
    top = p.plate(q, across * 0.149, normal * 0.18, Z * 0.089, leather)
    for v in (0.487, 0.684):
        p.rim(lambda t: top(t, v), 0.0043, brass)
    for j in range(11):
        p.bead(top(j / 11, 0.59), 0.0067, silver)
    for k in (-1, 0, 1):
        h = q + normal * 0.184 + across * 0.044 * k
        p.ring(h, Z * 0.027, normal * 0.012, 0.0047, steel, 15)
        key(
            p,
            h - Z * 0.021,
            across,
            Z,
            normal,
            0.0158 - 0.0016 * k,
            brass if k else silver,
        )
    p.done()
    p = Mount("bolt", arm)
    top = p.plate(q, across * 0.167, normal * 0.192, Z * 0.103, steel)
    for v in (0.411, 0.666):
        p.rim(lambda t: top(t, v), 0.0069, brass)
    for angle in (1, -1):
        h = q + normal * angle * 0.196 + Z * 0.008
        p.bar(h - across * 0.105, h + across * 0.105, 0.017, silver)
        for k in (-1, 1):
            p.gem(
                h + across * k * 0.068, normal * 0.028, Z * 0.041, across * 0.018, brass
            )
        p.bar(h, h + normal * angle * 0.038, 0.0093, brass)
        p.bead(h + normal * angle * 0.044, 0.017, umber)
    p.done()
    p = Mount("ward", wrist)
    h, x, y, z = p.sleeve(b, d, 0.077, 0.079, 0.733, s, umber, brass)
    ward(p, h, x, y, z, 0.032)
    p.done()
    p = Mount("hinge", wrist)
    h, x, y, z = p.sleeve(b, d, 0.083, 0.136, 0.621, s, steel, silver)
    for k in (-1, 1):
        for j in (-1, 1):
            p.bead(h + x * k * 0.031 + y * j * 0.049, 0.0073, brass)
    p.bar(h - y * 0.057, h + y * 0.057, 0.0129, brass)
    for j in (-1, 0, 1):
        p.ring(h + y * j * 0.037, x * 0.013, z * 0.013, 0.0042, silver, 13)
    p.done()
finish("dessa-gear.glb")
