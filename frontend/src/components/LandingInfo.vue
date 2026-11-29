<template>
  <div class="landing">
    <!-- Demo en vivo -->
    <section class="demo">
      <div class="demo-text">
        <span class="kicker">Así se ve una simulación</span>
        <h2>Una sociedad en miniatura que reacciona a tu decisión</h2>
        <p>
          {{ $brand.name }} lee tus documentos (una noticia, un proyecto, un plan de campaña),
          crea personas y organizaciones con personalidad y memoria, y las deja conversar en redes
          sociales simuladas. Tú miras cómo se forma la opinión, quién lidera, qué preocupa y qué convence.
        </p>
        <p class="small">
          Repetición real de una simulación de prueba: la Municipalidad anuncia un paseo peatonal en Ñuñoa
          (caso ficticio). Los monitos grises son decorativos.
        </p>
        <button class="cta" @click="$emit('go-start')">Crear mi simulación ↓</button>
      </div>
      <div class="mstage" ref="stage">
        <canvas aria-label="Demostración animada de una simulación"></canvas>
        <div class="ov"></div>
        <div class="hud">{{ clock }}</div>
      </div>
    </section>

    <!-- Casos de uso -->
    <section class="block">
      <h2>¿Para qué sirve?</h2>
      <p class="lead">Para ensayar una decisión antes de tomarla, sin riesgo y en horas, no en semanas.</p>
      <div class="cases">
        <article v-for="c in cases" :key="c.t" class="case">
          <div class="ico" aria-hidden="true">{{ c.i }}</div>
          <h3>{{ c.t }}</h3>
          <p>{{ c.d }}</p>
          <p class="q">«{{ c.q }}»</p>
          <button class="use" @click="$emit('use-example', c.q)">Usar este ejemplo →</button>
        </article>
      </div>
    </section>

    <!-- Estudio de producto -->
    <section class="block prod">
      <div>
        <span class="kicker">Nuevo · Estudio de producto</span>
        <h2>¿Lo comprarían? ¿A ese precio?</h2>
        <p class="lead">Describe tu producto, tu precio y tu público. Un panel de consumidores simulados te responde con intención de compra, sensibilidad al precio (Van Westendorp), objeciones y argumentos. Ideal como pre-test antes de invertir en una encuesta real.</p>
        <button class="cta" @click="$router.push('/estudio')">Probar un producto →</button>
      </div>
    </section>

    <!-- Qué entrega -->
    <section class="block alt">
      <h2>Qué obtienes de cada simulación</h2>
      <div class="gets">
        <div v-for="g in gets" :key="g.t" class="get">
          <b>{{ g.t }}</b>
          <span>{{ g.d }}</span>
        </div>
      </div>
    </section>

    <!-- Honestidad -->
    <section class="block">
      <div class="honest">
        <h2>Escenarios, no profecías</h2>
        <p>
          {{ $brand.name }} no adivina el futuro: muestra cómo <em>podría</em> reaccionar un grupo de personas
          según la información que le entregas. Úsalo para explorar escenarios, detectar riesgos y preparar
          mensajes. Para decisiones importantes, complementa con datos reales (encuestas, entrevistas, focus groups).
          Mientras más completo y local sea tu material, más útiles son los resultados.
        </p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { startWorld } from '../mundo/engine'
import { DEMO_AGENTS, DEMO_EVENTS } from '../mundo/demo'
import '../mundo/mundo.css'

defineEmits(['use-example', 'go-start'])

const cases = [
  { i: '🏛️', t: 'Municipios y servicios públicos', d: 'Prueba cómo reaccionarán los vecinos a una obra, una ordenanza o un cambio de servicio antes de anunciarlo.', q: '¿Cómo reaccionarían los vecinos si el municipio anuncia el cobro de estacionamientos en el centro? ¿Qué grupos se opondrían y qué medidas reducirían el rechazo?' },
  { i: '🛍️', t: 'Marcas y retail', d: 'Anticipa la reacción a un lanzamiento, un alza de precios o una campaña publicitaria.', q: '¿Cómo reaccionarían los clientes en redes si una cadena de supermercados sube 8% los precios y lanza un programa de fidelización? ¿Qué críticas aparecerían primero?' },
  { i: '🚨', t: 'Comunicación de crisis', d: 'Ensaya distintas respuestas a una polémica y compara cuál calma más y cuál empeora.', q: 'Una empresa sanitaria tiene un corte de agua de 48 horas en tres comunas. ¿Cómo evoluciona la indignación en redes y qué comunicado la reduce más?' },
  { i: '🏗️', t: 'Proyectos e inmobiliarias', d: 'Identifica a tiempo a los actores, los miedos y los argumentos de una comunidad frente a un proyecto.', q: '¿Cómo reaccionaría la comunidad de un barrio residencial ante la construcción de un edificio de 20 pisos? ¿Qué argumentos usarían vecinos, comercio local y la inmobiliaria?' },
  { i: '👷', t: 'Clima laboral y gestión del cambio', d: 'Ensaya cómo reaccionarán los equipos a un cambio de turnos, beneficios o estructura, y qué forma de comunicarlo genera menos tensión. Usa perfiles anónimos y agregados: nunca datos personales de trabajadores.', q: 'Una planta de 300 trabajadores pasará de turnos 4x4 a 5x2 para cubrir más demanda. ¿Cómo reaccionarían operarios, jefaturas y el sindicato, qué preocupaciones aparecerían y qué forma de comunicarlo genera menos rechazo?' },
  { i: '🤝', t: 'Gremios, fundaciones y ONG', d: 'Mide qué mensaje de una campaña de bien público gana más apoyo y quiénes pueden ser aliados.', q: '¿Qué mensaje lograría más apoyo para una campaña de reciclaje obligatorio en edificios: el ahorro económico, el cuidado ambiental o la multa por no cumplir?' },
  { i: '🎓', t: 'Educación e investigación', d: 'Explora dinámicas sociales, enseña con casos y genera hipótesis para luego validarlas en terreno.', q: '¿Cómo se difunde un rumor falso sobre una vacuna en un grupo de apoderados de un colegio, y qué tipo de desmentido funciona mejor?' }
]

