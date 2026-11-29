"""
Cardumen · Estudio de producto (pre-test con consumidores simulados)

Genera un panel de personas simuladas del público objetivo, les presenta el
producto y el precio, y agrega sus respuestas:
- intención de compra (escala de 5 puntos)
- reacción al precio sugerido
- medidor de sensibilidad al precio de Van Westendorp
- objeciones, argumentos que convencen y citas

Es un PRE-TEST exploratorio: las personas simuladas no reemplazan a
consumidores reales. Los resultados deben validarse con datos reales.
"""

import json
import os
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..config import Config
from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger

logger = get_logger('cardumen.estudio')

ESTUDIOS_DIR = os.path.join(Config.UPLOAD_FOLDER, 'estudios')
_lock = threading.Lock()

INTENT_LABELS = {
    1: 'Definitivamente no lo compraría',
    2: 'Probablemente no',
    3: 'Tal vez',
    4: 'Probablemente sí',
    5: 'Definitivamente lo compraría',
}

REALISMO = (
    "Responde como una persona real de Chile, no como un asistente. Sé honesto y concreto: considera tu "
    "presupuesto, tus hábitos y las alternativas que ya usas. No seas más entusiasta ni más negativo de lo que "
    "serías de verdad: hay productos que te tientan y otros que no te interesan."
)


MODALIDADES = {
    'unico': ('pago único', ''),
    'mensual': ('suscripción mensual', ' al mes'),
    'trimestral': ('plan trimestral (pago cada 3 meses)', ' cada 3 meses'),
    'semestral': ('plan semestral (pago cada 6 meses)', ' cada 6 meses'),
    'anual': ('suscripción anual', ' al año'),
    'uso': ('por uso o por servicio', ' por cada uso o servicio'),
    'comision': ('comisión por resultado', ' (porcentaje sobre el monto obtenido)'),
}


def _precio_txt(inp: Dict[str, Any], valor: Optional[float] = None) -> str:
    v = inp['precio'] if valor is None else valor
    nombre, sufijo = MODALIDADES.get(inp.get('modalidad', 'unico'), MODALIDADES['unico'])
    if inp.get('modalidad') == 'comision':
        return f"{v:g}%{sufijo}"
    return f"{v:,.0f} {inp['moneda']}{sufijo}".replace(',', '.')


def _path(estudio_id: str) -> str:
    return os.path.join(ESTUDIOS_DIR, f'{estudio_id}.json')


def _save(data: Dict[str, Any]) -> None:
    os.makedirs(ESTUDIOS_DIR, exist_ok=True)
    tmp = _path(data['id']) + '.tmp'
    with _lock:
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, _path(data['id']))


def get_estudio(estudio_id: str) -> Optional[Dict[str, Any]]:
    if not estudio_id.replace('_', '').isalnum():
        return None
    p = _path(estudio_id)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def list_estudios() -> List[Dict[str, Any]]:
    if not os.path.isdir(ESTUDIOS_DIR):
        return []
    out = []
    for name in os.listdir(ESTUDIOS_DIR):
        if name.endswith('.json'):
            try:
                with open(os.path.join(ESTUDIOS_DIR, name), encoding='utf-8') as f:
                    d = json.load(f)
                out.append({k: d.get(k) for k in ('id', 'created_at', 'status', 'progress')} | {
                    'producto': d.get('input', {}).get('producto'),
                    'precio': d.get('input', {}).get('precio'),
                    'moneda': d.get('input', {}).get('moneda'),
                    'modalidad': d.get('input', {}).get('modalidad', 'unico'),
                })
            except Exception:  # archivo a medio escribir o dañado
                continue
    return sorted(out, key=lambda x: x.get('created_at') or '', reverse=True)


