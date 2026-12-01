"""Calcula data/indicadores.json a partir de data/tramites.csv.

Uso: python3 scripts/indicadores.py
El mismo script se usa en los sitios del CEISH HSJ-FUCS y del CEISH-HIUSJ, para que los
indicadores sean los mismos en ambos comités. Están pensados para tres lectores:
- investigadores y patrocinadores: cuánto tarda el Comité (oportunidad);
- auditores (INVIMA, BPC): protección de los participantes y seguimiento;
- el propio Comité: funcionamiento y decisiones.
"""
import csv, json, pathlib, statistics
from datetime import date

RAIZ = pathlib.Path(__file__).resolve().parent.parent
META = 30  # días, de la radicación a la carta
filas = list(csv.DictReader(open(RAIZ / 'data' / 'tramites.csv', encoding='utf-8')))
corte = max(f['fecha_carta'] for f in filas if f['fecha_carta'])
anio_corte = int(corte[:4])
SEG = 'Evento adverso / SUSAR'
# Sesiones conocidas por año (de las actas o de sitio.json → gestion); si no hay, se cuentan las fechas de acta con 3 o más trámites.
try:
    SESIONES = {a['anio']: a['sesiones'] for a in json.load(open(RAIZ / 'data' / 'sitio.json', encoding='utf-8')).get('gestion', {}).get('anios', [])}
except Exception:
    SESIONES = {}
NUEVO = 'Sometimiento / alcance inicial'
SEGUIMIENTO = ('Informe anual', 'Enmienda', 'Desviación', 'Cierre')


def dias(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def mediana(xs):
    return round(statistics.median(xs)) if xs else None


def pct(n, d):
    return round(100 * n / d) if d else None


def medible(f):
    # Entre oct-2022 y dic-2023 las cartas del HSJ se fechaban con el día de la sesión: no miden el envío real.
    return not ('2022-10' <= f['fecha_carta'][:7] <= '2023-12')


def bloque(R):
    rad = [dias(f['fecha_radicacion'], f['fecha_acta']) for f in R if f['fecha_radicacion'] and f['fecha_acta']]
    rad = [x for x in rad if 0 <= x < 300]
    car = [dias(f['fecha_acta'], f['fecha_carta']) for f in R if f['fecha_acta'] and f['fecha_carta'] and medible(f)]
    car = [x for x in car if 0 <= x < 120]
    tot = [dias(f['fecha_radicacion'], f['fecha_carta']) for f in R if f['fecha_radicacion'] and f['fecha_carta'] and medible(f)]
    tot = [x for x in tot if 0 <= x < 400]
    seg = [dias(f['fecha_radicacion'], f['fecha_acta']) for f in R if f['tipo'] == SEG and f['fecha_radicacion'] and f['fecha_acta']]
    seg = [x for x in seg if 0 <= x < 300]
    plen = [f for f in R if f['via'] == 'Plenaria']
    return {
        'tramites': len(R),
        'expedita_pct': pct(sum(f['via'] == 'Expedita' for f in R), len(R)),
        'nuevos': sum(f['tipo'] == NUEVO for f in R),
        'seguridad': sum(f['tipo'] == SEG for f in R),
        'seguimiento': sum(f['tipo'] in SEGUIMIENTO for f in R),
        'otros': sum(f['tipo'] not in (NUEVO, SEG) + SEGUIMIENTO for f in R),
        'med_rad_acta': mediana(rad), 'n_rad_acta': len(rad),
        'med_acta_carta': mediana(car) if len(car) >= 0.3 * len(R) else None, 'n_acta_carta': len(car),
        'med_total': mediana(tot) if len(tot) >= 0.3 * len(R) else None,
        'pct_meta': pct(sum(x <= META for x in tot), len(tot)) if len(tot) >= 0.3 * len(R) else None,
        'med_seguridad': mediana(seg),
        'pct_aprueba': pct(sum(f['decision'] == 'Aprueba' for f in plen if f['tipo'] == NUEVO),
                           sum(f['decision'] in ('Aprueba', 'No aprueba') for f in plen if f['tipo'] == NUEVO)),
    }


def resumen(anio):
    R = [f for f in filas if f['fecha_carta'].startswith(str(anio))]
    if not R:
        return None
    s = bloque(R)
    s.update({
        'anio': anio,
        'mes_corte': corte[5:7] if anio == anio_corte else '12',
        'sesiones': SESIONES.get(str(anio)) or sum(1 for a, n in __import__('collections').Counter(f['fecha_acta'] for f in R if f['fecha_acta'].startswith(str(anio))).items() if n >= 3),
        'industria': sum(f['origen'] == 'Industria' for f in R),
        'academico': sum(f['origen'] == 'Académico' for f in R),
        'industria_det': bloque([f for f in R if f['origen'] == 'Industria']),
        'academico_det': bloque([f for f in R if f['origen'] == 'Académico']),
    })
    return s


anios = sorted({int(f['fecha_carta'][:4]) for f in filas if f['fecha_carta'] and int(f['fecha_carta'][:4]) >= 2022})
serie = [x for x in (resumen(a) for a in anios) if x]
completo = anio_corte if corte[5:] >= '12-15' else anio_corte - 1
salida = {'corte': corte, 'anio_parcial': anio_corte if completo != anio_corte else None, 'serie': serie, 'meta_dias': META}
(RAIZ / 'data' / 'indicadores.json').write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding='utf-8')
for s in serie:
    print(s['anio'], {k: s[k] for k in ('tramites', 'sesiones', 'med_rad_acta', 'med_acta_carta', 'pct_meta', 'med_seguridad', 'pct_aprueba', 'expedita_pct')})
