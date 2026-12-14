# Cambios respecto de MiroFish

Este archivo cumple con la exigencia de la licencia AGPL-3.0 (sección 5a) de indicar que el trabajo fue modificado y cuándo.

**Proyecto original:** MiroFish — https://github.com/666ghj/MiroFish (AGPL-3.0)
**Versión modificada:** Cardumen — noviembre de 2026

## Modificaciones

- `locales/es.json`: nueva traducción completa de la interfaz al español.
- `locales/languages.json`: instrucción para la IA en español de Chile con contexto chileno.
- `frontend/src/i18n/index.js`, `frontend/index.html`, `backend/app/utils/locale.py`: español como idioma por defecto; la marca se toma de `brand.js`.
- `frontend/src/brand.js` (nuevo): nombre comercial, enlace al código fuente y crédito al original.
- `frontend/src/main.js`, `frontend/src/views/*.vue`: barra superior, logo y enlaces leen la marca desde `brand.js`; se agrega crédito visible a MiroFish.
- `frontend/src/assets/logo/cardumen_logo.svg` (nuevo): logo propio.
- `frontend/src/components/Step3Simulation.vue`, `Step4Report.vue`, `Step5Interaction.vue`: textos visibles que estaban en chino, traducidos.
- `backend/app/services/simulation_config_generator.py`: horarios de actividad adaptados a Chile.
- `backend/app/services/oasis_profile_generator.py`: países por defecto de Latinoamérica; país por defecto "Chile".
- `backend/app/services/report_agent.py`, `zep_tools.py`: ejemplos e instrucciones adaptados (X en vez de Weibo; citas en español).
- `backend/app/config.py`: mensajes de error de configuración en español.
- `.env.example`, `docker-compose.yml`, `package.json`, `README.md`: configuración y documentación en español; Docker construye desde el código local.
- `backend/scripts/run_parallel_simulation.py`, `run_twitter_simulation.py`, `run_reddit_simulation.py`: el reloj simulado parte a las 8:00 (configurable con `time_config.start_hour`) en vez de medianoche. Antes, las simulaciones cortas transcurrían de madrugada y ningún agente actuaba.
- `backend/app/__init__.py`: modo de un solo puerto (`SERVE_FRONTEND=1`) y protección con contraseña opcional (`CARDUMEN_PASSWORD`).
- `frontend/src/api/index.js`: en producción la interfaz usa el mismo origen para la API.
- `Dockerfile`, `docker-compose.yml`: imagen de producción en un solo puerto (5001).
- `iniciar-cardumen.bat`, `detener-cardumen.bat` (nuevos): inicio en Windows con enlace público gratuito vía Cloudflare Tunnel.
- `frontend/src/mundo/engine.js`, `frontend/src/views/MundoView.vue` (nuevos), `router/index.js`, `Step3Simulation.vue`, `Step4Report.vue`: **Vista Mundo**, repetición visual en pixel art de cualquier simulación (ruta `/mundo/<id>`), con botones de acceso desde la simulación y el informe.
- `frontend/src/components/LandingInfo.vue`, `frontend/src/mundo/demo.js`, `frontend/src/mundo/mundo.css` (nuevos), `Home.vue`, `locales/es.json`: portada ampliada con demo animada, casos de uso con ejemplos de un clic, qué entrega y límites; textos del inicio más realistas.
- `brand.js`, vistas y `App.vue`: firma "by Paulo Córdova" junto a la marca (configurable en `author`).
- `frontend/src/assets/logo/cardumen_logo.svg`: logo animado (el cardumen nada, colas que se mueven, burbujas).
- `backend/app/services/estudio_producto.py`, `backend/app/api/estudio.py` (nuevos), `frontend/src/views/EstudioView.vue` (nuevo), registro de rutas y enlaces: **Estudio de producto**, pre-test con panel de consumidores simulados (intención de compra, reacción al precio, Van Westendorp, objeciones).
- `LandingInfo.vue`: caso de uso "Clima laboral y gestión del cambio" con advertencia de datos personales.
- `estudio_producto.py`, `EstudioView.vue`: modalidad de pago (único, mensual, trimestral, semestral, anual, por uso, comisión %) y condiciones del precio; paneles para clientes empresa.
- `engine.js` (modo en vivo), `EstudioView.vue`: el Estudio de producto muestra la plaza pixelada en vivo mientras el panel responde (entran, esperan en gris y hablan con su respuesta).
- `MundoView.vue`, `Step3Simulation.vue`: Vista Mundo **en vivo** mientras la simulación social corre (botón "Ver en vivo").
- `docs/index.html` (nuevo): portada pública estática (para GitHub Pages) con la demo animada.
- `engine.js`: máximo de globos simultáneos.
- `Step3Simulation.vue`: tiempo restante estimado y botón "Detener y generar informe con lo simulado".
- `Step2EnvSetup.vue`, `es.json`: rondas personalizadas por defecto (20) con estimación realista de tiempo y costo según la cantidad de agentes.
- `Step2EnvSetup.vue`: explicación de qué es una ronda, equivalencia en tiempo simulado y atajos (Prueba rápida, Estándar, Profunda).
- `Step3Simulation.vue`: recargar la página del paso 3 ya NO reinicia una simulación en curso o terminada (antes borraba todo lo simulado).
- `Step3Simulation.vue`: el botón Generar informe se activa cuando ambas plataformas terminaron, aunque el proceso siga abierto.
- `Step4Report.vue`, `EstudioView.vue`: botones para guardar el informe como PDF y descargarlo en texto.

- **Instalación más liviana**: la imagen Docker ya no descarga los paquetes de tarjeta gráfica (NVIDIA/CUDA, varios GB). Se instala `torch` solo para CPU, porque la IA se usa por internet (OpenRouter). La instalación pasa de ~40 min a pocos minutos.
- **Inicio rápido**: `iniciar-cardumen.bat` ya no reconstruye todo cada vez; si Cardumen ya está instalado parte en segundos. Nuevo `actualizar-cardumen.bat` para instalar una versión nueva.
- **Doble inicio**: si la simulación ya estaba arrancando, el paso 3 retoma el seguimiento en vez de mostrar Error. Un inicio "pegado" (PC suspendido) se libera solo tras 2 minutos.
- **Ayudas en los formularios**: la pantalla de inicio explica qué documento subir (el mercado y los actores, no el brochure de la empresa) y qué pregunta escribir; el Estudio de producto explica cada campo, sobre todo el público objetivo.
