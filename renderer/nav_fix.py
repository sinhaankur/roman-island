# nav_fix.py: make the walk map whole. In every age, every sizeable patch of walkable ground is joined to the main one by a
# corridor through gaps between buildings and over low steps (never through a building, the river or a cliff).
import json, base64, numpy as np, cv2
from skimage.graph import MCP_Geometric
from rome import CX, CZ, R, OVERLAYS
from rome_render import NC, NCELL, NX0, NZ0
P = '/home/claude/roman/assets/web/rome-meta.json'; M = json.load(open(P)); N = NC
ht, hf = np.load('out/td_terrain.npy'), np.load('out/td_full.npy'); hz = np.nan_to_num(ht, nan=0.0)
jj, ii = np.mgrid[0:N, 0:N]; cxw = NX0 + (ii + 0.5) * NCELL; czw = NZ0 + (jj + 0.5) * NCELL
k3 = np.ones((3, 3), np.uint8)
rng = cv2.dilate(hz.astype(np.float32), k3) - cv2.erode(hz.astype(np.float32), k3)
import os
cliff = rng > 0.55
hard0 = np.isnan(ht) | (ht < -0.08) | (np.nan_to_num(hf, nan=99) - hz > 0.1) | (np.hypot(cxw - CX, czw - CZ) > R - 0.7)
if not os.environ.get('CLIFF'): hard0 |= cliff
# all terrain is walkable now, however steep (Lucius climbs it); only buildings, trees, water and the table's edge stop him
hardT = np.isnan(ht) | (ht < -0.08) | (np.nan_to_num(hf, nan=99) - hz > 0.1) | (np.hypot(cxw - CX, czw - CZ) > R - 0.7)
nav = np.where(cv2.dilate(hardT.astype(np.uint8), k3) > 0, 255, np.clip(np.round((hz + 0.5) * 100), 0, 254)).astype(np.uint8)
ovh, ovb = {}, {}
for (oid, y0, y1, fn, label) in OVERLAYS:
    to = np.load(f'out/td_{oid}.npy'); h = (np.nan_to_num(to, nan=-99) - hz > 0.1); ovh[oid] = h; ovb[oid] = cv2.dilate(h.astype(np.uint8), k3) > 0
years = sorted(set([-800] + [y0 for (_, y0, _, _, _) in OVERLAYS] + [y1 + 1 for (_, _, y1, _, _) in OVERLAYS if y1 < 9000]))
cell = lambda x, z: (int((z - NZ0) / NCELL), int((x - NX0) / NCELL))
S0 = cell(-2.4, 1.6); opened = 0; report = []
for y in years:
    pres = [oid for (oid, y0, y1, _, _) in OVERLAYS if y0 <= y <= y1]
    for it in range(6):
        hard = hard0.copy(); blk = nav == 255
        for oid in pres: hard |= ovh[oid]; blk |= ovb[oid]
        walk = ~blk; n, lab = cv2.connectedComponents(walk.astype(np.uint8), connectivity=8); sz = np.bincount(lab.ravel(), minlength=n)
        main = lab[S0] if lab[S0] else int(np.argmax(sz[1:]) + 1)
        pockets = [k for k in range(1, n) if k != main and sz[k] >= 10]
        if not pockets: break
        cost = np.where(walk, 1.0, 5.0); cost[cliff & ~walk] = 40.0; cost[hard] = -1
        done = 0
        for k in sorted(pockets, key=lambda q: -sz[q]):
            starts = np.argwhere(lab == k); m = MCP_Geometric(cost, fully_connected=True); costs, _ = m.find_costs([tuple(s) for s in starts[::max(1, len(starts) // 40)]])
            cm = np.where(lab == main, costs, np.inf); e = np.unravel_index(np.argmin(cm), cm.shape)
            if not np.isfinite(cm[e]): continue
            path = m.traceback(e); cells = set()
            for (r, c) in path:
                for dr, dc in ((0, 0), (0, 1), (1, 0), (1, 1)):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < N and 0 <= cc < N and not hard[rr, cc]: cells.add((rr, cc))
            for (r, c) in cells:
                if nav[r, c] == 255: nav[r, c] = int(np.clip(round((hz[r, c] + 0.5) * 100), 0, 254)); opened += 1
                for oid in pres:
                    if ovb[oid][r, c] and not ovh[oid][r, c]: ovb[oid][r, c] = False
            done += 1
        if not done: break
    hard = hard0.copy(); blk = nav == 255
    for oid in pres: blk |= ovb[oid]
    walk = ~blk; n, lab = cv2.connectedComponents(walk.astype(np.uint8), connectivity=8); sz = np.bincount(lab.ravel(), minlength=n); main = lab[S0]
    report.append((y, int(sz[main]), int(walk.sum()), sorted([int(v) for k, v in enumerate(sz) if k and k != main and v >= 10], reverse=True)[:5]))
M['nav']['data'] = base64.b64encode(nav.tobytes()).decode()
for L in M['later']: L['nav'] = base64.b64encode(np.nonzero(ovb[L['id']].ravel())[0].astype(np.uint16).tobytes()).decode()
json.dump(M, open(P, 'w'), separators=(',', ':')); np.save('/home/claude/roman/assets/web/nav.npy', nav)
print('opened base cells', opened)
for r in report: print(r[0], 'main', r[1], 'of', r[2], '(%d%%)' % round(100 * r[1] / r[2]), 'left pockets', r[3])
