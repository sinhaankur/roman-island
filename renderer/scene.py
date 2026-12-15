# scene.py: build clay scenes from primitives and render them with ./clay
import math, os, subprocess, contextlib
import numpy as np

def rot(yaw=0.0, pitch=0.0, roll=0.0):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return Ry @ Rx @ Rz

def hexrgb(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def shade(h, f):
    r, g, b = hexrgb(h); return '#%02x%02x%02x' % tuple(int(max(0, min(255, round(c * 255 * f)))) for c in (r, g, b))

def mixhex(a, b, t):
    A, B = hexrgb(a), hexrgb(b); return '#%02x%02x%02x' % tuple(int(round((x + (y - x) * t) * 255)) for x, y in zip(A, B))

class Scene:
    def __init__(self):
        self.mats, self.mi, self.prims = [], {}, []
        self.stone = True
        self.stack = [(np.eye(3), np.zeros(3), 1.0)]
        self.gid, self.cur, self.curk = 0, None, 0.0

    STONE = {'#cbb38a': 10, '#e2d4b8': 10, '#d8ccb4': 10, '#efe7d8': 12, '#e6dccb': 12, '#b8653f': 11, '#d6cab0': 13, '#ddd2b8': 13, '#c99a72': 11,
             '#ead9b9': 14, '#efe0c2': 14, '#e4c9a1': 14, '#f2e6cf': 14, '#dcc39a': 14, '#e9d2b8': 14, '#e8cfae': 14, '#d9b994': 14, '#e7d6b6': 14, '#e4d3b3': 10, '#e2d2b2': 10, '#e0cfa8': 10, '#e2d4b8': 10, '#e6d5b4': 14}
    def mat(self, hexcol, kind=0):
        if kind == 0 and self.stone: kind = Scene.STONE.get(hexcol.lower(), 0)
        key = (hexcol.lower(), kind)
        if key not in self.mi: self.mi[key] = len(self.mats); self.mats.append(key)
        return self.mi[key]

    @contextlib.contextmanager
    def at(self, pos=(0, 0, 0), yaw=0.0, scale=1.0, pitch=0.0, roll=0.0):
        R0, t0, f0 = self.stack[-1]; Rl = rot(yaw, pitch, roll)
        self.stack.append((R0 @ Rl, R0 @ (f0 * np.array(pos, float)) + t0, f0 * scale))
        try: yield
        finally: self.stack.pop()

    @contextlib.contextmanager
    def group(self, k=0.0):
        prev = (self.cur, self.curk); self.gid += 1; self.cur, self.curk = self.gid, k
        try: yield
        finally: self.cur, self.curk = prev

    # ---- helpers
    def W(self, p):
        R, t, f = self.stack[-1]; return R @ (f * np.array(p, float)) + t
    def _grp(self):
        if self.cur is not None: return self.cur
        self.gid += 1; return self.gid
    def _clip(self, clip):
        if clip is None: return (0, (0, 0, 0), 0.0)
        R, t, f = self.stack[-1]; n = np.array(clip[0], float); L = np.linalg.norm(n); n = n / L; nw = R @ n
        return (1, nw, clip[1] / L * f + float(nw @ t))
    def _push(self, typ, col, kind, op, k, c, Rm, s, a, b, r1, r2, rr, clip, bmin, bmax):
        m = self.mat(col, kind); cl = self._clip(clip)
        if k is None: k = self.curk
        self.prims.append([typ, op, self._grp(), m, k, *c, *Rm.flatten(), *s, *a, *b, r1, r2, rr, cl[0], *cl[1], cl[2], *bmin, *bmax])

    def sphere(self, c, r, col, kind=0, op=0, k=None, clip=None):
        R, t, f = self.stack[-1]; cw = self.W(c); r = r * f
        self._push(0, col, kind, op, k, cw, np.eye(3), (1, 1, 1), (0, 0, 0), (0, 0, 0), r, 0, 0, clip, cw - r, cw + r)
    def ell(self, c, radii, col, kind=0, op=0, k=None, clip=None, yaw=0, pitch=0, roll=0):
        R, t, f = self.stack[-1]; cw = self.W(c); a = np.array(radii, float) * f; Rm = R @ rot(yaw, pitch, roll); m = a.max()
        self._push(1, col, kind, op, k, cw, Rm, (1, 1, 1), a, (0, 0, 0), 0, 0, 0, clip, cw - m, cw + m)
    def cone(self, a, b, r1, r2, col, kind=0, op=0, k=None, clip=None):
        R, t, f = self.stack[-1]; aw, bw = self.W(a), self.W(b); r1, r2 = r1 * f, r2 * f; m = max(r1, r2)
        self._push(2, col, kind, op, k, (0, 0, 0), np.eye(3), (1, 1, 1), aw, bw, r1, r2, 0, clip, np.minimum(aw, bw) - m, np.maximum(aw, bw) + m)
    def box(self, c, half, col, rr=0.02, kind=0, op=0, k=None, clip=None, yaw=0, pitch=0, roll=0):
        R, t, f = self.stack[-1]; cw = self.W(c); h = np.array(half, float) * f; Rm = R @ rot(yaw, pitch, roll); e = np.abs(Rm) @ h
        self._push(3, col, kind, op, k, cw, Rm, (1, 1, 1), h, (0, 0, 0), 0, 0, min(rr * f, h.min() * 0.999), clip, cw - e, cw + e)
    def torus(self, c, Rr, r, col, kind=0, op=0, k=None, clip=None, yaw=0, pitch=0, roll=0):
        R, t, f = self.stack[-1]; cw = self.W(c); Rm = R @ rot(yaw, pitch, roll); m = (Rr + r) * f
        self._push(4, col, kind, op, k, cw, Rm, (1, 1, 1), (0, 0, 0), (0, 0, 0), Rr * f, r * f, 0, clip, cw - m, cw + m)
    def cyl(self, c, r, h, col, rr=0.01, kind=0, op=0, k=None, clip=None, yaw=0, pitch=0, roll=0):
        R, t, f = self.stack[-1]; cw = self.W(c); Rm = R @ rot(yaw, pitch, roll); m = math.hypot(r, h) * f
        self._push(5, col, kind, op, k, cw, Rm, (1, 1, 1), (0, 0, 0), (0, 0, 0), r * f, h * f, min(rr * f, r * f * 0.99, h * f * 0.99), clip, cw - m, cw + m)
    def ccone(self, a, b, ra, rb, col, rr=0.02, squash=(1, 1, 1), kind=0, op=0, k=None, clip=None):
        # a capped cone from a to b (local), elliptical when squash is not 1
        R, t, f = self.stack[-1]; a, b = np.array(a, float), np.array(b, float); mid = (a + b) / 2; s = np.array(squash, float)
        cw = self.W(mid); aq, bq = (a - mid) * f / s, (b - mid) * f / s
        ends = [cw + R @ (s * aq), cw + R @ (s * bq)]; m = max(ra, rb) * f * s.max()
        self._push(6, col, kind, op, k, cw, R, s, aq, bq, ra * f, rb * f, min(rr * f, ra * f * 0.99, rb * f * 0.99), clip, np.minimum(*ends) - m, np.maximum(*ends) + m)

    def write(self, path, W, H, px, el, az, target, light=(-0.55, 0.85, 0.42), grid=96):
        with open(path, 'w') as fh:
            fh.write('C %d %d %.5f %.4f %.4f %.5f %.5f %.5f\n' % (W, H, px, el, az, *target)); fh.write('G %d\n' % grid)
            if getattr(self, 'bounds', None): fh.write('B %.4f %.4f %.4f %.4f %.4f %.4f\n' % tuple(self.bounds))
            fh.write('L %.4f %.4f %.4f\n' % tuple(light))
            for hexcol, kind in self.mats: fh.write('M %.5f %.5f %.5f %d\n' % (*hexrgb(hexcol), kind))
            for p in self.prims: fh.write('P ' + ' '.join('%.6g' % float(v) for v in p) + '\n')

    def render(self, name, W, H, px, el=30, az=38, target=(0, 0.5, 0), light=(-0.55, 0.85, 0.42), ss=2, out='out', grid=96, pos=False):
        os.makedirs(out, exist_ok=True); sp = f'{out}/{name}.txt'; self.write(sp, W, H, px, el, az, target, light, grid)
        args = ['./clay', sp, f'{out}/{name}.rgba', f'{out}/{name}.depth', str(ss)] + ([f'{out}/{name}.pos'] if pos else [])
        r = subprocess.run(args, capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr)
        rgba = np.fromfile(f'{out}/{name}.rgba', np.uint8).reshape(H, W, 4); dep = np.fromfile(f'{out}/{name}.depth', np.float32).reshape(H, W)
        if pos: return rgba, dep, np.fromfile(f'{out}/{name}.pos', np.float32).reshape(H, W, 3), r.stderr.strip()
        return rgba, dep, r.stderr.strip()
    def extend(self, other):
        # append another scene's primitives (materials remapped, groups renumbered)
        off = self.gid + 1
        for p in other.prims:
            q = list(p); key = other.mats[int(p[3])]; q[3] = self.mat(*key); q[2] = int(p[2]) + off; self.prims.append(q)
        self.gid = off + other.gid + 1

def camera_vectors(el, az):
    el, az = math.radians(el), math.radians(az)
    fwd = np.array([-math.cos(el) * math.sin(az), -math.sin(el), -math.cos(el) * math.cos(az)])
    right = np.array([math.cos(az), 0, -math.sin(az)]); up = np.array([-math.sin(el) * math.sin(az), math.cos(el), -math.sin(el) * math.cos(az)])
    return fwd, right, up
