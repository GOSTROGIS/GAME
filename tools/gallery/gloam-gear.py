"""Run Blender -b -t 1 -P this_file -- gloamfarer.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("d080695fe004c21938e1fde488fb4b949635da93fcd54a645c84c6dc1c0d2cb9")
wool = material("Midnight broadcloth", (0.018, 0.018, 0.043))
indigo = material("Celestial blue", (0.032, 0.061, 0.139), 0.264, 0.318)
silver = material("Waxing moon", (0.574, 0.626, 0.73), 0.768, 0.264)
gold = material("Star wire", (0.684, 0.432, 0.143), 0.821, 0.302)
crystal = material("Lens", (0.138, 0.36, 0.59), 0.33, 0.187)
ebony = material("Lampblack", (0.012, 0.01, 0.021), 0.347, 0.213)


def dial(p, q, x, y, z, r):
    p.gem(q, x * r, y * r, z * r * 0.226, indigo, 20)
    q = q + z * r * 0.213
    p.ring(q, x * r * 0.949, y * r * 0.949, r * 0.073, gold, 22)
    p.ring(q + x * 0.19 * r, x * r * 0.692, y * r * 0.692, r * 0.041, silver, 18)
    for i in range(12):
        u = i * tau / 12
        d = x * cos(u) + y * sin(u)
        p.bar(q + d * 0.804 * r, q + d * r, r * 0.03, gold)
    p.bar(
        q + (x * 0.439 + y * 0.687) * r,
        q - (x * 0.439 + y * 0.687) * r,
        0.061 * r,
        silver,
    )
    p.bead(q, 0.133 * r, gold)


def stars(p, surface, j):
    # Two constellations picked out on opposite sides.
    section = (
        [
            (0, 0.41),
            (0.12, 0.51),
            (0.31, 0.45),
            (0.44, 0.644),
            (0.53, 0.397),
            (0.716, 0.498),
            (0.84, 0.241),
            (0.9, 0.371),
        ]
        if j < 0
        else [
            (0, 0.58),
            (0.191, 0.362),
            (0.257, 0.718),
            (0.427, 0.312),
            (0.651, 0.578),
            (0.724, 0.253),
            (0.827, 0.542),
            (0.981, 0.417),
        ]
    )
    for (u, v), (a, b) in zip(section, section[1:]):
        p.line(
            lambda t: surface(u * (1 - t) + a * t, v * (1 - t) + b * t),
            0.0023,
            silver,
            7,
        )
    for u, v in section:
        p.bead(surface(u, v), 0.006 + u * 0.004, gold)


# The hood comes quite far forward. Follow its fabric at brow level.
q = X * 0.009 + Z * 2.044 + F * 0.062
for heavy in (False, True):
    p = Mount("zenith" if heavy else "twilight", "Head")
    shape = p.crown(
        q,
        0.159 * X,
        0.171 * F,
        0.076 if heavy else 0.042,
        indigo if heavy else wool,
        silver,
        lambda u, v: (1 - 0.168 * v, v - 0.5 + 0.198 * cos(tau * u)),
    )
    for side in (-1, 1):
        stars(p, lambda t, v: shape(side * 0.5 * t, v), side)
    c = shape(0, 0.484) + F * 0.011
    if heavy:
        p.flare(c, X * 0.087, Z * 0.087, F * 0.017, gold, 16)
        p.gem(c + F * 0.019, X * 0.06, Z * 0.06, F * 0.013, ebony, 24)
        p.ring(c + F * 0.029, X * 0.055, Z * 0.055, 0.005, silver)
        p.ring(c + F * 0.031 - X * 0.01, X * 0.047, Z * 0.047, 0.004, gold)
        p.bar(c + Z * 0.061, c + Z * 0.114, 0.005, silver)
        p.gem(c + Z * 0.123, X * 0.017, Z * 0.026, F * 0.011, crystal, 4)
    else:
        p.flare(c, X * 0.035, Z * 0.042, F * 0.014, silver, 7)
        p.bead(c + F * 0.013, 0.014, crystal)
    p.done()
for side in (-1, 1):
    arm = "Sleeve." + str(side)
    wrist = "Forearm." + str(side)
    hand = "Hand." + str(side)
    c = joint(arm) + X * side * 0.041 + Z * 0.065
    for heavy in (False, True):
        p = Mount("dome" if heavy else "map", arm)
        shape = p.plate(
            c,
            X * side * 0.161,
            F * 0.154,
            Z * (0.137 if heavy else 0.083),
            indigo if heavy else wool,
        )
        for v in (0.571, 0.747):
            p.line(lambda t: shape(t, v), 0.005, gold, 48)
        for i in range(4):
            stars(p, lambda t, v: shape(0.25 * i + t * 0.248, v * 0.681), side)
        if heavy:
            for i in range(8):
                p.line(lambda t: shape(i / 8, 0.732 * t), 0.004, silver, 11)
                p.bead(shape(i / 8, 0.678), 0.013, crystal)
            p.ring(c + Z * 0.108, X * 0.192, F * 0.151 + Z * 0.096, 0.006, gold, 33)
            p.bead(c + F * 0.151 + Z * 0.204, 0.023, silver)
        else:
            for i in range(7):
                u = (i - 3) / 8

                def flap(t, v):
                    a = (u + 0.126 * (t - 0.5)) * tau
                    return (
                        shape(a / tau, 0.72)
                        + (X * side * cos(a) + F * sin(a)) * 0.013 * sin(v * pi)
                        - Z * (0.084 + 0.033 * sin(pi * t)) * v
                    )

                p.grid(flap, 8, 6, wool, False)
                p.line(lambda t: flap(t, 0.93), 0.003, silver, 12)
                stars(p, flap, side)
        p.done()
    for heavy in (False, True):
        p = Mount("astrolabe" if heavy else "bearings", wrist)
        at, x, y, z = p.sleeve(
            joint(wrist),
            joint(hand),
            0.087,
            0.094 if heavy else 0.058,
            0.681,
            side,
            ebony if heavy else wool,
            gold,
        )
        if heavy:
            dial(p, at + 0.007 * z, x, y, z, 0.061)
        else:
            p.flare(at, x * 0.034, y * 0.035, z * 0.014, silver, 4)
            p.gem(at + z * 0.011, x * 0.013, y * 0.048, z * 0.009, crystal, 4)
        p.done()
finish("gloam-gear.glb")
