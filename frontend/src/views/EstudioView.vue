<template>
  <div class="est">
    <nav class="top">
      <div class="brand" @click="router.push('/')">{{ $brand.name.toUpperCase() }}<small v-if="$brand.author" class="by-author">by {{ $brand.author }}</small></div>
      <div class="links">
        <a href="#" @click.prevent="router.push('/estudio')">Nuevo estudio</a>
        <a href="#" @click.prevent="router.push('/')">Simulación social</a>
      </div>
    </nav>

    <!-- ======== FORMULARIO ======== -->
    <main v-if="!id" class="wrap">
      <header class="head">
        <span class="kicker">Estudio de producto · pre-test</span>
        <h1>¿Lo comprarían? ¿A ese precio?</h1>
        <p>Describe tu producto y tu público. {{ $brand.name }} arma un panel de consumidores simulados, les muestra el producto con su precio y te entrega intención de compra, sensibilidad al precio, objeciones y argumentos. Es un ensayo rápido para decidir qué validar después con personas reales.</p>
      </header>
      <div class="grid2">
        <form class="card form" @submit.prevent="crear">
          <label>Producto o servicio<input v-model="f.producto" required maxlength="200" placeholder="Ej: Kombucha artesanal Cardo 500 ml"></label>
          <label>Descripción<textarea v-model="f.descripcion" required rows="4" placeholder="Qué es, qué lo hace distinto, formato, dónde se vende…"></textarea><span class="ayuda">Explícalo como se lo explicarías a un cliente, sin exagerar. Mientras más concreto, más realistas son las respuestas.</span></label>
          <label>Modalidad de pago
            <select v-model="f.modalidad">
              <option value="unico">Pago único</option>
              <option value="mensual">Suscripción mensual</option>
              <option value="trimestral">Plan trimestral</option>
              <option value="semestral">Plan semestral</option>
              <option value="anual">Suscripción anual</option>
              <option value="uso">Por uso o por servicio</option>
              <option value="comision">Comisión por resultado (%)</option>
            </select>
          </label>
          <div class="row">
            <label>{{ f.modalidad === 'comision' ? 'Comisión sugerida (%)' : 'Precio sugerido' + sufijo(f.modalidad) }}<input v-model.number="f.precio" type="number" min="0.01" step="any" required :placeholder="f.modalidad === 'comision' ? '8' : '3490'"></label>
            <label v-if="f.modalidad !== 'comision'">Moneda<select v-model="f.moneda"><option>CLP</option><option>UF</option><option>USD</option></select></label>
          </div>
          <label>Condiciones del precio <span class="opt">(opcional)</span><input v-model="f.detalle_precio" maxlength="500" placeholder="Ej: 14 días gratis, plan anual con 2 meses de regalo, sin permanencia…"></label>
          <label>Público objetivo<textarea v-model="f.publico" required rows="3" placeholder="Ej: Dueños y gerentes de empresas chilenas de 50 a 200 trabajadores, de construcción y comercio, en Santiago y regiones, sin área de RR.HH."></textarea><span class="ayuda">👥 Los personajes del panel se crean desde aquí. Describe <b>a quién le venderías</b> (no a tu empresa): si son personas, su edad, zona e ingresos; si son empresas, su tamaño, rubro, región y quién decide la compra.</span></label>
          <label>Competencia o alternativas <span class="opt">(opcional)</span><textarea v-model="f.competencia" rows="2" placeholder="Qué usan hoy y a qué precio"></textarea><span class="ayuda">Lo que haría tu cliente si tu producto no existiera: otra marca, hacerlo internamente o no hacer nada.</span></label>
          <label>Datos reales de la zona o del mercado <span class="opt">(opcional, muy recomendado)</span><textarea v-model="f.contexto" rows="3" placeholder="Ej: datos del Censo de la comuna, ingresos promedio, resultados de una encuesta propia…"></textarea></label>
          <label>Tamaño del panel: <b>{{ f.n }} personas</b><input v-model.number="f.n" type="range" min="10" max="80" step="5"></label>
          <p class="hint">Costo aproximado con un modelo económico: centavos de dólar. Duración: 1 a 4 minutos.</p>
          <p v-if="err" class="err">{{ err }}</p>
          <div class="row btns">
            <button class="go" :disabled="sending">{{ sending ? 'Creando…' : 'Iniciar estudio →' }}</button>
            <button type="button" class="ghost" @click="ejemplo">Cargar ejemplo</button>
          </div>
        </form>
        <aside class="card">
          <h2>Estudios anteriores</h2>
          <p v-if="!lista.length" class="muted">Todavía no hay estudios.</p>
          <ul class="list">
            <li v-for="e in lista" :key="e.id"><a href="#" @click.prevent="router.push('/estudio/' + e.id)">{{ e.producto }}</a>
              <span class="muted">{{ fmtP(e.precio, e) }} · {{ (e.created_at || '').replace('T', ' ').slice(0, 16) }} · {{ e.status === 'completed' ? 'listo' : e.status === 'failed' ? 'falló' : e.progress + '%' }}</span></li>
          </ul>
        </aside>
      </div>
    </main>

    <!-- ======== RESULTADOS ======== -->
    <main v-else class="wrap">
      <p v-if="loadErr" class="err">{{ loadErr }}</p>
      <template v-else-if="d">
        <header class="head">
          <span class="kicker">Estudio de producto · panel simulado de {{ d.input.n }} personas</span>
          <h1>{{ d.input.producto }} <span class="price">{{ fmtP(d.input.precio, d.input) }}</span></h1>
          <p v-if="d.input.detalle_precio" class="muted">Condiciones: {{ d.input.detalle_precio }}</p>
          <button v-if="d.status === 'completed'" class="go noprint" style="margin-top:12px" onclick="window.print()">🖨 Guardar resultados como PDF</button>
          <p class="warn">Pre-test exploratorio con consumidores <b>simulados</b> por IA. Las personas reales suelen declarar más intención de compra de la que luego concretan, y la IA tiende a exagerar ese sesgo. Usa estos resultados para comparar versiones y elegir qué validar con personas reales, no como pronóstico de ventas.</p>
        </header>

        <section class="card live" :class="{ done: d.status === 'completed' }">
          <div class="live-head">
            <h2>{{ d.status === 'completed' ? 'El panel en acción' : 'Tu panel está respondiendo…' }}</h2>
            <span class="muted">{{ d.status === 'failed' ? ('El estudio falló: ' + d.error) : d.message }}</span>
          </div>
          <div v-if="d.status === 'running'" class="bar"><span :style="{ width: d.progress + '%' }"></span></div>
          <div class="mstage" ref="stage">
            <canvas aria-label="Panel de consumidores simulados en una plaza pixelada"></canvas>
            <div class="ov"><div class="zone" style="left:3%;top:89%">PLAZA</div><div class="zone" style="left:66%;top:89%">SEDE VECINAL</div></div>
            <div class="hud">{{ d.respuestas.length }} / {{ d.input.n }} RESPUESTAS</div>
          </div>
          <div class="legend2">
            <span><i style="background:#2f9e44"></i>Lo compraría (4-5)</span>
            <span><i style="background:#e0a106"></i>Tal vez (3)</span>
            <span><i style="background:#d6336c"></i>No lo compraría (1-2)</span>
            <span><i style="background:#8a99a6"></i>Aún no responde</span>
          </div>
        </section>

        <template v-if="r">
          <section class="kpis">
            <div class="card kpi"><b>{{ r.intencion.top2 }}%</b><span>lo compraría<br><small>("probablemente" + "definitivamente sí")</small></span></div>
            <div class="card kpi"><b>{{ r.intencion.top1 }}%</b><span>definitivamente<br>lo compraría</span></div>
            <div class="card kpi"><b>{{ r.precio.caro_pct }}%</b><span>encuentra caro<br>el precio sugerido</span></div>
            <div class="card kpi" v-if="vw && vw.opp"><b>{{ fmtP(vw.opp, d.input) }}</b><span>precio óptimo<br><small>(Van Westendorp)</small></span></div>
          </section>

          <section class="card" v-if="r.resumen && r.resumen.conclusion">
            <h2>Conclusión</h2>
            <p class="big">{{ r.resumen.conclusion }}</p>
            <p v-if="segmentos" class="muted">{{ segmentos }}</p>
          </section>

          <div class="grid2">
            <section class="card">
              <h2>Intención de compra</h2>
              <div v-for="k in [5,4,3,2,1]" :key="k" class="hrow">
                <span class="lab">{{ r.intencion.labels[k] }}</span>
                <span class="track"><span :style="{ width: pctN(r.intencion.dist[k]) + '%', background: intentColor[k] }"></span></span>
                <span class="val">{{ r.intencion.dist[k] }}</span>
              </div>
            </section>
            <section class="card">
              <h2>Reacción al precio de {{ fmtP(d.input.precio, d.input) }}</h2>
              <div v-for="k in ['muy barato','barato','justo','caro','muy caro']" :key="k" class="hrow">
                <span class="lab cap">{{ k }}</span>
                <span class="track"><span :style="{ width: pctN(r.precio.reaccion[k] || 0) + '%', background: priceColor[k] }"></span></span>
                <span class="val">{{ r.precio.reaccion[k] || 0 }}</span>
              </div>
            </section>
          </div>

          <section class="card" v-if="vw">
            <h2>Sensibilidad al precio (Van Westendorp, {{ vw.n }} respuestas)</h2>
            <div class="vwrap"><svg ref="svg" class="vw" role="img" aria-label="Curvas de Van Westendorp"></svg></div>
            <div class="vwlegend">
              <span><i style="background:#2f9e44"></i>Muy barato</span><span><i style="background:#94d82d"></i>Barato</span>
              <span><i style="background:#f08c00"></i>Caro</span><span><i style="background:#d6336c"></i>Muy caro</span>
            </div>
            <div class="vwnums">
              <div><small>Mínimo aceptable</small><b>{{ fmtP(vw.pmc, d.input) }}</b></div>
              <div><small>Óptimo</small><b>{{ fmtP(vw.opp, d.input) }}</b></div>
              <div><small>Indiferencia</small><b>{{ fmtP(vw.ipp, d.input) }}</b></div>
              <div><small>Máximo aceptable</small><b>{{ fmtP(vw.pme, d.input) }}</b></div>
            </div>
          </section>

          <div class="grid2" v-if="r.resumen">
            <section class="card">
              <h2>Principales objeciones</h2>
              <ol class="obj"><li v-for="o in (r.resumen.objeciones || [])" :key="o.tema"><b>{{ o.tema }}</b> <span class="muted">· {{ o.veces }} personas</span><br>{{ o.detalle }}</li></ol>
            </section>
            <section class="card">
              <h2>Qué los convencería</h2>
              <ul class="obj"><li v-for="a in (r.resumen.argumentos || [])" :key="a">{{ a }}</li></ul>
              <h2 style="margin-top:18px">Próximos pasos</h2>
              <ul class="obj"><li v-for="a in (r.resumen.recomendaciones || [])" :key="a">{{ a }}</li></ul>
            </section>
          </div>
        </template>

        <section class="card people-sec" v-if="d.respuestas.length">
          <h2>El panel ({{ d.respuestas.length }} entrevistas)</h2>
          <div class="people">
            <article v-for="(x, i) in d.respuestas" :key="i" class="p">
              <div class="ph"><b>{{ x.persona.nombre }}</b><span class="chip" :style="{ background: intentColor[x.intencion] }">{{ x.intencion }}/5</span></div>
              <p class="muted">{{ x.persona.edad }} años · {{ x.persona.ocupacion }} · {{ x.persona.comuna }} · {{ x.persona.gse }}</p>
              <p class="q">«{{ x.cita || x.primera_impresion }}»</p>
              <p class="muted">Precio: {{ x.reaccion_precio }}</p>
            </article>
          </div>
        </section>
      </template>
      <p v-else class="muted">Cargando…</p>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import service from '../api'
