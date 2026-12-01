#!/usr/bin/env python3
"""Pone la cabecera, el menú y el pie del sitio en las páginas de documentos
y regenera sitemap.xml y robots.txt. Lo llama paginas_documentos.py al final;
también se puede correr solo: python3 scripts/marco.py"""
import glob, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITIO = 'https://piquina97.github.io/webceishhiusj/'


def main():
    ref = open(os.path.join(RAIZ, 'documentos/index.html'), encoding='utf8').read()
    cab = re.search(r'<header class="top">.*?</header>', ref, re.S).group(0)
    pie = ref[ref.index('<div class="logos">'):ref.index('</footer>') + 9]
    for f in sorted(glob.glob(os.path.join(RAIZ, 'documentos/*.html'))):
        if f.endswith('index.html'):
            continue
        h = open(f, encoding='utf8').read()
        h = h.replace('<html lang="es">', '<html lang="es" data-base="../" data-pbase="../">')
        h = re.sub(r'<header class="top">.*?</header>', lambda m: cab, h, count=1, flags=re.S)
        h = re.sub(r'(<div class="logos">.*?)?<footer id="contacto">.*?</footer>', lambda m: pie, h, count=1, flags=re.S)
        h = re.sub(r'<footer id="contacto">.*?</body>', lambda m: pie + '\n</body>', h, count=1, flags=re.S) if '</footer>' not in h else h
        h = re.sub(r'href="\.\./index\.html#procedimientos"', 'href="./"', h)
        if 'class="banda"' not in h:
            m = re.search(r'<main class="contenedor documento">\s*(<p class="migas">.*?</p>)\s*(<h1>.*?</h1>)\s*(<p class="ficha">.*?</p>)', h, re.S)
            if m:
                h = h[:m.start()] + '<div class="banda"><div class="contenedor">%s%s%s</div></div>\n<main class="contenedor documento">' % m.groups() + h[m.end():]
        h = re.sub(r'assets/(styles\.css|app\.js)(\?v=\d+)?"', lambda m: 'assets/%s%s"' % (m.group(1), re.search(r'assets/styles\.css(\?v=\d+)?"', ref).group(1) or ''), h)
        if 'assets/app.js' not in h:
            h = h.replace('</body>', '<script src="../assets/app.js"></script>\n</body>')
        open(f, 'w', encoding='utf8').write(h)
    paginas = []
    for f in glob.glob(os.path.join(RAIZ, '**/*.html'), recursive=True):
        r = os.path.relpath(f, RAIZ).replace(os.sep, '/')
        if r.startswith(('scripts/', '.git')):
            continue
        paginas.append(re.sub(r'(^|/)index\.html$', r'\1', r))
    orden = lambda u: (u.startswith('en/'), u.count('/') if not u.startswith('documentos/') else 9, u)
    urls = [SITIO + u for u in sorted(paginas, key=orden)]
    open(os.path.join(RAIZ, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join('<url><loc>%s</loc></url>\n' % u for u in urls) + '</urlset>\n')
    open(os.path.join(RAIZ, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n' % SITIO)


if __name__ == '__main__':
    main()
