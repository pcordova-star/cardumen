<template>
  <div class="mundo-page">
    <header class="mh">
      <div>
        <h1 @click="router.push('/')">{{ $brand.name.toUpperCase() }} <b>·</b> VISTA MUNDO</h1>
        <p v-if="requirement">{{ requirement }}</p>
      </div>
      <button class="b" @click="router.back()">← Volver</button>
    </header>

    <p v-if="error" class="msg">No se pudo cargar la simulación: {{ error }}</p>
    <p v-else-if="loading" class="msg">Cargando el mundo…</p>
    <p v-else-if="!events.length" class="msg">Esta simulación todavía no tiene acciones para mostrar. Ejecútala primero.</p>

    <div v-show="!loading && !error && events.length" class="wrap">
      <section>
        <div class="stage" ref="stage">
          <canvas aria-label="Mundo pixelado con los agentes de la simulación"></canvas>
          <div class="ov">
            <div class="zone" style="left:3%;top:89%">PLAZA · RED TIPO X</div>
            <div class="zone" style="left:66%;top:89%">SEDE VECINAL · FORO</div>
          </div>
          <div class="hud">{{ clock }}</div>
        </div>
        <div class="ctrl" v-if="live">
          <span class="livebadge">● EN VIVO</span>
          <span class="muted">{{ ended ? 'La simulación terminó.' : 'Los agentes hablan a medida que la simulación avanza.' }}</span>
          <button v-if="ended" class="b main" @click="reload">▶ VER REPETICIÓN</button>
          <div class="bar"><span :style="{ width: (progress * 100) + '%' }"></span></div>
        </div>
        <div class="ctrl" v-else>
          <button class="b main" @click="toggle">{{ playing ? '❚❚ PAUSA' : (ended ? '▶ REPETIR' : (started ? '▶ SEGUIR' : '▶ INICIAR')) }}</button>
          <button v-for="s in [1,2,4]" :key="s" class="b" :aria-pressed="speed === s" @click="setSpeed(s)">{{ s }}x</button>
          <button class="b" @click="reset" aria-label="Reiniciar">↺</button>
          <div class="bar"><span :style="{ width: (progress * 100) + '%' }"></span></div>
        </div>
        <div class="legend">
          <span><i class="dot" style="background:#2f9e44"></i>A favor</span>
          <span><i class="dot" style="background:#d6336c"></i>En contra</span>
          <span><i class="dot" style="background:#e0a106"></i>Neutral / observa</span>
          <span><i class="dot" style="background:#8aa"></i>Transeúntes decorativos (no son agentes)</span>
        </div>
      </section>
      <aside>
        <div class="card">
          <h2>CLIMA DE OPINIÓN</h2>
          <div class="mood">
            <span :style="{ width: pct('supportive'), background: '#2f9e44' }"></span>
            <span :style="{ width: pct('neutral'), background: '#e0a106' }"></span>
            <span :style="{ width: pct('opposing'), background: '#d6336c' }"></span>
          </div>
          <div class="nums">
            <div><b>{{ cnt.post }}</b><small>publicaciones</small></div>
            <div><b>{{ cnt.com }}</b><small>comentarios</small></div>
            <div><b>{{ cnt.like }}</b><small>me gusta</small></div>
          </div>
        </div>
        <div class="card">
          <h2>AGENTE</h2>
          <p v-if="!who" class="empty">Toca el nombre de un agente en el mapa para ver quién es.</p>
          <template v-else>
            <p><i class="dot" :style="{ background: color(who.stance) }"></i><b>{{ who.name }}</b> · {{ stanceLabel(who.stance) }}</p>
            <p class="note">{{ who.bio }}</p>
          </template>
        </div>
        <div class="card">
          <h2>LO QUE SE DICE</h2>
          <p v-if="!feed.length" class="empty">Presiona INICIAR para ver la simulación.</p>
          <ul class="feed">
            <li v-for="f in feed" :key="f.k" :style="{ borderColor: color(f.stance) }">
              <span class="m">{{ f.clock }} · {{ f.platform === 'X' ? 'Red tipo X' : 'Foro' }}{{ f.type === 'com' ? ' · comentario' : '' }}</span>
              <span class="n">{{ f.name }}</span>: {{ f.text }}
            </li>
          </ul>
        </div>
        <p class="note">Mensajes reales generados por la simulación. La caminata y los transeúntes son solo visuales.</p>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { getSimulation, getSimulationConfig, getSimulationProfiles, getSimulationActions, getRunStatus } from '../api/simulation'