import { startWorld } from '../mundo/engine'
import '../mundo/mundo.css'

const props = defineProps({ id: String })
const router = useRouter()
const f = reactive({ producto: '', descripcion: '', precio: null, moneda: 'CLP', modalidad: 'unico', detalle_precio: '', publico: '', competencia: '', contexto: '', n: 30 })
const err = ref(''), sending = ref(false), lista = ref([])
const d = ref(null), loadErr = ref(''), svg = ref(null), stage = ref(null)
let timer = null

// ---- Mundo pixelado en vivo: las personas del panel entran y responden ----
let world = null, spoken = 0, queue = [], qTimer = null, replayAt = 0
const stanceOf = i => i >= 4 ? 'supportive' : i === 3 ? 'neutral' : 'opposing'
function syncWorld(first) {
  if (!d.value || !stage.value) return
  if (!world) { world = startWorld(stage.value, [], [], {}, { live: true, max: 80 }); spoken = 0; queue = [] }
  const ps = d.value.personas || [], rs = d.value.respuestas || []
  for (let i = world.count(); i < ps.length; i++) world.addAgent({ name: ps[i].nombre || 'Persona', stance: 'pending', bio: ps[i].perfil || '' })
  for (; spoken < rs.length; spoken++) queue.push(rs[spoken])
  if (!qTimer) qTimer = setInterval(talk, first && d.value.status === 'completed' ? 2200 : 1500)
}
function talk() {
  if (!world || !d.value) return
  if (!queue.length) {
    // estudio terminado: repetir las respuestas en loop para quien mire la pantalla
    if (d.value.status === 'completed' && (d.value.respuestas || []).length && Date.now() > replayAt) { queue = d.value.respuestas.slice(); replayAt = Date.now() + 4000 }
    return
  }
  const r = queue.shift(), ps = d.value.personas || []
  const idx = Math.max(0, ps.findIndex(p => p.nombre === (r.persona && r.persona.nombre)))
  world.say(idx, r.cita || r.primera_impresion || '', { stance: stanceOf(r.intencion), platform: idx % 2 ? 'R' : 'X', label: `${r.intencion}/5 · precio ${r.reaccion_precio || ''}` })
  if (!queue.length) replayAt = Date.now() + 6000
}
function stopWorld() { clearInterval(qTimer); qTimer = null; if (world) { world.destroy(); world = null } }

