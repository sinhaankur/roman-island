# models.py: clay models of people, animals, plants and buildings (all original designs)
import math
import numpy as np
from scene import shade, mixhex

SANDAL, EYE, BLUSH, WOOD, STONE = '#7a4e2e', '#2a1d16', '#e8907e', '#8a6038', '#d8ccb4'

def _path(sc, pts, r, col, **kw):
    for a, b in zip(pts[:-1], pts[1:]): sc.cone(a, b, r if not isinstance(r, tuple) else r[0], r if not isinstance(r, tuple) else r[1], col, **kw)

def head(sc, p):
    skin, hair, st, beard = p['skin'], p.get('hair', '#4a3a2e'), p.get('style', 'short'), p.get('beard', 0)
    hy = 0.79
    with sc.group(k=0.012):
        sc.ell((0, hy, 0.005), (0.145, 0.15, 0.14), skin, kind=4)
        if p.get('snub'): sc.ell((0, hy - 0.03, 0.142), (0.03, 0.022, 0.024), skin, kind=4)
        else: sc.ell((0, hy - 0.025, 0.142), (0.02, 0.028, 0.022), skin, kind=4)
        for sx in (-1, 1): sc.ell((sx * 0.142, hy, -0.005), (0.022, 0.034, 0.018), skin, kind=4)
        if not beard: sc.ell((0, hy - 0.062, 0.137), (0.022, 0.006, 0.02), '#9a5040', op=2, k=0.006)
        for sx in (-1, 1): sc.sphere((sx * 0.085, hy - 0.035, 0.112), 0.03, BLUSH, op=2, k=0.03)
    with sc.group():
        for sx in (-1, 1):
            sc.ell((sx * 0.054, hy + 0.008, 0.126), (0.019, 0.026, 0.013), EYE, kind=2)
            sc.sphere((sx * 0.054 + 0.006, hy + 0.017, 0.136), 0.0055, '#ffffff', op=2, k=0.002)

    with sc.group(k=0.01):
        for sx in (-1, 1): sc.cone((sx * 0.03, hy + 0.052, 0.134), (sx * 0.076, hy + 0.047, 0.122), 0.011, 0.009, shade(hair, 0.9))
    with sc.group(k=0.018):
        cap = lambda: sc.ell((0, hy + 0.03, -0.012), (0.156, 0.136, 0.156), hair, clip=((0, -1, 0.45), -(hy - 0.015)))
        if st == 'bald':
            sc.torus((0, hy - 0.005, -0.01), 0.132, 0.036, hair, clip=((0, 0, 1), 0.02))
        else:
            cap()
            if st in ('short', 'bun', 'long'):
                for x in (-0.085, -0.042, 0, 0.042, 0.085): sc.sphere((x, hy + 0.072, 0.118 - abs(x) * 0.35), 0.032, hair)
            if st == 'short':
                for i, (x, z) in enumerate(((-0.07, 0.05), (0.0, 0.07), (0.07, 0.05), (-0.09, -0.04), (-0.03, -0.01), (0.04, -0.02), (0.1, -0.05), (-0.05, -0.1), (0.04, -0.11))):
                    sc.ell((x, hy + 0.128 - (x * x + z * z) * 1.1, z - 0.01), (0.04, 0.018, 0.055), hair, pitch=-0.35 - z * 2.0, yaw=x * 3.0)
            if st == 'curly':
                for i in range(13):
                    a = i * 2.39996; r = math.sqrt((i + 0.5) / 13); th = r * 1.25
                    v = np.array([math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)])
                    if v[2] * 0.45 + 0.0 > v[1] * 1.2 + 0.25: continue
                    sc.sphere((v[0] * 0.15, hy + 0.03 + v[1] * 0.13, -0.012 + v[2] * 0.15), 0.042, hair)
            if st == 'long':
                sc.ell((0, hy - 0.06, -0.07), (0.15, 0.16, 0.095), hair)
                for sx in (-1, 1): sc.ell((sx * 0.13, hy - 0.06, 0.0), (0.04, 0.12, 0.06), hair)
            if st == 'bun':
                sc.sphere((0, hy + 0.07, -0.15), 0.062, hair); sc.torus((0, hy + 0.05, -0.012), 0.15, 0.012, shade(hair, 0.8), pitch=0.35)
    if beard:
        with sc.group(k=0.02):
            if beard == 1: sc.ell((0, hy - 0.055, 0.03), (0.138, 0.098, 0.125), hair, clip=((0, 1, 0.22), hy - 0.03))
            else:
                sc.ell((0, hy - 0.085, 0.05), (0.135, 0.13, 0.115), hair, clip=((0, 1, 0.22), hy - 0.025))
                sc.sphere((0, hy - 0.19, 0.1), 0.065, hair); sc.cone((0, hy - 0.12, 0.08), (0, hy - 0.2, 0.1), 0.08, 0.06, hair)
                if p.get('style') == 'curly':
                    for x, y in ((-0.06, -0.14), (0.06, -0.14), (0, -0.23), (-0.08, -0.08), (0.08, -0.08)): sc.sphere((x, hy + y, 0.11), 0.035, hair)
            sc.cone((-0.05, hy - 0.04, 0.14), (0.05, hy - 0.04, 0.14), 0.017, 0.017, hair)
    if p.get('wreath'):
        with sc.group(k=0.006):
            sc.torus((0, hy + 0.075, -0.01), 0.15, 0.016, '#6f8a46', kind=3, pitch=0.12)
            for i in range(14):
                a = i / 14 * 2 * math.pi
                sc.ell((math.cos(a) * 0.152, hy + 0.08 - math.sin(a) * 0.018, -0.01 + math.sin(a) * 0.152), (0.024, 0.012, 0.04), '#7f9a4a', kind=3, yaw=-a)