def create_estudio(inp: Dict[str, Any]) -> Dict[str, Any]:
    producto = str(inp.get('producto') or '').strip()
    descripcion = str(inp.get('descripcion') or '').strip()
    publico = str(inp.get('publico') or '').strip()
    try:
        precio = float(inp.get('precio'))
    except (TypeError, ValueError):
        precio = 0
    if not producto or not descripcion or not publico or precio <= 0:
        raise ValueError('Faltan datos: producto, descripción, público objetivo y un precio mayor que cero.')
    n = max(10, min(80, int(inp.get('n') or 30)))
    data = {
        'id': 'est_' + uuid.uuid4().hex[:12],
        'created_at': datetime.now().isoformat(timespec='seconds'),
        'status': 'running',
        'progress': 0,
        'message': 'Creando el panel de personas…',
        'input': {
            'producto': producto[:200],
            'descripcion': descripcion[:4000],
            'precio': precio,
            'moneda': str(inp.get('moneda') or 'CLP')[:5],
            'modalidad': inp.get('modalidad') if inp.get('modalidad') in MODALIDADES else 'unico',
            'detalle_precio': str(inp.get('detalle_precio') or '')[:500],
            'publico': publico[:1500],
            'contexto': str(inp.get('contexto') or '')[:6000],
            'competencia': str(inp.get('competencia') or '')[:2000],
            'n': n,
        },
        'personas': [],
        'respuestas': [],
        'resultado': None,
        'error': None,
    }
    _save(data)
    threading.Thread(target=_run, args=(data,), daemon=True).start()
    return data


# ---------------------------------------------------------------- pasos

def _brief(inp: Dict[str, Any]) -> str:
    partes = [
        f"PRODUCTO: {inp['producto']}",
        f"DESCRIPCIÓN: {inp['descripcion']}",
        f"MODALIDAD DE PAGO: {MODALIDADES.get(inp.get('modalidad', 'unico'), MODALIDADES['unico'])[0]}",
        f"PRECIO SUGERIDO: {_precio_txt(inp)}",
    ]
    if inp.get('detalle_precio'):
        partes.append(f"CONDICIONES DEL PRECIO: {inp['detalle_precio']}")
    if inp.get('competencia'):
        partes.append(f"ALTERNATIVAS / COMPETENCIA: {inp['competencia']}")
    return '\n'.join(partes)


def _gen_personas(llm: LLMClient, inp: Dict[str, Any], cantidad: int, ya: int) -> List[Dict[str, Any]]:
    contexto = f"\nDATOS REALES DE LA ZONA O DEL MERCADO (úsalos para que el panel sea representativo):\n{inp['contexto']}" if inp.get('contexto') else ''
    msg = [
        {'role': 'system', 'content': 'Eres un experto en investigación de mercados en Chile que arma paneles de consumidores representativos.'},
        {'role': 'user', 'content': (
            f"Crea {cantidad} personas distintas y realistas que pertenezcan a este público objetivo:\n{inp['publico']}\n{contexto}\n\n"
            "Si el público son empresas u organizaciones, cada persona es quien decide la compra en una de ellas (dueño, gerente, "
            "encargado): describe en 'perfil' el tamaño y rubro de su empresa y su presupuesto. "
            "Requisitos: diversidad de edad, género, comuna, grupo socioeconómico chileno (ABC1, C2, C3, D, E) e ingresos "
            "coherentes con su perfil. Incluye personas entusiastas, indiferentes y escépticas, y algunas con presupuesto ajustado. "
            f"No repitas nombres de un panel anterior de {ya} personas.\n\n"
            'Devuelve JSON: {"personas":[{"nombre":"", "edad":0, "genero":"", "comuna":"", "gse":"", "ocupacion":"", '
            '"ingreso_mensual_clp":0, "perfil":"2 o 3 frases sobre su vida, hábitos de compra y actitud ante gastar"}]}'
        )},
    ]
    res = llm.chat_json(msg, temperature=0.9, max_tokens=4000, max_attempts=2)
    return [p for p in (res.get('personas') or []) if isinstance(p, dict) and p.get('nombre')][:cantidad]