const r = computed(() => d.value && d.value.resultado)
const vw = computed(() => r.value && r.value.van_westendorp)
const segmentos = computed(() => {
  const sg = r.value && r.value.resumen && r.value.resumen.segmentos
  if (!sg) return ''
  if (typeof sg === 'string') return sg
  return Object.entries(sg).map(([k, v]) => k.replace(/_/g, ' ').replace(/^./, c => c.toUpperCase()) + ': ' + v).join(' · ')
})
const intentColor = { 5: '#2f9e44', 4: '#94d82d', 3: '#e0a106', 2: '#f08c00', 1: '#d6336c' }
const priceColor = { 'muy barato': '#2f9e44', barato: '#94d82d', justo: '#1c7ed6', caro: '#f08c00', 'muy caro': '#d6336c' }
const pctN = v => r.value && r.value.n ? (v / r.value.n * 100) : 0
const SUF = { unico: '', mensual: ' al mes', trimestral: ' cada 3 meses', semestral: ' cada 6 meses', anual: ' al año', uso: ' por uso', comision: '' }
const sufijo = m => SUF[m] || ''
// Precio con su modalidad (ej. "$15.000 al mes" o "8%")
function fmtP(v, inp) {
  if (!inp) return fmt(v)
  if (inp.modalidad === 'comision') return (v === null || v === undefined || isNaN(v)) ? '—' : Number(v).toLocaleString('es-CL', { maximumFractionDigits: 1 }) + '%'
  return fmt(v, inp.moneda) + sufijo(inp.modalidad)
}
function fmt(v, m) {
  if (v === null || v === undefined || isNaN(v)) return '—'
  const dec = m === 'CLP' ? 0 : 2
  const s = Number(v).toLocaleString('es-CL', { maximumFractionDigits: dec, minimumFractionDigits: dec === 0 ? 0 : 0 })
  return m === 'CLP' ? '$' + s : s + ' ' + m
}

