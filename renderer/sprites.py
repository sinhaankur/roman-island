# sprites.py: render every person and animal of the board as clay sprites and pack them into one atlas
import json, math, re, sys, time
import numpy as np, cv2
from PIL import Image
from scene import Scene
from models import person, dog, legionary, goose, owl, cat, horse, dolphin, bird, pigeon

EL = 30.0
src = open('/home/claude/roman/src/minds.js', encoding='utf-8').read()
MINDS = json.loads(re.search(r'const MINDS = (\{.*?\});\n', src, re.S).group(1))
PONLY = json.loads(re.search(r'const PERSONA_ONLY = (\{.*?\});', src, re.S).group(1))

def spec_of(mid, p):
    d = p.get('dress', 'pall')
    s = dict(skin=p.get('skin', '#e0b18c'), hair=p.get('hair', '#4a3a2e'), style=p.get('style', 'short'), beard=p.get('beard', 0), attr=p.get('attr', ''), wreath=p.get('wreath'), sash=p.get('sash'), snub=mid == 'socrates')
    if d in ('pall',): s.update(dress='himation', mantle=p.get('mantle', '#7c8fa8'), chiton='#ece3d0' if mid != 'hypatia' else '#e2d6c0')
    elif d in ('toga', 'cloak'): s.update(dress='toga', mantle=p.get('mantle', '#c9a45a'))
    elif d == 'prae': s.update(dress='toga', mantle=p.get('mantle', '#c9a45a'), praetexta=True, stripes=True)
    elif d == 'stola': s.update(dress='dress', palla=p.get('mantle', '#9a7fa8'))
    else: s.update(dress='tunic', tunic=p.get('mantle', '#b98a5a'))
    if mid == 'hypatia': s.update(dress='himation', mantle=p.get('mantle'), chiton='#e2d6c0')
    return s

JOBS = []  # (group, ppu, yaw, frames=[(name, builder)])
th = []
for mid, m in list(MINDS.items()) + [(k, {'p': v}) for k, v in PONLY.items()] + [('anon', {'p': dict(dress='pall', mantle='#8a7458', hair='#4a3a2e', style='short', beard=1, skin='#d6a078')})]:
    s = spec_of(mid, m['p'])
    for pose in ('stand', 'talk'):
        th.append((f'{mid}.{pose}', (lambda s=s, pose=pose: (lambda sc: person(sc, dict(s, pose=pose))))()))
JOBS.append(('th', 200, 0.55, th))
LUC = dict(dress='tunic', tunic='#efe4cf', clavi='#6a2f6a', hair='#4a3a2e', style='short', skin='#e0b18c')
LAMP = dict(LUC, attr='lamp')
for k in range(5):  # five facings, mirrored in the game for the other three: front, front-right, right, back-right, back
    yk = k * math.pi / 4
    JOBS.append(('luc', 200, yk, [(f'lucius.d{k}.s', lambda sc: person(sc, LUC)), (f'lucius.d{k}.l', lambda sc: person(sc, LAMP))] +
                 [(f'lucius.d{k}.w{i}', (lambda i=i: (lambda sc: person(sc, dict(LUC, pose='walk', phase=i / 6 * 2 * math.pi))))()) for i in range(6)] +
                 [(f'lucius.d{k}.lw{i}', (lambda i=i: (lambda sc: person(sc, dict(LAMP, pose='walk', phase=i / 6 * 2 * math.pi))))()) for i in range(6)]))
    JOBS.append(('dog', 200, yk, [(f'dog.d{k}.s', lambda sc: dog(sc)), (f'dog.d{k}.sa', lambda sc: dog(sc, wag=1.0)), (f'dog.d{k}.sb', lambda sc: dog(sc, wag=-1.0))] + [(f'dog.d{k}.w{i}', (lambda i=i: (lambda sc: dog(sc, phase=i / 4 * 2 * math.pi, wag=math.sin(i / 4 * 4 * math.pi + 0.6))))()) for i in range(4)]))
JOBS.append(('luc', 200, 0.55, [('lucius.stand', lambda sc: person(sc, LUC)), ('lucius.talk', lambda sc: person(sc, dict(LUC, pose='talk')))]))
FOLK = {
 'togaA': dict(dress='toga', mantle='#c9a45a', hair='#3a2a20', style='short', skin='#e0b18c'),
 'togaB': dict(dress='toga', mantle='#7c8fa8', hair='#8a8a86', style='short', skin='#d6a078', praetexta=True, stripes=True),
 'himA': dict(dress='himation', mantle='#7c8fa8', hair='#1f1712', style='short', beard=1, skin='#c68b5e'),
 'himB': dict(dress='himation', mantle='#c9a45a', hair='#8a8a86', style='curly', beard=2, skin='#d6a078'),
 'tunA': dict(dress='tunic', tunic='#d8c9ad', clavi='#a8352c', hair='#3a2a20', style='short', skin='#c68b5e'),
 'tunB': dict(dress='tunic', tunic='#8197ad', hair='#5a3a28', style='curly', skin='#e0b18c'),
 'womA': dict(dress='dress', chiton='#ece2d0', palla='#c98f74', hair='#5a3a28', style='bun', skin='#e0b18c'),
 'womB': dict(dress='dress', chiton='#d9cfb8', palla='#6f8f6a', hair='#1f1712', style='bun', skin='#c68b5e'),
 'womC': dict(dress='dress', chiton='#efe6d6', palla='#5b84c4', hair='#8a5a38', style='bun', skin='#e8b894'),
 'tunC': dict(dress='tunic', tunic='#7f9a57', hair='#2a1f18', style='curly', skin='#a8714a', attr='jar'),
 'vest': dict(dress='dress', chiton='#f6f1e6', palla='#f3eee2', hair='#f3eee2', style='long', skin='#e8b894'),
}
for k, s in FOLK.items():
    JOBS.append(('folk', 180, 0.55, [(f'{k}.w{i}', (lambda s=s, i=i: (lambda sc: person(sc, dict(s, pose='walk', phase=i / 6 * 2 * math.pi))))()) for i in range(6)]))
