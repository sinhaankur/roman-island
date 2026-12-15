# pack_assets.py: render every reusable clay model on its own as a transparent PNG (with a soft cast shadow)
import json, math, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shoot import shoot
from scene import Scene
import models as M
import arch as A

ROOT = '/home/claude/roman/pack/Roman-Clay-Assets'
only = sys.argv[1:]
LOG = []
def job(folder, name, build, **kw):
    if only and folder.split('/')[0] not in only: return
    d = f'{ROOT}/{folder}'; os.makedirs(d, exist_ok=True)
    if os.path.exists(f'{d}/{name}.png'): return
    try:
        size, sec = shoot(name, build, d, **kw); print(folder, name, size, sec, 's', flush=True)
    except Exception as e: print('FAILED', folder, name, e, flush=True)

def P(spec, yaw=0.35):
    return lambda sc: (sc.at((0, 0, 0), yaw=yaw).__enter__(), M.person(sc, spec))
def T(fn, yaw=0.0, pos=(0, 0, 0), scale=1.0, **k):
    return lambda sc: (sc.at(pos, yaw=yaw, scale=scale).__enter__(), fn(sc, **k))
PPL = dict(ppu=420)

# ---- featured: the five from the clay figures close-up, and Fidus
FEAT = [('philosopher-green-himation', dict(dress='himation', mantle='#7e9a5b', hair='#2a1f18', style='curly', beard=2, skin='#d6a078', pose='talk')),
        ('boy-white-tunic', dict(dress='tunic', tunic='#efe4cf', clavi='#6a2f6a', hair='#4a3a2e', style='short', skin='#e0b18c', pose='walk', phase=0.9)),
        ('woman-palla', dict(dress='dress', chiton='#e9dcc8', palla='#c98f74', hair='#5a3a28', style='bun', skin='#e0b18c')),
        ('senator-toga-scroll', dict(dress='toga', mantle='#5b84c4', hair='#4a3a2e', style='short', skin='#e0b18c', praetexta=True, stripes=True, attr='scroll')),
        ('old-philosopher-grey', dict(dress='himation', mantle='#8a8a86', chiton='#e6dcc8', hair='#8a8a86', style='bald', beard=2, skin='#d6a078', snub=True))]
for n, s in FEAT: job('characters/featured', n, P(s), **PPL)
job('characters/featured', 'fidus-dog', T(M.dog, yaw=0.85), **PPL)

# ---- Lucius: stand and a six-frame walk cycle
LUC = dict(dress='tunic', tunic='#efe4cf', clavi='#6a2f6a', hair='#4a3a2e', style='short', skin='#e0b18c')
job('characters/lucius', 'lucius-stand', P(LUC), **PPL)
for i in range(6): job('characters/lucius', f'lucius-walk-{i + 1}', P(dict(LUC, pose='walk', phase=i / 6 * 2 * math.pi)), **PPL)

# ---- citizens of Rome
FOLK = {
 'citizen-toga-gold': dict(dress='toga', mantle='#c9a45a', hair='#3a2a20', style='short', skin='#e0b18c'),
 'senator-toga-blue': dict(dress='toga', mantle='#7c8fa8', hair='#8a8a86', style='short', skin='#d6a078', praetexta=True, stripes=True),
 'greek-himation-blue': dict(dress='himation', mantle='#7c8fa8', hair='#1f1712', style='short', beard=1, skin='#c68b5e'),
 'greek-himation-gold': dict(dress='himation', mantle='#c9a45a', hair='#8a8a86', style='curly', beard=2, skin='#d6a078'),
 'worker-tunic-stripe': dict(dress='tunic', tunic='#d8c9ad', clavi='#a8352c', hair='#3a2a20', style='short', skin='#c68b5e'),
 'worker-tunic-blue': dict(dress='tunic', tunic='#8197ad', hair='#5a3a28', style='curly', skin='#e0b18c'),
 'woman-palla-rose': dict(dress='dress', chiton='#ece2d0', palla='#c98f74', hair='#5a3a28', style='bun', skin='#e0b18c'),
 'woman-palla-green': dict(dress='dress', chiton='#d9cfb8', palla='#6f8f6a', hair='#1f1712', style='bun', skin='#c68b5e'),
 'woman-palla-blue': dict(dress='dress', chiton='#efe6d6', palla='#5b84c4', hair='#8a5a38', style='bun', skin='#e8b894'),
 'water-carrier-jar': dict(dress='tunic', tunic='#7f9a57', hair='#2a1f18', style='curly', skin='#a8714a', attr='jar'),
 'vestal-virgin': dict(dress='dress', chiton='#f6f1e6', palla='#f3eee2', hair='#f3eee2', style='long', skin='#e8b894'),
 'woman-with-jar': dict(dress='dress', chiton='#d9cfb8', palla='#7f93a8', hair='#3a2a20', style='bun', skin='#c68b5e', attr='jar'),
 'friend-with-cup': dict(dress='tunic', tunic='#8197ad', hair='#3a2a20', style='short', skin='#c68b5e', attr='cup'),
 'elder-with-scroll': dict(dress='himation', mantle='#6f8a4e', chiton='#e6dcc8', hair='#8a8a86', style='short', beard=2, skin='#e0b18c', attr='scroll'),
}
for n, s in FOLK.items():
    job('characters/citizens', n, P(s), **PPL)
    job('characters/citizens', n + '-walk', P(dict(s, pose='walk', phase=0.9)), **PPL)

