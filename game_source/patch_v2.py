p = '/home/claude/roman/src/roma/roma.js'; s = open(p).read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)
rep("const FOLKV = [", "const EMOTES = [['Salve!', 'Hello'], ['Gratias!', 'Thank you'], ['Sequere me!', 'Follow me'], ['Quid agis?', 'How are you?']];\nconst EMO_REPLY = [[['Salve!', 'Hello!'], ['Ave, amice!', 'Greetings, friend!'], ['Salve, Luci!', 'Hello, Lucius!']], [['Libenter!', 'Gladly!'], ['Nihil est.', 'It is nothing.']], [['Sequor!', 'I am coming!'], ['Quo vadis?', 'Where are you going?']], [['Bene, gratias!', 'Well, thanks!'], ['Fessus sum.', 'I am tired.'], ['Optime!', 'Very well!']]];\nconst FOLKV = [")
rep("  state = { intro: true, year: -50, ready: false,", "  state = { title: true, dlg: null, typ: 0, sound: true, emote: false, nightOn: false, year: -50, ready: false,")
rep("if (s) this.setState({ delivered: s.delivered || {}, year: typeof s.year === 'number' ? s.year : -50, hint: !s.walked, intro: !s.walked });",
    "if (s) { const d = {}; Object.keys(s.delivered || {}).forEach(k => { d[k] = s.delivered[k] === true ? 2 : s.delivered[k]; }); this.setState({ delivered: d, year: typeof s.year === 'number' ? s.year : -50, hint: !s.walked, sound: s.sound !== false }); }")
rep("componentWillUnmount() { this.dead = true;", "componentWillUnmount() { this.dead = true; clearInterval(this.typI); try { if (this.au) this.au.ctx.close(); } catch (_) {}")
rep("save(extra) { try { const o = Object.assign({ delivered: this.state.delivered, year: this.state.year, walked: !this.state.hint }, extra || {});", "save(extra) { try { const o = Object.assign({ delivered: this.state.delivered, year: this.state.year, walked: !this.state.hint, sound: this.state.sound }, extra || {});")
rep("if (this.state.intro) { this.ZT = this.Z; } else { this.ZT = this.zNear(); this.intro = performance.now(); }", "this.ZT = this.Z; this.night = 0; this.nightGoal = 0; this.auto = true; this.cycleT = performance.now(); this.rainA = 0; this.rainGoal = 0; this.rainNext = performance.now() + 80000; this.gossipT = performance.now() + 4000;")
rep("this.state.intro", "this.state.title", 2)
rep("  begin = () => { this.setState({ intro: false }); this.intro = performance.now(); this.ZT = this.zNear(); };",
    "  begin = () => { this.setState({ title: false }); this.intro = performance.now(); this.ZT = this.zNear(); this.startAudio(); setTimeout(() => { if (!this.dead && !this.state.dlg) this.say('LUCIUS', OPENING, null); }, 2300); };")
rep("  letterFor(y) { return LETTERS.find(L => y >= L.y0 && y <= L.y1 && ROME.some(p => p.id === L.to && y >= p.y0 && y <= p.y1)) || null; }",
    "  letterFor(y) { return LETTERS.find(L => y >= L.y0 && y <= L.y1 && ROME.some(p => p.id === L.to && y >= p.y0 && y <= p.y1)) || null; }\n  step(L) { const v = L && (this.state.delivered || {})[L.id]; return v === true ? 2 : v || 0; }\n  setStep(L, k) { const d = Object.assign({}, this.state.delivered); d[L.id] = Math.max(this.step(L), k); this.setState({ delivered: d }); this.save({ delivered: d }); }")
rep("const L = this.letterFor(y), c = SPOT.courier; if (L && !this.state.letter && !this.state.delivered[L.id]) {", "const L = this.letterFor(y), c = SPOT.courier; if (L && !this.state.letter && this.step(L) < 2) {")
rep("    if (L && !this.state.delivered[L.id] && !carrying) { const c = SPOT.courier;", "    if (L && this.step(L) < 2 && !carrying) { const c = SPOT.courier;")
rep("const L = this.letterFor(y); if (L && !this.state.delivered[L.id]) { const c = SPOT.courier,", "const L = this.letterFor(y); if (L && this.step(L) < 2) { const c = SPOT.courier,")
rep("nextLetter() { const dl = this.state.delivered || {}, all = LETTERS.slice().sort((a, b) => a.go - b.go), y = this.state.year; return all.find(l => !dl[l.id] && l.go > y) || all.find(l => !dl[l.id]) || null; }",
    "nextLetter() { const all = LETTERS.slice().sort((a, b) => a.go - b.go), y = this.state.year; return all.find(l => this.step(l) < 3 && l.go > y) || all.find(l => this.step(l) < 3) || null; }")
a = s.index("  takeLetter = () => {"); b = s.index("  closeSheet = () => {")
s = s[:a] + open('/home/claude/roman/src/roma/talk_block.js').read() + s[b:]
rep("  closeSheet = () => { if (this.state.sheet) this.setState({ sheet: null, stamp: null, hint: false }); };", "  closeSheet = () => { if (this.state.sheet === 'dlg') { this.closeDlg(); return; } if (this.state.sheet) this.setState({ sheet: null, stamp: null, hint: false }); };")
open(p, 'w').write(s); print('patched')
