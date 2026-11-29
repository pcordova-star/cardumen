// Cardumen · Vista Mundo
// Motor de la repetición visual en pixel art. Recibe agentes y eventos ya normalizados
// y los dibuja en un canvas, con globos de texto y etiquetas como HTML encima.
//
// agents: [{ name, stance, bio }]   stance: supportive | opposing | neutral | observer
// events: [{ platform:'X'|'R', hour:Number, agent:Number, type:'post'|'com'|'like', text, author }]
// hooks:  { onEvent(ev, agent, clockText), onStats(cnt, tone), onTick(clockText, progress, playing, ended) }

const W = 384, H = 216
export const STANCE_COLOR = { supportive: '#2f9e44', opposing: '#d6336c', neutral: '#e0a106', observer: '#e0a106', pending: '#8a99a6' }
const SKIN = ['#f1c27d', '#c68642', '#e0ac69', '#8d5524', '#ffdbac']

function esc(s) {
  return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
}

function drawBackground() {
  const bg = document.createElement('canvas'); bg.width = W; bg.height = H
  const g = bg.getContext('2d')
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  const rect = (c, x, y, w, h) => { g.fillStyle = c; g.fillRect(x, y, w, h) }
  rect('#4a8c3f', 0, 0, W, H)
  for (let i = 0; i < 900; i++) rect(rnd() < 0.5 ? '#3f7d3a' : '#56994a', rnd() * W | 0, rnd() * H | 0, 2, 2)
  for (let x = 0; x < W; x += 32) {
    const c = ['#c9744b', '#e2c16f', '#8fb3c9', '#d58f8f', '#b9a3d1'][(x / 32) % 5]
    rect(c, x, 0, 31, 22); rect('#00000030', x, 18, 31, 4)
    for (let w = 4; w < 28; w += 9) { rect('#2b4a63', x + w, 5, 5, 6); rect('#ffffff55', x + w, 5, 5, 1) }
    rect('#5b3a29', x + 13, 13, 6, 9)
  }
  rect('#d8c59c', 168, 22, 48, H - 22)
  for (let y = 24; y < H; y += 6) for (let x = 168; x < 216; x += 8) rect('#c9b488', x + ((y / 6) % 2 ? 4 : 0), y, 4, 1)
  for (let y = 40; y < H - 10; y += 34) {
    [[160, '#d6336c'], [216, '#2f9e44']].forEach(([x, c]) => {
      rect('#6b4a2f', x + 2, y + 6, 4, 10); rect(c, x, y, 8, 6)
      for (let s = 0; s < 8; s += 2) rect('#fff', x + s, y, 1, 6)
    })
  }
  g.fillStyle = '#d9c7a3'; g.beginPath(); g.ellipse(84, 124, 70, 62, 0, 0, 7); g.fill()
  g.fillStyle = '#c4ae85'; for (let a = 0; a < 6.28; a += 0.26) g.fillRect(84 + Math.cos(a) * 60 | 0, 124 + Math.sin(a) * 52 | 0, 2, 2)
  g.fillStyle = '#7fb6d6'; g.beginPath(); g.ellipse(84, 124, 16, 12, 0, 0, 7); g.fill()
  g.fillStyle = '#a9d4ea'; g.beginPath(); g.ellipse(84, 122, 8, 5, 0, 0, 7); g.fill(); rect('#e8f6ff', 83, 114, 2, 8)
  rect('#a35d3b', 236, 30, 128, 46); rect('#7c4329', 236, 26, 128, 6)
  for (let x = 244; x < 356; x += 16) { rect('#2b4a63', x, 40, 8, 10); rect('#ffffff55', x, 40, 8, 2) }
  rect('#5b3a29', 294, 58, 12, 18); rect('#f3e3b3', 272, 30, 56, 8)
  rect('#cdbb93', 230, 80, 140, 120)
  for (let i = 0; i < 5; i++) { rect('#6b4a2f', 246 + i * 24, 150, 14, 3); rect('#6b4a2f', 247 + i * 24, 153, 2, 3); rect('#6b4a2f', 257 + i * 24, 153, 2, 3) }
  const tree = (x, y) => {
    g.fillStyle = '#00000033'; g.beginPath(); g.ellipse(x + 1, y + 9, 8, 3, 0, 0, 7); g.fill()
    rect('#6b4a2f', x - 1, y, 3, 9); g.fillStyle = '#2e6b2c'; g.beginPath(); g.arc(x, y - 2, 8, 0, 7); g.fill()
    g.fillStyle = '#3f8a3a'; g.beginPath(); g.arc(x - 2, y - 4, 5, 0, 7); g.fill()
  }
  ;[[20, 50], [150, 52], [18, 196], [148, 198], [84, 40], [10, 124], [226, 100], [226, 180], [378, 100], [378, 180]].forEach(p => tree(...p))
  return bg
}

