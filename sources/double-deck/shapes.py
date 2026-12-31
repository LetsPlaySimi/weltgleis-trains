"""Shapes for models that are made with numbers: every face knows its material, its normals and maybe its place in a texture."""
import math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt


def V(*c):
    return np.array(c, float)


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


class Mesh:
    """Faces with their own corners. `isl` is the island of the texture that a painted face belongs to, `tint` its own colour."""

    def __init__(self):
        self.faces = []  # (points, normals, material, island, tint, uv)

    def add(self, pts, mat, normals=None, isl=None, tint=None, uv=None):
        pts = np.asarray(pts, float)
        if normals is None:
            n = newell(pts)
            if np.linalg.norm(n) < 1e-12:
                return
            normals = np.repeat(unit(n)[None], len(pts), 0)
        else:
            # Where a surface is mirrored or has an edge, its slope can give the opposite direction. The side that is seen decides.
            normals, n = np.array(normals, float), newell(pts)
            if np.linalg.norm(n) > 1e-12:
                normals[normals @ unit(n) < -0.05] *= -1
        self.faces.append((pts, np.asarray(normals, float), mat, isl, tint, uv))

    def extend(self, other, matrix=None):
        if matrix is None:
            self.faces += other.faces
            return self
        m = np.array(matrix, float)
        r = m[:3, :3]
        flip = np.linalg.det(r) < 0
        nr = np.linalg.inv(r).T
        for p, n, *rest in other.faces:
            p, n = p @ r.T + m[:3, 3], n @ nr.T
            n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            uv = rest[3]
            if flip:
                p, n = p[::-1], n[::-1]
                uv = uv[::-1] if uv is not None else None
            self.faces.append((p, n, *rest[:3], uv))
        return self

    def triangles(self):
        return sum(len(f[0]) - 2 for f in self.faces)

    # ---- Simple shapes

    def grid(self, P, mat, closed_u=False, closed_v=False, flip=False, isl=None, tint=None, normals=None, uv=None):
        """A smooth surface through a net of points P[i][j]. Its normal points to d/di x d/dj."""
        P = np.asarray(P, float)
        if normals is None:
            du = np.roll(P, -1, 0) - np.roll(P, 1, 0)
            dv = np.roll(P, -1, 1) - np.roll(P, 1, 1)
            if not closed_u:
                du[0], du[-1] = P[1] - P[0], P[-1] - P[-2]
            if not closed_v:
                dv[:, 0], dv[:, -1] = P[:, 1] - P[:, 0], P[:, -1] - P[:, -2]
            normals = np.cross(du, dv)
            ln = np.linalg.norm(normals, axis=2, keepdims=True)
            normals = normals / np.maximum(ln, 1e-12)
        if flip:
            normals = -normals
        a, b = P.shape[:2]
        for i in range(a if closed_u else a - 1):
            for j in range(b if closed_v else b - 1):
                k = [(i, j), ((i + 1) % a, j), ((i + 1) % a, (j + 1) % b), (i, (j + 1) % b)]
                if flip:
                    k = k[::-1]
                # Where two corners fall together there is a triangle.
                c = [k[q] for q in range(4) if np.linalg.norm(P[k[q]] - P[k[q - 1]]) > 1e-6]
                if len(c) < 3:
                    continue
                self.add([P[q] for q in c], mat, [normals[q] for q in c], isl, tint, None if uv is None else [uv[q] for q in c])

    def box(self, a, b, mat, bevel=0.0, isl=None, tint=None, skip=""):
        """From corner a to corner b. The edges are cut and shaded as if they were round. `skip`: sides without a face, such as "-x+z"."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float)
        # An edge of a few millimetres is not worth 32 triangles.
        w = min(bevel, (b - a).min() * 0.49) if bevel > 0.006 else 0.0
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for s in (0, 1):
                if ("-+"[s] + "xyz"[ax]) in skip:
                    continue
                p = []
                for cu, cv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = np.zeros(3)
                    q[ax] = (a, b)[s][ax]
                    q[u] = a[u] + w if cu == 0 else b[u] - w
                    q[v] = a[v] + w if cv == 0 else b[v] - w
                    p.append(q)
                self.add(p if s else p[::-1], mat, None, isl, tint)
        if w <= 0:
            return
        N = np.eye(3)
        for ax in range(3):  # edges along ax
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for su in (-1, 1):
                for sv in (-1, 1):
                    def at(end, on_u):
                        q = np.zeros(3)
                        q[ax] = a[ax] + w if end == 0 else b[ax] - w
                        q[u] = (b[u] if su > 0 else a[u]) - (0 if on_u else su * w)
                        q[v] = (b[v] if sv > 0 else a[v]) - (sv * w if on_u else 0)
                        return q
                    p = [at(0, True), at(1, True), at(1, False), at(0, False)]
                    n = [N[u] * su, N[u] * su, N[v] * sv, N[v] * sv]
                    if np.dot(newell(np.array(p)), N[u] * su + N[v] * sv) < 0:
                        p, n = p[::-1], n[::-1]
                    self.add(p, mat, n, isl, tint)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    s = V(sx, sy, sz)
                    c = np.where(s > 0, b, a)
                    p = [c - s * w * (1 - N[k]) for k in range(3)]
                    n = [N[k] * s[k] for k in range(3)]
                    if np.dot(newell(np.array(p)), s) < 0:
                        p, n = p[::-1], n[::-1]
                    self.add(p, mat, n, isl, tint)

    def prism(self, poly, mat, origin, ex, ey, depth, bevel=0.0, holes=(), isl=None, tint=None, back=True, smooth=0.0):
        """A flat shape `poly` in the plane of ex and ey, made thick along ex x ey. `smooth`: edges of the outline below this angle look round."""
        ex, ey, o = V(*ex), V(*ey), V(*origin)
        ez = np.cross(ex, ey)
        to3 = lambda q, h: o + ex * q[0] + ey * q[1] + ez * h
        poly = ccw(poly)
        inner = inset(poly, bevel) if bevel else poly
        for h, up in ((depth, True), (0.0, False)):
            if not up and not back:
                continue
            pts, tris = triangulate(inner if bevel else poly, holes)
            for t in tris:
                p = [to3(pts[i], h) for i in (t if up else t[::-1])]
                self.add(p, mat, None, isl, tint)
        outlines = [(poly, inner, 1)] + [(ccw(h), ccw(h), -1) for h in holes]
        for line, small, sign in outlines:
            n = len(line)
            ns = edge_normals(line) * sign
            vn = corner_normals(ns, smooth)
            for i in range(n):
                j = (i + 1) % n
                na, nb = [ex * q[0] + ey * q[1] for q in (vn[i][1], vn[j][0])]
                lo, hi = (bevel if back else 0.0, depth - bevel) if sign > 0 else (0.0, depth)
                p = [to3(line[i], lo), to3(line[j], lo), to3(line[j], hi), to3(line[i], hi)]
                m = [na, nb, nb, na]
                self.add(p if sign > 0 else p[::-1], mat, m if sign > 0 else m[::-1], isl, tint)
                if bevel and sign > 0:
                    self.add([to3(line[i], hi), to3(line[j], hi), to3(small[j], depth), to3(small[i], depth)], mat, [na, nb, ez, ez], isl, tint)
                    if back:
                        self.add([to3(small[i], 0), to3(small[j], 0), to3(line[j], lo), to3(line[i], lo)], mat, [-ez, -ez, nb, na], isl, tint)

    def lathe(self, profile, mat, origin, axis, n=16, crease=35.0, isl=None, tint=None, start=0.0):
        """A profile of (radius, height) pairs turned about an axis. The outside is on the left of the profile's way up... """
        o, ez = V(*origin), unit(V(*axis))
        ex = unit(np.cross(ez, V(0, 0, 1) if abs(ez[2]) < 0.9 else V(1, 0, 0)))
        ey = np.cross(ez, ex)
        ang = start + np.arange(n) * 2 * math.pi / n
        ring = np.outer(np.cos(ang), ex) + np.outer(np.sin(ang), ey)
        pr = np.array(profile, float)
        d = np.diff(pr, axis=0)
        sn = np.stack([d[:, 1], -d[:, 0]], 1)
        sn /= np.maximum(np.linalg.norm(sn, axis=1, keepdims=True), 1e-12)
        c = math.cos(math.radians(crease))
        for k in range(len(pr) - 1):
            if np.linalg.norm(d[k]) < 1e-9:
                continue
            n0 = unit(sn[k] + sn[k - 1]) if k > 0 and sn[k] @ sn[k - 1] > c else sn[k]
            n1 = unit(sn[k] + sn[k + 1]) if k < len(sn) - 1 and sn[k] @ sn[k + 1] > c else sn[k]
            (r0, h0), (r1, h1) = pr[k], pr[k + 1]
            for i in range(n):
                j = (i + 1) % n
                p, m = [], []
                for r, h, q, w in ((r0, h0, i, n0), (r0, h0, j, n0), (r1, h1, j, n1), (r1, h1, i, n1)):
                    if r < 1e-9 and p and np.linalg.norm(p[-1] - (o + ez * h)) < 1e-9:
                        continue
                    p.append(o + ring[q] * r + ez * h)
                    m.append(ring[q] * w[0] + ez * w[1])
                if len(p) >= 3:
                    self.add(p, mat, m, isl, tint)

    def cyl(self, a, b, r, mat, n=12, caps=True, bevel=0.0, r2=None, tint=None):
        a, b = V(*a), V(*b)
        h = np.linalg.norm(b - a)
        r2 = r if r2 is None else r2
        w = bevel if bevel > 0.006 else 0.0
        pr = ([(0, 0)] if caps else []) + ([(r - w, 0), (r, w), (r2, h - w), (r2 - w, h)] if w else [(r, 0), (r2, h)]) + ([(0, h)] if caps else [])
        self.lathe(pr, mat, a, b - a, n, 35 if not w else 50, tint=tint)

    def tube(self, path, r, mat, n=8, caps=True, closed=False, tint=None):
        """A pipe along points."""
        P = np.array(path, float)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        if not closed:
            T[0], T[-1] = P[1] - P[0], P[-1] - P[-2]
        T = np.array([unit(t) for t in T])
        x = unit(np.cross(T[0], V(0, 0, 1) if abs(T[0][2]) < 0.9 else V(1, 0, 0)))
        rings, normals = [], []
        for i, t in enumerate(T):
            x = unit(x - t * (x @ t))
            y = np.cross(t, x)
            a = np.arange(n) * 2 * math.pi / n
            m = np.outer(np.cos(a), x) + np.outer(np.sin(a), y)
            rings.append(P[i] + m * (r if np.isscalar(r) else r[i]))
            normals.append(m)
        self.grid(np.array(rings), mat, closed_u=closed, closed_v=True, flip=True, tint=tint, normals=-np.array(normals))
        if caps and not closed:
            self.add(rings[0][::-1], mat, tint=tint)
            self.add(rings[-1], mat, tint=tint)

    def cable(self, points, r, mat, n=5, steps=10, tint=None):
        """A pipe that hangs smoothly through a few points."""
        c = spline(points)
        self.tube([c(t) for t in np.linspace(0, 1, steps + 1)], r, mat, n, caps=False, tint=tint)

    def spring(self, base, height, R, r, turns, mat, seg=10, n=6, tint=None):
        """A coil spring, upright, with flat ends."""
        k = int(turns * seg)
        t = np.arange(k + 1) / seg
        z = r + (height - 2 * r) * np.clip((t - 0.6) / (turns - 1.2), 0, 1)
        a = t * 2 * math.pi
        self.tube(np.stack([base[0] + R * np.cos(a), base[1] + R * np.sin(a), base[2] + z], 1), r, mat, n, tint=tint)

    def surface(self, f, outline, mat, holes=(), step=(0.1, 0.1), isl=None, tint=None, flip=False, extra=None):
        """A piece of the curved surface f(a, b) with any outline and holes. The normals are those of the surface."""
        pts, tris = triangulate(outline, holes, step, extra)
        e = 1e-4
        P = np.array([f(*q) for q in pts])
        N = np.array([unit(np.cross(f(q[0] + e, q[1]) - f(q[0] - e, q[1]), f(q[0], q[1] + e) - f(q[0], q[1] - e))) for q in pts])
        if flip:
            N = -N
        for t in tris:
            t = t[::-1] if flip else t
            self.add(P[list(t)], mat, N[list(t)], isl, tint)

    def rim(self, f, line, mat, depth, tint=None, inward=True, flip=False, isl=None):
        """A band along a closed line on f, going `depth` below the surface: the edge of a hole."""
        e = 1e-4
        line = ccw(line)
        P = np.array([f(*q) for q in line])
        N = np.array([unit(np.cross(f(q[0] + e, q[1]) - f(q[0] - e, q[1]), f(q[0], q[1] + e) - f(q[0], q[1] - e))) for q in line])
        if flip:
            N = -N
        Q = P - N * depth
        n = len(line)
        for i in range(n):
            j = (i + 1) % n
            p = [P[i], P[j], Q[j], Q[i]]
            if inward == flip:
                p = p[::-1]
            self.add(p, mat, isl=isl, tint=tint)