import { startWorld, STANCE_COLOR } from '../mundo/engine'

const props = defineProps({ simulationId: String })
const router = useRouter()
const stage = ref(null)
const loading = ref(true), error = ref(''), requirement = ref('')
const events = ref([]), feed = ref([]), who = ref(null)
const clock = ref(''), progress = ref(0), playing = ref(false), ended = ref(false), started = ref(false), speed = ref(1)
const cnt = reactive({ post: 0, com: 0, like: 0 }), tone = reactive({ supportive: 0, neutral: 0, opposing: 0 })
let world = null, k = 0
let liveTimer = null, talkTimer = null, seen = 0, liveQueue = []
const live = ref(false)

const color = s => STANCE_COLOR[s] || '#888'
const stanceLabel = s => ({ supportive: 'A favor', opposing: 'En contra', neutral: 'Neutral', observer: 'Observa' }[s] || 'Sin postura')
const pct = key => { const tot = tone.supportive + tone.neutral + tone.opposing; return tot ? (tone[key] / tot * 100) + '%' : (key === 'neutral' ? '100%' : '0%') }
const TYPES = { CREATE_POST: 'post', QUOTE_POST: 'post', REPOST: 'post', CREATE_COMMENT: 'com', LIKE_POST: 'like', LIKE_COMMENT: 'like' }