// Posiciones para cualquier número de agentes
function spots(n) {
  const plaza = [], foro = [], home = []
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + 0.3, r = 0.55 + 0.35 * ((i * 7) % 5) / 4
    plaza.push([84 + Math.cos(a) * 58 * r, 124 + Math.sin(a) * 50 * r])
    const cols = Math.max(4, Math.ceil(Math.sqrt(n * 2)))
    foro.push([246 + (i % cols) * (110 / (cols - 1 || 1)), 96 + Math.floor(i / cols) * (90 / Math.max(1, Math.ceil(n / cols)))])
    home.push([176 + ((i * 13) % 32), 36 + ((i * 37) % 170)])
  }
  return { plaza, foro, home }
}

// opts.live = true: mundo en vivo; los agentes se agregan con addAgent() y hablan con say()
export function startWorld(root, agentsIn, events, hooks = {}, opts = {}) {
  const live = !!opts.live
  const cv = root.querySelector('canvas'), cx = cv.getContext('2d'), ov = root.querySelector('.ov')
  cv.width = W; cv.height = H
  const bg = drawBackground()
  const n = live ? (opts.max || 80) : agentsIn.length, S = spots(n)
  let many = !live && n > 14
  let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  const agents = []
  function makeTag(a) {
    const t = document.createElement('button'); t.className = 'tag'; t.style.background = STANCE_COLOR[a.stance] || '#888'
    t.textContent = a.name.length > 20 ? a.name.slice(0, 18) + '…' : a.name
    t.addEventListener('click', () => hooks.onSelect && hooks.onSelect(a))
    if (many) t.classList.add('quiet')
    ov.appendChild(t); a.tag = t
  }
  function addAgent(src, enter) {
    const i = agents.length; if (i >= n) return null
    const a = { ...src, i, x: enter ? 192 : S.home[i][0], y: enter ? H + 6 : S.home[i][1], tx: S.home[i][0], ty: S.home[i][1], skin: SKIN[i % 5], step: 0, tag: null, bub: null }
    agents.push(a)
    if (live && agents.length > 14 && !many) { many = true; agents.forEach(b => b.tag && b.tag.classList.add('quiet')) }
    makeTag(a); return a
  }
  agentsIn.forEach(a => addAgent(a, false))
  const crowd = Array.from({ length: live ? 16 : Math.max(0, 30 - n) }, (_, k) => ({ x: rnd() * W, y: 30 + rnd() * (H - 40), vx: (rnd() - 0.5) * 0.25, vy: (rnd() - 0.5) * 0.25, c: ['#8aa', '#9ab', '#a99', '#9a9'][k % 4] }))

  function person(x, y, shirt, skin, step, big) {
    x = Math.round(x); y = Math.round(y); const s = big ? 1 : 0
    cx.fillStyle = '#00000040'; cx.fillRect(x - 3, y + 1, 7, 2)
    const leg = step % 2 ? 1 : 0; cx.fillStyle = '#2b2b3a'; cx.fillRect(x - 2, y - 3, 2, 3 + leg); cx.fillRect(x + 1, y - 3, 2, 4 - leg)
    cx.fillStyle = shirt; cx.fillRect(x - 3 - s, y - 9 - s, 7 + 2 * s, 6 + s)
    cx.fillStyle = skin; cx.fillRect(x - 2, y - 13 - s, 5, 4); cx.fillStyle = '#3a2a1e'; cx.fillRect(x - 2, y - 14 - s, 5, 2)
  }

  // Horario: los eventos de cada hora se reparten dentro de esa hora
  const hours = events.length ? events.map(e => e.hour) : [8]
  const T0 = Math.floor(Math.min(...hours, 8)), T1 = Math.max(T0 + 1, Math.floor(Math.max(...hours, T0)) + 1)
  const SEC_PER_H = Math.max(2, Math.min(6, 60 / (T1 - T0)))
  const byHour = {}; events.forEach(e => { const h = Math.floor(e.hour); (byHour[h] = byHour[h] || []).push(e) })
  const sched = []; Object.keys(byHour).forEach(h => { const l = byHour[h]; l.forEach((e, k) => sched.push({ t: +h + (k + 0.5) / (l.length + 0.3), e })) })
  sched.sort((a, b) => a.t - b.t)

  let speed = 1, playing = false, t = T0, last = 0, idx = 0, raf = 0
  const cnt = { post: 0, com: 0, like: 0 }, tone = { supportive: 0, neutral: 0, opposing: 0 }
  const clock = h => { const hh = Math.floor(h) % 24, mm = Math.floor((h - Math.floor(h)) * 6) * 10; const d = Math.floor(h / 24) + 1; return `DÍA ${d} · ${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}` }
  const pos = (x, y) => [x / W * 100 + '%', y / H * 100 + '%']

  function place(a) {
    const [l, tp] = pos(a.x, a.y - 15); a.tag.style.left = l; a.tag.style.top = tp
    if (a.bub) {
      a.bub.style.left = Math.min(80, Math.max(20, a.x / W * 100)) + '%'
      const down = a.y < H * 0.5; a.bub.classList.toggle('down', down); a.bub.style.top = down ? pos(0, a.y + 4)[1] : tp
    }
  }
  function bubble(a, txt, p, label) {
    // como máximo 1 globo en celular o con muchos agentes, y 3 en pantalla grande
    const bs = ov.querySelectorAll('.bub'), maxB = (root.clientWidth < 600 || many) ? 1 : 3
    for (let i = 0; i <= bs.length - maxB; i++) bs[i].remove()
    const d = document.createElement('div'); d.className = 'bub'
    const lim = root.clientWidth < 600 ? 70 : 120, short = txt.length > lim ? txt.slice(0, lim - 3) + '…' : txt
    d.innerHTML = `<i>${esc(label || (p === 'X' ? 'PUBLICA' : 'EN EL FORO'))}</i>${esc(short)}`
    ov.appendChild(d); a.bub = d; a.tag.classList.add('talk'); place(a)
    setTimeout(() => { d.style.transition = 'opacity .4s'; d.style.opacity = 0; setTimeout(() => { d.remove(); if (a.bub === d) { a.bub = null; a.tag.classList.remove('talk') } }, 400) }, 4200 / speed)
  }
  function heart(a, b) {
    const d = document.createElement('div'); d.className = 'heart'; d.textContent = '♥'
    const [l, tp] = pos(a.x, a.y - 16); d.style.left = l; d.style.top = tp; ov.appendChild(d)
    requestAnimationFrame(() => requestAnimationFrame(() => { const [l2, t2] = pos(b.x, b.y - 16); d.style.left = l2; d.style.top = t2 }))
    setTimeout(() => { d.style.opacity = 0; setTimeout(() => d.remove(), 400) }, 1300)
  }
  function fire(ev) {
    const a = agents[ev.agent]; if (!a) return
    const spot = (ev.platform === 'X' ? S.plaza : S.foro)[a.i]; a.tx = spot[0] + (rnd() * 6 - 3); a.ty = spot[1] + (rnd() * 4 - 2)
    cnt[ev.type]++; const k = a.stance === 'observer' ? 'neutral' : (a.stance in tone ? a.stance : 'neutral')
    if (ev.type !== 'like') tone[k]++
    if (ev.type === 'like') { const b = agents.find(x => x.name === ev.author) || agents[(a.i + 1) % n]; heart(a, b) }
    else setTimeout(() => bubble(a, ev.text, ev.platform, ev.label), 900 / speed)
    hooks.onEvent && hooks.onEvent(ev, a, clock(t)); hooks.onStats && hooks.onStats({ ...cnt }, { ...tone })
  }
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now
    let ended = false
    if (playing && !live) {
      t += dt * speed / SEC_PER_H
      while (idx < sched.length && sched[idx].t <= t) { fire(sched[idx].e); idx++ }
      if (t >= T1) { t = T1; playing = false; ended = true }
    }
    if (!live) hooks.onTick && hooks.onTick(clock(t), (t - T0) / (T1 - T0), playing, ended || t >= T1)
    cx.drawImage(bg, 0, 0)
    crowd.forEach(c => {
      if ((playing || live) && !reduce) { c.x += c.vx * speed; c.y += c.vy * speed; if (c.x < 4 || c.x > W - 4) c.vx *= -1; if (c.y < 28 || c.y > H - 4) c.vy *= -1 }
      cx.globalAlpha = 0.5; person(c.x, c.y, c.c, '#d9b38c', (c.x | 0) >> 2, false); cx.globalAlpha = 1
    })
    agents.slice().sort((p, q) => p.y - q.y).forEach(a => {
      const dx = a.tx - a.x, dy = a.ty - a.y, d = Math.hypot(dx, dy), v = 0.9 * speed * (reduce ? 4 : 1)
      if (d > 0.5) { const m = Math.min(d, v); a.x += dx / d * m; a.y += dy / d * m; a.step += 0.25 }
      person(a.x, a.y, STANCE_COLOR[a.stance] || '#888', a.skin, a.step | 0, true); place(a)
    })
    raf = requestAnimationFrame(frame)
  }
  function reset() {
    t = T0; idx = 0; cnt.post = cnt.com = cnt.like = 0; tone.supportive = tone.neutral = tone.opposing = 0
    ov.querySelectorAll('.bub,.heart').forEach(x => x.remove())
    agents.forEach((a, i) => { a.x = a.tx = S.home[i][0]; a.y = a.ty = S.home[i][1]; a.bub = null; a.tag.classList.remove('talk') })
    playing = false; hooks.onStats && hooks.onStats({ ...cnt }, { ...tone })
  }
  raf = requestAnimationFrame(frame)
  return {
    toggle() { if (t >= T1) reset(); playing = !playing; return playing },
    setSpeed(s) { speed = s },
    addAgent: a => addAgent(a, true),
    // Mundo en vivo: el agente camina a la plaza (X) o al foro (R), cambia de color y habla
    say(i, text, opt = {}) {
      const a = agents[i]; if (!a) return
      if (opt.stance) { a.stance = opt.stance; a.tag.style.background = STANCE_COLOR[a.stance] || '#888' }
      const spot = (opt.platform === 'R' ? S.foro : S.plaza)[a.i]; a.tx = spot[0] + (rnd() * 6 - 3); a.ty = spot[1] + (rnd() * 4 - 2)
      if (text) setTimeout(() => bubble(a, text, opt.platform || 'X', opt.label), 700)
    },
    count: () => agents.length,
    reset,
    destroy() { cancelAnimationFrame(raf); ov.querySelectorAll('.tag,.bub,.heart').forEach(x => x.remove()) }
  }
}