def held(sc, attr, hpos):
    x, y, z = hpos
    if attr == 'scroll':
        with sc.group(k=0.005):
            sc.cyl((x, y + 0.02, z + 0.02), 0.034, 0.075, '#efe4c8', rr=0.012)
            for dy in (-0.075, 0.075): sc.sphere((x, y + 0.02 + dy, z + 0.02), 0.02, '#8a6a3a')
    elif attr == 'codex':
        with sc.group():
            sc.box((x, y + 0.01, z + 0.03), (0.055, 0.07, 0.02), '#7a3a2a', rr=0.012)
            sc.box((x, y + 0.01, z + 0.03), (0.06, 0.075, 0.008), '#d9a74a', rr=0.004, op=2, k=0.004)
    elif attr == 'globe':
        with sc.group(k=0.004):
            c = (x, y + 0.1, z + 0.02)
            for pitch, yaw in ((0, 0), (math.pi / 2, 0), (math.pi / 2, math.pi / 2), (0.4, 0.3)): sc.torus(c, 0.07, 0.008, '#d0a050', kind=1, pitch=pitch, yaw=yaw)
            sc.sphere(c, 0.025, '#5b84c4', kind=1); sc.cone((x, y, z + 0.02), c, 0.01, 0.01, '#b08040', kind=1)
    elif attr == 'disk':
        with sc.group(k=0.004):
            sc.cyl((x, y + 0.07, z + 0.05), 0.075, 0.01, '#c08a4a', kind=1, pitch=math.pi / 2); sc.torus((x, y + 0.07, z + 0.062), 0.06, 0.008, '#e0b060', kind=1, pitch=math.pi / 2)
    elif attr == 'jar':
        with sc.group(k=0.02):
            sc.ell((x, y + 0.02, z + 0.04), (0.075, 0.095, 0.075), '#c5764a'); sc.cyl((x, y + 0.12, z + 0.04), 0.03, 0.03, '#c5764a'); sc.torus((x, y + 0.15, z + 0.04), 0.035, 0.012, '#b3653d')
    elif attr == 'sprig':
        with sc.group(k=0.004):
            sc.cone((x, y - 0.02, z + 0.02), (x + 0.02, y + 0.2, z + 0.04), 0.008, 0.005, '#5f7f3a')
            for i, (dx, dy) in enumerate(((-0.03, 0.06), (0.04, 0.1), (-0.02, 0.15), (0.03, 0.19))): sc.ell((x + dx, y + dy, z + 0.03), (0.032, 0.012, 0.018), '#7f9a4a', kind=3, roll=0.6 if dx > 0 else -0.6)
    elif attr == 'lamp':  # a laterna: a bronze lantern with panes of shaved horn, carried by its ring at night
        lx, ly, lz = x, y - 0.02, z + 0.07
        with sc.group(k=0.008):
            sc.cyl((lx, ly + 0.012, lz), 0.05, 0.012, '#8a6a3a', rr=0.004)
            sc.ccone((lx, ly + 0.15, lz), (lx, ly + 0.205, lz), 0.053, 0.014, '#8a6a3a', rr=0.004)
            sc.torus((lx, ly + 0.228, lz), 0.02, 0.005, '#6f5530')
            for k_ in range(4):
                a_ = k_ * math.pi / 2 + math.pi / 4; sc.cyl((lx + math.cos(a_) * 0.047, ly + 0.085, lz + math.sin(a_) * 0.047), 0.006, 0.07, '#7a5c32', rr=0.002)
        with sc.group(k=0.012): sc.cyl((lx, ly + 0.085, lz), 0.044, 0.062, '#f6cf72', rr=0.01, kind=4)
    elif attr == 'cup':
        with sc.group(k=0.006): sc.cyl((x, y + 0.03, z + 0.03), 0.032, 0.03, '#b06a42', rr=0.01); sc.cyl((x, y + 0.055, z + 0.03), 0.026, 0.006, '#5a2a2a', op=2, k=0.004)

class _Fig:
    """Redraws a figure built on the old short, big-headed chart with other proportions: x and z scaled by kx, y remapped piece by piece."""
    def __init__(self, sc, kx, knots): self.sc, self.kx, self.kn = sc, kx, knots  # knots: (y in, y out), ascending
    def _seg(self, y):
        kn = self.kn
        for i in range(len(kn) - 1):
            if y < kn[i + 1][0] or i == len(kn) - 2:
                (a0, b0), (a1, b1) = kn[i], kn[i + 1]; k = (b1 - b0) / (a1 - a0); return k, b0 - a0 * k
    def Y(self, y): k, b = self._seg(y); return k * y + b
    def P(self, p): return (p[0] * self.kx, self.Y(p[1]), p[2] * self.kx)
    def _kw(self, kw):
        if kw.get('k') is not None: kw['k'] = kw['k'] * self.kx
        if kw.get('clip') is not None:
            n, d = kw['clip']; k, b = self._seg(d / n[1]) if abs(n[1]) > 1e-6 else (1.0, 0.0)
            kw['clip'] = ((n[0] / self.kx, n[1] / k, n[2] / self.kx), d + n[1] * b / k)
        return kw
    def _span(self, y, h): lo, hi = self.Y(y - h), self.Y(y + h); return (lo + hi) / 2, (hi - lo) / 2
    def at(self, pos=(0, 0, 0), **kw): return self.sc.at((pos[0] * self.kx, pos[1], pos[2] * self.kx), **kw)
    def group(self, k=0.0): return self.sc.group(k * self.kx)
    def sphere(self, c, r, col, **kw): self.sc.sphere(self.P(c), r * self.kx, col, **self._kw(kw))
    def ell(self, c, radii, col, **kw): cy, ry = self._span(c[1], radii[1]); self.sc.ell((c[0] * self.kx, cy, c[2] * self.kx), (radii[0] * self.kx, ry, radii[2] * self.kx), col, **self._kw(kw))
    def cone(self, a, b, r1, r2, col, **kw): self.sc.cone(self.P(a), self.P(b), r1 * self.kx, r2 * self.kx, col, **self._kw(kw))
    def box(self, c, half, col, rr=0.02, **kw): cy, hy = self._span(c[1], half[1]); self.sc.box((c[0] * self.kx, cy, c[2] * self.kx), (half[0] * self.kx, hy, half[2] * self.kx), col, rr=rr * self.kx, **self._kw(kw))
    def torus(self, c, Rr, r, col, **kw): self.sc.torus(self.P(c), Rr * self.kx, r * self.kx, col, **self._kw(kw))
    def cyl(self, c, r, h, col, rr=0.01, **kw): cy, hy = self._span(c[1], h); self.sc.cyl((c[0] * self.kx, cy, c[2] * self.kx), r * self.kx, hy, col, rr=rr * self.kx, **self._kw(kw))
    def ccone(self, a, b, ra, rb, col, rr=0.02, **kw): self.sc.ccone(self.P(a), self.P(b), ra * self.kx, rb * self.kx, col, rr=rr * self.kx, **self._kw(kw))

