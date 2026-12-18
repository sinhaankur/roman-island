# build_hortus.py: Lucius' home, the garden diorama, on the same engine as Roma (project/Hortus.dc.html)
import json, math, re, os, numpy as np
SRC = '/home/claude/roman/src/'; WEB = '/home/claude/roman/assets/web_hortus/'
meta = json.load(open(WEB + 'hortus-meta.json')); nav = np.load(WEB + 'nav.npy'); NC, NCELL, NX0, NZ0 = meta['nav']['n'], meta['nav']['cell'], meta['nav']['x0'], meta['nav']['z0']
def walk_near(x, z, rmax=1.5):
    i0, j0 = int((x - NX0) / NCELL), int((z - NZ0) / NCELL); best = None
    for r in range(0, int(rmax / NCELL)):
        for dj in range(-r, r + 1):
            for di in range(-r, r + 1):
                if max(abs(di), abs(dj)) != r: continue
                i, j = i0 + di, j0 + dj
                if 0 <= i < NC and 0 <= j < NC and nav[j, i] < 255:
                    d = math.hypot(di, dj)
                    if best is None or d < best[0]: best = (d, NX0 + (i + 0.5) * NCELL, NZ0 + (j + 0.5) * NCELL, nav[j, i] / 100 - 0.5)
        if best: return [round(best[1], 2), round(best[3], 2), round(best[2], 2)]
    return [x, 0.04, z]
W = walk_near
YEAR = -55
def P(id, name, short, role, spr, x, z, greet, hello, w, k, l, m, look):
    return dict(id=id, name=name, short=short, role=role, greet=greet, years='at home, 55 BCE', look=look, w=w, k=k, l=l, m=m, spot=W(x, z), y0=-100, y1=0, go=YEAR, where='home', spr=spr, hello=hello)
