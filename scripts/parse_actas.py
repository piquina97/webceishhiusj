"""Extrae trámites de las actas del CEISH-HIUSJ (texto plano) a un CSV aparte, para cotejar fechas.

Uso: python3 scripts/parse_actas.py actas/*.txt            (escribe /tmp/tramites_actas.csv)
     SALIDA=otra/ruta.csv python3 scripts/parse_actas.py actas/*.txt
Desde diciembre de 2026 data/tramites.csv sale de las cartas (scripts/parse_cartas.py) y lleva la
clave de estudio; este script nunca lo escribe, porque lo reemplazaría entero.
Cada acta: los trámites son los "Comunicado de fecha ..." dentro de las secciones
5 (protocolos nuevos) y 6 (seguimiento); la sección 7 lista las revisiones expeditas.
Solo se guardan campos no identificables: acta, fecha de sesión, fecha de radicación,
tipo, origen (Industria/Académico), vía y concepto.
"""
import csv, os, re, sys, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CSV = pathlib.Path(os.environ.get('SALIDA', '/tmp/tramites_actas.csv'))
if CSV.resolve() == (RAIZ / 'data' / 'tramites.csv').resolve():
    sys.exit('parse_actas.py no escribe data/tramites.csv: ese archivo sale de las cartas (parse_cartas.py).')
MESES = {m: i for i, m in enumerate(['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
                                     'septiembre', 'octubre', 'noviembre', 'diciembre'], 1)}
FECHA = r'(\d{1,2})\s+(?:de\s+)?([a-záéíóú]+)\s+del?\s+(\d{4})'


def iso(d, m, a):
    m = MESES.get(m.lower())
    return f'{int(a):04d}-{m:02d}-{int(d):02d}' if m else ''


def tipo_de(h):
    h = h.upper()
    for clave, t in [('SUSAR', 'SUSAR'), ('EVENTO', 'Evento adverso'), ('SAE', 'Evento adverso'), ('ENMIENDA', 'Enmienda'),
                     ('DESVIACI', 'Desviación'), ('HOJA', 'Hoja de vida'), ('BPC', 'Hoja de vida'), ('PERSONAL', 'Hoja de vida'),
                     ('CIERRE', 'Cierre'), ('RENOVACIÓN ANUAL', 'Renovación anual'), ('INFORME', 'Informe'),
                     ('REAPROBACI', 'Renovación anual'), ('PÓLIZA', 'Póliza'), ('POLIZA', 'Póliza'),
                     ('CONSENTIMIENTO', 'Consentimiento'), ('MANUAL', 'Manual del investigador'),
                     ('SOMETIMIENTO', 'Sometimiento inicial'), ('AJUSTES', 'Ajustes a sometimiento')]:
        if clave in h:
            return t
    return 'Otros'


# Vocabulario común con el CEISH HSJ-FUCS (scripts/indicadores.py es el mismo en ambos sitios)
COMUN = {'SUSAR': 'Evento adverso / SUSAR', 'Evento adverso': 'Evento adverso / SUSAR', 'Sometimiento inicial': 'Sometimiento / alcance inicial',
         'Ajustes a sometimiento': 'Sometimiento / alcance inicial', 'Hoja de vida': 'Hoja de vida / equipo', 'Renovación anual': 'Informe anual',
         'Informe': 'Informe anual', 'Consentimiento': 'Consentimiento informado'}
# Fecha de las cartas de cada sesión: la fecha de la carta cuando se conoce; si no, la del paquete "CARTAS PARA FIRMA".
CARTAS = {1: '2026-02-04', 2: '2026-02-25', 3: '2026-03-16', 4: '2026-03-27', 5: '2026-04-28', 6: '2026-05-08', 7: '2026-05-26',
          8: '2026-06-10', 9: '2026-06-19', 10: '2026-07-06', 11: '2026-07-23', 12: '2026-08-12', 13: '2026-08-26', 14: '2026-09-08',
          15: '2026-09-21', 16: '2026-10-07', 17: '2026-10-19', 18: '2026-11-11', 19: '2026-11-23'}


