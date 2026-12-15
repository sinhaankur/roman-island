# codex.py: the scroll chest. Eras, schools and thinkers as a drill-down, written to explain what each philosophy is.
import json, re
SRC = '/home/claude/roman/src/'
MINDS = json.loads(re.search(r'const MINDS = (\{.*?\});\n', open(SRC + 'minds.js', encoding='utf-8').read(), re.S).group(1))
SCHOOLS = [
 dict(id='a', name='The Academy', alt='Platonists', col='#5b84c4', start=-387, founder='Plato', place='the grove of Academus, outside Athens',
      what='Philosophy as a search for what never changes. Plato taught that the things we see are passing copies of perfect patterns, the Forms, which only reason can grasp. Caring for your soul means turning it from shadows toward the truth. Later heads of the school became sceptics, and much later Plotinus turned Plato into a philosophy of the One.',
      ideas=[['Forms', 'perfect, unchanging patterns (justice, beauty, the circle) that things in the world only copy'], ['The cave', 'most people mistake shadows for reality; education turns the whole soul toward the light'], ['The soul', 'the real you is your soul, and it matters more than wealth or reputation'], ['Probability', 'the later Academy: no certainty, so act on what is most persuasive']],
      tryit='Take a word you use every day, such as fair or brave. Write a definition, then look for one case that breaks it. Fix the definition and try again.',
      rome='Cicero called himself an Academic and wrote its arguments in Latin. Plotinus taught in Rome in the 3rd century, and his Neoplatonism shaped Augustine and the late schools.'),
 dict(id='l', name='The Lyceum', alt='Peripatetics', col='#8a7458', start=-335, founder='Aristotle', place='the Lyceum gymnasium, Athens',
      what='Philosophy that starts from what you can observe. Aristotle collected and sorted everything, from animals and constitutions to arguments, and explained each thing by its causes and its purpose. For people, the purpose is flourishing: a whole life of acting well, guided by reason. His students were called Peripatetics, after the covered walk where they talked.',
      ideas=[['Four causes', 'to explain a thing, say what it is made of, its form, what made it, and what it is for'], ['Virtue is a mean', 'courage sits between cowardice and recklessness, and you learn it by practice'], ['Political animal', 'humans flourish only in a community with laws and friends'], ['Logic', 'the syllogism: if all A are B and all B are C, then all A are C']],
      tryit='Pick a habit you want, such as generosity. Name its two extremes, too much and too little, and describe what the middle looks like today.',
      rome='Sulla brought Aristotle’s library to Rome in 86 BCE, and Andronicus of Rhodes edited the works we still read. Alexander of Aphrodisias explained them around 200 CE.'),
 dict(id='s', name='The Stoa', alt='Stoics', col='#c99a2e', start=-300, founder='Zeno of Citium', place='the Painted Stoa, a colonnade in the Agora of Athens',
      what='Virtue is the only true good. The cosmos is run by reason, the logos, and a good life is one lived in agreement with that reason. Health, money and fame are preferred but not good in themselves. Your judgements are up to you; the world is not. Strong emotions come from false judgements, so you can train them.',
      ideas=[['Only virtue is good', 'wisdom, justice, courage and self-control; everything else is indifferent'], ['What is up to us', 'our judgements and choices are ours; bodies, property and reputation are not'], ['Citizen of the world', 'every human shares reason, so all people are one community'], ['Training', 'daily exercises: review the day, imagine losses, notice your impressions']],
      tryit='Seneca’s evening review. Tonight ask three questions: what did I do well, what did I do badly, what will I do better tomorrow?',
      rome='Rome’s favourite philosophy. Panaetius made it practical for statesmen, Seneca wrote letters on it, Epictetus taught it as a freed slave, and the emperor Marcus Aurelius lived by it.'),
 dict(id='g', name='The Garden', alt='Epicureans', col='#7e9a5b', start=-306, founder='Epicurus', place='a house and garden just outside Athens',
      what='Pleasure is the goal of life, but pleasure means no pain in the body and no fear in the mind, not luxury. Everything is made of atoms moving in empty space; the gods exist but do not meddle, and death is simply the end of feeling. So there is nothing to fear. Live simply among friends, away from politics.',
      ideas=[['The four-part cure', 'do not fear the gods; do not worry about death; the good is easy to get; the bad is easy to endure'], ['Atoms and void', 'nature works by itself, with no plan and no punishing gods'], ['Kinds of desire', 'natural and necessary (bread), natural but unnecessary (fine food), empty (fame)'], ['Friendship', 'of all the things wisdom gives for a happy life, friendship is the greatest']],
      tryit='List five things you want this week. Mark each one necessary, natural but not necessary, or empty. Notice which ones would actually calm you.',
      rome='Lucretius explained it in a long Latin poem, On the Nature of Things. Philodemus taught it at a villa in Herculaneum, where the ash of Vesuvius preserved his library.'),
 dict(id='k', name='The Sceptics', alt='Pyrrhonists', col='#9b7fc4', start=-330, founder='Pyrrho of Elis', place='Elis, in the Peloponnese',
      what='For almost every argument there is an equally strong argument against it. So the wise person suspends judgement on hidden questions, and finds that calm follows. Sceptics still live normally, guided by how things appear, by custom and by the needs of the body.',
      ideas=[['Equal force', 'set argument against argument until neither side wins'], ['Suspension', 'epochē: hold back from saying how things really are'], ['Calm', 'tranquillity follows suspension, the way a shadow follows a body'], ['Live by appearances', 'eat when hungry, keep the customs, practise a craft']],
      tryit='On a question people argue about, write the best case for each side before you decide. If they are equally strong, notice what it feels like not to decide.',
      rome='Romans met scepticism mostly through the Academy: Carneades argued both sides of justice in Rome in 155 BCE. Sextus Empiricus wrote down the Pyrrhonist method around 200 CE.'),
 dict(id='y', name='The Cynics', alt='the dog philosophers', col='#b0715a', start=-400, founder='Antisthenes and Diogenes', place='the streets of Athens and Corinth',
      what='Live by nature, not by custom. Cynics owned almost nothing, said what they thought to anyone, even kings, and trained themselves with hardship. Virtue is enough for happiness; wealth, status and manners are chains. They were called dogs (kynēs) for living shamelessly in public.',
      ideas=[['Nature over custom', 'test every rule: does nature need it?'], ['Self-sufficiency', 'need little, and nothing can be taken from you'], ['Free speech', 'parrēsia: tell the truth to anyone'], ['Citizen of the world', 'Diogenes said he belonged to the whole cosmos, not one city']],
      tryit='Spend one day without one comfort you think you need. Note whether you missed it, or only the habit of it.',
      rome='Zeno, founder of the Stoa, learned from the Cynic Crates. In imperial Rome, Cynic street preachers were a common sight, and Epictetus held up Diogenes as a model.'),
 dict(id='x', name='Science at Alexandria', alt='the Museum and Library', col='#4b9a96', start=-290, founder='the Ptolemies', place='the Museum and Library of Alexandria, in Egypt',
      what='Philosophy as measuring the world. Scholars at the Museum used geometry and careful observation to find the size of the Earth, map the known world and model the motions of the planets. It is where natural philosophy became something like science.',
      ideas=[['Earth’s size', 'Eratosthenes compared noon shadows in two cities to work out the Earth’s circumference'], ['Maps with coordinates', 'Ptolemy listed places by latitude and longitude'], ['The heavens by geometry', 'Ptolemy’s model of circles within circles predicted the planets for 1,400 years'], ['A library of everything', 'collect every book, compare copies, correct the text']],
      tryit='At noon on a sunny day, measure the length of a stick’s shadow and the stick. That ratio is the angle Eratosthenes used.',
      rome='Egypt became Roman in 30 BCE. Ptolemy did his work in Roman Alexandria in the 2nd century CE.'),
 dict(id='c', name='Late Latin writers', alt='Christian philosophers', col='#c8644a', start=350, founder='Ambrose, Augustine, Boethius', place='Milan, Carthage and Rome',
      what='As the empire turned Christian, thinkers joined Plato’s philosophy to their faith. They asked about the soul, free will, evil and time, and looked inward to find truth. Boethius tried to carry Greek logic into Latin before it was forgotten in the West.',
      ideas=[['Look within', 'Augustine: truth is found by turning inward, not outward'], ['Free will', 'evil comes from choices turning away from the good, not from a second god'], ['Fortune’s wheel', 'Boethius: luck gives and takes; only the inner good is safe'], ['Faith and reason', 'believe in order to understand, and reason to understand better']],
      tryit='Augustine wrote his life as a conversation. Write one paragraph about a choice you made: what did you want, and what did you actually love?',
      rome='They wrote as the Western empire fell. Augustine’s City of God answered the sack of Rome in 410; Boethius wrote his Consolation in prison in 524.'),
]
EXTRA = {'diogenes': dict(n='Diogenes of Sinope', s='y', b=-404, d=-323, wh='Athens and Corinth', nw='Lived in a storage jar, owned a cup, and threw it away when he saw a boy drink from his hands.',
         w='He had little interest in theories of the cosmos. Nature is enough; customs are the trouble.', k='By living it: test every custom against nature and see what survives.',
         l='Need nothing, fear nothing, and tell the truth to anyone, even Alexander the Great.', m='He argued with actions: carrying a lamp in daylight, looking for an honest man.')}
