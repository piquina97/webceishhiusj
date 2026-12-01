"""Extrae trámites de las actas del CEISH-HIUSJ (texto plano) a data/tramites.csv.

Uso: python3 scripts/parse_actas.py actas/*.txt
Cada acta: los trámites son los "Comunicado de fecha ..." dentro de las secciones
5 (protocolos nuevos) y 6 (seguimiento); la sección 7 lista las revisiones expeditas.
Solo se guardan campos no identificables: acta, fecha de sesión, fecha de radicación,
tipo, origen (Industria/Académico), vía y concepto.
"""
import csv, re, sys, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CSV = RAIZ / 'data' / 'tramites.csv'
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
    with open(CSV, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['acta', 'fecha_acta', 'fecha_radicacion', 'tipo', 'origen', 'via', 'concepto'])
        w.writeheader(); w.writerows(filas)
    print(len(filas), 'trámites')


if __name__ == '__main__':
    main(sys.argv[1:])
