# arch.py: Roman buildings as clay models. Every model faces +z (its front), stands on y=0, 1 unit = one person's height.
import math
import numpy as np
from scene import shade, mixhex

MARBLE, MARBLE2, TRAV, TUFA, BRICK = '#efe7d8', '#e6dccb', '#e2d4b8', '#cbb38a', '#b8653f'
ROOF, BRONZE, GOLD, PAVE, DARK, WOOD = '#c8714a', '#a8743a', '#d9a441', '#d6cab0', '#3a2a20', '#8a6448'
LEAD = '#a9aba4'
PLASTER = ['#ead9b9', '#efe0c2', '#e4c9a1', '#f2e6cf', '#dcc39a', '#e9d2b8', '#e8cfae', '#d9b994']
HOLE = '#2a221c'


def roof(sc, w, d, y0, rise, col=ROOF, eave=0.1, ribs=0.15, gable_col=None, ridge=True):
    """Tiled roof, ridge along x, slopes down toward +z and -z. With gable_col, the triangular ends are filled."""
    half = d / 2
    if gable_col: gable(sc, w, d, y0, rise, gable_col)
    th = math.atan2(rise, half); L = (half + eave) / math.cos(th)
    with sc.group(k=0.01):
        for sg in (1, -1):
            zc = sg * (half + eave) / 2; yc = y0 + rise - (half + eave) / 2 * math.tan(th) + 0.03
            sc.box((0, yc, zc), (w / 2 + eave, 0.03, L / 2), col, rr=0.015, pitch=sg * th)
            if ribs:
                n = max(2, int((w + 2 * eave) / ribs))
                for i in range(n + 1):
                    x = -w / 2 - eave + i * (w + 2 * eave) / n
                    a = (x, y0 - eave * math.tan(th) + 0.05, sg * (half + eave - 0.02)); b = (x, y0 + rise + 0.04, sg * 0.02)
                    sc.cone(a, b, 0.022, 0.022, shade(col, 0.9))
        if ridge: sc.cone((-w / 2 - eave, y0 + rise + 0.05, 0), (w / 2 + eave, y0 + rise + 0.05, 0), 0.045, 0.045, shade(col, 0.82))


def gable(sc, w, d, y0, rise, col, k=0.0):
    """Solid triangular prism along x: base z in [-d/2, d/2] at y0, ridge at y0 + rise."""
    half = d / 2; L = math.hypot(half, rise); th = math.atan2(rise, half); T = min(rise, half) * 0.45
    with sc.group(k=k):
        for sg in (1, -1):
            n = np.array([0, half / L, sg * rise / L]); mid = np.array([0, y0 + rise / 2, sg * half / 2]); c = mid - n * T
            sc.box(tuple(c), (w / 2, T, L / 2), col, rr=0.0, pitch=sg * th, clip=((0, 0, -sg), 0.0))


def column(sc, x, z, y0, h, r, col=MARBLE, cap='doric'):
    with sc.group(k=0.012):
        if cap != 'doric': sc.cyl((x, y0 + 0.03, z), r * 1.3, 0.03, col, rr=0.012)
        sc.ccone((x, y0, z), (x, y0 + h * 0.93, z), r, r * 0.85, col, rr=r * 0.3)
        if cap == 'cor': sc.ccone((x, y0 + h * 0.88, z), (x, y0 + h * 0.965, z), r * 0.88, r * 1.3, col, rr=0.01)
        elif cap == 'ion':
            for sx in (-1, 1): sc.cyl((x + sx * r * 0.95, y0 + h * 0.93, z), r * 0.32, r * 0.75, col, rr=0.01, roll=math.pi / 2, yaw=math.pi / 2)
        else: sc.cyl((x, y0 + h * 0.945, z), r * 1.15, h * 0.025, col, rr=0.01)
        sc.box((x, y0 + h * 0.98, z), (r * 1.3, h * 0.02 + 0.005, r * 1.3), col, rr=0.005)


def steps(sc, w, y_top, z_front, n=5, run=0.12, col=TRAV):
    """A flight of steps rising toward -z, its foot at z_front, reaching y_top."""
    with sc.group(k=0.0):
        for i in range(n):
            yt = y_top * (i + 1) / n
            sc.box((0, yt / 2, z_front - (n + i) * run / 2), (w / 2, yt / 2, (n - i) * run / 2 + 0.001), col, rr=0.01)


