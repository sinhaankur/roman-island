import os
# build_roma.py: assemble the Roma board (project/Roma.dc.html) from the game code, the city metadata and the people.
import json, re, math, os, numpy as np
SRC = '/home/claude/roman/src/'; WEB = '/home/claude/roman/assets/web/'
HERE3D = '/home/claude/roman/assets/web3d/'
meta = json.load(open(WEB + 'rome-meta.json'))
nav = np.load(WEB + 'nav.npy'); N, CELL, X0, Z0 = meta['nav']['n'], meta['nav']['cell'], meta['nav']['x0'], meta['nav']['z0']
def walk_near(x, z, rmax=3.0):
    i0, j0 = int((x - X0) / CELL), int((z - Z0) / CELL)
    for r in range(0, int(rmax / CELL)):
        best = None
        for dj in range(-r, r + 1):
            for di in range(-r, r + 1):
                if max(abs(di), abs(dj)) != r: continue
                i, j = i0 + di, j0 + dj
                if 0 <= i < N and 0 <= j < N and nav[j, i] < 255:
                    d = math.hypot(di, dj)
                    if best is None or d < best[0]: best = (d, X0 + (i + 0.5) * CELL, Z0 + (j + 0.5) * CELL, nav[j, i] / 100 - 0.5)
        if best: return [round(best[1], 2), round(float(best[3]), 2), round(best[2], 2)]
    raise SystemExit('no walkable cell near %s %s' % (x, z))