onMounted(async () => {
  try {
    const [sim, conf, prof, act] = await Promise.all([
      getSimulation(props.simulationId).catch(() => null),
      getSimulationConfig(props.simulationId),
      getSimulationProfiles(props.simulationId, 'reddit').catch(() => null),
      getSimulationActions(props.simulationId, { limit: 5000 })
    ])
    const config = conf.data || {}
    requirement.value = sim?.data?.simulation_requirement || config.simulation_requirement || ''
    const profiles = prof?.data?.profiles || []
    const tc = config.time_config || {}
    const startHour = Number(tc.start_hour ?? 8), mpr = Number(tc.minutes_per_round || 60)
    const agents = (config.agent_configs || []).map((a, i) => ({
      name: a.entity_name || `Agente ${i + 1}`,
      stance: a.stance || 'neutral',
      bio: (profiles[i]?.bio || profiles[i]?.persona || '').slice(0, 260)
    }))
    const idx = new Map((config.agent_configs || []).map((a, i) => [a.agent_id ?? i, i]))
    const toEvent = a => ({
      platform: a.platform === 'twitter' ? 'X' : 'R',
      hour: startHour + (a.round_num || 0) * mpr / 60,
      agent: idx.get(a.agent_id),
      type: TYPES[a.action_type],
      text: String(a.action_args?.content || a.action_args?.quote_content || a.action_args?.post_content || ''),
      author: a.action_args?.post_author_name || a.action_args?.comment_author_name || ''
    })
    const run = await getRunStatus(props.simulationId).catch(() => null)
    const rs = run?.data || {}
    if (rs.runner_status === 'running' && !(rs.twitter_completed && rs.reddit_completed)) {
      // ---- Simulación en curso: mundo en vivo ----
      live.value = true; loading.value = false; events.value = [{ live: true }]
      await nextTick()
      world = startWorld(stage.value, agents, [], { onSelect: a => { who.value = a } }, { live: true, max: agents.length })
      const poll = async () => {
        try {
          const acts = ((await getSimulationActions(props.simulationId, { limit: 5000 })).data?.actions || [])
          for (; seen < acts.length; seen++) {
            const a = acts[seen]
            // solo acciones de la corrida actual (el historial puede tener corridas anteriores)
            if (TYPES[a.action_type] && idx.has(a.agent_id) && (!rs.started_at || (a.timestamp || '') >= rs.started_at)) liveQueue.push(toEvent(a))
          }
          const st = (await getRunStatus(props.simulationId)).data || {}
          clock.value = `RONDA ${st.current_round || 0} / ${st.total_rounds || '?'}`
          progress.value = (st.progress_percent || 0) / 100
          if (st.runner_status !== 'running' || (st.twitter_completed && st.reddit_completed)) { ended.value = true; clearInterval(liveTimer); liveTimer = null }
        } catch { /* reintenta en el siguiente ciclo */ }
      }
      await poll(); liveTimer = setInterval(poll, 4000)
      talkTimer = setInterval(() => {
        const ev = liveQueue.shift(); if (!ev || !world) return
        const a = agents[ev.agent]; cnt[ev.type]++
        if (ev.type !== 'like') {
          const kk = a.stance === 'observer' ? 'neutral' : (a.stance in tone ? a.stance : 'neutral'); tone[kk]++
          world.say(ev.agent, ev.text, { platform: ev.platform, label: ev.platform === 'X' ? 'PUBLICA' : 'EN EL FORO' })
          feed.value.unshift({ k: k++, clock: clock.value, platform: ev.platform, type: ev.type, name: a.name, stance: a.stance, text: ev.text })
        }
      }, 1400)
      return
    }
    events.value = (act.data?.actions || [])
      .filter(a => TYPES[a.action_type] && idx.has(a.agent_id))
      .map(a => ({
        platform: a.platform === 'twitter' ? 'X' : 'R',
        hour: startHour + (a.round_num || 0) * mpr / 60,
        agent: idx.get(a.agent_id),
        type: TYPES[a.action_type],
        text: String(a.action_args?.content || a.action_args?.quote_content || a.action_args?.post_content || ''),
        author: a.action_args?.post_author_name || a.action_args?.comment_author_name || ''
      }))
      .filter(e => e.type === 'like' || e.text)
    loading.value = false
    if (!events.value.length) return
    await nextTick()
    world = startWorld(stage.value, agents, events.value, {
      onSelect: a => { who.value = a },
      onEvent: (ev, a, c) => { if (ev.type !== 'like') { feed.value.unshift({ k: k++, clock: c.split('· ')[1] || c, platform: ev.platform, type: ev.type, name: a.name, stance: a.stance, text: ev.text }); if (feed.value.length > 200) feed.value.pop() } },
      onStats: (c, t) => { Object.assign(cnt, c); Object.assign(tone, t) },
      onTick: (c, p, pl, en) => { clock.value = c; progress.value = Math.min(1, p); playing.value = pl; ended.value = en }
    })
  } catch (e) {
    error.value = e.message || String(e); loading.value = false
  }
})
onBeforeUnmount(() => { clearInterval(liveTimer); clearInterval(talkTimer); world && world.destroy() })

function toggle() { if (!world) return; if (ended.value) feed.value = []; world.toggle(); started.value = true }
function reload() { window.location.reload() }
function setSpeed(s) { speed.value = s; world && world.setSpeed(s) }
function reset() { if (!world) return; world.reset(); feed.value = []; started.value = false }
</script>