function ejemplo() {
  Object.assign(f, {
    producto: 'Kombucha artesanal Cardo 500 ml',
    descripcion: 'Bebida fermentada de té, baja en azúcar, sabores maqui-jengibre y limón-menta, elaborada en Santiago con ingredientes chilenos. Botella de vidrio retornable.',
    precio: 3490, moneda: 'CLP',
    publico: 'Adultos de 25 a 45 años de Santiago oriente y centro que compran en almacenes gourmet, ferias y supermercados, interesados en vida sana.',
    competencia: 'Kombuchas de supermercado entre $1.990 y $2.990; jugos naturales; bebidas light.',
    contexto: '', n: 30
  })
}

async function crear() {
  err.value = ''; sending.value = true
  try {
    const res = await service.post('/api/estudio/create', { ...f })
    router.push('/estudio/' + res.data.id)
  } catch (e) { err.value = e.message || String(e) } finally { sending.value = false }
}

async function cargar() {
  try {
    const res = await service.get('/api/estudio/' + props.id)
    const first = !d.value
    d.value = res.data; loadErr.value = ''
    await nextTick(); syncWorld(first)
    if (d.value.status === 'running') timer = setTimeout(cargar, 2000)
    else { await nextTick(); dibujar() }
  } catch (e) { loadErr.value = 'No se pudo cargar el estudio: ' + (e.message || e) }
}