src = open(SRC + 'minds.js', encoding='utf-8').read()
MINDS = json.loads(re.search(r'const MINDS = (\{.*?\});\n', src, re.S).group(1))
mp = open(SRC + 'map.js', encoding='utf-8').read()
body = mp[mp.index('const PEOPLE = ['):mp.index('const PP = {}')]
PEOPLE = {}
for line in body.split('\n'):
    m = re.match(r"\s*\{ id: '(\w+)', name: '([^']+)', short: '([^']+)'", line)
    if not m: continue
    role = re.search(r'role: ("(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')', line).group(1); greet = re.search(r'greet: ("(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')', line).group(1)
    un = lambda s: json.loads(s) if s[0] == '"' else s[1:-1].replace("\\'", "'")
    PEOPLE[m.group(1)] = dict(name=m.group(2), short=m.group(3), role=un(role), greet=un(greet))

# who is in Rome, when, and where they stand: (id, first year, last year, year to jump to, x, z, where, fixed height or None)
ROMANS = [('carneades', -156, -154, -155, -1.0, -0.9, 'the Comitium, by the Senate house', None), ('panaetius', -144, -129, -140, -1.3, 7.5, "the Palatine, at Scipio's house", None),
          ('cicero', -80, -43, -50, -2.9, 0.0, 'the Rostra in the Forum', 0.65), ('lucretius', -60, -55, -57, -12.6, -1.4, 'a garden on the Campus Martius', None),
          ('seneca', 49, 65, 60, 0.9, 6.6, 'the Palatine', None), ('epictetus', 68, 93, 85, -9.9, -4.3, 'the Campus Martius', None),
          ('hadrian', 126, 138, 130, -8.6, -12.3, 'the Pantheon', None), ('marcus', 161, 180, 170, 2.2, 5.9, 'the Palatine palace', None),
          ('plotinus', 244, 270, 260, 7.6, 10.4, 'a house on the Caelian', None), ('boethius', 505, 523, 510, -2.0, -1.6, 'the Senate house', None)]
HAD = dict(w='The ordered cosmos most educated Romans shared: earth at the centre, wrapped in turning heavens that seemed divine.', k='By going and looking. He travelled to nearly every province, and argued with his architects over plans.',
           l='Keep the peace at the borders, see the empire for yourself, and build things that last.', m='He compared what he saw on the road with what Greek books said, and loved Athens above all.', look='Bearded in the Greek fashion, the first emperor to wear a full beard.')
ROME = []
for (pid, y0, y1, go, x, z, where, fy) in ROMANS:
    P = PEOPLE[pid]; M = MINDS.get(pid, {}); s = walk_near(x, z)
    if fy is not None: s = [x, fy, z]
    yrs = (lambda b, d: ('%s–%s' % ((str(-b) + ' BCE') if b < 0 else str(b) + ' CE', (str(-d) + ' BCE') if d < 0 else str(d) + ' CE')))(M['b'], M['d']) if M else '76–138 CE'
    nm = M.get('n', P['name']) if pid != 'hadrian' else 'Hadrian'
    ROME.append(dict(id=pid, name=nm, short=P['short'], role=P['role'], greet=P['greet'], years=yrs, look=M.get('look', HAD['look']), w=M.get('w', HAD['w']), k=M.get('k', HAD['k']), l=M.get('l', HAD['l']), m=M.get('m', HAD['m']), spot=s, y0=y0, y1=y1, go=go, where=where))

LETTERS = [
    dict(id='l1', to='carneades', y0=-156, y1=-154, go=-155, from_='From the Senate house, 155 BCE', fromShort='the Senate', where='the Comitium',
         text='The Senate will hear the envoys from Athens tomorrow. Cato asks that their business be settled quickly, before the young men are charmed by Greek arguments.',
         reply='Yesterday I argued that justice is the foundation of every state. Today I argued that Rome grew great by taking what belonged to others. If the Senate wants my opinion, it must weigh both speeches itself.', plain='Hear the best case on each side before you decide.'),
    dict(id='l2', to='panaetius', y0=-144, y1=-129, go=-140, from_='From Scipio Aemilianus', fromShort='Scipio', where="the Palatine, at Scipio's house",
         text='Come and dine with us tomorrow. Laelius wants to hear again how a statesman can be a Stoic without first becoming a perfect sage.',
         reply='Tell Scipio that almost no one is a sage. Each of us plays a part: the nature all humans share, our own talents, our place in life and what we choose. Do your own part well, and that is duty.', plain='Do well the part that is yours.'),
    dict(id='l3', to='cicero', y0=-68, y1=-43, go=-50, from_='From Atticus, in Athens', fromShort='Atticus', where='the Rostra in the Forum',
         text='I have found two marble statues for the "Academy" in your villa. And tell me honestly: will you ever leave the courts and politics for philosophy?',
         reply='Philosophy is my comfort, and I write it in Latin so Romans can read it. But a good man serves the republic while it needs him. I hear every school and keep the view that seems most probable.', plain='Serve your city, and hold your views as probable, not certain.'),
    dict(id='l4', to='lucretius', y0=-60, y1=-55, go=-57, from_='From Gaius Memmius', fromShort='Memmius', where='a garden on the Campus Martius',
         text='How is the poem going? You promised it would free me from fear of the gods and of death. I am still waiting to be free.',
         reply='Nothing comes from nothing, and everything is atoms moving through empty space. The gods live untroubled and do not meddle with us. When we die we feel nothing, so there is nothing to fear.', plain='Understand how nature works and fear loses its grip.'),
    dict(id='l5', to='seneca', y0=49, y1=65, go=60, from_='From Lucilius, in Sicily', fromShort='Lucilius', where='the Palatine',
         text='I look after the emperor\'s affairs here, always busy and always short of time. How do you find time for philosophy, serving the emperor as you do?',
         reply='Time is the only thing that is truly ours, and we let everyone take it from us. Keep hold of every hour. Each evening I go over my day and ask what I did well and what badly.', plain='Guard your time; life is long enough if you use it well.'),
    dict(id='l6', to='epictetus', y0=68, y1=93, go=85, from_='From Musonius Rufus', fromShort='Musonius', where='the Campus Martius',
         text='Word from the palace: the emperor is angry with philosophers again. Some of us may be sent away from Rome.',
         reply='Whether the emperor exiles me is not up to me. How I answer him is. I care only for what is in my power, and then nothing he does can harm the part of me that matters.', plain='Some things are up to you and some are not. Care for the first.'),
    dict(id='l7', to='hadrian', y0=126, y1=138, go=130, from_='From the builders of the Pantheon', fromShort='the builders', where='the Pantheon',
         text='The great dome is finished. The concrete has set, the bronze doors are hung, and the eye at the top is open to the sky.',
         reply='Good. A sphere as wide as the room is tall would fit exactly inside it, like the heavens around the earth. Every god, and every people of the empire, can stand under one roof.', plain='The dome is a model of the cosmos everyone argued about.'),
    dict(id='l8', to='marcus', y0=161, y1=180, go=170, from_='From Fronto, your old teacher', fromShort='Fronto', where='the Palatine palace',
         text='You write to me less about speeches and more about philosophy. Has Stoicism stolen my best student?',
         reply='Each morning I tell myself I will meet people who are rude, ungrateful and dishonest. They cannot harm my mind unless I let them. I was made to work with others, so I do my work.', plain='Expect trouble, stay kind and do your job.'),
    dict(id='l9', to='plotinus', y0=244, y1=270, go=260, from_='From Porphyry, your student', fromShort='Porphyry', where='a house on the Caelian',
         text='I have copied out your new treatise and corrected the spelling. You never read your own work twice, so I did it for you.',
         reply='Everything flows from a single source, the One, as light flows from the sun: first mind, then soul, then the world of bodies. To find it, turn inward and cut away what is not you.', plain='Look inward to find the source of everything good.'),
    dict(id='l10', to='boethius', y0=505, y1=523, go=510, from_="From King Theodoric's court at Ravenna", fromShort='the court', where='the Senate house',
         text='The king asks for a water clock and a sundial to send to the king of the Burgundians, and trusts your learning to make them.',
         reply='I will see to the clocks. My real work is putting all of Plato and Aristotle into Latin before Greek is forgotten in the West. Fortune gives and takes away; only what is inside us cannot be taken.', plain='Tie your happiness to what fortune cannot take.'),
]
for L in LETTERS: L['from'] = L.pop('from_')
CLUES = {'carneades': 'The Greek who argues both sides is somewhere near the Senate house.', 'panaetius': "Scipio's friend from Rhodes is a guest up on the Palatine hill.",
         'cicero': 'He is never far from a crowd. Listen for the loudest voice in the Forum.', 'lucretius': 'The poet works where it is quiet, among the gardens of the Campus Martius.',
         'seneca': "The emperor's adviser lives up on the Palatine.", 'epictetus': 'The teacher with the bad leg holds his classes out on the Campus Martius.',
         'hadrian': 'The emperor has gone to look at his new dome.', 'marcus': 'The emperor is home on the Palatine, between wars.',
         'plotinus': 'He teaches in a house on the Caelian hill, east of the Circus.', 'boethius': 'The senator will be at the Senate house.'}
for L in LETTERS: L['clue'] = CLUES[L['to']]
HELLO = {'carneades': ['\u03a7\u03b1\u1fd6\u03c1\u03b5!', 'Greetings, in Greek.'], 'panaetius': ['\u03a7\u03b1\u1fd6\u03c1\u03b5!', 'Greetings, in Greek.'],
         'cicero': ['O tempora, o mores!', 'Oh, the times! Oh, the customs! He said it against Catiline.'], 'lucretius': ['Nil posse creari de nilo.', 'Nothing can be made from nothing.'],
         'seneca': ['Vindica te tibi.', 'Claim yourself for yourself. The first line of his letters.'], 'epictetus': ['\u03a7\u03b1\u1fd6\u03c1\u03b5!', 'Greetings, in Greek. He taught in Greek.'],
         'hadrian': ['Animula vagula blandula.', 'Little soul, wandering, charming. From his last poem.'], 'marcus': ['\u03a7\u03b1\u1fd6\u03c1\u03b5!', 'Greetings. He wrote his notebooks in Greek.'],
         'plotinus': ['\u03a7\u03b1\u1fd6\u03c1\u03b5!', 'Greetings, in Greek.'], 'boethius': ['Salve!', 'Hello. He wrote in Latin and read Greek.']}
for p in ROME: p['hello'] = HELLO[p['id']]
STORY = {  # a title for each little story, and the question the philosopher asks at the end
 'carneades': ('Both sides of justice', 'If I argue both sides equally well, what should you do?', [('Pick the side I liked first.', 0, 'Then habit chose for you, not reason.'), ('Weigh both, and hold the more persuasive one loosely.', 1, 'Yes. Act on what is persuasive, and stay ready to change your mind.')]),
 'panaetius': ('Dinner with Scipio', 'A soldier, a farmer and a senator. Do they have the same duties?', [('Exactly the same.', 0, 'Only in part. A senator who ploughs and a farmer who gives speeches both play badly.'), ('Some shared by everyone, some that fit their own part.', 1, 'Yes. Play your own part well, and you do your duty.')]),
 'cicero': ('Statues for the Academy', 'Can something dishonourable ever be truly useful?', [('Yes, if it pays well enough.', 0, 'It pays in coin and costs the soul, which is worth more.'), ('No. What is wrong is never really useful.', 1, 'Exactly. The honourable and the useful never truly conflict.')]),
 'lucretius': ('Nothing from nothing', 'Why should we not fear death?', [('Because the gods will judge us kindly.', 0, 'The gods do not judge us at all. They live untroubled, far away.'), ('Because where death is, we are not.', 1, 'Yes. Death is the end of feeling, so it cannot hurt.')]),
 'seneca': ('Claim your time', 'What is the one thing that is truly yours?', [('My house and my money.', 0, 'Fortune lent you those. She can ask for them back.'), ('My time.', 1, 'Yes. Everything else belongs to others; only time is ours.')]),
 'epictetus': ('What is up to you', 'Someone insults you in the street. What is up to you?', [('What he says.', 0, 'No. His words are his. They are not up to you.'), ('How I take it.', 1, 'Yes. It is not the insult that harms you, but your judgment of it.')]),
 'hadrian': ('An eye open to the sky', 'Why give a temple a dome with an open eye?', [('To save on roof tiles.', 0, 'Ha. It cost more than any roof in Rome.'), ('To make it an image of the heavens.', 1, 'Yes. A sphere would fit inside, like the sky around the earth.')]),
 'marcus': ('Morning notes of an emperor', 'Today you will meet rude and ungrateful people. What then?', [('Avoid everyone.', 0, 'We were made to work together, like two hands or two feet.'), ('Expect it, stay kind, and do your work.', 1, 'Yes. They cannot harm your mind unless you let them.')]),
 'plotinus': ('Light from the One', 'Where should you look for the source of all things?', [('Out among the stars.', 0, 'The stars are beautiful, but they are also copies of something higher.'), ('Inward, beyond my own thoughts.', 1, 'Yes. Cut away what is not you, as a sculptor cuts away stone.')]),
 'boethius': ("Fortune's wheel", 'Fortune took his wealth and his freedom. What could it not take?', [('His good name.', 0, 'Fame is a gift of fortune too, and it fades.'), ('His mind and his goodness.', 1, 'Yes. What is inside us is the one thing fortune cannot reach.')]),
}
for L in LETTERS:
    t, q, ch = STORY[L['to']]; L['title'] = t; L['q'] = q; L['choices'] = [dict(t=c[0], ok=c[1], r=c[2]) for c in ch]
OPENING = ['Up early. The bakers are already shouting on the Aventine.', 'Uncle says a Roman should know what the philosophers think. So I carry their letters.', 'Letters wait at the golden milestone in the Forum. Better get going.']
SIGNS = [dict(p=[-3.0, 2.6], to=[-9.8, 0.6], la='CAPITOLIVM', en='The Capitol, with the temple of Jupiter'), dict(p=[3.6, 2.4], to=[2.0, 7.6], la='PALATIVM', en='The Palatine hill, where the great families live'),
         dict(p=[5.6, 0.0], to=[9.5, 0.5], la='VALLIS', en='The valley where the Colosseum will rise', y1=79), dict(p=[5.6, 0.0], to=[9.5, 0.5], la='AMPHITHEATRVM', en='The Colosseum, the Flavian Amphitheatre', y0=80),
         dict(p=[-6.6, -3.6], to=[-11.0, -6.0], la='CAMPVS MARTIVS', en='The Field of Mars, by the river'), dict(p=[-9.4, 6.8], to=[-14.0, 6.0], la='TIBERIS', en='The river Tiber'),
         dict(p=[-1.4, 10.6], to=[-3.4, 12.0], la='CIRCVS MAXIMVS', en='The great racecourse')]
TALK = [  # two passers-by, the years it fits
    (-700, -300, 'The Greeks argue about everything.', 'We Romans just get on with it.'),
    (-509, -300, 'No more kings in Rome. Ever.', 'Two consuls a year. Much safer.'),
    (-390, -380, 'The geese woke the guard on the Capitol!', 'Saved by birds. Feed them well.'),
    (-264, -146, 'Carthage again? That is the third war.', 'Cato ends every speech: Carthage must be destroyed.'),
    (-156, -154, 'Did you hear the Greek argue AGAINST justice?', 'Cato wants those envoys gone by tomorrow.'),
    (-150, -60, 'My son reads Greek philosophy now.', 'Careful. Cato says it softens a Roman.'),
    (-60, -45, 'Caesar wants to be king, they say.', 'Rome has no kings. We threw them out in 509.'),
    (-55, -45, "Pompey's new theatre is all stone!", 'He put a temple on top, so no one can call it a theatre.'),
    (-44, -43, 'They killed Caesar in the hall of Pompey.', 'Cicero says the republic can be saved. I doubt it.'),
    (-27, 14, 'Augustus says he found Rome brick and left it marble.', 'My insula is still brick. Mostly.'),
    (49, 66, 'Seneca writes about living simply.', 'From a villa with five hundred tables.'),
    (64, 70, 'The fire burned for six days.', 'And now Nero builds his Golden House on the ashes.'),
    (80, 120, 'A hundred days of games at the new amphitheatre.', 'Bread and games. That keeps the city quiet.'),
    (89, 96, 'Domitian has banished the philosophers again.', 'Then I will stop asking questions in public.'),
    (126, 200, 'Have you seen the hole in the Pantheon roof?', 'When it rains, the floor has drains.'),
    (165, 190, 'The plague came back with the army from the East.', 'The emperor still writes his notes at night, they say.'),
    (212, 260, 'Everyone free in the empire is a citizen now.', 'Good. More people to pay the inheritance tax.'),
    (235, 284, 'Another emperor? I have lost count.', 'Do not learn his name. He will not last.'),
    (271, 280, 'Aurelian is building a new wall around the whole city.', 'So the barbarians can reach Rome now.'),
    (312, 380, 'Constantine fought under a new sign.', 'The Christian sign. The bishop is pleased.'),
    (380, 410, 'The emperor says the old temples must close.', 'The Vestals will have nowhere to keep the fire.'),
    (410, 430, 'The Goths sacked Rome. Rome!', 'Augustine is writing a book to answer the people who blame the Christians.'),
    (476, 529, 'There is no emperor in the West any more.', 'Only a Gothic king in Ravenna. He likes Boethius.'),
]
SOUND = dict(lyre=None, fires=[[-10.0, 1.3, 0.5], [4.6, 0.4, 1.4], [-3.9, 0.4, 2.3], [2.4, 0.4, 2.4], [-8.3, 1.3, -1.6], [-2.9, 0.65, 0.0]],
             river=[[-12.0, -16.0], [-16.2, -10.0], [-17.4, -4.0], [-15.6, 1.2], [-14.4, 5.6], [-14.6, 10.0], [-15.4, 14.0], [-16.0, 18.0]], forum=[0.0, 0.0], market=[-8.6, 6.6])

def W(x, z): return walk_near(x, z)
SPOT = dict(lyre=W(1.0, 1.5), start=W(-2.4, 1.6), courier=W(-3.25, 1.45), hubs=[[0.5, 0.2], [-10.5, -4.5], [-8.6, 6.4], [3.0, -9.5], [-3.0, 12.0], [6.5, 4.8], [-1.0, 4.8]],
            pigeons=[0.8, 0.9], geese=[W(-7.9, -0.3), W(-8.3, 0.1), W(-7.5, 0.2)], horse=W(-13.4, -8.6))
def H(id, name, when, text, x, z, y=0.0, y0=None, y1=None, r=1.6): return dict(id=id, name=name, when=when, text=text, p=[x, y, z], y0=y0, y1=y1, r=r)
HOT = [
    H('rostra', 'Rostra', "The speakers' platform", 'Orators spoke to the people from here. Its front is hung with the bronze prows of warships captured at Antium in 338 BCE.', -2.9, 0.0),
    H('curia', 'Curia', 'The Senate house', 'The Senate met here to debate war, money and law. It was rebuilt several times on the same spot.', -2.0, -2.75),
    H('aemilia', 'Basilica Aemilia', 'Built 179 BCE', 'A great covered hall for law courts, bankers and anyone escaping the sun or the rain.', 1.6, -2.9),
    H('julia', 'Basilica on the south side', 'Built 170 BCE, rebuilt by Caesar', 'Courts sat inside. People waiting scratched game boards into its steps, and you can still see them.', -0.5, 2.9),
    H('saturn', 'Temple of Saturn', 'About 497 BCE', 'One of the oldest temples in the Forum. The state treasury was kept in its podium.', -3.9, 2.3),
    H('concord', 'Temple of Concord', 'Vowed in 367 BCE', 'Built to celebrate peace between the patricians and the plebeians of Rome.', -4.1, -1.1),
    H('castor', 'Temple of Castor and Pollux', 'Dedicated 484 BCE', 'The twin gods were said to have helped Rome win a battle and then watered their horses here.', 2.4, 2.4),
    H('vesta', 'Temple of Vesta', 'Round, like the oldest huts', 'The Vestal Virgins kept the sacred fire of Rome burning here day and night.', 4.6, 1.4),
    H('milestone', 'Golden milestone', 'Set up by Augustus in 20 BCE', 'A gilded marker from which the roads of the empire were counted. Letters wait here for Lucius.', -3.5, 1.0, y0=-753, r=1.2),
    H('jupiter', 'Temple of Jupiter', 'Dedicated 509 BCE', 'The greatest temple of Rome, on the Capitol, shared by Jupiter, Juno and Minerva. Every triumph ended here.', -10.0, 0.5, y=1.3),
    H('moneta', 'Temple of Juno Moneta', 'Dedicated 344 BCE', "Rome's mint stood beside it, and that is where our word money comes from. The sacred geese live nearby.", -8.3, -1.6, y=1.3),
    H('hut', 'Hut of Romulus', 'Kept since the founding, by tradition', 'A thatched hut the Romans repaired for centuries in memory of the city’s founder.', -1.8, 6.1, y=1.15),
    H('circus', 'Circus Maximus', 'Chariot races since the kings', 'The largest stadium in Rome. Under the emperors it held well over 100,000 people.', -3.4, 12.0, r=2.6),
    H('isola', 'Tiber Island', 'Temple of Aesculapius, 291 BCE', 'Shaped like a ship. The sick came here to pray to the god of healing.', -15.0, 3.3, r=2.0),
    H('boarium', 'Forum Boarium', 'The cattle market', 'Rome’s first river harbour and market, with a round temple of Hercules beside the Tiber.', -12.2, 4.6),
    H('argentina', 'Four Republican temples', '3rd and 2nd centuries BCE', 'Small temples in a row on the Campus Martius. Caesar was killed in 44 BCE in a hall just beside them.', -10.0, -2.6, r=2.0),
    H('wall', 'Servian Wall', '4th century BCE', 'Rome’s first great stone wall, built after the Gauls sacked the city around 390 BCE.', 2.0, -13.0, r=2.0),
    H('aqua', 'Aqua Marcia', 'Finished about 144 BCE', 'Water ran gently downhill in a covered channel on top of the arches, from springs in the hills.', 11.6, -1.4, y0=-144, r=2.0),
    H('emporium', 'Emporium', 'The river port, 193 BCE', 'Warehouses for grain, oil and wine shipped up the Tiber from Ostia.', -12.6, 12.4, r=2.0),
]
LATER_TXT = {'pompey': ('Theatre of Pompey', 'Rome’s first stone theatre. Caesar was killed in a hall of its portico in 44 BCE.', -11.5, -6.6),
    'caesar': ('Forum of Caesar', 'A new square with a temple of Venus, the goddess Caesar claimed as his ancestor.', -1.9, -5.4),
    'mausoleum': ('Mausoleum of Augustus', 'A huge round tomb planted with cypress trees, built for the first emperor and his family.', -5.6, -12.4),
    'agrippa': ("Agrippa's Pantheon", 'The first Pantheon, built by Augustus’ friend Agrippa. It burned and was replaced by Hadrian’s dome.', -8.6, -9.6),
    'augustus': ('Forum of Augustus', 'Built around the temple of Mars the Avenger, vowed by Augustus before the battle against Caesar’s killers.', 1.6, -6.8),
    'colosseum': ('Colosseum', 'The Flavian Amphitheatre. About 50,000 people watched games, hunts and executions here.', 9.5, 0.5),
    'titus': ('Arch of Titus', 'Celebrates the capture of Jerusalem in 70 CE.', 6.4, 0.9),
    'palace': ('Palace of the emperors', 'Domitian’s palace on the Palatine. Our word palace comes from the name of this hill.', 2.9, 7.9),
    'trajan': ("Trajan's Forum and Column", 'The grandest of the forums, with two libraries and a column carved with the Dacian wars.', -3.6, -9.2),
    'pantheon': ('Pantheon', 'Hadrian’s temple to all the gods. The dome is as high as it is wide, with an open eye to the sky.', -8.6, -8.9),
    'venus': ('Temple of Venus and Rome', 'The largest temple in Rome, designed by Hadrian himself.', 6.9, -1.0),
    'marcuscol': ('Column of Marcus Aurelius', 'A spiral of carvings tells the wars Marcus fought on the Danube.', -6.8, -6.6),
    'severus': ('Arch of Septimius Severus', 'Celebrates the emperor’s victories over the Parthians.', -3.2, -1.6),
    'maxentius': ('Basilica of Maxentius', 'A vast vaulted hall begun by Maxentius and finished by Constantine.', 5.4, -3.9),
    'constantine': ('Arch of Constantine', 'Celebrates Constantine’s victory at the Milvian Bridge in 312 CE.', 8.6, 4.2),
    'lateran': ('Lateran basilica', 'The first great church in Rome, built by Constantine for the bishop of Rome.', 9.6, 9.0)}
for L in meta['later']:
    nm, txt, x, z = LATER_TXT[L['id']]; y = 1.15 if L['id'] == 'palace' else 0.7 if L['id'] == 'lateran' else 0.0
    yr = L['y0']; HOT.append(H(L['id'], nm, ('Built ' + (str(-yr) + ' BCE' if yr < 0 else str(yr) + ' CE')), txt, x, z, y=y, y0=L['y0'], y1=L['y1'], r=2.4 if L['id'] in ('colosseum', 'pompey', 'trajan') else 1.8))

CITY_INFO = [  # id (as in orbis.CITIES), Latin label, English, Roman from, lost by, founded, a line about it
 ('Roma', 'ROMA', 'Rome', -753, None, -753, 'The city itself. Everything on this little world is counted in miles from its golden milestone.'),
 ('Ostia', 'OSTIA', 'Ostia', -620, None, -620, "Rome's sea port at the mouth of the Tiber. Grain ships from Egypt and Africa unload here."),
 ('Neapolis', 'NEAPOLIS', 'Naples', -326, None, -600, 'A Greek city allied to Rome in 326 BCE. Romans come here to speak Greek and study; Epicureans gathered nearby.'),
 ('Syracusae', 'SYRACVSAE', 'Syracuse', -212, None, -733, 'The great Greek city of Sicily, home of Archimedes. Rome took it in 212 BCE and he was killed in the sack.'),
 ('Carthago', 'CARTHAGO', 'Carthage', -44, 439, -814, "Rome's great rival in three wars. Destroyed in 146 BCE, refounded as a Roman city, home of Augustine's student years. Taken by the Vandals in 439."),
 ('Athenae', 'ATHENAE', 'Athens', -146, None, -1000, "The schools of philosophy: Plato's Academy, Aristotle's Lyceum, the Stoa and Epicurus' Garden. Under Rome from 146 BCE."),
 ('Alexandria', 'ALEXANDRIA', 'Alexandria', -30, None, -331, 'Founded by Alexander. The Library, Euclid, Eratosthenes, Ptolemy and Hypatia. Roman after Cleopatra in 30 BCE.'),
 ('Byzantium', 'BYZANTIVM', 'Byzantium, later Constantinople', -129, None, -667, 'A small Greek town on the straits until Constantine made it the new Rome in 330 CE.'),
 ('Antiochia', 'ANTIOCHIA', 'Antioch', -64, None, -300, 'A great Greek city of the East, taken by Pompey in 64 BCE. Followers of Jesus were first called Christians here.'),
 ('Massilia', 'MASSILIA', 'Marseille', -49, 476, -600, 'A Greek colony and old ally of Rome, taken by Caesar in 49 BCE.'),
 ('Gades', 'GADES', 'Cadiz', -206, 416, -1100, 'A Phoenician port at the edge of the known world, beyond the Pillars of Hercules.'),
 ('Tarraco', 'TARRACO', 'Tarragona', -218, 476, -218, 'The first Roman base in Spain, set up in the war against Hannibal.'),
 ('Lugdunum', 'LVGDVNVM', 'Lyon', -43, 470, -43, 'Founded 43 BCE, capital of the Gauls, where the emperor Claudius was born.'),
 ('Londinium', 'LONDINIVM', 'London', 47, 410, 47, 'A trading town on the Thames founded after the invasion of 43 CE. Rome left Britain around 410.'),
 ('Ierusalem', 'HIEROSOLYMA', 'Jerusalem', -63, None, -1000, 'Taken by Pompey in 63 BCE. The Temple was destroyed by Titus in 70 CE: his arch in the Forum shows the spoils.'),
 ('Ephesus', 'EPHESVS', 'Ephesus', -129, None, -1000, 'A rich port of the province of Asia, home of Heraclitus long before, and of a great temple of Artemis.'),
 ('Mediolanum', 'MEDIOLANVM', 'Milan', -222, 476, -600, 'An imperial capital from 286 CE. Ambrose was its bishop; Augustine was baptised here in 387.'),
 ('Ravenna', 'RAVENNA', 'Ravenna', -89, 476, -500, 'A naval base, then capital of the West from 402 CE, safe behind its marshes.'),
 ('Treveri', 'TREVERI', 'Trier', -16, 475, -16, 'An imperial residence on the Moselle in the 4th century. Constantine lived here.'),
 ('Lutetia', 'LVTETIA', 'Paris', -52, 486, -250, 'A small town of the Parisii on an island in the Seine, taken in 52 BCE.')]
LEVELS = [  # each era is a level: who you play, your home, the idea that grows, the big events, side jobs planned next
 dict(n='I', name='Ancestral custom', y0=-753, y1=-273, col='#B5623D', pig='Tufa and terracotta', hero='Lucius I, a farmer on the Palatine', home='A thatched hut',
      idea='The way of the ancestors. Romans learn virtue from family stories and examples, not from books.',
      ev=[[-753, 'Romulus founds the city, by tradition'], [-509, 'The last king is driven out: the Republic begins'], [-451, 'The Twelve Tables: Rome writes down its laws'], [-390, 'The Gauls sack Rome. The Capitol geese raise the alarm'], [-312, 'Appius Claudius starts the Appian Way']],
      jobs=['Plough the family field before the rains', 'Drive the sacred geese back up the Capitol', 'Carry grain to the market by the river']),
 dict(n='II', name='First contact', y0=-272, y1=-147, col='#D4A65A', pig='Giallo antico and red ochre', hero='Lucius II, a soldier-farmer home from the wars', home='A farmhouse with an atrium',
      idea='Greek ideas arrive with the conquests. Cato fears they will make young Romans soft.',
      ev=[[-264, 'War with Carthage begins'], [-218, 'Hannibal crosses the Alps with elephants'], [-202, 'Scipio defeats Hannibal at Zama'], [-168, 'Greek books and teachers pour into Rome after Pydna'], [-155, 'Three philosophers from Athens lecture in Rome']],
      jobs=['Drill with the legion on the Campus Martius', 'Sell olives at the cattle market', 'Guide the Athenian envoys around the Forum']),
 dict(n='III', name='Philosophy in Latin', y0=-146, y1=-28, col='#C2412D', pig='Cinnabar red and black', hero='Lucius III, a scribe who copies books', home='A house with a garden courtyard',
      idea='Cicero and Lucretius put Greek philosophy into Latin. Romans choose the school that fits their lives.',
      ev=[[-146, 'Carthage and Corinth are destroyed'], [-73, 'Spartacus leads the slave revolt'], [-63, 'Cicero exposes the plot of Catiline'], [-49, 'Caesar crosses the Rubicon'], [-44, 'Caesar is killed on the Ides of March']],
      jobs=['Copy a book of Epicurus for a client', "Rush Cicero's speech to the copyists", 'Find a seat at the races in the Circus']),
 dict(n='IV', name='Peace of Rome', y0=-27, y1=179, col='#2F5FA5', pig='Egyptian blue and gold', hero="Lucius IV, a builder's son", home='A house with a peristyle garden',
      idea="Stoicism becomes a way to live each day: Seneca's letters, Epictetus' handbook, Marcus' notebooks.",
      ev=[[-27, 'Augustus becomes the first emperor'], [64, 'The great fire of Rome'], [80, 'The Colosseum opens with a hundred days of games'], [126, "The Pantheon's dome is finished"], [165, 'Plague comes back with the army from the East']],
      jobs=['Haul concrete for the Pantheon dome', 'Find a seat at the Colosseum', "Buy bread with the new emperor's coin"]),
 dict(n='V', name='Crisis', y0=180, y1=311, col='#6E2B3A', pig='Porphyry and bronze', hero='Lucius V, a veteran of the frontier', home='A walled house in hard times',
      idea='When the world shakes, Plotinus teaches people to look inward for the One.',
      ev=[[212, 'Every free man in the empire becomes a citizen'], [235, 'Fifty years of soldier-emperors begin'], [271, 'Aurelian rings Rome with new walls'], [284, 'Diocletian splits the empire to rule it'], [303, 'The Great Persecution of Christians']],
      jobs=['Help raise the walls of Aurelian', 'Change old coins: the silver is turning to bronze', 'Carry medicine across a city in fear']),
 dict(n='VI', name='Faith and reason', y0=312, y1=529, col='#6B2D5C', pig='Purple and mosaic gold', hero="Lucius VI, a senator's son and scholar", home='An old villa with a new chapel',
      idea='Augustine and Boethius join Christian faith to Plato and Aristotle, and save the books for the centuries ahead.',
      ev=[[312, 'Constantine wins at the Milvian Bridge'], [330, 'Constantinople becomes the new Rome'], [410, "Alaric's Goths sack Rome"], [476, 'The last emperor in the West is deposed'], [529, 'The schools of Athens are closed']],
      jobs=['Carry a codex to the library', "Hide the family's books before the Goths arrive", 'Translate a page of Aristotle into Latin']),
]
import sys as _sys; _sys.path.insert(0, SRC + 'roma'); import debates as _deb
ROLES = {  # the NPC engine: who lives in Rome, what they look like, their day and what they say
 'baker': dict(nm='the baker', art='a baker', hint='Bakers wear plain tunics and work by the ovens.', names=['Marcus the baker', 'Faustina the baker'], n=2, what='I bake bread before dawn and sell it in the market. Rome eats a lot of bread: the state even hands out free grain.', give=['a basket of warm bread', 'vestal'], look=['tunA'], day=[[4, 10, 'bakery', 'bake'], [10, 16, 'market', 'sell'], [16, 20, 'forum', 'chat'], [20, 4, 'home', 'sleep']], say=['Fresh bread! Panis!', 'Still warm from the oven.', 'Two loaves for an as.']),
 'merchant': dict(nm='the merchant', art='a merchant', hint='Merchants shout their prices in the market by the river.', names=['Gaius the merchant', 'Livia the merchant', 'Titus the merchant'], n=3, what='I sell olives, wine and fish sauce in the market by the river. Goods come from the whole Mediterranean.', give=['a jar of olives', 'senator'], look=['tunB', 'womB'], day=[[6, 17, 'market', 'sell'], [17, 21, 'forum', 'chat'], [21, 6, 'home', 'sleep']], say=['Olives from Picenum!', 'Good wine, cheap!', 'Garum, the best fish sauce in Rome!']),
 'senator': dict(nm='the senator', art='a senator', hint='Senators wear white togas with a purple stripe, near the Curia.', names=['Senator Appius', 'Senator Flaccus'], n=2, what='I sit in the Senate. We debate war, money and law in the Curia. See the purple stripe on my toga?', give=['a sealed wax tablet', 'citizen'], look=['togaB'], day=[[7, 12, 'curia', 'debate', 1.4], [12, 16, 'forum', 'chat'], [16, 7, 'home', 'sleep']], say=['The Senate will hear this!', 'I must speak before the vote.', 'Where is my scribe?']),
 'citizen': dict(nm='the citizen', art='a citizen', hint='Citizens stroll the Forum in togas and stolas.', names=['Quintus', 'Julia', 'Cornelia'], n=3, what='I am a citizen of Rome. I shop in the Forum, pray at the temples and cheer at the races.', give=['a cake for the gods', 'vestal'], look=['togaA', 'womA', 'womC'], day=[[6, 11, 'forum', 'shop'], [11, 14, 'temples', 'pray'], [14, 18, 'circus', 'watch', 3.0], [18, 6, 'home', 'sleep']], say=['Did you hear the news in the Forum?', 'The races start after noon.', 'I promised the gods a cake.']),
 'vestal': dict(nm='the Vestal', art='the Vestal Virgin', hint='She keeps the fire in the round temple of Vesta, in the Forum.', names=['Aemilia the Vestal'], n=1, what='I am a Vestal Virgin. Six of us keep the sacred fire of Vesta burning. If it went out, Rome would be in danger.', give=None, look=['vest'], day=[[0, 24, 'vesta', 'tend', 1.2]], say=['The sacred fire must never go out.', 'Vesta keeps Rome safe.']),
 'porter': dict(nm='the porter', art='a porter', hint='Porters carry loads at the river port.', names=['Sextus the porter', 'Lucius the porter', 'Brennus the porter'], n=3, what='I carry cargo from the river port: amphoras of oil and wine, sacks of grain from Egypt.', give=['a sack of flour', 'baker'], look=['tunC', 'tunA'], day=[[5, 17, 'port', 'haul'], [17, 21, 'market', 'chat'], [21, 5, 'home', 'sleep']], say=['Mind your back! Heavy amphora!', 'The grain ships came in at dawn.', 'Oil from Spain, wine from Gaul.']),
 'watch': dict(nm='the watchman', art='a watchman', hint='The watch patrols the streets in armour.', names=['Decimus of the watch', 'Rufus of the watch'], n=2, what='I am with the night watch. We look for fires and thieves. Rome burns easily, all those wooden floors.', give=None, look=['leg'], day=[[19, 6, 'patrol', 'patrol'], [6, 19, 'home', 'sleep']], say=['The watch! All is quiet.', 'Keep your lamp lit, boy.', 'Mind the fires tonight.']),
 'child': dict(nm='the child', art='another child', hint='Children play by the river and in the alleys.', names=['little Tullia', 'little Publius'], n=2, what='I play by the river with my friends. Knucklebones, hoops, and racing the geese.', give=['a lost wooden ball', 'child'], look=['womC', 'tunB'], day=[[7, 19, 'campus', 'play', 3.0], [19, 7, 'home', 'sleep']], say=['Catch me!', 'Race you to the river!', 'I found a coin!']),
}
PLACES = dict(forum=[0.5, 0.2], curia=[-1.6, -1.9], market=[-8.6, 6.4], port=[-12.4, 12.0], temples=[[4.6, 1.4], [-3.9, 2.3], [2.4, 2.4]], vesta=[4.4, 1.0], bakery=[-6.6, 14.6], circus=[-3.4, 11.6], campus=[-8.0, -6.0],
              patrol=[[0.5, 0.2], [-4.4, 4.2], [4.2, 0.4], [0.5, -1.8], [-8.6, 6.4], [-11.6, 7.0]],
              homes=[[2.6, -8.5], [0.8, -4.0], [6.0, -3.0], [-6.0, -4.0], [-7.4, 15.5], [3.0, 9.5], [-1.0, 4.8], [6.5, 4.8], [-10.5, -4.5], [8.8, 2.2], [-3.0, 8.0], [9.5, -7.8]])
PLANET_JSON = json.load(open('/home/claude/roman/assets/out/orbis_1000_100.json')) if os.path.exists('/home/claude/roman/assets/out/orbis_1000_100.json') else None
assets = json.load(open(SRC + 'roma/assets.json'))
spr_meta = open(assets.get('sprites_json', SRC + 'sprites.json')).read().strip()
_sm = json.loads(spr_meta); [_sm[_k].extend(_v) for _k, _v in json.load(open('/home/claude/roman/src/roma/lamp_anchor.json')).items() if _k in _sm]; spr_meta = json.dumps(_sm, separators=(',', ':'))
data = 'const META = ' + json.dumps(meta, separators=(',', ':')) + ';\nconst ROME = ' + json.dumps(ROME, ensure_ascii=False) + ';\nconst LETTERS = ' + json.dumps(LETTERS, ensure_ascii=False) + ';\nconst SPOT = ' + json.dumps(SPOT) + ';\nconst HOT = ' + json.dumps(HOT, ensure_ascii=False) + ';\n'
data += 'const OPENING = ' + json.dumps(OPENING) + ';\nconst SIGNS = ' + json.dumps(SIGNS) + ';\n'
data += 'const TALK = ' + json.dumps(TALK, ensure_ascii=False) + ';\nconst SOUND = ' + json.dumps(SOUND) + ';\n'
if PLANET_JSON and assets.get('planets'):
    data += 'const PLANET = ' + json.dumps(dict(size=PLANET_JSON['size'], ox=0, oy=0, urls=assets['planets'], labels=PLANET_JSON['labels'], cities=[dict(id=i, la=la, en=en, **{'from': f}, to=t, born=b, text=tx) for (i, la, en, f, t, b, tx) in CITY_INFO]), ensure_ascii=False) + ';\n'
if True:
    _w = open(HERE3D + 'roma3d-world.js').read(); _c = json.loads(re.search(r'"cities":(\{[^}]*\})', _w).group(1))['Athenae']
    from PIL import Image as _I; _wm = _I.open(HERE3D + 'world-walk.png').convert('L'); _n = _wm.size[0]; _half = float(re.search(r'"half":([0-9.]+)', _w).group(1))
    def _land(x, z): i = int((x + _half) / (2 * _half) * _n); j = int((z + _half) / (2 * _half) * _n); return 0 <= i < _n and 0 <= j < _n and _wm.getpixel((i, j)) > 127
    for (gid, b0, d0, go, nm) in _deb.GREEKS:
        G = _deb.GREEK_INFO[gid]; M = MINDS.get(gid, {}); x, z = _c[0] + G['dx'], _c[1] + G['dz']
        k = 0
        while not _land(x, z) and k < 80: a_ = k * 2.4; r_ = 0.3 + k * 0.04; x, z = _c[0] + G['dx'] + math.cos(a_) * r_, _c[1] + G['dz'] + math.sin(a_) * r_; k += 1
        x += meta['island'][0]; z += meta['island'][1]
        yrs = '%d\u2013%d BCE' % (-b0, -d0)
        ROME.append(dict(id=gid, name=G['name'], short=G['name'].split(' ')[0].upper(), role=G['role'], greet=G['greet'], years=yrs, look=M.get('look', 'Barefoot, in a rough cloak, carrying a lamp in daylight.'),
            w=M.get('w', 'He cared little for theories of the cosmos. Nature is enough; customs are the trouble.'), k=M.get('k', 'By living it: test every custom against nature and see what survives.'),
            l=M.get('l', 'Need nothing, fear nothing, and say what is true to anyone, even kings.'), m=M.get('m', 'By shocking people: he lived his arguments in public.'),
            spot=[round(x, 3), 0.3, round(z, 3)], y0=b0 + 20 if gid != 'diogenes' else -380, y1=d0, go=go, where=G['where'], hello=['Chaire!', 'Greetings!'], spr=G['spr'], greek=True))
import codex as _cx
import wars as _wars
data += 'const WARS = ' + json.dumps(_wars.wars(), ensure_ascii=False) + ';\n'
data += 'const STREET_SIGNS = ' + open(HERE3D + 'street-signs.json', encoding='utf-8').read() + ';\n'
_CXJ = json.dumps(_cx.codex(LEVELS), ensure_ascii=False); open(SRC + 'roma/codex.json', 'w').write(_CXJ); open(SRC + 'roma/debates.json', 'w').write(json.dumps(_deb.D, ensure_ascii=False))
data += 'const CODEX = ' + _CXJ + ';\n'
data += 'const DEBATES = ' + json.dumps(_deb.D, ensure_ascii=False) + ';\n'
data = re.sub(r'const ROME = .*?;\n', lambda _m: 'const ROME = ' + json.dumps(ROME, ensure_ascii=False) + ';\n', data, count=1)
data += 'const ROLES = ' + json.dumps(ROLES) + ';\nconst PLACES = ' + json.dumps(PLACES) + ';\n'
data += 'const LEVELS = ' + json.dumps(LEVELS, ensure_ascii=False) + ';\n'
data += 'const SPR = ' + spr_meta + ';\nconst SPRITE_URL = ' + json.dumps(assets['sprites']) + ';\nconst ASSET = ' + json.dumps(dict(plate=assets['plate'], depth=assets['depth'], later=assets['later'], laterDepth=assets['laterDepth'])) + ';\n'
MODE3D = False
A3 = json.load(open('/home/claude/roman/src/roma3d/assets3d.json'))
if True:
    data = re.sub(r"const PLANET = .*?;\n", "", data, flags=re.S)
    data += 'const CITY3D = ' + json.dumps([dict(id=i, la=la, en=en, **{'from': f}, to=t, born=b, text=tx) for (i, la, en, f, t, b, tx) in CITY_INFO], ensure_ascii=False) + ';\n'
    data = data.replace('const ASSET = {', 'const ASSET = {' + json.dumps(dict(ground=A3['ground'], worldImg=A3['worldImg'], walk=A3['walk']))[1:-1] + ', ', 1)
open(SRC + 'roma/data_urbs.js', 'w', encoding='utf-8').write(data)
# one game, two scenes: the house (domus) and the city (urbs), plus the 3D world
def _parse(d): return {m.group(1): m.group(2) for m in re.finditer(r'^const (\w+) = (.*);$', d, re.M)}
_U = _parse(data); _D = _parse(open(SRC + 'roma/data_domus.js', encoding='utf-8').read())
_hot = json.loads(_U['HOT']); _hot.append(dict(id='domus', name="Lucius' house", when='Home, on the Caelian hill', text="The family house with its garden courtyard. Mother, Uncle Gaius, old Diodotus and his scroll chest are there, and Fidus' water bowl.", p=[8.6, 0.7, 11.2], y0=None, y1=None, r=1.3, go='domus', goText='Go home')); _U['HOT'] = json.dumps(_hot, ensure_ascii=False)
_SK = ['META', 'ROME', 'LETTERS', 'SPOT', 'HOT', 'OPENING', 'SIGNS', 'TALK', 'SOUND', 'ASSET', 'WORLD', 'ROLES', 'PLACES']
_scene = lambda P: '{' + ','.join('%s:%s' % (k, P[k]) for k in _SK if k in P) + '}'
data = ''.join('const %s = %s;\n' % (k, v) for k, v in _U.items() if k not in _SK) + 'const SCENES = {urbs:' + _scene(_U) + ',domus:' + _scene(_D) + '};\nconst START_SCENE = "domus";\n'
script = data + open(SRC + 'roma/roma.js', encoding='utf-8').read()
assert '</script' not in script
mk = open(SRC + 'roma/markup.html', encoding='utf-8').read()
mk = mk.replace('<canvas ref="{{ setCanvas }}"', '<canvas ref="{{ setGL }}" aria-hidden="true" style="position: absolute; inset: 0; width: 100%; height: 100%; display: {{ glDisp }}"></canvas>\n<canvas ref="{{ setCanvas }}"', 1)
if MODE3D:
    i0 = mk.index('<div style="display: flex; flex-direction: column; align-items: center; gap: 10px; pointer-events: auto">'); j0 = mk.index('</div>\n</div>', i0) + len('</div>\n</div>')
    mk = mk[:i0] + '<button class="ro-begin" type="button" onClick="{{ beginPlanet }}" style="pointer-events: auto">Begin</button>' + mk[j0:]
    mk = re.sub(r'<button class="ro-ic" type="button" onClick="\{\{ toggleView \}\}".*?</button>\n', '', mk, flags=re.S)
    mk = mk.replace('Seven hundred years of ideas, and someone has to carry the letters.', 'Walk the whole Roman world. Any direction, any year.')
    mk = mk.replace('The clay city could not load in this view. Open the board again, or check your connection.', 'The 3D world needs WebGL 2. Open this board in a recent browser, or try the Roma board.')
props = {"$preview": {"width": 390, "height": 844}}
html = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Roma: Lucius&#39; world, from his house to the empire</title>
<script src="./support.js"></script>
<link rel="stylesheet" href="ds/world/tokens.css">
<link rel="stylesheet" href="ds/world/components/bundle.css">
''' + ('<script src="' + A3['engine'] + '"></script>\n<script src="' + A3['data'] + '"></script>\n<script src="' + A3['world'] + '"></script>\n') + '''</head>
<body>
<x-dc>
<helmet>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caveat:wght@500;600&amp;display=swap">
<style>
body{margin:0;background:#d6e3dc;overscroll-behavior:none}
button{font:inherit}
.ro-title{font-family:var(--font-sans);font-weight:800;font-size:clamp(56px,16vw,96px);letter-spacing:.2em;padding-left:.2em;line-height:1;color:var(--paper);text-shadow:0 2px 0 #c9b48e,0 4px 0 #a98d63,0 10px 24px rgba(43,38,34,.35)}
.ro-begin{min-width:180px;height:56px;padding:0 34px;border:0;border-radius:var(--radius-pill);background:var(--coral);color:var(--on-coral);font-size:19px;font-weight:800;letter-spacing:.04em;box-shadow:0 4px 0 var(--coral-deep),var(--shadow-panel);cursor:pointer;animation:ro-pulse 2.4s ease-in-out infinite}
.ro-pick{display:inline-flex;align-items:center;gap:8px;min-width:0;height:54px;padding:0 22px;font-size:17px;animation:none}
.ro-pick--b{background:var(--paper);color:var(--ink);box-shadow:0 4px 0 #c9b48e,var(--shadow-panel)}
.ro-tilt{position:absolute;left:0;right:0;height:15%;pointer-events:none;-webkit-backdrop-filter:blur(2px);backdrop-filter:blur(2px)}
.ro-tilt--top{top:0;-webkit-mask-image:linear-gradient(180deg,#000 0%,transparent 100%);mask-image:linear-gradient(180deg,#000 0%,transparent 100%)}
.ro-tilt--bot{bottom:0;height:18%;-webkit-mask-image:linear-gradient(0deg,#000 0%,transparent 100%);mask-image:linear-gradient(0deg,#000 0%,transparent 100%)}
.ro-perf{position:absolute;z-index:2;left:12px;bottom:calc(max(18px, env(safe-area-inset-bottom)) + 74px);display:block;max-width:240px;padding:3px 8px;border:0;border-radius:8px;background:rgba(43,38,34,.72);color:#fffaf3;font:700 10.5px/1.3 ui-monospace,Menlo,monospace;text-align:left;cursor:pointer;pointer-events:auto}
.ro-goal{position:absolute;left:0;top:calc(100% + 6px);display:flex;align-items:flex-start;gap:7px;width:min(250px,calc(100vw - 90px));padding:7px 10px;border:0;border-left:4px solid var(--coral);border-radius:10px;background:var(--paper);box-shadow:var(--shadow-float);font:inherit;font-size:12.5px;font-weight:700;line-height:1.3;color:var(--ink);text-align:left;cursor:pointer}
.ro-goal__k{flex:none;padding:1px 5px;border-radius:5px;background:var(--ink);color:var(--paper);font-size:9.5px;letter-spacing:.08em}
.ro-tl{max-height:84%}
.ro-lvl{border-left:5px solid #ccc;border-radius:10px;background:var(--sand-100, #f6efe2);padding:8px 10px}
.ro-lvl.is-now{background:#fffaf3;box-shadow:var(--shadow-float)}
.ro-lvl summary{display:flex;align-items:center;gap:8px;cursor:pointer;list-style:none}
.ro-lvl summary::-webkit-details-marker{display:none}
.ro-lvl__n{display:grid;place-items:center;min-width:30px;height:24px;padding:0 5px;border-radius:7px;color:#fff;font-size:12px;font-weight:800}
.ro-lvl__name{font-size:15px;font-weight:800;flex:1}
.ro-lvl__yrs{font-size:11.5px;font-weight:700;color:var(--ink-soft)}
.ro-lvl__p{margin:6px 0 0;font-size:13px;line-height:1.4}
.ro-lvl__ev{display:flex;flex-direction:column;gap:3px;margin-top:8px}
.ro-lvl__e{display:flex;gap:8px;align-items:baseline;padding:4px 6px;border:0;border-radius:7px;background:none;font:inherit;font-size:12.5px;text-align:left;cursor:pointer;color:var(--ink)}
.ro-lvl__e:hover{background:rgba(43,38,34,.06)}
.ro-lvl__e b{flex:none;min-width:62px;color:var(--coral-deep);font-size:11.5px}
.ro-lvl__sts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.ro-lvl__st{padding:5px 10px;border:0;border-radius:999px;background:var(--coral-tint);color:var(--coral-deep);font:inherit;font-size:12px;font-weight:800;cursor:pointer}
.ro-lvl__st span{opacity:.75;font-weight:700}
.ro-lvl__st.is-done{background:#e3eedd;color:#3f6b3a}
.ro-lvl__st.is-none{background:none;color:var(--ink-soft);cursor:default}
.ro-begin:active{transform:translateY(3px);box-shadow:0 1px 0 var(--coral-deep),var(--shadow-panel)}
@keyframes ro-pulse{50%{transform:scale(1.04)}}
.ro-cx{max-width:560px;max-height:84%;gap:10px}
.ro-cx__top{display:flex;align-items:center;gap:8px}
.ro-cx__ti{display:flex;flex-direction:column;flex:1;min-width:0}
.ro-cx__title{font-size:22px;font-weight:800;line-height:1.15;color:var(--ink)}
.ro-cx__back{width:40px;height:40px;flex:none;border:0;border-radius:12px;background:var(--sand, #efe6d6);font-size:24px;font-weight:800;color:var(--coral-deep);cursor:pointer;display:flex;align-items:center;justify-content:center;padding:0 0 3px}
.ro-cx__intro{margin:0;font-size:15px;line-height:1.5;color:var(--ink)}
.ro-cx__list{display:flex;flex-direction:column;gap:6px}
.ro-cx__h{font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-soft);margin:10px 0 0}
.ro-cx__row{display:flex;align-items:center;gap:10px;min-height:48px;padding:8px 12px;border-radius:12px;border:1px solid rgba(60,40,20,.12);background:var(--paper);cursor:pointer;text-align:left;font:inherit;color:var(--ink);text-decoration:none;box-sizing:border-box;width:100%}
.ro-cx__row:hover{border-color:var(--coral-deep)}
.ro-cx__row--link{background:color-mix(in srgb,var(--paper) 88%,#c8644a)}
.ro-cx__dot{width:10px;height:28px;border-radius:5px;flex:none}
.ro-cx__tx{display:flex;flex-direction:column;flex:1;min-width:0;gap:1px}
.ro-cx__tx b{font-size:15px;line-height:1.25}.ro-cx__tx span{font-size:12.5px;line-height:1.35;color:var(--ink-soft)}
.ro-cx__meta{font-size:13px;font-weight:700;color:var(--coral-deep);flex:none}
.ro-cx__p{margin:0;font-size:14.5px;line-height:1.5;color:var(--ink)}
.ro-alink{text-decoration:none;display:inline-flex;align-items:center;justify-content:center}
a.ro-ic{text-decoration:none;color:inherit}
.ro-load3d{position:absolute;left:50%;top:44%;transform:translate(-50%,-50%);z-index:8;flex-direction:column;align-items:center;gap:10px;padding:16px 22px;border-radius:16px;background:var(--paper);box-shadow:var(--shadow-float);font-weight:800;color:var(--ink)}
.ro-load3d__bar{width:180px;height:6px;border-radius:3px;background:rgba(0,0,0,.1);overflow:hidden;display:block}.ro-load3d__bar span{display:block;height:100%;background:var(--coral-deep)}
.ro-cx__row{transition:transform .18s cubic-bezier(.2,.9,.3,1.3),box-shadow .18s ease,border-color .18s ease;animation:ro-row .34s cubic-bezier(.2,.9,.3,1.15) both}
.ro-cx__row:hover{transform:translateY(-1px);box-shadow:0 6px 16px -10px rgba(60,40,20,.45)}
.ro-cx__row:active,.ro-ic:active,.ro-begin:active,.ro-eranav:active,.ro-meet__b:active{transform:scale(.96)}
.ro-cx__h,.ro-cx__p{animation:ro-row .34s cubic-bezier(.2,.9,.3,1.15) both}
.ro-cx__list>*:nth-child(2){animation-delay:.02s}.ro-cx__list>*:nth-child(3){animation-delay:.04s}.ro-cx__list>*:nth-child(4){animation-delay:.06s}.ro-cx__list>*:nth-child(5){animation-delay:.08s}.ro-cx__list>*:nth-child(6){animation-delay:.1s}.ro-cx__list>*:nth-child(7){animation-delay:.12s}.ro-cx__list>*:nth-child(n+8){animation-delay:.14s}
@keyframes ro-row{from{opacity:0;transform:translateY(8px) scale(.985)}to{opacity:1;transform:none}}
.ro-ic,.ro-meet__b,.ro-eranav{transition:transform .16s cubic-bezier(.2,.9,.3,1.4)}
@media (prefers-reduced-motion: reduce){.ro-cx__row,.ro-cx__h,.ro-cx__p{animation:none}}
.ro-tagrow{display:flex;align-items:stretch;gap:4px}
.ro-eranav{width:30px;min-height:44px;border:0;border-radius:12px;background:var(--paper);box-shadow:var(--shadow-float);font-size:22px;font-weight:800;color:var(--coral-deep);cursor:pointer;display:flex;align-items:center;justify-content:center;padding:0 0 2px}
.ro-eranav:active{transform:scale(.94)}
.ro-meet{display:flex;flex-wrap:wrap;gap:6px}
.ro-meet__b{display:flex;flex-direction:column;align-items:flex-start;gap:1px;padding:7px 11px;border-radius:12px;border:1px solid var(--line, rgba(0,0,0,.12));background:var(--paper);cursor:pointer;text-align:left;font:inherit}
.ro-meet__b b{font-size:13px}.ro-meet__b span{font-size:11px;color:var(--ink-soft)}
.ro-meet__b.is-here{border-color:var(--coral-deep);box-shadow:0 0 0 2px color-mix(in srgb,var(--coral-deep) 25%,transparent)}
.ro-tag{display:flex;flex-direction:column;align-items:flex-start;gap:1px;padding:8px 12px;border:0;border-radius:14px;background:var(--paper);box-shadow:var(--shadow-float);cursor:pointer;text-align:left}
.ro-tag__year{font-size:18px;font-weight:800;color:var(--coral-deep);letter-spacing:-.01em;line-height:1.1}
.ro-tag__era{font-size:12px;font-weight:700;color:var(--ink-soft)}
.ro-rail{display:flex;flex-direction:column;gap:7px}
.ro-ic{position:relative;display:grid;place-items:center;width:42px;height:42px;padding:0;border:0;border-radius:12px;background:var(--paper);box-shadow:var(--shadow-float);color:var(--ink);font-size:18px;font-weight:800;cursor:pointer;transition:transform .15s}
.ro-ic:active{transform:scale(.92)}
.ro-ic[aria-pressed="false"]{color:var(--ink-soft)}
.ro-ic__badge{position:absolute;top:-6px;right:-6px;display:grid;place-items:center;min-width:18px;height:18px;padding:0 4px;border-radius:9px;background:var(--coral);color:#fff;font-size:11px;font-weight:800}
.ro-ic__dot{position:absolute;bottom:5px;right:5px;width:8px;height:8px;border-radius:50%;background:var(--coral);box-shadow:0 0 0 2px var(--paper)}
.ro-emo{position:absolute;left:14px;bottom:max(18px, env(safe-area-inset-bottom));z-index:2;width:64px;height:64px;padding:0;border:0;border-radius:50%;background:var(--paper);box-shadow:var(--shadow-panel);font-size:14px;font-weight:800;color:var(--ink);cursor:pointer;transition:transform .15s}
.ro-emo[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
.ro-emo:active,.ro-jump:active{transform:scale(.92)}
.ro-emorow{position:absolute;left:14px;bottom:calc(max(18px, env(safe-area-inset-bottom)) + 74px);z-index:3;flex-direction:column;align-items:flex-start;gap:6px}
.ro-emochip{display:flex;align-items:baseline;gap:8px;padding:9px 14px;border:0;border-radius:var(--radius-pill);background:var(--paper);box-shadow:var(--shadow-float);font-size:15px;color:var(--ink);cursor:pointer;animation:ro-up .22s cubic-bezier(.2,.9,.3,1) both}
.ro-emochip span{font-size:12px;color:var(--ink-soft);font-weight:700}
.ro-actrow{left:92px;right:92px}
.ro-act{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:block;line-height:52px;min-height:52px;padding:0 20px;border-radius:var(--radius-pill);box-shadow:var(--shadow-panel);font-size:16px;font-weight:800;animation:ro-pop .3s cubic-bezier(.3,1.6,.5,1)}
.ro-kbd{margin-left:10px;padding:1px 6px;border-radius:6px;background:rgba(255,255,255,0.22);font:inherit;font-size:12px}
@media (hover: none){.ro-kbd{display:none}}
.ro-jump{position:absolute;right:14px;bottom:max(18px, env(safe-area-inset-bottom));z-index:2;display:grid;place-items:center;width:64px;height:64px;padding:0;border:0;border-radius:50%;background:var(--paper);box-shadow:var(--shadow-panel);font:inherit;font-size:14px;font-weight:800;color:var(--ink);cursor:pointer;transition:transform .15s}
.ro-jump .ro-kbd{display:none}
@media (hover: hover){.ro-jump{width:auto;height:52px;padding:0 16px;border-radius:var(--radius-pill);display:inline-flex;align-items:center}.ro-jump .ro-kbd{display:inline}}
.ro-dlg{position:absolute;left:10px;right:10px;bottom:max(12px, env(safe-area-inset-bottom));z-index:5;margin:0 auto;max-width:540px;flex-direction:column;align-items:stretch;gap:8px;animation:ro-up .25s cubic-bezier(.2,.9,.3,1)}
.ro-dlg__name{align-self:flex-start;display:inline-flex;align-items:center;gap:8px;margin:0 0 -10px 14px;padding:5px 14px 12px 8px;border-radius:12px 12px 0 0;background:var(--sky-ink, #2f6f8f);color:#fff;font-size:15px;font-weight:800;letter-spacing:.08em;box-shadow:var(--shadow-float)}
.ro-dlg__name canvas{width:34px;height:34px;border-radius:50%;background:var(--sand-200)}
.ro-dlg__box{position:relative;display:block;width:100%;min-height:92px;padding:16px 52px 18px 18px;border:2px solid var(--ink);border-radius:14px;background:var(--paper);box-shadow:0 4px 0 var(--ink),var(--shadow-panel);text-align:left;cursor:pointer;color:var(--ink)}
.ro-dlg__text{font-family:var(--font-hand);font-size:23px;font-weight:500;line-height:1.2;white-space:pre-wrap}
.ro-dlg__next{position:absolute;right:10px;bottom:10px;display:grid;place-items:center;width:30px;height:30px;border-radius:8px;background:var(--coral);color:#fff;font-size:16px;font-weight:800;animation:ro-nudge 1s ease-in-out infinite}
@keyframes ro-nudge{50%{transform:translateX(3px)}}
.ro-dlg__choices{flex-direction:row;flex-wrap:wrap;align-items:stretch;gap:6px;max-height:248px;overflow-y:auto;padding:2px 2px 4px}
.ro-choice{flex:1 1 auto;justify-content:center;min-height:40px;padding:6px 15px;text-align:center;white-space:normal;line-height:1.25;font-size:14.5px;border-radius:999px;box-shadow:var(--shadow-hair)}
.ro-ask{gap:8px;align-items:center}
.ro-ask__in{flex:1;min-width:0;height:44px;padding:0 16px;border:2px solid var(--ink);border-radius:999px;background:var(--paper);color:var(--ink);font-family:inherit;font-size:16px}
.ro-ask__in:focus-visible{outline:3px solid var(--coral);outline-offset:2px}
.ro-ask__go{min-height:44px;border-radius:999px;padding:0 20px}
.ro-cover{position:absolute;inset:0;z-index:6;flex-direction:column;align-items:center;justify-content:space-between;padding:max(40px, env(safe-area-inset-top)) 20px max(34px, env(safe-area-inset-bottom));overflow:hidden;background:radial-gradient(120% 60% at 50% 104%,#fbefd6 0%,rgba(251,239,214,0) 62%),linear-gradient(180deg,#86c6e8 0%,#b9e1f2 46%,#e6f2ea 100%)}
.ro-cover__cloud{position:absolute;border-radius:999px;background:rgba(255,255,255,.7);filter:blur(3px)}
.ro-cover__planet{position:relative;flex:0 1 auto;min-height:0;max-width:min(94%,600px);max-height:56%;object-fit:contain;filter:drop-shadow(0 28px 26px rgba(40,70,95,.26))}
.ro-title--cover{color:#fff;text-shadow:0 2px 0 #e3d3b1,0 5px 0 #c2a676,0 16px 30px rgba(40,70,95,.32)}
.ro-cover__sub{font-family:var(--font-hand);font-size:26px;line-height:1.1;color:#23485f}
.ro-cover__foot{font-size:12.5px;font-weight:700;letter-spacing:.04em;color:#3d5f73;text-align:center}
.ro-begin--cover{min-width:220px;height:62px;font-size:22px;letter-spacing:.18em;padding-left:calc(34px + .18em)}
@media (prefers-reduced-motion: no-preference){.ro-cover__planet{animation:ro-float 7s ease-in-out infinite}.ro-cover__cloud{animation:ro-drift 26s ease-in-out infinite alternate}}
@keyframes ro-float{50%{transform:translateY(-10px) rotate(1.2deg)}}
@keyframes ro-drift{to{transform:translateX(26px)}}
.ro-dlg__x{position:absolute;top:0;right:4px}
.ro-sheet{position:absolute;left:8px;right:8px;bottom:max(8px, env(safe-area-inset-bottom));margin:0 auto;width:auto;max-width:480px;max-height:76%;overflow-y:auto;flex-direction:column;z-index:5;animation:ro-up .28s cubic-bezier(.2,.9,.3,1)}
.ro-tablet{background:repeating-linear-gradient(180deg,var(--paper) 0 31px,rgba(169,141,99,.22) 31px 32px),var(--paper)}
.ro-story{display:flex;flex-direction:column;align-items:flex-start;gap:0;width:100%;padding:4px 2px;border:0;background:none;text-align:left;cursor:pointer;color:var(--ink)}
.ro-story__t{font-family:var(--font-hand);font-size:21px;line-height:1.15}
.ro-story__w{font-size:12px;font-weight:700;color:var(--ink-soft)}
.ro-story.is-done .ro-story__t{color:var(--coral-deep)}
.ro-story.is-now .ro-story__t{text-decoration:underline;text-decoration-color:var(--coral);text-decoration-thickness:2px;text-underline-offset:3px}
@keyframes ro-up{from{transform:translateY(24px);opacity:0}to{transform:none;opacity:1}}
@keyframes ro-pop{from{transform:scale(.85);opacity:0}to{transform:none;opacity:1}}
.w-msg.is-plain > span{background:var(--coral-tint);color:var(--coral-deep);font-weight:700}
.w-chip.is-here{background:var(--coral-tint);color:var(--coral-deep)}
.ro-range{width:100%;accent-color:var(--coral);height:28px}
.ro-sheet .w-postcard--back{grid-template-columns:minmax(0,1fr) 96px;gap:12px;padding:14px}
.ro-sheet .w-postcard__story{font-size:19px;line-height:1.25;overflow:visible}
.ro-sheet .w-postcard__line{font-size:16px}
@media (max-width:360px){.ro-sheet .w-postcard--back{grid-template-columns:1fr}}
@media (prefers-reduced-motion: reduce){.ro-sheet,.ro-act,.ro-dlg,.ro-emochip,.ro-begin,.ro-dlg__next{animation:none}}
</style>
</helmet>
''' + mk.strip('\n') + '''
</x-dc>
<script type="text/x-dc" data-dc-script data-props=\'''' + json.dumps(props, separators=(',', ':')) + '''\'>
''' + script.strip('\n') + '''
</script>
</body>
</html>
'''
OUTP = '/home/claude/roman/project/' + ('Roma3D.dc.html' if MODE3D else 'Roma.dc.html')
open(OUTP, 'w', encoding='utf-8').write(html)
print(os.path.basename(OUTP), len(html.encode()), 'bytes; people', len(ROME), 'spots', SPOT['start'], SPOT['courier'])
for p in ROME: print(p['id'], p['spot'])