# ---- Flat shapes

def newell(p):
    q = np.roll(p, -1, 0)
    return np.cross(p, q).sum(0)


def ccw(p):
    p = [tuple(map(float, q)) for q in p]
    a = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    return p if a > 0 else p[::-1]


def edge_normals(p):
    p = np.array(p)
    d = np.roll(p, -1, 0) - p
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def corner_normals(ns, smooth):
    """For each corner the normals towards the edge before and the edge after it."""
    c = math.cos(math.radians(smooth))
    out = []
    for i in range(len(ns)):
        a, b = ns[i - 1], ns[i]
        m = unit(a + b) if smooth and a @ b > c else None
        out.append((a, b) if m is None else (m, m))
    return out


def inset(p, d):
    p = np.array(ccw(p))
    ns = edge_normals(p)
    out = []
    for i in range(len(p)):
        a, b = ns[i - 1], ns[i]
        out.append(tuple(p[i] - (a + b) * d / max(1 + a @ b, 0.3)))
    return out


def rounded(points, r, n=4):
    """A shape with round corners. r is one radius or one for each corner."""
    out = []
    k = len(points)
    for i in range(k):
        p, a, b = (np.array(points[j % k], float) for j in (i, i - 1, i + 1))
        ri = r if np.isscalar(r) else r[i]
        if ri <= 0:
            out.append(tuple(p))
            continue
        u, v = unit(a - p), unit(b - p)
        half = math.acos(max(-1, min(1, u @ v))) / 2
        cut = min(ri / math.tan(half), np.linalg.norm(a - p) * 0.49, np.linalg.norm(b - p) * 0.49)
        s, e = p + u * cut, p + v * cut
        for t in np.linspace(0, 1, n + 1):
            # A quadratic curve with the weight of a circle.
            w = math.sin(half)
            q = ((1 - t) ** 2 * s + 2 * t * (1 - t) * w * p + t * t * e) / ((1 - t) ** 2 + 2 * t * (1 - t) * w + t * t)
            out.append(tuple(q))
    return out