# grown-up proportions: about six heads tall, long in the leg, a neck, a head a little over half the old size
BODY_KX, BODY_KN = 0.72, [(0.0, 0.0), (0.08, 0.08), (0.36, 0.486), (0.64, 0.786)]
HEAD_S, HEAD_Y = 0.58, 0.454
def _body(sc): return _Fig(sc, BODY_KX, BODY_KN)
def _headspace(sc): return _Fig(sc, HEAD_S, [(0.0, HEAD_Y), (1.0, HEAD_Y + HEAD_S)])
def _neck(sc, skin):
    with sc.group(k=0.008): sc.cone((0, 0.765, 0.0), (0, 0.85, 0.006), 0.036, 0.031, skin, kind=4)

def person(sc, p):
    """A clay figure 1.0 tall facing +z. p: dress (himation|toga|tunic|dress), colours, hair, beard, attr, pose, phase."""
    raw = sc; sc = _body(raw)
    dress, skin = p.get('dress', 'himation'), p['skin']
    base = p.get('chiton', '#eee3cc'); mantle = p.get('mantle', '#7c8fa8')
    if dress == 'toga': base, mantle = p.get('tunic', mixhex(p.get('mantle', '#d0c0a0'), '#efe4cf', 0.55)), p.get('toga', '#f3ecdc')
    if dress == 'tunic': base = p.get('tunic', mantle)
    pose, ph = p.get('pose', 'stand'), p.get('phase', 0.0)
    long = dress in ('himation', 'toga', 'dress')
    hem = 0.06 if long else 0.3
    bob = 0.012 * abs(math.cos(ph)) if pose == 'walk' else 0.0
    with sc.at((0, bob, 0)):
        # legs and sandals
        for sx in (-1, 1):
            fz = 0.075 + (0.15 * math.sin(ph) * sx if pose == 'walk' else 0); fy = (0.035 * max(0.0, math.cos(ph) * sx) if pose == 'walk' else 0) - bob
            with sc.group(k=0.02):
                if not long: sc.cone((sx * 0.066, 0.36, 0), (sx * 0.068, 0.06 + fy, fz - 0.04), 0.05, 0.04, skin, kind=4)
                else: sc.cone((sx * 0.066, 0.2, 0), (sx * 0.068, 0.06 + fy, fz - 0.04), 0.045, 0.04, skin, kind=4)
            with sc.group(k=0.01):
                sc.box((sx * 0.068, 0.012 + fy, fz), (0.05, 0.012, 0.075), shade(SANDAL, 0.62), rr=0.01)
                sc.box((sx * 0.068, 0.036 + fy, fz - 0.005), (0.042, 0.024, 0.066), skin, rr=0.022, kind=4)
                for dz in (0.035, -0.005): sc.box((sx * 0.068, 0.05 + fy, fz + dz), (0.046, 0.007, 0.011), SANDAL, rr=0.005)
                sc.torus((sx * 0.068, 0.085 + fy, fz - 0.045), 0.034, 0.007, SANDAL)
        # body garment
        with sc.group(k=0.045):
            rb = 0.19 if long else 0.185
            sc.ccone((0, hem, 0), (0, 0.6, 0), rb, 0.15, base, rr=0.05, squash=(1, 1, 0.78))
            sc.ell((0, 0.575, 0), (0.172, 0.085, 0.125), base)
            for i in range(5):  # folds pressed into the cloth, front and back
                x = -0.1 + i * 0.05
                top = 0.37 if dress == 'tunic' else 0.46
                sc.cone((x, hem + 0.01, 0.152 - abs(x) * 0.25), (x * 0.85, top, 0.14 - abs(x) * 0.22), 0.0055, 0.002, base, op=1, k=0.016)
                sc.cone((x, hem + 0.01, -0.152 + abs(x) * 0.25), (x * 0.85, top - 0.03, -0.135 + abs(x) * 0.2), 0.005, 0.002, base, op=1, k=0.016)
            sc.ccone((0, hem - 0.002, 0), (0, hem + 0.022, 0), 0.25, 0.25, shade(base, 0.9), rr=0.0, squash=(1, 1, 0.8), op=2, k=0.004)
            sc.ell((0, 0.64, 0.02), (0.075, 0.03, 0.06), shade(base, 0.82), op=2, k=0.008)
            if p.get('orbiculi'):  # late Roman tunics: woven roundels at the shoulders and knees
                for x, y in ((-0.08, 0.27), (0.08, 0.27), (-0.11, 0.52), (0.11, 0.52)): sc.sphere((x, y, 0.15 if y < 0.4 else 0.135), 0.034, p['orbiculi'], op=2, k=0.004)
            if dress == 'tunic':
                sc.ccone((0, 0.405, 0), (0, 0.45, 0), 0.25, 0.25, '#6b4a2c', rr=0.0, squash=(1, 1, 0.8), op=2, k=0.003)
                if p.get('clavi'):
                    for sx in (-1, 1): sc.box((sx * 0.052, 0.47, 0), (0.014, 0.17, 0.3), p['clavi'], rr=0.0, op=2, k=0.003)
            if dress == 'dress':
                sc.ccone((0, 0.5, 0), (0, 0.53, 0), 0.25, 0.25, p.get('belt', '#b08040'), rr=0.0, squash=(1, 1, 0.8), op=2, k=0.004)
                for i in range(5): sc.cone((-0.13 + i * 0.065, hem + 0.02, 0.14), (-0.13 + i * 0.065 + 0.005, 0.46, 0.115), 0.017, 0.012, shade(base, 0.97), k=0.02)
            if dress == 'toga' and p.get('stripes'):
                for sx in (-1, 1): sc.box((sx * 0.052, 0.5, 0), (0.016, 0.12, 0.3), '#6a2f6a', rr=0.0, op=2, k=0.003)
        if dress == 'tunic':
            with sc.group(k=0.004):
                sc.ccone((0, 0.41, 0), (0, 0.445, 0), 0.19, 0.186, '#6b4a2c', rr=0.01, squash=(1, 1, 0.8))
                sc.sphere((0, 0.428, 0.15), 0.014, '#a8743a', kind=1)
        # the mantle: himation, toga or palla
        if dress in ('himation', 'toga', 'dress'):
            mc = mantle if dress != 'dress' else p.get('palla', '#c98f74')
            with sc.group(k=0.03):
                if dress != 'dress':
                    sc.ccone((0, 0.1, 0), (0, 0.5, 0), 0.208, 0.172, mc, rr=0.035, squash=(1, 1, 0.8), clip=((-0.5, 1, 0), 0.37))
                    for x in (-0.1, -0.03, 0.05, 0.12): sc.cone((x, 0.11, 0.155 - abs(x) * 0.2), (x + 0.012, 0.3 + x * 0.3, 0.14 - abs(x) * 0.2), 0.018, 0.012, shade(mc, 0.97), k=0.015)
                roll = [(0.15, 0.64, 0.02), (0.07, 0.56, 0.12), (-0.05, 0.46, 0.14), (-0.17, 0.37, 0.07), (-0.15, 0.38, -0.09), (-0.02, 0.48, -0.14), (0.12, 0.6, -0.1), (0.15, 0.64, 0.02)] if dress != 'dress' else \
                       [(0.15, 0.64, 0.0), (0.1, 0.62, 0.1), (-0.02, 0.6, 0.14), (-0.14, 0.62, 0.08), (-0.16, 0.64, -0.04), (-0.05, 0.66, -0.12), (0.1, 0.66, -0.1), (0.15, 0.64, 0.0)]
                _path(sc, roll, 0.046, mc)
                sc.ell((0.155, 0.572, 0.0), (0.078, 0.09, 0.105), mc)
                with sc.group(k=0.004): sc.sphere((0.1, 0.615, 0.1), 0.017, '#c49a4a', kind=1); sc.torus((0.1, 0.615, 0.1), 0.022, 0.005, '#a8743a', kind=1, pitch=math.pi / 2)
                sc.cone((0.175, 0.56, 0.05), (0.205, 0.2 if long else 0.3, 0.06), 0.052, 0.07, mc)
                if dress == 'toga':
                    sc.sphere((0.035, 0.47, 0.135), 0.052, mc)
                    _path(sc, [(-0.16, 0.38, 0.09), (-0.1, 0.22, 0.15), (0.04, 0.24, 0.16)], 0.036, mc)
                    if p.get('praetexta'):
                        _path(sc, [(q[0], q[1] - 0.04, q[2] + (0.012 if q[2] > 0 else -0.012)) for q in roll[:5]], 0.032, '#7a2748', op=2, k=0.008)
                        sc.ccone((0, 0.095, 0), (0, 0.13, 0), 0.24, 0.24, '#7a2748', rr=0.0, squash=(1, 1, 0.8), op=2, k=0.004)
                if p.get('sash'): _path(sc, [(q[0], q[1] + 0.01, q[2] * 1.06) for q in roll[:4]], 0.03, p['sash'], op=2, k=0.008)
        # arms
        S = {1: np.array((0.165, 0.565, 0.0)), -1: np.array((-0.165, 0.565, 0.0))}
        attr = p.get('attr', '')
        def arm(sx, E, Wr, upper, fore):
            with sc.group(k=0.02):
                sc.cone(tuple(S[sx]), E, 0.054, 0.047, upper, kind=4 if upper == skin else 0)
                sc.cone(E, Wr, 0.047, 0.04, fore, kind=4 if fore == skin else 0)
                d = np.array(Wr) - np.array(E); d = d / np.linalg.norm(d)
                sc.sphere(tuple(np.array(Wr) + d * 0.028), 0.044, skin, kind=4)
                sc.sphere(tuple(np.array(Wr) + d * 0.02 + np.array((-0.025 * sx, 0.012, 0.03))), 0.017, skin, kind=4)
            return tuple(np.array(Wr) + d * 0.04)
        sleeve = {'himation': base, 'toga': base, 'tunic': base, 'dress': base}[dress]
        lcol_u, lcol_f = (mantle, mantle) if dress in ('himation', 'toga') else ((p.get('palla', '#c98f74'), skin) if dress == 'dress' else (sleeve, skin))
        if pose == 'walk':
            sw = 0.13 * math.sin(ph)
            arm(1, (0.2, 0.42, 0.02 - sw * 0.5), (0.2, 0.3, 0.05 - sw), lcol_u, lcol_f)
            hand = arm(-1, (-0.21, 0.44, 0.08), (-0.2, 0.47, 0.25), sleeve, skin) if attr == 'lamp' else arm(-1, (-0.2, 0.42, 0.02 + sw * 0.5), (-0.2, 0.3, 0.05 + sw), sleeve, skin)
        else:
            arm(1, (0.2, 0.42, 0.04), (0.17, 0.33, 0.13), lcol_u, lcol_f)
            if attr == 'staff': hand = arm(-1, (-0.22, 0.43, 0.05), (-0.22, 0.48, 0.14), sleeve, skin)
            elif attr == 'lamp': hand = arm(-1, (-0.21, 0.44, 0.08), (-0.2, 0.47, 0.25), sleeve, skin)
            elif pose == 'talk': hand = arm(-1, (-0.21, 0.44, 0.07), (-0.19, 0.57, 0.18), sleeve, skin)
            else: hand = arm(-1, (-0.205, 0.42, 0.05), (-0.17, 0.38, 0.16), sleeve, skin)
        if attr == 'staff':
            with raw.group(): hx, _, hz = sc.P(hand); raw.cone((hx, 0.0, hz), (hx, 1.06, hz), 0.014, 0.012, WOOD)
        elif attr and not (pose == 'talk' and attr in ('jar',)):
            held(raw, attr, sc.P(hand if pose != 'talk' else (0.21, 0.3, 0.14)))
        _neck(raw, skin); head(_headspace(raw), p)