def podium_temple(sc, w=1.6, d=2.6, pod=0.5, ncol=6, colh=1.2, col=MARBLE, wall=MARBLE2, roofc=ROOF, cap='cor', porch=0.4, base=TRAV, side=2, peri=False):
    r = min(0.085, w / ncol * 0.26)
    with sc.group(k=0.01):
        sc.box((0, pod / 2, -0.05), (w / 2, pod / 2, d / 2 - 0.05), base, rr=0.03)
        sc.box((0, pod - 0.03, -0.05), (w / 2 + 0.04, 0.035, d / 2 - 0.01), shade(base, 1.05), rr=0.02)
        sc.box((0, 0.05, -0.05), (w / 2 + 0.05, 0.05, d / 2), shade(base, 0.95), rr=0.02)
    steps(sc, w * 0.78, pod, d / 2 - 0.12 + pod * 0.9, n=max(3, int(pod / 0.09)), run=pod * 0.9 / max(3, int(pod / 0.09)), col=base)
    cz0 = -d / 2 + 0.1; cz1 = d / 2 - porch * d
    with sc.group(k=0.005):
        sc.box((0, pod + colh / 2, (cz0 + cz1) / 2), (w / 2 - (0.02 if peri else r * 1.2), colh / 2, (cz1 - cz0) / 2), wall, rr=0.02)
        sc.box((0, pod + colh * 0.42, cz1 + 0.005), (w * 0.12, colh * 0.4, 0.02), HOLE, rr=0.01, op=1, k=0.01)
    xs = np.linspace(-w / 2 + r * 1.3, w / 2 - r * 1.3, ncol)
    zf = d / 2 - r * 1.4
    for x in xs: column(sc, x, zf, pod, colh, r, col, cap)
    for j in range(1, side + 1):
        for x in (xs[0], xs[-1]): column(sc, x, zf - j * (xs[1] - xs[0]), pod, colh, r, col, cap)
    if peri:
        nz = int((d - 0.1) / (xs[1] - xs[0]))
        for j in range(side + 1, nz + 1):
            for x in (xs[0], xs[-1]): column(sc, x, zf - j * (xs[1] - xs[0]), pod, colh, r, col, cap)
        for x in xs: column(sc, x, -d / 2 + 0.05 + r * 1.4, pod, colh, r, col, cap)
    ent = colh * 0.16; ye = pod + colh
    with sc.group(k=0.005):
        sc.box((0, ye + ent / 2, -0.05), (w / 2 + 0.01, ent / 2, d / 2 - 0.01), col, rr=0.01)
        sc.box((0, ye + ent * 0.55, -0.05), (w / 2 + 0.02, ent * 0.18, d / 2), shade(col, 0.93), rr=0.0, op=2, k=0.003)
        sc.box((0, ye + ent - 0.015, -0.05), (w / 2 + 0.05, 0.025, d / 2 + 0.03), col, rr=0.01)
    rise = w * 0.2
    with sc.at((0, 0, -0.05), yaw=math.pi / 2):
        roof(sc, d + 0.02, w + 0.04, ye + ent + 0.01, rise, roofc, eave=0.06, ribs=0.13, gable_col=col)
    # a sculpted shadow in the pediment
    with sc.group(): sc.box((0, ye + ent + rise * 0.32, d / 2 - 0.02), (w * 0.26, rise * 0.17, 0.01), shade(col, 0.86), rr=0.02)


def round_temple(sc, r=0.7, colh=1.0, ncol=14, col=MARBLE, roofc=ROOF, pod=0.25, cella=MARBLE2):
    with sc.group(k=0.01):
        sc.cyl((0, pod / 2, 0), r + 0.18, pod / 2, TRAV, rr=0.03); sc.cyl((0, 0.04, 0), r + 0.26, 0.04, shade(TRAV, 0.95), rr=0.02)
    with sc.group(k=0.005):
        sc.cyl((0, pod + colh / 2, 0), r * 0.7, colh / 2, cella, rr=0.02)
        sc.box((0, pod + colh * 0.4, r * 0.7), (0.13, colh * 0.38, 0.06), HOLE, rr=0.01, op=1, k=0.01)
    cr = min(0.07, 2 * math.pi * r / ncol * 0.22)
    for i in range(ncol):
        a = 2 * math.pi * i / ncol; column(sc, math.sin(a) * r, math.cos(a) * r, pod, colh, cr, col, 'cor')
    with sc.group(k=0.005):
        sc.cyl((0, pod + colh + 0.07, 0), r + 0.1, 0.07, col, rr=0.02)
    with sc.group(k=0.01):
        sc.ccone((0, pod + colh + 0.13, 0), (0, pod + colh + 0.13 + r * 0.62, 0), r + 0.16, 0.06, roofc, rr=0.03)
        for i in range(28):
            a = 2 * math.pi * i / 28; sc.cone((math.sin(a) * (r + 0.13), pod + colh + 0.16, math.cos(a) * (r + 0.13)), (math.sin(a) * 0.1, pod + colh + 0.12 + r * 0.6, math.cos(a) * 0.1), 0.02, 0.012, shade(roofc, 0.9))


def arcade_face(sc, w, h, y0, z, bays, aw, ah, depth=0.22, k=0.02):
    """Subtract arched openings from a front face at z (call inside the wall's group)."""
    step = w / bays
    for i in range(bays):
        x = -w / 2 + step * (i + 0.5)
        sc.box((x, y0 + ah / 2 - aw / 4, z), (aw / 2, ah / 2 - aw / 4, depth), HOLE, rr=0.0, op=1, k=k)
        sc.cyl((x, y0 + ah - aw / 2, z), aw / 2, depth, HOLE, rr=0.0, op=1, k=k, pitch=math.pi / 2)


def basilica(sc, w=4.0, d=1.6, h=1.0, bays=8, col=MARBLE2, roofc=ROOF):
    with sc.group(k=0.0):
        sc.box((0, h, 0), (w / 2, h, d / 2), col, rr=0.03)
        arcade_face(sc, w, h, 0.0, d / 2, bays, w / bays * 0.62, h * 0.82)
        arcade_face(sc, w, h, h, d / 2, bays, w / bays * 0.62, h * 0.8)
        sc.box((0, h, 0), (w / 2 + 0.03, 0.04, d / 2 + 0.03), shade(col, 1.04), rr=0.01)
        for x in np.linspace(-w / 2, w / 2, bays + 1): sc.box((x, h, d / 2 + 0.02), (0.05, h, 0.03), shade(col, 1.03), rr=0.01)
    with sc.group(k=0.0):
        sc.box((0, 2 * h + 0.3, -0.05), (w / 2 - 0.15, 0.3, d * 0.3), col, rr=0.02)
        for i in range(bays):
            x = -w / 2 + 0.15 + (w - 0.3) / bays * (i + 0.5); sc.box((x, 2 * h + 0.32, d * 0.3 - 0.05), (0.08, 0.13, 0.06), HOLE, rr=0.02, op=1, k=0.01)
    with sc.at((0, 0, -0.05)): roof(sc, w - 0.3, d * 0.6, 2 * h + 0.6, 0.22, roofc, eave=0.08, gable_col=col)
    for sg in (1, -1):
        with sc.group(k=0.01):
            zc = sg * (d * 0.3 + (d / 2 - d * 0.3) / 2); sc.box((0, 2 * h + 0.06, zc), (w / 2 + 0.05, 0.03, (d / 2 - d * 0.3) / 2 + 0.08), roofc, rr=0.015, pitch=sg * 0.32)


