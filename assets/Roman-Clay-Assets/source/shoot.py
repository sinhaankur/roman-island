# shoot.py: render one clay model on its own, framed automatically, as a transparent PNG with a soft cast shadow
import math, os, time, numpy as np, cv2
from PIL import Image
from scene import Scene, camera_vectors

def bounds(sc):
    P = np.array([p for p in sc.prims if p[1] == 0], float)
    return P[:, -6:-3].min(0), P[:, -3:].max(0)

def shoot(name, build, out_dir, ppu=300, el=28, az=32, light=(-0.55, 0.85, 0.42), ss=2, shadow=True, margin=0.08, grid=128, ground_pad=4.0, maxpx=2600):
    sc = Scene(); build(sc)
    lo, hi = bounds(sc)
    pad = 0.12 + 0.12 * (hi - lo); lo, hi = lo - pad, hi + pad * np.array([1, 1.6, 1])
    fwd, right, up = camera_vectors(el, az)
    # how far the cast shadow can reach on the ground (light from the upper left)
    L = np.array(light, float); L /= np.linalg.norm(L); reach = (hi[1] - 0) * math.hypot(L[0], L[2]) / max(L[1], 0.2)
    slo, shi = lo.copy(), hi.copy()
    if shadow:
        sx, sz = -L[0] / math.hypot(L[0], L[2]) * reach, -L[2] / math.hypot(L[0], L[2]) * reach
        slo[0] = min(lo[0], lo[0] + sx); shi[0] = max(hi[0], hi[0] + sx); slo[2] = min(lo[2], lo[2] + sz); shi[2] = max(hi[2], hi[2] + sz)
    C = np.array([[x, y, z] for x in (slo[0], shi[0]) for y in (slo[1], shi[1]) for z in (slo[2], shi[2])])
    cen = (slo + shi) / 2; d = C - cen; xs, ys = d @ right, d @ up
    # keep the image under maxpx on its long side
    hx, hy = np.abs(xs).max() + margin, np.abs(ys).max() + margin
    ppu = min(ppu, maxpx / (2 * max(hx, hy)))
    W = int(2 * hx * ppu) // 2 * 2 + 4; H = int(2 * hy * ppu) // 2 * 2 + 4
    tgt = cen
    t0 = time.time()
    tmp = '/tmp/shoot'; os.makedirs(tmp, exist_ok=True)
    rgba, dep, _ = sc.render(name, W, H, ppu, el=el, az=az, target=tuple(tgt), light=light, ss=ss, out=tmp, grid=grid)
    img = rgba.copy()
    if shadow:
        g0, g1 = slo - ground_pad, shi + ground_pad
        def plane(s):
            with s.group(): s.box(((g0[0] + g1[0]) / 2, -0.05, (g0[2] + g1[2]) / 2), ((g1[0] - g0[0]) / 2, 0.05, (g1[2] - g0[2]) / 2), '#f4f1ea', rr=0.0)
        A = Scene(); build(A); plane(A); A.bounds = None
        B = Scene(); plane(B); build_dummy = None
        ra, _, _ = A.render(name + '_a', W, H, ppu, el=el, az=az, target=tuple(tgt), light=light, ss=1, out=tmp, grid=grid)
        # the plain ground once: a tiny scene, cheap to render
        rb, _, _ = B.render(name + '_b', W, H, ppu, el=el, az=az, target=tuple(tgt), light=light, ss=1, out=tmp, grid=32)
        la = ra[..., :3].astype(np.float32).mean(-1); lb = np.maximum(rb[..., :3].astype(np.float32).mean(-1), 1)
        s = np.clip(1 - la / lb, 0, 1); s[rb[..., 3] < 250] = 0; s[s < 0.025] = 0
        a = rgba[..., 3].astype(np.float32) / 255
        obj = cv2.dilate((a > 0.02).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        s[obj] = np.maximum(s[obj] * 0, 0)  # under the model, only the model counts
        # the ground render has hard edges at the model's silhouette: fill under it with nearby shadow, then soften a little
        s = cv2.GaussianBlur(s, (0, 0), 1.2) * 0.85
        sa = s * (1 - a)
        out_a = a + sa
        rgb = rgba[..., :3].astype(np.float32) * (a / np.maximum(out_a, 1e-4))[..., None] + np.array((38, 30, 24), np.float32) * (sa / np.maximum(out_a, 1e-4))[..., None]
        img = np.dstack([rgb.clip(0, 255), (out_a * 255).clip(0, 255)]).astype(np.uint8)
    # trim empty borders
    al = img[..., 3]; yy, xx = np.nonzero(al > 2)
    y0, y1, x0, x1 = max(yy.min() - 14, 0), min(yy.max() + 15, H), max(xx.min() - 14, 0), min(xx.max() + 15, W)
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(img[y0:y1, x0:x1], 'RGBA').save(f'{out_dir}/{name}.png')
    if shadow: Image.fromarray(rgba[y0:y1, x0:x1], 'RGBA').save(f'{out_dir}/no-shadow/{name}.png') if os.path.isdir(f'{out_dir}/no-shadow') else None
    return (x1 - x0, y1 - y0), round(time.time() - t0, 1)