for k, s in {'leg': {}, 'legC': {'crest': True}, 'legE': {'shield': '#70407e'}, 'legEC': {'shield': '#70407e', 'crest': True}}.items():
    JOBS.append(('leg', 120, 0.55, [(f'{k}.w{i}', (lambda s=s, i=i: (lambda sc: legionary(sc, dict(s, phase=i / 6 * 2 * math.pi))))()) for i in range(6)]))
JOBS.append(('dog', 200, 1.05, [('dog.stand', lambda sc: dog(sc)), ('dog.sleep', lambda sc: dog(sc, sleeping=True))]))
JOBS.append(('pets', 180, 0.9, [('goose', goose), ('owl', owl), ('cat', cat)]))
JOBS.append(('horse', 160, 1.15, [('horse', horse)]))
FLAPS = (0.95, 0.35, -0.35, 0.3)
JOBS.append(('birds', 200, 0.55, [(f'bird.f{i}', (lambda f=f: (lambda sc: (sc.at((0, 0.25, 0)).__enter__(), bird(sc, f))))()) for i, f in enumerate(FLAPS)] +
             [(f'gull.f{i}', (lambda f=f: (lambda sc: (sc.at((0, 0.25, 0)).__enter__(), bird(sc, f, col='#f2f0ea', wing='#e2e1dc', belly='#ffffff'))))()) for i, f in enumerate(FLAPS)] +
             [('pigeon.0', lambda sc: pigeon(sc)), ('pigeon.1', lambda sc: pigeon(sc, peck=True))]))
JOBS.append(('dolphin', 180, math.pi / 2, [('dolphin', lambda sc: (sc.at((0, 0.12, 0), pitch=-0.25).__enter__(), dolphin(sc)))]))

only = sys.argv[1:] if len(sys.argv) > 1 else None
frames = {}
t0 = time.time()
for gi, (grp, ppu, yaw, items) in enumerate(JOBS):
    if only and grp not in only: continue
    sp = 1.0 if grp not in ('horse',) else 1.6
    for c0 in range(0, len(items), 12):
        chunk = items[c0:c0 + 12]; n = len(chunk)
        sc = Scene()
        for i, (nm, fn) in enumerate(chunk):
            with sc.at((i * sp, 0, 0), yaw=yaw): fn(sc)
        cw, chh = int(sp * ppu), int(1.45 * ppu); W, H = cw * n, chh; ty = 0.58
        tx = (n - 1) * sp / 2
        rgba, dep, info = sc.render(f'row_{gi}_{c0}', W, H, ppu, el=EL, az=0, target=(tx, ty, 0), light=(-0.55, 0.85, 0.42), ss=2)
        footY = H / 2 + ty * math.cos(math.radians(EL)) * ppu
        for i, (nm, fn) in enumerate(chunk):
            cell = rgba[:, i * cw:(i + 1) * cw]; a = cell[..., 3]
            ys, xs = np.nonzero(a > 3)
            if len(xs) == 0: print('empty', nm); continue
            x0, x1, y0, y1 = max(xs.min() - 2, 0), min(xs.max() + 3, cw), max(ys.min() - 2, 0), min(ys.max() + 3, H)
            frames[nm] = dict(img=cell[y0:y1, x0:x1].copy(), ax=cw / 2 - x0, ay=footY - y0, ppu=ppu)
        print(grp, c0, n, info.split(' grid')[0], round(time.time() - t0, 1), 's', flush=True)

# pack: shelves, tallest first
order = sorted(frames, key=lambda k: -frames[k]['img'].shape[0])
AW, x, y, sh = 2048, 0, 0, 0; pos = {}
for k in order:
    h, w = frames[k]['img'].shape[:2]
    if x + w > AW: x, y, sh = 0, y + sh + 1, 0
    pos[k] = (x, y); x += w + 1; sh = max(sh, h)
AH = y + sh
atlas = np.zeros((AH, AW, 4), np.uint8)
meta = {}
for k, (x, y) in pos.items():
    f = frames[k]; h, w = f['img'].shape[:2]; atlas[y:y + h, x:x + w] = f['img']
    meta[k] = [x, y, w, h, round(f['ax'], 1), round(f['ay'], 1), f['ppu']]
# bleed colour into transparent pixels so scaling does not darken edges
rgb = atlas[..., :3].astype(np.float32); a = atlas[..., 3:4].astype(np.float32) / 255
blur = cv2.GaussianBlur(rgb * a, (0, 0), 2); wsum = cv2.GaussianBlur(a, (0, 0), 2)[..., None] if cv2.GaussianBlur(a, (0, 0), 2).ndim == 2 else cv2.GaussianBlur(a, (0, 0), 2)
fill = np.where(wsum > 1e-3, blur / np.maximum(wsum, 1e-3), 0)
atlas[..., :3] = np.where(a > 0.004, rgb, fill).clip(0, 255).astype(np.uint8)
Image.fromarray(atlas, 'RGBA').save('out/sprites.webp', 'WEBP', quality=90, alpha_quality=100, method=6)
Image.fromarray(atlas, 'RGBA').save('out/sprites_preview.png')
json.dump(meta, open('out/sprites.json', 'w'))
import os
print('atlas', AW, AH, 'frames', len(meta), 'webp', os.path.getsize('out/sprites.webp'), 'bytes', round(time.time() - t0, 1), 's')