def curia(sc, col='#e7d6b6'):
    with sc.group(k=0.0):
        sc.box((0, 0.95, 0), (0.75, 0.95, 0.6), col, rr=0.03)
        sc.box((0, 0.55, 0), (0.77, 0.55, 0.62), BRICK, rr=0.0, op=2, k=0.004)
        for x in (-0.38, 0, 0.38): sc.box((x, 1.5, 0.6), (0.1, 0.2, 0.08), HOLE, rr=0.03, op=1, k=0.01)
        sc.box((0, 0.42, 0.6), (0.18, 0.4, 0.06), HOLE, rr=0.01, op=1, k=0.01)
    with sc.group(): sc.box((0, 0.42, 0.57), (0.16, 0.39, 0.02), BRONZE, rr=0.01, kind=1)
    steps(sc, 0.9, 0.2, 0.9, n=3, run=0.1)
    with sc.at((0, 0, 0), yaw=math.pi / 2): roof(sc, 1.2, 1.5, 1.9, 0.42, ROOF, eave=0.05, gable_col=col)


def rostra(sc):
    with sc.group(k=0.01):
        sc.box((0, 0.3, 0), (1.0, 0.3, 0.45), TRAV, rr=0.03); sc.box((0, 0.62, 0), (1.04, 0.03, 0.48), MARBLE, rr=0.01)
    with sc.group(k=0.005):
        for i, x in enumerate(np.linspace(-0.8, 0.8, 6)):
            sc.ccone((x, 0.3, 0.45), (x, 0.3, 0.75), 0.09, 0.02, BRONZE, rr=0.01, kind=1)
    for x in (-0.85, 0.85):
        with sc.group(k=0.02): sc.box((x, 0.75, -0.25), (0.08, 0.12, 0.08), MARBLE, rr=0.02); sc.ell((x, 1.02, -0.25), (0.07, 0.17, 0.06), BRONZE, kind=1); sc.sphere((x, 1.22, -0.25), 0.05, BRONZE, kind=1)


def arch(sc, w=1.4, d=0.55, h=1.5, three=False, col=MARBLE):
    with sc.group(k=0.0):
        sc.box((0, h / 2, 0), (w / 2, h / 2, d / 2), col, rr=0.02)
        def hole(x, aw, ah):
            sc.box((x, (ah - aw / 2) / 2, 0), (aw / 2, (ah - aw / 2) / 2 + 0.01, d), HOLE, rr=0.0, op=1, k=0.015)
            sc.cyl((x, ah - aw / 2, 0), aw / 2, d, HOLE, rr=0.0, op=1, k=0.015, pitch=math.pi / 2)
        hole(0, w * (0.36 if three else 0.46), h * 0.66)
        if three:
            for x in (-w * 0.34, w * 0.34): hole(x, w * 0.16, h * 0.4)
        sc.box((0, h * 0.86, 0), (w / 2 + 0.03, 0.03, d / 2 + 0.03), shade(col, 1.04), rr=0.01)
    for x in ([-w * 0.42, -w * 0.25, w * 0.25, w * 0.42] if three else [-w * 0.38, w * 0.38]):
        for z in (d / 2 + 0.06, -d / 2 - 0.06): column(sc, x, z, 0.12, h * 0.72, 0.05, col, 'cor')
    with sc.group(k=0.0): sc.box((0, h + 0.18, 0), (w / 2 - 0.05, 0.18, d / 2 - 0.02), col, rr=0.02); sc.box((0, h + 0.18, d / 2 - 0.02), (w * 0.3, 0.1, 0.01), shade(col, 0.9), rr=0.0, op=2, k=0.002)
    # bronze chariot group on top
    with sc.group(k=0.03):
        for i in range(4): sc.ell((-0.24 + i * 0.16, h + 0.5, 0.05), (0.05, 0.1, 0.13), BRONZE, kind=1)
        sc.box((0, h + 0.5, -0.12), (0.18, 0.08, 0.08), BRONZE, rr=0.03, kind=1); sc.ell((0, h + 0.66, -0.12), (0.05, 0.12, 0.05), BRONZE, kind=1)


def insula(sc, w=1.6, d=1.2, floors=3, seed=0, col=None, roofc=ROOF):
    rnd = np.random.default_rng(seed); col = col or PLASTER[seed % len(PLASTER)]; fh = 0.62; H = floors * fh
    with sc.group(k=0.0):
        sc.box((0, H / 2, 0), (w / 2, H / 2, d / 2), col, rr=0.03)
        sc.box((0, fh / 2, 0), (w / 2 + 0.01, fh / 2, d / 2 + 0.01), BRICK if seed % 3 else shade(col, 0.9), rr=0.0, op=2, k=0.004)
        nb = max(2, int(w / 0.5))
        for i in range(nb):
            x = -w / 2 + w / nb * (i + 0.5); sc.box((x, 0.27, d / 2), (w / nb * 0.32, 0.27, 0.07), HOLE, rr=0.01, op=1, k=0.01)
        for f in range(1, floors):
            nw = max(2, int(w / 0.34))
            for i in range(nw):
                x = -w / 2 + w / nw * (i + 0.5); y = f * fh + 0.32
                sc.box((x, y, d / 2), (0.06, 0.1, 0.06), HOLE, rr=0.02, op=1, k=0.01)
            nz = max(1, int(d / 0.4))
            for i in range(nz):
                z = -d / 2 + d / nz * (i + 0.5); sc.box((w / 2, f * fh + 0.32, z), (0.06, 0.1, 0.06), HOLE, rr=0.02, op=1, k=0.01)
    if floors >= 3 and seed % 2 == 0:
        with sc.group(k=0.0): sc.box((0, fh + 0.03, d / 2 + 0.12), (w / 2 - 0.1, 0.025, 0.12), WOOD, rr=0.01); [sc.box((x, fh + 0.12, d / 2 + 0.23), (0.012, 0.09, 0.012), WOOD) for x in np.linspace(-w / 2 + 0.12, w / 2 - 0.12, 6)]
    if seed % 4 == 1:
        with sc.group(k=0.06): [sc.sphere((x, H + 0.08, d / 2 - 0.15), 0.1, '#7f9a57', kind=3) for x in (-w / 4, w / 5)]
        with sc.group(): sc.box((0, H + 0.02, 0), (w / 2 + 0.02, 0.025, d / 2 + 0.02), shade(col, 0.95), rr=0.01)
    else:
        roof(sc, w, d, H, 0.22, roofc, eave=0.06, ribs=0.16, gable_col=col)