ROME = [
 P('tutor', 'Diodotus, the Greek tutor', 'Diodotus', 'Stoic tutor who lives with the family', 'epicurus', -1.35, -0.95, 'Ah, Lucius. Sit. A letter-carrier must know what the letters argue about.', ['Χαῖρε, Λεύκιε!', 'Hello, Lucius, in Greek.'],
   'One living cosmos, run by reason, the logos, like a great animal.', 'Test every impression before you assent to it.', 'Live by virtue; it is the only true good.', 'Teaches by questions, the way Socrates did.', 'Cicero had a blind Stoic tutor called Diodotus living in his house; ours is modelled on him.'),
 P('mother', 'Cornelia, your mother', 'Mother', 'runs the household', 'hypatia', 0.55, -0.05, 'Lucius! Wash your feet before you walk on my floors.', ['Salve, mi fili.', 'Hello, my son.'],
   'The gods are everywhere: in the hearth, the door, the field and the storeroom.', 'From the ancestors. What they did, we do.', 'Duty to the gods, the family and Rome.', 'Keeps the household gods and the family accounts.', 'A Roman matron: keys to the storeroom on her belt.'),
 P('uncle', 'Uncle Gaius', 'Uncle', "clerk to a senator", 'hermarchus', -0.3, 0.3, 'Ave, Luci! Rome is run by men who can read and argue. Be one of them.', ['Ave, Luci!', 'Greetings, Lucius!'],
   'Greek theories are fine, but Rome was built by doing, not by talking.', 'By experience, and by reading the laws.', 'Serve the republic, keep your word, look after the family.', 'Sends Lucius out with letters every morning.', 'Ink on his fingers, a tablet under his arm.'),
 P('neighbour', 'Philon, the dog-philosopher', 'Philon', 'a Cynic who sleeps in a jar', 'zeno_sidon', 2.2, 2.62, 'Woof. That is a Cynic greeting. Your dog understands it.', ['Κύων εἰμί.', 'I am a dog. Diogenes said it.'],
   'Nature is enough. Cities, money and fashions are inventions.', 'By living it. Arguments are cheap.', 'Want little, fear nothing, say what is true.', 'Teaches by shocking people.', 'Barefoot, a staff and a bag. Nothing else.'),
]
LETTERS = [
 dict(id='h1', to='tutor', y0=-100, y1=0, go=YEAR, title='The four schools', **{'from': 'From Uncle Gaius'}, fromShort='Uncle Gaius', where='the pergola',
      text='Diodotus: teach the boy the four schools before he starts carrying letters for Cicero. He should know what he is delivering.',
      reply='Four schools argue in Athens. The Academy doubts and weighs. The Stoa says virtue is the only good. The Garden of Epicurus seeks calm pleasure among friends. The Lyceum of Aristotle studies everything that exists.',
      plain='Know the four schools before you judge any of them.', clue='The old Greek reads in the shade of the vine pergola.',
      q='Which school says a calm, simple pleasure among friends is the goal of life?', choices=[dict(t='The Stoics', ok=0, r='No: for the Stoics virtue is the only good. Pleasure is neither good nor bad.'), dict(t='The Epicureans', ok=1, r='Yes. Epicurus meant freedom from pain and fear, not feasting.'), dict(t='The Academy', ok=0, r='The Academy weighs arguments and suspends judgement. It has no one goal like that.')]),
 dict(id='h2', to='neighbour', y0=-100, y1=0, go=YEAR, title='The dog philosopher', **{'from': 'From your mother'}, fromShort='Mother', where='the road outside',
      text='Ask our neighbour, politely, to stop sleeping in the big storage jar by our gate. The guests are talking.',
      reply='Diogenes lived in a jar in Athens and so do I. A dog needs no house, no shame and no money. Your Fidus is more of a philosopher than any senator.',
      plain='Live simply: most of what we want, we do not need.', clue='He sleeps in a big jar out on the road.',
      q="Why were the Cynics called 'dogs'?", choices=[dict(t='They kept packs of dogs.', ok=0, r='No. Diogenes did not need even a dog.'), dict(t='They lived simply and without shame, in the open, like dogs.', ok=1, r='Yes. Kyon, dog in Greek, gave them their name.')]),
 dict(id='h3', to='mother', y0=-100, y1=0, go=YEAR, title='The household gods', **{'from': 'From the household slaves'}, fromShort='the household', where='the house door',
      text='Domina: the wine and cakes for the Lares are ready. It is the Kalends, the first day of the month.',
      reply='Every Roman home has its Lares and the Genius of the family. We give them wine and cakes at the little shrine by the hearth. The philosophers argue; the family keeps faith.',
      plain='Romans kept their household gods, whatever the philosophers said.', clue='She is by the house door, near the hearth.',
      q='Where did a Roman family honour its household gods?', choices=[dict(t='At the little shrine in the home, the lararium.', ok=1, r='Yes. Many survive at Pompeii, painted with snakes and dancing Lares.'), dict(t='Only in the great temples of the Forum.', ok=0, r='Those were the gods of the city. The home had its own.')]),
]
OPENING = ['Home, on the Caelian hill. Mother is at the door, Uncle Gaius at the table.', 'Old Diodotus says a boy who carries letters should know what they argue about.', 'Letters for the house wait with the messenger at the gate.', 'Everything starts here. The gate leads to Rome, the painted map to the whole world, and the scroll chest holds every school of philosophy.']
SIGNS = [dict(p=[1.05, 2.42], to=[-1.0, 2.6], la='DOMVS LVCII', en="Lucius' home")]
TALK = [(-100, 0, 'Did you feed Fidus?', 'Twice. He says no.'), (-100, 0, 'The figs are ripe.', 'Mother is counting them.'), (-100, 0, 'Is the old Greek asleep again?', 'He calls it thinking.'), (-100, 0, 'Uncle has a letter from Cicero.', 'He will read it to us all at dinner.')]
SOUND = dict(lyre=None, fires=[[0.95, 0.6, -0.62]], river=[[1.55, 0.75], [1.56, 0.76]], forum=[-0.25, -0.35], market=[2.0, 2.6])
SPOT = dict(lyre=W(1.95, 1.25), start=W(0.1, 2.75), courier=W(-0.95, 2.7), hubs=[[0.1, 0.5], [-1.2, -0.7], [1.9, 2.6], [-2.2, 2.6]], pigeons=[0.9, 1.3], geese=[W(-2.2, 1.0)], horse=W(2.8, 2.7))
def H(id, name, when, text, x, z, y=0.0, r=0.9): return dict(id=id, name=name, when=when, text=text, p=[x, y, z], y0=None, y1=None, r=r)
HOT = [H('table', 'The table under the vine', 'Dinner, the cena', 'Romans of this class ate the main meal in the afternoon, often lying on couches. Bread, olives, eggs, figs and watered wine.', -0.25, -0.35),
       H('pergola', 'The vine pergola', 'Shade and grapes', 'A trellis of grapes for shade in summer. Old Diodotus likes to read here.', -1.55, -1.25),
       H('beds', 'The kitchen garden', 'Cabbage and leeks', 'Cato the Elder praised cabbage as a cure for almost everything. Every house grew its own vegetables.', -1.7, 0.95),
       H('pool', 'The garden pool', 'Rainwater', 'Rain from the roof was collected and kept. The pool cools the garden on hot days.', 1.55, 0.75),
       H('house', 'The house', 'With a little shrine inside', 'Inside, by the hearth, is the lararium: the shrine of the household gods.', 0.95, -0.7),
       H('herm', 'A herm by the gate', 'A guardian of the garden', 'A stone pillar with a carved head. Herms stood at gates and crossroads for luck.', -1.05, 1.9),
       dict(H('gate', 'The garden gate', 'Out into Rome', 'The lane outside runs down the Caelian hill to the Forum. Letters, people and philosophers wait in the city.', -0.35, 2.95, r=0.8), href='Roma.dc.html', goText='Walk out into Rome', goto=dict(view='diorama')),
       dict(H('map', 'The painted map', 'The whole Roman world', 'Uncle Gaius painted the empire on the wall: every road, sea and province. Step into it and walk the world in 3D, from Britain to Egypt.', 1.75, -0.2, r=0.8), href='Roma.dc.html', goText='Open the 3D world', goto=dict(view='planet')),
       dict(H('scrolls', "Diodotus' scroll chest", 'Every era, school and thinker', 'The old tutor keeps a scroll for every school of philosophy: what it teaches, who taught it, and the arguments.', -0.95, -1.55, r=0.8), go='codex', goText='Open the scroll chest'),
       dict(H('shelf', 'The workshop shelf', 'How this world was made', 'Sketches, colours and research for this whole world: the island of thinkers, the story, the palette and the kit.', 0.15, -1.35, r=0.8), go='boards', goText='See how it was made')]
