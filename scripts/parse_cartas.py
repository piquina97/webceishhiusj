"""Extrae trámites de los documentos "CARTAS PARA FIRMA..." del CEISH y los agrega a data/tramites.csv.

Uso:  python3 scripts/parse_cartas.py texto1.txt [texto2.txt ...]

Cada archivo es el texto plano de un documento de cartas (puede contener muchas cartas).
Solo se guardan campos no identificables: número de carta, fechas, vía, tipo, decisión y origen.
Nunca se guardan títulos, investigadores, patrocinadores ni códigos de protocolo.
"""
import csv, hashlib, re, sys, pathlib, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CSV = RAIZ / 'data' / 'tramites.csv'
CAMPOS = ['carta', 'fecha_carta', 'via', 'tipo', 'decision', 'fecha_acta', 'fecha_radicacion', 'origen', 'estudio']
MESES = {m: i for i, m in enumerate(['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
                                     'septiembre', 'octubre', 'noviembre', 'diciembre'], 1)}
FECHA = r'(\d{1,2})\s+de\s+([a-záéíóú]+)\s+del?\s+(\d{4})'


def iso(d, m, a):
    m = MESES.get(m.lower())
    return f'{int(a):04d}-{m:02d}-{int(d):02d}' if m else ''


def clave_estudio(ref):
    """Clave anónima del estudio (hash corto) para seguir su historia sin publicar título ni código.
    Se toma de las primeras ocho palabras del título, sin el prefijo "PROTOCOLO <código>", porque las
    cartas no siempre repiten el código o el número SIDI."""
    r = unicodedata.normalize('NFKD', ref.upper()).encode('ascii', 'ignore').decode()
    r = re.sub(r'^PROTOCOLO\s+[A-Z0-9-]+\s*:?\s*', '', r)
    r = re.sub(r'^(?:REGISTRO|ESTUDIO)\s*:\s*', '', r)
    palabras = re.findall(r'[A-Z0-9]+', r)
    base = ' '.join(palabras[:8])
    return hashlib.sha1(base.encode()).hexdigest()[:10] if base else ''


def tipo_de(ref):
    r = ref.upper()
    reglas = [('REAPROBACI', 'Informe anual'), ('SUSAR', 'Evento adverso / SUSAR'), ('EVENTO ADVERSO', 'Evento adverso / SUSAR'), ('EVENTOS ADVERSOS', 'Evento adverso / SUSAR'),
              ('CERTIFICACIÓN', 'Certificación / no requiere aval'),
              ('ENMIENDA', 'Enmienda'), ('DESVIACI', 'Desviación'), ('HOJA DE VIDA', 'Hoja de vida / equipo'),
              ('HOJAS DE VIDA', 'Hoja de vida / equipo'), ('CIERRE', 'Cierre'), ('RENOVACI', 'Informe anual'),
              ('INFORME ANUAL', 'Informe anual'), ('CONSENTIMIENTO', 'Consentimiento informado'),
              ('PÓLIZA', 'Póliza'), ('MANUAL DEL INVESTIGADOR', 'Manual del investigador'),
              ('MATERIAL', 'Material para paciente'), ('APROBACIÓN DE INICIO', 'Sometimiento / alcance inicial'),
              ('NO APROBACIÓN', 'Sometimiento / alcance inicial'), ('REVISIÓN EXPEDITA', 'Sometimiento / alcance inicial'),
              ('SOLICITUD DE AJUSTES', 'Sometimiento / alcance inicial'),
              # redacción de las cartas del HIUSJ
              ('INFORME SEMESTRAL', 'Evento adverso / SUSAR'), ('ACTUALIZACIÓN DE SEGURIDAD', 'Evento adverso / SUSAR'),
              ('BUENAS PRÁCTICAS CLÍNICAS (BPC)', 'Hoja de vida / equipo'), ('AUSENCIA', 'Hoja de vida / equipo'),
              ('RESULTADOS FINALES', 'Cierre'), ('INFORME DEL ESTUDIO', 'Cierre'),
              ('INICIO DEL ESTUDIO', 'Sometimiento / alcance inicial'), ('APROBÓ LA PARTICIPACIÓN', 'Sometimiento / alcance inicial'),
              ('APRUEBA EL ESTUDIO', 'Sometimiento / alcance inicial'), ('APRUEBA EL PROYECTO', 'Sometimiento / alcance inicial'),
              ('AJUSTES SOLICITADOS', 'Sometimiento / alcance inicial'), ('AJUSTES PRESENTADOS', 'Sometimiento / alcance inicial'),
              ('REPORTE DE CASO', 'Sometimiento / alcance inicial')]
    for clave, tipo in reglas:
        if clave in r:
            return tipo
    return 'Otros'