def domus(sc, w=2.0, d=1.6, seed=0, col=None):
    col = col or PLASTER[(seed + 3) % len(PLASTER)]; h = 0.85
    with sc.group(k=0.0):
        sc.box((0, h / 2, 0), (w / 2, h / 2, d / 2), col, rr=0.03); sc.box((0, 0.1, 0), (w / 2 + 0.01, 0.1, d / 2 + 0.01), shade(col, 0.86), rr=0.0, op=2, k=0.004)
        sc.box((0.1, 0.33, d / 2), (0.13, 0.33, 0.06), HOLE, rr=0.01, op=1, k=0.01)
        for x in (-w / 2 + 0.3, w / 2 - 0.3): sc.box((x, 0.3, d / 2), (0.15, 0.28, 0.05), HOLE, rr=0.01, op=1, k=0.01)
    with sc.group(): sc.box((0.1, 0.33, d / 2 - 0.03), (0.11, 0.32, 0.02), '#6a4a30', rr=0.01)
    # roof in two halves around an open atrium
    for sg in (-1, 1):
        with sc.at((0, 0, sg * d * 0.3)): roof(sc, w, d * 0.4, h, 0.16, ROOF, eave=0.05, ribs=0.15, gable_col=col)


def wall_seg(sc, a, b, h=0.85, t=0.32, col=TUFA, merlons=True):
    a, b = np.array(a, float), np.array(b, float); m = (a + b) / 2; L = float(np.linalg.norm(b - a)); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
    with sc.at((m[0], 0, m[1]), yaw=yaw):
        with sc.group(k=0.0):
            sc.box((0, h / 2, 0), (t / 2, h / 2, L / 2), col, rr=0.03)
            for y in np.arange(0.18, h, 0.2): sc.box((0, y, 0), (t / 2 + 0.01, 0.008, L / 2 + 0.01), shade(col, 0.88), rr=0.0, op=2, k=0.003)
        if merlons:
            with sc.group(k=0.0):
                for z in np.arange(-L / 2 + 0.1, L / 2 - 0.05, 0.24): sc.box((t / 2 - 0.04, h + 0.07, z), (0.04, 0.07, 0.07), col, rr=0.01)


def tower(sc, x, z, s=0.5, h=1.2, col=TUFA, yaw=0):
    with sc.at((x, 0, z), yaw=yaw):
        with sc.group(k=0.0):
            sc.box((0, h / 2, 0), (s / 2, h / 2, s / 2), col, rr=0.03)
            sc.box((0, h * 0.7, s / 2), (0.05, 0.09, 0.05), HOLE, rr=0.02, op=1, k=0.01)
            for y in np.arange(0.18, h, 0.2): sc.box((0, y, 0), (s / 2 + 0.01, 0.008, s / 2 + 0.01), shade(col, 0.88), rr=0.0, op=2, k=0.003)
        with sc.group(k=0.0):
            for i in range(3):
                for sg in (1, -1):
                    o = -s / 2 + 0.08 + i * (s - 0.16) / 2; sc.box((o, h + 0.07, sg * (s / 2 - 0.04)), (0.05, 0.07, 0.04), col, rr=0.01); sc.box((sg * (s / 2 - 0.04), h + 0.07, o), (0.04, 0.07, 0.05), col, rr=0.01)


def aqueduct(sc, a, b, h=1.6, span=0.6, col='#c99a72'):
    a, b = np.array(a, float), np.array(b, float); m = (a + b) / 2; L = float(np.linalg.norm(b - a)); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
    n = max(1, int(L / span)); sp = L / n; t = 0.26
    with sc.at((m[0], 0, m[1]), yaw=yaw):
        with sc.group(k=0.0):
            sc.box((0, h / 2, 0), (t / 2, h / 2, L / 2), col, rr=0.02)
            for i in range(n):
                z = -L / 2 + sp * (i + 0.5); r = sp * 0.36
                sc.cyl((0, h - 0.32 - r, z), r, t, HOLE, rr=0.0, op=1, k=0.01, roll=math.pi / 2)
                sc.box((0, (h - 0.32 - r) / 2 - 0.05, z), (t, (h - 0.32 - r) / 2 + 0.06, r), HOLE, rr=0.0, op=1, k=0.01)
            sc.box((0, h - 0.27, 0), (t / 2 + 0.02, 0.02, L / 2), shade(col, 1.06), rr=0.0, op=2, k=0.003)
        with sc.group(): sc.box((0, h + 0.06, 0), (t / 2 + 0.02, 0.06, L / 2 + 0.01), shade(col, 0.95), rr=0.02)


