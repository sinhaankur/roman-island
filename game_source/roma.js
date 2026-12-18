// ROMA: a clay island of Rome to walk, phone first. Lucius carries letters between the thinkers of each age.
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, TAU = Math.PI * 2, YT = y => y < 0 ? -y + ' BCE' : y + ' CE';
let N, CELL, NX0, NZ0, PXU, CROP;
let RT, UP, TT, FW, FH;
let RH;
const CD0 = 4.6;   // how far the 3D camera sits behind Lucius: low and close, over the shoulder
let IS3D = false;   // true while the real 3D world is showing; the board switches at run time
const HAS3D = typeof Roma3D !== 'undefined' && typeof ROMA3D !== 'undefined' && typeof SCENES !== 'undefined' && !!(SCENES.urbs && SCENES.urbs.ASSET && SCENES.urbs.ASSET.ground);
const WD0 = Object.assign({ key: 'roma.v1', year: -50, nfolk: 18, folkR: 2.5, wanderR: 4.5, flocks: 3, birdR: 5, npig: 7, zdiv: 6.4, zmin: 52, zmax: 78, sky: ['#f4e7d3', '#d6e3dc', '#6f9f9b'] });
let WD;
const ERA0 = [[-753, -273, 'I', 'Ancestral custom', 'Rome keeps to the ways of the ancestors. No school of philosophy teaches here yet.'], [-272, -147, 'II', 'First contact', 'Greek teachers arrive with the conquests. In 155 BCE three Athenian philosophers lecture in Rome.'], [-146, -28, 'III', 'Philosophy in Latin', 'Cicero and Lucretius write Greek philosophy in Latin for Roman readers.'], [-27, 179, 'IV', 'Peace of Rome', 'Stoicism becomes a way to live a day: Seneca, Epictetus and an emperor, Marcus.'], [180, 311, 'V', 'Crisis', 'Plagues, civil wars and short reigns. Plotinus teaches the One in a house in Rome.'], [312, 529, 'VI', 'Faith and reason', 'Christian thinkers take up Plato. Boethius carries Aristotle into Latin.']];
let ERA;
// the weather: each kind sets targets that the sky eases toward
const WX = { clear: { la: 'Serenum', en: 'Clear', cloud: 0.06, rain: 0, fog: 0, wind: 0.15, snow: 0, storm: 0 }, cloudy: { la: 'Nubilum', en: 'Cloudy', cloud: 0.72, rain: 0, fog: 0.08, wind: 0.35, snow: 0, storm: 0 },
  rain: { la: 'Pluvia', en: 'Rain', cloud: 0.88, rain: 0.7, fog: 0.22, wind: 0.3, snow: 0, storm: 0 }, storm: { la: 'Tempestas', en: 'Storm', cloud: 1, rain: 1, fog: 0.3, wind: 0.95, snow: 0, storm: 1 },
  fog: { la: 'Nebula', en: 'Fog', cloud: 0.45, rain: 0, fog: 1, wind: 0.05, snow: 0, storm: 0 }, wind: { la: 'Ventus', en: 'Windy', cloud: 0.32, rain: 0, fog: 0, wind: 1, snow: 0, storm: 0 },
  snow: { la: 'Nix', en: 'Snow', cloud: 0.8, rain: 0, fog: 0.28, wind: 0.2, snow: 1, storm: 0 } };
const WX_KEYS = ['clear', 'cloudy', 'rain', 'storm', 'fog', 'wind', 'snow'], WX_PARTS = ['cloud', 'rain', 'fog', 'wind', 'snow', 'storm'];
const eraOf = y => ERA.find(e => y >= e[0] && y <= e[1]) || ERA[5];
const EMOTES = [['Salve!', 'Hello'], ['Gratias!', 'Thank you'], ['Sequere me!', 'Follow me'], ['Quid agis?', 'How are you?']];
const EMO_REPLY = [[['Salve!', 'Hello!'], ['Ave, amice!', 'Greetings, friend!'], ['Salve, Luci!', 'Hello, Lucius!']], [['Libenter!', 'Gladly!'], ['Nihil est.', 'It is nothing.']], [['Sequor!', 'I am coming!'], ['Quo vadis?', 'Where are you going?']], [['Bene, gratias!', 'Well, thanks!'], ['Fessus sum.', 'I am tired.'], ['Optime!', 'Very well!']]];
const FOLKV0 = ['togaA', 'togaB', 'himA', 'himB', 'tunA', 'tunB', 'womA', 'womB', 'womC', 'tunC'];
let FOLKV;
const FOLK_SAY0 = [['Grain ships from Egypt are unloading down at the Emporium.', -100, 9999], ['The Senate meets in the Curia this morning.', -753, 9999], ['I am off to the baths before the crowds.', -150, 9999], ['The Vestal Virgins keep the fire of Rome burning in the round temple.', -700, 9999], ['Water comes in on the arches of the aqueduct, all the way from the hills.', -144, 9999],
  ['Carts may only enter the city at night now. Julius Caesar made it law.', -45, 9999], ['They say the opening games at the new amphitheatre lasted a hundred days.', 80, 200], ['Have you stood under the new dome? There is a hole in the top, open to the sky.', 126, 9999], ['A new emperor again. That is the third this year.', 235, 284], ['The bishop says the old temples will close.', 380, 529],
  ['Fresh bread from the bakery on the Aventine!', -300, 9999], ['Mind the geese on the Capitol. They once saved the city, so they think they own it.', -390, 9999], ['My cousin sails for Athens to study. Every good family sends a son now.', -120, 250], ['A triumph comes down the Sacred Way tomorrow.', -300, 300]];
let FOLK_SAY, SCN = null;
// the scenes of the game, each with its own clay plate, walk grid, people and letters: Lucius' house (domus) and the city (urbs)
let META, ROME, LETTERS, SPOT, HOT, OPENING, SIGNS, TALK, SOUND, ASSET, WORLD, ROLES, PLACES;
const ROME_ALL = () => SCENES.urbs.ROME.concat(SCENES.domus ? SCENES.domus.ROME : []);
function useScene(k) { const S = SCENES[k]; SCN = k; META = S.META; ROME = S.ROME; LETTERS = S.LETTERS; SPOT = S.SPOT; HOT = S.HOT; OPENING = S.OPENING; SIGNS = S.SIGNS; TALK = S.TALK; SOUND = S.SOUND; ASSET = S.ASSET; WORLD = S.WORLD; ROLES = S.ROLES; PLACES = S.PLACES;
  N = META.nav.n; CELL = META.nav.cell; NX0 = META.nav.x0; NZ0 = META.nav.z0; PXU = META.px; CROP = META.crop; RT = META.right; UP = META.up; TT = META.T; FW = META.fwd; FH = META.fh; { const l = Math.hypot(RT[0], RT[2]); RH = [RT[0] / l, RT[2] / l]; }
  WD = Object.assign({}, WD0, WORLD || {}, { key: 'roma.game.v1' }); ERA = ERA0; FOLKV = WD.folkv || FOLKV0; FOLK_SAY = WD.folkSay || FOLK_SAY0; }
useScene(typeof START_SCENE !== 'undefined' ? START_SCENE : 'urbs');

// the question engine: nine questions, each answered school by school (and by ordinary Romans)
const QE = {"topics":[{"id":"death","q":"What happens when we die?","k":["death","die","dead","dying","afterlife","after life","soul","mortal","grave","ghost","funeral"],"c":"Death"},{"id":"happy","q":"What makes a life happy?","k":["happy","happiness","good life","joy","pleasure","meaning","purpose","live well","how should i live","content"],"c":"A happy life"},{"id":"gods","q":"Do the gods care about us?","k":["god","jupiter","pray","religion","divine","temple","sacrifice","creat","heaven","evil"],"c":"The gods"},{"id":"wealth","q":"Is it good to be rich?","k":["money","rich","wealth","poor","gold","coin","property","greed","luxury","pay"],"c":"Money"},{"id":"anger","q":"What should I do with anger?","k":["anger","angry","rage","fear","afraid","emotion","feeling","calm","sad","grief","insult","revenge"],"c":"Anger"},{"id":"fate","q":"Is everything fated?","k":["fate","destiny","free will","choice","choose","luck","fortune","stars","future","chance","astrolog","horoscope"],"c":"Fate"},{"id":"truth","q":"Can we be sure of anything?","k":["truth","true","know","knowledge","sure","certain","proof","prove","senses","real","doubt","wrong","believe"],"c":"Truth"},{"id":"friend","q":"What is a friend?","k":["friend","love","lonely","alone","family","trust","company","together"],"c":"Friendship"},{"id":"equal","q":"Are all people equal?","k":["slave","equal","women","woman","freed","citizen","rank","justice","fair","barbarian","master","girl"],"c":"Equality"}],"ans":{"death":{"a":["The soul is not the body. Philosophy is practice for dying: it frees the soul to see clearly.","What grasps unchanging things, like number and justice, cannot itself be a thing that rots."],"l":["The soul is the life of the body, as sight is the life of the eye. I do not expect it to sail away whole.","Study living things and you find soul and body always together. Only pure thought might be different."],"s":["Death is natural, and nothing natural is evil. The fear of it is a judgement, and judgements are ours to change.","You did not suffer before you were born. What matters is to live well today, not to live long."],"g":["Death is nothing to us. When we are, death is not; when death is, we are not.","Good and bad lie in feeling, and death is the end of feeling. So nothing bad is left to meet."],"k":["Some say the soul survives, some say it ends. The arguments weigh the same, so I do not decide.","Not deciding brings calm. It is the people who are sure who are afraid."],"y":["Throw my body to the dogs. If I feel nothing, what harm can their teeth do?","We fear death because we cling to things. Own nothing, and there is little to lose."],"x":["I can measure stars and bodies; I cannot measure a soul. But the physicians here traced the nerves to the brain.","Herophilus opened bodies and found that thought and movement run through the brain, not the heart."],"c":["The soul does not die. It was made for God, and it is restless until it rests in him.","Even in a prison cell, no tyrant can take the good that lies within a person."],"f":["We bury our dead by the road and bring them wine at the Parentalia. They are the Manes now; treat them well.","It is what our fathers did. Though many tombs say: I was not, I was, I am not, I do not care."]},"happy":{"a":["Happiness is a well-ordered soul: reason guiding, spirit helping, appetite obeying.","A city at war with itself is miserable, and so is a soul. Justice is the health of the soul."],"l":["Happiness is a whole life of activity in accord with virtue, with enough friends, health and means.","Each thing has a work to do. Ours is reason, so living well is thinking and acting well, as a habit."],"s":["Virtue alone is enough for happiness. Health and wealth are to be preferred, but they are not needed.","Whatever can be taken from you cannot be the good. Your character cannot be taken."],"g":["Pleasure is the goal, but the quiet kind: a body without pain and a mind without fear.","Bread, water and friends satisfy the natural desires. Empty desires for fame and riches never end."],"k":["We wanted truth to bring us calm. We found calm when we stopped insisting on answers.","Like the painter Apelles, who threw his sponge at the picture in despair and so got the horse's foam right."],"y":["Live according to nature: need little, speak freely, be ashamed of nothing natural.","A child drinking from cupped hands shamed the first of us into throwing away his cup."],"x":["For me, joy is understanding: a proof that holds, an eclipse foretold to the hour.","They say Archimedes was so deep in a diagram that he did not notice his city fall."],"c":["No one is happy who lacks what he loves, or who can lose it. Only what cannot be lost will do.","Fortune's wheel turns. So the highest good must lie beyond her reach, and that is God."],"f":["A full granary, healthy children, a good name, and the baths on a hot day. What else?","A tombstone on the road says it: baths, wine and love ruin our bodies, but they are what make life."]},"gods":{"a":["The divine is good, and the cause only of good things. The poets' tales of jealous, quarrelling gods are false.","Beyond all good things is the Good itself, which gives them being as the sun gives light."],"l":["There is a first mover: eternal, thinking, moved by nothing. It thinks the best of all things, and takes no notice of us.","Every motion has a cause. The chain cannot run back for ever, so something moves others without being moved."],"s":["God is the reason that runs through all things, like honey through a comb. Providence orders the whole, and you are part of it.","The order of the seasons and the stars is no accident. A spark of that same reason is in you."],"g":["The gods exist, blessed and deathless, and for that very reason they do not trouble themselves with us.","Anger and favour are signs of weakness. Thunder is atoms, not Jupiter's temper."],"k":["I follow the customs and say that the gods exist. Whether the arguments prove it, I cannot settle.","Every school describes the gods differently. With no judge between them, I hold back."],"y":["Good people are the image of the gods. That is temple enough.","Men pray for health at the altar, and then feast themselves sick at the same altar."],"x":["The heavens move by number, and number can be learned. One of us measured the whole Earth with a shadow and a well.","At noon in Syene the sun stands overhead; in Alexandria it casts a shadow of one fiftieth of a circle. The rest is geometry."],"c":["One God made all things good and cares for each. Evil is not a thing; it is a lack of good, as darkness is a lack of light.","I asked where evil comes from. It is the will turning away from the higher good toward the lower."],"f":["Give the gods their due and they give us ours. A little incense for the Lares each morning costs nothing.","Do ut des: I give so that you may give. Rome grew great by keeping its vows."]},"wealth":{"a":["In the just city the guardians own nothing. Gold in the purse corrupts the gold in the soul.","Where rich and poor pull apart, one city becomes two cities at war."],"l":["Wealth is a tool, not a goal. Generosity sits between wastefulness and meanness.","A tool has a limit set by its job. Money-making for its own sake has no limit, so it is against nature."],"s":["Wealth is an indifferent thing: fine to have, fine to lose. I may own it; it must not own me.","Set aside some days of plain bread and a rough cloak, and ask yourself: is this what I was afraid of?"],"g":["The wealth that nature asks for is small and easy to get. The wealth of empty opinion runs on without end.","If you want to make a man rich, do not add to his money. Take away from his desires."],"k":["Is wealth good? The rich say yes, the Cynics say no. I see only that both lose sleep over it.","Believe a thing is good by nature and you chase it in fear. Hold back the belief, and you are less troubled."],"y":["A cloak for a blanket, a jar for a house. When a king offers you anything, ask him to stand out of your sun.","Love of money is the mother-city of every evil."],"x":["The kings of Egypt spent their gold on a Library and a Museum. That was wealth well used.","Every ship in the harbour was searched for books to copy. Knowledge that is kept is knowledge multiplied."],"c":["Riches are not evil, but the love of them binds the heart. Use the things of the world; do not rest in them.","Rome was sacked in 410 and its gold was carried off. What can be looted was never truly ours."],"f":["Money is good! Ask any shopkeeper. A floor in Pompeii says it in mosaic: Salve lucrum, welcome, profit.","With money you buy your freedom, a tomb with your name on it, and a schoolmaster for your son."]},"anger":{"a":["Anger is the spirited part of the soul. It should be reason's watchdog, never its master.","A dog that knows a friend from a stranger is useful. One that bites everybody is not."],"l":["Be angry with the right person, to the right degree, at the right time, for the right reason. That is hard.","To feel nothing when you are wronged is slavish; to rage at everything is wild. Virtue is the middle."],"s":["Anger is a short madness. Refuse the first judgement, 'I have been wronged', and it never begins.","The best cure is delay. And each night go over the day: which fault of mine did I mend?"],"g":["Anger at a real wrong is natural and brief. The anger that enjoys revenge is an empty desire.","It hurts the angry person most. Weigh the pain against the pleasure before you act."],"k":["It appears to me that I am angry; that much I grant. That the thing is truly terrible, I do not add.","The feeling is one burden. The belief that it is bad by nature is a second. We carry only the first."],"y":["When a man struck one of us, he only said: I did not know I should walk out in a helmet.","Insults hurt only those who need to be admired. I train to need nothing."],"x":["The physicians blame too much yellow bile. I say: follow the stars for an hour and see what is left of your quarrel.","Ptolemy wrote that when he traces the paths of the stars, his feet no longer touch the earth."],"c":["Be angry and do not sin. Anger is a splinter; left alone, it grows into the beam of hatred.","So settle it before the sun goes down. We ask to be forgiven as we forgive."],"f":["Shout, then share a cup of wine. A quarrel in the street is forgotten by the Saturnalia.","Or scratch it on a wall instead. The walls of Pompeii are full of it."]},"fate":{"a":["In the old story of Er, each soul chooses its next life. The blame is the chooser's; god is blameless.","So learn to tell a good life from a bad one. That is the most important study there is."],"l":["What happens tomorrow is not yet settled. There may be a sea battle, or there may not.","If everything were fixed, there would be no point in thinking over what to do. But we do, and it works."],"s":["Fate leads the willing and drags the unwilling. Like a dog tied to a cart: run with it, or be pulled.","Events are fated; your assent is your own. A cylinder rolls because it is pushed, but also because of its shape."],"g":["Atoms sometimes swerve a little. So nothing is chained, and our will is our own.","Better to believe the old tales about the gods than to be a slave to the fate of the natural philosophers."],"k":["The astrologers say the stars decide. Then did all who died in one battle share a horoscope?","And twins born together live different lives. The claim runs ahead of the evidence."],"y":["Fortune can take my jar. I set courage against fortune, nature against custom, reason against passion.","The one with nothing to lose is the one fate cannot threaten."],"x":["The stars keep exact time, and I can foretell an eclipse. Whether they rule your marriage is another question.","Ptolemy himself wrote that reading the stars for human lives is far less sure than astronomy."],"c":["God foresees everything, and still we choose freely. He sees all of time at once, as you see a man walking now.","Seeing a thing does not force it. God's knowing is not before the act; it is an eternal present."],"f":["Fortuna has a wheel and a rudder. So we wear a charm, mind which foot crosses the door first, and hope.","One rich freedman kept a boy at the door just to shout: right foot first!"]},"truth":{"a":["The senses show us shadows on a cave wall. Knowledge is of the Forms, which only the mind sees.","No drawn circle is perfect, yet we know what a perfect circle is. We did not learn that from our eyes."],"l":["All knowledge starts with the senses. From many memories comes experience, and from experience a grasp of causes.","To know a thing is to know why it is so. So the Lyceum collects cases: 158 constitutions, hundreds of animals."],"s":["Some impressions are so clear that they grip the mind. The wise assent only to those.","We show it with the hand: open palm, an impression; a fist, a grasp; the fist held tight in the other hand, knowledge."],"g":["All sensations are true. Mistakes come from the opinions we add to them.","The oar in water looks bent, and it truly looks so. The mistake is to judge it broken without checking."],"k":["For every argument there is an equal argument against it. So I hold back, and go by how things appear.","Honey appears sweet to me; that I say. Whether it is sweet in its own nature, I do not claim."],"y":["Plato called man a featherless biped. So a plucked chicken was carried into his school: here is Plato's man.","Truth is shown by how you live, not by definitions. Lectures are cheap."],"x":["Measure, calculate, then check against the sky. Hipparchus compared old star records with his own and found the heavens slowly shift.","An argument can be clever and wrong. A measurement that anyone can repeat settles it."],"c":["Even if I am mistaken, I am. Of that I cannot doubt, so at least one truth is certain.","Truth is found by turning inward, where a light higher than my own mind does the teaching."],"f":["I trust what I see, what my father told me, and what the augur reads in the birds. Mostly the first.","A clever Greek can prove that snow is black. It does not get the bread baked."]},"friend":{"a":["Friends are drawn together by the good. Love begins with one beautiful face and climbs to beauty itself.","What we truly love in a friend is the good we see in them."],"l":["A friend is another self. Without friends no one would choose to live, though he had every other good.","Some friends are for use and some for pleasure. Only friendship for the sake of character lasts."],"s":["All people are fellow citizens of one great city. Treat the stranger as a relative.","We were made for one another, like hands, like feet, like the two rows of teeth."],"g":["Of all that wisdom provides for a happy life, the greatest by far is friendship.","We do not need our friends' help so much as the confidence that they would help."],"k":["I cannot prove what friendship is. I live it by custom and feeling, as everyone does.","We live by four guides: nature, feelings, customs and the crafts. No theory is needed to share bread."],"y":["Crates and Hipparchia gave away their wealth and shared one cloak and the open street.","A friend tells you the truth. Of tame animals, the flatterer bites worst."],"x":["At the Museum we eat at one table: astronomers, physicians, poets. Argument is our friendship.","Archimedes sent his proofs by letter to Eratosthenes here. Knowledge grows when it is shared."],"c":["A friend is half of my soul. When mine died, I became a puzzle to myself.","Love people as people, who must die. Then loss wounds, but it does not destroy."],"f":["A friend lends you oil, minds your stall, and comes to your funeral dinner.","That is why we pay into a burial club: so that no member goes to the grave alone."]},"equal":{"a":["People differ in their natures. But a woman with a guardian's nature should rule and be trained beside the men.","A female watchdog guards as well as a male. Nature and training matter, not sex."],"l":["My school has taught that some are slaves by nature. Others answer, even now, that it is only law and force.","That teaching was drawn from the households around us. Here custom dressed itself up as nature, and later readers said so."],"s":["The one you call your slave was born from the same seed and breathes the same air. Fortune made him a slave, not nature.","Reason is shared by all. A slave and an emperor have taught in this school, and they taught the same thing."],"g":["In the Garden, women and slaves study beside us. Mys, a slave, is one of our philosophers.","Anyone can feel pleasure and pain, so anyone can learn to live well."],"k":["In Persia one custom, in Rome another, in Egypt a third. Which of them is 'by nature'? I cannot find the judge.","When customs conflict and no proof settles it, I hold back, and I distrust anyone who is sure."],"y":["Sold as a slave and asked his trade, a Cynic answers: ruling men. Sell me to someone who needs a master.","I am a citizen of the world. Birth, rank and city are false coin."],"x":["Hypatia taught mathematics and philosophy in Alexandria, to pagans and Christians alike.","A proof does not ask who your father was. It asks only whether each step follows."],"c":["By nature, as God first made us, no one is the slave of another.","Yet we late writers accepted slavery as a result of sin and did not call for its end. We saw the wrong and left it standing."],"f":["My grandfather was a slave, my father a freedman, and I am a citizen with a shop. That is Rome.","A freed slave's son can vote and prosper. But the road is long, and it starts in chains."]}},"rival":{"s":"g","g":"s","a":"k","k":"a","l":"y","y":"l","x":"c","c":"x","f":"s"},"lead":{"a":"A Platonist would say:","l":"An Aristotelian would say:","s":"A Stoic would say:","g":"An Epicurean would say:","k":"A Sceptic would say:","y":"A Cynic would say:","x":"A scientist at Alexandria would say:","c":"A late Christian writer would say:","f":"Most people in the street would say:"},"voice":{"a":"a Platonist","l":"an Aristotelian","s":"a Stoic","g":"an Epicurean","k":"a Sceptic","y":"a Cynic","x":"a scientist","c":"a Christian philosopher"}};
const QSCH = {"carneades": "k", "panaetius": "s", "cicero": "k", "lucretius": "g", "seneca": "s", "epictetus": "s", "hadrian": "s", "marcus": "s", "plotinus": "a", "boethius": "c", "socrates": "a", "plato": "a", "aristotle": "l", "diogenes": "y", "epicurus": "g", "zeno": "s", "tutor": "s", "neighbour": "y"}, QLEAD = {"hadrian": "Ask. I am an emperor, not a philosopher, so I will give you the answers of the Stoics I have listened to.", "cicero": "Ask. I follow the sceptical Academy: I will tell you what seems most likely, and claim no more.", "socrates": "Ask. But I warn you, I usually answer with another question.", "carneades": "Ask. I will give you the sceptic's answer, and tomorrow, if you like, the opposite."};
class Component extends DCLogic {
  state = { view: 'diorama', scene: SCN, perf: '', title: true, dlg: null, typ: 0, sound: true, emote: false, nightOn: false, year: WD.year, ready: false, prog: 0, sheet: null, talk: null, thread: [], letter: null, delivered: {}, near: null, hint: true, toast: '', over: false, fail: false, placeInfo: null };
  setHost = el => { this.host = el; };
  setCanvas = el => { this.cv = el; };
  setGL = el => { this.glc = el; };
  setPortrait = el => { this.pc = el; if (el) requestAnimationFrame(() => this.drawPortrait()); };

