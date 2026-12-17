import re, json, pathlib, sys, html
repo = pathlib.Path(sys.argv[1]); correo = sys.argv[2]
R = repo
data = json.loads((R/'data/educacion.json').read_text())
pub = [a for a in data['articulos'] if a.get('publicado')]
pub.sort(key=lambda a: a['fecha'], reverse=True)
MES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
MON = ['January','February','March','April','May','June','July','August','September','October','November','December']
def fes(f): y,m,d = f.split('-'); return f'{int(d)} de {MES[int(m)-1]} de {y}'
def fen(f): y,m,d = f.split('-'); return f'{MON[int(m)-1]} {int(d)}, {y}'
def mail(es): 
    s = 'Propuesta para educación continua' if es else 'Continuing education proposal'
    return 'mailto:' + correo + '?subject=' + s.replace(' ','%20')
def propon(es):
    return ('<div class="propon"><p><b>¿Tiene un tema o un escrito para publicar?</b> Proponga temas de ética en investigación o envíenos un texto corto; el Comité lo revisa antes de publicarlo.</p><a class="btn btn-azul" href="'+mail(1)+'">Proponer un tema o un escrito</a></div>') if es else \
           ('<div class="propon"><p><b>Do you have a topic or a piece to publish?</b> Suggest research ethics topics or send us a short text; the Committee reviews it before publishing.</p><a class="btn btn-azul" href="'+mail(0)+'">Suggest a topic or a piece</a></div>')
def tarjetas(pre, es):
    return ''.join('<a href="'+pre+a['slug']+'/"><span>'+(fes(a['fecha']) if es else fen(a['fecha'])+(' · in Spanish'))+'</span><h3>'+html.escape(a['titulo'])+'</h3><p>'+html.escape(a['resumen'])+'</p></a>' for a in pub)
_v = re.search(r'styles\.css\?v=(\d+)', (R/'comite/index.html').read_text()).group(1)
def ver(t): return re.sub(r'styles\.css\?v=\d+', 'styles.css?v='+_v, t)

# article pages (Spanish), from the depth-2 checklist page
tpl = (R/'someter/lista/index.html').read_text()
for a in pub:
    t = tpl
    t = re.sub(r'<title>[^<]*·', '<title>'+html.escape(a['titulo'])+' ·', t)
    t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1)+html.escape(a['resumen']), t)
    t = re.sub(r'(<link [^>]*?)/someter/lista/"', lambda m: m.group(1)+'/educacion/'+a['slug']+'/"', t)
    t = re.sub(r'(class="idioma" href=")[^"]*"', r'\1../../en/educacion/"', t)
    t = re.sub(r'<link rel="alternate"[^>]*>\n?', '', t)
    cuerpo = pathlib.Path(a['fuente']).read_text()
    banda = ('<div class="banda"><div class="contenedor"><p class="migas"><a href="../../novedades/">Noticias</a> / <a href="../">Educación continua</a></p><div class="antetitulo">Educación continua · '+fes(a['fecha'])+'</div><h1>'+html.escape(a['titulo'])+'</h1></div></div>\n'
             '<section class="seccion"><div class="contenedor">\n'+cuerpo+'\n'+propon(1)+'\n<p style="font-weight:600;margin-top:28px"><a href="../">Ver todos los temas de educación continua</a></p>\n</div></section>')
    t = re.sub(r'<div class="banda">.*?</section>', lambda m: banda, t, count=1, flags=re.S)
    t = re.sub(r'\n<script src="[^"]*lista\.js[^"]*"></script>', '', t)
    t = re.sub(r'<a href="\.\./\.\./someter/" aria-current="page">', '<a href="../../someter/">', t)
    d = R/'educacion'/a['slug']; d.mkdir(parents=True, exist_ok=True)
    (d/'index.html').write_text(ver(t))

