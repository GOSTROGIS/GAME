"""Run Blender -b -t 1 -P this_file -- arda-ducket.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("87a0ccb2203e15ffc61e3d5c80d3f3c7bff0390382e6214cf2a7d30dda34ed10")

iron = material("Wet ratchet", (0.066, 0.058, 0.045), 0.732, 0.262)
oak = material("Oak slats", (0.214, 0.098, 0.039), 0.06, 0.468)
pewter = material("Mill pins", (0.331, 0.311, 0.266), 0.687, 0.242)
rush = material("Green rush", (0.143, 0.176, 0.054))
seed = material("Reed head", (0.409, 0.259, 0.092))
sack = material("Meal cloth", (0.429, 0.363, 0.271))
flour = material("Miller’s dust", (0.694, 0.597, 0.483))
cord = material("Lime bast", (0.317, 0.192, 0.104))


def wheel(p, c, x, y, z, r, mill):
    teeth = 12 if mill else 9
    for s in (-1, 1):
        n = c + z * s * 0.159 * r
        p.ring(n, x * r * 0.792, y * r * 0.792, 0.074 * r, oak if mill else iron, 32)
        p.ring(n, x * r * 0.849, y * r * 0.849, 0.034 * r, iron, 33)
        p.rivets(
            n + z * 0.058 * r, x * r * 0.797, y * 0.797 * r, 0.046 * r, teeth, pewter
        )
    for j in range(teeth):
        a = tau * j / teeth
        u = x * cos(a) + y * sin(a)
        v = x * sin(a) - y * cos(a)
        if mill:
            p.tile(
                c + u * r * 0.897,
                (u + v * 0.361) * r * 0.16,
                z * r * 0.292,
                v * r * 0.051,
                oak,
            )
        else:
            p.tile(
                c + u * r * 0.881, u * r * 0.147, v * r * 0.156, z * r * 0.211, pewter
            )
        if j % (2 if mill else 3) == 0:
            p.bar(
                c + u * r * 0.071, c + u * r * 0.809, 0.073 * r, oak if mill else iron
            )
    p.gem(c, x * r * 0.251, y * r * 0.251, z * r * 0.29, iron, 9)
    p.gem(c + z * r * 0.201, x * r * 0.152, y * r * 0.151, z * r * 0.159, pewter, 6)
    if not mill:
        p.tile(
            c - x * r * 0.531 + y * r * 0.329 + z * 0.251 * r,
            x * 0.385 * r,
            y * 0.103 * r,
            z * 0.121 * r,
            oak,
        )
        p.bead(c - x * r * 0.742 + y * r * 0.329 + z * 0.369 * r, 0.089 * r, iron)


def bag(p, c, x, y, z, r):
    cloth = p.lathe(
        c,
        x,
        y,
        z * 0.778,
        r,
        [
            (0.017, -0.839),
            (0.419, -0.807),
            (0.641, -0.564),
            (0.617, 0.261),
            (0.241, 0.727),
            (0.448, 0.944),
            (0.049, 0.824),
        ],
        sack,
        15,
    )
    p.line(lambda u: cloth(u, 0.67), 0.064 * r, cord, 17, y)
    p.line(lambda u: cloth(u, 0.413), 0.072 * r, flour, 17, y)
    p.line(
        lambda u: cloth(0.251 + 0.023 * sin(39 * u), u * 0.511 + 0.069),
        0.029 * r,
        oak,
        23,
        x,
    )


q = F * 0.148 + Z * 2.084 - X * 0.022
for heavy in (False, True):
    p = Piece("sluice" if heavy else "rush", "Head")
    band = p.crown(
        q,
        X * 0.137,
        F * 0.139,
        0.039,
        oak if heavy else rush,
        pewter,
        lambda u, v: (1 - 0.093 * v, v - 0.471 + 0.211 * cos(4 * tau * u)),
    )
    if heavy:
        for i in range(3):
            n = i - 1
            at = band(0.5 + n * 0.091, 0.561)
            for j in (-1, 1):
                p.tile(
                    at + X * j * 0.041 + Z * 0.057,
                    X * 0.009,
                    Z * 0.074,
                    F * 0.011,
                    iron,
                )
            for j in range(4):
                p.tile(
                    at + Z * (0.029 * j + 0.021), X * 0.042, Z * 0.013, F * 0.008, oak
                )
            wheel(p, at + Z * 0.106 + F * 0.012, X, Z, F, 0.037, False)
    else:
        p.cord(lambda u: band(u, 0.518), 0.009, seed, cord, 23, Z)
        for s in (-1, 1):
            root = band(0.221 * s, 0.419)
            for j in range(5):
                t = root + Z * (0.074 + 0.026 * j) + Y * (0.143 - 0.014 * j)
                p.bar(root, t, 0.0044, rush)
                p.gem(t, X * 0.006, F * 0.007, Z * 0.029, seed, 7)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "wheel" if heavy else "sack",
            -0.013,
            0.147,
            X * s * 0.036 + Z * 0.021,
            sack,
            cord,
        )
        if heavy:
            x = (X - F * s * 0.447).normalized()
            z = (F + X * s * 0.447).normalized()
            p.bar(c, c + z * 0.188, 0.033, iron)
            wheel(p, c + z * 0.179 - Z * 0.033, x, Z, z, 0.141, True)
        else:
            for j in range(8):
                t = j / 8
                z = X * s * cos(tau * t) + F * sin(tau * t)
                at = cap(t, 0.656)
                p.ring(at, Z.cross(z) * 0.021, Z * 0.019, 0.0065, cord, 15)
                bag(p, at - Z * 0.042 + z * 0.016, Z.cross(z), Z, z, 0.069)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "cog" if heavy else "rule",
            0.078,
            0.111 if heavy else 0.081,
            0.663,
            sack,
            iron if heavy else oak,
        )
        if heavy:
            wheel(p, c + z * 0.011, x, y, z, 0.071, False)
        else:
            p.tile(c, x * 0.025, y * 0.068, z * 0.009, oak)
            for i in range(13):
                k = c + y * (i - 6) * 0.01 + z * 0.009
                p.bar(
                    k - x * 0.024,
                    k + x * (0.011 if i % 4 == 0 else -0.007),
                    0.0022,
                    flour,
                )
            p.bead(c + x * 0.016 + z * 0.009, 0.0058, pewter)
        p.done()
finish("arda-gear.glb")