<style scoped>
.mundo-page{--sea:#0B3C5D;--acc:#FF6B35;--line:#d9d4c7;--muted:#566572;--card:#fff;min-height:100vh;background:#f3f1ea;color:#10202b;font:16px/1.55 Inter,system-ui,sans-serif}
.mh{background:var(--sea);color:#fff;padding:16px max(4vw,16px);display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:space-between}
h1{font:700 clamp(20px,3vw,30px)/1.05 'Space Grotesk','JetBrains Mono',monospace;margin:0;cursor:pointer;letter-spacing:1px}
h1 b{color:var(--acc)}
.mh p{margin:6px 0 0;max-width:80ch;color:#cfe3ee;font-size:14px}
.msg{padding:40px max(4vw,16px);color:var(--muted)}
.wrap{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:20px;padding:20px max(4vw,16px) 32px;max-width:1500px;margin:auto}
.stage{position:relative;aspect-ratio:384/216;width:100%;border-radius:10px;overflow:hidden;box-shadow:0 10px 30px #0004;background:#3f7d3a}
.stage canvas{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated}
.ov{position:absolute;inset:0;pointer-events:none}
.ov :deep(.tag){position:absolute;transform:translate(-50%,-100%);font:700 10px/1 'JetBrains Mono',monospace;color:#fff;padding:3px 5px;border-radius:3px;white-space:nowrap;pointer-events:auto;cursor:pointer;border:0}
.ov :deep(.tag.quiet){opacity:0;transition:opacity .3s}
.ov :deep(.tag.quiet.talk),.ov :deep(.tag.quiet:hover){opacity:1}
.ov :deep(.bub){position:absolute;transform:translate(-50%,calc(-100% - 22px));max-width:min(240px,38%);background:#fff;color:#10202b;font:600 12px/1.35 Inter,sans-serif;padding:7px 9px;border-radius:8px;border:2px solid #10202b;box-shadow:3px 3px 0 #10202b55;z-index:2}
.ov :deep(.bub.down){transform:translate(-50%,10px)}
.ov :deep(.bub i){font-style:normal;font:700 9px/1 'JetBrains Mono',monospace;display:block;margin-bottom:3px;color:var(--muted)}
.ov :deep(.heart){position:absolute;font:700 16px/1 monospace;color:#d6336c;transform:translate(-50%,-50%);transition:left 1.1s linear,top 1.1s linear,opacity .4s}
.zone{position:absolute;font:700 clamp(8px,1.1vw,12px)/1 'JetBrains Mono',monospace;color:#fff;background:#0009;padding:4px 7px;border-radius:4px}
.hud{position:absolute;left:10px;top:10px;font:700 clamp(12px,1.6vw,18px)/1 'JetBrains Mono',monospace;color:#fff;background:#0b3c5dd9;padding:8px 10px;border-radius:6px}
.ctrl{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:12px}
.b{font:700 13px/1 'JetBrains Mono',monospace;min-height:44px;padding:0 16px;border-radius:8px;border:2px solid #10202b;background:#fff;color:#10202b;cursor:pointer}
.mh .b{background:transparent;color:#fff;border-color:#fff}
.b.main{background:var(--acc);border-color:var(--acc);color:#fff;min-width:150px}
.b[aria-pressed=true]{background:#10202b;color:#fff}
.bar{flex:1 1 160px;height:10px;background:var(--line);border-radius:6px;overflow:hidden}
.bar span{display:block;height:100%;background:var(--acc)}
.livebadge{font:700 13px/1 'JetBrains Mono',monospace;color:#d6336c;animation:blink 1.2s infinite}@keyframes blink{50%{opacity:.35}}
.muted{color:var(--muted);font-size:14px}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin-top:10px;font-size:13px;color:var(--muted)}
.dot{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
aside{display:flex;flex-direction:column;gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}
.card h2{font:700 13px/1.1 'JetBrains Mono',monospace;margin:0 0 10px}
.card p{margin:6px 0 0;font-size:14px}
.mood{display:flex;height:22px;border-radius:5px;overflow:hidden;background:var(--line)}
.mood span{transition:width .4s}
.nums{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px;text-align:center}
.nums b{display:block;font:700 22px/1.1 'JetBrains Mono',monospace}
.nums small{font-size:12px;color:var(--muted)}
.feed{list-style:none;margin:0;padding:0;max-height:430px;overflow:auto;display:flex;flex-direction:column;gap:8px}
.feed li{border-left:4px solid #e0a106;padding:4px 0 4px 10px;font-size:13.5px}
.feed .m{font-size:12px;color:var(--muted);display:block}
.feed .n{font-weight:700}
.empty,.note{color:var(--muted);font-size:13px}
@media(max-width:900px){.wrap{grid-template-columns:minmax(0,1fr)}.feed{max-height:300px}}
@media(max-width:600px){.ov :deep(.tag){font-size:8px;padding:2px 3px}.ov :deep(.bub){font-size:10.5px;max-width:60%}.zone{display:none}}
</style>