def extraer(texto):
    partes = re.split(r'\(CEISH\)\s*(\d{1,4}[A-Za-z]?-\d{4})', texto)
    salida = []
    for i in range(1, len(partes) - 1, 2):
        num, cuerpo = partes[i], partes[i + 1]
        previo = partes[i - 1][-200:]
        f = re.findall(r'Bogotá,?\s+' + FECHA, previo, re.I)
        fecha_carta = iso(*f[-1]) if f else ''
        ref_m = re.search(r'REF\.?:(.*?)(?:Respetad[oa]s?|Señor|Estimad)', cuerpo, re.S | re.I)
        ref = ' '.join(ref_m.group(1).split()) if ref_m else ''
        # Párrafo de la decisión: evita el texto fijo de obligaciones del investigador (que menciona cierres, enmiendas, etc.)
        dm = re.search(r'(Consignando.*?|la persona delegada realiz.*?)(?=Obligaciones del investigador|Dando cumplimiento|Atentamente|$)', cuerpo, re.S | re.I)
        dec_txt = dm.group(1) if dm else cuerpo[:2500]
        up = (ref + ' ' + dec_txt).upper()
        via = 'Expedita' if re.search(r'REVISI[OÓ]N EXPEDITA|PERSONA DELEGADA', dec_txt.upper()) else 'Plenaria'
        tipo = 'Sometimiento / alcance inicial' if via == 'Expedita' else tipo_de(dec_txt[:450])
        if tipo == 'Otros':
            tipo = tipo_de(ref)
        D = dec_txt.upper()
        if 'NO APROB' in D or 'NO APRUEBA' in D or 'NO SE APRUEBA' in D:
            dec = 'No aprueba'
        elif 'APRUEBA' in D or 'APROBÓ' in D:
            dec = 'Aprueba'
        elif 'ENTERA' in D:
            dec = 'Se entera'
        else:
            dec = ''
        if re.search(r'PATROCINADOR|CÓDIGO DEL PROTOCOLO|CÓDIGO DEL ESTUDIO|\bCRO\b', ref.upper()):
            origen = 'Industria'
        else:
            origen = 'Académico'
        actas = re.findall(r'(?:deliberaciones en (?:el )?|ratifica en\s+(?:el )?)acta\s+(?:N[o°.]*\s*)?\d+\s+(?:de la sesión \d+\s+)?del?\s+' + FECHA, cuerpo, re.I)
        actas = actas or [g for g in re.findall(r'acta\s+(?:N[o°.]*\s*)?\d+\s+(?:de la sesión \d+\s+)?del?\s+' + FECHA, cuerpo, re.I) if int(g[2]) >= 2026]
        a = actas[0] if actas else None
        r = re.search(r'comunicaci[oó]n\s+(?:de fecha\s+)?del?\s+' + FECHA, cuerpo, re.I)
        if re.search(r'RENUNCIA|PASANT[IÍ]A|SE PERMITE RECORDAR|PR[OÓ]XIMAS SESIONES', dec_txt[:600], re.I):
            continue  # comunicaciones administrativas, no son trámites
        if tipo == 'Evento adverso / SUSAR' and re.search(r'no serio', dec_txt, re.I):
            continue
        salida.append({'carta': num, 'fecha_carta': fecha_carta, 'via': via, 'tipo': tipo,
                       'decision': dec, 'fecha_acta': iso(*a) if a else '',
                       'fecha_radicacion': iso(*r.groups()) if r else '', 'origen': origen, 'estudio': clave_estudio(ref)})
    return salida


def main(rutas):
    filas = list(csv.DictReader(open(CSV, encoding='utf-8'))) if CSV.exists() else []
    vistas = {f['carta'] for f in filas}
    nuevas = []
    for ruta in rutas:
        for t in extraer(pathlib.Path(ruta).read_text(encoding='utf-8', errors='ignore')):
            if t['carta'] not in vistas and t['fecha_carta']:
                vistas.add(t['carta'])
                nuevas.append(t)
    filas += nuevas
    filas.sort(key=lambda f: (f['fecha_carta'], f['carta']))
    with open(CSV, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows({k: f.get(k, '') for k in CAMPOS} for f in filas)
    print(f'{len(nuevas)} trámites nuevos; total {len(filas)}')


if __name__ == '__main__':
    main(sys.argv[1:])