def dog(sc, sleeping=False, phase=0.0, wag=0.0):
    fur, dark, light = '#9a6a42', '#6a4428', '#c49a6c'
    if sleeping:
        with sc.group(k=0.05):
            sc.ell((0, 0.1, 0), (0.22, 0.1, 0.16), fur); sc.sphere((0.16, 0.12, 0.1), 0.085, fur); sc.ell((0.24, 0.1, 0.14), (0.05, 0.04, 0.05), light)
        with sc.group(): sc.ell((0.13, 0.17, 0.05), (0.04, 0.07, 0.025), dark, roll=0.8)
        with sc.group(k=0.02): _path(sc, [(-0.2, 0.08, -0.05), (-0.18, 0.06, 0.12), (0.0, 0.04, 0.17)], 0.025, fur)
        return
    with sc.group(k=0.05):
        sc.ell((0, 0.25, 0), (0.1, 0.1, 0.19), fur); sc.ell((0, 0.22, 0.08), (0.08, 0.08, 0.1), light, op=2, k=0.04)
        sc.sphere((0, 0.37, 0.2), 0.088, fur); sc.ell((0, 0.34, 0.29), (0.046, 0.042, 0.065), light)
        for sx, sz in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            sw = 0.05 * math.sin(phase + (0 if sx * sz > 0 else math.pi))
            sc.cone((sx * 0.055, 0.22, sz * 0.11), (sx * 0.055, 0.03, sz * 0.11 + sw), 0.034, 0.028, fur); sc.sphere((sx * 0.055, 0.025, sz * 0.11 + sw + 0.01), 0.03, light)
    with sc.group(): sc.sphere((0, 0.357, 0.352), 0.02, '#1f1612', kind=2)
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.04, 0.395, 0.268), 0.014, EYE, kind=2)
    with sc.group(k=0.01):
        for sx in (-1, 1): sc.ell((sx * 0.078, 0.37, 0.17), (0.026, 0.07, 0.04), dark, roll=sx * 0.35)
    with sc.group(k=0.02): _path(sc, [(0, 0.28, -0.17), (wag * 0.05, 0.38, -0.25), (0.02 + wag * 0.11, 0.45 - abs(wag) * 0.02, -0.22)], (0.024, 0.016), fur)
    with sc.group(): sc.torus((0, 0.31, 0.15), 0.068, 0.014, '#b8322a', pitch=0.9)