const gets = [
  { t: 'Informe de escenarios', d: 'Qué pasó, quiénes lideraron la conversación, qué preocupó y qué recomendaciones surgen.' },
  { t: 'Mapa de actores', d: 'Grafo con las personas, organizaciones y relaciones extraídas de tus documentos.' },
  { t: 'Entrevistas a los agentes', d: 'Pregúntale directamente a cualquier "persona" simulada por qué piensa lo que piensa.' },
  { t: 'Encuesta al mundo simulado', d: 'Lanza una pregunta a todos los agentes y recibe sus respuestas en segundos.' },
  { t: 'Vista Mundo', d: 'Repetición animada para mostrar los resultados en una reunión.' }
]

const stage = ref(null), clock = ref('')
let world = null, again = null
onMounted(() => {
  if (!stage.value) return
  world = startWorld(stage.value, DEMO_AGENTS, DEMO_EVENTS, {
    onTick: (c, p, playing, ended) => {
      clock.value = c
      // al terminar, vuelve a empezar sola después de una pausa
      if (ended && !playing && !again) again = setTimeout(() => { again = null; world && world.toggle() }, 3000)
    }
  })
  world.setSpeed(2); world.toggle()
})
onBeforeUnmount(() => { clearTimeout(again); if (world) { world.destroy(); world = null } })
</script>

<style scoped>
.landing{--sea:#0B3C5D;--acc:#FF6B35;color:#10202b;font-family:Inter,system-ui,sans-serif}
.demo{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:32px;align-items:center;padding:56px 0 40px;border-top:1px solid #e5e5e5}
.kicker{font:700 12px/1 'JetBrains Mono',monospace;color:var(--acc);text-transform:uppercase;letter-spacing:1px}
h2{font:600 clamp(26px,3vw,38px)/1.1 'Space Grotesk',sans-serif;margin:10px 0 14px;text-wrap:balance}
.demo-text p{font-size:17px;line-height:1.6;color:#333;margin:0 0 12px}
.demo-text .small{font-size:13px;color:#777}
.cta{margin-top:8px;font:700 15px/1 'Space Grotesk',sans-serif;background:#000;color:#fff;border:0;padding:16px 22px;cursor:pointer;min-height:48px}
.cta:hover{background:var(--acc)}
.block{padding:48px 0;border-top:1px solid #e5e5e5}
.block.alt{background:#f6f6f3;box-shadow:0 0 0 100vmax #f6f6f3;clip-path:inset(0 -100vmax)}
.lead{font-size:18px;color:#444;margin:0 0 24px}
.cases{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:16px}
.case{border:1px solid #e2e2e2;padding:20px;display:flex;flex-direction:column;gap:8px;background:#fff}
.ico{font-size:26px}
.case h3{font:600 18px/1.2 'Space Grotesk',sans-serif;margin:4px 0 0}
.case p{margin:0;font-size:15px;color:#444;line-height:1.5}
.case .q{font-style:italic;color:#666;font-size:14px;flex:1}
.use{align-self:flex-start;font:700 13px/1 'JetBrains Mono',monospace;background:none;border:1px solid #000;padding:12px 14px;cursor:pointer;min-height:44px}
.use:hover{background:#000;color:#fff}
.gets{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:20px}
.get{display:flex;flex-direction:column;gap:6px;border-left:3px solid var(--acc);padding-left:14px}
.get b{font:600 17px/1.2 'Space Grotesk',sans-serif}
.get span{font-size:14.5px;color:#555;line-height:1.5}
.prod .lead{max-width:760px}
.honest{max-width:820px}
.honest p{font-size:17px;line-height:1.65;color:#333}
@media(max-width:900px){.demo{grid-template-columns:minmax(0,1fr)}}
</style>
