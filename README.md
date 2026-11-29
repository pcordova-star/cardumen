# Cardumen

**Simulación de escenarios con agentes de IA, en español y adaptada a Chile.**

Sube un documento (una noticia, un proyecto de ley, un informe, un plan de campaña), describe qué quieres anticipar y Cardumen crea un "mundo paralelo" con agentes de IA (cada uno con personalidad, memoria y forma de actuar) que discuten en dos redes sociales simuladas (una tipo X/Twitter y otra tipo Reddit). Al final entrega un informe con escenarios, y puedes conversar con cualquier agente o encuestarlos.

> Cardumen es una versión modificada de [MiroFish](https://github.com/666ghj/MiroFish) (© sus autores, licencia AGPL-3.0). Ver la sección **Licencia**.

---

## Qué cambia respecto de MiroFish

- Interfaz completa en **español** (es el idioma por defecto; también conserva inglés y chino).
- La IA trabaja, escribe los perfiles e informes en **español de Chile** y asume escenarios chilenos (instituciones, medios, comunas, pesos chilenos), salvo que el documento diga otra cosa.
- **Horarios de actividad chilenos** en la simulación (horas punta 20–23 h, madrugada 1–6 h).
- Personajes con países de **Latinoamérica** por defecto (antes: China).
- Configuración lista para **OpenRouter** (una sola clave, modelos baratos).
- **Marca propia** configurable en un solo archivo.

## Lo que necesitas

1. **Clave de un modelo de IA.** Recomendado: [OpenRouter](https://openrouter.ai) → crear cuenta → cargar saldo (US$10 alcanzan para muchas pruebas) → "Keys" → crear clave.
2. **Clave de Zep** (memoria de los agentes): [app.getzep.com](https://app.getzep.com) → cuenta gratis → API Key.
3. Un computador o servidor con **Docker** (la forma más fácil), o bien Python 3.11+ y Node.js 18+.

## En Windows: doble clic (recomendado)

1. Instala y abre **Docker Desktop** (gratis): https://www.docker.com/products/docker-desktop/
2. Haz doble clic en **`iniciar-cardumen.bat`**.
   - La primera vez te abrirá el archivo `.env` para que pegues tus claves y elijas una **contraseña** (`CARDUMEN_PASSWORD`).
   - La primera construcción tarda 15–30 minutos; las siguientes, segundos.
3. Se abre **http://localhost:5001** en tu navegador (usuario `cardumen` + tu contraseña).
4. En la ventana negra aparece un enlace **https://….trycloudflare.com**: ese es tu enlace público, gratis, para mostrarle Cardumen a un cliente desde cualquier lugar. Funciona mientras el computador esté encendido y esa ventana abierta; cambia cada vez que reinicias.
5. Para apagar todo: **`detener-cardumen.bat`**.

## Instalación rápida (con Docker, Mac/Linux)

```bash
# 1. Entra a la carpeta del proyecto
cd cardumen

# 2. Crea tu archivo de configuración y pega tus claves
cp .env.example .env
#    (abre .env con cualquier editor y completa LLM_API_KEY y ZEP_API_KEY)

# 3. Levanta todo
docker compose up -d --build
```

Abre **http://localhost:5001** en el navegador (interfaz y API en el mismo puerto).

## Instalación sin Docker

```bash
cp .env.example .env          # y completa tus claves
npm run setup:all             # instala dependencias (Node + Python con uv)
npm run dev                   # modo desarrollo: interfaz (3000) y API (5001)
```

Necesitas tener instalado [uv](https://docs.astral.sh/uv/) para la parte Python.

## Primer uso (recomendado)

1. Sube un documento corto (PDF, MD o TXT).
2. Escribe la pregunta, por ejemplo: *"¿Cómo reaccionarían los vecinos de Ñuñoa si el municipio anuncia el cierre de una calle para hacer un paseo peatonal?"*
3. En el paso 2, activa **"Personalizado"** y usa **10–20 rondas**: así la primera prueba es rápida y barata.
4. Revisa el informe y conversa con los agentes en el paso 5.

**Costos:** cada simulación consume tokens del modelo. Con modelos baratos (DeepSeek, Qwen) y pocas rondas, una prueba cuesta centavos de dólar. Con muchos agentes y rondas, o con modelos caros, puede costar decenas de dólares. Revisa tu consumo en el panel de OpenRouter.

**Buena práctica:** corre el mismo escenario al menos 3 veces (idealmente con modelos distintos) y quédate con las conclusiones que se repiten. Los resultados son **escenarios posibles, no predicciones seguras**.

## Cambiar la marca

- **Nombre y enlaces:** edita `frontend/src/brand.js` (nombre, enlace a tu código fuente).
- **Logo:** reemplaza `frontend/src/assets/logo/cardumen_logo.svg` e `frontend/public/icon.png`.
- **Textos:** están en `locales/es.json`.
- **Instrucción de idioma/contexto para la IA:** `locales/languages.json` → `es.llmInstruction`.

## Licencia (importante si lo vas a vender)

Este proyecto está bajo **GNU AGPL-3.0**, igual que MiroFish. En la práctica:

- **Puedes** usarlo comercialmente, modificarlo y cobrar por el servicio.
- **Debes** poner a disposición el **código fuente completo** de tu versión (con tus cambios) a cualquier persona que use el servicio, incluso si solo lo usan por internet. Por eso la interfaz tiene el enlace "Código fuente (AGPL)": apúntalo a tu repositorio público en `brand.js`.
- **Debes** mantener la licencia, los avisos de copyright y el crédito a MiroFish.
- **No puedes** usar el nombre ni el logo de MiroFish como marca propia.

Lo que vendes es el servicio: armar los escenarios, calibrarlos con datos chilenos e interpretar resultados. Este resumen no es asesoría legal; antes de lanzar comercialmente, conviene que lo revise un abogado.

Los cambios hechos sobre el original están listados en [`CAMBIOS.md`](CAMBIOS.md). La documentación original está en `docs-original/`.

## Créditos

- [MiroFish](https://github.com/666ghj/MiroFish), con apoyo de Shanda Group.
- Motor de simulación [OASIS](https://github.com/camel-ai/oasis) del equipo CAMEL-AI.