def olive(sc, seed=0, h=1.0):
    rnd = np.random.default_rng(seed)
    with sc.group(k=0.04):
        pts = [(0, 0, 0), (0.06, 0.3 * h, 0.03), (-0.04, 0.6 * h, -0.01), (0.03, 0.82 * h, 0.02)]
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): sc.cone(a, b, 0.085 - i * 0.015, 0.07 - i * 0.015, '#7a6248')
        sc.cone((-0.04, 0.6 * h, -0.01), (-0.25, 0.85 * h, 0.05), 0.045, 0.03, '#7a6248'); sc.cone((0.0, 0.55 * h, 0.0), (0.22, 0.8 * h, -0.08), 0.04, 0.03, '#7a6248')
    with sc.group(k=0.1):
        for i in range(8):
            a = i * 2.4 + seed; r = 0.2 + 0.16 * rnd.random()
            c = (math.cos(a) * 0.28, (1.0 + 0.18 * math.sin(i * 1.7)) * h, math.sin(a) * 0.24)
            sc.sphere(c, r, '#7d8f58', kind=3)
        sc.sphere((0.05, 1.18 * h, 0.05), 0.24, '#93a46a', kind=3, op=2, k=0.12)

def cypress(sc, h=2.2):
    with sc.group(): sc.cone((0, 0, 0), (0, 0.25, 0), 0.05, 0.04, '#6a5040')
    with sc.group(k=0.06):
        sc.ell((0, h * 0.5, 0), (0.24, h * 0.45, 0.24), '#4f6c47', kind=3); sc.ell((0, h * 0.88, 0), (0.1, 0.2, 0.1), '#4f6c47', kind=3)
        sc.sphere((0.06, h * 0.62, 0.06), 0.18, '#5f7d52', kind=3, op=2, k=0.15)

def potted(sc, r=0.16):
    with sc.group(k=0.01): sc.ccone((0, 0, 0), (0, 0.18, 0), 0.08, 0.11, '#c5764a', rr=0.02); sc.torus((0, 0.18, 0), 0.11, 0.018, '#b3653d')
    with sc.group(k=0.05): sc.sphere((0, 0.18 + r * 0.9, 0), r, '#7f9a57', kind=3); sc.sphere((0.05, 0.18 + r * 1.2, 0.04), r * 0.7, '#8fae63', kind=3)

def tiled_roof(sc, w, d, y0, pitch_deg=26, col='#c8714a', eave=0.12):
    th = math.radians(pitch_deg); half = d / 2 + eave; ry = y0 + half * math.tan(th) * 0.92; L = half / math.cos(th)
    tile, cover = col, shade(col, 0.88)
    with sc.group(k=0.012):
        for sgn in (1, -1):
            sc.box((0, y0 + (ry - y0) / 2 + 0.02, sgn * half / 2), (w / 2 + eave, 0.035, L / 2), tile, rr=0.02, pitch=sgn * th)
            n = int((w + eave * 2) / 0.12)
            for i in range(n + 1):
                x = -w / 2 - eave + i * (w + 2 * eave) / n
                a = (x, y0 + 0.045, sgn * (half - 0.02)); b = (x, ry + 0.035, sgn * 0.02)
                sc.cone(a, b, 0.024, 0.024, cover)
                sc.sphere((x, y0 + 0.04, sgn * (half - 0.005)), 0.03, shade(col, 0.8))
        sc.cone((-w / 2 - eave, ry + 0.045, 0), (w / 2 + eave, ry + 0.045, 0), 0.05, 0.05, shade(col, 0.82))

def house(sc, w=2.0, d=1.5, h=1.25, wall='#ead9b9', door_x=0.3):
    with sc.group(k=0.01):
        sc.box((0, h / 2, 0), (w / 2, h / 2, d / 2), wall, rr=0.04)
        sc.box((0, 0.08, 0), (w / 2 + 0.05, 0.085, d / 2 + 0.05), '#cdb994', rr=0.0, op=2, k=0.005)
        sc.box((door_x, 0.42, d / 2), (0.19, 0.42, 0.05), '#000000', rr=0.02, op=1, k=0.01)
        for x in (-0.55,): sc.box((x, 0.85, d / 2), (0.12, 0.14, 0.05), '#000000', rr=0.02, op=1, k=0.01)
        sc.box((w / 2, 0.85, 0.2), (0.05, 0.14, 0.12), '#000000', rr=0.02, op=1, k=0.01)
    with sc.group(): sc.box((door_x, 0.41, d / 2 - 0.025), (0.17, 0.4, 0.02), '#6a4a30', rr=0.01)
    with sc.group():
        sc.box((-0.55, 0.85, d / 2 - 0.03), (0.1, 0.12, 0.02), '#3a2a20', rr=0.01); sc.box((w / 2 - 0.03, 0.85, 0.2), (0.02, 0.12, 0.1), '#3a2a20', rr=0.01)
    tiled_roof(sc, w, d, h)