# ---- soldiers
for n, s in {'legionary': {}, 'legionary-centurion': {'crest': True}, 'legionary-purple-shield': {'shield': '#70407e'}, 'legionary-purple-centurion': {'shield': '#70407e', 'crest': True}}.items():
    job('characters/soldiers', n, (lambda s=s: (lambda sc: (sc.at((0, 0, 0), yaw=0.35).__enter__(), M.legionary(sc, dict(s, phase=0.9)))))(), **PPL)

# ---- animals
job('animals', 'dog-stand', T(M.dog, yaw=0.85), **PPL)
job('animals', 'dog-sleeping', T(M.dog, yaw=0.85, sleeping=True), **PPL)
for i in range(4): job('animals', f'dog-walk-{i + 1}', T(M.dog, yaw=0.85, phase=i / 4 * 2 * math.pi), **PPL)
job('animals', 'goose', T(M.goose, yaw=0.7), **PPL)
job('animals', 'owl', T(M.owl, yaw=0.5), **PPL)
job('animals', 'cat', T(M.cat, yaw=0.7), **PPL)
job('animals', 'horse', T(M.horse, yaw=0.95), ppu=300)
job('animals', 'dolphin', lambda sc: (sc.at((0, 0.12, 0), yaw=math.pi / 2 - 0.2, pitch=-0.25).__enter__(), M.dolphin(sc)), ppu=300, shadow=False)
for i, f in enumerate((0.95, 0.35, -0.35, 0.3)):
    job('animals', f'bird-flap-{i + 1}', lambda sc, f=f: (sc.at((0, 0.25, 0), yaw=0.35).__enter__(), M.bird(sc, f)), ppu=420, shadow=False)
    job('animals', f'gull-flap-{i + 1}', lambda sc, f=f: (sc.at((0, 0.25, 0), yaw=0.35).__enter__(), M.bird(sc, f, col='#f2f0ea', wing='#e2e1dc', belly='#ffffff')), ppu=420, shadow=False)
job('animals', 'pigeon', T(M.pigeon, yaw=0.35), **PPL)
job('animals', 'pigeon-pecking', T(M.pigeon, yaw=0.35, peck=True), **PPL)

# ---- the Garden of Epicurus kit
G = dict(ppu=300)
job('garden', 'house-tiled-roof', T(M.house, w=2.2, d=1.4, h=1.2, door_x=-0.4), **G)
job('garden', 'pergola-with-vines', T(M.pergola, w=1.5, d=0.9), **G)
job('garden', 'cypress', T(M.cypress, h=2.1), **G)
for sd in (1, 2, 3, 4): job('garden', f'olive-tree-{sd}', T(M.olive, scale=1.15, seed=sd), **G)
job('garden', 'potted-shrub', T(M.potted), **G)
job('garden', 'vegetable-bed-cabbage', T(M.bed, w=1.1, d=0.6, plant='cabbage'), **G)
job('garden', 'vegetable-bed-leek', T(M.bed, w=1.1, d=0.6, plant='leek'), **G)
job('garden', 'table-with-meal', T(M.table_with_meal), **G)
job('garden', 'amphora-terracotta', T(M.amphora), **G)
job('garden', 'amphora-dark', T(M.amphora, col='#b8693f'), **G)
job('garden', 'garden-pool', T(M.pool, r=0.48), **G)
job('garden', 'wall-straight', lambda sc: M.wall_run(sc, (-1.2, 0), (1.2, 0)), **G)
job('garden', 'wall-corner', lambda sc: (M.wall_run(sc, (-1.2, 0), (1.2, 0)), M.wall_run(sc, (-1.2, 0), (-1.2, 2.0))), **G)
def gate(sc):
    M.wall_run(sc, (-1.6, 0), (-0.55, 0)); M.wall_run(sc, (0.55, 0), (1.6, 0))
    for x in (-0.55, 0.55):
        with sc.group(k=0.01): sc.box((x, 0.5, 0), (0.15, 0.5, 0.15), '#e9dcc0', rr=0.03); sc.box((x, 1.02, 0), (0.19, 0.04, 0.19), '#f5ecd8', rr=0.02)
    with sc.group(): sc.box((0, 1.12, 0), (0.72, 0.06, 0.08), '#f5ecd8', rr=0.02)
    with sc.group(): sc.box((0, 1.12, 0.08), (0.5, 0.035, 0.02), '#5a4630', rr=0.01)
