# roma3d_export.py: the city as compact primitive data for a real-time 3D (WebGL) build, plus a terrain heightfield and its colours
import json, base64, math, numpy as np, cv2, os
from PIL import Image
from scene import Scene
import rome
OUT = '/home/claude/roman/assets/web3d'
sc = Scene(); sc.bounds = rome.BOUNDS; rome.terrain(sc, True); NT = len(sc.prims)
full, res = rome.build_base(); mats = list(full.mats); mi = dict(full.mi)
prims = [(p, -1) for p in full.prims[NT:]]
OVL = []
for k, (oid, y0, y1, fn, label) in enumerate(rome.OVERLAYS):
    s2 = Scene(); s2.mats, s2.mi = mats, mi; fn(s2); prims += [(p, k) for p in s2.prims]; OVL.append([oid, y0, y1, label])
import cities3d
s3 = Scene(); s3.mats, s3.mi = mats, mi; cities3d.add(s3); cities3d.add_land(s3); prims += [(p, -1) for p in s3.prims]
def keep(p):
    op = int(p[1]); ext = np.array(p[37:40]) - np.array(p[34:37])
    if op == 2: return False                      # paint: not drawn in 3D yet
    if op == 1: return ext.max() < 1.6 and ext.min() < 0.9   # small holes: drawn dark, like windows
    return True
prims = [(p, o) for (p, o) in prims if keep(p)]
# openings (windows, doors, arches) are drawn as dark boxes; trim each one to the thickness of the wall it cuts,
# so it reads as a dark opening flush with the wall instead of a black block poking out of it
_sol = [p for (p, o) in prims if int(p[1]) == 0 and int(p[0]) == 3]
SC_ = np.array([p[5:8] for p in _sol]); SR_ = np.array([np.array(p[8:17]).reshape(3, 3) for p in _sol]); SA_ = np.array([p[20:23] for p in _sol])
_trim = 0
for (p, o) in prims:
    if int(p[1]) != 1 or int(p[0]) not in (3, 5): continue
    c = np.array(p[5:8]); loc = np.einsum('nji,nj->ni', SR_, c[None, :] - SC_)        # hole centre in each wall's frame
    ins = np.all(np.abs(loc) <= SA_ + 0.06, axis=1)
    if not ins.any(): continue
    k_ = np.where(ins)[0]; best = k_[np.argmin(SA_[k_].min(axis=1))]                   # the thinnest wall it sits in
    th = int(np.argmin(SA_[best])); nw = SR_[best][:, th]; half = SA_[best][th]
    Rh = np.array(p[8:17]).reshape(3, 3)
    axes = [0, 1, 2] if int(p[0]) == 3 else [1]
    dots = [abs(float(Rh[:, j] @ nw)) for j in axes]; j = axes[int(np.argmax(dots))]
    if max(dots) < 0.92: continue
    shift = float((SC_[best] - c) @ nw); c2 = c + nw * shift
    p[5], p[6], p[7] = c2.tolist()
    if int(p[0]) == 3: p[20 + j] = half + 0.008
    else: p[27] = half + 0.008
    _trim += 1
print('openings trimmed to their walls:', _trim)
# quantise: positions and sizes x 1000 (int16 range +-32 units around the island centre), rotations x 32767
CX, CZ = rome.CX, rome.CZ
head, vals, clips = [], [], []
def P3(v, c=(CX, 0, CZ)): return [round((v[0] - c[0]) * 500), round((v[1] - c[1]) * 500), round((v[2] - c[2]) * 500)]
def S(x): return round(x * 1000)
def Rq(p): return [round(v * 32767) for v in p[8:17]]
for i, (p, ov) in enumerate(prims):
    t, op, m = int(p[0]), int(p[1]), int(p[3]); c = p[5:8]; a = p[20:23]; b = p[23:26]; r1, r2, rr = p[26], p[27], p[28]
    if t == 0: v = P3(c) + [S(r1)]
    elif t == 1: v = P3(c) + Rq(p) + [S(x) for x in a]
    elif t == 2: v = P3(a) + P3(b) + [S(r1), S(r2)]
    elif t == 3: v = P3(c) + Rq(p) + [S(x) for x in a] + [S(rr)]
    elif t == 4: v = P3(c) + Rq(p) + [S(r1), S(r2)]
    elif t == 5: v = P3(c) + Rq(p) + [S(r1), S(r2), S(rr)]
    elif t == 6: v = P3(c) + Rq(p) + [round(x * 1000) for x in p[17:20]] + [S(x) for x in a] + [S(x) for x in b] + [S(r1), S(r2), S(rr)]
    head += [t, op, m, ov + 1]; vals += v
    if p[29]:
        n = p[30:33]; d = p[33] - (n[0] * CX + n[2] * CZ)   # plane relative to the centre
        clips += [i, round(n[0] * 32767), round(n[1] * 32767), round(n[2] * 32767), round(d * 500)]
vals = np.clip(np.array(vals), -32767, 32767).astype(np.int16)
data = dict(n=len(prims), centre=[CX, CZ], mats=[[*[int(round(c * 255)) for c in __import__('scene').hexrgb(h)], k] for (h, k) in mats], overlays=OVL,
            head=base64.b64encode(np.array(head, np.uint16).tobytes()).decode(), vals=base64.b64encode(vals.tobytes()).decode(),
            clips=base64.b64encode(np.array(clips, np.int16).tobytes()).decode())
# terrain: heights and colours seen from straight above, with flat light so the colour is close to the paint
NH = 256; HALF = 20.5
tsc = Scene(); tsc.bounds = rome.BOUNDS; rome.terrain(tsc, True)
rgba, dep, info = tsc.render('t3d_h', NH, NH, NH / (2 * HALF), el=90.0, az=0.0, target=(CX, 0.0, CZ), ss=1, grid=220)
h = 60.0 - dep; h[rgba[..., 3] < 128] = -2.6
os.environ['NOSH'] = '1'
rgbc, _, _ = tsc.render('t3d_c', 1024, 1024, 1024 / (2 * HALF), el=90.0, az=0.0, target=(CX, 0.0, CZ), ss=1, grid=220, light=(0.0, 1.0, 0.0))
del os.environ['NOSH']
col = rgbc[..., :3].copy(); al = rgbc[..., 3]
col[al < 128] = (150, 110, 70)
pass  # the ground colours now come from ground3d.py
hq = np.clip(np.round((h + 3.0) * 8000), 0, 65535).astype(np.uint16)
data['ground'] = dict(n=NH, half=HALF, h=base64.b64encode(hq.tobytes()).decode())
js = 'window.ROMA3D = ' + json.dumps(data, separators=(',', ':')) + ';\n'
open(f'{OUT}/roma3d-data.js', 'w').write(js)
print('prims', len(prims), 'clips', len(clips) // 5, 'js', len(js), 'bytes; ground jpg', os.path.getsize(f'{OUT}/rome-ground.jpg'), 'h range', h.min(), h.max())