def wall_run(sc, a, b, h=0.72, t=0.2, col='#e6d5b4'):
    a, b = np.array(a, float), np.array(b, float); m = (a + b) / 2; L = np.linalg.norm(b - a); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
    with sc.group(k=0.01):
        sc.box((m[0], h / 2, m[1]), (t / 2, h / 2, L / 2), col, rr=0.03, yaw=yaw)
        sc.box((m[0], 0.09, m[1]), (t / 2 + 0.02, 0.1, L / 2 + 0.02), '#cfbf9c', rr=0.0, op=2, k=0.005, yaw=yaw)
    with sc.group(): sc.box((m[0], h + 0.03, m[1]), (t / 2 + 0.035, 0.035, L / 2 + 0.03), '#f5ecd8', rr=0.02, yaw=yaw)

def pergola(sc, w=1.4, d=0.8, h=1.05):
    with sc.group(k=0.005):
        for x in (-w / 2, w / 2):
            for z in (-d / 2, d / 2): sc.cyl((x, h / 2, z), 0.04, h / 2, WOOD, rr=0.01)
        for z in (-d / 2, d / 2): sc.box((0, h, z), (w / 2 + 0.12, 0.035, 0.04), WOOD, rr=0.01)
        for i in range(5): sc.box((-w / 2 + i * w / 4, h + 0.06, 0), (0.03, 0.03, d / 2 + 0.12), shade(WOOD, 1.08), rr=0.01)
    with sc.group(k=0.06):
        for i, x in enumerate(np.linspace(-w / 2, w / 2, 5)): sc.sphere((x, h + 0.12, (i % 2 - 0.5) * 0.25), 0.17, '#6f8c48', kind=3)
        for z in (-d / 2, d / 2): sc.cone((-w / 2, 0.2, z), (-w / 2, h, z), 0.05, 0.08, '#6f8f4a', kind=3)
    with sc.group():
        for x, z in ((-0.3, 0.1), (0.1, -0.12), (0.4, 0.15)):
            for j in range(3): sc.sphere((x + j * 0.03, h - 0.06 - j * 0.035, z), 0.026, '#5a3a5a', kind=2)

def bed(sc, w=1.0, d=0.55, plant='cabbage'):
    with sc.group(k=0.005): sc.box((0, 0.07, 0), (w / 2, 0.07, d / 2), '#8a6a48', rr=0.02)
    with sc.group(): sc.box((0, 0.13, 0), (w / 2 - 0.05, 0.02, d / 2 - 0.05), '#6e5038', rr=0.02)
    with sc.group(k=0.02):
        for i in range(5):
            for j in range(2):
                x, z = -w / 2 + 0.12 + i * (w - 0.24) / 4, -d / 2 + 0.17 + j * (d - 0.34)
                if plant == 'cabbage': sc.sphere((x, 0.2, z), 0.075, '#86ab5c', kind=3); sc.sphere((x, 0.23, z), 0.045, '#a9c77a', kind=3)
                else:
                    for k in range(3): sc.cone((x, 0.15, z), (x + (k - 1) * 0.03, 0.36, z + 0.01 * k), 0.016, 0.006, '#6f9a4f', kind=3)

def table_with_meal(sc):
    with sc.group(k=0.01):
        sc.box((0, 0.36, 0), (0.5, 0.04, 0.3), '#dccfb6', rr=0.02); sc.box((0, 0.17, 0), (0.08, 0.17, 0.08), '#cbbd9f', rr=0.02)
    for z in (-0.5, 0.5):
        with sc.group(k=0.01): sc.box((0, 0.2, z), (0.48, 0.03, 0.12), '#dccfb6', rr=0.02); [sc.box((x, 0.09, z), (0.04, 0.09, 0.08), '#cbbd9f', rr=0.02) for x in (-0.36, 0.36)]
    with sc.group(k=0.01):
        sc.ell((-0.2, 0.42, 0.02), (0.1, 0.045, 0.08), '#c98d4a'); sc.ell((0.0, 0.41, -0.1), (0.07, 0.035, 0.06), '#d39b55')
    with sc.group(k=0.006):
        sc.cyl((0.22, 0.42, 0.0), 0.11, 0.02, '#b06a42', rr=0.01)
        for i in range(6): sc.sphere((0.22 + 0.05 * math.cos(i), 0.45, 0.05 * math.sin(i)), 0.028, '#5a3a4a' if i % 2 else '#7a5a3a', kind=2)
    with sc.group(k=0.005):
        for x, z in ((0.05, 0.15), (-0.32, -0.15)): sc.cyl((x, 0.43, z), 0.035, 0.035, '#b06a42', rr=0.01)

def amphora(sc, col='#c5764a'):
    with sc.group(k=0.03):
        sc.ell((0, 0.28, 0), (0.12, 0.2, 0.12), col); sc.cone((0, 0.45, 0), (0, 0.56, 0), 0.05, 0.04, col); sc.cone((0, 0.12, 0), (0, 0.03, 0), 0.06, 0.02, col)
        for sx in (-1, 1): sc.torus((sx * 0.06, 0.47, 0), 0.05, 0.012, col, roll=math.pi / 2)

def pool(sc, r=0.42):
    with sc.group(k=0.01): sc.cyl((0, 0.08, 0), r, 0.08, STONE, rr=0.03); sc.cyl((0, 0.16, 0), r - 0.07, 0.03, '#000', rr=0.01, op=1, k=0.01)
    with sc.group(): sc.cyl((0, 0.115, 0), r - 0.07, 0.006, '#6aa4b0', kind=5, rr=0.003)

