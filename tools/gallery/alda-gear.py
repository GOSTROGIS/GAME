"""Run Blender -b -t 1 -P this_file -- alda-rime.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("8013b03151d00eeea9c45dcb50793db8349079e679bd34c6c6a19a9d3e19ad3c")
silver = material("Bell silver", (0.527, 0.566, 0.523), 0.735, 0.244)
pearl = material("Bone pins", (0.701, 0.592, 0.376), 0.246, 0.341)
gold = material("Key brass", (0.592, 0.319, 0.079), 0.732, 0.246)
red = material("Cord", (0.222, 0.027, 0.024), 0.087, 0.464)
blue = material("Blacked steel", (0.049, 0.067, 0.098), 0.582, 0.357)
blueGrey = material("Lark grey", (0.139, 0.188, 0.229), 0.274, 0.531)
black = material("Open window", (0.013, 0.009, 0.028), 0.124, 0.529)


def chime(p, h, x, y, z, r, m):
    # A tuning bar with a perforated brass lug and weighted silver shoe.
    p.ring(h, x * 0.164 * r, z * 0.171 * r, 0.041 * r, gold, 12)
    p.bar(h - z * 0.14 * r, h - z * r, r * 0.088, m)
    p.gem(h - z * r, x * r * 0.116, y * r * 0.103, z * r * 0.136, silver, 7)


def feather(p, h, x, y, z, r, m):
    def spine(t):
        return h + z * (t - 0.118) * r + x * 0.47 * r * t * t

    def web(u, v):
        w = (sin(v * pi) ** 0.621) * r * 0.186 * (1 + 0.085 * cos(69 * v))
        return spine(v) + x * w * cos(u * tau) + y * w * 0.149 * sin(u * tau)

    p.grid(web, 10, 18, m)
    p.line(spine, 0.017 * r, silver, 18, y)


c = F * 0.046 + Z * 2.079 - X * 0.005
p = Mount("treble", "Head")


def line(t):
    return (
        c
        + X * 0.123 * sin(tau * t)
        + F * 0.126 * cos(tau * t)
        + Z * 0.019 * cos(tau * t)
    )


p.line(line, 0.012, red, 61)
p.line(lambda t: line(t) + Z * 0.011, 0.0027, silver, 61)
for i in range(16):
    p.bead(line(i / 16), 0.013, gold if i % 2 == 0 else pearl)
for s in (-1, 1):
    for j in range(3):
        h = line((0.136 + j * 0.039) * s)
        feather(p, h, -F, X * s, Z, 0.075 + 0.019 * j, blueGrey if j == 1 else pearl)
p.done()
p = Mount("belfry", "Head")
edge = p.crown(
    c,
    X * 0.128,
    F * 0.131,
    0.063,
    blue,
    silver,
    lambda u, v: (1 - 0.142 * v, v - 0.221 + 0.11 * cos(tau * u)),
)
for j in range(12):
    a = j * tau / 12
    d = X * sin(a) + F * cos(a)
    t = Z.cross(d)
    h = edge(j / 12, 0.839)
    p.gem(h, d * 0.019, t * 0.03, Z * 0.047, black)
    p.line(
        lambda u: h + d * 0.021 + t * 0.026 * cos(u * pi) + Z * 0.041 * sin(u * pi),
        0.0047,
        gold,
        13,
        d,
    )
    for s in (-1, 1):
        p.bar(
            h + d * 0.02 + t * 0.026 * s,
            h + d * 0.02 + t * 0.026 * s - Z * 0.031,
            0.0045,
            gold,
        )
    chime(p, h + d * 0.024 + Z * 0.021, t, d, Z, 0.044, pearl)
p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    w = "Forearm." + str(s)
    b = joint(w)
    d = joint("Hand." + str(s))
    q = joint(a) + X * s * 0.071 + Z * 0.051
    p = Mount("lark", a)
    top = p.plate(q, X * 0.154, F * 0.153, Z * 0.107, blue)
    p.rim(lambda t: top(t, 0.591), 0.0046, gold)
    for j in range(11):
        t = (0.074 + j * 0.033) if s == 1 else (0.096 + j * 0.033)
        if s < 0:
            t = 0.5 - t
        n = X * cos(tau * t) + F * sin(tau * t)
        h = top(t, 0.567)
        side = Z.cross(n)
        feather(
            p,
            h,
            side,
            n,
            -Z,
            0.103 + 0.033 * cos(j * 1.4),
            pearl if j % 3 == 0 else blueGrey,
        )
        p.bead(h, 0.009, red)
    p.done()
    p = Mount("bars", a)
    top = p.plate(q, X * 0.151, F * 0.166, Z * 0.121, blue)
    for v in (0.382, 0.658):
        p.rim(lambda t: top(t, v), 0.0067, silver)
    for j in range(12):
        t = 0.25 + s * (j - 5.5) / 15
        n = X * cos(tau * t) + F * sin(tau * t)
        h = top(t, 0.538) + n * 0.017
        chime(
            p,
            h,
            Z.cross(n),
            n,
            Z,
            0.093 + 0.025 * sin(j * 1.13),
            gold if j % 2 == 0 else blueGrey,
        )
    p.done()
    p = Mount("echo", w)
    h, x, y, z = p.sleeve(b, d, 0.077, 0.087, 0.718, s, red, silver)
    for idx in (-1, 0, 1):
        p.ring(h + x * idx * 0.021, x * 0.016, y * 0.023, 0.004, gold, 15)
    p.done()
    p = Mount("chord", w)
    h, x, y, z = p.sleeve(b, d, 0.084, 0.131, 0.608, s, blue, gold)
    for k in range(3):
        chime(
            p,
            h + x * 0.029 * (k - 1) - y * 0.044,
            x,
            z,
            -y,
            0.099 - 0.014 * k,
            gold if k == 0 else silver,
        )
    p.done()
finish("alda-gear.glb")