  componentDidMount() {
    try { const s = JSON.parse(localStorage.getItem(WD.key) || 'null'); if (s) { const d = {}; Object.keys(s.delivered || {}).forEach(k => { d[k] = s.delivered[k] === true ? 2 : s.delivered[k]; }); this.setState({ coins: s.coins || 0, debs: s.debs || {}, book: s.book || {}, delivered: d, year: typeof s.year === 'number' ? s.year : WD.year, hint: !s.walked, sound: s.sound !== false, view: 'diorama' }); } } catch (e) {}
    this.rm = false; try { this.rm = matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
    this.tries = 0; this.t0 = performance.now(); this.fps = 60; this.ft = 16;
    // graphics tier: phones (coarse pointer) start light and are never asked to prove they cannot do full quality; the loop steps it down or up by itself
    try { this.coarse = !!(window.matchMedia && matchMedia('(pointer: coarse)').matches) || (navigator.maxTouchPoints > 1 && Math.min(screen.width, screen.height) < 820); } catch (_) { this.coarse = false; }
    window.__romaGame = this; this.tierFloor = this.coarse ? 1 : 0; this.tier = this.coarse ? 2 : 0;
    try { const sv = parseInt(localStorage.getItem('roma.tier' + (this.coarse ? 'm' : 'd')), 10); if (sv >= this.tierFloor && sv <= 3) this.tier = sv; } catch (_) {}
    this.boot();
  }
  componentWillUnmount() { this.dead = true; try { const g = this.R3 && this.R3.gl, x = g && g.getExtension('WEBGL_lose_context'); x && x.loseContext(); } catch (_) {} clearInterval(this.typI); try { if (this.au) this.au.ctx.close(); } catch (_) {} cancelAnimationFrame(this.raf); clearTimeout(this.bootT); clearTimeout(this.toastT); clearTimeout(this.yearT); clearTimeout(this.hintT); if (this.ro) this.ro.disconnect(); window.removeEventListener('keydown', this.onKey); window.removeEventListener('keyup', this.onKeyUp); }
  save(extra) { try { const o = Object.assign({ delivered: this.state.delivered, year: this.state.year, walked: !this.state.hint, sound: this.state.sound, view: this.state.view, coins: this.state.coins || 0, debs: this.state.debs || {}, book: this.state.book || {} }, extra || {}); localStorage.setItem(WD.key, JSON.stringify(o)); } catch (e) {} }
  saveAll() { this.save({ coins: this.state.coins || 0, debs: this.state.debs || {} }); }

  // ---------------------------------------------------------------- loading
  boot() {
    if (this.dead) return;
    if (!this.cv || !this.host) { if (++this.tries > 80) { this.setState({ fail: true }); return; } this.bootT = setTimeout(() => this.boot(), 100); return; }
    this.cx = this.cv.getContext('2d'); this.fl = document.createElement('canvas'); this.flx = this.fl.getContext('2d'); this.wb = document.createElement('canvas'); this.wbx = this.wb.getContext('2d');
    this.mk = document.createElement('canvas'); this.mkx = this.mk.getContext('2d'); this.sc2 = document.createElement('canvas'); this.sc2x = this.sc2.getContext('2d');
    this.keys = {}; this.ptrs = new Map(); this.joy = null; this.cache = {};
    this.initScene(null);
    this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(this.host); this.resize();
    window.addEventListener('keydown', this.onKey); window.addEventListener('keyup', this.onKeyUp);
    this.loadScene(p => { if (!this.dead) this.setState({ prog: p }); }, () => this.start());
  }
  // set up the walk grid, people and camera of the current scene; 'at' is where Lucius arrives, or the scene's start
  initScene(at) {
    this.nav = Uint8Array.from(atob(META.nav.data), c => c.charCodeAt(0));
    this.lnav = {}; META.later.forEach(L => { const b = Uint8Array.from(atob(L.nav), c => c.charCodeAt(0)); this.lnav[L.id] = new Uint16Array(b.buffer); });
    this.block = new Uint8Array(N * N);
    const sp = SPOT.start; let ax = sp[0], az = sp[2]; if (at) { const q = this.nearestWalk(at[0], at[1], 40); if (q) { ax = q[0]; az = q[1]; } }
    this.av = Object.assign(this.av || {}, { x: ax, z: az, y: this.hAt ? this.hAt(ax, az) : sp[1], dist: 0, flip: false, moving: false, wet: 0 }); this.dog = { x: ax + 0.5, z: az + 0.3, y: sp[1], dist: 0, flip: false, idle: 0 };
    this.Z = this.zNear(); this.ZT = this.Z; this.focus = this.platePt(this.av.x, this.av.y, this.av.z); this.overT = 0; this.path = null; this.goal = null; this.fx = []; this.reveal = {}; this.act = []; this.sky = null; this.spl = null; this.labels = [];
    this.folk = []; this.makeFolk(); this.birds = []; this.makeBirds(); this.pigeons = []; this.makePigeons(); this.errand = null;
  }
  // load the scene's pictures (kept once loaded, so going back is instant)
  loadScene(onProg, done) {
    const C = this.cache[SCN]; if (C) { Object.assign(this, C); setTimeout(done, 0); return; }
    let n = 0; const total = this.spr ? 4 : 5, keep = {}, tick = () => { n++; onProg && onProg(Math.round(n / total * 100)); if (n === total) { clearTimeout(slowT); this.cache[SCN] = keep; Object.assign(this, keep); done(); } };
    const slowT = setTimeout(() => { if (!this.dead && n < total) { try { console.warn('roma: scene ' + SCN + ' still loading, ' + n + ' of ' + total); } catch (_) {} this.toast('Still loading the pictures of this place (' + n + ' of ' + total + '). A slow connection can take a minute.'); } }, 20000);
    const img = (url, cb) => { const im = new Image(); im.decoding = 'async'; im.onload = () => { cb(im); tick(); }; im.onerror = () => { this.setState({ fail: true }); }; im.src = url; };
    img(ASSET.plate, im => { keep.plate = im; });
    if (ASSET.later) img(ASSET.later, im => { keep.later = im; }); else { keep.later = null; setTimeout(tick, 0); }
    if (!this.spr) img(SPRITE_URL, im => { this.spr = im; this.sprLv = [im]; try { for (let k = 1; k <= 2; k++) { const p = this.sprLv[k - 1], c = document.createElement('canvas'); c.width = Math.ceil(p.width / 2); c.height = Math.ceil(p.height / 2); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(p, 0, 0, c.width, c.height); this.sprLv.push(c); } } catch (e) {} });
    const grey = (url, cb) => fetch(url).then(r => { if (!r.ok) throw 0; return r.blob(); }).then(b => createImageBitmap(b)).then(bm => { const c = document.createElement('canvas'); c.width = bm.width; c.height = bm.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bm, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data, o = new Uint8Array(c.width * c.height); for (let i = 0; i < o.length; i++) o[i] = d[i * 4]; cb(o, c.width); tick(); }).catch(() => { tick(); });
    grey(ASSET.depth, (o, w) => { keep.dep0 = o; keep.depW = w; });
    if (ASSET.laterDepth) grey(ASSET.laterDepth, (o, w) => { keep.ldep = o; keep.ldepW = w; }); else { keep.ldep = new Uint8Array(1); keep.ldepW = 1; setTimeout(tick, 0); }
  }
  // walk from one scene to the other: the house and the city share the year, letters, purse and debates
  goScene(k, at, after) { if (!SCENES[k]) return; if (SCN === k) { after && after(); return; } if (IS3D) this.use3d(false);
    clearInterval(this.typI); this.setState({ sheet: null, dlg: null, talk: null, near: null, sceneLoad: true, sceneTo: k });
    const prev = SCN; useScene(k); this.initScene(at || null); this.resize();
    this.loadScene(null, () => { if (this.dead) return; this.occ = !!(this.dep0 && this.ldep); this.applyYear(this.state.year, true); this.av.y = this.hAt(this.av.x, this.av.z); this.dirty = true; this.setState({ sceneLoad: false, scene: k }); this.save({ scene: k });
      this.toast(k === 'domus' ? "Home. Mother is at the door, and Diodotus' scrolls are by the vine." : prev === 'domus' ? 'Down the Caelian hill and into the city.' : 'Rome.'); after && after(); }); }
  goHome = () => this.goScene('domus');
  goCity = () => this.goScene('urbs', SCN === 'domus' ? [7.6, 8.4] : null);
  eraIndex(y) { const i = ERA.findIndex(e => y >= e[0] && y <= e[1]); return i < 0 ? 0 : i; }
  loadPlanet(i) { if (typeof PLANET === 'undefined' || !PLANET.urls[i] || this.planets[i]) return; const im = new Image(); im.decoding = 'async'; this.planets[i] = { im: im, ok: false }; im.onload = () => { this.planets[i].ok = true; this.dirty = true; }; im.src = PLANET.urls[i]; }
  planetImg() { if (!this.planets) this.planets = {}; const i = this.eraIndex(this.state.year); this.loadPlanet(i); const P = this.planets[i]; if (P && P.ok) { this.lastPlanet = P.im; return P.im; } return this.lastPlanet || null; }
  boot3d() {
    let done = 0; const total = 4, tick = () => { done++; if (!this.dead) this.setState({ prog: Math.round(done / total * 100) }); if (done === total) this.start(); };
    const img = (url, cb) => { const im = new Image(); im.decoding = 'async'; im.onload = () => { cb(im); tick(); }; im.onerror = () => this.setState({ fail: true }); im.src = url; };
    img(ASSET.ground, im => { this.groundImg = im; }); img(ASSET.worldImg, im => { this.worldImg = im; });
    img(SPRITE_URL, im => { this.spr = im; this.sprLv = [im]; });
    img(ASSET.walk, im => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data; this.wmask = new Uint8Array(c.width * c.height); for (let i = 0; i < this.wmask.length; i++) this.wmask[i] = d[i * 4] > 127 ? 1 : 0; this.wmN = c.width; });
    this.plate = true; this.later = null; this.ldep = new Uint8Array(1); this.ldepW = 1; this.cd = CD0; this.cdT = CD0; this.yaw = -1.2; this.yawT = null; this.pitch = 0.5;
  }
  // ---- keeping the 3D view alive: a lost graphics context is rebuilt, a camera gone wrong is reset, and if the picture stays
  // blank the game says so and shows the diorama instead (the short code in the message says which of these happened)
  watch3d() { const c = this.glc; if (!c || c._rw) return; c._rw = 1;
    c.addEventListener('webglcontextlost', e => { e.preventDefault(); this.glLost = performance.now(); try { console.warn('roma3d: context lost'); } catch (_) {} });
    c.addEventListener('webglcontextrestored', () => { if (!this.dead) this.rebuild3d('L1'); }); }
  rebuild3d(code) { const was = !!this.r3d; let ok = false; this.glLost = 0; this.blank3 = 0;
    try { const E = new Roma3D(this.glc, ROMA3D, { ground: this.groundImg, sprites: this.spr, spriteMeta: SPR, world: typeof ROMA3D_WORLD !== 'undefined' ? ROMA3D_WORLD : null, worldImg: this.worldImg, tier: this.tier }); ok = !!E.ok; if (ok) { this.R3 = E; if (was) this.r3d = E; E.setYear(this.state.year); this.resize(); this.dirty = true; } } catch (e) {}
    try { console.warn('roma3d: rebuilt ' + code + ' ' + ok); } catch (_) {}
    if (ok) this.toast('The 3D view was reloaded (' + code + ').'); else this.drop3d(code); return ok; }
  drop3d(code) { this.R3 = null; if (IS3D) this.use3d(false); else this.r3d = null; this.toast('The 3D view stopped working on this device (' + code + '). Showing the diorama instead.'); }
  swapGL() { const o = this.glc; if (!o || !o.parentNode) return false; const c = document.createElement('canvas'); c.className = o.className; c.setAttribute('style', o.getAttribute('style') || ''); c.setAttribute('aria-hidden', 'true'); o.parentNode.insertBefore(c, o.nextSibling); this.glcNew = c; this.glc = c; this.watch3d(); return true; }
  fix3dCam(code) { const s = SPOT.start, av = this.av; av.x = s[0]; av.z = s[2]; av.y = this.hAt(s[0], s[2]); av.leap = null; this.dog.x = s[0] + 0.4; this.dog.z = s[2] + 0.3; this.camX = null; this.cd = CD0; this.cdT = CD0; this.pitch = 0.64; this.yaw = -1.2; this.yawT = null; this.path = null; this.ovX = null; if (this.state.over) this.setState({ over: false }); this.toast('The camera was reset to the Forum (' + code + ').'); }
  check3d(now) { const E = this.r3d, gl = E && E.gl; if (!gl) return; if (this.glcNew) this.glcNew.style.display = this.state.gl3 ? 'block' : 'none'; if (now - (this.w3t || 0) < 700) return; this.w3t = now;
    if (gl.isContextLost()) { if (!this.glLost) this.glLost = now; if (now - this.glLost > 3000) { this.glLost = now + 1e9; if (!(this.swapGL() && this.rebuild3d('L2'))) this.drop3d('L3'); } return; }
    const av = this.av, c = E.cam; if (![av.x, av.y, av.z, this.camX, this.camZ, this.cd, this.pitch, c.x, c.y, c.z, c.yaw, c.dist].every(v => v == null || isFinite(v))) { this.fix3dCam('N1'); return; }
    if (this.state.title || this.state.load3d || this.state.sceneLoad) { this.blank3 = 0; return; }
    const W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, px = new Uint8Array(4); let k0 = null, same = true;
    for (const [u, v] of [[0.2, 0.2], [0.8, 0.3], [0.5, 0.5], [0.3, 0.75], [0.75, 0.8]]) { gl.readPixels((W * u) | 0, (H * v) | 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const k = (px[0] << 16) | (px[1] << 8) | px[2]; if (k0 == null) k0 = k; else if (k !== k0) { same = false; break; } }
    if (!same) { this.blank3 = 0; return; } this.blank3 = (this.blank3 || 0) + 1; if (this.blank3 < 4) return; this.blank3 = 0; this.blankN = (this.blankN || 0) + 1;
    const hex = k0.toString(16).padStart(6, '0'); try { console.warn('roma3d: blank frame #' + hex + ' ' + JSON.stringify({ av: [av.x, av.y, av.z], cam: c, tier: this.tier, yr: this.state.year, err: gl.getError() })); } catch (_) {}
    if (this.blankN === 1) this.fix3dCam('U1-' + hex); else if (this.blankN === 2) this.rebuild3d('U2-' + hex); else this.drop3d('U3-' + hex); }
  start3d() {
    if (!this.glc || typeof Roma3D === 'undefined' || typeof ROMA3D === 'undefined') { try { console.error('roma3d: missing', !!this.glc, typeof Roma3D, typeof ROMA3D); } catch (_) {} this.setState({ fail: true }); return false; }
    this.r3d = this.R3 = new Roma3D(this.glc, ROMA3D, { ground: this.groundImg, sprites: this.spr, spriteMeta: SPR, world: typeof ROMA3D_WORLD !== 'undefined' ? ROMA3D_WORLD : null, worldImg: this.worldImg, tier: this.tier });
    this.watch3d();
    if (!this.r3d.ok) { this.err3d = this.r3d.err; try { console.error('roma3d: ' + this.r3d.err); } catch (_) {} this.setState({ fail: true }); return false; }
    this.r3d.setYear(this.state.year); this.resize(); this.gl = { k: 0 }; return true;
  }
  start() {
    if (this.dead || this.started) return; this.started = true; if (IS3D && !this.start3d()) return; this.occ = !!(this.dep0 && this.ldep); this.applyYear(this.state.year, true); setTimeout(() => { if (!this.dead) this.applyGoto(); }, 60);
    this.Z = this.zFit() * 0.98; this.focus = [CROP[2] / 2, CROP[3] / 2]; this.ZT = this.Z; this.night = 0; this.nightGoal = 0; this.auto = true; this.cycleT = performance.now(); this.rainA = 0; this.rainGoal = 0; this.rainNext = performance.now() + 80000; this.gossipT = performance.now() + 4000;
    this.loadMs = performance.now() - this.t0; setTimeout(() => { if (!this.dead) for (let i = 0; i < ERA.length; i++) this.loadPlanet(i); }, 4000); this.setState({ ready: true }); this.last = performance.now(); this.perfT = performance.now(); this.loop(); this.hintT = setTimeout(() => { if (!this.dead && this.state.hint) this.setState({ hint: false }); }, 12000);
  }
  resize() {
    if (this.r3d && this.host) { const w0 = this.host.clientWidth, h0 = this.host.clientHeight; if (w0 && h0) this.r3d.resize(w0, h0, Math.min(window.devicePixelRatio || 1, 2)); }
    if (!this.cv || !this.host) return; const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return;
    const d = Math.min(window.devicePixelRatio || 1, [2, 2, 1.5, 1.25][this.tier | 0], this.coarse ? 1.5 : 2); this.W = w; this.H = h; this.dpr = d;
    for (const c of [this.cv, this.fl, this.wb]) { const cw = Math.round(w * d), ch = Math.round(h * d); if (c.width !== cw) c.width = cw; if (c.height !== ch) c.height = ch; }
    this.sky = null; this.dirty = true;
  }
  zNear() { const w = this.W || 390, h = this.H || 844; return clamp(Math.min(w, h * 0.75) / WD.zdiv, WD.zmin, WD.zmax); }
  zFit() { return Math.min((this.W || 390) / (CROP[2] / PXU) * 1.02, (this.H || 844) / (CROP[3] / PXU) * 1.15); }

  // ---------------------------------------------------------------- the world: plate pixels, ground, walking map
  platePt(x, y, z) { const dx = x - TT[0], dy = y - TT[1], dz = z - TT[2]; return [META.pw / 2 + (dx * RT[0] + dy * RT[1] + dz * RT[2]) * PXU - CROP[0], META.ph / 2 - (dx * UP[0] + dy * UP[1] + dz * UP[2]) * PXU - CROP[1]]; }
  fdepth(x, z) { return x * FH[0] + z * FH[1]; }
  // ---- where Lucius can really get to in this age: a flood fill of the walk map from the scene's start
  inGrid(x, z) { return !!META.island && Math.hypot(x - META.island[0], z - META.island[1]) <= META.island[2] - 0.75; }
  buildReach() { const n = N * N; if (!this.reach || this.reach.length !== n) this.reach = new Uint8Array(n); const R = this.reach, nav = this.nav, bl = this.block; R.fill(0); this.standC = {};
    const ok = c => nav[c] < 255 && !bl[c], s = SPOT.start; let c0 = this.cellOf(s[0], s[2]);
    if (c0 < 0 || !ok(c0)) { c0 = -1; for (let k = 1; k < 50 && c0 < 0; k++) for (let a = 0; a < 16; a++) { const c = this.cellOf(s[0] + Math.cos(a / 16 * TAU) * k * CELL, s[2] + Math.sin(a / 16 * TAU) * k * CELL); if (c >= 0 && ok(c)) { c0 = c; break; } } }
    if (c0 < 0) return; const st = [c0]; R[c0] = 1;
    while (st.length) { const c = st.pop(), i = c % N, j = (c / N) | 0;
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const ni = i + di, nj = j + dj; if (ni < 0 || nj < 0 || ni >= N || nj >= N) continue; const q = nj * N + ni; if (R[q] || !ok(q)) continue; if (di && dj && !(ok(j * N + ni) || ok(nj * N + i))) continue; R[q] = 1; st.push(q); } }
    const av = this.av; if (av && this.inGrid(av.x, av.z)) { const c = this.cellOf(av.x, av.z); if (c < 0 || !R[c]) { const q = this.reachNear(av.x, av.z, 80) || [s[0], s[2]]; av.x = q[0]; av.z = q[1]; av.y = this.hAt(q[0], q[1]); av.leap = null; this.path = null; if (this.dog) { this.dog.x = q[0]; this.dog.z = q[1]; } } } }
  // the nearest ground to (x, z) that he can walk to
  reachNear(x, z, r) { const R = this.reach; if (!R) return [x, z]; const c = this.cellOf(x, z); if (c >= 0 && R[c]) return [x, z]; for (let k = 1; k < (r || 40); k++) for (let a = 0; a < 24; a++) { const px = x + Math.cos(a / 24 * TAU) * k * CELL, pz = z + Math.sin(a / 24 * TAU) * k * CELL, q = this.cellOf(px, pz); if (q >= 0 && R[q]) return [px, pz]; } return null; }
  // where a person or thing stands: its own place when Lucius can walk right up to it, otherwise the nearest ground he can reach
  standAt(key, x, y, z) { if (SCN !== 'urbs' || !this.reach || !this.inGrid(x, z)) return [x, y, z]; const C = this.standC || (this.standC = {}); if (C[key]) return C[key]; const q = this.reachNear(x, z, 60); let o = [x, y, z];
    if (q && Math.hypot(q[0] - x, q[1] - z) > 0.7) o = [q[0], this.hAt(q[0], q[1]), q[1]]; return C[key] = o; }
  standP(p) { return this.standAt('p:' + p.id, p.spot[0], p.spot[1], p.spot[2]); }
  standC0() { const c = SPOT.courier; return this.standAt('courier', c[0], c[1], c[2]); }
  cellOf(x, z) { const i = Math.floor((x - NX0) / CELL), j = Math.floor((z - NZ0) / CELL); return i < 0 || j < 0 || i >= N || j >= N ? -1 : j * N + i; }
  walkable(x, z) { if (IS3D && Math.hypot(x - META.island[0], z - META.island[1]) > META.island[2] - 0.75) return this.landAt(x, z); const c = this.cellOf(x, z); return c >= 0 && this.nav[c] < 255 && !this.block[c]; }
  landAt(x, z) { if (!this.wmask) return false; const W0 = ROMA3D_WORLD, n = this.wmN, i = Math.floor((x - META.island[0] + W0.half) / (2 * W0.half) * n), j = Math.floor((z - META.island[1] + W0.half) / (2 * W0.half) * n); return i >= 0 && j >= 0 && i < n && j < n && this.wmask[j * n + i] === 1; }
  // the height of the land beyond the city, from the world's height grid (bilinear), so Lucius walks over hills and beaches
  worldH(x, z) { const W0 = typeof ROMA3D_WORLD !== 'undefined' ? ROMA3D_WORLD : null; if (!W0 || !W0.hg) return 0.14; if (!this.hgA) { const bin = atob(W0.hg), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); this.hgA = new Uint16Array(u.buffer); }
    const n = W0.hgN, f = (v, o) => (v - o + W0.half) / (2 * W0.half) * n - 0.5, fx = clamp(f(x, META.island[0]), 0, n - 1.001), fz = clamp(f(z, META.island[1]), 0, n - 1.001), i = fx | 0, j = fz | 0, a = fx - i, b = fz - j, H = (ii, jj) => this.hgA[jj * n + ii] / 10000 - 2;
    return Math.max(0.04, (H(i, j) * (1 - a) + H(i + 1, j) * a) * (1 - b) + (H(i, j + 1) * (1 - a) + H(i + 1, j + 1) * a) * b); }
  hAt(x, z) { if (IS3D) { const dd = Math.hypot(x - META.island[0], z - META.island[1]); if (dd > META.island[2] - 0.75) return dd > META.island[2] + 0.2 ? this.worldH(x, z) : 0.3; } { // the ground height, blended between the four cells around the point, so slopes are smooth to climb
      const fx = (x - NX0) / CELL - 0.5, fz = (z - NZ0) / CELL - 0.5, i0 = Math.floor(fx), j0 = Math.floor(fz), a = fx - i0, b = fz - j0; let sm = 0, w = 0;
      for (let dj = 0; dj < 2; dj++) for (let di = 0; di < 2; di++) { const i = i0 + di, j = j0 + dj; if (i < 0 || j < 0 || i >= N || j >= N) continue; const q = this.nav[j * N + i]; if (q === 255) continue; const k = (di ? a : 1 - a) * (dj ? b : 1 - b); sm += (q / 100 - 0.5) * k; w += k; }
      if (w > 0.02) return sm / w; }
    const c = this.cellOf(x, z); if (c < 0) return 0; const v = this.nav[c]; if (v < 255) return v / 100 - 0.5; let s = 0, n = 0; for (const o of [1, -1, N, -N, N + 1, N - 1, -N + 1, -N - 1]) { const q = this.nav[c + o]; if (q !== undefined && q < 255) { s += q / 100 - 0.5; n++; } } return n ? s / n : 0; }
  groundAtPlate(px, py) {
    const u = (px + CROP[0] - META.pw / 2) / PXU, v = (META.ph / 2 - (py + CROP[1])) / PXU, o = [TT[0] + RT[0] * u + UP[0] * v, TT[1] + RT[1] * u + UP[1] * v, TT[2] + RT[2] * u + UP[2] * v];
    let t = (o[1] - 3.5) / -FW[1], prev = null;
    for (let i = 0; i < 160; i++) { const p = [o[0] + FW[0] * t, o[1] + FW[1] * t, o[2] + FW[2] * t], g = this.hAt(p[0], p[2]); if (p[1] <= g) { if (prev) { let a = t - 0.06, b = t; for (let k = 0; k < 8; k++) { const m = (a + b) / 2, q = [o[0] + FW[0] * m, o[1] + FW[1] * m, o[2] + FW[2] * m]; if (q[1] <= this.hAt(q[0], q[2])) b = m; else a = m; } t = b; } return [o[0] + FW[0] * t, o[2] + FW[2] * t]; } prev = p; t += 0.06; }
    return null;
  }
  nearestWalk(x, z, r) { if (this.walkable(x, z)) return [x, z]; for (let k = 1; k < (r || 20); k++) for (let a = 0; a < 16; a++) { const px = x + Math.cos(a / 16 * TAU) * k * CELL, pz = z + Math.sin(a / 16 * TAU) * k * CELL; if (this.walkable(px, pz)) return [px, pz]; } return null; }
  astar(x0, z0, x1, z1, cap) {
    const s = this.cellOf(x0, z0), g = this.cellOf(x1, z1); if (s < 0 || g < 0) return null; if (s === g) return [[x1, z1]];
    const open = [s], gs = new Map([[s, 0]]), from = new Map(), gi = g % N, gj = (g / N) | 0, hh = c => Math.hypot((c % N) - gi, ((c / N) | 0) - gj), fs = new Map([[s, hh(s)]]), closed = new Set();
    let it = 0;
    while (open.length && it++ < (cap || 12000)) {
      let bi = 0; for (let i = 1; i < open.length; i++) if (fs.get(open[i]) < fs.get(open[bi])) bi = i;
      const c = open[bi]; open.splice(bi, 1); if (c === g) break; closed.add(c); const ci = c % N, cj = (c / N) | 0;
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const ni = ci + di, nj = cj + dj; if (ni < 0 || nj < 0 || ni >= N || nj >= N) continue; const n = nj * N + ni; if (closed.has(n) || this.nav[n] === 255 || this.block[n]) continue; if (di && dj && (this.nav[cj * N + ni] === 255 || this.nav[nj * N + ci] === 255)) continue;
        const ng = gs.get(c) + (di && dj ? 1.414 : 1) + Math.abs(this.nav[n] - this.nav[c]) * 0.02; if (ng < (gs.has(n) ? gs.get(n) : 1e9)) { gs.set(n, ng); fs.set(n, ng + hh(n)); from.set(n, c); if (open.indexOf(n) < 0) open.push(n); } }
    }
    if (!from.has(g)) return null; const cells = []; for (let c = g; c !== s; c = from.get(c)) cells.push(c); cells.reverse();
    const pts = cells.map(c => [NX0 + ((c % N) + 0.5) * CELL, NZ0 + (((c / N) | 0) + 0.5) * CELL]); pts[pts.length - 1] = [x1, z1];
    const out = []; let a = [x0, z0], i = 0; while (i < pts.length) { let j = pts.length - 1; while (j > i && !this.clear(a, pts[j])) j--; out.push(pts[j]); a = pts[j]; i = j + 1; } return out;
  }
  clear(a, b) { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(L / (CELL * 0.5)); for (let k = 1; k <= n; k++) { const t = k / n; if (!this.walkable(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) return false; } return true; }

  // ---------------------------------------------------------------- time: later buildings and who is in Rome
  active(y) { return META.later.filter(L => y >= L.y0 && y <= L.y1); }
  applyYear(y, quiet) {
    if (this.r3d) this.r3d.setYear(y);
    const was = new Set((this.act || []).map(L => L.id)), now = this.active(y); this.act = now; const now0 = performance.now(), born = [];
    now.forEach(L => { if (!was.has(L.id)) { this.reveal[L.id] = quiet ? 0 : now0; if (!quiet) born.push(L); } });
    this.block.fill(0); now.forEach(L => { const a = this.lnav[L.id]; for (let i = 0; i < a.length; i++) this.block[a[i]] = 1; });
    if (this.dep0) { if (!this.dep || this.dep.length !== this.dep0.length) this.dep = new Uint8Array(this.dep0.length); this.dep.set(this.dep0); if (this.ldep) now.forEach(L => { for (let j = 0; j < L.h; j++) { const so = (L.ay + j) * this.ldepW + L.ax, d0 = (L.y + j) * this.depW + L.x; for (let i = 0; i < L.w; i++) { const v = this.ldep[so + i]; if (v) this.dep[d0 + i] = v; } } }); }
    this.buildReach();
    if (!this.walkable(this.av.x, this.av.z)) { const p = this.reachNear(this.av.x, this.av.z, 80) || this.nearestWalk(this.av.x, this.av.z, 40) || [SPOT.start[0], SPOT.start[2]]; this.av.x = p[0]; this.av.z = p[1]; this.path = null; }
    this.folk.forEach(f => { if (!this.walkable(f.x, f.z)) { const p = this.nearestWalk(f.x, f.z, 30); if (p) { f.x = p[0]; f.z = p[1]; } f.path = null; } });
    if (born.length && !quiet) this.toast(YT(y) + ' · ' + born.map(L => L.label).join(', ') + (born.length > 1 ? ' are built.' : ' is built.'));
    this.dirty = true;
  }
  setYear = y => { y = clamp(Math.round(y), -753, 529); if (y === 0) y = 1; if (y === this.state.year) return; const e0 = this.eraIndex(this.state.year), e1 = this.eraIndex(y); if (e0 !== e1 && typeof LEVELS !== 'undefined') { clearTimeout(this.chapT); this.chapT = setTimeout(() => this.chapter(e1), 420); } this.setState({ year: y, talk: null, thread: [] }); clearTimeout(this.yearT); this.yearT = setTimeout(() => { if (!this.dead) { this.applyYear(this.state.year); this.save({ year: this.state.year }); } }, 140); };
  sprId(id) { const P = ROME.find(q => q.id === id); if (P && P.spr) return P.spr; return SPR[id + '.stand'] ? id : 'anon'; }
  people(y) { return ROME.filter(p => y >= p.y0 && y <= p.y1 && (IS3D || !p.greek)); }
  letterFor(y) { const ok = L => y >= L.y0 && y <= L.y1 && ROME.some(p => p.id === L.to && y >= p.y0 && y <= p.y1); return LETTERS.find(L => ok(L) && this.step(L) < 3) || LETTERS.find(ok) || null; }
  step(L) { const v = L && (this.state.delivered || {})[L.id]; return v === true ? 2 : v || 0; }
  setStep(L, k) { const d = Object.assign({}, this.state.delivered); d[L.id] = Math.max(this.step(L), k); this.setState({ delivered: d }); this.save({ delivered: d }); }

  // ---------------------------------------------------------------- life: townsfolk, birds, pigeons
  rnd(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
  randomWalk(r, cx, cz, rad) { for (let k = 0; k < 40; k++) { const a = r() * TAU, d = Math.sqrt(r()) * rad, x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d; if (this.walkable(x, z)) return [x, z]; } return null; }
  // ---------------------------------------------------------------- NPC engine: roles, homes, a timetable for the day
  hour(now) { if (!this.auto && this.nightGoal > 0.5) return 23; const p = (((now || performance.now()) - (this.cycleT || 0)) / 230000) % 1; return (p * 24 + 5.5) % 24; }
  npcPlan(f, h) { const R = typeof ROLES !== 'undefined' && ROLES[f.role]; if (!R) return null; if (this.wx && this.wx.storm > 0.6 && f.role !== 'watch') return [0, 24, 'home', 'shelter']; for (const e of R.day) { const a = e[0], b = e[1]; if (a <= b ? h >= a && h < b : h >= a || h < b) return e; } return R.day[R.day.length - 1]; }
  npcPlace(f, e) { if (!e) return null; const nm = e[2]; if (nm === 'home') return f.home; const P = PLACES[nm]; if (!P) return null; return Array.isArray(P[0]) ? P[Math.floor(f.r() * P.length)] : P; }
  npcStep(f, dt, now) {
    const h = this.hour(now), e = this.npcPlan(f, h); if (!e) return false; const key = e[2] + ':' + e[3];
    if (key !== f.task) { f.task = key; f.act = e[3]; f.place = this.npcPlace(f, e); f.path = null; f.wait = f.r() * 1.5; f.atPlace = false; }
    if (f.wait > 0) { f.wait -= dt; f.moving = false; return true; }
    if (!f.path || !f.path.length) {
      const P = f.place || f.hub, near = Math.hypot(f.x - P[0], f.z - P[1]) < (e[4] || 2.2);
      if (near) { f.atPlace = true; f.hidden = f.act === 'sleep' || f.act === 'shelter'; if (f.hidden) { f.wait = 6; return true; }
        // at the place: small errands, a word now and then
        const t = this.randomWalk(f.r, P[0], P[1], f.act === 'patrol' ? 6 : e[4] || 1.6); f.path = t ? this.astar(f.x, f.z, t[0], t[1], 2500) : null; f.wait = f.act === 'patrol' ? 0.4 : 2 + f.r() * 5;
        const lines = ROLES[f.role].say; if (lines && f.r() < 0.18 && now - (f.saidT || 0) > 9000 && Math.hypot(f.x - this.av.x, f.z - this.av.z) < 9) { f.said = lines[Math.floor(f.r() * lines.length)]; f.saidT = now; }
        if (!f.path) return true; }
      else { f.hidden = false; const t = this.nearestWalk(P[0] + (f.r() - 0.5) * 2, P[1] + (f.r() - 0.5) * 2, 20); f.path = t ? this.astar(f.x, f.z, t[0], t[1], 6000) : null; if (!f.path) { f.wait = 1 + f.r() * 2; return true; } } }
    return false;
  }
  makeFolk() {
    if (typeof ROLES !== 'undefined' && typeof PLACES !== 'undefined') { const r = this.rnd(7), names = Object.keys(ROLES); let i = 0;
      for (const nm of names) { const R = ROLES[nm]; for (let k = 0; k < R.n; k++, i++) { const homes = PLACES.homes, hm = homes[(i * 7 + k) % homes.length], p = this.nearestWalk(hm[0] + (r() - 0.5) * 2, hm[1] + (r() - 0.5) * 2, 30); if (!p) continue;
        this.folk.push({ x: p[0], z: p[1], y: 0, v: R.look[k % R.look.length], sp: 0.85 + r() * 0.4, hub: hm, home: p, role: nm, nm: (R.names || ['A Roman'])[k % (R.names || [1]).length], path: null, wait: r() * 3, dist: r() * 3, flip: false, r: this.rnd(100 + i), say: 0 }); } }
      return; } const r = this.rnd(7), hubs = SPOT.hubs; for (let i = 0; i < WD.nfolk; i++) { const h = hubs[i % hubs.length], p = this.randomWalk(r, h[0], h[1], WD.folkR); if (!p) continue; this.folk.push({ x: p[0], z: p[1], y: 0, v: FOLKV[i % FOLKV.length], sp: 0.9 + r() * 0.5, hub: h, path: null, wait: r() * 3, dist: r() * 3, flip: false, r: this.rnd(100 + i), say: (i * 5) % FOLK_SAY.length }); } }
  makeBirds() { const r = this.rnd(3); for (let f = 0; f < WD.flocks; f++) { const c = [SPOT.hubs[f][0], SPOT.hubs[f][1]], n = 4 + f; for (let i = 0; i < n; i++) this.birds.push({ c: c, rad: WD.birdR + f * 2 + r() * 1.5, a: r() * TAU, w: (0.12 + r() * 0.05) * (f % 2 ? -1 : 1), h: 3.2 + r() * 1.2, ph: r() * 10, gull: f === 2, off: [r() - 0.5, r() - 0.5] }); } }
  makePigeons() { const r = this.rnd(11), c = SPOT.pigeons; for (let i = 0; i < WD.npig; i++) { const p = this.randomWalk(r, c[0], c[1], 1.6); if (p) this.pigeons.push({ x: p[0], z: p[1], home: p.slice(), y: 0, ph: r() * 10, fly: 0, flip: r() < 0.5, vx: 0, vz: 0 }); } }
  stepLife(dt, now) {
    { const T = this.trail || (this.trail = []), a = this.av, q = T[T.length - 1]; if (q && Math.hypot(a.x - q[0], a.z - q[1]) > 1.6) T.length = 0; if (!q || Math.hypot(a.x - q[0], a.z - q[1]) > 0.2) { T.push([a.x, a.z]); this.trailN = (this.trailN || 0) + 1; if (T.length > 400) T.shift(); } }
    for (const f of this.folk) {
      if (f.follow > now) { f.hidden = false; this.follow(f, dt, now); continue; }
      if (f.role) { const busy = this.npcStep(f, dt, now); if (busy) { f.y = this.hAt(f.x, f.z); continue; } if (f.path && f.path.length) { const q = f.path[0], dx = q[0] - f.x, dz = q[1] - f.z, L = Math.hypot(dx, dz), st = f.sp * (1 + (this.rainA || 0) * 0.7) * dt; if (L < st) { f.x = q[0]; f.z = q[1]; f.path.shift(); } else { f.x += dx / L * st; f.z += dz / L * st; f.dist += st; this.face(f, dx, dz); } f.moving = L >= st; f.y = this.hAt(f.x, f.z); }
        // greet Lucius when he comes close
        const dL = Math.hypot(f.x - this.av.x, f.z - this.av.z); if (dL < 1.3 && !f.hidden && now - (f.greetT || 0) > 25000) { f.greetT = now; f.said = ['Salve!', 'Ave, Luci!', 'Salve, puer!', 'Quid agis?'][Math.floor(f.r() * 4)]; f.saidT = now; f.wait = Math.max(f.wait || 0, 1.2); }
        continue; }
      if (f.wait > 0) { f.wait -= dt; f.moving = false; continue; }
      if (!f.path || !f.path.length) { const t = this.randomWalk(f.r, f.hub[0], f.hub[1], WD.wanderR); f.path = t ? this.astar(f.x, f.z, t[0], t[1], 2500) : null; if (!f.path) { f.wait = 1 + f.r() * 2; continue; } }
      const q = f.path[0], dx = q[0] - f.x, dz = q[1] - f.z, L = Math.hypot(dx, dz), st = f.sp * (1 + (this.rainA || 0) * 0.7) * dt;
      if (L < st) { f.x = q[0]; f.z = q[1]; f.path.shift(); if (!f.path.length) f.wait = 1.5 + f.r() * 4; } else { f.x += dx / L * st; f.z += dz / L * st; f.dist += st; f.flip = (dx * RH[0] + dz * RH[1]) < 0; }
      f.moving = L >= st; f.y = this.hAt(f.x, f.z);
    }
    for (const p of this.pigeons) {
      const d = Math.hypot(p.x - this.av.x, p.z - this.av.z);
      if (p.fly > 0) { p.fly -= dt; p.x += p.vx * dt; p.z += p.vz * dt; p.y = Math.sin(clamp(p.fly / 2.4, 0, 1) * Math.PI) * 2.2 + this.hAt(p.x, p.z); if (p.fly <= 0) { p.x = p.home[0]; p.z = p.home[1]; p.y = this.hAt(p.x, p.z); } }
      else if (d < 1.1 && this.av.moving) { p.fly = 2.4; const a = Math.atan2(p.z - this.av.z, p.x - this.av.x) + (Math.random() - 0.5); p.vx = Math.cos(a) * 1.4; p.vz = Math.sin(a) * 1.4; p.flip = (p.vx * RH[0] + p.vz * RH[1]) < 0; }
      else p.y = this.hAt(p.x, p.z);
    }
    for (const b of this.birds) b.a += b.w * dt;
  }

  // ---------------------------------------------------------------- input
  onKey = e => { const t = e.target && e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT') return; const k = e.key.toLowerCase();
    if (['arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'w', 'a', 's', 'd'].indexOf(k) >= 0) { if (this.state.sheet) return; this.keys[k] = true; this.path = null; e.preventDefault(); }
    else if (k === ' ') { if (!this.state.sheet) { this.jump(); e.preventDefault(); } }
    else if (k === 'e' || k === 'enter') { if (!this.state.sheet && this.state.near) { this.act0(); e.preventDefault(); } }
    else if (k === 'escape') this.closeSheet(); };
  onKeyUp = e => { this.keys[e.key.toLowerCase()] = false; };
  toFlat(x, y) { // warped screen (css px) -> flat screen
    const g = this.gl; if (!g || g.k < 0.02) return [x, y];
    const ph = Math.asin(clamp((x - g.cx) / g.rh, -1, 1)), x1 = g.cx + g.rh * ph, y1 = y - g.rh * (1 - Math.cos(ph)) * g.sag;
    let th, rv; if (y1 <= g.cy) { rv = g.rg; th = Math.asin(clamp((g.cy - y1) / rv, -1, 1)); } else { rv = g.rg * 1.9; th = -Math.asin(clamp((y1 - g.cy) / rv, -1, 1)); }
    const s1 = 1 - (th > 0 ? 0.24 : 0.08) * (1 - Math.cos(th)); return [g.cx + (x1 - g.cx) / s1, g.cy - th * rv];
  }
  toWarp(x, y) {
    const g = this.gl; if (!g || g.k < 0.02) return [x, y, 1];
    const v = g.cy - y, rv = v >= 0 ? g.rg : g.rg * 1.9, th = v / rv; if (th > 1.45) return null;
    const y1 = g.cy - rv * Math.sin(th), s1 = 1 - (th > 0 ? 0.24 : 0.08) * (1 - Math.cos(th)), x1 = g.cx + (x - g.cx) * s1, ph = (x1 - g.cx) / g.rh;
    return [g.cx + g.rh * Math.sin(ph), y1 + g.rh * (1 - Math.cos(ph)) * g.sag, Math.cos(th) * s1];
  }
  flatToPlate(x, y) { const s = this.Z / PXU; return [(x - this.C[0]) / s + this.focus[0], (y - this.C[1]) / s + this.focus[1]]; }
  plateToFlat(px, py) { const s = this.Z / PXU; return [(px - this.focus[0]) * s + this.C[0], (py - this.focus[1]) * s + this.C[1]]; }
  pos(e) { const r = this.cv.getBoundingClientRect(); return [(e.clientX - r.left) * this.W / r.width, (e.clientY - r.top) * this.H / r.height]; }
  onDown = e => { if (!this.state.ready) return; try { this.cv.setPointerCapture(e.pointerId); } catch (_) {} const p = this.pos(e); this.ptrs.set(e.pointerId, p);
    if (this.ptrs.size === 2) { const a = [...this.ptrs.values()]; this.pinch = { d: Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]), z: this.ZT, cd: this.cdT, x: (a[0][0] + a[1][0]) / 2 }; this.joy = null; }
    else this.joy = { x0: p[0], y0: p[1], x: p[0], y: p[1], t: performance.now(), drag: false }; };
  onMove = e => { if (!this.ptrs.has(e.pointerId)) return; const p = this.pos(e); this.ptrs.set(e.pointerId, p);
    if (this.pinch && this.ptrs.size === 2) { const a = [...this.ptrs.values()], d = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]); if (this.r3d) { this.cdT = clamp((this.pinch.cd || CD0) * this.pinch.d / d, 2.6, 112); const mx2 = (a[0][0] + a[1][0]) / 2; this.yaw -= (mx2 - this.pinch.x) * 0.01; this.pinch.x = mx2; return; } this.ZT = clamp(this.pinch.z * d / this.pinch.d, this.zFit() * 0.95, this.zMax()); this.overT = 0; return; }
    const j = this.joy; if (!j) return; const lx = j.x, ly = j.y; j.x = p[0]; j.y = p[1];
    if (this.r3d && this.state.over) { if (!j.drag && Math.hypot(j.x - j.x0, j.y - j.y0) > 10) j.drag = true; if (j.drag) { if (this.ovX == null) { this.ovX = this.camX; this.ovZ = this.camZ; } const s = 0.07, dx = j.x - lx, dy = j.y - ly; this.ovX += -RH[0] * dx * s + FH[0] * dy * s; this.ovZ += -RH[1] * dx * s + FH[1] * dy * s; const hw = (this.R3 && this.R3.world && this.R3.world.half) || 40; this.ovX = clamp(this.ovX, -hw, hw); this.ovZ = clamp(this.ovZ, -hw, hw); } return; }
    if (!j.drag && Math.hypot(j.x - j.x0, j.y - j.y0) > 10) { j.drag = true; this.path = null; this.overOff(); } };
  onUp = e => { const j = this.joy, had = this.ptrs.has(e.pointerId); this.ptrs.delete(e.pointerId); if (this.ptrs.size < 2) this.pinch = null; if (!had) return;
    if (j && !j.drag && performance.now() - j.t < 500) this.tap(j.x0, j.y0); if (this.ptrs.size === 0) this.joy = null; };
  onLeave = e => { if (!this.ptrs.has(e.pointerId)) return; this.ptrs.delete(e.pointerId); if (!this.ptrs.size) { this.joy = null; this.pinch = null; } };
  onWheel = e => { if (!this.state.ready) return; e.preventDefault(); if (this.r3d) { this.cdT = clamp(this.cdT * Math.exp(e.deltaY * 0.0012), 2.6, 112); if (this.cdT > 45 && !this.state.over) this.setState({ over: true }); else if (this.cdT < 40 && this.state.over) this.setState({ over: false }); return; } this.ZT = clamp(this.ZT * Math.exp(-e.deltaY * 0.0015), this.zFit() * 0.95, this.zMax()); };
  zMax() { return Math.max(160, WD.zmax * 2.2); }
  zoomBy(f) { if (!this.state.ready) return; if (this.r3d) { this.cdT = clamp(this.cdT / f, 2.6, 112); if (this.cdT > 45 && !this.state.over) this.setState({ over: true }); else if (this.cdT < 40 && this.state.over) this.setState({ over: false }); return; } this.ZT = clamp(this.ZT * f, this.zFit() * 0.95, this.zMax()); this.dirty = true; }
  zoomIn = () => this.zoomBy(1.3);
  zoomOut = () => this.zoomBy(1 / 1.3);
  overOff() { if (this.state.over) this.setState({ over: false }); if (this.r3d) { if (this.cdT > 20) this.cdT = CD0; return; } if (this.ZT < this.zNear() * 0.7) this.ZT = this.zNear(); }
  tap(x, y) {
    if (this.pa > 0.5 && !this.state.title) { let best = null, bd = 30; for (const h of this.pHits || []) { const dd = Math.hypot(h.x - x, h.y - 20 - y); if (dd < bd) { bd = dd; best = h; } }
      if (best && best.c.id !== 'Roma') { const c = best.c, y0 = this.state.year; this.setState({ sheet: 'place', placeInfo: { name: c.la + ' · ' + c.en, when: c.from == null ? 'Never part of the empire in this story' : (y0 >= c.from ? 'Roman since ' + YT(c.from) : 'Not Roman yet. It joins in ' + YT(c.from)) + (c.to != null && y0 > c.to ? ' · lost to Rome by ' + YT(c.to) : ''), text: c.text } }); return; }
      this.setState({ over: false }); this.ZT = this.zNear(); return; }
    const f = this.toFlat(x, y);
    for (const h of (this.hits || [])) if (f[0] >= h.bb[0] - 6 && f[0] <= h.bb[2] + 6 && f[1] >= h.bb[1] - 10 && f[1] <= h.bb[3] + 4) { this.hitThing(h); return; }
    let g; if (this.r3d) { if (this.state.over) { const c = this.cityAt(x, y); if (c) { this.openCity(c); return; } this.setState({ over: false }); this.cdT = CD0; return; } g = this.r3d.pick(x, y); } else { const pp = this.flatToPlate(f[0], f[1]); g = this.groundAtPlate(pp[0], pp[1]); } if (!g) return;
    let hot = null, hd = 1.4; for (const H of this.hots()) { const d = Math.hypot(H.p[0] - g[0], H.p[2] - g[1]); if (d < hd) { hd = d; hot = H; } }
    if (hot && !this.walkable(g[0], g[1])) { this.setState({ placeInfo: hot, sheet: 'place' }); return; }
    const t = this.nearestWalk(g[0], g[1], 12); if (!t) return; const inCity = q => Math.hypot(q[0] - META.island[0], q[1] - META.island[1]) < META.island[2] - 1; const path = IS3D && !(inCity(t) && inCity([this.av.x, this.av.z])) ? [t] : this.astar(this.av.x, this.av.z, t[0], t[1]); if (path) { this.path = path; this.goal = t; this.overOff(); this.walked(); }
  }
  hitThing(h) {
    if (h.kind === 'sign') { this.toast(h.la + ': ' + h.en + '.'); return; }
    if (h.kind === 'person') this.openTalk(h.id);
    else if (h.kind === 'courier') this.takeLetter();
    else if (h.kind === 'folk' && h.f.role) this.talkFolk(h.f);
    else if (h.kind === 'folk' && !this.state.letter) { const f = h.f, pool = FOLK_SAY.filter(s => this.state.year >= s[1] && this.state.year <= s[2]); f.said = pool[(f.say++) % pool.length][0]; f.saidT = performance.now(); }
    else if (h.kind === 'goose') this.toast('The sacred geese of Juno. By the story, their honking woke the guard when the Gauls climbed the Capitol in 390 BCE.');
    else if (h.kind === 'dog') this.petDog();
    else if (h.kind === 'war') { const w = h.w; this.setState({ sheet: 'place', placeInfo: { name: w.la + ' \u00b7 ' + w.en, when: YT(w.y0) + ' \u2013 ' + YT(w.y1) + ' \u00b7 the legions march to ' + w.where, text: w.text } }); }
    else if (h.kind === 'sign') this.toast(h.la + ': ' + h.en + '.');
    else if (h.kind === 'lyre') this.toast('A lyre player busks by the temple steps. Follow the music to find him.');
    else if (h.kind === 'folk' && this.state.letter) { const L = LETTERS.find(l => l.id === this.state.letter), p = L && ROME.find(q => q.id === L.to); if (p) { h.f.said = this.short(p) + '? ' + L.clue + ' That way!'; h.f.saidT = performance.now(); h.f.wait = 4; this.pointT = performance.now(); } }
  }
  walked() { if (this.state.hint) { this.setState({ hint: false }); this.save({ walked: true }); } }

  // ---------------------------------------------------------------- moving Lucius and the camera
  stepWalk(dt) {
    const av = this.av, k = this.keys; let mx = 0, mz = 0, sp = WD.speed || 2.5;
    if (av.leap) { const q = av.leap, t = (performance.now() - q.t0) / 460; this.path = null; av.moving = true; av.idle = 0;
      if (t >= 1) { av.x = q.x1; av.z = q.z1; av.y = this.hAt(av.x, av.z); av.leap = null; } else { const e = t * t * (3 - 2 * t); av.x = q.x0 + (q.x1 - q.x0) * e; av.z = q.z0 + (q.z1 - q.z0) * e; av.y = q.y0 + (this.hAt(q.x1, q.z1) - q.y0) * e; }
      this.face(av, q.x1 - q.x0, q.z1 - q.z0); return; }
    if (!isFinite(av.x + av.z)) { av.x = SPOT.start[0]; av.z = SPOT.start[2]; this.path = null; }
    const kx = (k.arrowright || k.d ? 1 : 0) - (k.arrowleft || k.a ? 1 : 0), ky = (k.arrowup || k.w ? 1 : 0) - (k.arrowdown || k.s ? 1 : 0);
    if (kx || ky) { mx = kx * RH[0] + ky * FH[0]; mz = kx * RH[1] + ky * FH[1]; this.walked(); }
    else if (this.joy && this.joy.drag) { const jx = this.joy.x - this.joy.x0, jy = this.joy.y - this.joy.y0, L = Math.hypot(jx, jy); if (L > 6) { const s = clamp(L / 55, 0.35, 1); mx = (jx * RH[0] - jy * FH[0]) / L * s; mz = (jx * RH[1] - jy * FH[1]) / L * s; this.walked(); } }
    else if (this.path && this.path.length) { const q = this.path[0], dx = q[0] - av.x, dz = q[1] - av.z, L = Math.hypot(dx, dz); if (L < 0.08) { this.path.shift(); if (!this.path.length) this.path = null; } else { mx = dx / L; mz = dz / L; if (L < sp * dt) sp = L / dt; } }
    const L = Math.hypot(mx, mz); av.moving = L > 0.01;
    if (av.moving) { const rise = this.hAt(av.x + mx / (L || 1) * 0.22, av.z + mz / (L || 1) * 0.22) - av.y; if (rise > 0.07) sp *= clamp(1 - (rise - 0.07) * 2.4, 0.42, 1);   // slower uphill: a climb, not a glide
      if (L > 1) { mx /= L; mz /= L; } this.moveDir = Math.atan2(mz, mx); const st = sp * dt, nx = av.x + mx * st, nz = av.z + mz * st;
      if (this.walkable(nx, nz)) { av.x = nx; av.z = nz; } else if (this.walkable(nx, av.z)) av.x = nx; else if (this.walkable(av.x, nz)) av.z = nz; else { av.moving = false; this.path = null; }
      av.dist += st * Math.min(1, L); const fi = Math.floor(av.dist / 0.11) % 6; if (fi !== av.lastFi && (fi === 0 || fi === 3)) this.tick(0.03 + (av.wet || 0) * 0.02, 1400 - (av.wet || 0) * 500); av.lastFi = fi; this.face(av, mx, mz); av.idle = 0; }
    else av.idle = (av.idle || 0) + dt;
    av.y = this.hAt(av.x, av.z);
    // Fidus trots after him
    const dg = this.dog, sideX = -RH[0] * 0.45 - FH[0] * 0.2, sideZ = -RH[1] * 0.45 - FH[1] * 0.2, tx = av.x + (av.flip ? -sideX : sideX) + (this.petT && performance.now() - this.petT < 1400 ? (av.flip ? -1 : 1) * RH[0] * 0.25 : 0), tz = av.z + (av.flip ? -sideZ : sideZ), dd = Math.hypot(tx - dg.x, tz - dg.z);
    if (dd > 4) { dg.x = av.x; dg.z = av.z; } else if (dd > 0.15) { const s = Math.min(dd, (dd > 1 ? 3.4 : 2.4) * dt), nx = dg.x + (tx - dg.x) / dd * s, nz = dg.z + (tz - dg.z) / dd * s; if (this.walkable(nx, nz) || dd > 2) { this.face(dg, tx - dg.x, tz - dg.z); dg.x = nx; dg.z = nz; dg.dist += s; } dg.moving = true; dg.idle = 0; } else { dg.moving = false; dg.idle += dt; }
    dg.y = this.hAt(dg.x, dg.z);
  }
  stepCam(dt) {
    const intro = this.intro && performance.now() - this.intro < 2800, e = 1 - Math.exp(-dt * (intro ? 2.2 : 5)); this.Z += (this.ZT - this.Z) * (1 - Math.exp(-dt * (intro ? 1.7 : 7)));
    const over = this.Z < this.zNear() * 0.62 || this.state.title, tgt = over ? [CROP[2] / 2, CROP[3] * 0.5] : this.platePt(this.av.x, this.av.y + 0.5, this.av.z);
    this.focus[0] += (tgt[0] - this.focus[0]) * e; this.focus[1] += (tgt[1] - this.focus[1]) * e;
  }
  jump = () => { const now = performance.now(), av = this.av; if (av.jt && now - av.jt < 560) return; av.jt = now;
    { const a = this.moveDir != null ? this.moveDir : Math.atan2(FH[1], FH[0]), dx = Math.cos(a), dz = Math.sin(a);   // a leap the way he faces, over anything narrow and low
      if (!this.walkable(av.x + dx * 0.25, av.z + dz * 0.25) || !this.walkable(av.x + dx * 0.45, av.z + dz * 0.45)) for (let d = 0.45; d <= 1.02; d += 0.08) { const x = av.x + dx * d, z = av.z + dz * d; if (this.walkable(x, z) && this.walkable(x + dx * 0.1, z + dz * 0.1) && Math.abs(this.hAt(x, z) - av.y) < 0.85) { av.leap = { x0: av.x, z0: av.z, y0: av.y, x1: x + dx * 0.08, z1: z + dz * 0.08, t0: now }; break; } }
      if (!av.leap && !this.jumpTip) { this.jumpTip = 1; this.toast('Jump while walking at a low wall, a kerb or a step, and Lucius hops over it.'); } } this.tone(300, 560, 0.18, 0.05, 'sine'); this.dog.jt = now + 140; this.walked(); for (const p of this.pigeons) if (p.fly <= 0 && Math.hypot(p.x - av.x, p.z - av.z) < 3) { p.fly = 2.4; const a = Math.atan2(p.z - av.z, p.x - av.x) + (Math.random() - 0.5); p.vx = Math.cos(a) * 1.5; p.vz = Math.sin(a) * 1.5; p.flip = (p.vx * RH[0] + p.vz * RH[1]) < 0; } };
  // Fidus wags: fast while he is petted, briskly when he has just stopped by Lucius, slowly when he waits
  dogStand(dg, now) { const b = 'dog.d' + (dg.dk == null ? 1 : dg.dk); if (!SPR[b + '.sa'] || this.rm) return b + '.s'; const pet = this.petT && performance.now() - this.petT < 4000, hz = pet ? 7 : (dg.idle || 0) < 3 ? 3.2 : 1.1, ph = Math.floor(now / 1000 * hz * 4) % 4; return b + ['.s', '.sa', '.s', '.sb'][ph]; }
  lucSpr(av, ja, calm) { const k = av.dk == null ? 1 : av.dk, lamp = this.lampOn(), b = 'lucius.d' + k; if (!SPR[b + '.s']) return ja > 0.02 ? 'lucius.w1' : av.moving && !calm ? 'lucius.w' + (Math.floor(av.dist / 0.11) % 6) : 'lucius.stand';
    if (ja > 0.02) return b + (lamp ? '.lw1' : '.w1'); if (av.moving && !calm) return b + (lamp ? '.lw' : '.w') + (Math.floor(av.dist / 0.11) % 6); return b + (lamp ? '.l' : '.s'); }
  face(o, mx, mz) { const sx = mx * RH[0] + mz * RH[1], dz = mx * FH[0] + mz * FH[1]; if (Math.hypot(sx, dz) < 1e-4) return; const ph = Math.atan2(sx, -dz); o.dk = clamp(Math.round(Math.abs(ph) / (Math.PI / 4)), 0, 4); o.flip = sx < 0; }
  petDog = () => { const now = performance.now(), dg = this.dog; if (this.petT && now - this.petT < 900) return; if (SCN === 'domus' && this.state.chore && this.state.chore.id === 'fidus' && !this.state.chore.got) setTimeout(() => this.choreGot(), 300); this.petT = now; dg.jt = now; dg.idle = 0; this.hearts = { t: now }; this.pets = (this.pets || 0) + 1;
    try { this.tone(520, 380, 0.09, 0.05, 'square'); setTimeout(() => { if (!this.dead) this.tone(560, 400, 0.08, 0.045, 'square'); }, 140); } catch (_) {}
    const L = ['Fidus wags his whole back end.', 'Good dog, Fidus!', 'Fidus rolls over for a belly rub.', 'Fidus licks your hand. Salty.', 'Bonus canis! Good dog!']; this.toast(L[this.pets % L.length]); this.save({ pets: this.pets }); this.dirty = true; };
  hop(o, now) { if (!o.jt) return 0; const t = (now - o.jt) / 560; if (t < 0) return 0; if (t >= 1) { o.jt = 0; return 0; } return Math.sin(Math.PI * t) * 0.62; }
  toggleOver = () => { const o = !this.state.over; this.setState({ over: o }); if (this.r3d) { this.cdT = o ? 112 : CD0; return; } this.ZT = o ? this.zFit() * 0.98 : this.zNear(); };

  // ---------------------------------------------------------------- nearby things and the action button
  stepNear() {
    const y = this.state.year, av = this.av, D = (x, z) => Math.hypot(x - av.x, z - av.z); let best = null, bd = 1.7;
    for (const p of this.people(y)) { const q = this.standP(p), d = D(q[0], q[2]); if (d < bd) { bd = d; best = { kind: 'person', id: p.id }; } }
    const L = this.letterFor(y); if (L && !this.state.letter && this.step(L) < 2) { const q = this.standC0(), d = D(q[0], q[2]); if (d < Math.min(bd + 0.4, 1.7)) { bd = d; best = { kind: 'courier' }; } }
    if (!best) this.folk.forEach((f, i) => { if (!f.role || f.hidden) return; const d = D(f.x, f.z); if (d < Math.min(bd, 1.1)) { bd = d; best = { kind: 'folk', id: i }; } });
    if (!best) for (const H of this.hots()) { const q = this.standAt('h:' + H.id, H.p[0], H.p[1], H.p[2]), d = Math.min(D(H.p[0], H.p[2]), D(q[0], q[2]) + Math.max(0, (H.r || 1.6) - 1.1)); if (d < (H.r || 1.6) && d < bd + 0.5) { bd = d; best = { kind: 'place', id: H.id }; } }
    if (!best && !av.moving && D(this.dog.x, this.dog.z) < 0.9) best = { kind: 'dog' };   // Fidus last: he is always beside you, and must not hide the courier or a thinker
    const key = best ? best.kind + ':' + (best.id || '') : '', cur = this.state.near ? this.state.near.kind + ':' + (this.state.near.id || '') : '';
    if (key !== cur) this.setState({ near: best });
  }
  act0 = () => { const n = this.state.near; if (!n) return; this.walked(); if (n.kind === 'place') { const H = this.hots().find(h => h.id === n.id); if (H && H.go === 'codex') { this.cxOpen(); return; } if (H && SCN === 'domus' && this.homeSpot(H)) return; }  if (n.kind === 'dog') { this.petDog(); return; } if (n.kind === 'person') this.openTalk(n.id); else if (n.kind === 'folk') { const f = this.folk[n.id]; if (f) this.talkFolk(f); } else if (n.kind === 'courier') this.takeLetter(); else if (n.kind === 'place') { const H = this.hots().find(h => h.id === n.id); if (H) this.setState({ placeInfo: H, sheet: 'place' }); } };
  // ================================================================ life at home: lessons, chores, news, the shrine, the ancestors, dinner and sleep
  addCoins(n) { const c = (this.state.coins || 0) + n; this.setState({ coins: c }); this.save({ coins: c }); return c; }
  homeChoices(p, ch) {
    const C = this.state.chore;
    if (p.id === 'tutor') ch.unshift({ t: '\ud83d\udcdc A lesson, please', go: () => this.lesson(p), coral: !ch.length });
    if (p.id === 'mother') { if (C && C.got) ch.unshift({ t: '\u2714 Here you are, Mother', go: () => this.choreDone(p), coral: true }); else if (!C) ch.unshift({ t: 'Can I help with anything?', go: () => this.choreAsk(p), coral: !ch.length }); else ch.unshift({ t: 'What was I fetching?', go: () => this.say('MOTHER', [C.ask], this.talkChoices(p)) }); }
    if (p.id === 'uncle') ch.unshift({ t: "What's the news?", go: () => this.homeNews(p), coral: !ch.length }, { t: 'Tell me about our family', go: () => this.familyTale(p) });
  }
  // Diodotus: three questions on one school at a time, made from the scrolls, in turn through all the schools
  lesson(p) { const C = typeof CODEX !== 'undefined' ? CODEX : null; if (!C) return; const n = this.state.lessons || 0, S = C.schools[n % C.schools.length], others = C.schools.filter(q => q.id !== S.id);
    const pick = (arr, k) => arr.slice().sort((a, b) => ((a.id || a).length * 7 + n) % 5 - ((b.id || b).length * 7 + n) % 5).slice(0, k), mix = (good, bad) => { const o = [good].concat(bad); return o.sort((a, b) => ((a.t.length + n) % 3) - ((b.t.length + n) % 3)); };
    const SN = S.name.replace(/^The /, 'the '), Q = [{ q: 'Who founded ' + SN + '?', good: S.founder, bad: pick(others, 2).map(o => o.founder) }, { q: 'Where did ' + SN + ' begin?', good: S.place, bad: pick(others, 2).map(o => o.place) }, { q: 'Which idea belongs to ' + SN + '?', good: S.ideas[0][0], bad: pick(others, 2).map(o => o.ideas[0][0]) }].filter(x => x.bad.every(b => b && b !== x.good));
    const nm = 'DIODOTUS'; let right = 0;
    const ask = i => { if (i >= Q.length) { const c = this.addCoins(right); this.setState({ lessons: n + 1 }); this.save({ lessons: n + 1 }); this.chime(right === Q.length ? 2 : 0);
        this.say(nm, [(right === Q.length ? 'Excellent, all ' + right + ' right.' : right + ' of ' + Q.length + ' right. We will come back to it.') + ' (+' + right + ' coins, ' + c + ' in your purse)', 'Now try it, as they did: ' + S.tryit], [{ t: 'Another lesson', go: () => this.lesson(p) }, { t: 'Open this school in the scrolls', go: () => { this.closeDlg(); this.cxOpen(); this.cxPush({ k: 'school', id: S.id }); } }, { t: 'Thank you, Diodotus', go: () => this.closeDlg() }]); return; }
      const x = Q[i]; this.say(nm, [(i === 0 ? 'Today: ' + SN + ' (' + S.alt + '). ' + S.what.split('. ').slice(0, 2).join('. ').replace(/\.?$/, '.') + ' ' : '') + 'Question ' + (i + 1) + ': ' + x.q],
        mix({ t: x.good, ok: 1 }, x.bad.map(b => ({ t: b, ok: 0 }))).map(o => ({ t: o.t, go: () => { if (o.ok) right++; this.say(nm, [o.ok ? 'Right.' : 'No: it is ' + x.good + '.'], [{ t: 'Next', coral: true, go: () => ask(i + 1) }]); } }))); };
    ask(0); }
  // Mother: small jobs around the house garden, each with a coin and a fact about how a Roman house worked
  choreAsk(p) { const L = [
      { id: 'veg', at: 'beds', ask: 'Bring me two cabbages and some leeks from the kitchen garden.', gotT: 'You pull two fat cabbages and a bunch of leeks.', done: 'Good boy. A house that grows its own food does not pay the market. Cato said cabbage cures nearly everything.' },
      { id: 'water', at: 'pool', ask: 'Fill a jug from the garden pool for the kitchen.', gotT: 'You fill the jug with cool rainwater.', done: 'Rainwater from the roof, kept in the pool: we never waste it. Rich houses had pipes from the aqueduct; we have a jug and you.' },
      { id: 'grapes', at: 'pergola', ask: 'Pick a basket of grapes from the pergola, quietly: Diodotus is reading there.', gotT: 'You fill a small basket with grapes, and Diodotus does not look up.', done: 'Grapes for the table, and the rest for raisins. Nothing in a Roman house is wasted.' },
      { id: 'fidus', at: 'dog', ask: 'Give Fidus his bread. He has been staring at me since dawn.', gotT: 'Fidus takes the bread so gently you hardly feel it.', done: 'Every house had a dog. Some even had a mosaic at the door: CAVE CANEM, beware of the dog.' }];
    const k = (this.state.chores || 0) % L.length, C = Object.assign({}, L[k]); this.setState({ chore: C }); this.say('MOTHER', [C.ask], [{ t: 'Right away', coral: true, go: () => this.closeDlg() }]); }
  choreGot() { const C = this.state.chore; if (!C || C.got) return; this.setState({ chore: Object.assign({}, C, { got: true }) }); this.blip(1.3); this.toast(C.gotT + ' Take it to Mother.'); }
  choreDone(p) { const C = this.state.chore; if (!C) return; const c = this.addCoins(2); this.setState({ chore: null, chores: (this.state.chores || 0) + 1 }); this.chime(1); this.say('MOTHER', [C.done + ' (+2 coins, ' + c + ' in your purse)'], this.talkChoices(p)); }
  homeSpot(H) { const C = this.state.chore;
    if (C && !C.got && C.at === H.id) { this.choreGot(); return true; }
    if (H.id === 'house') { this.houseInside(); return true; }
    if (H.id === 'table') { this.cena(); return true; }
    if (H.id === 'pergola') { const p = ROME.find(q => q.id === 'tutor'); if (p) { this.setState({ talk: p.id }); this.say('DIODOTUS', ['You found me under the vine. Shall we have a lesson?'], [{ t: 'Yes, a lesson', coral: true, go: () => this.lesson(p) }, { t: 'Later', go: () => this.closeDlg() }]); return true; } }
    return false; }
  // the house: the lararium, the masks of the ancestors, and bed
  houseInside() { const n = this.night || 0, ch = [{ t: 'Make an offering at the lararium', coral: true, go: () => this.lararium() }, { t: 'Look at the masks of the ancestors', go: () => this.ancestors() }];
    ch.push(n > 0.5 ? { t: 'Sleep until morning', go: () => this.sleepTo(0) } : { t: 'Rest until evening', go: () => this.sleepTo(1) }); ch.push({ t: 'Go back out', go: () => this.closeDlg() });
    this.say('THE HOUSE', ['Cool and dim inside. The hearth glows in the atrium; beside it is the little painted shrine of the household gods, and on the wall, the wax masks of the ancestors.'], ch); }
  lararium() { const today = Math.floor(Date.now() / 86400000), first = this.state.offered !== today;
    const G = [['Wine', 'A few drops of wine poured for the Lares, the spirits who guard the family and its land.'], ['A honey cake', 'Cakes and grain for the Penates, the gods of the storeroom: they keep the family fed.'], ['Incense', 'Incense for the Genius of the family, the spirit of the father and of the whole line.'], ['A garland', 'Flowers on the Kalends, Nones and Ides, and on birthdays: the household gods shared every feast.']];
    this.say('THE LARARIUM', ['The shrine is painted on the wall: two dancing Lares with drinking horns, and a snake below, the guardian of the house. What do you offer?'], G.map(g => ({ t: g[0], go: () => { if (first) { this.setState({ offered: today }); this.addCoins(1); } this.chime(0);
      this.say('THE LARARIUM', [g[1], first ? 'The flame stands up straight. Mother says that means the gods are pleased. (+1 coin, once a day)' : 'You have already made today\'s offering. The gods do not mind a second one.', 'Philosophers argued about the gods; almost every Roman family still kept its shrine.'], [{ t: 'Back', go: () => this.houseInside() }]); } }))); }
  ancestors() { const C = typeof CODEX !== 'undefined' ? CODEX : null; if (!C) return; const B = this.state.book || {}, cur = this.levelOf ? this.levelOf(this.state.year) : 0;
    const lines = ['Six masks hang in the atrium, one for each Lucius. On feast days they are carried in the family procession.'].concat(C.eras.map((E, i) => { const pg = Object.keys(B).filter(k => B[k].y >= E.y0 && B[k].y <= E.y1).length; return E.hero + ' (' + YT(E.y0) + '): ' + (pg ? pg + (pg === 1 ? ' page' : ' pages') + ' in the family book.' : i === 0 ? 'wrote the question: how should a Roman live?' : 'no pages yet.'); }));
    this.say('THE ANCESTORS', lines, C.eras.map((E, i) => ({ t: 'Live as ' + E.hero.split(',')[0] + (i === cur ? ' (now)' : ''), go: () => { this.closeDlg(); this.setYear(E.y0 < -700 ? -700 : E.y0 + 1); this.toast('You are ' + E.hero + ' now. Talk to Uncle Gaius for the news.'); } })).concat([{ t: 'Back', go: () => this.houseInside() }])); }
  sleepTo(k) { this.closeDlg(); this.auto = false; this.nightGoal = k; this.night = k; this.setState({ nightOn: k > 0.5 }); this.dirty = true; this.toast(k ? 'The sun goes down over the Caelian. Lamps are lit.' : 'Dawn. The bakers are already shouting on the Aventine.'); }
  // dinner: the family talks over the day, using what you have done
  cena() { const B = Object.keys(this.state.book || {}).length, D = Object.keys(this.state.debs || {}).length, d = Object.values(this.state.delivered || {}).filter(v => v >= 2).length, L = this.state.lessons || 0;
    const talk = ['The family lies on the couches round the low table: bread, olives, eggs, figs and watered wine.',
      'Uncle Gaius: ' + (d ? 'You have delivered ' + d + (d === 1 ? ' letter' : ' letters') + '. The senators know your face now.' : 'No letters delivered yet? The courier waits at the gate every morning.'),
      'Diodotus: ' + (L ? L + (L === 1 ? ' lesson' : ' lessons') + ' so far. ' : 'We have not had a single lesson. ') + (D ? 'And you have argued with ' + D + (D === 1 ? ' philosopher' : ' philosophers') + '. Good: ask, then object.' : 'You have not debated anyone yet. Find a thinker marked \u2696 in the city.'),
      'Mother: ' + (B ? 'The family book has ' + B + (B === 1 ? ' page' : ' pages') + ' now. Your great-great-grandfather would be proud.' : 'The family book still has only the first question in it.')];
    this.say('CENA', talk, [{ t: (this.night || 0) > 0.5 ? 'Go to bed' : 'Rest until evening', go: () => this.sleepTo((this.night || 0) > 0.5 ? 0 : 1) }, { t: 'Leave the table', go: () => this.closeDlg() }]); }
  homeNews(p) { const C = typeof CODEX !== 'undefined' ? CODEX : null, y = this.state.year, E = C && C.eras.find(e => y >= e.y0 && y <= e.y1), W = (typeof WARS !== 'undefined' ? WARS : []).filter(w => y >= w.y0 && y <= w.y1), g = this.goalOf();
    const lines = ['It is ' + YT(y) + '. ' + (E ? E.idea : '')].concat(W.length ? ['The legions are marching: ' + W.map(w => w.en).join('; ') + '.'] : ['No great war this year, the gods be thanked.']).concat(['For you: ' + g.t]);
    this.say('UNCLE GAIUS', lines, [{ t: 'Show me the way', coral: true, go: () => { this.closeDlg(); this.goGoal(); } }].concat(this.talkChoices(p).slice(-1))); }
  familyTale(p) { const C = typeof CODEX !== 'undefined' ? CODEX : null; if (!C) return; const B = Object.keys(this.state.book || {}).length;
    this.say('UNCLE GAIUS', ['Our family is old. The first Lucius farmed on the Palatine when Rome was a village of huts. He wrote one question at the top of a scroll: how should a Roman live?', 'Every Lucius since has added what the wisest people of his time answered. The scroll is in the chest under the vine: the family book. It has ' + (B ? B + ' answers' : 'no answers yet') + '.', 'Six of us, six ages: ' + C.eras.map(E => E.hero.split(',')[0]).join(', ') + '. The masks are in the atrium.'],
      [{ t: 'Open the family book', coral: true, go: () => { this.closeDlg(); this.cxOpen(); this.cxPush({ k: 'book' }); } }].concat(this.talkChoices(p).slice(-1))); }
  hots() { const y = this.state.year; return HOT.filter(h => y >= (h.y0 == null ? -9999 : h.y0) && y <= (h.y1 == null ? 9999 : h.y1)); }

  // ---------------------------------------------------------------- letters and talk
  // ---------------------------------------------------------------- the comic dialogue box: typed lines, then choices
  say(name, lines, choices, after) { clearInterval(this.typI); this.dlgAfter = after || null; this.setState({ dlg: { name: name, lines: lines || [], i: 0, choices: choices || null }, typ: 0, sheet: 'dlg', emote: false }); if (lines && lines.length) this.typeOn(); }
  typeOn() { clearInterval(this.typI); this.typI = setInterval(() => { const d = this.state.dlg; if (!d) { clearInterval(this.typI); return; } const L = d.lines[d.i] || ''; if (this.state.typ >= L.length) { clearInterval(this.typI); return; } const t = Math.min(L.length, this.state.typ + 2); this.setState({ typ: t }); if (t % 8 === 0) this.blip(); }, 28); }
  dlgNext = () => { const d = this.state.dlg; if (!d) return; const L = d.lines[d.i] || ''; if (this.state.typ < L.length) { clearInterval(this.typI); this.setState({ typ: L.length }); return; } if (d.i < d.lines.length - 1) { this.setState({ dlg: Object.assign({}, d, { i: d.i + 1 }), typ: 0 }); this.typeOn(); return; } if (!d.choices) this.closeDlg(); };
  toggleMore = () => this.setState({ more: !this.state.more });
  closeDlg = () => { clearInterval(this.typI); const f = this.dlgAfter; this.dlgAfter = null; this.spk = null; this.setState({ dlg: null, sheet: null, talk: null, ask: false }); if (f) f(); };
  short(p) { return p.name.split(' ').slice(-1)[0]; }
  takeLetter = () => { const L = this.letterFor(this.state.year); if (!L) return; const p = ROME.find(q => q.id === L.to), nm = p ? this.short(p) : '';
    this.say('COURIER', ['A letter for ' + nm + ', from ' + L.fromShort + '. Mind the seal.', 'Where to find him? ' + L.clue], [{ t: 'I will take it', go: () => { this.setStep(L, 1); this.closeDlg(); this.setState({ letter: L.id, sheet: 'letter' }); this.chime(0); }, coral: true }, { t: 'Not now', go: () => this.closeDlg() }]); };
  drawPortrait() { const c = this.pc, id = this.state.talk; if (!c || !id || !this.spr) return; const g = c.getContext('2d'), m = SPR[this.sprId(id) + '.stand']; if (!m) return; g.clearRect(0, 0, c.width, c.height); const k = c.width * 2.9 / m[3]; g.imageSmoothingQuality = 'high'; g.drawImage(this.spr, m[0], m[1], m[2], m[3] * 0.34, c.width / 2 - m[4] * k, 4, m[2] * k, m[3] * 0.34 * k); }
  openTalk = id => { const p = ROME.find(q => q.id === id); if (!p) return; this.setState({ talk: id, hint: false, stamp: null }); { const sp = this.standP ? this.standP(p) : p.spot; this.spk = sp ? { x: sp[0], z: sp[2] } : null; } this.say(this.short(p).toUpperCase(), [p.greet], this.talkChoices(p)); requestAnimationFrame(() => this.drawPortrait()); };
  talkChoices(p) { const L = LETTERS.find(l => l.to === p.id), ch = [], nm = this.short(p).toUpperCase(), back = t => () => { this.setState({ talk: p.id }); this.say(nm, [t], this.talkChoices(p)); };
    if (L && this.state.letter === L.id) ch.push({ t: '✉ Give the letter', go: () => this.give(L, p), coral: true });
    else if (L && this.step(L) === 2) ch.push({ t: 'Ask me your question again', go: () => this.quiz(L, p), coral: true });
    if (typeof DEBATES !== 'undefined' && DEBATES[p.id]) { const b = (this.state.debs || {})[p.id]; ch.push({ t: '\u2696 Debate with ' + this.short(p) + (b ? ' (best ' + b + '%)' : ''), go: () => this.debate(p), coral: !ch.length && !b }); }
    if (SCN === 'domus') this.homeChoices(p, ch);
    ch.push({ t: '\u2753 Ask a question', go: () => this.ask(this.whoP(p)), coral: !ch.length }, { t: 'Goodbye', go: () => this.closeDlg() }); return ch; }
  // ---------------------------------------------------------------- the question engine: ask anyone, hear their school's answer, then why, then who disagrees
  whoP(p) { const nm = this.short(p).toUpperCase(); return { nm: nm, sch: QSCH[p.id] || 'f', p: p, hello: QLEAD[p.id], own: [['What is the world made of?', p.w], ['How can we know anything?', p.k], ['How should I live?', p.l], ['How do you think?', p.m]].filter(q => q[1]), back: () => { this.setState({ talk: p.id, ask: false }); this.say(nm, ['What else?'], this.talkChoices(p)); } }; }
  whoF(f) { const nm = (f.nm || 'A Roman').toUpperCase(); return { nm: nm, sch: 'f', own: [], back: () => { this.setState({ ask: false }); this.say(nm, ['Anything else?'], this.folkChoices(f)); } }; }
  askMenu(W) { const ch = W.own.map(q => ({ t: q[0], go: () => this.say(W.nm, [q[1]], this.askMenu(W)) })); for (const T of QE.topics) ch.push({ t: T.c, go: () => this.askTopic(W, T.id) }); ch.push({ t: '\u2190 Back', go: W.back }); return ch; }
  ask(W, line) { this.askW = W; this.setState({ ask: true }); this.say(W.nm, [line || W.hello || (W.sch === 'f' ? 'Ask away. I am no philosopher, but I have opinions.' : 'Ask. I will answer as ' + QE.voice[W.sch] + '.')], this.askMenu(W)); }
  askTopic(W, id) { const A = QE.ans[id][W.sch], R = QE.rival[W.sch], B = QE.ans[id][R]; this.setState({ ask: false });
    const menu = seen => { const ch = []; if (!seen.w) ch.push({ t: 'Why do you think so?', coral: true, go: () => this.say(W.nm, [A[1]], menu({ w: 1, r: seen.r })) });
      if (!seen.r) ch.push({ t: 'Who would disagree?', go: () => this.say(W.nm, [QE.lead[R] + ' \u201c' + B[0] + '\u201d', 'Their reason: ' + B[1]], menu({ w: seen.w, r: 1 })) });
      if (W.p && typeof DEBATES !== 'undefined' && DEBATES[W.p.id]) ch.push({ t: '\u2696 Debate it', go: () => this.debate(W.p) });
      ch.push({ t: 'Ask something else', go: () => this.ask(W, 'What else do you want to know?') }, { t: 'Thank you', go: () => this.closeDlg() }); return ch; };
    this.say(W.nm, ['\u201c' + QE.topics.find(t => t.id === id).q + '\u201d  ' + A[0]], menu({})); }
  setAskIn = el => { if (el && el !== this.askIn) { this.askIn = el; el.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Enter') { e.preventDefault(); this.askSubmit(); } }); } };
  askSubmit = () => { const el = this.askIn, W = this.askW; if (!el || !W) return; const q = (el.value || '').toLowerCase().trim(); if (!q) return; el.value = ''; el.blur(); let best = null, bs = 0;
    for (const T of QE.topics) { let n = 0; for (const k of T.k) if (q.indexOf(k) >= 0) n++; if (n > bs) { bs = n; best = T; } }
    if (best) this.askTopic(W, best.id); else this.ask(W, 'I am not sure what you are asking. I can speak about these.'); };
  give(L, p) { this.setStep(L, 2); this.setState({ letter: null }); this.chime(1); this.say(this.short(p).toUpperCase(), [L.reply, 'In plain words: ' + L.plain], null, () => { this.setState({ talk: p.id }); this.quiz(L, p); }); }
  quiz(L, p) { this.say(this.short(p).toUpperCase(), ['Before you go, a question. ' + L.q], L.choices.map(c => ({ t: c.t, go: () => this.answer(L, p, c) }))); }
  answer(L, p, c) { const nm = this.short(p).toUpperCase(); if (!c.ok) { this.say(nm, [c.r + ' Think again.'], L.choices.map(q => ({ t: q.t, go: () => this.answer(L, p, q) }))); return; }
    this.setStep(L, 3); this.setState({ stamp: L.id }); this.burst = { t: performance.now() }; this.chime(2); const N = this.nextLetter();
    this.say(nm, [c.r], (N ? [{ t: 'Next story: ' + N.title + ' · ' + YT(N.go) + ' →', go: () => { this.closeDlg(); this.jumpTo(N.go); }, coral: true }] : []).concat([{ t: 'Goodbye', go: () => this.closeDlg() }])); }
  // ---------------------------------------------------------------- emotes in Latin, and what people answer
  emote = i => { const E = EMOTES[i], now = performance.now(), av = this.av; av.said = E[0] + ' · ' + E[1]; av.saidT = now; this.setState({ emote: false }); this.walked(); this.blip(1.6); let n = 0;
    for (const f of this.folk) { if (n >= 2 || Math.hypot(f.x - av.x, f.z - av.z) > 4.5) continue; const R = EMO_REPLY[i][(f.say++) % EMO_REPLY[i].length]; f.said = R[0] + ' · ' + R[1]; f.saidT = now + 700 + n * 550; f.wait = Math.max(f.wait, 3); if (i === 2) f.follow = now + 15000; n++; }
    for (const p of this.people(this.state.year)) if (Math.hypot(p.spot[0] - av.x, p.spot[2] - av.z) < 4.5) this.pSaid = { id: p.id, t: p.hello[0] + ' · ' + p.hello[1], at: now + 900 };
    if (i === 0) for (const g of SPOT.geese) if (Math.hypot(g[0] - av.x, g[2] - av.z) < 6) { this.honk(); break; } };
  toggleEmote = () => this.setState({ emote: !this.state.emote });
  toggleSound = () => { const s = !this.state.sound; this.setState({ sound: s }); this.startAudio(); if (this.au) this.au.master.gain.setTargetAtTime(s ? 0.8 : 0, this.au.ctx.currentTime, 0.1); setTimeout(() => this.save(), 0); };
  toggleNight = () => { this.auto = false; this.nightGoal = this.nightGoal > 0.5 ? 0 : 1; this.setState({ nightOn: this.nightGoal > 0.5 }); };
  openTabella = () => this.setState({ sheet: 'tabella', emote: false });
  openLetters = () => this.openTabella();
  closeSheet = () => { if (this.state.sheet === 'dlg') { this.closeDlg(); return; } if (this.state.sheet) this.setState({ sheet: null, stamp: null, hint: false }); };
  beginHome = () => { this.setView('diorama'); this.begin(); };
  beginPlanet = () => { if (!HAS3D || IS3D) { this.setView('planet'); this.begin(); return; } this.go3d(() => { this.setView('planet'); this.begin(); }); };
  go3d(cb) { if (SCN !== 'urbs') { this.goScene('urbs', null, () => this.go3d(cb)); return; } if (this.R3) { this.use3d(true); cb && cb(); return; } if (this.loading3d) return; this.loading3d = true; this.setState({ load3d: true, prog3d: 0 }); const tk = this.load3dTok = (this.load3dTok || 0) + 1;
    clearTimeout(this.load3dWD); this.load3dWD = setTimeout(() => { if (this.dead || !this.loading3d || tk !== this.load3dTok) return; this.loading3d = false; this.setState({ load3d: false }); try { console.warn('roma3d: load timed out'); } catch (_) {} this.toast('The 3D world is taking too long to load. Staying in the diorama; try the globe button again.'); }, 30000);
    let done = 0; const total = 3, tick = () => { done++; if (this.dead) return; this.setState({ prog3d: Math.round(done / total * 100) }); if (done < total) return; this.loading3d = false;
      if (tk !== this.load3dTok) return; clearTimeout(this.load3dWD); let ok3 = false; try { ok3 = this.start3d(); } catch (e) { try { console.error('roma3d: ' + (e && e.message || e)); } catch (_) {} }
      if (!ok3) { this.r3d = null; this.R3 = null; this.setState({ load3d: false, fail: false }); this.toast('This browser cannot show the 3D planet (it needs WebGL 2). Staying in the diorama.'); return; } this.use3d(true); this.setState({ load3d: false }); cb && cb(); };
    const img = (url, f) => { const im = new Image(); im.decoding = 'async'; im.onload = () => { f(im); tick(); }; im.onerror = () => { this.loading3d = false; this.setState({ load3d: false }); this.toast('The 3D planet could not load. Staying in the diorama.'); }; im.src = url; };
    img(ASSET.ground, im => { this.groundImg = im; }); img(ASSET.worldImg, im => { this.worldImg = im; });
    img(ASSET.walk, im => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data; this.wmask = new Uint8Array(c.width * c.height); for (let i = 0; i < this.wmask.length; i++) this.wmask[i] = d[i * 4] > 127 ? 1 : 0; this.wmN = c.width; }); }
  use3d(on) { IS3D = on; this.r3d = on ? this.R3 : null; this.gl = { k: 0 }; if (on) { if (this.cd == null) { this.cd = CD0; this.cdT = CD0; this.yaw = -1.2; this.yawT = null; this.pitch = 0.5; } this.R3.setYear(this.state.year); }
    else { const dd = Math.hypot(this.av.x - META.island[0], this.av.z - META.island[1]); if (dd > META.island[2] - 1) { const p = this.nearestWalk(SPOT.courier[0] + 0.8, SPOT.courier[2] + 0.6, 30); if (p) { this.av.x = p[0]; this.av.z = p[1]; this.dog.x = p[0] + 0.4; this.dog.z = p[1] + 0.3; this.toast('Back in Rome: the diorama shows the city itself.'); } } this.path = null; }
    this.av.y = this.hAt(this.av.x, this.av.z); this.setState({ gl3: on, over: false }); this.resize(); this.dirty = true; }
  beginDiorama = () => { this.setView('diorama'); this.begin(); };
  setView = v => { this.setState({ view: v }); this.dirty = true; setTimeout(() => this.save(), 0); if (HAS3D && !(typeof WORLD !== 'undefined' && WORLD.mode === '3d')) { if (v === 'planet' && !IS3D) this.go3d(); else if (v === 'diorama' && IS3D) this.use3d(false); } };
  toggleView = () => { const v = this.state.view === 'planet' ? 'diorama' : 'planet'; this.setView(v); this.toast(v === 'planet' ? 'Planet view: the whole Roman world in 3D. Drag to turn, any direction.' : 'Diorama view: the city as a flat clay model, like a museum table.'); };
  begin = () => { this.setState({ title: false }); this.intro = performance.now(); this.ZT = this.zNear(); this.startAudio(); setTimeout(() => { if (!this.dead && !this.state.dlg) this.say('LUCIUS', OPENING, null); }, 2300); };
  nextLetter() { const all = LETTERS.slice().sort((a, b) => a.go - b.go), y = this.state.year; return all.find(l => this.step(l) < 3 && l.go > y) || all.find(l => this.step(l) < 3) || null; }
  goNext = () => { const L = this.nextLetter(); if (L) this.jumpTo(L.go); };
  openTime = () => this.setState({ sheet: 'time' });
  openHelp = () => this.setState({ sheet: 'help' });
  toast(t) { clearTimeout(this.toastT); this.setState({ toast: t }); this.toastT = setTimeout(() => { if (!this.dead) this.setState({ toast: '' }); }, 3600 + t.length * 30); }
  chapter(i) { if (this.dead || this.state.title) return; const L = LEVELS[i]; if (!L) return; this.chime(1);
    this.say('LEVEL ' + L.n, [L.name + '. ' + YT(Math.max(L.y0, -753)) + ' to ' + YT(L.y1) + '.', 'You are ' + L.hero + '. Home is ' + L.home.charAt(0).toLowerCase() + L.home.slice(1) + '.', L.idea], [{ t: 'Explore ' + YT(this.state.year), go: () => this.closeDlg(), coral: true }, { t: 'Open the timeline', go: () => { this.closeDlg(); this.openTime(); } }]); }
  goalOf() { const y = this.state.year, L = this.letterFor(y), carry = this.state.letter && LETTERS.find(l => l.id === this.state.letter);
    if (carry) { const p = ROME.find(q => q.id === carry.to); return { t: carry.clue, k: 'clue', who: p }; }
    const gk = IS3D && ROME.find(p => p.greek && y >= p.y0 && y <= p.y1 && !(this.state.debs || {})[p.id]); if (!L && gk) return { t: 'Sail to Athens: ' + gk.name + ' is at ' + gk.where + '.', k: 'greek', who: gk };
    const dbt = this.debatable(y); if ((!L || this.step(L) >= 3) && dbt) return { t: (L ? 'Letter delivered. ' : '') + 'Now debate ' + this.short(dbt) + ' (\u2696): ask, object, and win a page for the family book.', k: 'deb', who: dbt };
    if (!L) { const N = this.nextLetter(); return N ? { t: 'No letter waits in ' + YT(y) + '. Next story: ' + N.title + ', ' + YT(N.go) + '.', k: 'next', y: N.go } : { t: 'Every story is done. Explore any year.', k: 'none' }; }
    const k = this.step(L); if (k < 1) return { t: WD.goalCourier || 'Find the courier at the golden milestone in the Forum.', k: 'courier' };
    if (k < 3) return { t: 'Answer ' + this.short(ROME.find(q => q.id === L.to) || { short: '?' }) + "'s question.", k: 'talk' };
    const N = this.nextLetter(); return N ? { t: 'Story done. Next: ' + N.title + ', ' + YT(N.go) + '.', k: 'next', y: N.go } : { t: 'Every story is done. Explore any year.', k: 'none' }; }
  // the family book: the first Lucius wrote one question at the top, "How should a Roman live?"; every debate won adds an answer
  addPage(p, sc) { const C = typeof CODEX !== 'undefined' ? CODEX : null, t = C && C.th[p.id], ans = (t && t.l) || (p.say && p.say[0]) || ''; if (!ans) return null;
    const book = Object.assign({}, this.state.book || {}), fresh = !book[p.id]; book[p.id] = { y: this.state.year, n: t ? t.n : p.name, a: ans, gen: this.levelOf ? this.levelOf(this.state.year) : 1, sc: sc };
    this.setState({ book: book }); this.save({ book: book }); if (fresh) setTimeout(() => this.toast('A new page in the family book (' + Object.keys(book).length + ' so far).'), 400); return ans; }
  debatable(y) { if (typeof DEBATES === 'undefined') return null; const done = this.state.debs || {}; return this.people(y).find(p => DEBATES[p.id] && !p.greek && !(done[p.id] >= 45)) || null; }
  goGoal = () => { const g = this.goalOf(); if (g.k === 'deb') { const p = g.who, q0 = this.standP(p), w = this.reachNear(q0[0] + 0.5, q0[2] + 0.4, 20) || this.nearestWalk(p.spot[0] + 0.5, p.spot[2] + 0.5, 20); if (w) this.path = this.astar(this.av.x, this.av.z, w[0], w[1]); this.overOff(); this.toast('Walking to ' + this.short(p) + '. Tap them to debate.'); return; } if (g.k === 'greek') { const d = Math.hypot(g.who.spot[0] - this.av.x, g.who.spot[2] - this.av.z); if (d > 6) this.travelTo('Athenae', g.who); else this.walkTo(g.who.spot[0], g.who.spot[2]); return; } if (g.k === 'next') this.jumpTo(g.y); else if (g.k === 'courier') { const c = this.standC0(), p = this.reachNear(c[0] + 0.5, c[2] + 0.3, 20) || this.nearestWalk(c[0] + 0.6, c[2] + 0.4, 20); if (p) this.path = this.astar(this.av.x, this.av.z, p[0], p[1]); this.overOff(); this.toast(WD.walkCourier || 'Walking to the golden milestone.'); } else if (g.k === 'clue') this.toast('Not sure where? Tap a passer-by and they will point the way.'); else if (g.k === 'talk') { const L = this.letterFor(this.state.year), p = L && ROME.find(q => q.id === L.to); if (p) { const q0 = this.standP(p), w = this.reachNear(q0[0] + 0.5, q0[2] + 0.4, 20) || this.nearestWalk(p.spot[0] + 0.5, p.spot[2] + 0.5, 20); if (w) this.path = this.astar(this.av.x, this.av.z, w[0], w[1]); this.overOff(); } } else this.openTime(); };
  jumpTo = y => { this.setYear(y); this.setState({ sheet: null }); const L = this.letterFor(y); if (L && this.step(L) < 2) { const c = this.standC0(), p = this.reachNear(c[0] + 0.5, c[2] + 0.3, 20) || this.nearestWalk(c[0] + 0.6, c[2] + 0.4, 20); if (p) { this.path = this.astar(this.av.x, this.av.z, p[0], p[1]); } } };

  // ---------------------------------------------------------------- the legions march to war, by year
  warsNow() { const y = this.state.year; return typeof WARS === 'undefined' ? [] : WARS.filter(w => y >= w.y0 && y <= w.y1); }
  legions(add, now, calm) { const W = this.warsNow(); if (!W.length || SCN !== 'urbs') return; const T = calm ? 0 : now / 1000;
    const march = (pts, w, n, speed, gap) => { let L = 0; const seg = []; for (let i = 0; i < pts.length - 1; i++) { const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); seg.push([pts[i], pts[i + 1], L, l]); L += l; }
      const at = s => { for (const g of seg) if (s <= g[2] + g[3]) { const t = (s - g[2]) / g[3]; return [g[0][0] + (g[1][0] - g[0][0]) * t, g[0][1] + (g[1][1] - g[0][1]) * t, (g[1][0] - g[0][0]) / g[3], (g[1][1] - g[0][1]) / g[3]]; } return null; };
      const head = (T * speed + (w.y0 % 7)) % (L + gap);
      for (let i = 0; i < n; i++) { const r = Math.floor(i / 3), c = i % 3, s = head - r * 0.6; if (s < 0 || s > L) continue; const q = at(s); if (!q) continue; const x = q[0] - q[3] * (c - 1) * 0.42, z = q[1] + q[2] * (c - 1) * 0.42;
        if (!this.walkable(x, z)) continue; const fr = calm ? 0 : Math.floor((s / 0.12 + c * 2) % 6), fl = (q[2] * RH[0] + q[3] * RH[1]) < 0;
        add({ x: x, y: this.hAt(x, z), z: z, spr: (i === 1 ? 'legEC' : i === 0 || i === 2 ? 'legC' : 'leg') + '.w' + fr, flip: fl, k: 1, hit: { kind: 'war', w: w }, label: i === 1 ? w.en : null }); } };
    if (IS3D) { const cx = META.island[0], cz = META.island[1], R = META.island[2]; W.forEach(w => { const dx = w.to[0] - cx, dz = w.to[1] - cz, l = Math.hypot(dx, dz); march([[cx + dx / l * (R - 2), cz + dz / l * (R - 2)], w.to], w, 15, 1.8, 12); }); }
    else march([[-4.6, -1.6], [-6.0, -4.0], [-8.0, -6.6], [-9.6, -9.0]], W[0], 12, 0.55, 4); }

  // ---------------------------------------------------------------- townspeople: what they do, the news, errands, the way
  talkFolk(f) { this.spk = { x: f.x, z: f.z }; f.wait = Math.max(f.wait || 0, 12); f.talkT = performance.now(); this.walked(); const R = ROLES[f.role] || {};
    const hi = ['Salve! ', 'Ave, Luci! ', 'Salve, puer! '][(f.say++) % 3], E = this.errand;
    this.say((f.nm || 'A Roman').toUpperCase(), [hi + (E && E.to === f.role && E.f !== f ? 'Is that for me?' : 'What can I do for you?')], this.folkChoices(f)); }
  folkChoices(f) { const R = ROLES[f.role] || {}, nm = (f.nm || 'A Roman').toUpperCase(), back = t => () => this.say(nm, [t], this.folkChoices(f)), ch = [], y = this.state.year, E = this.errand;
    if (E && E.to === f.role && E.f !== f) ch.push({ t: '🎁 Give ' + E.item, go: () => this.deliver(f), coral: true });
    const carry = this.state.letter && LETTERS.find(l => l.id === this.state.letter), tp = carry ? ROME.find(q => q.id === carry.to) : this.people(y).filter(q => !q.greek)[0];
    if (tp) ch.push({ t: carry ? 'Where is ' + this.short(tp) + '?' : 'Is there a philosopher in town?', coral: !!carry && !ch.length, go: () => this.say(nm, [(carry ? '' : 'Yes, ' + tp.name + '. ') + 'Look for ' + tp.where + '.'], [{ t: 'Show me the way', coral: true, go: () => { this.closeDlg(); this.walkTo(tp.spot[0], tp.spot[2]); } }, { t: 'Gratias', go: () => this.closeDlg() }]) });
    ch.push({ t: 'What do you do?', go: back(R.what || 'This and that.') }, { t: 'What is the news?', go: back(this.news(f)) });
    if (!E && R.give) ch.push({ t: 'Can I help you?', go: () => { this.errand = { item: R.give[0], to: R.give[1], f: f, from: f.nm }; const T = ROLES[R.give[1]] || {};
      this.say(nm, ['You would? Take ' + R.give[0] + ' to ' + (T.art || 'someone') + '. ' + (T.hint || '')], [{ t: 'I will!', coral: true, go: () => { this.closeDlg(); this.toast('Errand: take ' + R.give[0] + ' to ' + (T.art || 'someone') + '.'); } }]); } });
    else if (E && E.f === f) ch.push({ t: 'Who was it for again?', go: back('Take ' + E.item + ' to ' + ((ROLES[E.to] || {}).art || 'someone') + '. ' + ((ROLES[E.to] || {}).hint || '')) });
    ch.push({ t: '\u2753 Ask a question', go: () => this.ask(this.whoF(f)) });
    if (f.follow > performance.now()) ch.push({ t: 'Thank you, you can go now', go: () => { f.follow = 0; f.wait = 2; this.closeDlg(); this.toast(f.nm + ' goes back to work.'); } });
    else ch.push({ t: 'Walk with me', go: () => { f.follow = performance.now() + 120000; f.tn = null; f.path = null; this.closeDlg(); this.toast(f.nm + ' walks with you. Talk to them again to say goodbye.'); } });
    ch.push({ t: 'Vale (goodbye)', go: () => this.closeDlg() }); return ch; }
  news(f) { const y = this.state.year, W = this.warsNow(); if (W.length && (f.say++) % 2 === 0) return 'The legions are marching to ' + W[0].where + '. ' + W[0].text.split('. ')[0] + '.'; const pool = FOLK_SAY.filter(s => y >= s[1] && y <= s[2]); return pool.length ? pool[(f.say++) % pool.length][0] : 'Nothing new. The river is high, the bread is dear.'; }
  deliver(f) { const E = this.errand; if (!E) return; this.errand = null; const c = (this.state.coins || 0) + 3; this.setState({ coins: c }); this.save({ coins: c }); this.chime(2); this.burst = { t: performance.now() };
    this.say((f.nm || 'A Roman').toUpperCase(), ['For me? ' + E.item.charAt(0).toUpperCase() + E.item.slice(1) + ' from ' + E.from + '! Gratias tibi.', 'You earn 3 asses. Your purse: ' + c + ' asses.'], [{ t: 'Vale!', coral: true, go: () => this.closeDlg() }]); }
  walkTo(x, z) { const t = this.nearestWalk(x + 0.5, z + 0.5, 20); if (!t) return; const inCity = q => Math.hypot(q[0] - META.island[0], q[1] - META.island[1]) < META.island[2] - 1;
    const path = IS3D && !(inCity(t) && inCity([this.av.x, this.av.z])) ? [t] : this.astar(this.av.x, this.av.z, t[0], t[1]); if (path) { this.path = path; this.goal = t; this.overOff(); } }

  // ---------------------------------------------------------------- disputatio: debate a thinker, point by point
  debate(p) { const D = DEBATES[p.id]; if (!D) return; this.deb = { p: p, D: D, r: 0, pts: 0, used: {}, max: D.rounds.length * 4 }; this.debRound(); }
  debName() { const d = this.deb, n = Math.round(d.pts / d.max * 8); return this.short(d.p).toUpperCase() + '  ·  ' + '●'.repeat(n) + '○'.repeat(8 - n); }
  debRound() { const d = this.deb, R = d.D.rounds[d.r]; d.used = {}; this.say(this.debName(), ['Point ' + (d.r + 1) + ' of ' + d.D.rounds.length + '. ' + R.said], this.debMoves()); }
  debMoves() { const d = this.deb, R = d.D.rounds[d.r], ch = [], sh = (d.r * 2 + d.p.id.length) % 3, order = [0, 1, 2].map(i => (i + sh) % 3);
    for (const i of order) if (!d.used[i]) ch.push({ t: R.moves[i].t, go: () => this.debMove(i) });
    const n = Object.keys(d.used).length; if (n) ch.push({ t: d.r + 1 < d.D.rounds.length ? 'Next point →' : 'Sum up →', coral: true, go: () => this.debNext() });
    ch.push({ t: 'Stop the debate', go: () => { this.deb = null; this.closeDlg(); } }); return ch; }
  debMove(i) { const d = this.deb, m = d.D.rounds[d.r].moves[i]; d.used[i] = 1; d.pts += m.u; if (m.u) this.chime(1);
    const tag = m.k === 'ask' ? '✔ A fair question: it makes them give reasons. +2' : m.k === 'counter' ? '✔ A real objection: it tests the claim. +2' : '✘ Weak move: ' + (m.f || 'it attacks the person, not the argument') + '.';
    this.say(this.debName(), [m.r, tag], this.debMoves()); }
  debNext() { const d = this.deb; d.r++; if (d.r < d.D.rounds.length) this.debRound(); else this.debEnd(); }
  debEnd() { const d = this.deb, p = d.p, sc = Math.round(d.pts / d.max * 100), best = Object.assign({}, this.state.debs || {}); best[p.id] = Math.max(best[p.id] || 0, sc); this.setState({ debs: best }); this.save({ debs: best }); const newPage = sc >= 45 && this.addPage(p, sc); this.chime(2); this.burst = { t: performance.now() };
    const v = sc >= 74 ? 'You argued like a philosopher: you asked for reasons and you tested them. (' + sc + '%)' : sc >= 45 ? 'A good debate. Next time, ask a question and raise an objection on every point. (' + sc + '%)' : 'You listened, but a debate needs questions and objections. (' + sc + '%)';
    this.deb = null; this.say(this.short(p).toUpperCase(), [v, 'Why this made sense in its time: ' + d.D.ctx].concat(newPage ? ['Lucius writes a new page in the family book: "' + newPage + '"'] : []), [{ t: 'Debate again', go: () => this.debate(p) }, { t: 'Vale', coral: true, go: () => this.closeDlg() }]); }

  // ---------------------------------------------------------------- the codex: eras, schools and thinkers, one level at a time
  cxOpen = (v) => { this.setState({ sheet: 'codex', cx: [v || { k: 'home' }] }); };
  cxPush(v) { this.setState({ cx: (this.state.cx || []).concat([v]) }); try { const el = this.host && this.host.querySelector('.ro-cx'); if (el) el.scrollTop = 0; } catch (e) {} }
  cxBack = () => { const c = (this.state.cx || []).slice(0, -1); if (!c.length) this.setState({ sheet: null }); else this.setState({ cx: c }); };
  cxHome() { return SCN === 'domus'; }
  inCity(f) { const go = () => { this.setState({ sheet: null }); f && f(); }; if (SCN === 'urbs') go(); else this.goScene('urbs', [7.6, 8.4], go); }
  toPlanet(f) { this.inCity(() => { if (!HAS3D) { this.toast('This browser cannot show the 3D world.'); return; } this.go3d(() => { this.setState({ view: 'planet' }); f && f(); }); }); }
  // hand a destination to the Roma board through this browser's storage, then let the link do the moving
  goto(o) { try { localStorage.setItem('roma.goto', JSON.stringify(Object.assign({ t: Date.now() }, o))); } catch (e) {} }
  applyGoto() { let g = null; try { g = JSON.parse(localStorage.getItem('roma.goto') || 'null'); localStorage.removeItem('roma.goto'); } catch (e) {} if (!g || this.cxHome() || Date.now() - (g.t || 0) > 120000) return;
    const after = () => { if (typeof g.year === 'number') this.setYear(g.year); const p = g.meet && ROME.find(q => q.id === g.meet); if (p) setTimeout(() => { if (!this.dead) this.meet(p); }, 300); };
    if (g.view === 'planet' && HAS3D) this.go3d(() => { this.setState({ view: 'planet' }); this.begin(); after(); }); else { this.setState({ view: 'diorama' }); this.begin(); after(); } }
  cxRow(t, sub, meta, col, go, extra) { return Object.assign({ key: 'r' + (this.cxK = (this.cxK || 0) + 1), isBtn: true, isLink: false, isH: false, isText: false, t: t, sub: sub || '', meta: meta || '', col: col || 'transparent', go: go, href: '#' }, extra || {}); }
  cxLink(t, sub, href, go, col) { return this.cxRow(t, sub, '→', col || '#c8644a', go || (() => {}), { isBtn: false, isLink: true, href: href }); }
  cxH(h) { return { key: 'h' + (this.cxK = (this.cxK || 0) + 1), isH: true, isBtn: false, isLink: false, isText: false, h: h, t: '', sub: '', meta: '', col: 'transparent', go: () => {}, href: '#' }; }
  cxP(t, sub) { return { key: 'p' + (this.cxK = (this.cxK || 0) + 1), isText: true, isH: false, isBtn: false, isLink: false, h: '', t: t, sub: sub, meta: '', col: 'transparent', go: () => {}, href: '#' }; }
  cxView() { const C = typeof CODEX !== 'undefined' ? CODEX : null, st = this.state.cx || [{ k: 'home' }], v = st[st.length - 1], R = [], home = this.cxHome(); this.cxK = 0; if (!C) return { title: '', crumb: '', intro: '', rows: [] };
    const sch = id => C.schools.find(q => q.id === id) || { name: '?', col: '#999', alt: '' }, TH = C.th, yrs = t => YT(t.b) + ' – ' + YT(t.d), byB = ids => ids.sort((a, b) => TH[a].b - TH[b].b);
    const thRow = id => { const t = TH[id], S = sch(t.s), dbt = typeof DEBATES !== 'undefined' && DEBATES[id] || (t.meet != null || t.athens != null); return this.cxRow(t.n, S.name + ' · ' + yrs(t), dbt ? '⚖' : '', S.col, () => this.cxPush({ k: 'th', id: id })); };
    const meetGo = (id, yr, planet) => this.cxRow((planet ? 'Sail to Athens: debate ' : 'Go and debate ') + TH[id].n.split(' ')[0], YT(yr) + (planet ? ' \u00b7 on the 3D world' : ' \u00b7 in the city'), '\u2192', '#c8644a', () => { const p = ROME_ALL().find(q => q.id === id); if (!p) return; const go = () => { this.setYear(yr); this.meet(p); }; if (planet) this.toPlanet(go); else this.inCity(() => { if (IS3D) { this.use3d(false); this.setState({ view: 'diorama' }); } go(); }); });
    let title = '', crumb = '', intro = '';
    if (v.k === 'home') { title = home ? "Diodotus' scroll chest" : 'Codex'; crumb = 'Everything in this world'; intro = 'Play the story, or open any era, school or thinker. Every scroll explains what the idea is and why it mattered.';
      R.push(this.cxH('Play'));
      if (home) R.push(this.cxRow('Walk out into Rome', 'The city as a clay model: letters, people, debates', '\u2192', '#c8644a', () => this.inCity()));
      else R.push(this.cxRow("Home to Lucius' house", 'The Domus, where every story starts', '\u2192', '#7e9a5b', () => { this.setState({ sheet: null }); this.goHome(); }));
      R.push(this.cxRow('The whole Roman world, in 3D', 'A small planet: sail to Athens, Alexandria, Britain', '\u2192', '#4b9a96', () => this.toPlanet()));
      R.push(this.cxH('Learn'));
      R.push(this.cxRow('What is philosophy?', 'Three questions every school tried to answer', '', '#9b7fc4', () => this.cxPush({ k: 'what' })));
      R.push(this.cxRow('Six eras of Rome', 'From the founding to the closing of the schools', C.eras.length + ' eras', '#B5623D', () => this.cxPush({ k: 'eras' })));
      R.push(this.cxRow('Schools of philosophy', 'What each one is, its big ideas, and something to try', C.schools.length + ' schools', '#c99a2e', () => this.cxPush({ k: 'schools' })));
      R.push(this.cxRow('Every thinker, in order', 'From Socrates to Boethius', Object.keys(TH).length + '', '#5b84c4', () => this.cxPush({ k: 'all' })));
      R.push(this.cxRow('Debates you can have', 'Ask, object, and avoid the weak moves', '⚖', '#c8644a', () => this.cxPush({ k: 'debates' })));
      { const nb = Object.keys(this.state.book || {}).length; R.splice(1, 0, this.cxRow('Liber familiae: the family book', nb ? nb + (nb === 1 ? ' page' : ' pages') + ' of answers, written by six Luciuses' : 'One question, waiting for answers', '\u270e', '#8a5a3c', () => this.cxPush({ k: 'book' }))); }
      R.push(this.cxH('How this world was made'));
      for (const b of [['Insula.dc.html', "The thinkers' island", 'Walk between the schools of the ancient world'], ['Story.dc.html', 'The story, level by level', 'Main story, side jobs and set pieces for each era'], ['Main.dc.html', 'Roman design patterns', 'Patterns and paint, era by era'], ['Palette.dc.html', 'The palette', 'Pigments and colours of each period'], ['Storyboard.dc.html', 'Storyboard', 'Lifespans and scenes across the timeline'], ['Kit.dc.html', 'Component kit', 'The game’s parts, ready to reuse'], ['Research.dc.html', 'Research', 'Sources, buildings and people']]) R.push(this.cxLink(b[1], b[2] + ' · best on a laptop', b[0], () => {}, '#8a7458')); }
    else if (v.k === 'book') { title = 'Liber familiae'; crumb = 'Codex'; intro = 'In 753 BCE the first Lucius wrote one question at the top of a scroll: "How should a Roman live?" Every Lucius after him added what the wisest people of his time answered. Win a debate, and the answer goes into the book.';
      const B = this.state.book || {}, ids = Object.keys(B).sort((a, b) => B[a].y - B[b].y); if (!ids.length) R.push(this.cxP('No pages yet.', 'Find someone marked \u2696 in the city, talk with them, and win the debate. Their answer is written here.'));
      for (const id of ids) { const g = B[id]; R.push(this.cxP(YT(g.y) + ' \u00b7 ' + g.n + ':', g.a)); }
      const left = Object.keys(typeof DEBATES !== 'undefined' ? DEBATES : {}).filter(id => !B[id]); if (left.length) { R.push(this.cxH('Still to ask')); for (const id of left) if (TH[id]) R.push(thRow(id)); } }
    else if (v.k === 'what') { title = 'What is philosophy?'; crumb = 'Codex'; intro = C.what; R.push(this.cxH('The three questions')); R.push(this.cxP('What is the world made of?', 'Atoms and void, divine reason, perfect Forms, or one source of everything?')); R.push(this.cxP('How can we know anything?', 'Trust the senses, trust reason, or suspend judgement?')); R.push(this.cxP('How should we live?', 'Virtue, pleasure, duty to the city, or turning inward to God?')); R.push(this.cxH('How to use this')); R.push(this.cxP('', 'Open a school to see what it is, then meet its thinkers in the game and debate them. Each debate ends by showing why the idea made sense in its own time.')); R.push(this.cxRow('Schools of philosophy', 'Start here', '\u2192', '#c99a2e', () => this.cxPush({ k: 'schools' }))); }
    else if (v.k === 'eras') { title = 'Six eras of Rome'; crumb = 'Codex'; intro = 'Each era is a level of the game. As the empire grows, philosophy grows with it.'; for (let i = 0; i < C.eras.length; i++) { const E = C.eras[i]; R.push(this.cxRow(E.n + '. ' + E.name, YT(E.y0) + ' – ' + YT(E.y1), '', E.col, () => this.cxPush({ k: 'era', i: i }))); } }
    else if (v.k === 'era') { const E = C.eras[v.i]; title = E.n + '. ' + E.name; crumb = 'Codex › Eras'; intro = E.idea + ' You play ' + E.hero + '.';
      R.push(this.cxH('What happened')); for (const e of E.ev) R.push(this.cxRow(YT(e[0]), e[1], '\u2192', E.col, () => this.inCity(() => this.jumpTo(e[0]))));
      const alive = byB(Object.keys(TH).filter(id => TH[id].d >= E.y0 && TH[id].b <= E.y1)), ss = [...new Set(alive.map(id => TH[id].s))];
      if (ss.length) { R.push(this.cxH('Schools at work')); for (const id of ss) { const S = sch(id); R.push(this.cxRow(S.name, S.alt, '', S.col, () => this.cxPush({ k: 'school', id: id }))); } }
      if (alive.length) { R.push(this.cxH('Thinkers alive in this era')); for (const id of alive) R.push(thRow(id)); } else R.push(this.cxP('No school yet.', 'Romans of this era learned virtue from family stories and the examples of their ancestors, not from books.')); }
    else if (v.k === 'schools') { title = 'Schools of philosophy'; crumb = 'Codex'; intro = 'A school was a community with a founder, a place and a way of life, not only a set of opinions. Tap one to see what it is.'; for (const S of C.schools) R.push(this.cxRow(S.name, S.alt + ' · from ' + YT(S.start), '', S.col, () => this.cxPush({ k: 'school', id: S.id }))); }
    else if (v.k === 'school') { const S = sch(v.id); title = S.name; crumb = 'Codex › Schools › ' + S.alt; intro = S.what;
      R.push(this.cxP('Founded:', S.founder + ', ' + S.place + ', from ' + YT(S.start) + '.')); R.push(this.cxH('Big ideas')); for (const q of S.ideas) R.push(this.cxP(q[0] + '.', q[1].charAt(0).toUpperCase() + q[1].slice(1) + '.'));
      R.push(this.cxH('Try it')); R.push(this.cxP('', S.tryit)); R.push(this.cxH('In Rome')); R.push(this.cxP('', S.rome));
      const mem = byB(Object.keys(TH).filter(id => TH[id].s === v.id)); if (mem.length) { R.push(this.cxH('Its thinkers')); for (const id of mem) R.push(thRow(id)); } }
    else if (v.k === 'all') { title = 'Every thinker, in order'; crumb = 'Codex'; intro = 'Sorted by birth. ⚖ marks someone you can debate in the game.'; for (const id of byB(Object.keys(TH))) R.push(thRow(id)); }
    else if (v.k === 'debates') { title = 'Debates you can have'; crumb = 'Codex'; intro = 'Each debate goes point by point. Ask a question to make them give reasons, raise an objection to test the claim, and avoid weak moves: attacking the person, counting heads, or dismissing an idea without a reason. At the end you learn why the idea made sense in its own time.';
      const ids = byB(Object.keys(TH).filter(id => TH[id].meet != null || TH[id].athens != null)); for (const id of ids) R.push(thRow(id)); }
    else if (v.k === 'th') { const t = TH[v.id], S = sch(t.s); title = t.n; crumb = 'Codex › ' + S.name; intro = t.nw || '';
      R.push(this.cxP('Lived:', yrs(t) + (t.wh ? ', ' + t.wh : '') + '.'));
      if (t.meet != null) R.push(meetGo(v.id, t.meet, false)); if (t.athens != null) R.push(meetGo(v.id, t.athens, true));
      R.push(this.cxH('Three questions')); if (t.w) R.push(this.cxP('What is the world made of?', t.w)); if (t.k) R.push(this.cxP('How can we know anything?', t.k)); if (t.l) R.push(this.cxP('How should we live?', t.l)); if (t.m) R.push(this.cxP('How did he think?', t.m));
      if (t.ideas && t.ideas.length) { R.push(this.cxH('Key ideas')); for (const q of t.ideas) R.push(this.cxP(q[0] + ':', q[1])); }
      if (t.at && t.st && t.st.length) { R.push(this.cxH('An argument: ' + t.at)); t.st.forEach((x, i) => R.push(this.cxP((i + 1) + '.', x))); if (t.c) R.push(this.cxP('So:', t.c)); }
      R.push(this.cxH('His school')); R.push(this.cxRow(S.name, S.alt, '', S.col, () => this.cxPush({ k: 'school', id: S.id }))); }
    return { title: title, crumb: crumb, intro: intro, rows: R, back: st.length > 1 }; }

  // ---------------------------------------------------------------- moving between eras with one tap
  levelOf(y) { let i = 0; if (typeof LEVELS !== 'undefined') LEVELS.forEach((L, k) => { if (y >= L.y0) i = k; }); return i; }
  eraStep = d => { if (typeof LEVELS === 'undefined') return; const i = Math.max(0, Math.min(LEVELS.length - 1, this.levelOf(this.state.year) + d)); if (i === this.levelOf(this.state.year)) { this.toast(d < 0 ? 'This is the first era.' : 'This is the last era.'); return; }
    const L = LEVELS[i], N = LETTERS.filter(l => l.go >= L.y0 && l.go <= L.y1).sort((a, b) => a.go - b.go)[0]; this.jumpTo(N ? N.go : Math.round((Math.max(L.y0, -753) + L.y1) / 2)); };
  eraPrev = () => this.eraStep(-1);
  eraNext = () => this.eraStep(1);
  travelTo(id, p) { const c = this.cityList().find(q => q.id === id); if (!c) return; let best = null; const cx = p ? p.spot[0] : c.x, cz = p ? p.spot[2] : c.z;
    for (let k = 0; k < 80 && !best; k++) { const a = k * 2.4, r = (p ? 0.7 : 1.6) + k * 0.05, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; if (this.walkable(x, z)) best = [x, z]; }
    if (!best) best = [cx, cz]; this.av.x = best[0]; this.av.z = best[1]; this.av.y = this.hAt(best[0], best[1]); this.dog.x = best[0] + 0.4; this.dog.z = best[1] + 0.3; this.path = null; this.setState({ sheet: null, over: false }); this.cdT = CD0;
    this.toast(p ? 'You arrive in ' + c.la + '. ' + p.name + ' is here, at ' + p.where + '.' : 'You arrive at ' + c.la + '. ' + (c.id === 'Roma' ? 'Home.' : 'Walk back to Rome, or open the map to travel again.')); }
  meet(p) { if (!p.greek && SCN !== 'urbs' && SCENES.urbs.ROME.includes(p)) { this.inCity(() => this.meet(p)); return; } if (p.greek && !IS3D) { this.toPlanet(() => this.meet(p)); return; } if (this.state.year < p.y0 || this.state.year > p.y1) this.setYear(p.go); const id = p.greek ? 'Athenae' : 'Roma'; if (IS3D) this.travelTo(id, p); else { this.setState({ sheet: null }); this.walkTo(p.spot[0], p.spot[2]); } }

  // ---------------------------------------------------------------- sound, made in the browser: no recordings
  startAudio() {
    if (this.au) { if (this.au.ctx.state === 'suspended') this.au.ctx.resume(); return; }
    try { const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; const ctx = new AC(), master = ctx.createGain(); master.gain.value = this.state.sound ? 0.8 : 0; master.connect(ctx.destination);
      const P = this.sndPrefs(), bus = v => { const g = ctx.createGain(); g.gain.value = v; g.connect(master); return g; }, mus = bus(0), amb = bus(P.a), fx = bus(P.f);
      // the music goes through a soft low-pass and a small stone room
      const mIn = ctx.createGain(), soft = ctx.createBiquadFilter(); soft.type = 'lowpass'; soft.frequency.value = 2300; soft.Q.value = 0.3; mIn.connect(soft); soft.connect(mus);
      const len = Math.floor(ctx.sampleRate * 2.8), ir = ctx.createBuffer(2, len, ctx.sampleRate), at = ctx.sampleRate * 0.012; for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3.2) * (i < at ? i / at : 1); }
      const verb = ctx.createConvolver(); verb.buffer = ir; const wet = ctx.createGain(); wet.gain.value = 0.45; soft.connect(verb); verb.connect(wet); wet.connect(mus);
      // the drone: a low fifth that breathes very slowly
      const drone = ctx.createGain(); drone.gain.value = 0; drone.connect(mIn); [73.42, 110, 146.83].forEach((f, i) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'sine'; o.frequency.value = f; o.detune.value = (i - 1) * 3; g.gain.value = [0.5, 0.34, 0.16][i]; o.connect(g); g.connect(drone); o.start(); });
      const lfo = ctx.createOscillator(), lg = ctx.createGain(); lfo.frequency.value = 0.06; lg.gain.value = 0.25; const dmod = ctx.createGain(); dmod.gain.value = 1; drone.disconnect(); drone.connect(dmod); dmod.connect(mIn); lfo.connect(lg); lg.connect(dmod.gain); lfo.start();
      const nb = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), d = nb.getChannelData(0); let last = 0; for (let i = 0; i < d.length; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.5; }
      const bed = (f, q, type) => { const src = ctx.createBufferSource(); src.buffer = nb; src.loop = true; const fl = ctx.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = ctx.createGain(); g.gain.value = 0; src.connect(fl); fl.connect(g); g.connect(amb); src.start(); return g; };
      this.au = { ctx: ctx, master: master, mus: mus, amb: amb, fx: fx, mIn: mIn, drone: drone, nb: nb, crowd: bed(520, 0.7, 'lowpass'), water: bed(950, 0.9, 'bandpass'), wind: bed(260, 0.5, 'lowpass'), rain: bed(2600, 0.5, 'highpass'), note: 0, bird: 0, mel: 0, mu: { next: performance.now() + 2200, deg: 0, left: 0, dir: 1 } };
    } catch (e) { this.au = null; }
  }
  // ---- sound settings: three volumes (music, the city, effects) and a style for the music; kept on this device
  sndPrefs() { if (!this.snd) { let v = null; try { v = JSON.parse(localStorage.getItem('roma.snd') || 'null'); } catch (_) {} this.snd = Object.assign({ m: 0.6, a: 0.8, f: 0.8, s: 'lyre' }, v || {}); } return this.snd; }
  setSnd(k, v) { const P = this.sndPrefs(); P[k] = v; try { localStorage.setItem('roma.snd', JSON.stringify(P)); } catch (_) {} const a = this.au;
    if (a) { const T = a.ctx.currentTime; if (k === 'a') a.amb.gain.setTargetAtTime(v, T, 0.2); if (k === 'f') a.fx.gain.setTargetAtTime(v, T, 0.2); if (k === 's' || k === 'm') { a.mu.next = performance.now() + 500; a.mu.left = 0; } }
    if (!this.state.sound && v > 0 && k !== 's') { this.setState({ sound: true }); if (a) a.master.gain.setTargetAtTime(0.8, a.ctx.currentTime, 0.1); }
    this.setState({ sndRev: (this.state.sndRev || 0) + 1 }); if (k === 'f' && v > 0) setTimeout(() => this.chime(1), 60); }
  openSnd = () => { this.startAudio(); this.setState({ sheet: 'snd' }); };
  // ---- the instruments, all made here: a lyre string, an aulos reed, and soft held chords
  pluck(f, v, pan, when) { const a = this.au; if (!a || !this.state.sound) return; try { const c = a.ctx, t = c.currentTime + (when || 0), o1 = c.createOscillator(), o2 = c.createOscillator(), g2 = c.createGain(), lp = c.createBiquadFilter(), g = c.createGain();
      o1.type = 'triangle'; o1.frequency.value = f; o2.type = 'sine'; o2.frequency.value = f * 2.004; g2.gain.value = 0.2; o2.connect(g2); g2.connect(lp); o1.connect(lp);
      lp.type = 'lowpass'; lp.Q.value = 0.4; lp.frequency.setValueAtTime(Math.min(f * 6, 4200), t); lp.frequency.exponentialRampToValueAtTime(Math.max(f * 1.4, 260), t + 1.8);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + 0.008); g.gain.exponentialRampToValueAtTime(v * 0.32, t + 0.4); g.gain.exponentialRampToValueAtTime(0.0001, t + 3.2); lp.connect(g);
      let n = g; if (c.createStereoPanner && pan) { const p = c.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); g.connect(p); n = p; } n.connect(a.mIn); o1.start(t); o2.start(t); o1.stop(t + 3.3); o2.stop(t + 3.3); } catch (e) {} }
  reed(f, v, dur, pan, when) { const a = this.au; if (!a || !this.state.sound) return; try { const c = a.ctx, t = c.currentTime + (when || 0), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter(), g = c.createGain(), vib = c.createOscillator(), vg = c.createGain(), og = c.createGain();
      o.type = 'sawtooth'; o.frequency.value = f; o2.type = 'sine'; o2.frequency.value = f; og.gain.value = 0.35; vib.frequency.value = 4.6; vg.gain.value = f * 0.0045; vib.connect(vg); vg.connect(o.frequency); vg.connect(o2.frequency);
      lp.type = 'lowpass'; lp.frequency.value = 700 + f * 1.2; lp.Q.value = 0.6; o.connect(og); og.connect(lp); o2.connect(lp); lp.connect(g);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + 0.3); g.gain.setValueAtTime(v, t + Math.max(0.35, dur - 0.7)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      let n = g; if (c.createStereoPanner && pan) { const p = c.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); g.connect(p); n = p; } n.connect(a.mIn); [o, o2, vib].forEach(x => { x.start(t); x.stop(t + dur + 0.1); }); } catch (e) {} }
  hold(fs, v, dur) { const a = this.au; if (!a || !this.state.sound) return; try { const c = a.ctx, t = c.currentTime; fs.forEach((f, i) => { const o = c.createOscillator(), g = c.createGain(); o.type = 'sine'; o.frequency.value = f; o.detune.value = (i - 1) * 4;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v / (1 + i * 0.4), t + 2.2); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g); g.connect(a.mIn); o.start(t); o.stop(t + dur + 0.1); }); } catch (e) {} }
  // each age has its own mode (all on D): plain in the time of the kings, bright in the Pax Romana, darker at the end
  scaleFor(y) { return y < -509 ? [0, 3, 5, 7, 10] : y < -133 ? [0, 2, 3, 5, 7, 9, 10] : y < -27 ? [0, 2, 4, 5, 7, 9, 10] : y < 180 ? [0, 2, 4, 6, 7, 9, 11] : y < 400 ? [0, 2, 3, 5, 7, 9, 10] : [0, 1, 3, 5, 7, 8, 10]; }
  stepMusic(now) {
    const a = this.au, M = a.mu, P = this.sndPrefs(), T = a.ctx.currentTime, n = this.night || 0, storm = this.wx ? this.wx.storm : 0, talk = !!(this.state.dlg || this.deb);
    a.mus.gain.setTargetAtTime(P.m * (talk ? 0.55 : 1) * (1 - storm * 0.35), T, 0.9);
    a.drone.gain.setTargetAtTime(P.m > 0 ? ({ calm: 0.07, lyre: 0.04, aulos: 0.035 }[P.s] || 0.04) * (1 + n * 0.3) : 0, T, 2.5);
    if (P.m <= 0 || now < M.next) return;
    const sc = this.scaleFor(this.state.year), L = sc.length, base = n > 0.5 ? 146.83 : 293.66, slow = 1 + n * 0.45, fOf = d => base * Math.pow(2, (sc[((d % L) + L) % L] + 12 * Math.floor(d / L)) / 12);
    if (M.left <= 0) { M.left = 4 + (Math.random() * 4 | 0); M.deg = [0, 2, L > 5 ? 4 : 3][Math.random() * 3 | 0]; M.dir = Math.random() < 0.5 ? 1 : -1;
      if (P.s === 'calm') { const r = fOf(M.deg) / 2; this.hold([r, r * 1.5, r * 2], 0.028, 9 * slow); } else this.pluck(fOf(0) / 2, 0.045, -0.25); }
    else { const r = Math.random(), st = r < 0.55 ? 1 : r < 0.8 ? 2 : r < 0.9 ? 0 : 3; if (Math.random() < 0.25 || M.deg > L + 3 || M.deg < -2) M.dir *= -1; M.deg += st * M.dir; }
    M.left--; let d = M.deg; if (M.left === 0) d = M.deg = Math.abs(M.deg) <= Math.abs(M.deg - L) ? 0 : L;   // each phrase comes home
    const f = fOf(d), pan = (Math.random() - 0.5) * 0.5, v = 0.07;
    if (P.s === 'aulos') { const dur = (2 + Math.random() * 1.2) * slow; this.reed(f, v * 0.6, dur, pan); M.next = now + dur * 900; }
    else if (P.s === 'calm') { if (Math.random() < 0.6) this.pluck(f, v * 0.6, pan); M.next = now + (2600 + Math.random() * 2000) * slow; }
    else { this.pluck(f, v, pan); if (Math.random() < 0.16) this.pluck(f * 1.5, v * 0.3, -pan, 0.14); M.next = now + (950 + Math.random() * 700) * slow * (M.left === 0 ? 2 : 1); }
    if (M.left === 0) M.next += (4500 + Math.random() * 6000) * slow;   // a rest between phrases
  }
  tone(f0, f1, dur, vol, type, pan, when, bus) { const a = this.au; if (!a || !this.state.sound) return; try { const c = a.ctx, t = c.currentTime + (when || 0), o = c.createOscillator(), g = c.createGain(); o.type = type || 'sine'; o.frequency.setValueAtTime(f0, t); if (f1) o.frequency.exponentialRampToValueAtTime(f1, t + dur * 0.8); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let n = g; if (c.createStereoPanner && pan) { const p = c.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); g.connect(p); n = p; } o.connect(g); n.connect(a[bus] || a.fx); o.start(t); o.stop(t + dur + 0.05); } catch (e) {} }
  tick(vol, f) { const a = this.au; if (!a || !this.state.sound) return; try { const c = a.ctx, s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime; s.buffer = a.nb; fl.type = 'bandpass'; fl.frequency.value = f || 1700; fl.Q.value = 1.2; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.07); s.connect(fl); fl.connect(g); g.connect(a.fx); s.start(t, Math.random() * 1.5, 0.09); } catch (e) {} }
  blip(k) { this.tone(880 * (k || 1), 0, 0.05, 0.025, 'triangle'); }
  chime(k) { const base = [523, 587, 659][k || 0]; [1, 1.25, 1.5, 2].forEach((m, i) => this.tone(base * m, 0, 0.9, 0.06, 'triangle', 0, i * 0.09)); }
  honk() { this.tone(420, 360, 0.18, 0.06, 'square', 0, 0); this.tone(400, 340, 0.2, 0.05, 'square', 0, 0.22); }
  stepAudio(now) {
    const a = this.au; if (!a || !this.state.sound || a.ctx.state !== 'running') return; const av = this.av, c = a.ctx, T = c.currentTime;
    const dF = Math.hypot(av.x - SOUND.forum[0], av.z - SOUND.forum[1]), dM = Math.hypot(av.x - SOUND.market[0], av.z - SOUND.market[1]); let dR = 99; for (const q of SOUND.river) dR = Math.min(dR, Math.hypot(av.x - q[0], av.z - q[1]));
    const day = 1 - this.night;
    a.crowd.gain.setTargetAtTime((clamp(1 - dF / 9, 0, 1) * 0.32 + clamp(1 - dM / 5, 0, 1) * 0.22) * (0.35 + 0.65 * day), T, 0.4);
    a.water.gain.setTargetAtTime(clamp(1 - (dR - 1.5) / 4, 0, 1) * 0.2, T, 0.4); a.wind.gain.setTargetAtTime(0.05 + this.night * 0.05 + (this.wx ? this.wx.wind * 0.22 + this.wx.storm * 0.12 : 0), T, 0.8); a.rain.gain.setTargetAtTime(this.rainA * 0.18, T, 0.6);
    // the lyre player: find him by ear
    const L = SPOT.lyre, dl = Math.hypot(av.x - L[0], av.z - L[2]), pan = clamp(((L[0] - av.x) * RH[0] + (L[2] - av.z) * RH[1]) / 6, -0.8, 0.8);
    if (now > a.note && dl < 14) { const MEL = [0, 3, 5, 7, 5, 3, 0, -2, 0, 7, 10, 7, 5, 3, 5, 0], step = MEL[a.mel % MEL.length], f = 293.66 * Math.pow(2, step / 12), v = 0.13 / (1 + dl * dl * 0.06);
      this.tone(f, f * 0.997, 1.4, v * 0.7, 'triangle', pan, 0, 'amb'); this.tone(f * 2, 0, 0.5, v * 0.18, 'sine', pan, 0, 'amb'); a.mel++; a.note = now + (a.mel % 4 === 0 ? 760 : 380); this.notes = (this.notes || []).concat([{ t: now, x: (Math.random() - 0.5) * 0.4 }]).slice(-6); }
    this.stepMusic(now);
    // birdsong by day, away from the crowd
    if (now > a.bird) { a.bird = now + 2200 + Math.random() * 5000; if (day > 0.5 && this.rainA < 0.3 && dF > 4) { const f = 2400 + Math.random() * 1400, n = 2 + (Math.random() * 3 | 0); for (let i = 0; i < n; i++) this.tone(f, f * 1.35, 0.09, 0.03, 'sine', (Math.random() - 0.5) * 1.4, i * 0.12, 'amb'); } }
  }
  // ---------------------------------------------------------------- weather and the hour: day, dusk, night with lamps, rain
  stepMood(dt, now) {
    if (this.auto && !this.rm) { const P = 230000, p = ((now - this.cycleT) / P) % 1; this.nightGoal = p > 0.66 && p < 0.92 ? 1 : 0; }
    const k = this.rm ? 1 : dt * 0.22; this.night += clamp(this.nightGoal - this.night, -k, k);
    this.stepWeather(dt, now);
    const av = this.av; av.wet = clamp((av.wet || 0) + (this.rainA > 0.3 ? dt * 0.15 : -dt * 0.035), 0, 1); this.folkWet = clamp((this.folkWet || 0) + (this.rainA > 0.3 ? dt * 0.12 : -dt * 0.03), 0, 1);
    if (Math.abs(this.night - this.nightGoal) > 0.001 || this.rainA > 0.001) this.dirty = true;
  }
  drawNightSky(ctx, now) { const n = this.night || 0; if (n < 0.03) return; const W = this.cv.width, H = this.cv.height, d = this.dpr; ctx.save();
    ctx.fillStyle = 'rgba(14,20,48,' + (0.72 * n).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H);
    const st = this.stars || (this.stars = Array.from({ length: 90 }, (_, i) => [((i * 97.13) % 100) / 100, ((i * 61.7) % 45) / 100, (i % 3) + 1, i * 1.7]));
    ctx.fillStyle = '#fff6e0'; for (const s of st) { ctx.globalAlpha = n * (0.55 + 0.45 * Math.sin(now * 0.0018 + s[3])); ctx.fillRect(s[0] * W, s[1] * H, s[2] * d * 0.65, s[2] * d * 0.65); }
    const mx = W * 0.78, my = H * 0.1, mr = 15 * d; ctx.globalAlpha = n; const q = ctx.createRadialGradient(mx, my, mr * 0.6, mx, my, mr * 4); q.addColorStop(0, 'rgba(220,228,255,0.35)'); q.addColorStop(1, 'rgba(220,228,255,0)'); ctx.fillStyle = q; ctx.beginPath(); ctx.arc(mx, my, mr * 4, 0, TAU); ctx.fill();
    ctx.fillStyle = '#f4f1e4'; ctx.beginPath(); ctx.arc(mx, my, mr, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(14,20,48,0.85)'; ctx.beginPath(); ctx.arc(mx + mr * 0.45, my - mr * 0.15, mr * 0.92, 0, TAU); ctx.fill(); ctx.restore(); }
  drawMood(now) {
    this.drawWx2d(now); const ctx = this.cx, n = this.night, g = 4 * n * (1 - n), W = this.cv.width, H = this.cv.height, d = this.dpr, Z = this.Z * d; if (n < 0.01 && g < 0.02) return;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (g > 0.02) { ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = 'rgba(255,150,70,' + (g * 0.6).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); }
    if (n > 0.01) {
      // moonlight: a cool, darker grade, with pools of warm light that show true colours around the lantern and fires
      const oc = this.nightC || (this.nightC = document.createElement('canvas')); if (oc.width !== W || oc.height !== H) { oc.width = W; oc.height = H; } const g2 = oc.getContext('2d');
      g2.globalCompositeOperation = 'source-over'; g2.fillStyle = 'rgb(' + (255 - 178 * n | 0) + ',' + (255 - 158 * n | 0) + ',' + (255 - 92 * n | 0) + ')'; g2.fillRect(0, 0, W, H);
      g2.globalCompositeOperation = 'lighter'; const fl = this.rm ? 1 : 0.88 + 0.12 * Math.sin(now * 0.017) * Math.sin(now * 0.031);
      const pool = (x, y, rad, a) => { const q = g2.createRadialGradient(x, y, 0, x, y, rad); q.addColorStop(0, 'rgba(255,206,150,' + a.toFixed(3) + ')'); q.addColorStop(0.5, 'rgba(230,170,110,' + (a * 0.45).toFixed(3) + ')'); q.addColorStop(1, 'rgba(0,0,0,0)'); g2.fillStyle = q; g2.beginPath(); g2.arc(x, y, rad, 0, TAU); g2.fill(); };
      const me = this.flameXY ? [this.flameXY[0], this.flameXY[1] + 0.25 * this.Z] : null; if (me && this.lampOn()) pool(me[0] * d, me[1] * d, 2.6 * Z * fl, 0.95 * n);
      for (const f of SOUND.fires) { const w = this.toWarp(...this.pt(f[0], f[1] + 0.2, f[2])); if (w) pool(w[0] * d, w[1] * d, 1.9 * Z * fl, 0.85 * n); }
      ctx.globalCompositeOperation = 'saturation'; ctx.fillStyle = 'rgba(128,128,128,' + (0.32 * n).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'multiply'; ctx.drawImage(oc, 0, 0);
      // a soft glow in the air around the lights
      ctx.globalCompositeOperation = 'lighter'; const glow = (x, y, rad, a) => { const q = ctx.createRadialGradient(x, y, 0, x, y, rad); q.addColorStop(0, 'rgba(255,186,96,' + a + ')'); q.addColorStop(0.45, 'rgba(255,140,60,' + a * 0.3 + ')'); q.addColorStop(1, 'rgba(255,120,40,0)'); ctx.fillStyle = q; ctx.beginPath(); ctx.arc(x, y, rad, 0, TAU); ctx.fill(); };
      if (me && this.lampOn()) glow(me[0] * d, me[1] * d - 0.25 * Z, 1.3 * Z * fl, (0.28 * n).toFixed(3));
      for (const f of SOUND.fires) { const w = this.toWarp(...this.pt(f[0], f[1] + 0.3, f[2])); if (w) glow(w[0] * d, w[1] * d, 1.2 * Z * fl, (0.3 * n).toFixed(3)); }
    }
    ctx.restore();
  }
  // a lamp only after dark, and only once it is properly dark: with a hint of hysteresis so it does not flicker on and off at dusk
  lampOn() { const n = this.night || 0; this.lampS = this.lampS ? n > 0.45 : n > 0.6; return this.lampS; }
  flameAt(o) { if (!o || !o.bb || !/\.lw?\d?$/.test(o.spr) || !/\.l/.test(o.spr)) return null; const m = SPR[o.spr]; if (!m || m.length < 9) return null; const bb = o.bb, fx = o.flip ? m[2] - m[7] : m[7]; return [bb[0] + fx / m[2] * (bb[2] - bb[0]), bb[1] + m[8] / m[3] * (bb[3] - bb[1]), (bb[3] - bb[1]) / m[3] * m[6]]; }
  drawFlame(ctx, F, now) { // the laterna: warm light through horn panes, and a small flame that flickers inside
    const x = F[0], y = F[1], pu = F[2], t = now / 1000, fl = this.rm ? 1 : 0.82 + 0.18 * Math.sin(t * 17) * Math.sin(t * 7.3 + 1), h = Math.max(5, 0.075 * pu) * fl, w = h * 0.45, sw = this.rm ? 0 : Math.sin(t * 9) * w * 0.2, by = y + h * 0.45;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createRadialGradient(x, y, 0, x, y, Math.max(26, 0.42 * pu) * (0.94 + 0.06 * fl)); g.addColorStop(0, 'rgba(255,196,100,0.55)'); g.addColorStop(0.35, 'rgba(255,150,60,0.2)'); g.addColorStop(1, 'rgba(255,120,40,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, Math.max(26, 0.42 * pu), 0, TAU); ctx.fill();
    const p2 = ctx.createRadialGradient(x, y, 0, x, y, Math.max(6, 0.06 * pu)); p2.addColorStop(0, 'rgba(255,226,150,' + (0.65 * fl).toFixed(3) + ')'); p2.addColorStop(1, 'rgba(255,170,70,0)'); ctx.fillStyle = p2; ctx.beginPath(); ctx.arc(x, y, Math.max(6, 0.06 * pu), 0, TAU); ctx.fill();
    ctx.globalCompositeOperation = 'source-over'; const q = ctx.createLinearGradient(x, by, x, by - h); q.addColorStop(0, '#ff8a1e'); q.addColorStop(0.5, '#ffc84c'); q.addColorStop(1, 'rgba(255,244,200,0.9)'); ctx.fillStyle = q;
    ctx.beginPath(); ctx.moveTo(x, by + w * 0.2); ctx.bezierCurveTo(x - w, by - h * 0.12, x - w * 0.4 + sw, by - h * 0.62, x + sw, by - h); ctx.bezierCurveTo(x + w * 0.4 + sw, by - h * 0.62, x + w, by - h * 0.12, x, by + w * 0.2); ctx.fill();
    ctx.fillStyle = 'rgba(255,253,240,0.95)'; ctx.beginPath(); ctx.ellipse(x + sw * 0.3, by - h * 0.28, w * 0.28, h * 0.22, 0, 0, TAU); ctx.fill(); ctx.restore(); }
  // ---------------------------------------------------------------- weather: clear, cloud, rain, storm, fog, wind and snow
  stepWeather(dt, now) { const w = this.wx || (this.wx = Object.assign({}, WX.clear)); if (!this.wxKind) { this.wxKind = 'clear'; this.wxNext = now + 45000; }
    if (this.wxAuto !== false && !this.rm && now > this.wxNext) this.setWeather(this.pickWeather(), true);
    const G = WX[this.wxKind] || WX.clear, k = dt * 0.16; for (const q of WX_PARTS) w[q] += this.rm ? G[q] - w[q] : clamp(G[q] - w[q], -k, k);
    this.rainA = w.rain; this.wetG = clamp((this.wetG || 0) + (w.rain > 0.25 ? dt * 0.08 * w.rain : -dt * 0.012), 0, 1); this.snowC = clamp((this.snowC || 0) + (w.snow > 0.3 ? dt * 0.035 : -dt * 0.01), 0, 1);
    if (w.storm > 0.6 && !this.rm && now > (this.boltNext || 0)) { this.boltNext = now + 5000 + Math.random() * 9000; this.bolt = { t: now, x: 0.12 + Math.random() * 0.76, seed: Math.random() * 1000 }; const far = Math.random(); clearTimeout(this.thT); this.thT = setTimeout(() => { if (!this.dead) this.thunder(far); }, 400 + far * 2600); }
    const bt = this.bolt ? now - this.bolt.t : 9e9; this.flash = bt > 900 ? 0 : bt < 80 ? 1 : bt < 150 ? 0.2 : bt < 240 ? 0.8 : Math.max(0, 0.55 * (1 - (bt - 240) / 660));
    if (w.cloud + w.rain + w.fog + w.snow > 0.08 || w.wind > 0.4 || this.flash > 0) this.dirty = true; }
  northern() { return IS3D && this.av && this.av.z - META.island[1] < -14; }
  pickWeather() { const h = this.hour(performance.now()), cur = this.wxKind, wt = { clear: 5, cloudy: 3, rain: 2, storm: h > 12 && h < 20 ? 1.2 : 0.4, fog: h < 9 || h > 21 ? 3 : 0.5, wind: 1.3, snow: this.northern() ? 2.5 : 0.2 };
    if (cur !== 'clear') wt.clear += 4; if (cur === 'storm') { wt.rain += 3; wt.cloudy += 2; } if (cur === 'rain') wt.storm += 0.8; delete wt[cur];
    let t = 0; for (const q in wt) t += wt[q]; let r = Math.random() * t; for (const q in wt) { r -= wt[q]; if (r <= 0) return q; } return 'clear'; }
  setWeather(k, auto) { this.wxKind = k; this.wxNext = performance.now() + (k === 'clear' ? 60000 + Math.random() * 60000 : 30000 + Math.random() * 35000); if (k === 'storm') this.boltNext = performance.now() + 2500; if (!auto) this.setState({ wxPick: k }); }
  pickWx = k => { if (k === 'auto') { this.wxAuto = true; this.wxNext = performance.now() + 30000; this.setState({ wxPick: 'auto' }); this.toast('The sky follows its own course now.'); return; } this.wxAuto = false; this.setWeather(k, false); this.toast(WX[k].la + ': ' + WX[k].en.toLowerCase() + '.'); this.setState({ sheet: null }); };
  openWx = () => this.setState({ sheet: 'wx' });
  sndRow(k, arr) { const P = this.sndPrefs(); return arr.map(([t, v]) => ({ t: t, w: '', cls: Math.abs(P[k] - v) < 0.01 ? 'ro-meet__b is-here' : 'ro-meet__b', go: () => this.setSnd(k, v) })); }
  wxSky() { const w = this.wx || WX.clear, mix = (a, b, t) => a.map((v, i) => [v[0] + (b[i][0] - v[0]) * t, v[1] + (b[i][1] - v[1]) * t, v[2] + (b[i][2] - v[2]) * t]);
    let s = [[0.34, 0.56, 0.86], [0.7, 0.81, 0.9]]; s = mix(s, [[0.64, 0.68, 0.72], [0.7, 0.73, 0.75]], w.cloud * (1 - w.storm)); s = mix(s, [[0.36, 0.39, 0.45], [0.46, 0.49, 0.53]], w.storm);
    s = mix(s, [[0.86, 0.87, 0.86], [0.86, 0.87, 0.86]], w.fog * 0.85); s = mix(s, [[0.83, 0.86, 0.9], [0.86, 0.88, 0.91]], w.snow * 0.7); return s; }
  thunder(far) { const a = this.au; if (!a || !this.state.sound) return; try { const ctx = a.ctx, T = ctx.currentTime, src = ctx.createBufferSource(); src.buffer = a.nb; src.loop = true; const f = ctx.createBiquadFilter(); f.type = 'lowpass';
    f.frequency.setValueAtTime(far > 0.6 ? 260 : 900, T); f.frequency.exponentialRampToValueAtTime(70, T + 2.6); const g = ctx.createGain(), pk = far > 0.6 ? 0.35 : 0.8; g.gain.setValueAtTime(0.0001, T); g.gain.exponentialRampToValueAtTime(pk, T + 0.06 + far * 0.3);
    g.gain.exponentialRampToValueAtTime(pk * 0.4, T + 0.8); g.gain.exponentialRampToValueAtTime(pk * 0.55, T + 1.2); g.gain.exponentialRampToValueAtTime(0.0001, T + 3.4); src.connect(f); f.connect(g); g.connect(a.fx); src.start(T); src.stop(T + 3.5); } catch (e) {} }
  wxTex(kind) { const key = 'wxt_' + kind; if (this[key]) return this[key]; const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), r = this.rnd(kind === 'fog' ? 5 : 9), col = kind === 'fog' ? '255,255,255' : '28,38,58', n = kind === 'fog' ? 28 : 16;
    for (let i = 0; i < n; i++) { const x = r() * 256, y = r() * 256, rad = (kind === 'fog' ? 38 : 26) + r() * 62, a = kind === 'fog' ? 0.5 : 0.75; for (const ox of [-256, 0, 256]) for (const oy of [-256, 0, 256]) { const q = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, rad); q.addColorStop(0, 'rgba(' + col + ',' + a + ')'); q.addColorStop(1, 'rgba(' + col + ',0)'); g.fillStyle = q; g.fillRect(x + ox - rad, y + oy - rad, rad * 2, rad * 2); } }
    return (this[key] = c); }
  tile(ctx, img, W, H, sc, ox, oy, alpha) { const s = 256 * sc; ox = ((ox % s) + s) % s - s; oy = ((oy % s) + s) % s - s; ctx.globalAlpha = alpha; for (let x = ox; x < W; x += s) for (let y = oy; y < H; y += s) ctx.drawImage(img, x, y, s, s); ctx.globalAlpha = 1; }
  drawBolt(ctx, W, H, now, d) { const b = this.bolt; if (!b || now - b.t > 220) return; const r = this.rnd(b.seed | 0); ctx.save(); ctx.strokeStyle = 'rgba(245,247,255,0.95)'; ctx.lineWidth = 2.2 * d; ctx.shadowColor = 'rgba(190,200,255,0.9)'; ctx.shadowBlur = 14 * d; ctx.lineJoin = 'round';
    const go = (x, y, len, w, depth) => { ctx.lineWidth = w * d; ctx.beginPath(); ctx.moveTo(x, y); for (let i = 0; i < len; i++) { x += (r() - 0.5) * 34 * d; y += (12 + r() * 22) * d; ctx.lineTo(x, y); if (depth < 2 && r() < 0.16) { const sx = x, sy = y; ctx.stroke(); go(sx, sy, 4 + (r() * 5 | 0), w * 0.55, depth + 1); ctx.lineWidth = w * d; ctx.beginPath(); ctx.moveTo(sx, sy); } } ctx.stroke(); };
    go(b.x * W, -10, 14 + (r() * 8 | 0), 2.4, 0); ctx.restore(); }
  // weather drawn over the flat diorama (2D)
  drawWx2d(now) { const w = this.wx; if (!w) return; const ctx = this.cx, d = this.dpr, W = this.cv.width, H = this.cv.height, Z = this.Z * d, t = now / 1000; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (w.cloud > 0.02) { ctx.globalCompositeOperation = 'saturation'; ctx.fillStyle = 'rgba(128,128,128,' + (w.cloud * 0.42).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = 'rgba(' + (196 - 60 * w.storm | 0) + ',' + (202 - 56 * w.storm | 0) + ',' + (212 - 44 * w.storm | 0) + ',' + (w.cloud * 0.5).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H);
      const pc = 4 * w.cloud * (1 - w.cloud); if (pc > 0.03) { ctx.globalCompositeOperation = 'multiply'; this.tile(ctx, this.wxTex('cloud'), W, H, W / 256 * 0.9, t * (14 + 40 * w.wind) * d, t * 5 * d, pc * 0.55); } }
    if (this.wetG > 0.02) { ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = 'rgba(70,90,120,' + (this.wetG * 0.35).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); }
    if (this.snowC > 0.02) { ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = 'rgba(214,222,236,' + (this.snowC * 0.42).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); }
    if (w.fog > 0.02) { ctx.globalCompositeOperation = 'source-over'; const g = ctx.createLinearGradient(0, 0, 0, H); const fn_ = 1 - 0.6 * (this.night || 0); g.addColorStop(0, 'rgba(232,234,232,' + (w.fog * 0.62 * fn_).toFixed(3) + ')'); g.addColorStop(0.55, 'rgba(232,234,232,' + (w.fog * 0.3 * fn_).toFixed(3) + ')'); g.addColorStop(1, 'rgba(232,234,232,' + (w.fog * 0.16 * fn_).toFixed(3) + ')'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'screen'; this.tile(ctx, this.wxTex('fog'), W, H, W / 256 * 1.3, t * (6 + 30 * w.wind) * d, 0, w.fog * 0.55); this.tile(ctx, this.wxTex('fog'), W, H, W / 256 * 0.8, -t * 9 * d, t * 2 * d, w.fog * 0.35); }
    ctx.globalCompositeOperation = 'source-over';
    // rain: three depths, slanted by the wind, with splashes on the ground
    if (w.rain > 0.02) { const sl = 0.1 + w.wind * 0.42; ctx.lineCap = 'round';
      for (const [cf, len, spd, al, lw] of [[0.5, 8, 0.55, 0.2, 0.8], [0.8, 14, 0.85, 0.3, 1], [1, 23, 1.3, 0.42, 1.5]]) { const n = (170 * w.rain * cf) | 0, L = len * d; ctx.strokeStyle = 'rgba(208,222,240,' + (al * Math.min(1, w.rain * 1.4)).toFixed(3) + ')'; ctx.lineWidth = lw * d; ctx.beginPath();
        for (let i = 0; i < n; i++) { const sp = spd * d * (0.92 + (i % 5) * 0.05), y = ((i * 89.3 + cf * 311 + now * sp) % (H + L * 2)) - L, x = ((i * 137.5 + cf * 53 + y * sl) % (W + 60 * d)) - 30 * d, l = L * (0.8 + (i % 7) * 0.06); ctx.moveTo(x, y); ctx.lineTo(x + l * sl, y + l); } ctx.stroke(); }
      const sp = this.spl || (this.spl = []), av = this.av; while (sp.length < 60 * w.rain) sp.push({ x: av.x + (Math.random() - 0.5) * 16, z: av.z + (Math.random() - 0.5) * 12, t: now - Math.random() * 400 });
      ctx.strokeStyle = 'rgba(232,240,252,0.7)'; ctx.lineWidth = 0.8 * d;
      for (let i = sp.length - 1; i >= 0; i--) { const q = sp[i], a = (now - q.t) / 420; if (a > 1) { if (sp.length > 60 * w.rain) sp.splice(i, 1); else { q.x = av.x + (Math.random() - 0.5) * 16; q.z = av.z + (Math.random() - 0.5) * 12; q.t = now; } continue; }
        const s = this.toWarp(...this.pt(q.x, this.hAt(q.x, q.z), q.z)); if (!s) continue; const rx = (0.03 + a * 0.12) * Z; ctx.globalAlpha = (1 - a) * 0.8; ctx.beginPath(); ctx.ellipse(s[0] * d, s[1] * d, rx, rx * 0.42, 0, 0, TAU); ctx.stroke(); } ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = 'source-over'; const g = ctx.createLinearGradient(0, 0, 0, H * 0.6); g.addColorStop(0, 'rgba(200,210,222,' + (w.rain * 0.28 * (1 - 0.8 * (this.night || 0))).toFixed(3) + ')'); g.addColorStop(1, 'rgba(200,210,222,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H * 0.6); }
    // snow: soft flakes that sway
    if (w.snow > 0.02) { ctx.fillStyle = 'rgba(255,255,255,0.92)';
      for (const [cf, sz, spd] of [[0.5, 1.3, 0.03], [0.8, 2.1, 0.05], [1, 3.2, 0.075]]) { const n = (120 * w.snow * cf) | 0; ctx.beginPath(); for (let i = 0; i < n; i++) { const y = ((i * 71.7 + cf * 97 + now * spd * d) % (H + 20)) - 10, x = ((i * 151.3 + cf * 33 + now * 0.012 * w.wind * 40 * d) % (W + 20)) - 10 + Math.sin(now * 0.0011 + i * 1.7) * 14 * d; ctx.moveTo(x + sz * d, y); ctx.arc(x, y, sz * d, 0, TAU); } ctx.fill(); } }
    // wind: leaves and dust blowing across
    if (w.wind > 0.45) { const a = (w.wind - 0.45) / 0.55, n = (26 * a) | 0; for (let i = 0; i < n; i++) { const x = ((i * 173.3 + now * (0.35 + (i % 3) * 0.12) * d) % (W + 40 * d)) - 20 * d, y = ((i * 97.1) % H) + Math.sin(now * 0.003 + i) * 20 * d;
        ctx.fillStyle = ['rgba(120,140,60,', 'rgba(160,120,60,', 'rgba(190,160,90,'][i % 3] + (0.75 * a).toFixed(3) + ')'; ctx.beginPath(); ctx.ellipse(x, y, 3.2 * d, 1.4 * d, now * 0.006 + i, 0, TAU); ctx.fill(); } }
    if (this.flash > 0) { ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(190,200,255,' + (this.flash * 0.3).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; this.drawBolt(ctx, W, H, now, d); }
    ctx.restore(); }
  // weather in the 3D world: drops and flakes live in the world around Lucius, so they have depth
  drawWx3d(now) { const w = this.wx; if (!w) return; const ctx = this.cx, d = this.dpr, W = this.W, H = this.H, R3 = this.r3d, av = this.av; ctx.save(); ctx.setTransform(d, 0, 0, d, 0, 0);
    const P = this.wxP || (this.wxP = Array.from({ length: 520 }, () => [Math.random(), Math.random(), Math.random(), Math.random()])), wd = [Math.cos(0.6), Math.sin(0.6)], wv = w.wind * 1.6, top = 5, rad = 7;
    if (w.rain > 0.02) { const n = (520 * w.rain) | 0; ctx.strokeStyle = 'rgba(214,226,242,' + (0.34 + 0.2 * w.rain).toFixed(3) + ')'; ctx.lineWidth = 1; ctx.lineCap = 'round'; ctx.beginPath();
      for (let i = 0; i < n; i++) { const q = P[i], fall = (now / 1000 * 9 + q[2] * top) % top, y = av.y + top - fall, x = av.x + (q[0] - 0.5) * 2 * rad + wd[0] * wv * fall * 0.3, z = av.z + (q[1] - 0.5) * 2 * rad + wd[1] * wv * fall * 0.3;
        const a = R3.project(x, y, z), b = R3.project(x - wd[0] * wv * 0.06, y - 0.42, z - wd[1] * wv * 0.06); if (!a[3] || !b[3]) continue; ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); } ctx.stroke();
      const sp = this.spl3 || (this.spl3 = []); while (sp.length < 50 * w.rain) sp.push({ x: av.x + (Math.random() - 0.5) * 12, z: av.z + (Math.random() - 0.5) * 12, t: now - Math.random() * 400 }); ctx.strokeStyle = 'rgba(232,240,252,0.75)';
      for (const q of sp) { const a = (now - q.t) / 420; if (a > 1) { q.x = av.x + (Math.random() - 0.5) * 12; q.z = av.z + (Math.random() - 0.5) * 12; q.t = now; continue; } const y = this.hAt(q.x, q.z), c = R3.project(q.x, y + 0.02, q.z), e = R3.project(q.x + 0.05 + a * 0.12, y + 0.02, q.z); if (!c[3]) continue; const rx = Math.max(1, Math.hypot(e[0] - c[0], e[1] - c[1])); ctx.globalAlpha = (1 - a) * 0.85; ctx.beginPath(); ctx.ellipse(c[0], c[1], rx, rx * 0.4, 0, 0, TAU); ctx.stroke(); } ctx.globalAlpha = 1;
      ctx.strokeStyle = 'rgba(220,230,244,' + (0.16 * w.rain).toFixed(3) + ')'; ctx.beginPath(); const n2 = (90 * w.rain) | 0, sl = 0.08 + w.wind * 0.3; for (let i = 0; i < n2; i++) { const yy = ((i * 57.1 + now * 0.7) % (H + 40)) - 20, xx = ((i * 97.3 + yy * sl) % (W + 40)) - 20; ctx.moveTo(xx, yy); ctx.lineTo(xx + 7 * sl, yy + 7); } ctx.stroke(); }
    if (w.snow > 0.02) { const n = (420 * w.snow) | 0; ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.beginPath();
      for (let i = 0; i < n; i++) { const q = P[i], fall = (now / 1000 * 0.9 + q[2] * top) % top, y = av.y + top - fall, x = av.x + (q[0] - 0.5) * 2 * rad + Math.sin(now * 0.0012 + q[3] * 20) * 0.25 + wd[0] * wv * fall * 0.4, z = av.z + (q[1] - 0.5) * 2 * rad + wd[1] * wv * fall * 0.4;
        const a = R3.project(x, y, z), b = R3.project(x, y + 0.045, z); if (!a[3]) continue; const r = clamp(Math.hypot(a[0] - b[0], a[1] - b[1]), 0.6, 4); ctx.moveTo(a[0] + r, a[1]); ctx.arc(a[0], a[1], r, 0, TAU); } ctx.fill(); }
    if (w.wind > 0.45) { const k = (w.wind - 0.45) / 0.55, n = (40 * k) | 0; for (let i = 0; i < n; i++) { const q = P[i], s = (now / 1000 * (2.5 + q[3] * 1.5) + q[0] * 14) % 14, x = av.x - 7 * wd[0] + wd[0] * s + (q[1] - 0.5) * 8 * wd[1], z = av.z - 7 * wd[1] + wd[1] * s - (q[1] - 0.5) * 8 * wd[0], y = this.hAt(x, z) + 0.15 + Math.abs(Math.sin(now * 0.004 + i)) * 0.6 * q[2];
        const a = R3.project(x, y, z); if (!a[3]) continue; ctx.fillStyle = ['rgba(120,140,60,', 'rgba(160,120,60,', 'rgba(190,160,90,'][i % 3] + (0.85 * k).toFixed(3) + ')'; ctx.beginPath(); ctx.ellipse(a[0], a[1], 3, 1.3, now * 0.006 + i, 0, TAU); ctx.fill(); } }
    if (this.flash > 0) { ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(190,200,255,' + (this.flash * 0.22).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; this.drawBolt(ctx, W, H, now, 1); }
    ctx.restore(); }

  // ---------------------------------------------------------------- townsfolk who stop to talk, and who follow you
  stepGossip(now) { if (this.state.title) { this.gossipT = now + 5000; return; }
    if (now < this.gossipT || this.state.dlg) return; this.gossipT = now + 5500; const y = this.state.year, pool = TALK.filter(t => y >= t[0] && y <= t[1]); if (!pool.length) return; const av = this.av;
    for (let i = 0; i < this.folk.length; i++) { const a = this.folk[i]; if (a.follow > now || Math.hypot(a.x - av.x, a.z - av.z) > 9 || (a.saidT && now - a.saidT < 7000)) continue;
      for (let j = i + 1; j < this.folk.length; j++) { const b = this.folk[j]; if (b.follow > now || Math.hypot(a.x - b.x, a.z - b.z) > 2.2) continue;
        const T = pool[(this.gIdx = ((this.gIdx || 0) + 1)) % pool.length]; a.wait = b.wait = 7.5; a.path = b.path = null; a.flip = ((b.x - a.x) * RH[0] + (b.z - a.z) * RH[1]) < 0; b.flip = !a.flip;
        a.said = T[2]; a.saidT = now; b.said = T[3]; b.saidT = now + 3100; return; } }
  }
  // a companion walks the path Lucius actually walked, so walls and corners never trap them
  follow(f, dt, now) { const av = this.av, T = this.trail || [], N = this.trailN || 0, n0 = N - T.length, gap = 4 + (this.folk.indexOf(f) % 3) * 2, end = N - 1 - gap, far = Math.hypot(av.x - f.x, av.z - f.z);
    if (f.tn == null || f.tn < n0) f.tn = Math.max(n0, end);
    if (far > 9) { const q = T[Math.max(0, T.length - 1 - gap)]; if (q) { f.x = q[0]; f.z = q[1]; f.y = this.hAt(f.x, f.z); f.tn = Math.max(n0, end); } }
    const q = T[f.tn - n0]; if (f.tn > end || far < 0.75 || !q) { f.moving = false; f.flip = ((av.x - f.x) * RH[0] + (av.z - f.z) * RH[1]) < 0; return; }
    const dx = q[0] - f.x, dz = q[1] - f.z, L = Math.hypot(dx, dz); if (L < 0.12) { f.tn++; return; }
    const st = Math.min(L, (far > 2.2 ? 3.8 : 2.6) * dt); f.x += dx / L * st; f.z += dz / L * st; f.dist += st; f.moving = true; f.flip = (dx * RH[0] + dz * RH[1]) < 0; f.y = this.hAt(f.x, f.z); }
  drawSign(ctx, o, now) {
    const Z = this.Z, b = this.pt(o.x, o.y, o.z), t = this.pt(o.x, o.y + 1.05, o.z), w = 1.25 * Z, h = 0.3 * Z, x0 = t[0] - w / 2, y0 = t[1] - h;
    ctx.fillStyle = '#8a6448'; ctx.fillRect(b[0] - 0.04 * Z, t[1], 0.08 * Z, b[1] - t[1]);
    ctx.save(); ctx.shadowColor = 'rgba(43,38,34,0.25)'; ctx.shadowBlur = 0.08 * Z; ctx.shadowOffsetY = 0.04 * Z; ctx.fillStyle = '#c99a62'; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + w - (o.dir > 0 ? 0 : h * 0.6), y0); if (o.dir > 0) ctx.lineTo(x0 + w + h * 0.5, y0 + h / 2); ctx.lineTo(x0 + w, y0 + h); ctx.lineTo(x0 + (o.dir < 0 ? 0 : h * 0.6), y0 + h); if (o.dir < 0) ctx.lineTo(x0 - h * 0.5, y0 + h / 2); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.fillStyle = '#3a2a20'; ctx.font = '800 ' + Math.max(7, 0.15 * Z).toFixed(1) + 'px "Avenir Next", Avenir, "Nunito Sans", system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(o.la, t[0], y0 + h / 2 + 0.5);
    return [x0 - h * 0.5, y0, x0 + w + h * 0.5, b[1]];
  }
  // ---------------------------------------------------------------- drawing
  sprite(ctx, name, x, y, s, flip, alpha, tint) {
    const m = SPR[name]; if (!m || !this.spr) return null; const k = s / m[6], lv = k < 0.26 ? 2 : k < 0.52 ? 1 : 0, f = 1 << lv; let src = this.sprLv[lv] || this.spr, sx = m[0] / f, sy = m[1] / f;
    if (tint > 0.03) { const c = this.tc || (this.tc = document.createElement('canvas')), g = c.getContext('2d'), w = Math.ceil(m[2] / f), h = Math.ceil(m[3] / f); if (c.width < w || c.height < h) { c.width = Math.max(c.width, w); c.height = Math.max(c.height, h); } g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, c.width, c.height); g.drawImage(src, sx, sy, w, h, 0, 0, w, h); g.globalCompositeOperation = 'source-atop'; g.fillStyle = 'rgba(28,38,72,' + (0.34 * tint).toFixed(3) + ')'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over'; src = c; sx = 0; sy = 0; }
    const bx = x - (flip ? m[2] - m[4] : m[4]) * k, by = y - m[5] * k, bw = m[2] * k, bh = m[3] * k;
    ctx.save(); if (alpha != null) ctx.globalAlpha = alpha; ctx.translate(x, y); if (flip) ctx.scale(-1, 1); ctx.drawImage(src, sx, sy, m[2] / f, m[3] / f, -m[4] * k, -m[5] * k, bw, bh); ctx.restore();
    return [bx, by, bx + bw, by + bh];
  }
  occlude(ctx, bb, fd, s) { // redraw scene pixels that stand in front of a figure (bb in flat css px)
    if (!this.occ || !this.dep) return; const ps = PXU / this.Z, a = this.flatToPlate(bb[0], bb[1]), b = this.flatToPlate(bb[2], bb[3]);
    const x0 = Math.max(0, Math.floor(a[0])), y0 = Math.max(0, Math.floor(a[1])), x1 = Math.min(CROP[2], Math.ceil(b[0])), y1 = Math.min(CROP[3], Math.ceil(b[1])), w = x1 - x0, h = y1 - y0; if (w <= 0 || h <= 0 || w * h > 90000) return;
    const q = clamp(Math.floor((fd - 0.24 - META.f0) / (META.f1 - META.f0) * 254) + 1, 1, 255), D = this.dep, W = this.depW; let any = false;
    if (!this.mkD || this.mkD.width < w || this.mkD.height < h) { this.mk.width = Math.max(w, 64); this.mk.height = Math.max(h, 64); this.mkD = this.mkx.createImageData(this.mk.width, this.mk.height); }
    const md = this.mkD.data; md.fill(0);
    // only clear occluders count: a thin sliver at the edge of a wall or pillar would slice the figure into strips
    const minRun = Math.max(3, Math.round(0.11 * PXU));
    for (let j = 0; j < h; j++) { const r = (y0 + j) * W + x0, o = j * this.mk.width * 4; let run = 0;
      for (let i = 0; i <= w; i++) { const v = i < w ? D[r + i] : 0, inF = v && v < q; if (inF) { run++; continue; } if (run >= minRun) { for (let k = i - run; k < i; k++) md[o + k * 4 + 3] = 255; any = true; } run = 0; } }
    if (!any) return; this.mkx.putImageData(this.mkD, 0, 0);
    const c2 = this.sc2, g = this.sc2x; if (c2.width < w || c2.height < h) { c2.width = Math.max(w, 64); c2.height = Math.max(h, 64); }
    g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, w, h); g.drawImage(this.plate, x0, y0, w, h, 0, 0, w, h);
    for (const L of this.act) { if (L.x > x1 || L.x + L.w < x0 || L.y > y1 || L.y + L.h < y0) continue; g.drawImage(this.later, L.ax, L.ay, L.w, L.h, L.x - x0, L.y - y0, L.w, L.h); }
    g.globalCompositeOperation = 'destination-in'; g.drawImage(this.mk, 0, 0); g.globalCompositeOperation = 'source-over';
    const f0 = this.plateToFlat(x0, y0), sc = this.Z / PXU; ctx.drawImage(c2, 0, 0, w, h, f0[0], f0[1], w * sc, h * sc);
  }
  shadow(ctx, x, y, r, a) { ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.42); const g = ctx.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, 'rgba(40,52,40,' + a + ')'); g.addColorStop(1, 'rgba(40,52,40,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.fill(); ctx.restore(); }
  pt(x, y, z) { if (this.r3d) { const q = this.r3d.project(x, y, z); return [q[0], q[1]]; } const p = this.platePt(x, y, z); return this.plateToFlat(p[0], p[1]); }
  drawWorld(now) {
    const ctx = this.flx, d = this.dpr, W = this.W, H = this.H, s = this.Z / PXU, y = this.state.year, calm = this.rm;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, this.fl.width, this.fl.height);
    ctx.setTransform(d * s, 0, 0, d * s, d * (this.C[0] - this.focus[0] * s), d * (this.C[1] - this.focus[1] * s)); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    const v0 = this.flatToPlate(-40, -60), v1 = this.flatToPlate(W + 40, H + 60), sx0 = clamp(Math.floor(v0[0]), 0, CROP[2]), sy0 = clamp(Math.floor(v0[1]), 0, CROP[3]), sx1 = clamp(Math.ceil(v1[0]), 0, CROP[2]), sy1 = clamp(Math.ceil(v1[1]), 0, CROP[3]);
    if (!this.r3d && sx1 > sx0 && sy1 > sy0) ctx.drawImage(this.plate, sx0, sy0, sx1 - sx0, sy1 - sy0, sx0, sy0, sx1 - sx0, sy1 - sy0);
    if (!this.r3d) for (const L of this.act) { if (L.x > sx1 || L.x + L.w < sx0 || L.y > sy1 || L.y + L.h < sy0) continue; const t0 = this.reveal[L.id] || 0, f = t0 ? clamp((now - t0) / 1400, 0, 1) : 1, e = 1 - Math.pow(1 - f, 3), hh = Math.max(1, Math.round(L.h * e));
      ctx.drawImage(this.later, L.ax, L.ay + L.h - hh, L.w, hh, L.x, L.y + L.h - hh, L.w, hh); if (f < 1) this.dirty = true; }
    ctx.setTransform(d, 0, 0, d, 0, 0);
    // everything that moves, far to near
    const Z = this.Z, D = [], hits = [], hu = Z; this.hits = hits;
    const add = (o) => { o.fd = this.fdepth(o.x, o.z); D.push(o); };
    const L = this.letterFor(y), carrying = this.state.letter, target = carrying && LETTERS.find(l => l.id === carrying);
    for (const p of this.people(y)) { const tk = this.state.sheet === 'talk' && this.state.talk === p.id ? ((now / 380) | 0) % 2 === 0 : !calm && ((now / 1700 + p.id.length * 0.31) | 0) % 4 === 0, fl = (this.av.x - p.spot[0]) * RH[0] + (this.av.z - p.spot[2]) * RH[1] < 0; const q3 = this.standP(p); add({ x: q3[0], y: q3[1], z: q3[2], spr: this.sprId(p.id) + (tk ? '.talk' : '.stand'), flip: fl, k: 1, wet: this.folkWet, hit: { kind: 'person', id: p.id }, label: p.short, deb: typeof DEBATES !== 'undefined' && !!DEBATES[p.id], won: ((this.state.debs || {})[p.id] || 0) >= 45, star: target && target.to === p.id, bubble: this.pSaid && this.pSaid.id === p.id && now >= this.pSaid.at && now - this.pSaid.at < 3600 ? this.pSaid.t : null }); }
    if (L && this.step(L) < 2 && !carrying) { const c = this.standC0(); add({ x: c[0], y: c[1], z: c[2], spr: 'tunA.w0', flip: true, k: 1, hit: { kind: 'courier' }, label: 'Courier', mail: true }); }
    this.legions(add, now, calm);
    for (const f of this.folk) if (!f.hidden) add({ x: f.x, y: f.y, z: f.z, spr: f.v + '.w' + (f.moving && !calm ? Math.floor(f.dist / 0.12) % 6 : 0), flip: f.flip, k: 1, wet: this.folkWet, hit: { kind: 'folk', f: f }, bubble: f.said && now >= f.saidT && now - f.saidT < 3000 ? f.said : null });
    { const L2 = SPOT.lyre; add({ x: L2[0], y: L2[1], z: L2[2], spr: 'himB.w0', flip: (this.av.x - L2[0]) * RH[0] + (this.av.z - L2[2]) * RH[1] < 0, k: 1, wet: this.folkWet, hit: { kind: 'lyre' }, lyre: true }); }
    for (const G of (IS3D && typeof STREET_SIGNS !== 'undefined' ? SIGNS.concat(STREET_SIGNS) : SIGNS)) { if ((G.y0 != null && y < G.y0) || (G.y1 != null && y > G.y1)) continue; const a = this.pt(G.p[0], 0, G.p[1]), b = this.pt(G.to[0], 0, G.to[1]); D.push({ sign: true, x: G.p[0], y: this.hAt(G.p[0], G.p[1]), z: G.p[1], fd: this.fdepth(G.p[0], G.p[1]), la: G.la, en: G.en, dir: b[0] >= a[0] ? 1 : -1 }); }
    if (y >= -390) SPOT.geese.forEach((g, i) => add({ x: g[0], y: g[1], z: g[2], spr: 'goose', flip: i % 2 === 1, k: 1, hit: { kind: 'goose' }, bob: !calm ? Math.sin(now * 0.004 + i) * 0.015 : 0 }));
    SPOT.horse && add({ x: SPOT.horse[0], y: SPOT.horse[1], z: SPOT.horse[2], spr: 'horse', flip: false, k: 1 });
    for (const p of this.pigeons) { if (p.fly > 0) { D.push({ fly: true, x: p.x, y: p.y, z: p.z, fd: this.fdepth(p.x, p.z), spr: 'bird.f' + (((now / 70) | 0) % 4), flip: p.flip, k: 0.55 }); } else add({ x: p.x, y: p.y, z: p.z, spr: 'pigeon.' + (!calm && Math.sin(now * 0.006 + p.ph * 3) > 0.4 ? 1 : 0), flip: p.flip, k: 1 }); }
    const av = this.av, ja = this.hop(av, now); add({ x: av.x, y: av.y, z: av.z, up: ja, wet: av.wet, bubble: av.said && now - av.saidT < 2800 ? av.said : null, spr: this.lucSpr(av, ja, calm), flip: av.dk === 0 || av.dk === 4 ? false : av.flip, k: 0.84, me: true });
    const dg = this.dog; add({ x: dg.x, y: dg.y, z: dg.z, up: this.hop(dg, now) * 0.6, spr: dg.moving ? 'dog.d' + (dg.dk || 1) + '.w' + (Math.floor(dg.dist / 0.1) % 4) : dg.idle > 9 && !(this.petT && performance.now() - this.petT < 4000) ? 'dog.sleep' : this.dogStand(dg, now), flip: dg.dk === 0 || dg.dk === 4 ? false : dg.flip, k: 0.78, hit: { kind: 'dog' } });
    if (this.r3d) { this.draw3d(D, hits, now); return; }
    D.sort((a, b) => b.fd - a.fd);
    // shadows first, then figures with the scene laid back over anything in front of them
    for (const o of D) { if (o.sign) continue; const g = this.pt(o.x, o.fly ? this.hAt(o.x, o.z) : o.y, o.z), sh = 1 - Math.min(0.5, (o.up || 0) * 0.7), r = (o.fly ? 0.12 : o.spr === 'horse' ? 0.5 : o.spr.startsWith('pigeon') || o.spr === 'goose' ? 0.12 : 0.26) * Z * sh; this.shadow(ctx, g[0] + 0.05 * Z, g[1] + 0.02 * Z, r, (o.fly ? 0.12 : 0.32) * sh);
      if (o.me) { ctx.save(); ctx.strokeStyle = 'rgba(217,74,55,0.85)'; ctx.lineWidth = Math.max(1.5, Z * 0.035); ctx.beginPath(); ctx.ellipse(g[0], g[1], 0.36 * Z, 0.36 * Z * 0.42, 0, 0, TAU); ctx.stroke(); ctx.restore(); } }
    for (const o of D) { const p = this.pt(o.x, o.y + (o.bob || 0) + (o.up || 0), o.z), bb = o.sign ? this.drawSign(ctx, o, now) : this.sprite(ctx, o.spr, p[0], p[1], hu * o.k, o.flip, null, o.wet); if (!bb) continue; o.bb = bb; if (!o.fly) this.occlude(ctx, bb, o.fd); if (o.hit) hits.push({ bb: bb, kind: o.hit.kind, id: o.hit.id, f: o.hit.f }); if (o.sign) hits.push({ bb: bb, kind: 'sign', la: o.la, en: o.en }); if (o.lyre) this.lyreBB = bb; }
    hits.reverse();
    this.labels = D.filter(o => o.bb && (o.label || o.bubble || o.mail)); { const me = D.find(o => o.me), F = this.lampOn() && this.flameAt(me); this.flameXY = F || null; }
    // birds wheeling over the city
    for (const b of this.birds) { const x = b.c[0] + Math.cos(b.a) * b.rad + b.off[0] * 2, z = b.c[1] + Math.sin(b.a) * b.rad * 0.8 + b.off[1] * 2, g = this.pt(x + 0.6 * b.h * 0.55, this.hAt(x, z), z - 0.5 * b.h * 0.5); this.shadow(ctx, g[0], g[1], 0.14 * Z, 0.1); const p = this.pt(x, b.h + Math.sin(now * 0.002 + b.ph) * 0.2, z), dir = -Math.sin(b.a) * b.w * RH[0] + Math.cos(b.a) * b.w * RH[1]; this.sprite(ctx, (b.gull ? 'gull.f' : 'bird.f') + (calm ? 1 : ((now / 90 + b.ph * 7) | 0) % 4), p[0], p[1], Z * 0.7, dir < 0); }
  }
  draw3d(D, hits, now) {
    const calm = this.rm, av = this.av, sp = [];
    for (const o of D) { if (o.sign) continue; const isP = !o.fly && o.spr && !/^(bird|gull|pigeon|goose|horse|dog)/.test(o.spr); if (isP) { o.br = (o.x * 7.3 + o.z * 3.1) % 6.28; o.breath = !calm; } if (o.me) { o.lean = av.moving && !calm ? 0.05 : 0; o.walkBob = av.moving && !calm ? Math.abs(Math.sin(av.dist / 0.11 * Math.PI / 3)) * 0.035 : 0; o.shadowR = 0.28; }
      o.shadowR = o.shadowR || (o.spr === 'horse' ? 0.5 : /^(pigeon|goose)/.test(o.spr) ? 0.12 : o.fly ? 0 : 0.26); sp.push(o); }
    for (const b of this.birds) { const x = b.c[0] + Math.cos(b.a) * b.rad + b.off[0] * 2, z = b.c[1] + Math.sin(b.a) * b.rad * 0.8 + b.off[1] * 2, dir = -Math.sin(b.a) * b.w * RH[0] + Math.cos(b.a) * b.w * RH[1]; sp.push({ fly: true, x: x, y: b.h + Math.sin(now * 0.002 + b.ph) * 0.2, z: z, spr: (b.gull ? 'gull.f' : 'bird.f') + (calm ? 1 : ((now / 90 + b.ph * 7) | 0) % 4), flip: dir < 0, k: 0.7 }); }
    const night = this.night || 0, lampOn = this.lampOn(), F = this.face3 || [0, 0];
    const wx = this.wx || WX.clear, far = this.state.over || this.state.title; this.r3d.render(sp, { time: now, night: night, sky: this.wxSky(), over: wx.cloud, wet: this.wetG || 0, snow: this.snowC || 0, flash: this.flash || 0, wind: wx.wind, fog: far ? 0.002 + wx.fog * 0.004 : 0.014 + wx.fog * 0.07 + wx.rain * 0.02 + wx.snow * 0.025, lamp: lampOn ? [av.x + RH[0] * 0.22, av.y + 0.55 + this.hop(av, now), av.z + RH[1] * 0.22] : null, ring: [av.x, av.y, av.z], goal: this.path && this.goal ? [this.goal[0], this.hAt(this.goal[0], this.goal[1]), this.goal[1]] : null }); this.check3d(now); if (!this.r3d) return;
    for (const o of sp) { if (!o.bb) continue; if (o.hit) hits.push({ bb: o.bb, kind: o.hit.kind, id: o.hit.id, f: o.hit.f }); if (o.lyre) this.lyreBB = o.bb; }
    hits.reverse(); this.labels = sp.filter(o => o.bb && (o.label || o.bubble || o.mail)); { const me = sp.find(o => o.me), F = lampOn && this.flameAt(me); this.flameXY = F || null; if (F) { const c2 = this.cx, d2 = this.dpr; c2.setTransform(d2, 0, 0, d2, 0, 0); this.drawFlame(c2, F, now); } }
    // signs: wooden planks drawn over the scene at their place
    const ctx = this.cx, d = this.dpr; ctx.setTransform(d, 0, 0, d, 0, 0);
    for (const o of D) { if (!o.sign) continue; const a = this.r3d.project(o.x, o.y, o.z), b = this.r3d.project(o.x, o.y + 1, o.z); if (!a[3] || a[2] > 0.995) continue; const Zs = this.Z; this.Z = Math.hypot(a[0] - b[0], a[1] - b[1]); if (this.Z > 8) { const bb = this.drawSign(ctx, o, now); if (bb) hits.push({ bb: bb, kind: 'sign', la: o.la, en: o.en }); } this.Z = Zs; }
  }
  cityList() { if (!this.cities3) { const W0 = ROMA3D_WORLD, info = typeof CITY3D !== 'undefined' ? CITY3D : []; this.cities3 = info.map(c => { const p = W0.cities[c.id]; return p ? Object.assign({ x: p[0] + META.island[0], z: p[1] + META.island[1] }, c) : null; }).filter(Boolean); } return this.cities3; }
  cityAt(x, y) { let best = null, bd = 34; for (const h of this.cHits || []) { const dd = Math.hypot(h.x - x, h.y - 18 - y); if (dd < bd) { bd = dd; best = h.c; } } return best; }
  openCity(c) { const y0 = this.state.year, on = c.from != null && y0 >= c.from && (c.to == null || y0 <= c.to); this.setState({ sheet: 'place', placeInfo: { name: c.la + ' \u00b7 ' + c.en, when: c.from == null ? 'Never part of the empire in this story' : (y0 >= c.from ? 'Roman since ' + YT(c.from) : 'Not Roman yet. It joins in ' + YT(c.from)) + (c.to != null && y0 > c.to ? ' \u00b7 lost to Rome by ' + YT(c.to) : ''), text: c.text, travel: c.id, meet: ROME.filter(p => (c.id === 'Athenae' && p.greek) || (c.id === 'Roma' && !p.greek)).sort((a, b) => a.go - b.go) } }); }
  travel = () => { const id = this.state.placeInfo && this.state.placeInfo.travel; if (id) this.travelTo(id); };
  drawCities3d(ctx) { this.cHits = []; if (!this.state.over && !this.state.title) return; const y = this.state.year; ctx.font = '800 11.5px "Avenir Next", Avenir, "Nunito Sans", system-ui, sans-serif'; const placed = [];
    for (const c of this.cityList()) { if (c.born != null && y < c.born) continue; const q = this.r3d.project(c.x, 0.3, c.z); if (!q[3] || !this.r3d.facing(c.x, c.z)) continue; const on = c.from != null && y >= c.from && (c.to == null || y <= c.to), w = ctx.measureText(c.la).width + 16, r0 = [q[0] - w / 2, q[1] - 30, q[0] + w / 2, q[1] - 10];
      const lab = !placed.some(p => r0[0] < p[2] + 2 && r0[2] > p[0] - 2 && r0[1] < p[3] + 2 && r0[3] > p[1] - 2); if (lab) placed.push(r0); this.cHits.push({ x: q[0], y: q[1], c: c });
      if (lab && !this.state.title) { ctx.save(); ctx.shadowColor = 'rgba(43,38,34,0.22)'; ctx.shadowBlur = 8; ctx.shadowOffsetY = 3; ctx.fillStyle = on ? '#fffaf3' : 'rgba(255,250,243,0.72)'; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(r0[0], r0[1], w, 20, 10) : ctx.rect(r0[0], r0[1], w, 20); ctx.fill(); ctx.restore(); ctx.fillStyle = on ? '#2b2622' : '#8a7f72'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(c.la, q[0], q[1] - 20); }
      ctx.fillStyle = on ? '#d94a37' : '#b5a996'; ctx.beginPath(); ctx.arc(q[0], q[1] - 4, c.id === 'Roma' ? 5 : 3.5, 0, TAU); ctx.fill(); ctx.strokeStyle = '#fffaf3'; ctx.lineWidth = 1.5; ctx.stroke(); } }
  stepCam3d(dt, now) {
    const av = this.av, c = this.r3d.cam, S = this.state, title = S.title, over = S.over;
    if (this.camX == null) { this.camX = av.x; this.camZ = av.z; this.camY = av.y; }
    if (!this.state.over) this.ovX = null; const talk = !title && !over && this.state.dlg && this.spk && Math.hypot(this.spk.x - av.x, this.spk.z - av.z) < 4 ? this.spk : null;
    const tx = this.ovX != null ? this.ovX : talk ? (av.x + talk.x) / 2 : av.x, tz = this.ovX != null ? this.ovZ : talk ? (av.z + talk.z) / 2 : av.z;
    const e = 1 - Math.exp(-dt * 6); this.camX += (tx - this.camX) * e; this.camZ += (tz - this.camZ) * e; this.camY += (av.y + this.hop(av, now) * 0.3 - this.camY) * e;
    // the camera turns to stay behind Lucius while he walks forward or sideways
    // in a conversation the camera comes down beside the two speakers
    if (talk) { const a = Math.atan2(talk.z - av.z, talk.x - av.x); let best = null; for (const sd of [1, -1]) { let dd = a + sd * 1.0 - this.yaw; while (dd > Math.PI) dd -= 2 * Math.PI; while (dd < -Math.PI) dd += 2 * Math.PI; if (best == null || Math.abs(dd) < Math.abs(best)) best = dd; } this.yaw += best * (1 - Math.exp(-dt * 2.4)); }
    if (av.moving && this.moveDir != null && !title) { let dd = this.moveDir - this.yaw; while (dd > Math.PI) dd -= 2 * Math.PI; while (dd < -Math.PI) dd += 2 * Math.PI; if (Math.abs(dd) < 2.3) this.yaw += dd * (1 - Math.exp(-dt * (this.joy && this.joy.drag ? 1.1 : 1.8))); }
    if (this.spin) { this.yaw += this.spin; this.spin *= 0.85; if (Math.abs(this.spin) < 1e-4) this.spin = 0; }
    if (title) this.yaw += dt * 0.12;
    const lowP = d => d < 8.5 ? 0.26 + clamp((d - 3) / 5.5, 0, 1) * 0.38 : 0.64 + clamp((d - 8.5) / 40, 0, 0.32);
    const tD = title ? 100 : over ? 112 : talk ? Math.min(this.cdT, 3.7) : this.cdT, tP = title ? 0.9 : over ? 1.05 : talk ? 0.22 : lowP(this.cdT);
    // keep the low camera out of buildings: when a wall stands behind Lucius it comes closer and looks from higher
    let sq = 1; if (!title && !over && SCN === 'urbs' && tD < 14 && this.nav) { const bx = -Math.cos(this.yaw), bz = -Math.sin(this.yaw), hm = tD * Math.cos(tP); let free = hm, run = 0; for (let d = 0.6; d <= hm; d += 0.2) { const c = this.cellOf(tx + bx * d, tz + bz * d); if (c >= 0 && (this.nav[c] === 255 || this.block[c])) { if (++run >= 2) { free = d - 0.4; break; } } else run = 0; } sq = clamp(free / hm, 0.6, 1); }
    if (this.sq == null) this.sq = 1; this.sq += (sq - this.sq) * (1 - Math.exp(-dt * (sq < this.sq ? 5 : 2)));
    this.cd += (tD * this.sq - this.cd) * (1 - Math.exp(-dt * (title || over ? 2.2 : 5))); this.pitch += (tP + (1 - this.sq) * 0.6 - this.pitch) * (1 - Math.exp(-dt * 3));
    if (this.camH == null) this.camH = 0.6; this.camH += ((talk ? 0.1 : 0.6 - (1 - this.sq) * 1.2) - this.camH) * (1 - Math.exp(-dt * 3));
    Object.assign(c, { x: this.camX, z: this.camZ, y: this.camY, yaw: this.yaw, dist: this.cd, pitch: this.pitch, h: (() => { const k = clamp((this.cd - 14) / 98, 0, 1), e = k * k * (3 - 2 * k); return this.camH + (-0.76 * (this.R3 && this.R3.R || 34) - this.camH) * e; })() });
    FH = [Math.cos(this.yaw), Math.sin(this.yaw)]; RH = [-Math.sin(this.yaw), Math.cos(this.yaw)];
  }
  drawSky() {
    const c = document.createElement('canvas'); c.width = this.cv.width; c.height = this.cv.height; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, c.height);
    gr.addColorStop(0, WD.sky[0]); gr.addColorStop(0.35, WD.sky[1]); gr.addColorStop(1, WD.sky[2]); g.fillStyle = gr; g.fillRect(0, 0, c.width, c.height);
    const v = g.createRadialGradient(c.width / 2, c.height * 0.5, Math.min(c.width, c.height) * 0.3, c.width / 2, c.height * 0.5, Math.hypot(c.width, c.height) * 0.62); v.addColorStop(0, 'rgba(40,60,70,0)'); v.addColorStop(1, 'rgba(40,60,70,0.22)'); g.fillStyle = v; g.fillRect(0, 0, c.width, c.height); this.sky = c;
  }
  warp() {
    const ctx = this.cx, d = this.dpr, W = this.W, H = this.H, g = this.gl; ctx.setTransform(1, 0, 0, 1, 0, 0); if (!this.sky) this.drawSky(); ctx.drawImage(this.sky, 0, 0); this.drawNightSky(ctx, performance.now());
    if (!g || g.k < 0.02) { ctx.drawImage(this.fl, 0, 0); return; }
    const wb = this.wbx, bw = this.wb.width; wb.setTransform(1, 0, 0, 1, 0, 0); wb.clearRect(0, 0, bw, this.wb.height);
    const bh = 3; for (let y = 0; y < H; y += bh) { const a = this.toWarpY(y), b = this.toWarpY(y + bh); if (!a || !b) continue; const s1 = a[1], x0 = g.cx - g.cx * s1; wb.drawImage(this.fl, 0, Math.round(y * d), this.fl.width, Math.round(bh * d), x0 * d, a[0] * d, W * s1 * d, (b[0] - a[0]) * d + 0.6); }
    const sw = 4; for (let x = 0; x < W; x += sw) { const pa = (x - g.cx) / g.rh, pb = (x + sw - g.cx) / g.rh, xa = g.cx + g.rh * Math.sin(pa), xb = g.cx + g.rh * Math.sin(pb), sag = g.rh * (1 - Math.cos((pa + pb) / 2)) * g.sag; ctx.drawImage(this.wb, Math.round(x * d), 0, Math.round(sw * d), this.wb.height, xa * d, sag * d, (xb - xa) * d + 0.6, this.wb.height); }
  }
  drawPlanet(now) { if (typeof PLANET === 'undefined') return;
    const im = this.planetImg(); if (!im || this.pa < 0.01) { this.pHits = []; return; } const ctx = this.cx, d = this.dpr, W = this.W, H = this.H, t = this.state.title, calm = this.rm;
    const D = t ? Math.min(W * 0.94, H * 0.56) : Math.min(W * 0.92, H * 0.66), cx = W / 2, cy = (t ? H * 0.45 : H * 0.5) + (calm ? 0 : Math.sin(now * 0.0011) * 4), sc = D / PLANET.size;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = this.pa; ctx.drawImage(this.sky, 0, 0);
    // a soft shadow under the little world, then the world
    const gr = ctx.createRadialGradient(cx * d, (cy + D * 0.53) * d, 0, cx * d, (cy + D * 0.53) * d, D * 0.42 * d); gr.addColorStop(0, 'rgba(40,70,70,0.28)'); gr.addColorStop(1, 'rgba(40,70,70,0)'); ctx.fillStyle = gr; ctx.fillRect(0, 0, W * d, H * d);
    const iw = im.width * D / PLANET.size, ih = im.height * D / PLANET.size; ctx.drawImage(im, (cx - D / 2 + PLANET.ox * sc) * d, (cy - D / 2 + PLANET.oy * sc) * d, iw * d, ih * d);
    // clouds drifting across the front
    if (!this.clouds) { const r = this.rnd(5); this.clouds = []; for (let i = 0; i < 6; i++) this.clouds.push({ a: r() * TAU, y: (r() - 0.5) * 0.9, s: 0.6 + r() * 0.6, v: 0.018 + r() * 0.02 }); }
    for (const c of this.clouds) { const a = c.a + now * 0.001 * c.v * (calm ? 0 : 1), x = Math.sin(a), z = Math.cos(a); if (z < 0.05) continue; const px = cx + x * D * 0.56, py = cy + c.y * D * 0.5, k = c.s * D * 0.05; ctx.globalAlpha = this.pa * Math.min(1, z * 2.5) * 0.92; ctx.fillStyle = '#fffaf3';
      for (const [ox, oy, rr] of [[0, 0, 1], [0.9, 0.2, 0.75], [-0.85, 0.25, 0.7], [0.3, -0.45, 0.7]]) { ctx.beginPath(); ctx.arc((px + ox * k) * d, (py + oy * k) * d, rr * k * d, 0, TAU); ctx.fill(); } }
    ctx.globalAlpha = 1;
    this.pHits = []; if (t || this.pa < 0.6) return; const y = this.state.year;
    for (const c of PLANET.cities) { const L = PLANET.labels[c.id]; if (!L || !L[2]) continue; const x = cx + (L[0] - PLANET.size / 2) * sc, yy = cy + (L[1] - PLANET.size / 2) * sc, on = c.from != null && y >= c.from && (c.to == null || y <= c.to), here = y >= (c.born == null ? -9999 : c.born); if (!here) continue; this.pHits.push({ x: x, y: yy, c: c, on: on }); }
  }
  toWarpY(y) { const g = this.gl, v = g.cy - y, rv = v >= 0 ? g.rg : g.rg * 1.9, th = v / rv; if (th > 1.45) return null; return [g.cy - rv * Math.sin(th), 1 - (th > 0 ? 0.24 : 0.08) * (1 - Math.cos(th))]; }
  drawHud(now) {
    const ctx = this.cx, d = this.dpr; ctx.setTransform(d, 0, 0, d, 0, 0); const calm = this.rm, target = this.state.letter && LETTERS.find(l => l.id === this.state.letter);
    if (this.r3d && (this.state.over || this.state.title)) { this.drawCities3d(ctx); return; }
    if (this.pa > 0.5) { const PRI = ['Roma', 'Athenae', 'Alexandria', 'Carthago', 'Byzantium', 'Antiochia', 'Ierusalem', 'Neapolis', 'Syracusae', 'Massilia', 'Londinium', 'Lutetia'], placed = []; ctx.font = '800 11.5px "Avenir Next", Avenir, "Nunito Sans", system-ui, sans-serif';
      const order = (this.pHits || []).slice().sort((a, b) => { const ia = PRI.indexOf(a.c.id), ib = PRI.indexOf(b.c.id); return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib); });
      for (const h of order) { const w0 = ctx.measureText(h.c.la).width + 16, r0 = [h.x - w0 / 2, h.y - 30, h.x + w0 / 2, h.y - 10]; h.lab = !placed.some(q => r0[0] < q[2] + 2 && r0[2] > q[0] - 2 && r0[1] < q[3] + 2 && r0[3] > q[1] - 2); if (h.lab) placed.push(r0); }
      if (this.pa > 0.6) for (const h of order) { if (!h.lab) { ctx.fillStyle = h.on ? '#d94a37' : '#b5a996'; ctx.beginPath(); ctx.arc(h.x, h.y - 4, 3, 0, TAU); ctx.fill(); ctx.strokeStyle = '#fffaf3'; ctx.lineWidth = 1.5; ctx.stroke(); continue; } ctx.font = '800 11.5px "Avenir Next", Avenir, "Nunito Sans", system-ui, sans-serif'; const tx = h.c.la, w = ctx.measureText(tx).width + 16; ctx.save(); ctx.shadowColor = 'rgba(43,38,34,0.22)'; ctx.shadowBlur = 8; ctx.shadowOffsetY = 3; ctx.fillStyle = h.on ? '#fffaf3' : 'rgba(255,250,243,0.7)'; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(h.x - w / 2, h.y - 30, w, 20, 10) : ctx.rect(h.x - w / 2, h.y - 30, w, 20); ctx.fill(); ctx.restore();
        ctx.fillStyle = h.on ? '#2b2622' : '#8a7f72'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(tx, h.x, h.y - 20); ctx.fillStyle = h.on ? '#d94a37' : '#b5a996'; ctx.beginPath(); ctx.arc(h.x, h.y - 4, h.c.id === 'Roma' ? 5 : 3.5, 0, TAU); ctx.fill(); ctx.strokeStyle = '#fffaf3'; ctx.lineWidth = 1.5; ctx.stroke(); }
      return; }
    const pill = (text, x, y, opt) => { ctx.font = '800 12.5px "Avenir Next", Avenir, "Nunito Sans", system-ui, sans-serif'; const w = ctx.measureText(text).width + 18, h = 24, bx = x - w / 2, by = y - h; ctx.save(); ctx.shadowColor = 'rgba(43,38,34,0.2)'; ctx.shadowBlur = 12; ctx.shadowOffsetY = 4; ctx.fillStyle = opt && opt.coral ? '#d94a37' : opt && opt.gold ? '#f4dc9a' : '#fffaf3'; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(bx, by, w, h, 12) : ctx.rect(bx, by, w, h); ctx.fill(); ctx.restore(); ctx.fillStyle = opt && opt.coral ? '#ffffff' : '#2b2622'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, x, by + h / 2 + 0.5); };
    if (this.state.title) return;
    for (const o of this.labels || []) { const top = this.toWarp((o.bb[0] + o.bb[2]) / 2, o.bb[1]); if (!top) continue; const bob = calm ? 0 : Math.sin(now * 0.004 + o.x) * 2;
      if (o.bubble && this.state.dlg && !o.label && !o.mail) continue; if (o.bubble && !this.state.dlg) { ctx.font = '700 13px "Avenir Next", Avenir, "Nunito Sans", system-ui, sans-serif'; const words = o.bubble.split(' '), lines = []; let cur = ''; for (const w of words) { const t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width > 190 && cur) { lines.push(cur); cur = w; } else cur = t; } lines.push(cur); const bw = Math.max(...lines.map(l => ctx.measureText(l).width)) + 22, bh = lines.length * 17 + 14, bx = clamp(top[0] - bw / 2, 8, this.W - bw - 8), by = top[1] - bh - 10;
        ctx.save(); ctx.shadowColor = 'rgba(43,38,34,0.18)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6; ctx.fillStyle = '#fffaf3'; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(bx, by, bw, bh, 14) : ctx.rect(bx, by, bw, bh); ctx.fill(); ctx.beginPath(); ctx.moveTo(top[0] - 7, by + bh - 1); ctx.lineTo(top[0], by + bh + 7); ctx.lineTo(top[0] + 7, by + bh - 1); ctx.fill(); ctx.restore(); ctx.fillStyle = '#2b2622'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; lines.forEach((l, i) => ctx.fillText(l, bx + bw / 2, by + 15 + i * 17)); continue; }
      if (o.mail) { pill('✉ Letters', top[0], top[1] - 6 + bob, { coral: true }); continue; }
      const near = Math.hypot(o.x - this.av.x, o.z - this.av.z) < (o.deb ? 16 : 9); if (!near && !o.star) continue; pill((o.star ? '✉ ' : o.deb ? (o.won ? '\u2713 ' : '\u2696 ') : '') + o.label.charAt(0) + o.label.slice(1).toLowerCase(), top[0], top[1] - 6 + bob, { coral: !!o.star, gold: o.deb && !o.star && !o.won }); }
    if (this.lyreBB && this.notes) { const top = this.toWarp((this.lyreBB[0] + this.lyreBB[2]) / 2, this.lyreBB[1]); if (top) for (const q of this.notes) { const t = (now - q.t) / 1600; if (t > 1) continue; const x = top[0] + q.x * this.Z + Math.sin(t * 6) * 4, y = top[1] - 6 - t * 40; ctx.globalAlpha = 1 - t; ctx.fillStyle = '#2b2622'; ctx.beginPath(); ctx.ellipse(x, y, 3.6, 2.8, -0.4, 0, TAU); ctx.fill(); ctx.fillRect(x + 2.6, y - 11, 1.4, 11); ctx.fillRect(x + 2.6, y - 11, 5, 1.6); } ctx.globalAlpha = 1; }
    // where the letter goes: only after a stranger has pointed the way
    if (target && this.pointT && now - this.pointT < 9000) { const p = ROME.find(q => q.id === target.to); if (p) { const f = this.pt(p.spot[0], p.spot[1] + 1, p.spot[2]), w = this.toWarp(f[0], f[1]); const on = w && w[0] > 20 && w[0] < this.W - 20 && w[1] > 90 && w[1] < this.H - 120;
      if (!on) { const c = [this.W / 2, this.H / 2], dx = (w ? w[0] : f[0]) - c[0], dy = (w ? w[1] : f[1]) - c[1], a = Math.atan2(dy, dx), m = 34, ex = clamp(c[0] + Math.cos(a) * 9999, m, this.W - m), ey = clamp(c[1] + Math.sin(a) * 9999, 96, this.H - 132), t = Math.min((ex - c[0]) / (Math.cos(a) || 1e-6), (ey - c[1]) / (Math.sin(a) || 1e-6)), x = c[0] + Math.cos(a) * Math.abs(t), y = c[1] + Math.sin(a) * Math.abs(t);
        const X = clamp(x, m, this.W - m), Y = clamp(y, 96, this.H - 132); ctx.save(); ctx.translate(X, Y); ctx.shadowColor = 'rgba(43,38,34,0.25)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 5; ctx.fillStyle = '#d94a37'; ctx.beginPath(); ctx.arc(0, 0, 20, 0, TAU); ctx.fill(); ctx.shadowColor = 'transparent'; ctx.rotate(a); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(10, 0); ctx.lineTo(-5, -7); ctx.lineTo(-2, 0); ctx.lineTo(-5, 7); ctx.closePath(); ctx.fill(); ctx.restore(); } } }
    // the walk target
    if (this.path && this.goal) { const f = this.pt(this.goal[0], this.hAt(this.goal[0], this.goal[1]), this.goal[1]), w = this.toWarp(f[0], f[1]); if (w) { const r = 10 + (calm ? 0 : Math.sin(now * 0.008) * 2); ctx.strokeStyle = '#d94a37'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.ellipse(w[0], w[1], r, r * 0.45, 0, 0, TAU); ctx.stroke(); } }
    // the thumb stick
    const j = this.joy; if (j && j.drag) { const dx = j.x - j.x0, dy = j.y - j.y0, L = Math.hypot(dx, dy), k = L > 46 ? 46 / L : 1; ctx.fillStyle = 'rgba(255,250,243,0.35)'; ctx.strokeStyle = 'rgba(255,250,243,0.9)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(j.x0, j.y0, 50, 0, TAU); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#fffaf3'; ctx.shadowColor = 'rgba(43,38,34,0.25)'; ctx.shadowBlur = 10; ctx.beginPath(); ctx.arc(j.x0 + dx * k, j.y0 + dy * k, 22, 0, TAU); ctx.fill(); ctx.shadowColor = 'transparent'; }
    // a delivery: a burst of little stamps
    if (this.burst) { const t = (now - this.burst.t) / 1100; if (t > 1) this.burst = null; else { const c = this.toWarp(...this.pt(this.av.x, this.av.y + 1.2, this.av.z)) || [this.W / 2, this.H / 2]; for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, r = 20 + t * 90; ctx.globalAlpha = 1 - t; ctx.fillStyle = i % 2 ? '#d94a37' : '#d9a441'; ctx.beginPath(); ctx.arc(c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r * 0.7 - t * 30, 5 * (1 - t) + 2, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1; this.dirty = true; } }
  }
  // ---- adaptive quality: watch the real frame rate; below ~40 fps step the 3D tier down (lower render scale, smaller or no shadow map,
  // fewer sprites, no x-ray pass); with steady headroom step back up, but never again into a tier that just failed
  setTier(t) { t = Math.max(this.tierFloor, Math.min(3, t)); if (t === this.tier) return; this.tier = t; if (this.R3) this.R3.setTier(t); this.resize(); this.dirty = true; try { localStorage.setItem('roma.tier' + (this.coarse ? 'm' : 'd'), String(t)); } catch (_) {} }
  stepPerf(now, raw) {
    const P = this.pf || (this.pf = { t0: now, n: 0, s: 0, s2: 0, hold: now + 3500, bad: 0, good: 0, upAt: 0 }), reset = () => { P.t0 = now; P.n = P.s = P.s2 = 0; };
    if (document.hidden) { P.hold = Math.max(P.hold, now + 1500); P.long = 0; reset(); return; }
    // a single long frame (loading, a tab switch) is not a verdict, but several in a row are: that is just a slow device
    if (raw > 250) { P.long = (P.long || 0) + 1; if (P.long < 3) { P.hold = Math.max(P.hold, now + 1000); reset(); return; } raw = Math.min(raw, 1000); } else P.long = 0;
    if (now < P.hold) { reset(); return; }
    P.n++; P.s += raw; P.s2 += raw * raw; if (now - P.t0 < 1000) return;
    const mean = P.s / P.n, sd = Math.sqrt(Math.max(0, P.s2 / P.n - mean * mean)), fps = 1000 / mean; reset(); this.fpsWin = fps;
    const locked30 = mean > 29 && mean < 37 && sd < 2.5;   // a steady 30 fps cap (power saving), not a struggling GPU
    if (fps < 40 && !locked30) { P.good = 0; if (++P.bad >= 2 && this.tier < 3) { if (P.upAt && now - P.upAt < 20000) { this.tierFloor = Math.max(this.tierFloor, this.tier + 1); P.upAt = 0; } this.setTier(this.tier + 1); P.hold = now + 3000; P.bad = 0; } }
    else if (fps >= 54 || (locked30 && fps >= 28)) { P.bad = 0; if (++P.good >= 8 && this.tier > this.tierFloor) { this.setTier(this.tier - 1); P.upAt = now; P.hold = now + 4000; P.good = 0; } }
    else { P.bad = 0; P.good = 0; }
  }
  loop() {
    if (this.dead) return; this.raf = requestAnimationFrame(() => this.loop()); const now = performance.now(), raw = now - this.last, dt = Math.min(0.05, raw / 1000); this.last = now; if (!this.W || !this.plate) return;
    this.fps += ((1000 / Math.max(raw, 1)) - this.fps) * 0.05; if (this.r3d) this.stepPerf(now, raw); else this.pf = null; const w0 = performance.now();
    try {
      this.stepWalk(dt); this.stepLife(dt, now); this.stepCam(dt); this.stepMood(dt, now); this.stepGossip(now); this.stepAudio(now); if (((now / 200) | 0) !== this.nearT) { this.nearT = (now / 200) | 0; this.stepNear(); }
      this.C = [this.W / 2, this.H * (this.state.title ? (WD.titleY || (this.W < 700 ? 0.3 : 0.36)) : this.W < 700 ? 0.57 : 0.55)];
      const zn = this.zNear(), k = clamp((this.Z - zn * 0.55) / (zn * 0.4), 0, 1), cpt = this.platePt(this.av.x, this.av.y + 0.5, this.av.z), cf = this.plateToFlat(cpt[0], cpt[1]);
      const cyy = cf[1] + 0.5 * this.Z; this.gl = { k: k, cx: cf[0], cy: cyy, rg: Math.max(cyy * 0.92, 300) / Math.max(k, 0.02), rh: Math.max(Math.min(this.W, 900) * 0.8, 320) / Math.max(k, 0.02), sag: 0.9 };
      this.gl.k = 0;
      { const S0 = this.state, zn2 = this.zNear(), tg = typeof PLANET === 'undefined' || IS3D || !S0.title ? 0 : S0.title ? 1 : S0.view === 'planet' ? clamp((zn2 * 0.6 - this.Z) / (zn2 * 0.2), 0, 1) : 0; this.pa += (tg - this.pa) * (1 - Math.exp(-dt * 5)); const po = this.pa > 0.5; if (po !== !!this.state.planetOn) this.setState({ planetOn: po }); }
      if (this.r3d) { this.gl = { k: 0 }; this.stepCam3d(dt, now); this.cx.setTransform(1, 0, 0, 1, 0, 0); this.cx.clearRect(0, 0, this.cv.width, this.cv.height); this.drawWorld(now); this.drawWx3d(now); this.drawHud(now); }
      else { this.drawWorld(now); this.warp(); this.drawMood(now); if (this.flameXY) { const c2 = this.cx, d2 = this.dpr; c2.setTransform(d2, 0, 0, d2, 0, 0); this.drawFlame(c2, this.flameXY, now); } this.drawPlanet(now); this.drawHud(now); }
      this.ft += ((performance.now() - w0) - this.ft) * 0.05; if (now - this.perfT > 1000) { this.perfT = now; const t = (IS3D ? 'Planet 3D · Q' + this.tier : 'Diorama') + ' · ' + Math.round(Math.min(this.fps, 120)) + ' fps · ' + this.ft.toFixed(1) + ' ms/frame · loaded in ' + (this.loadMs / 1000).toFixed(1) + ' s'; if (t !== this.state.perf) this.setState({ perf: t }); }
    } catch (err) { if (!this.errOnce) { this.errOnce = true; try { console.error(err); } catch (_) {} } }
  }

  // ---------------------------------------------------------------- what the page shows
  renderVals() {
    const S = this.state, y = S.year, era = eraOf(y), near = S.near, here = this.people ? this.people(y) : [], carry = S.letter && LETTERS.find(l => l.id === S.letter), d = S.dlg;
    const done = LETTERS.filter(l => this.step && this.step(l) >= 3).length, talking = S.talk && ROME.find(p => p.id === S.talk);
    let action = '', actSub = '';
    if (near && S.ready && !S.sheet && !S.title) { if (near.kind === 'person') { const p = ROME.find(q => q.id === near.id); action = (carry && carry.to === near.id ? 'Give the letter to ' : typeof DEBATES !== 'undefined' && DEBATES[p.id] ? '\u2696 Talk & debate: ' : 'Talk with ') + p.name.split(' ').slice(-1)[0]; } else if (near.kind === 'courier') { action = 'Talk to the courier'; } else if (near.kind === 'dog') { action = 'Pet Fidus'; } else if (near.kind === 'folk') { const f = this.folk[near.id]; action = f ? 'Talk to ' + f.nm : ''; } else { const H = HOT.find(h => h.id === near.id); action = H ? 'Look at the ' + H.name.replace(/^the /i, '') : ''; } }
    const line = d ? d.lines[d.i] || '' : '', typing = d && S.typ < line.length, last = d && d.i >= d.lines.length - 1, showCh = d && d.choices && last && !typing;
    const pos = (y + 753) / 1282 * 100, ready = S.ready && !S.title;
    return {
      setHost: this.setHost, setCanvas: this.setCanvas, setGL: this.setGL, setPortrait: this.setPortrait, onDown: this.onDown, onMove: this.onMove, onUp: this.onUp, onLeave: this.onLeave, onWheel: this.onWheel,
      loadDisp: S.ready ? 'none' : 'flex', prog: S.prog + '%', failDisp: S.fail ? 'flex' : 'none', titleDisp: S.title && S.ready ? 'flex' : 'none', begin: this.begin, beginHome: this.beginHome, beginPlanet: this.beginPlanet, beginDiorama: this.beginDiorama, toggleView: this.toggleView, viewLabel: S.view === 'planet' ? 'Switch to diorama view' : 'Switch to planet view', globeDisp: S.view === 'planet' ? 'block' : 'none', boxDisp: S.view === 'planet' ? 'none' : 'block', tiltDisp: S.view === 'diorama' && S.ready ? 'block' : 'none', perf: S.perf, perfDisp: S.more && (S.perf && !S.title && !S.hidePerf && !S.dlg && !S.sheet ? 'block' : 'none') ? 'block' : 'none', moreDisp: S.more ? 'contents' : 'none', moreOn: S.more ? 'true' : 'false', toggleMore: this.toggleMore, hidePerf: () => this.setState({ hidePerf: true }),
      hudDisp: ready ? 'flex' : 'none', yearText: YT(y), eraNum: era[2], eraName: era[3], eraText: era[4], openTime: this.openTime,
      openTabella: this.openTabella, nDone: String(done), nAll: String(LETTERS.length), badgeDisp: done ? 'grid' : 'none', carryDot: carry ? 'block' : 'none',
      toggleSound: this.toggleSound, soundOn: S.sound ? 'true' : 'false', soundLabel: S.sound ? 'Turn sound off' : 'Turn sound on', soundOff: S.sound ? 'none' : 'block',
      toggleNight: this.toggleNight, nightIcon: S.nightOn ? '☀' : '☾', nightLabel: S.nightOn ? 'Make it day' : 'Make it night',
      toggleOver: this.toggleOver, overOn: S.over ? 'true' : 'false', overIcon: S.over ? '◎' : '⛶', overLabel: S.over ? 'Back to Lucius' : 'See all of Rome', openHelp: this.openHelp,
      emoteBtnDisp: ready && !S.sheet ? 'block' : 'none', toggleEmote: this.toggleEmote, emoteOn: S.emote ? 'true' : 'false', emoteDisp: S.emote && !S.sheet ? 'flex' : 'none', emotes: EMOTES.map((e, i) => ({ la: e[0], en: e[1], go: () => this.emote(i) })),
      actDisp: action && ready && !S.planetOn ? 'flex' : 'none', action: action, doAct: this.act0, jumpDisp: ready && !S.sheet ? 'block' : 'none', jump: this.jump,
      hintDisp: S.hint && ready && !S.sheet ? 'block' : 'none', toastDisp: S.toast ? 'block' : 'none', toast: S.toast,
      scrimDisp: S.sheet && S.sheet !== 'dlg' ? 'block' : 'none', closeSheet: this.closeSheet,
      // the comic dialogue box
      askDisp: d && S.ask && showCh ? 'flex' : 'none', setAskIn: this.setAskIn, askSubmit: this.askSubmit, dlgDisp: d ? 'flex' : 'none', dlgName: d ? d.name : '', dlgText: line.slice(0, S.typ), dlgNext: this.dlgNext, dlgNextDisp: d && !showCh ? 'grid' : 'none', closeDlg: this.closeDlg,
      dlgChoicesDisp: showCh ? 'flex' : 'none', dlgChoices: showCh ? d.choices.map((c, i) => ({ t: c.t, go: c.go, cls: c.coral ? 'w-btn w-btn--primary ro-choice' : 'w-btn w-btn--soft ro-choice', key: i })) : [],
      portDisp: d && talking ? 'block' : 'none', stampDisp: d && S.stamp && last && !typing ? 'flex' : 'none', stampText: 'Story complete · ' + YT(y),
      // the letter
      letDisp: S.sheet === 'letter' && carry ? 'flex' : 'none', letFrom: carry ? carry.from : '', letText: carry ? carry.text : '', letTo: carry ? 'To ' + (ROME.find(p => p.id === carry.to) || {}).name : '', letWhere: carry ? carry.clue : '', letTitle: carry ? carry.title : '', letYear: YT(y), letGo: this.closeSheet,
      // time
      timeDisp: S.sheet === 'time' ? 'flex' : 'none', yearVal: String(y), onYear: e => this.setYear(+e.target.value), yearPos: pos + '%',
      eras: ERA.map(e => ({ n: e[2], name: e[3], cls: e === era ? 'w-chip w-chip--choice is-on' : 'w-chip w-chip--choice', go: () => this.setYear(Math.round((Math.max(e[0], -753) + e[1]) / 2)) })),
      here: here.length ? 'In Rome now: ' + here.map(p => p.name).join(', ') + '.' : 'No philosopher is in Rome this year.', built: (this.act || []).length ? 'Standing now: ' + this.act.map(L => L.label).join(', ') + '.' : 'The later monuments are not built yet.',
      // the goal, always one line, tap to be taken there
      goalText: S.ready && !S.title ? this.goalOf().t : '', goalDisp: S.ready && !S.title && !S.sheet && !S.dlg ? 'flex' : 'none', goGoal: this.goGoal,
      eraCol: typeof LEVELS !== 'undefined' && LEVELS[this.eraIndex(y)] ? LEVELS[this.eraIndex(y)].col : '#d94a37', heroName: typeof LEVELS !== 'undefined' && LEVELS[this.eraIndex(y)] ? LEVELS[this.eraIndex(y)].hero.split(',')[0] : 'Lucius',
      // the timeline: six levels
      levels: typeof LEVELS === 'undefined' ? [] : LEVELS.map((L, i) => { const cur = i === this.eraIndex(y), st = LETTERS.filter(l => l.go >= L.y0 && l.go <= L.y1).sort((a, b) => a.go - b.go);
        return { key: L.n, n: L.n, name: L.name, yrs: YT(Math.max(L.y0, -753)) + ' – ' + YT(L.y1), col: L.col, pig: L.pig, hero: L.hero, home: L.home, idea: L.idea, cls: cur ? 'ro-lvl is-now' : 'ro-lvl', open: cur ? 'true' : 'false', go: () => this.jumpTo(Math.round((Math.max(L.y0, -753) + L.y1) / 2)),
          ev: L.ev.map(e => ({ t: YT(e[0]), x: e[1], go: () => this.jumpTo(e[0]), key: e[0] })),
          st: st.length ? st.map(l => { const k = this.step(l); return { t: l.title + ' (' + k + '/3)', w: YT(l.go), cls: k >= 3 ? 'ro-lvl__st is-done' : 'ro-lvl__st', go: () => this.jumpTo(l.go), key: l.id }; }) : [{ t: 'No letter in this level yet.', w: '', cls: 'ro-lvl__st is-none', go: () => {}, key: 'none' }],
          jobs: L.jobs.join(' · ') }; }),
      // the wax tablet of stories
      tabDisp: S.sheet === 'tabella' ? 'flex' : 'none', carryLine: carry ? 'In your bag: a letter for ' + (ROME.find(p => p.id === carry.to) || {}).name + '. ' + carry.clue : 'Your bag is empty. Letters wait at the golden milestone in the Forum.',
      stories: LETTERS.slice().sort((a, b) => a.go - b.go).map((l, i) => { const k = this.step ? this.step(l) : 0, p = ROME.find(q => q.id === l.to); return { n: (i + 1) + '.', title: l.title, prog: '(' + k + '/3)', who: p ? p.name.split(' ').slice(-1)[0] + ' · ' + YT(l.go) : '', cls: k >= 3 ? 'ro-story is-done' : y >= l.y0 && y <= l.y1 ? 'ro-story is-now' : 'ro-story', go: () => this.jumpTo(l.go) }; }),
      helpDisp: S.sheet === 'help' ? 'flex' : 'none',
      placeDisp: S.sheet === 'place' && S.placeInfo ? 'flex' : 'none', meetDisp: S.placeInfo && S.placeInfo.meet && S.placeInfo.meet.length ? 'flex' : 'none',
      meetList: S.placeInfo && S.placeInfo.meet ? S.placeInfo.meet.map(p => { const b = (S.debs || {})[p.id], here = y >= p.y0 && y <= p.y1; return { key: p.id, t: p.name + (b ? ' \u2696 ' + b + '%' : ''), w: here ? 'Here now \u00b7 meet him' : 'Go to ' + YT(p.go), cls: here ? 'ro-meet__b is-here' : 'ro-meet__b', go: () => this.meet(p) }; }) : [],
      sndDisp: S.sheet === 'snd' ? 'flex' : 'none', openSnd: this.openSnd, sndPower: S.sound ? 'Sound on \u00b7 tap to mute everything' : 'Sound off \u00b7 tap to turn it on',
      musList: this.sndRow('m', [['Off', 0], ['Soft', 0.35], ['Medium', 0.6], ['Full', 1]]), ambList: this.sndRow('a', [['Off', 0], ['Low', 0.4], ['Normal', 0.8], ['High', 1.1]]), fxList: this.sndRow('f', [['Off', 0], ['Low', 0.4], ['Normal', 0.8], ['High', 1.1]]),
      styleList: [['lyre', 'Lyra', 'plucked strings'], ['aulos', 'Aulos', 'a soft reed pipe'], ['calm', 'Quies', 'drone, few notes']].map(([k, la, en]) => ({ t: la, w: en, cls: this.sndPrefs().s === k ? 'ro-meet__b is-here' : 'ro-meet__b', go: () => this.setSnd('s', k) })),
      wxDisp: S.sheet === 'wx' ? 'flex' : 'none', openWx: this.openWx, wxNow: 'Now: ' + (WX[this.wxKind || 'clear'].la) + ' (' + WX[this.wxKind || 'clear'].en.toLowerCase() + ')' + (this.wxAuto === false ? '' : ' \u00b7 changing on its own'),
      wxList: ['auto'].concat(WX_KEYS).map(k => ({ key: k, la: k === 'auto' ? 'Auto' : WX[k].la, en: k === 'auto' ? 'let the sky choose' : WX[k].en, cls: (S.wxPick || 'auto') === k ? 'ro-meet__b is-here' : 'ro-meet__b', go: () => this.pickWx(k) })),
      glDisp: S.gl3 ? 'block' : 'none', load3dDisp: S.load3d ? 'flex' : 'none', prog3d: (S.prog3d || 0) + '%',
      cxDisp: S.sheet === 'codex' ? 'flex' : 'none', cxOpen: () => this.cxOpen(), cxBack: this.cxBack, ...(S.sheet === 'codex' ? (v => ({ cxTitle: v.title, cxCrumb: v.crumb, cxIntro: v.intro, cxRows: v.rows, cxBackDisp: v.back ? 'flex' : 'none', cxIntroDisp: v.intro ? 'block' : 'none' }))(this.cxView()) : { cxTitle: '', cxCrumb: '', cxIntro: '', cxRows: [], cxBackDisp: 'none', cxIntroDisp: 'none' }),
      plGoDisp: 'none', plHref: '#', plGoText: '', plGoClick: () => {},
      plCxDisp: S.placeInfo && S.placeInfo.go ? 'flex' : 'none', plCxText: S.placeInfo && S.placeInfo.goText || '', plCx: () => { const g = this.state.placeInfo && this.state.placeInfo.go; if (g === 'codex' || g === 'boards') this.cxOpen(); else if (g === 'urbs') this.inCity(); else if (g === 'planet') this.toPlanet(); else if (g === 'domus') { this.setState({ sheet: null }); this.goHome(); } },
      sceneDisp: S.sceneLoad ? 'flex' : 'none', sceneText: S.sceneTo === 'domus' ? 'Walking home to the Caelian hill' : 'Walking down into the city',
      homeDisp: this.cxHome() ? 'none' : 'flex', goHome: this.goHome,
      zoomIn: this.zoomIn, zoomOut: this.zoomOut, eraPrev: this.eraPrev, eraNext: this.eraNext, eraNavDisp: typeof LEVELS === 'undefined' ? 'none' : 'flex', travelDisp: S.placeInfo && S.placeInfo.travel ? 'flex' : 'none', travel: this.travel, travelText: S.placeInfo && S.placeInfo.travel ? 'Travel to ' + (S.placeInfo.name || '').split(' \u00b7 ')[0] : '', plName: S.placeInfo ? S.placeInfo.name : '', plWhen: S.placeInfo ? S.placeInfo.when : '', plText: S.placeInfo ? S.placeInfo.text : ''
    };
  }
}
