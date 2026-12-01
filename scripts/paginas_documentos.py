#!/usr/bin/env python3
"""Genera una página HTML por documento público del Comité.

Uso: python3 scripts/paginas_documentos.py <carpeta_con_docx>

La carpeta debe tener los Word corregidos con el nombre <CÓDIGO>_v<versión>.docx
(o <CÓDIGO>.docx si no tiene versión), como en Dropbox
/tmp/hiusj_docs (copias con nombre <slug>.docx).
Escribe documentos/<código>.html, documentos/img/ y sitemap.xml.
Los Word no se copian al sitio.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITIO = 'https://piquina97.github.io/webceishhiusj/'
SIGLAS = ['CEISH', 'INVIMA', 'FUCS', 'BPC', 'ICH', 'CIOMS', 'SUSAR', 'EAS', 'REDCap', 'SIDI', 'RETHUS', 'IP', 'MI', 'OMS', 'DSUR', 'CRO', 'OIC', 'ADN', 'UNESCO']


def oracion(t):
    if t != t.upper():
        return t
    s = t.lower().capitalize()
    for g in SIGLAS:
        s = re.sub(r'\b' + g.lower() + r'\b', g, s, flags=re.I)
    return s


def limpiar(frag, codigo, imgdir):
    frag = re.sub(r'</?blockquote>', '', frag)
    frag = re.sub(r'</?mark>', '', frag)
    frag = re.sub(r'\s*CÓDIGO:\s*PR-XXXX-000\s*VERSIÓN:\s*1\.?', '', frag)
    frag = re.sub(r'\s*\((?:\s|<[^>]+>)*(?:COD\s|C[oó]digo\s)?pendiente(?:\s|<[^>]+>)*\)', '', frag, flags=re.I)
    frag = re.sub(r'(ANEXOS)\s*\(Si aplica\)', r'\1', frag)
    def lista_titulo(m):
        n = m.group(1) or '1'
        return '<p><strong>%s. %s</strong></p>' % (n, m.group(2).strip())
    frag = re.sub(r'<ol(?: start="(\d+)")?(?: type="1")?>\s*<li><p><strong>([^<]{2,80})</strong></p></li>\s*</ol>', lista_titulo, frag)
    frag = re.sub(r'<table>(?:(?!</table>).)*DISPOSITIVOS MEDICOS.*?</table>', '', frag, flags=re.S)
    frag = re.sub(r'<colgroup>.*?</colgroup>', '', frag, flags=re.S)

    def encabezado(m):
        txt = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        txt = re.sub(r'\s*\(si aplica\)', '', txt, flags=re.I).rstrip('.').replace(' — ', ': ')
        nivel = 'h3' if re.match(r'^\d+\.\d+', txt) else 'h2'
        m2 = re.match(r'^(\d+(?:\.\d+)?)\.?\s+(.*)$', txt, re.S)
        txt = (m2.group(1) + '. ' + oracion(m2.group(2))) if m2 else oracion(txt)
        return '<%s>%s</%s>' % (nivel, html.escape(txt, quote=False), nivel)

    frag = re.sub(r'<h[1-6][^>]*>\s*(?:<strong>)?(.*?)(?:</strong>)?\s*</h[1-6]>', encabezado, frag, flags=re.S)
    frag = re.sub(r'<p><strong>((?:\d+(?:\.\d+)?\.?\s+|FLUJOGRAMA)[^<]{2,120})</strong></p>', encabezado, frag)
    frag = re.sub(r'<p><strong>([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ .,/()]{3,80})</strong></p>', encabezado, frag)
    n = [0]

    def imagen(m):
        n[0] += 1
        src = m.group(1)
        dest = '%s-%d.png' % (codigo, n[0])
        shutil.copy(src, os.path.join(imgdir, dest))
        alt = re.search(r'alt="([^"]*)"', m.group(0))
        alt = (alt.group(1) if alt else 'Flujograma').replace(' — ', ': ')
        return '<img src="img/%s" alt="%s" loading="lazy">' % (dest, html.escape(oracion(alt)))

    frag = re.sub(r'<img\s+src="([^"]+)"[^>]*>', imagen, frag)
    frag = re.sub(r'\s(?:style|title)="[^"]*"', '', frag)
    frag = re.sub(r'<h2>\d+\. Flujograma</h2>\s*(?=<h2>)', '', frag)
    frag = frag.replace('<table>', '<div class="tabla"><table>').replace('</table>', '</table></div>')
    return frag


def descripcion(frag):
    m = re.search(r'</h2>\s*<p>(.*?)</p>', frag, re.S)
    t = re.sub(r'<[^>]+>', '', m.group(1) if m else '')
    t = ' '.join(t.split())
    return (t[:152].rsplit(' ', 1)[0] + '...') if len(t) > 155 else t


PLANTILLA = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{nombre} | CEISH-HIUSJ</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="../assets/sello-ceish-hiusj.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600;8..60,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/styles.css">
<script type="application/ld+json">{ld}</script>
</head>
<body class="doc">
<header class="top"><div class="contenedor">
 <a class="marca" href="../index.html"><img src="../assets/escudo-hiusj.png" alt="Hospital Infantil Universitario de San José"><span class="sep"></span><span><b>CEISH</b><small>HIUSJ</small></span></a>
 <nav class="menu doc-menu"><a href="../index.html#procedimientos">Guía de trámites</a><a href="../index.html#sometimiento">Sometimiento</a><a href="../index.html#escribanos">Contacto</a></nav>
</div></header>
<main class="contenedor documento">
 <p class="migas"><a href="../index.html#procedimientos">Documentos del Comité</a></p>
 <h1>{nombre}</h1>
 <p class="ficha">{codtxt}{ver} · Aprobó: Miembros del CEISH · Hospital Infantil Universitario de San José</p>
 <div class="cuerpo">
{cuerpo}
 </div>
 <p class="nota pie-doc">Versión vigente publicada por el Comité. Para consultas sobre este documento escriba a <a href="mailto:ceish@hospitalinfantildesanjose.org.co?subject={asunto}">ceish@hospitaldesanjose.org.co</a>.</p>
 <nav class="otros"><h2>Otros documentos</h2><ul>{otros}</ul></nav>
</main>
<footer id="contacto"><div class="contenedor"><div class="col"><b class="t">CEISH-HIUSJ</b><span>Carrera 52 No. 67A-71, Bogotá</span><a class="oro" href="mailto:ceish@hospitalinfantildesanjose.org.co">ceish@hospitalinfantildesanjose.org.co</a></div></div></footer>
</body>
</html>
'''


def main(carpeta):
    sitio = json.load(open(os.path.join(RAIZ, 'data/sitio.json'), encoding='utf8'))
    lista = sitio['documentos']['lista']
    out = os.path.join(RAIZ, 'documentos')
    imgdir = os.path.join(out, 'img')
    os.makedirs(imgdir, exist_ok=True)
    hechos = []
    for d in lista:
        nombre_docx = d['slug'] + '.docx'
        ruta = os.path.join(carpeta, nombre_docx)
        if not os.path.exists(ruta):
            print('falta', nombre_docx)
            continue
        tmp = tempfile.mkdtemp()
        frag = subprocess.run(['pandoc', ruta, '-t', 'html5', '--extract-media=' + tmp],
                              capture_output=True, text=True, check=True).stdout
        frag = limpiar(frag, d['slug'], imgdir)
        d['pagina'] = 'documentos/' + d['slug'] + '.html'
        hechos.append((d, frag))
    for d, frag in hechos:
        url = SITIO + d['pagina']
        ver = (' · Versión ' + d['version'] if d['version'] else '') + (' · ' + d['anio'] if d['anio'] else '')
        otros = ''.join('<li><a href="%s.html">%s</a></li>' % (o['slug'], html.escape((o['codigo'] + ' ' if o['codigo'] else '') + o['nombre']))
                        for o, _ in hechos if o is not d)
        ld = json.dumps({'@context': 'https://schema.org', '@type': 'DigitalDocument', 'name': d['nombre'],
                         'identifier': d['codigo'] or d['slug'], 'version': d['version'], 'inLanguage': 'es', 'url': url,
                         'publisher': {'@type': 'Organization', 'name': 'Comité de Ética en Investigación con Seres Humanos CEISH-HIUSJ'}},
                        ensure_ascii=False)
        pagina = PLANTILLA.format(codigo=d['codigo'], codtxt=('Código ' + d['codigo']) if d['codigo'] else 'Código en asignación por Calidad', nombre=html.escape(d['nombre']), desc=html.escape(descripcion(frag)),
                                  url=url, ld=ld, ver=ver, cuerpo=frag, otros=otros,
                                  asunto=('Consulta ' + (d['codigo'] or d['nombre'])).replace(' ', '%20'))
        open(os.path.join(RAIZ, d['pagina']), 'w', encoding='utf8').write(pagina)
        print('ok', d['pagina'])
    json.dump(sitio, open(os.path.join(RAIZ, 'data/sitio.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    urls = [SITIO, SITIO + 'en/'] + [SITIO + d['pagina'] for d, _ in hechos]
    open(os.path.join(RAIZ, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join('<url><loc>%s</loc></url>\n' % u for u in urls) + '</urlset>\n')
    open(os.path.join(RAIZ, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n' % SITIO)


if __name__ == '__main__':
    main(sys.argv[1])