function dibujar() {
  const s = svg.value, v = vw.value
  if (!s || !v) return
  const W = s.clientWidth, H = s.clientHeight, L = 46, R = 12, T = 12, B = 30
  const x0 = v.x[0], x1 = v.x[v.x.length - 1]
  const X = x => L + (x - x0) / (x1 - x0 || 1) * (W - L - R), Y = y => T + (1 - y) * (H - T - B)
  const line = (ys, c) => `<polyline fill="none" stroke="${c}" stroke-width="2.5" points="${v.x.map((x, i) => X(x).toFixed(1) + ',' + Y(ys[i]).toFixed(1)).join(' ')}"/>`
  const narrow = W < 520
  let g = ''
  for (let k = 0; k <= 4; k++) { const y = Y(k / 4); g += `<line x1="${L}" x2="${W - R}" y1="${y}" y2="${y}" stroke="#ddd"/><text x="${L - 6}" y="${y + 4}" text-anchor="end" font-size="11" fill="#777">${k * 25}%</text>` }
  const ticks = narrow ? 3 : 6
  for (let k = 0; k <= ticks; k++) { const x = x0 + (x1 - x0) * k / ticks; g += `<text x="${X(x)}" y="${H - 8}" text-anchor="middle" font-size="11" fill="#777">${d.value.input.modalidad === 'comision' ? (Math.round(x * 10) / 10) + '%' : fmt(x, d.value.input.moneda)}</text>` }
  const band = (v.pmc && v.pme) ? `<rect x="${X(v.pmc)}" y="${T}" width="${Math.max(0, X(v.pme) - X(v.pmc))}" height="${H - T - B}" fill="#1c7ed6" opacity=".08"/>` : ''
  const sug = d.value.input.precio
  const sugL = (sug >= x0 && sug <= x1) ? `<line x1="${X(sug)}" x2="${X(sug)}" y1="${T}" y2="${H - B}" stroke="#10202b" stroke-dasharray="4 3"/><text x="${X(sug) + 4}" y="${T + 12}" font-size="11" fill="#10202b">tu precio</text>` : ''
  s.innerHTML = band + g + line(v.muy_barato, '#2f9e44') + line(v.barato, '#94d82d') + line(v.caro, '#f08c00') + line(v.muy_caro, '#d6336c') + sugL
}
let ro = null
watch(svg, el => { if (el && !ro) { ro = new ResizeObserver(dibujar); ro.observe(el) } })

async function cargarLista() { try { lista.value = (await service.get('/api/estudio/list')).data || [] } catch { lista.value = [] } }
onMounted(() => { if (props.id) cargar(); else cargarLista() })
watch(() => props.id, id => { clearTimeout(timer); stopWorld(); d.value = null; if (id) cargar(); else cargarLista() })
onBeforeUnmount(() => { clearTimeout(timer); stopWorld(); ro && ro.disconnect() })
</script>