def decision(c):
    c = c.lower()
    if 'no aprob' in c or 'no se aprueba' in c:
        return 'No aprueba'
    if 'aprob' in c or 'aprueba' in c:
        return 'Aprueba'
    if 'enterad' in c:
        return 'Se entera'
    return ''


def extraer(ruta):
    t = pathlib.Path(ruta).read_text(encoding='utf-8', errors='ignore')
    acta = re.search(r'(\d+)\.txt$', str(ruta))
    f = re.search(r'd[ií]a\s+' + FECHA, t, re.I)
    fecha = iso(*f.groups()) if f else ''
    filas = []
    # secciones
    i5 = re.search(r'^\s*5\.?\s+PROTOCOLO', t, re.M | re.I)
    i7 = re.search(r'^\s*7\.?\s+REVISIONES EXPEDITAS', t, re.M | re.I)
    i8 = re.search(r'^\s*8\.?\s+VARIOS', t, re.M | re.I)
    cuerpo = t[i5.start() if i5 else 0:i7.start() if i7 else len(t)]
    padre, sub = '', ''
    for linea in re.split(r'\n(?=\s*\d+\.\d+(?:\.\d+)?\.?\s)', cuerpo):
        m = re.match(r'\s*(\d+)\.(\d+)(?:\.(\d+))?\.?\s+(.*)', linea)
        if not m:
            continue
        if m.group(3) is None:
            padre = m.group(4)
            continue
        sub = m.group(4).split('\n')[0]
        industria = bool(re.search(r'PATROCINADOR|CÓDIGO DEL PROTOCOLO|CODIGO DEL PROTOCOLO', padre, re.I))
        for c in re.finditer(r'[Cc]omunica(?:do|ción) (?:de fecha|del?)\s+(\d{1,2})\s+(?:de\s+)?([a-záéíóú]+)(?:\s+del?\s+(\d{4}))?(.{0,1500}?)(?=[Cc]omunica(?:do|ción) (?:de fecha|del?)\s+\d|$)', linea, re.S):
            d_, m_, a_ = c.groups()[:3]
            if not a_ and fecha:
                a_ = fecha[:4] if MESES.get(m_.lower(), 0) <= int(fecha[5:7]) else str(int(fecha[:4]) - 1)
            rad = iso(d_, m_, a_ or '2026')
            if re.search(r'no serio', c.group(4)[:400], re.I):
                continue  # los eventos no serios no cuentan en los indicadores
            con = re.search(r'Concepto del Comit[ée]:\s*([^\n]*)', c.group(4))
            filas.append({'acta': acta.group(1) if acta else '', 'fecha_acta': fecha, 'fecha_radicacion': rad,
                          'tipo': tipo_de(sub), 'origen': 'Industria' if industria else 'Académico',
                          'via': 'Plenaria', 'concepto': (con.group(1).strip()[:40] if con else '')})
    if i7:
        exp = t[i7.end():i8.start() if i8 else len(t)]
        n = len(re.findall(r'\bID\s*\d{4,6}', exp))
        for _ in range(n):
            filas.append({'acta': acta.group(1) if acta else '', 'fecha_acta': fecha, 'fecha_radicacion': '',
                          'tipo': 'Sometimiento inicial', 'origen': 'Académico', 'via': 'Expedita', 'concepto': 'Aprobado'})
    return filas


def main(rutas):
    filas = []
    for r in sorted(rutas):
        filas += extraer(r)
    salida = []
    for i, f in enumerate(filas, 1):
        n = int(f['acta'])
        salida.append({'carta': 'A%02d-%03d' % (n, i), 'fecha_carta': CARTAS.get(n, ''), 'via': f['via'],
                       'tipo': COMUN.get(f['tipo'], f['tipo']), 'decision': decision(f['concepto']), 'fecha_acta': f['fecha_acta'],
                       'fecha_radicacion': f['fecha_radicacion'], 'origen': f['origen']})
    with open(CSV, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['carta', 'fecha_carta', 'via', 'tipo', 'decision', 'fecha_acta', 'fecha_radicacion', 'origen'])
        w.writeheader(); w.writerows(salida)
    print(len(filas), 'trámites en', CSV)


if __name__ == '__main__':
    main(sys.argv[1:])