# list pages
for es, src, out in ((1, 'novedades/index.html', 'educacion/index.html'), (0, 'en/novedades/index.html', 'en/educacion/index.html')):
    t = (R/src).read_text()
    t = re.sub(r'<title>[^<]*·', '<title>'+('Educación continua' if es else 'Continuing education')+' ·', t)
    t = re.sub(r'(<link [^>]*?)/novedades/"', r'\1/educacion/"', t)
    t = re.sub(r'(class="idioma" href="[^"]*)novedades/"', r'\1educacion/"', t)
    pre = '' if es else '../../educacion/'
    intro = ('Cada quince días, un tema actual de ética en investigación explicado en corto, con una infografía para llevar. Contenido elaborado con inteligencia artificial y revisado por Pablo Vásquez Hoyos, Presidente del Comité.' if es else
             'Every two weeks, a current research ethics topic explained briefly, with a take-away infographic. Content drafted with artificial intelligence and reviewed by Pablo Vásquez Hoyos, Chair of the Committee. Articles are published in Spanish.')
    cursos = ('<h2 style="font-size:26px;margin:40px 0 6px">'+('Cursos gratuitos recomendados' if es else 'Recommended free courses')+'</h2><p style="color:var(--gris);margin-bottom:14px">'+('Virtuales, sin costo y útiles para investigadores y miembros de comités.' if es else 'Online, free and useful for investigators and committee members.')+'</p><div class="edu-lista">'
      '<a href="https://aulavirtual.invima.gov.co/" target="_blank" rel="noopener"><span>INVIMA</span><h3>'+('Buenas Prácticas Clínicas: regulación y ética en investigación clínica en Colombia' if es else 'Good Clinical Practice: regulation and ethics in clinical research in Colombia')+'</h3><p>'+('Curso y diplomado virtuales y gratuitos, con once módulos sobre ética, procesos regulatorios, calidad, seguridad del paciente, datos y cierre de estudios. El diplomado tiene aval académico de la Universidad del Norte. Su certificado sirve como soporte de BPC en la hoja de vida al someter al Comité.' if es else 'Free online course and diploma, with eleven modules on ethics, regulation, quality, patient safety, data and study close-out. The diploma is backed by Universidad del Norte. Its certificate is accepted as GCP evidence in CVs submitted to the Committee.')+'</p></a>'
      '<a href="https://www.paho.org/es/noticias/16-9-2026-ops-lanza-curso-virtual-sobre-fiscalizacion-regulatoria-ensayos-clinicos" target="_blank" rel="noopener"><span>'+('OPS' if es else 'PAHO')+'</span><h3>'+('Fiscalización regulatoria de los ensayos clínicos' if es else 'Regulatory oversight of clinical trials')+'</h3><p>'+('Ocho módulos de autoaprendizaje, unas 32 horas, sobre buenas prácticas clínicas, riesgos, seguridad y supervisión ética, con certificado de la OPS.' if es else 'Eight self-paced modules, about 32 hours, on good clinical practice, risk, safety and ethical oversight, with a PAHO certificate.')+'</p></a></div>')
    cuerpo = ('<div class="banda"><div class="contenedor"><div class="antetitulo">'+('Formación' if es else 'Training')+'</div><h1>'+('Educación continua' if es else 'Continuing education')+'</h1></div></div>\n'
              '<section class="seccion"><div class="contenedor">\n <p style="max-width:760px;font-size:17px;margin-bottom:24px">'+intro+'</p>\n <div class="edu-lista">'+tarjetas(pre, es)+'</div>\n '+cursos+'\n '+propon(es)+'\n</div></section>')
    t = re.sub(r'<div class="banda">.*?</section>', lambda m: cuerpo, t, count=1, flags=re.S)
    t = re.sub(r'\n<script src="[^"]*app\.js[^"]*"></script>', lambda m: m.group(0), t)
    (R/out).parent.mkdir(parents=True, exist_ok=True)
    (R/out).write_text(ver(t))

# news pages and home: static education block between markers
def bloque(es, pre):
    return ('<!--edu--><div class="edu-nov"><div class="etiqueta">'+('Educación continua' if es else 'Continuing education')+'</div><div class="edu-lista">'+tarjetas(pre, es)+'</div><p style="margin-top:12px;font-weight:600"><a href="'+pre+'">'+('Ver todos los temas' if es else 'All topics')+'</a> · <a href="'+mail(es)+'">'+('Proponer un tema o un escrito' if es else 'Suggest a topic or a piece')+'</a></p></div><!--/edu-->')
for es, f, pre in ((1,'novedades/index.html','../educacion/'),(0,'en/novedades/index.html','../../educacion/')):
    p = R/f; t = p.read_text()
    b = bloque(es, pre).replace('href="../../educacion/">All topics','href="../educacion/">All topics')
    if '<!--edu-->' in t: t = re.sub(r'<!--edu-->.*?<!--/edu-->', lambda m: b, t, flags=re.S)
    else: t = t.replace('<section id="novedades" class="seccion">\n <div class="contenedor">\n', '<section id="novedades" class="seccion">\n <div class="contenedor">\n  '+b+'\n', 1)
    assert '<!--edu-->' in t, f
    p.write_text(ver(t))
for es, f, pre in ((1,'index.html','educacion/'),(0,'en/index.html','../educacion/')):
    p = R/f; t = p.read_text()
    a = pub[0]
    card = ('<!--edu--><a class="nov-tarjeta" href="'+pre+a['slug']+'/"><span class="etiqueta">'+('Educación continua · ' + fes(a['fecha']) if es else 'Continuing education · '+fen(a['fecha']))+'</span><h3>'+html.escape(a['titulo'])+'</h3><p>'+html.escape(a['resumen'])+'</p></a><!--/edu-->')
    if '<!--edu-->' in t: t = re.sub(r'<!--edu-->.*?<!--/edu-->', lambda m: card, t, flags=re.S)
    else: t = t.replace('<div class="nov-portada" id="nov-portada"></div>', '<div class="nov-portada">'+card+'<div id="nov-portada" style="display:contents"></div></div>', 1)
    assert '<!--edu-->' in t, f
    p.write_text(ver(t))
print(R, len(pub))