def legionary(sc, p):
    """A legionary of the 1st and 2nd centuries: strip armour, curved rectangular shield, pilum; crest across the helmet for a centurion."""
    skin, ph = p.get('skin', '#d6a078'), p.get('phase', 0.0)
    iron, brass, red = '#8e959b', '#c49a4a', p.get('tunic', '#a8352c'); shield = p.get('shield', '#a8352c')
    raw = sc; sc = _body(raw)
    bob = 0.012 * abs(math.cos(ph))
    with sc.at((0, bob, 0)):
        for sx in (-1, 1):
            fz = 0.06 + 0.14 * math.sin(ph) * sx; fy = 0.035 * max(0.0, math.cos(ph) * sx) - bob
            with sc.group(k=0.02): sc.cone((sx * 0.066, 0.34, 0), (sx * 0.068, 0.06 + fy, fz - 0.04), 0.05, 0.04, skin, kind=4)
            with sc.group(k=0.01):
                sc.box((sx * 0.068, 0.03 + fy, fz), (0.048, 0.03, 0.074), SANDAL, rr=0.026)
                for yy in (0.06, 0.1, 0.14): sc.cone((sx * 0.068 - 0.045, yy + fy, fz - 0.05), (sx * 0.068 + 0.045, yy + fy, fz - 0.05), 0.008, 0.008, shade(SANDAL, 0.8))
        with sc.group(k=0.04):
            sc.ccone((0, 0.28, 0), (0, 0.42, 0), 0.19, 0.16, red, rr=0.04, squash=(1, 1, 0.8))
        with sc.group(k=0.02):
            sc.ccone((0, 0.36, 0), (0, 0.6, 0), 0.165, 0.15, iron, rr=0.04, squash=(1, 1, 0.8), kind=1)
            for i in range(5): sc.ccone((0, 0.385 + i * 0.045, 0), (0, 0.392 + i * 0.045, 0), 0.24, 0.24, '#5d6266', rr=0.0, squash=(1, 1, 0.8), op=2, k=0.004)
            for sx in (-1, 1):
                for i in range(3): sc.ell((sx * (0.13 + i * 0.012), 0.6 - i * 0.03, 0.0), (0.08, 0.03, 0.11), iron, kind=1)
        with sc.group(k=0.01):
            sc.ccone((0, 0.34, 0), (0, 0.37, 0), 0.172, 0.172, '#6b4a2c', rr=0.01, squash=(1, 1, 0.82))
            for x in (-0.05, -0.02, 0.01, 0.04): sc.box((x, 0.29, 0.145), (0.009, 0.05, 0.006), '#6b4a2c', rr=0.004)
        S = {1: (0.165, 0.565, 0.0), -1: (-0.165, 0.565, 0.0)}
        def arm(sx, E, Wr):
            with sc.group(k=0.02):
                sc.cone(S[sx], E, 0.05, 0.045, red); sc.cone(E, Wr, 0.045, 0.04, skin, kind=4)
                d = np.array(Wr) - np.array(E); d = d / np.linalg.norm(d); sc.sphere(tuple(np.array(Wr) + d * 0.028), 0.044, skin, kind=4)
            return tuple(np.array(Wr) + d * 0.04)
        arm(1, (0.22, 0.43, 0.06), (0.2, 0.36, 0.16))
        sw = 0.06 * math.sin(ph); hand = arm(-1, (-0.21, 0.43, 0.03 + sw * 0.5), (-0.21, 0.36, 0.1 + sw))
        with sc.group(k=0.01):
            sc.box((0.26, 0.4, 0.16), (0.03, 0.27, 0.17), shield, rr=0.03, yaw=0.25)
            sc.box((0.26, 0.4, 0.16), (0.04, 0.28, 0.18), brass, rr=0.0, op=2, k=0.004, yaw=0.25)
            sc.box((0.26, 0.4, 0.16), (0.05, 0.25, 0.15), shield, rr=0.0, op=2, k=0.004, yaw=0.25)
        with sc.group(): sc.sphere((0.29, 0.4, 0.17), 0.04, brass, kind=1)
        with sc.group(k=0.004):
            hx, _, hz = sc.P((hand[0], 0, hand[2] + 0.02)); raw.cone((hx, 0.05, hz), (hx, 0.92, hz), 0.010, 0.009, WOOD); raw.cone((hx, 0.92, hz), (hx, 1.2, hz), 0.006, 0.0035, '#9aa0a6', kind=1)
        p2 = dict(p); p2.update(style='short', beard=0, skin=skin); _neck(raw, skin); sc = _headspace(raw); head(sc, p2)
        with sc.group(k=0.012):
            hy = 0.79
            sc.ell((0, hy + 0.03, -0.01), (0.162, 0.15, 0.162), iron, kind=1, clip=((0, -1, 0.3), -(hy + 0.01)))
            sc.ell((0, hy - 0.02, -0.12), (0.15, 0.05, 0.09), iron, kind=1, pitch=-0.3)
            for sx in (-1, 1): sc.box((sx * 0.135, hy - 0.04, 0.05), (0.015, 0.06, 0.05), iron, rr=0.01, kind=1)
            sc.torus((0, hy + 0.04, -0.01), 0.158, 0.012, brass, kind=1, pitch=0.3)
        if p.get('crest'):
            with sc.group(k=0.02):
                for i in range(7): sc.sphere((-0.12 + i * 0.04, hy + 0.19 + 0.025 * math.cos((i - 3) / 3), -0.01), 0.04, '#b8322a')

def goose(sc):
    with sc.group(k=0.04):
        sc.ell((0, 0.14, 0), (0.09, 0.08, 0.15), '#f4f1e8'); sc.cone((0, 0.18, 0.1), (0, 0.33, 0.13), 0.04, 0.03, '#f4f1e8'); sc.sphere((0, 0.35, 0.14), 0.042, '#f4f1e8')
    with sc.group(k=0.005): sc.cone((0, 0.345, 0.17), (0, 0.335, 0.23), 0.016, 0.008, '#e08a2e')
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.026, 0.36, 0.165), 0.008, EYE, kind=2)
    with sc.group(k=0.01):
        for sx in (-1, 1): sc.cone((sx * 0.035, 0.08, 0.0), (sx * 0.035, 0.0, 0.02), 0.012, 0.01, '#e08a2e')
    with sc.group(k=0.02): sc.ell((0, 0.17, -0.08), (0.08, 0.05, 0.1), '#e3dfd3', pitch=0.3)

def owl(sc):
    with sc.group(k=0.01): sc.cyl((0, 0.06, 0), 0.07, 0.06, '#8a6a48', rr=0.02)
    with sc.group(k=0.04):
        sc.ell((0, 0.23, 0), (0.085, 0.12, 0.08), '#8a6a48'); sc.sphere((0, 0.36, 0.0), 0.075, '#8a6a48')
        for sx in (-1, 1): sc.cone((sx * 0.045, 0.41, -0.01), (sx * 0.06, 0.47, -0.02), 0.022, 0.006, '#7a5a3a')
        sc.ell((0, 0.35, 0.05), (0.065, 0.05, 0.03), '#d9c7a4', op=2, k=0.02)
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.028, 0.36, 0.065), 0.019, '#f0b840', kind=2)
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.028, 0.36, 0.08), 0.009, EYE, kind=2)
    with sc.group(): sc.cone((0, 0.335, 0.07), (0, 0.315, 0.085), 0.01, 0.004, '#e0a23a')