def colosseum(sc, A=3.2, B=2.65, h=2.2, col='#e4d3b3'):
    q = B / A; N = 40; t = 0.34
    with sc.group(k=0.0):
        sc.ccone((0, 0, 0), (0, h, 0), A, A, col, rr=0.04, squash=(1, 1, q))
        sc.ccone((0, -0.05, 0), (0, h + 0.1, 0), A - t, A - t, HOLE, rr=0.0, squash=(1, 1, q), op=1, k=0.0)
        for tier, (y0, ah) in enumerate(((0.06, 0.5), (0.62, 0.46), (1.14, 0.44))):
            for i in range(N):
                th = 2 * math.pi * (i + 0.5 * (tier % 2 == 1) * 0) / N; x, z = A * math.cos(th), B * math.sin(th)
                nx, nz = math.cos(th) / A, math.sin(th) / B; yaw = math.atan2(nx, nz)
                aw = 2 * math.pi * A * 0.92 / N * 0.56
                sc.box((x, y0 + (ah - aw / 2) / 2, z), (aw / 2, (ah - aw / 2) / 2 + 0.005, 0.24), HOLE, rr=0.0, op=1, k=0.012, yaw=yaw)
                sc.cyl((x, y0 + ah - aw / 2, z), aw / 2, 0.24, HOLE, rr=0.0, op=1, k=0.012, yaw=yaw, pitch=math.pi / 2)
        for i in range(N // 2):
            th = 2 * math.pi * (i + 0.5) / (N // 2); x, z = A * math.cos(th), B * math.sin(th); yaw = math.atan2(math.cos(th) / A, math.sin(th) / B)
            sc.box((x, 1.85, z), (0.06, 0.07, 0.2), HOLE, rr=0.02, op=1, k=0.01, yaw=yaw)
        for y in (0.6, 1.12, 1.64): sc.ccone((0, y - 0.02, 0), (0, y + 0.02, 0), A + 0.02, A + 0.02, shade(col, 1.05), rr=0.0, squash=(1, 1, q), op=2, k=0.004)
    # the cavea: a sloping shell of seats, and the sand of the arena
    with sc.group(k=0.0):
        sc.ccone((0, 0.2, 0), (0, h - 0.15, 0), A * 0.5, A - t + 0.02, '#d9c9a8', rr=0.0, squash=(1, 1, q))
        sc.ccone((0, 0.3, 0), (0, h, 0), A * 0.46, A - t - 0.08, HOLE, rr=0.0, squash=(1, 1, q), op=1, k=0.0)
        for y in np.linspace(0.45, h - 0.3, 9): sc.ccone((0, y, 0), (0, y + 0.025, 0), A, A, shade('#d9c9a8', 0.86), rr=0.0, squash=(1, 1, q), op=2, k=0.002)
    with sc.group(): sc.ccone((0, 0.0, 0), (0, 0.26, 0), A * 0.5, A * 0.5, '#e0c89a', rr=0.02, squash=(1, 1, q))


def pantheon(sc, R=1.35, col='#e2d2b2', dome=LEAD):
    hR = 1.25
    with sc.group(k=0.0):
        sc.cyl((0, hR / 2, 0), R, hR / 2, col, rr=0.03)
        for y in (0.45, 0.9): sc.cyl((0, y, 0), R + 0.01, 0.02, shade(col, 1.06), rr=0.0, op=2, k=0.003)
    with sc.group(k=0.02):
        sc.ell((0, hR, 0), (R * 0.98, R * 0.72, R * 0.98), dome, clip=((0, -1, 0), -hR), kind=0)
        for i, y in enumerate((0.06, 0.13, 0.2)): sc.cyl((0, hR + y, 0), R * (0.99 - i * 0.025), 0.035, col, rr=0.02)
        sc.cyl((0, hR + R * 0.72, 0), 0.22, 0.12, HOLE, rr=0.0, op=1, k=0.02)
    with sc.group(): sc.torus((0, hR + R * 0.715, 0), 0.24, 0.03, BRONZE, kind=1)
    with sc.at((0, 0, R + 0.25)):
        with sc.group(k=0.0): sc.box((0, 0.95, 0), (1.05, 0.95, 0.35), col, rr=0.02)
        with sc.at((0, 0, 0), yaw=math.pi / 2): roof(sc, 0.7, 2.1, 1.9, 0.38, LEAD, eave=0.04, ribs=0.0, gable_col=col)
    with sc.at((0, 0, R + 0.95)):
        podium_temple(sc, w=2.3, d=1.1, pod=0.16, ncol=8, colh=1.15, col=MARBLE, wall=col, roofc=LEAD, cap='cor', porch=0.96, side=2)


def stoa(sc, L=4.0, d=1.0, colh=1.0, ncol=16, col=MARBLE, wall='#e4d2b0', roofc=ROOF, painted=False, floors=1):
    r = 0.06
    with sc.group(k=0.0):
        sc.box((0, 0.06, 0), (L / 2, 0.06, d / 2), TRAV, rr=0.02)
        sc.box((0, colh * floors / 2 + 0.06, -d / 2 + 0.12), (L / 2, colh * floors / 2, 0.12), wall, rr=0.02)
        for sx in (-1, 1): sc.box((sx * (L / 2 - 0.08), colh * floors / 2 + 0.06, 0), (0.08, colh * floors / 2, d / 2), wall, rr=0.02)
        if painted:
            for i, c in enumerate(['#8c3b2e', '#3f5f7a', '#a8743a', '#5f7a4a', '#8c3b2e', '#3f5f7a']):
                x = -L / 2 + L / 6 * (i + 0.5); sc.box((x, colh * 0.55, -d / 2 + 0.245), (L / 14, colh * 0.22, 0.01), c, rr=0.0, op=2, k=0.004)
    for f in range(floors):
        for x in np.linspace(-L / 2 + 0.2, L / 2 - 0.2, ncol): column(sc, x, d / 2 - 0.1, 0.12 + f * colh, colh * 0.94, r, col, 'doric' if f == 0 else 'ion')
        if f < floors - 1:
            with sc.group(k=0.0): sc.box((0, 0.12 + (f + 1) * colh - 0.04, 0), (L / 2, 0.05, d / 2), col, rr=0.01)
    yt = 0.12 + floors * colh
    with sc.group(k=0.0): sc.box((0, yt, 0), (L / 2, 0.08, d / 2), col, rr=0.01)
    roof(sc, L, d, yt + 0.08, d * 0.28, roofc, eave=0.08, ribs=0.15, gable_col=col)


def circus(sc, L=12.0, W=2.6, col='#e0cfa8'):
    """Circus Maximus: track along x, stepped seating on both long sides and a curved end at +x, starting gates at -x."""
    with sc.group(k=0.0): sc.box((0, 0.02, 0), (L / 2, 0.03, W / 2), '#dcc59a', rr=0.02)
    tiers = ((0.18, 0.3), (0.36, 0.3), (0.54, 0.3), (0.74, 0.22))
    for sg in (1, -1):
        with sc.group(k=0.0):
            for i, (h, t) in enumerate(tiers):
                zc = sg * (W / 2 + sum(tt for _, tt in tiers[:i]) + t / 2)
                sc.box((0, h / 2, zc), (L / 2, h / 2, t / 2), col if i < 3 else shade(col, 1.04), rr=0.015)
            zo = sg * (W / 2 + sum(tt for _, tt in tiers) - 0.05)
            for x in np.linspace(-L / 2 + 0.25, L / 2 - 0.25, int(L / 0.4)):
                sc.box((x, 0.22, zo), (0.1, 0.17, 0.12), HOLE, rr=0.02, op=1, k=0.01)
    with sc.at((L / 2, 0, 0)):
        with sc.group(k=0.0):
            for i, (h, t) in enumerate(tiers):
                r1 = W / 2 + sum(tt for _, tt in tiers[:i + 1])
                sc.cyl((0, h / 2, 0), r1, h / 2, col if i < 3 else shade(col, 1.04), rr=0.015, clip=((-1, 0, 0), 0.0))
            sc.cyl((0, 0.5, 0), W / 2, 0.55, HOLE, rr=0.0, op=1, k=0.0)
    with sc.group(k=0.01):
        sc.box((0, 0.1, 0), (L * 0.36, 0.08, 0.12), MARBLE2, rr=0.03)
        sc.box((0, 0.19, 0), (L * 0.34, 0.015, 0.08), '#7fa7ae', rr=0.01, op=2, k=0.004)
    with sc.group(k=0.005): sc.ccone((0, 0.16, 0), (0, 1.5, 0), 0.08, 0.03, '#c9a27a', rr=0.01); sc.ccone((0, 1.5, 0), (0, 1.6, 0), 0.03, 0.0, GOLD, rr=0.0)
    for x in (-L * 0.36, L * 0.36):
        with sc.group(k=0.005):
            for dz in (-0.07, 0, 0.07): sc.ccone((x, 0.16, dz), (x, 0.55, dz), 0.05, 0.015, GOLD, rr=0.01, kind=1)
    with sc.at((-L / 2, 0, 0)):
        with sc.group(k=0.0):
            sc.box((0, 0.35, 0), (0.25, 0.35, W / 2 + 1.0), MARBLE2, rr=0.02)
            for z in np.linspace(-W / 2 + 0.15, W / 2 - 0.15, 8): sc.box((0.25, 0.2, z), (0.06, 0.18, 0.1), HOLE, rr=0.02, op=1, k=0.01)
        roof(sc, 0.5, 0.01, 0.7, 0.0, ROOF, eave=0.0, ribs=0.0, ridge=False) if False else None


def theatre(sc, R=2.2, col='#e2d4b8'):
    """Theatre of Pompey: a half-ring of seats facing +z, with a stage building in front and a temple at the top."""
    with sc.group(k=0.0):
        sc.ccone((0, 0, 0), (0, 1.2, 0), R, R, col, rr=0.03, clip=((0, 0, 1), 0.0))
        sc.ccone((0, 0.25, 0), (0, 1.25, 0), R * 0.42, R - 0.3, HOLE, rr=0.0, op=1, k=0.0)
        for y in np.linspace(0.4, 1.1, 7): sc.ccone((0, y, 0), (0, y + 0.02, 0), R + 0.02, R + 0.02, shade(col, 0.86), rr=0.0, op=2, k=0.002)
        for i in range(12):
            th = math.pi * (i + 0.5) / 12; x, z = R * math.cos(th), -R * math.sin(th)
            sc.box((x, 0.3, z), (0.12, 0.24, 0.2), HOLE, rr=0.02, op=1, k=0.01, yaw=math.atan2(x, z))
    with sc.group(): sc.box((0, 0.05, 0.1), (R * 0.42, 0.05, 0.2), '#d8c8a8', rr=0.02)
    with sc.group(k=0.0):
        sc.box((0, 0.55, 0.55), (R * 0.95, 0.55, 0.16), col, rr=0.02)
        for x in np.linspace(-R * 0.7, R * 0.7, 5): sc.box((x, 0.35, 0.72), (0.1, 0.3, 0.06), HOLE, rr=0.03, op=1, k=0.01)
    for x in np.linspace(-R * 0.85, R * 0.85, 10): column(sc, x, 0.36, 0.1, 0.95, 0.045, MARBLE, 'cor')
    with sc.at((0, 0.9, -R + 0.45), yaw=0): podium_temple(sc, w=0.8, d=0.8, pod=0.2, ncol=4, colh=0.6, porch=0.4, side=1)


def portico_square(sc, w=4.0, d=3.0, colh=0.9, col=MARBLE, roofc=ROOF, open_front=False, garden=True):
    """A rectangular court ringed by colonnades (Forum of Caesar, Porticus of Pompey)."""
    with sc.group(): sc.box((0, 0.03, 0), (w / 2, 0.03, d / 2), PAVE if not garden else '#9fb06a', rr=0.02)
    sides = [(0, -d / 2 + 0.35, w, 0)] + ([] if open_front else [(0, d / 2 - 0.35, w, math.pi)]) + [(-w / 2 + 0.35, 0, d - 0.7, -math.pi / 2), (w / 2 - 0.35, 0, d - 0.7, math.pi / 2)]
    for (x, z, L, yaw) in sides:
        with sc.at((x, 0, z), yaw=yaw): stoa(sc, L=L, d=0.7, colh=colh, ncol=max(4, int(L / 0.32)), col=col, roofc=roofc)


def pine(sc, h=1.9, seed=0):
    rnd = np.random.default_rng(abs(int(seed)) + 11); lean = (rnd.random() - 0.5) * 0.25
    with sc.group(k=0.03):
        sc.cone((0, 0, 0), (lean, h * 0.82, 0.02), 0.06, 0.04, '#7a5a44')
        sc.cone((lean * 0.7, h * 0.6, 0), (lean + 0.25, h * 0.85, 0.05), 0.03, 0.02, '#7a5a44')
    with sc.group(k=0.12):
        for i in range(6):
            a = i * 2.1 + seed; sc.ell((lean + math.cos(a) * 0.28, h * 0.92 + 0.05 * math.sin(i * 1.3), math.sin(a) * 0.24), (0.36, 0.13, 0.32), '#5d7a48', kind=3)
        sc.ell((lean, h * 1.0, 0), (0.42, 0.14, 0.38), '#6b8752', kind=3)


def tree(sc, h=1.3, seed=0, col='#7d9d4f'):
    rnd = np.random.default_rng(abs(int(seed)) + 5)
    with sc.group(k=0.03):
        sc.cone((0, 0, 0), (0.02, h * 0.62, 0.01), 0.075, 0.05, '#7a5a44')
        sc.cone((0.0, h * 0.45, 0.0), (0.16, h * 0.7, 0.05), 0.035, 0.025, '#7a5a44')
    with sc.group(k=0.16):
        for i in range(7):
            a = i * 2.3 + seed; r = 0.24 + 0.08 * rnd.random()
            sc.sphere((math.cos(a) * 0.26, h * (0.78 + 0.14 * rnd.random()), math.sin(a) * 0.24), r, col, kind=3)
        sc.sphere((0.02, h * 1.0, 0.0), 0.3, shade(col, 1.1), kind=3)
        sc.sphere((-0.08, h * 1.05, 0.1), 0.2, shade(col, 1.2), kind=3, op=2, k=0.15)


def olive_tree(sc, h=1.1, seed=0):
    with sc.group(k=0.04):
        sc.cone((0, 0, 0), (0.06, h * 0.35, 0.03), 0.09, 0.07, '#7a6248'); sc.cone((0.06, h * 0.35, 0.03), (-0.1, h * 0.62, 0.0), 0.07, 0.05, '#7a6248'); sc.cone((0.06, h * 0.35, 0.03), (0.22, h * 0.6, -0.05), 0.05, 0.035, '#7a6248')
    rnd = np.random.default_rng(abs(int(seed)) + 9)
    with sc.group(k=0.14):
        for i in range(8):
            a = i * 2.4 + seed; sc.sphere((math.cos(a) * 0.3, h * (0.8 + 0.12 * math.sin(i * 1.7)), math.sin(a) * 0.26), 0.2 + 0.08 * rnd.random(), '#93a46a', kind=3)
        sc.sphere((0.04, h * 0.98, 0.04), 0.24, '#a3b377', kind=3, op=2, k=0.14)


def lawn(sc, w, d, col='#94b060', rr=0.06):
    with sc.group(k=0.0): sc.box((0, 0.015, 0), (w / 2, 0.02, d / 2), col, rr=rr)


def villa(sc, w=2.0, d=1.4, gd=1.6, seed=0, col=None):
    """A house with a walled garden in front of it (toward +z): lawn, paths, a pool or pergola, trees."""
    rnd = np.random.default_rng(abs(int(seed)) + 3); col = col or PLASTER[(seed + 1) % len(PLASTER)]
    with sc.at((0, 0, -gd / 2)): domus(sc, w, d, seed=seed, col=col)
    gz = d / 2 - gd / 2 + gd / 2 + 0.02; G0 = (0, 0, d / 2 - gd / 2 + gd / 2)
    with sc.at((0, 0, d / 2 - gd / 2 + gd / 2 + 0.05)):
        with sc.group(k=0.0):
            sc.box((0, 0.015, 0), (w / 2 - 0.05, 0.02, gd / 2 - 0.05), '#94b060', rr=0.04)
            sc.box((0.1, 0.02, 0), (0.16, 0.02, gd / 2 - 0.05), '#dccfb2', rr=0.02, op=2, k=0.004)
        for (a, b) in (((-w / 2, -gd / 2), (-w / 2, gd / 2)), ((w / 2, -gd / 2), (w / 2, gd / 2)), ((-w / 2, gd / 2), (-0.15, gd / 2)), ((0.35, gd / 2), (w / 2, gd / 2))):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
            with sc.group(k=0.0): sc.box(((a[0] + b[0]) / 2, 0.22, (a[1] + b[1]) / 2), (0.06, 0.22, L / 2 + 0.06), shade(col, 1.04), rr=0.02, yaw=yaw); sc.box(((a[0] + b[0]) / 2, 0.45, (a[1] + b[1]) / 2), (0.08, 0.025, L / 2 + 0.07), '#f5ecd8', rr=0.01, yaw=yaw)
        q = rnd.random()
        if q < 0.4:
            with sc.at((-w / 4, 0, 0)):
                with sc.group(k=0.01): sc.box((0, 0.05, 0), (0.28, 0.05, 0.2), STONE_C, rr=0.02)
                with sc.group(): sc.box((0, 0.07, 0), (0.22, 0.02, 0.14), '#6aa4b0', rr=0.01, kind=5)
        else:
            with sc.at((-w / 4, 0, -0.1)):
                for (x, z) in ((-0.2, -0.15), (0.2, 0.15), (-0.2, 0.2)):
                    with sc.at((x, 0, z)): bush(sc, 0.13, '#7f9a57')
        with sc.at((w / 2 - 0.3, 0, gd / 2 - 0.3)): (cypress_t(sc, 1.2) if rnd.random() < 0.5 else olive_tree(sc, 0.9, seed=seed))
        with sc.at((-w / 2 + 0.25, 0, gd / 2 - 0.25)): bush(sc, 0.16)


def cypress_t(sc, h=1.6):
    with sc.group(): sc.cone((0, 0, 0), (0, 0.2, 0), 0.05, 0.04, '#6a5040')
    with sc.group(k=0.06):
        sc.ell((0, h * 0.5, 0), (0.2, h * 0.46, 0.2), '#4f6c47', kind=3); sc.ell((0, h * 0.9, 0), (0.08, 0.16, 0.08), '#4f6c47', kind=3)
        sc.sphere((0.05, h * 0.62, 0.05), 0.15, '#5f7d52', kind=3, op=2, k=0.15)


STONE_C = '#cfc3a8'


def flowers(sc, w, d, n=12, seed=0):
    rnd = np.random.default_rng(abs(int(seed)) + 21); cols = ['#e3a1a8', '#f2d27a', '#ffffff', '#c98fd0', '#e0785a']
    with sc.group(k=0.02):
        for i in range(n):
            x, z = (rnd.random() - 0.5) * w, (rnd.random() - 0.5) * d; sc.sphere((x, 0.06, z), 0.055, '#6f9a4f', kind=3)
    with sc.group():
        for i in range(n):
            x, z = (rnd.random() - 0.5) * w, (rnd.random() - 0.5) * d; sc.sphere((x, 0.1, z), 0.028, cols[i % 5], kind=0)


def bush(sc, r=0.22, col='#7f9d52'):
    with sc.group(k=0.06):
        sc.sphere((0, r * 0.7, 0), r, col, kind=3); sc.sphere((r * 0.6, r * 0.55, 0.05), r * 0.7, shade(col, 1.1), kind=3); sc.sphere((-r * 0.5, r * 0.5, -0.05), r * 0.65, shade(col, 0.95), kind=3)


def boat(sc, L=1.2, col='#8a6448', sail=True):
    with sc.group(k=0.02):
        sc.ell((0, 0.05, 0), (0.22, 0.16, L / 2), col, clip=((0, 1, 0), 0.08))
        sc.ell((0, 0.09, 0), (0.17, 0.12, L / 2 - 0.08), HOLE, op=1, k=0.01)
        sc.cone((0, 0.12, L / 2 - 0.08), (0, 0.32, L / 2 + 0.06), 0.03, 0.02, col)
    with sc.group(k=0.01):
        for i in range(3): sc.box((0, 0.1, -L / 4 + i * L / 4), (0.15, 0.015, 0.04), shade(col, 1.15), rr=0.005)
    if sail:
        with sc.group(k=0.0): sc.cyl((0, 0.55, 0.05), 0.02, 0.5, WOOD, rr=0.005)
        with sc.group(k=0.02): sc.box((0, 0.68, 0.09), (0.32, 0.26, 0.012), '#efe4cf', rr=0.01)


def amph_stack(sc, n=5, seed=0):
    rnd = np.random.default_rng(seed)
    with sc.group(k=0.02):
        for i in range(n):
            x, z = (i % 3) * 0.14 - 0.14, (i // 3) * 0.14
            sc.ell((x, 0.17, z), (0.065, 0.13, 0.065), ['#c5764a', '#b8693f', '#cf8a5a'][i % 3]); sc.cone((x, 0.28, z), (x, 0.34, z), 0.025, 0.02, '#b8693f')


def statue_on_column(sc, h=2.0, col=MARBLE, top=BRONZE):
    with sc.group(k=0.01):
        sc.box((0, 0.15, 0), (0.18, 0.15, 0.18), TRAV, rr=0.02)
        sc.ccone((0, 0.3, 0), (0, h, 0), 0.11, 0.1, col, rr=0.03)
        for y in np.arange(0.45, h, 0.2): sc.torus((0, y, 0), 0.11, 0.012, shade(col, 0.92))
    with sc.group(k=0.03): sc.ell((0, h + 0.18, 0), (0.06, 0.16, 0.05), top, kind=1); sc.sphere((0, h + 0.38, 0), 0.05, top, kind=1)


def equestrian(sc, col=BRONZE):
    with sc.group(k=0.01): sc.box((0, 0.22, 0), (0.14, 0.22, 0.3), MARBLE, rr=0.03)
    with sc.group(k=0.04):
        sc.ell((0, 0.62, 0), (0.08, 0.1, 0.2), col, kind=1); sc.cone((0, 0.66, 0.16), (0, 0.8, 0.26), 0.05, 0.035, col, kind=1)
        for sx in (-1, 1):
            for sz in (-1, 1): sc.cone((sx * 0.05, 0.58, sz * 0.13), (sx * 0.05, 0.44, sz * 0.15), 0.02, 0.016, col, kind=1)
        sc.ell((0, 0.82, -0.02), (0.05, 0.12, 0.05), col, kind=1); sc.sphere((0, 0.97, -0.01), 0.04, col, kind=1)


def stalls(sc, n=3, seed=0):
    cols = ['#b8432f', '#d9a441', '#3f6f8a', '#7a8f4a']
    for i in range(n):
        with sc.at((i * 0.55, 0, 0)):
            with sc.group(k=0.0):
                for x in (-0.2, 0.2):
                    for z in (-0.15, 0.15): sc.cyl((x, 0.32, z), 0.015, 0.32, WOOD, rr=0.005)
                sc.box((0, 0.22, 0), (0.22, 0.04, 0.17), WOOD, rr=0.01)
            with sc.group(k=0.01): sc.box((0, 0.66, 0.02), (0.26, 0.02, 0.22), cols[(i + seed) % 4], rr=0.01, pitch=0.25)
            with sc.group(k=0.02): [sc.sphere((x, 0.29, 0), 0.04, c, kind=0) for x, c in ((-0.1, '#d9a441'), (0.0, '#a8352c'), (0.1, '#7f9a57'))]


def hut(sc):
    with sc.group(k=0.02):
        sc.cyl((0, 0.25, 0), 0.32, 0.25, '#a98a62', rr=0.03); sc.box((0, 0.2, 0.3), (0.08, 0.18, 0.05), HOLE, rr=0.02, op=1, k=0.01)
    with sc.group(k=0.02): sc.ccone((0, 0.45, 0), (0, 0.95, 0), 0.42, 0.04, '#c4a56a', rr=0.02)
