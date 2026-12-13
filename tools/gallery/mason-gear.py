"""Run Blender -b -t 1 -P this_file -- cinder-mason.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("dae27f26f9eece83abd8609229904f50604b748985654ef3792d4633f18e6949")
soot = material("Coal dust", (0.026, 0.021, 0.019))
slate = material("Fractured slate", (0.103, 0.109, 0.126), 0.271, 0.521)
cinder = material("Kiln brick", (0.268, 0.061, 0.018))
fire = material("Red ash", (0.69, 0.149, 0.016), 0.218, 0.32)
chalk = material("Chalk", (0.576, 0.539, 0.384))
iron = material("Smelted iron", (0.064, 0.053, 0.043), 0.657, 0.389)
brass = material("Molten brass", (0.537, 0.268, 0.079), 0.732, 0.339)


def tile(p, surface, u, v, w, h, axis, d, m):
    # Four bevels and a dark mortar channel separate the fired bricks.
    def brick(a, b):
        t = a * 4
        face = min(3, int(t))
        k, r = section(b, [(0.001, 0.0), (1, 0.0), (1, 0.767), (0.891, 1), (0.001, 1)])
        x, y = [
            (1, -1 + 2 * t),
            (1 - 2 * (t - 1), 1),
            (-1, 1 - 2 * (t - 2)),
            (-1 + 2 * (t - 3), -1),
        ][face]
        return surface(u + w * x * k, v + h * y * k) + axis * d * r

    p.grid(brick, 12, 4, m)


q = -X * 0.007 + F * 0.03 + Z * 2.093
for heavy in (False, True):
    p = Mount("brick" if heavy else "slag", "Head")
    shape = p.crown(
        q,
        X * 0.123,
        F * 0.137,
        0.069 if heavy else 0.043,
        soot,
        brass,
        lambda u, v: (1 - 0.087 * v, v - 0.458 - 0.11 * cos(3 * tau * u)),
    )
    if heavy:
        for i in range(16):
            a = i * tau / 16
            y = X * sin(a) + F * cos(a)
            tile(
                p,
                shape,
                i / 16,
                0.486,
                0.029,
                0.452,
                y,
                0.016,
                cinder if i % 3 else slate,
            )
        pos = shape(0, 0.53) + F * 0.021
        p.ring(pos, X * 0.042, Z * 0.042, 0.007, iron)
        for j in range(9):
            a = j * pi / 8
            x = X * cos(a) + Z * sin(a)
            p.gem(
                pos + x * 0.053,
                (-X * sin(a) + Z * cos(a)) * 0.014,
                x * 0.023,
                F * 0.013,
                brass if j == 4 else cinder,
                4,
            )
    else:
        for i in range(20):
            a = tau * i / 20
            x = X * cos(a) - F * sin(a)
            y = X * sin(a) + F * cos(a)
            p.gem(
                shape(i / 20, 0.5),
                x * 0.02,
                Z * 0.025,
                y * 0.013,
                slate if i % 2 else iron,
                4,
            )
            p.bead(shape(i / 20, 0.5) + y * 0.014, 0.006, fire)
    p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + s * X * 0.052 + Z * 0.047 + F * 0.019
    for heavy in (False, True):
        p = Mount("vault" if heavy else "shingle", a)
        shape = p.plate(q, X * s * 0.168, F * 0.162, Z * 0.116, iron)
        for row in range(3):
            v = 0.208 + 0.204 * row
            for j in range(10):
                u = (j + 0.5 * (row % 2)) / 10
                x = X * s * cos(u * tau) + F * sin(u * tau)
                tile(
                    p,
                    shape,
                    u,
                    v,
                    0.046,
                    0.094,
                    x * 0.4 + Z * (1 - v),
                    0.022,
                    cinder if heavy else slate,
                )
                if heavy:
                    p.bead(shape(u, v) + (x * 0.4 + Z * (1 - v)) * 0.022, 0.008, brass)
        p.line(lambda t: shape(t, 0.737), 0.006, brass if heavy else soot, 42)
        p.line(lambda t: shape(t, 0.776), 0.004, fire, 42)
        p.done()
    for heavy in (False, True):
        p = Mount("brazier" if heavy else "pit", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.091,
            0.106 if heavy else 0.069,
            0.673,
            s,
            soot if heavy else slate,
            brass,
        )
        if heavy:
            p.ring(at + z * 0.018, x * 0.046, y * 0.046, 0.009, iron)
            p.gem(at + z * 0.017, x * 0.047, y * 0.047, z * 0.029, fire)
            for j in range(7):
                a = j * tau / 7
                u = x * cos(a) + y * sin(a)
                p.gem(
                    at + u * 0.027 + z * 0.037,
                    x * 0.019,
                    y * 0.017,
                    z * (0.014 + 0.004 * cos(j)),
                    iron if j % 3 else cinder,
                    5,
                )
                p.bar(at + u * 0.047, at + u * 0.044 + z * 0.055, 0.004, brass)
            p.ring(at + z * 0.054, x * 0.045, y * 0.045, 0.004, iron)
        else:
            for j in (-1, 0, 1):
                q1 = at + x * 0.021 * j + z * 0.009
                p.bar(q1 - y * 0.034, q1 + y * 0.038, 0.009, fire if j == 0 else chalk)
            p.bar(at + x * 0.037 + z * 0.019, at - x * 0.037 + z * 0.019, 0.007, soot)
        p.done()
finish("mason-gear.glb")