<style scoped>
.est{min-height:100vh;background:#f6f6f3;color:#10202b;font:16px/1.55 Inter,system-ui,sans-serif}
.top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px 20px;padding:14px max(4vw,16px);background:#fff;border-bottom:1px solid #e5e5e5}
.brand{font:700 18px/1 'JetBrains Mono',monospace;letter-spacing:1px;cursor:pointer}
.links{display:flex;gap:18px;font-size:14px}.links a{color:#10202b}
.wrap{max-width:1200px;margin:auto;padding:28px max(4vw,16px) 48px;display:flex;flex-direction:column;gap:18px}
.head h1{font:600 clamp(28px,4vw,44px)/1.08 'Space Grotesk',Inter,sans-serif;margin:8px 0 10px;text-wrap:balance}
.head p{max-width:75ch;margin:0;color:#333}
.kicker{font:700 12px/1 'JetBrains Mono',monospace;color:#FF6B35;text-transform:uppercase;letter-spacing:1px}
.price{color:#FF6B35;white-space:nowrap}
.warn{background:#fff4e6;border-left:4px solid #f08c00;padding:10px 14px;font-size:14.5px}
.card{background:#fff;border:1px solid #e5e5e5;border-radius:10px;padding:18px}
.card h2{font:600 17px/1.2 'Space Grotesk',Inter,sans-serif;margin:0 0 12px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:18px}
.form{display:flex;flex-direction:column;gap:12px}
label{display:flex;flex-direction:column;gap:5px;font-weight:600;font-size:14px}
input,textarea,select{font:16px/1.4 Inter,sans-serif;padding:10px 12px;border:1px solid #ccc;border-radius:8px;background:#fff;color:#10202b;min-height:44px}
input[type=range]{padding:0;accent-color:#FF6B35}
input:focus,textarea:focus,select:focus{outline:2px solid #FF6B35;outline-offset:1px}
.row{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:12px}
.btns{grid-template-columns:auto auto;justify-content:start}
.opt{font-weight:400;color:#777}
.go{background:#10202b;color:#fff;border:0;border-radius:8px;padding:0 22px;min-height:48px;font:700 15px/1 Inter,sans-serif;cursor:pointer}
.go:hover{background:#FF6B35}.go:disabled{opacity:.5}
.ghost{background:none;border:1px solid #10202b;border-radius:8px;padding:0 16px;min-height:48px;cursor:pointer;font:600 14px Inter,sans-serif}
.hint,.muted{color:#6a737d;font-size:13.5px;margin:0}
.err{color:#c92a2a;font-weight:600}
.list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.list li{display:flex;flex-direction:column;border-bottom:1px solid #eee;padding-bottom:8px}
.list a{color:#10202b;font-weight:600}
.live.done{order:10}.people-sec{order:11}
.live{display:flex;flex-direction:column;gap:10px}.live-head{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline}.live-head h2{margin:0}
.legend2{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:#555}.legend2 i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.live .bar{height:8px;background:#eee;border-radius:6px;overflow:hidden}.live .bar span{display:block;height:100%;background:#FF6B35;transition:width .5s}
.prog .bar{height:10px;background:#eee;border-radius:6px;overflow:hidden}.prog .bar span{display:block;height:100%;background:#FF6B35;transition:width .5s}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:14px}
.kpi{display:flex;flex-direction:column;gap:6px}
.kpi b{font:700 clamp(26px,3.4vw,36px)/1 'Space Grotesk',Inter,sans-serif;white-space:nowrap}
.kpi span{font-size:14px;color:#444}.kpi small{color:#888}
.big{font-size:18px;margin:0 0 8px}
.hrow{display:grid;grid-template-columns:minmax(0,190px) minmax(0,1fr) 34px;gap:10px;align-items:center;margin:8px 0;font-size:14px}
.lab.cap{text-transform:capitalize}
.track{height:16px;background:#f1f1f1;border-radius:4px;overflow:hidden}.track span{display:block;height:100%;border-radius:4px}
.val{text-align:right;font-variant-numeric:tabular-nums;font-weight:700}
.vwrap{position:relative;height:320px}.vw{position:absolute;inset:0;width:100%;height:100%}
.vwlegend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:#555;margin-top:6px}
.vwlegend i{display:inline-block;width:12px;height:3px;margin-right:6px;vertical-align:middle}
.vwnums{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,140px),1fr));gap:10px;margin-top:14px}
.vwnums div{background:#f6f6f3;border-radius:8px;padding:10px}.vwnums small{display:block;color:#666}.vwnums b{font-size:20px;white-space:nowrap}
.obj{margin:0;padding-left:20px;display:flex;flex-direction:column;gap:8px;font-size:15px}
.people{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:12px}
.p{border:1px solid #eee;border-radius:8px;padding:12px}
.ph{display:flex;justify-content:space-between;gap:8px;align-items:center}
.chip{color:#fff;font-weight:700;font-size:13px;border-radius:12px;padding:2px 9px}
.p p{margin:4px 0 0}.q{font-style:italic;font-size:14.5px}
@media print{.top,.live,.noprint{display:none!important}.est{background:#fff}.card{break-inside:avoid;border-color:#ccc}.wrap{padding:0}}
@media(max-width:600px){.hrow{grid-template-columns:minmax(0,120px) minmax(0,1fr) 28px;font-size:13px}.vwrap{height:260px}}

.ayuda { display:block; font-size:12.5px; color:#5a6b78; margin-top:4px; line-height:1.45; font-weight:400; }
</style>