IN_ROME = {'carneades': -155, 'panaetius': -140, 'cicero': -50, 'lucretius': -57, 'seneca': 60, 'epictetus': 85, 'hadrian': 130, 'marcus': 170, 'plotinus': 260, 'boethius': 510}
IN_ATHENS = {'socrates': -420, 'plato': -380, 'aristotle': -340, 'diogenes': -350, 'epicurus': -300, 'zeno': -290}
def thinkers():
    out = {}
    for k, v in list(MINDS.items()) + list(EXTRA.items()):
        if k == 'hadrian': continue
        b, d = int(v['b']), int(v['d'])
        ideas = v.get('i'); ideas = json.loads(ideas.replace("'", '"')) if isinstance(ideas, str) and ideas.startswith('[') else (ideas or [])
        steps = v.get('st'); steps = json.loads(steps.replace("'", '"')) if isinstance(steps, str) and steps.startswith('[') else (steps or [])
        out[k] = dict(n=v.get('n', k.title()), s=v['s'], b=b, d=d, wh=v.get('wh', ''), nw=v.get('nw', ''), w=v.get('w', ''), k=v.get('k', ''), l=v.get('l', ''), m=v.get('m', ''),
                      ideas=ideas if isinstance(ideas, list) else [], at=v.get('at', ''), st=steps if isinstance(steps, list) else [], c=v.get('c', ''), meet=IN_ROME.get(k), athens=IN_ATHENS.get(k))
    return out
def codex(levels):
    return dict(schools=SCHOOLS, th=thinkers(), eras=[dict(n=L['n'], name=L['name'], y0=max(L['y0'], -753) if L['n'] != 'I' else -753, y1=L['y1'], idea=L['idea'], col=L['col'], ev=L['ev'], hero=L['hero']) for L in levels],
                what='Philosophy, from the Greek philosophia, means love of wisdom. Every school here tried to answer three questions: what is the world made of, how can we know anything, and how should we live? Rome met Greek philosophy in earnest in 155 BCE, when three philosophers came from Athens as ambassadors. From then on, Romans argued over which school was right, and lived by their answers.')
if __name__ == '__main__':
    T = thinkers(); print(len(T), [k for k, v in T.items() if not v['ideas']][:5], T['seneca']['ideas'][:1], T['seneca']['st'][:1])