def _entrevistar(llm: LLMClient, inp: Dict[str, Any], persona: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    quien = (f"Eres {persona.get('nombre')}, {persona.get('edad')} años, {persona.get('ocupacion')}, vives en "
             f"{persona.get('comuna')}, grupo {persona.get('gse')}, ingreso mensual aprox. {persona.get('ingreso_mensual_clp')} CLP. "
             f"{persona.get('perfil')}")
    msg = [
        {'role': 'system', 'content': quien + '\n' + REALISMO},
        {'role': 'user', 'content': (
            f"Te muestran este producto:\n{_brief(inp)}\n\n"
            "Responde en JSON, en español de Chile:\n"
            '{"primera_impresion":"1-2 frases", '
            '"intencion":1-5 (1=definitivamente no lo compraría, 2=probablemente no, 3=tal vez, 4=probablemente sí, 5=definitivamente sí), '
            '"reaccion_precio":"muy barato|barato|justo|caro|muy caro", '
            '"objeciones":["hasta 3 razones para no comprarlo"], '
            '"que_me_convenceria":"1 frase", '
            '"cita":"una frase textual tuya, natural, como la dirías"}\n'
        )},
    ]
    # Van Westendorp primero y SIN mostrar el precio sugerido (como en un estudio real, evita el anclaje)
    sin_precio = '\n'.join(l for l in _brief(inp).split('\n') if not l.startswith(('PRECIO SUGERIDO', 'CONDICIONES DEL PRECIO')))
    unidad = ('porcentajes de comisión (ej. 7.5 = 7,5%)' if inp.get('modalidad') == 'comision'
              else f"montos exactos en {inp['moneda']}{MODALIDADES.get(inp.get('modalidad', 'unico'), MODALIDADES['unico'])[1]}")
    vw_msg = [
        {'role': 'system', 'content': quien + '\n' + REALISMO},
        {'role': 'user', 'content': (
            f"Te muestran este producto (todavía no sabes su precio):\n{sin_precio}\n\n"
            f"Piensa en tu propio bolsillo y responde con {unidad} (no tienen que ser redondos). JSON: "
            '{"vw_muy_barato":precio tan bajo que dudarías de la calidad, "vw_barato":precio que te parece una buena oferta, '
            '"vw_caro":precio que te parece caro pero aún lo considerarías, "vw_muy_caro":precio en el que ya no lo comprarías}'
        )},
    ]
    try:
        v = llm.chat_json(vw_msg, temperature=0.9, max_tokens=300, max_attempts=2)
        r = llm.chat_json(msg, temperature=0.8, max_tokens=900, max_attempts=2)
    except Exception as e:  # una persona fallida no detiene el estudio
        logger.warning(f'Entrevista fallida: {e}')
        return None
    try:
        r['intencion'] = max(1, min(5, int(round(float(r.get('intencion', 3))))))
    except (TypeError, ValueError):
        r['intencion'] = 3
    try:
        vw = [float(v.get(k)) for k in ('vw_muy_barato', 'vw_barato', 'vw_caro', 'vw_muy_caro')]
        r['vw'] = sorted(vw) if all(x > 0 for x in vw) else None
    except (TypeError, ValueError, AttributeError):
        r['vw'] = None
    r['objeciones'] = [str(o) for o in (r.get('objeciones') or [])][:3]
    r['persona'] = persona
    return r


def _cruce(xs, a, b):
    """Primer precio donde la curva a (desc) corta a la curva b (asc)."""
    for i in range(1, len(xs)):
        d0, d1 = a[i - 1] - b[i - 1], a[i] - b[i]
        if d0 >= 0 >= d1 and d0 != d1:
            return xs[i - 1] + (xs[i] - xs[i - 1]) * d0 / (d0 - d1)
    return None


def _van_westendorp(resps: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    vws = [r['vw'] for r in resps if r.get('vw') and len(r['vw']) == 4]
    if len(vws) < 8:
        return None
    lo = min(v[0] for v in vws)
    hi = max(v[3] for v in vws)
    if hi <= lo:
        return None
    xs = [lo + (hi - lo) * i / 80 for i in range(81)]
    n = len(vws)
    muy_barato = [sum(v[0] >= x for v in vws) / n for x in xs]   # desc
    barato = [sum(v[1] >= x for v in vws) / n for x in xs]       # desc
    caro = [sum(v[2] <= x for v in vws) / n for x in xs]         # asc
    muy_caro = [sum(v[3] <= x for v in vws) / n for x in xs]     # asc
    no_barato = [1 - y for y in barato]                           # asc
    no_caro = [1 - y for y in caro]                               # desc
    return {
        'n': n,
        'x': [round(x, 2) for x in xs],
        'muy_barato': muy_barato, 'barato': barato, 'caro': caro, 'muy_caro': muy_caro,
        'pmc': _cruce(xs, muy_barato, no_barato),   # precio mínimo aceptable
        'opp': _cruce(xs, muy_barato, muy_caro),    # precio óptimo
        'ipp': _cruce(xs, barato, caro),            # precio de indiferencia
        'pme': _cruce(xs, no_caro, muy_caro),       # precio máximo aceptable
    }


def _resumen(llm: LLMClient, inp: Dict[str, Any], resps: List[Dict[str, Any]]) -> Dict[str, Any]:
    lineas = []
    for r in resps:
        p = r['persona']
        lineas.append(f"- {p.get('edad')} años, {p.get('gse')}, {p.get('comuna')}: intención {r['intencion']}/5, precio '{r.get('reaccion_precio')}'. "
                      f"Objeciones: {'; '.join(r['objeciones'])}. Lo convencería: {r.get('que_me_convenceria')}")
    msg = [
        {'role': 'system', 'content': 'Eres analista senior de investigación de mercados en Chile. Escribes claro, breve y sin exagerar.'},
        {'role': 'user', 'content': (
            f"{_brief(inp)}\nPúblico objetivo: {inp['publico']}\n\nRespuestas de un panel SIMULADO de {len(resps)} personas:\n" + '\n'.join(lineas) +
            "\n\nDevuelve JSON en español de Chile: "
            '{"conclusion":"2-3 frases con el hallazgo principal", '
            '"objeciones":[{"tema":"", "veces":0, "detalle":""}] (las 5 más repetidas, agrupadas por tema, veces = cuántas personas), '
            '"argumentos":["3 argumentos o cambios que más convencerían"], '
            '"segmentos":"un texto de 1-2 frases: qué perfiles se muestran más y menos interesados", '
            '"recomendaciones":["3 a 5 próximos pasos concretos, incluyendo qué validar con consumidores reales"]}'
        )},
    ]
    try:
        return llm.chat_json(msg, temperature=0.3, max_tokens=2500, max_attempts=2)
    except Exception as e:
        logger.warning(f'Resumen fallido: {e}')
        return {}


def _run(data: Dict[str, Any]) -> None:
    inp = data['input']
    try:
        llm = LLMClient()
        # 1) panel
        personas: List[Dict[str, Any]] = []
        intentos = 0
        while len(personas) < inp['n'] and intentos < inp['n'] // 5 + 4:
            intentos += 1
            personas += _gen_personas(llm, inp, min(10, inp['n'] - len(personas)), len(personas))
            data['personas'] = personas
            data['progress'] = int(20 * len(personas) / inp['n'])
            data['message'] = f'Panel: {len(personas)} de {inp["n"]} personas creadas'
            _save(data)
        if len(personas) < 5:
            raise RuntimeError('No se pudo crear el panel de personas. Revisa la clave del modelo de IA.')
        # 2) entrevistas en paralelo
        data['message'] = 'Entrevistando al panel…'
        _save(data)
        resps: List[Dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=6) as ex:
            for r in ex.map(lambda p: _entrevistar(llm, inp, p), personas):
                if r:
                    resps.append(r)
                    data['respuestas'] = resps
                    data['progress'] = 20 + int(65 * len(resps) / len(personas))
                    data['message'] = f'Entrevistas: {len(resps)} de {len(personas)}'
                    if len(resps) % 3 == 0:
                        _save(data)
        if not resps:
            raise RuntimeError('Ninguna entrevista entregó respuestas válidas.')
        # 3) agregados
        data['message'] = 'Analizando resultados…'
        data['progress'] = 88
        _save(data)
        dist = {k: sum(1 for r in resps if r['intencion'] == k) for k in range(1, 6)}
        reac = {k: sum(1 for r in resps if str(r.get('reaccion_precio', '')).lower() == k) for k in ('muy barato', 'barato', 'justo', 'caro', 'muy caro')}
        n = len(resps)
        data['resultado'] = {
            'n': n,
            'intencion': {'dist': dist, 'labels': INTENT_LABELS,
                          'top2': round((dist[4] + dist[5]) / n * 100, 1),
                          'top1': round(dist[5] / n * 100, 1),
                          'promedio': round(sum(r['intencion'] for r in resps) / n, 2)},
            'precio': {'reaccion': reac,
                       'caro_pct': round((reac['caro'] + reac['muy caro']) / n * 100, 1)},
            'van_westendorp': _van_westendorp(resps),
            'resumen': _resumen(llm, inp, resps),
        }
        data['status'] = 'completed'
        data['progress'] = 100
        data['message'] = 'Estudio listo'
        _save(data)
    except Exception as e:
        logger.error(f'Estudio {data["id"]} falló: {e}')
        data['status'] = 'failed'
        data['error'] = str(e)[:500]
        data['message'] = 'El estudio falló'
        _save(data)