WORLD = dict(key='hortus.v1', year=YEAR, era=[[-753, 529, 'III', "Lucius' home", "Lucius' home on the Caelian hill, 55 BCE. A house with a garden courtyard."]], nfolk=2, folkv=['tunA', 'womB'], folkR=1.2, wanderR=1.8, flocks=1, birdR=2.6, npig=4,
             zdiv=3.5, zmin=92, zmax=175, speed=1.6, view='diorama', titleY=0.56, goalCourier='Meet the messenger at the garden gate.', walkCourier='Walking to the garden gate.', sky=['#d7e7e2', '#8dbdb8', '#5a8f8d'],
             folkSay=[['The bread is in the oven.', -100, 0], ['Mind the cabbages, young master.', -100, 0], ['The master wants his wax tablets.', -100, 0]])
assets = json.load(open(SRC + 'roma/assets.json'))
spr_meta = open(assets['sprites_json']).read().strip()
_sm = json.loads(spr_meta); [_sm[_k].extend(_v) for _k, _v in json.load(open('/home/claude/roman/src/roma/lamp_anchor.json')).items() if _k in _sm]; spr_meta = json.dumps(_sm, separators=(',', ':'))
DOT = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII='
data = 'const WORLD = ' + json.dumps(WORLD, ensure_ascii=False) + ';\nconst META = ' + json.dumps(meta, separators=(',', ':')) + ';\nconst ROME = ' + json.dumps(ROME, ensure_ascii=False) + ';\nconst LETTERS = ' + json.dumps(LETTERS, ensure_ascii=False) + ';\nconst SPOT = ' + json.dumps(SPOT) + ';\nconst HOT = ' + json.dumps(HOT, ensure_ascii=False) + ';\n'
data += 'const CODEX = ' + open(SRC + 'roma/codex.json', encoding='utf-8').read() + ';\nconst DEBATES = ' + open(SRC + 'roma/debates.json', encoding='utf-8').read() + ';\n'
data += 'const OPENING = ' + json.dumps(OPENING) + ';\nconst SIGNS = ' + json.dumps(SIGNS) + ';\nconst TALK = ' + json.dumps(TALK, ensure_ascii=False) + ';\nconst SOUND = ' + json.dumps(SOUND) + ';\n'
data += 'const SPR = ' + spr_meta + ';\nconst SPRITE_URL = ' + json.dumps(assets['sprites']) + ';\nconst ASSET = ' + json.dumps(dict(plate='/_blob/db891b553017813b414dec932b606ff2', depth='/_blob/50d8d9ca7effcfa85ce18c97719ba1ce', later=None, laterDepth=None)) + ';\n'
js = open(SRC + 'roma/roma.js', encoding='utf-8').read()
js = js.replace("state = { view: 'planet',", "state = { view: WD.view || 'planet',", 1)
js = js.replace("view: s.view === 'diorama' ? 'diorama' : 'planet' }", "view: WD.view || (s.view === 'diorama' ? 'diorama' : 'planet') }", 1)
open(SRC + 'roma/data_domus.js', 'w', encoding='utf-8').write(data)
script = data + js
assert '</script' not in script
mk = open(SRC + 'roma/markup.html', encoding='utf-8').read()
_tb = '<div style="display: flex; flex-direction: column; align-items: center; gap: 10px; pointer-events: auto">'
if _tb in mk:  # the old two-button title; the cover title has one button already
    i = mk.index(_tb); j = mk.index('</div>\n</div>', i) + len('</div>\n</div>')
    mk = mk[:i] + '<button class="ro-begin" type="button" onClick="{{ beginDiorama }}" style="pointer-events: auto">Begin</button>' + mk[j:]
