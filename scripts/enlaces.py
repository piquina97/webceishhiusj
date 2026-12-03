import re, sys, pathlib, json, urllib.parse
root = pathlib.Path(sys.argv[1]).resolve()
ext = {}; rotos = []
def existe(base, href):
    href = href.split('#')[0].split('?')[0]
    if not href: return True
    p = (base.parent / urllib.parse.unquote(href)).resolve()
    if href.endswith('/') or p.is_dir(): p = p / 'index.html'
    return p.exists()
for f in root.rglob('*.html'):
    if '/_fuentes/' in str(f) or '/.git/' in str(f): continue
    t = f.read_text(errors='ignore')
    for href in re.findall(r'(?:href|src)="([^"]+)"', t):
        if href.startswith(('mailto:', 'tel:', '#', 'data:', 'javascript:')): continue
        if href.startswith('http'):
            ext.setdefault(href, set()).add(str(f.relative_to(root)))
        elif not existe(f, href):
            rotos.append((str(f.relative_to(root)), href))
# urls inside json data
for j in root.glob('data/*.json'):
    for u in re.findall(r'"(https?://[^"]+)"', j.read_text()):
        ext.setdefault(u, set()).add(str(j.relative_to(root)))
    for u in re.findall(r'"enlace": "([^h"][^"]*)"', j.read_text()):
        if not existe(root/'novedades'/'index.html', '../'+u): rotos.append((str(j.relative_to(root)), u))
for js in root.glob('assets/*.js'):
    for u in re.findall(r"'(https?://[^']+)'", js.read_text()):
        ext.setdefault(u, set()).add(str(js.relative_to(root)))
print('INTERNOS ROTOS:', len(rotos))
for r in sorted(set(rotos))[:60]: print('  ', r)
json.dump(sorted(ext), open(sys.argv[2], 'w'), indent=0)
print('EXTERNOS:', len(ext))
