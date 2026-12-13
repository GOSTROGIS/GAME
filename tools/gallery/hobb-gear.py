"""Run Blender -b -t 1 -P this_file -- hobb-marr.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("fe55d52abb856c6bad113147858bf804739a653111febc53449a0b8525695a66")
bronze = material("Hammered bronze", (0.322, 0.159, 0.053), 0.647, 0.312)
light = material("Aged gilt", (0.517, 0.337, 0.157), 0.694, 0.296)
iron = material("Sooted plate", (0.046, 0.05, 0.042), 0.684, 0.392)
leather = material("Tanned hide", (0.062, 0.029, 0.013))
green = material("Bottle green", (0.017, 0.102, 0.063))
wood = material("Boxwood", (0.192, 0.079, 0.028))
silk = material("Shade token", (0.472, 0.169, 0.031))


def wheel(p, c, x, y, z, r):
    p.ring(c, x * r, y * r, r * 0.141, bronze)
    for k in range(5):
        a = pi * k / 5
        d = x * sin(a) + y * cos(a)
        p.bar(c - d * r, c + d * r, r * 0.063, light)
    p.gem(c, x * r * 0.31, y * r * 0.31, z * r * 0.211, iron, 10)
    p.bead(c + z * r * 0.207, r * 0.134, silk)


c = F * 0.367 + Z * 1.706
p = Mount("badge", "Head")
band = p.crown(
    c,
    X * 0.092,
    F * 0.106,
    0.026,
    green,
    bronze,
    lambda u, v: (1 + 0.062 * v, v + 0.169 * cos(tau * u)),
)
wheel(p, c + Z * 0.023 + F * 0.114, X, Z, F, 0.029)
for side in (-1, 1):
    for j in range(4):
        q = band(side * (0.057 + 0.027 * j), 0.501)
        p.line(
            lambda t: q
            + Z * (0.014 + 0.019 * sin(pi * t) - 0.041 * t)
            + X * side * (0.019 * t)
            - F * 0.012 * t,
            0.0031,
            light,
        )
p.done()
p = Mount("hood", "Head")


def roof(u, v):
    a = tau * u
    r, h = section(
        v,
        [
            (1.029, 0),
            (1, 0.016),
            (0.985, 0.056),
            (0.83, 0.089),
            (0.514, 0.114),
            (0.002, 0.128),
        ],
    )
    return (
        c
        + (X * 0.114 * sin(a) + F * 0.133 * cos(a)) * r
        + Z * (h - 0.061 * (1 - v) * max(0, -cos(a)))
    )


p.grid(roof, 52, 27, green)
for v in (0.021, 0.078, 0.66):
    p.rim(lambda t: roof(t, v), 0.0041, bronze)
for i in range(12):
    p.line(lambda t: roof(i / 12, t), 0.0037, iron, 19)
    p.bead(roof((i + 0.5) / 12, 0.151), 0.0053, light)
for side in (-1, 1):

    def flap(u, v):
        a = side * (0.189 + 0.227 * u)
        return (
            roof(a, 0.021)
            - Z * (0.104 * v * (0.971 + 0.146 * sin(u * 5)))
            + X * side * 0.009 * v
        )

    p.grid(flap, 23, 14, iron)
    for v in (0.66, 0.961):
        p.line(lambda t: flap(t, v), 0.0038, bronze, 23)
    wheel(p, flap(0.352, 0.413) + X * side * 0.019, F, Z, X * side, 0.027)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    normal = (X * side * 0.746 + F * 0.661).normalized()
    tangent = normal.cross(Z)
    p = Mount("route", arm)
    q = a + F * 0.021 + X * side * 0.073 + Z * 0.029
    yoke = p.plate(q, X * 0.139, F * 0.122, Z * 0.093, green)
    for v in (0.243, 0.716):
        p.rim(lambda t: yoke(t, v), 0.0038, bronze, 44)
    for j in range(13):
        x = yoke(j / 13, 0.73)
        end = x - Z * (0.044 + 0.019 * cos(j * 3.12))
        p.bar(x, end, 0.0051, wood)
        p.bead(end, 0.0068, silk)
    wheel(p, q + normal * 0.136 + Z * 0.014, tangent, Z, normal, 0.043)
    p.done()
    p = Mount("axle", arm)
    q = a + X * side * 0.082 + F * 0.027 + Z * 0.067
    for j in range(3):
        r = 0.141 + 0.009 * j
        plate = p.plate(
            q - Z * j * 0.042 + F * j * 0.016, X * r, F * r, Z * 0.078, iron
        )
        p.rim(lambda t: plate(t, 0.716), 0.006, bronze)
        for i in range(10):
            p.bead(plate(i / 10, 0.579), 0.0056, light)
    h = q - Z * 0.047 + normal * 0.167 + F * 0.012
    p.bar(h - normal * 0.057, h, 0.065, iron)
    wheel(p, h, tangent, Z, normal, 0.061)
    p.done()
    p = Mount("tickets", wrist)
    q, x, y, z = p.sleeve(b, d, 0.079, 0.131, 0.626, side, green, leather)
    for i in (-1, 0, 1):
        h = q + y * 0.038 * i
        p.bar(h - x * 0.029, h + x * 0.029, 0.0112, bronze)
        p.bead(h + z * 0.009, 0.0079, silk)
    p.done()
    p = Mount("clamp", wrist)
    q, x, y, z = p.sleeve(b, d, 0.086, 0.196, 0.567, side, iron, bronze)
    for k in (-1, 1):
        p.bar(
            q + x * 0.034 * k - y * 0.081, q + x * 0.034 * k + y * 0.081, 0.006, light
        )
        for j in (-1, 1):
            p.bead(q + x * 0.034 * k + y * 0.066 * j, 0.0087, bronze)
    wheel(p, q + z * 0.007, x, y, z, 0.038)
    p.done()
finish("hobb-gear.glb")
