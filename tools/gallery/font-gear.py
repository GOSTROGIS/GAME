"""Run Blender -b -t 1 -P this_file -- font-bearer.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("ec8f647fbf2488a4765f2b0d4e72f0ff0f90d3c841dcf96393a1095c27240a4d")
iron = material("Cold iron", (0.043, 0.057, 0.079), 0.692, 0.358)
bronze = material("Tarnished brass", (0.328, 0.166, 0.044), 0.749, 0.329)
gilt = material("Polished rims", (0.649, 0.383, 0.129), 0.749, 0.221)
sea = material("Verdigris", (0.039, 0.189, 0.168), 0.537, 0.366)
water = material("Glaze", (0.166, 0.544, 0.613), 0.289, 0.13)
shell = material("Shell ridges", (0.523, 0.431, 0.278), 0.206, 0.311)
silver = material("Rain silver", (0.446, 0.502, 0.571), 0.717, 0.276)
blue = material("Blue-black", (0.009, 0.029, 0.059), 0.321, 0.184)


def drop(p, q, up, r):
    def cut(u, v):
        w, h = section(v, [(0, -1), (0.67, -0.73), (0.71, -0.39), (0.54, 0.09), (0, 1)])
        a = up.orthogonal().normalized()
        return q + up * h * r + r * w * (a * cos(tau * u) + up.cross(a) * sin(tau * u))

    p.grid(cut, 10, 8, water)
    p.bead(q + up * r * 0.717, 0.308 * r, silver)


def grille(p, c, x, y, z, w, h):
    p.gem(c, x * w, y * h, z * 0.015, blue, 12)
    p.ring(c + z * 0.012, x * w, y * h, 0.0052, bronze)
    for k in (-0.681, -0.341, 0, 0.341, 0.681):
        q = c + x * k * w + z * 0.016
        d = y * h * (1 - k * k) ** 0.5
        p.bar(q - d, q + d, 0.0043, silver)
    p.bar(c - x * w + z * 0.017, c + x * w + z * 0.017, 0.0049, gilt)


c = joint("Head") + Z * 0.047
p = Mount("rain", "Head")
p.ring(c, X * 0.088, F * 0.103, 0.0097, sea, 42)
for k in range(9):
    a = tau * k / 9
    n = X * sin(a) + F * cos(a)
    t = Z.cross(n)
    q = c + X * sin(a) * 0.089 + F * cos(a) * 0.106
    d = q + Z * (0.067 + 0.019 * cos(a * 3))
    p.bar(q, d, 0.0064, silver)
    for i in range(3):
        w = q.lerp(d, 0.17 + 0.287 * i)
        p.bar(w, w + t * 0.018, 0.0027, gilt)
    drop(p, d + Z * 0.011, Z, 0.0148)
p.done()
p = Mount("flood", "Head")
top = p.crown(
    c, X * 0.092, F * 0.112, 0.077, iron, gilt, lambda u, v: (1 + 0.143 * v, v - 0.346)
)
for k in range(8):
    a = tau * k / 8
    n = X * sin(a) + F * cos(a)
    t = Z.cross(n)
    q = top(k / 8, 0.501)
    if k % 2 == 0:
        grille(p, q, t, Z, n, 0.03, 0.038)
    else:
        p.bar(q - Z * 0.049, q + Z * 0.049, 0.013, sea)
        p.bead(q + Z * 0.05, 0.013, gilt)
for k in (-1, 1):
    q = top(k * 0.245, 0.21)
    p.line(lambda t: q + X * 0.035 * k * t - Z * 0.082 * t, 0.0047, gilt)
    drop(p, q + X * 0.035 * k - Z * 0.093, Z, 0.02)
p.done()
for side in (-1, 1):
    a = "Arm." + str(side)
    w = "Forearm." + str(side)
    b = joint(w)
    d = joint("Hand." + str(side))
    q = joint(a) + X * 0.128 * side + F * 0.039 - Z * 0.128
    p = Mount("shell", a)
    top = p.plate(q, X * 0.161, F * 0.173, Z * 0.083, sea)
    p.rim(lambda t: top(t, 0.642), 0.0051, gilt)
    for j in range(7):
        t = j / 7
        center = top(t, 0.516)
        normal = (X * cos(tau * t) + F * sin(tau * t) + Z * 0.398).normalized()
        x = Z.cross(normal).normalized()
        y = normal.cross(x)

        def limpet(u, v):
            # The apex of each ribbed shell bends toward the arm.
            r = 0.041 * (1 - v) * (0.938 + 0.062 * cos(tau * 10 * u))
            return (
                center
                + (x * cos(tau * u) + y * sin(tau * u)) * r
                + normal * 0.039 * v
                + y * 0.013 * v * v
            )

        p.grid(limpet, 20, 5, lambda u, v: bronze if v < 0.15 else shell)
        p.bead(limpet(0, 1), 0.0054, silver)
    p.done()
    p = Mount("sluice", a)
    top = p.plate(q, X * 0.171, F * 0.196, Z * 0.098, iron)
    for v in (0.429, 0.683):
        p.rim(lambda t: top(t, v), 0.0051, bronze)
    for j in range(5):
        t = 0.25 + side * (j - 2) * 0.101
        h = top(t, 0.671)
        n = X * cos(tau * t) + F * sin(tau * t)
        e = Z.cross(n)
        p.line(
            lambda t: h + e * 0.052 * cos(t * pi) - Z * 0.085 * sin(t * pi) + n * 0.014,
            0.0091,
            gilt,
            16,
            n,
        )
        p.bar(h, h - Z * 0.063, 0.0078, water)
        drop(p, h - Z * 0.078, Z, 0.019)
    p.done()
    p = Mount("foam", w)
    h, x, y, z = p.sleeve(b, d, 0.077, 0.083, 0.731, side, sea, silver)
    for j in (-1, 0, 1):
        drop(p, h + x * j * 0.023 + z * 0.008, y, 0.015)
    p.done()
    p = Mount("drain", w)
    h, x, y, z = p.sleeve(b, d, 0.084, 0.144, 0.661, side, iron, gilt)
    grille(p, h, x, y, z, 0.044, 0.056)
    p.done()
finish("font-gear.glb")
