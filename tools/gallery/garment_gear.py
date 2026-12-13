"""Bind-space tailoring tools for the Court of Hide and Horn and the Far Mile Survey."""

from math import cos, sin, tau
from court_gear import Mount, X, Y, Z, F, joint, section


class Piece(Mount):
    def lathe(self, c, x, y, z, r, profile, mat, n=24):
        """Turn a radius/height profile around local y. Return the surface for trim."""

        def shape(u, v):
            radius, height = section(v, profile)
            return c + r * (y * height + (x * cos(tau * u) + z * sin(tau * u)) * radius)

        self.grid(shape, n, 2 * (len(profile) - 1), mat)
        return shape

    def tile(self, c, x, y, z, mat):
        self.gem(c, x + y, x - y, z, mat, 4)

    def chain(self, start, end, down, r, mat, count):
        """Interlocking rings following a slack line."""

        def path(u):
            return start.lerp(end, u) + down * (4 * u * (1 - u))

        for i in range(count):
            u = i / count
            a, b = path(u), path(u + 1 / count)
            across = b - a
            up = across.cross(F)
            if up.length < 1e-5:
                up = across.cross(X)
            side = up if i % 2 else up.cross(across)
            self.ring(
                (a + b) * 0.5,
                across * 0.721,
                side.normalized() * across.length * 0.44,
                r,
                mat,
                13,
            )

    def rivets(self, c, x, y, r, n, mat):
        for i in range(n):
            angle = tau * i / n
            self.bead(c + x * cos(angle) + y * sin(angle), r, mat)

    def cord(self, fn, r, mat, other, n, ref):
        """Two dyed strands twisted around a core."""
        self.line(fn, r * 0.76, mat, n * 4, ref)
        for sign, m in ((-1, mat), (1, other)):

            def plait(t):
                axis = (fn(min(1, t + 0.0001)) - fn(max(0, t - 0.0001))).normalized()
                a = axis.cross(ref).normalized()
                b = axis.cross(a)
                return fn(t) + r * 0.55 * sign * (
                    a * cos(tau * n * t) + b * sin(tau * n * t)
                )

            self.line(plait, 0.534 * r, m, n * 8, ref)


def upper(s, slot, t, r, offset, cloth, rim, bone="Arm"):
    """A layered shoulder cap with lining that wraps the upper sleeve."""
    a = bone + "." + str(s)
    b = "Forearm." + str(s)
    p = Piece(slot, a)
    c = joint(a).lerp(joint(b), t) + offset
    top = p.plate(c, X * s * r, F * r * 1.035, Z * r * 0.559, cloth)
    for v in (0.283, 0.636):
        p.line(lambda u: top(u, v), 0.039 * r, rim, 31)

    def lining(u, v):
        h, w = section(v, [(-0.141, 0.718), (-0.119, 0.874), (-0.097, 0.964)])
        return c + r * (h * Z + w * (X * s * cos(tau * u) + F * 1.035 * sin(tau * u)))

    p.grid(lining, 32, 4, cloth)
    return p, c, top


def cuff(s, slot, radius, width, t, cloth, edge):
    a = "Forearm." + str(s)
    p = Piece(slot, a)
    return (
        p,
        *p.sleeve(joint(a), joint("Hand." + str(s)), radius, width, t, s, cloth, edge),
    )