def cat(sc):
    c = '#d08a45'
    with sc.group(k=0.03):
        sc.ell((0, 0.1, 0), (0.075, 0.095, 0.095), c)
    with sc.group(k=0.015):
        sc.sphere((0, 0.25, 0.06), 0.072, c); sc.ell((0, 0.235, 0.12), (0.03, 0.022, 0.02), '#f0d8b8')
        for i in range(3): sc.ell((0, 0.06 + i * 0.05, 0.0), (0.085, 0.008, 0.105), '#a8632e', op=2, k=0.006)
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.028, 0.26, 0.122), 0.011, '#4a7a3a', kind=2)
    with sc.group(k=0.01):
        for sx in (-1, 1): sc.cone((sx * 0.04, 0.3, 0.05), (sx * 0.05, 0.36, 0.04), 0.025, 0.004, c)
    with sc.group(k=0.02): _path(sc, [(0.0, 0.03, -0.08), (0.1, 0.03, -0.06), (0.14, 0.1, 0.0), (0.12, 0.16, 0.04)], (0.02, 0.016), c)

def horse(sc):
    c, d = '#7a4e30', '#3a2a1e'
    with sc.group(k=0.06):
        sc.ell((0, 0.5, 0), (0.12, 0.13, 0.3), c); sc.cone((0, 0.55, 0.22), (0, 0.78, 0.33), 0.08, 0.06, c); sc.ell((0, 0.8, 0.4), (0.055, 0.06, 0.11), c, pitch=0.5)
        for sx, sz in ((-1, 1), (1, 1), (-1, -1), (1, -1)): sc.cone((sx * 0.07, 0.45, sz * 0.2), (sx * 0.07, 0.04, sz * 0.21), 0.045, 0.03, c)
    with sc.group(k=0.01):
        for sx, sz in ((-1, 1), (1, 1), (-1, -1), (1, -1)): sc.cyl((sx * 0.07, 0.03, sz * 0.21), 0.035, 0.03, d)
    with sc.group(k=0.02):
        _path(sc, [(0, 0.66, 0.24), (0, 0.84, 0.33)], 0.03, d); _path(sc, [(0, 0.55, -0.28), (0, 0.45, -0.36), (0, 0.25, -0.36)], (0.035, 0.02), d)
        for sx in (-1, 1): sc.cone((sx * 0.025, 0.86, 0.34), (sx * 0.03, 0.93, 0.33), 0.018, 0.006, c)
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.045, 0.83, 0.42), 0.011, EYE, kind=2)
    with sc.group(k=0.01): sc.box((0, 0.615, 0.0), (0.135, 0.035, 0.15), '#a8352c', rr=0.03)

def dolphin(sc):
    c = '#6f8394'
    with sc.group(k=0.04):
        sc.ell((0, 0.0, 0), (0.07, 0.07, 0.26), c); sc.cone((0, 0.0, 0.22), (0, -0.01, 0.34), 0.04, 0.018, c)
        sc.cone((0, 0.05, 0.0), (0, 0.15, -0.06), 0.035, 0.005, c)
        for sx in (-1, 1): sc.ell((sx * 0.08, -0.03, 0.06), (0.06, 0.012, 0.03), c, roll=sx * 0.5)
        sc.cone((0, 0.0, -0.2), (0, 0.01, -0.3), 0.04, 0.02, c); sc.ell((0, 0.01, -0.33), (0.1, 0.012, 0.04), c)
        sc.ell((0, -0.04, 0.05), (0.055, 0.04, 0.2), '#c9d3da', op=2, k=0.03)
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.045, 0.02, 0.2), 0.01, EYE, kind=2)


def bird(sc, flap=0.6, col='#8d98a2', wing=None, belly='#d7dadc', beak='#d9a441'):
    """A small bird in flight facing +z; flap is the wing angle (positive = up)."""
    wing = wing or shade(col, 0.88)
    with sc.group(k=0.03):
        sc.ell((0, 0, 0), (0.055, 0.05, 0.11), col); sc.ell((0, -0.015, 0.01), (0.045, 0.035, 0.09), belly, op=2, k=0.02)
        sc.sphere((0, 0.025, 0.1), 0.042, col); sc.ell((0, -0.005, -0.12), (0.05, 0.01, 0.06), wing)
    with sc.group(): sc.cone((0, 0.02, 0.135), (0, 0.012, 0.175), 0.013, 0.003, beak)
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.026, 0.038, 0.125), 0.008, '#1c1714', kind=2)
    with sc.group(k=0.02):
        for sx in (-1, 1):
            with sc.at((sx * 0.03, 0.01, 0.01), roll=-sx * flap):
                sc.ell((sx * 0.1, 0, 0), (0.11, 0.012, 0.055), wing)
                sc.ell((sx * 0.19, 0, -0.02), (0.05, 0.01, 0.035), shade(wing, 0.85))

def pigeon(sc, peck=False, col='#8d98a2'):
    with sc.group(k=0.03):
        sc.ell((0, 0.11, 0), (0.06, 0.055, 0.09), col, pitch=-0.3 if peck else 0.15)
        hz, hy = (0.1, 0.07) if peck else (0.075, 0.17)
        sc.sphere((0, hy, hz), 0.036, shade(col, 0.95)); sc.ell((0, 0.13, 0.05), (0.045, 0.035, 0.03), '#7f9c8f', op=2, k=0.02)
        sc.ell((0, 0.11, -0.1), (0.04, 0.01, 0.05), shade(col, 0.8), pitch=0.3)
    with sc.group(): sc.cone((0, hy, hz + 0.03), (0, hy - 0.006, hz + 0.058), 0.01, 0.003, '#d9a441')
    with sc.group():
        for sx in (-1, 1): sc.sphere((sx * 0.022, hy + 0.012, hz + 0.022), 0.007, '#1c1714', kind=2)
    with sc.group(k=0.005):
        for sx in (-1, 1): sc.cone((sx * 0.025, 0.07, 0.0), (sx * 0.027, 0.0, 0.01), 0.008, 0.007, '#c9785a')