mk = mk.replace('<span class="ro-title">ROMA</span>\n<span style="font-family: var(--font-hand); font-size: 24px; color: var(--ink); text-shadow: 0 1px 0 rgba(255,250,243,0.8)">Seven hundred years of ideas, and someone has to carry the letters.</span>',
                '<span class="ro-title" style="font-size: clamp(44px, 12vw, 76px)">DOMVS</span>\n<span style="font-family: var(--font-hand); font-size: 24px; color: var(--ink); text-shadow: 0 1px 0 rgba(255,250,243,0.8)">Lucius’ home, 55 BCE. Every story starts here.</span>')
mk = mk.replace('<span class="ro-title" style="font-size: 54px">ROMA</span>', '<span class="ro-title" style="font-size: 54px">DOMVS</span>').replace('Building Rome', 'Building the house')
mk = mk.replace('onClick="{{ openTime }}" aria-label="Open the timeline"', 'onClick="{{ openHelp }}" aria-label="How to play"')
# the globe button makes no sense in a single garden
mk = re.sub(r'<button class="ro-ic" type="button" onClick="\{\{ toggleView \}\}".*?</button>\n', '', mk, flags=re.S)
b = open(SRC + 'roma/build_roma.py', encoding='utf-8').read(); helmet = b[b.index('<helmet>'):b.index('</helmet>') + len('</helmet>')]
props = {"$preview": {"width": 390, "height": 844}}
html = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Domus: Lucius’ home, a clay diorama</title>\n<script src="./support.js"></script>\n<link rel="stylesheet" href="ds/world/tokens.css">\n<link rel="stylesheet" href="ds/world/components/bundle.css">\n</head>\n<body>\n<x-dc>\n' + helmet + '\n' + mk.strip('\n') + "\n</x-dc>\n<script type=\"text/x-dc\" data-dc-script data-props='" + json.dumps(props, separators=(',', ':')) + "'>\n" + script.strip('\n') + '\n</script>\n</body>\n</html>\n'
html = html.replace('<div ref="{{ setHost }}" style="position: absolute; inset: 0; overflow: hidden">', '<div ref="{{ setHost }}" style="position: absolute; inset: 0; overflow: hidden; top: -1px">', 1)  # the person's own edit on this board
open('/home/claude/roman/project/Hortus.dc.html', 'w', encoding='utf-8').write(html)
print('Hortus.dc.html', len(html.encode()), [p['spot'] for p in ROME], SPOT['start'], SPOT['courier'])