def rect(x0, y0, x1, y1, r=0.0, n=4):
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return rounded(p, r, n) if r else p


def circle(x, y, r, n=16, ry=None):
    return [(x + r * math.cos(2 * math.pi * i / n), y + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]


def inside(q, poly):
    x, y = q
    hit = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[i - 1]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def distance(q, poly):
    q, p = np.array(q), np.array(poly)
    d = np.roll(p, -1, 0) - p
    t = np.clip(((q - p) * d).sum(1) / np.maximum((d * d).sum(1), 1e-18), 0, 1)
    return np.linalg.norm(p + d * t[:, None] - q, axis=1).min()


def triangulate(outline, holes=(), step=None, extra=None):
    """Points and triangles of a shape with holes. With `step`, lines of a net are added so that it can bend."""
    outline, holes = ccw(outline), [ccw(h) for h in holes]
    pts, edges = [], []
    for line in [outline, *holes]:
        if step is not None:
            fine = []
            for i in range(len(line)):
                a, b = np.array(line[i]), np.array(line[(i + 1) % len(line)])
                k = max(1, math.ceil(max(abs(b - a) / np.array(step)) - 1e-6))
                fine += [tuple(a + (b - a) * t / k) for t in range(k)]
            line = fine
        s = len(pts)
        pts += line
        edges += [(s + i, s + (i + 1) % len(line)) for i in range(len(line))]
    if step is not None:
        o = np.array(outline)
        lo, hi = o.min(0), o.max(0)
        nx, ny = [max(1, round((hi[i] - lo[i]) / step[i])) for i in (0, 1)]
        gap = min(step) * 0.35
        for i in range(1, nx):
            for j in range(1, ny):
                q = (lo[0] + (hi[0] - lo[0]) * i / nx, lo[1] + (hi[1] - lo[1]) * j / ny)
                if inside(q, outline) and not any(inside(q, h) for h in holes) and min(distance(q, l) for l in [outline, *holes]) > gap:
                    pts.append(q)
    pts += list(extra or [])
    r = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-7)
    P = [tuple(p) for p in r[0]]
    tris = []
    for f in r[2]:
        c = np.mean([P[i] for i in f], 0)
        if inside(c, outline) and not any(inside(c, h) for h in holes):
            a = P[f[0]], P[f[1]], P[f[2]]
            area = (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]) - (a[2][0] - a[0][0]) * (a[1][1] - a[0][1])
            if abs(area) > 1e-10:
                tris.append(tuple(f) if area > 0 else tuple(f)[::-1])
    return P, tris


def spline(points, closed=False):
    """A smooth curve through points, as a function of 0 to 1 (by length)."""
    P = np.array(points, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    d /= d[-1]
    m = np.zeros_like(P)
    for i in range(len(P)):
        a, b = max(i - 1, 0), min(i + 1, len(P) - 1)
        m[i] = (P[b] - P[a]) / (d[b] - d[a])

    def at(t):
        t = min(max(t, 0.0), 1.0)
        i = min(np.searchsorted(d, t, side="right") - 1, len(P) - 2)
        h = d[i + 1] - d[i]
        u = (t - d[i]) / h
        return ((2 * u**3 - 3 * u**2 + 1) * P[i] + (u**3 - 2 * u**2 + u) * h * m[i] + (-2 * u**3 + 3 * u**2) * P[i + 1] + (u**3 - u**2) * h * m[i + 1])

    return at


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def move(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


MIRROR_X = Matrix.Diagonal((-1, 1, 1, 1))
MIRROR_Y = Matrix.Diagonal((1, -1, 1, 1))
TURN = Matrix.Rotation(math.pi, 4, "Z")