job('garden', 'garden-gate', gate, **G)
def road(sc):
    with sc.group(): sc.box((0, 0.0, 0), (1.6, 0.03, 0.4), '#bfae8a', rr=0.03)
    with sc.group():
        for i in range(7):
            for j in (-1, 0, 1): sc.box((-1.42 + i * 0.47 + (0.12 if j == 0 else 0), 0.028, j * 0.26), (0.21, 0.012, 0.11), '#d2c3a0' if (i + j) % 2 else '#c4b28c', rr=0.03)
job('garden', 'paved-road-tile', road, **G)
def island(sc):
    with sc.group(k=0.0):
        sc.box((0, -0.55, 0), (1.6, 0.55, 1.6), '#a8794f', rr=0.3)
        for y, c in ((-0.2, '#96693f'), (-0.46, '#b88a5c'), (-0.74, '#8a5f3a'), (-0.95, '#7a5234')): sc.box((0, y, 0), (1.85, 0.06, 1.85), c, rr=0.0, op=2, k=0.03)
    with sc.group(): sc.box((0, -0.02, 0), (1.62, 0.04, 1.62), '#cdb98c', rr=0.05)
job('garden', 'island-base-square', island, ppu=260, shadow=False)

# ---- Roman buildings and city props
B = dict(ppu=220, maxpx=2400, grid=160)
job('buildings', 'temple-podium-corinthian', T(A.podium_temple), **B)
job('buildings', 'temple-round', T(A.round_temple), **B)
job('buildings', 'curia-senate-house', T(A.curia), **B)
job('buildings', 'rostra-speakers-platform', T(A.rostra), **B)
job('buildings', 'basilica', T(A.basilica, w=4, d=1.6), **B)
job('buildings', 'arch-single', T(A.arch), **B)
job('buildings', 'arch-triple-with-chariot', T(A.arch, three=True), **B)
job('buildings', 'insula-apartment-3-floors', T(A.insula, seed=0), **B)
job('buildings', 'insula-apartment-4-floors', T(A.insula, w=1.4, floors=4, seed=1), **B)
job('buildings', 'domus-house', T(A.domus, seed=2), **B)
job('buildings', 'villa-with-garden', T(A.villa, seed=1), **B)
job('buildings', 'colosseum', T(A.colosseum), ppu=160, maxpx=2400, grid=192)
job('buildings', 'pantheon', T(A.pantheon), **B)
job('buildings', 'stoa', T(A.stoa, L=3), **B)
job('buildings', 'stoa-painted', T(A.stoa, L=3, painted=True), **B)
job('buildings', 'theatre', T(A.theatre), **B)
job('buildings', 'portico-square', T(A.portico_square), ppu=180, maxpx=2400, grid=160)
job('buildings', 'circus-maximus', T(A.circus, L=8.0), ppu=110, maxpx=2600, grid=192)
job('buildings', 'aqueduct', lambda sc: A.aqueduct(sc, (-1.8, 0), (1.8, 0)), **B)
job('buildings', 'city-wall-with-tower', lambda sc: (A.wall_seg(sc, (-2.2, 0), (0.0, 0)), A.tower(sc, 0.25, 0)), **B)
job('buildings', 'hut-of-romulus', T(A.hut), **B)
job('buildings', 'market-stalls', T(A.stalls), **B)
job('buildings', 'statue-on-column', T(A.statue_on_column), **B)
job('buildings', 'equestrian-statue', T(A.equestrian), **B)
job('buildings', 'amphora-stack', T(A.amph_stack), **B)
job('buildings', 'boat-with-sail', T(A.boat, yaw=-0.5), **B)
N = dict(ppu=260)
job('nature', 'umbrella-pine', T(A.pine), **N)
job('nature', 'round-tree', T(A.tree), **N)
job('nature', 'round-tree-2', T(A.tree, seed=3), **N)
job('nature', 'olive-tree-small', T(A.olive_tree), **N)
job('nature', 'cypress-slim', T(A.cypress_t), **N)
job('nature', 'bush', T(A.bush), **N)
job('nature', 'flower-bed', lambda sc: A.flowers(sc, 1.0, 0.6), **N)
job('nature', 'lawn-patch', lambda sc: A.lawn(sc, 1.2, 0.9), **N)

# ---- philosophers, standing and talking
src = open('/home/claude/roman/src/minds.js', encoding='utf-8').read()
MINDS = json.loads(re.search(r'const MINDS = (\{.*?\});\n', src, re.S).group(1))
PONLY = json.loads(re.search(r'const PERSONA_ONLY = (\{.*?\});', src, re.S).group(1))
import importlib.util
spec = None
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
for mid, m in list(MINDS.items()) + [(k, {'p': v}) for k, v in PONLY.items()]:
    s = spec_of(mid, m['p']); nm = mid.replace('_', '-')
    job('characters/philosophers', nm + '-stand', P(dict(s, pose='stand')), **PPL)
    job('characters/philosophers', nm + '-talk', P(dict(s, pose='talk')), **PPL)
print('done', flush=True)
