"""Abre cada enlace externo del sitio y escribe un informe.

Uso:  python3 scripts/verificar_externos.py <lista.json> <informe.json>

<lista.json> es la salida de scripts/enlaces.py. Corre en GitHub Actions (tiene internet),
así la tarea semanal no depende de permisos para leer páginas web.
Estados: ok, muerto (404/410, error de DNS o conexión), dudoso (403/429/5xx o tiempo agotado:
puede ser un sitio que bloquea robots), excepcion (no se revisa).
"""
import json, sys, time, urllib.request, urllib.error, ssl, socket, datetime

EXCEPCIONES = ('fonts.googleapis.com', 'fonts.gstatic.com', 'piquina97.github.io',
               'redcap.fucsalud.edu.co', 'renata.zoom.us', 'claude.ai/',
               'javeriana.edu.co/isp/')
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/124.0 Safari/537.36')


def abrir(url, metodo):
    req = urllib.request.Request(url, method=metodo, headers={
        'User-Agent': UA, 'Accept': '*/*', 'Accept-Language': 'es-CO,es;q=0.9,en;q=0.8'})
    with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()) as r:
        return r.status, r.geturl()


def revisar(url):
    if any(e in url for e in EXCEPCIONES):
        return {'estado': 'excepcion'}
    ultimo = None
    for intento in range(2):
        for metodo in ('HEAD', 'GET'):
            try:
                codigo, final = abrir(url, metodo)
                return {'estado': 'ok', 'codigo': codigo, 'final': final}
            except urllib.error.HTTPError as e:
                ultimo = {'codigo': e.code}
                if e.code in (404, 410) and metodo == 'GET':
                    return {'estado': 'muerto', 'codigo': e.code}
            except (urllib.error.URLError, socket.timeout, ConnectionError, ssl.SSLError) as e:
                ultimo = {'error': str(getattr(e, 'reason', e))[:120]}
        time.sleep(5)
    if 'error' in ultimo and any(s in ultimo['error'] for s in ('Name or service', 'nodename', 'getaddrinfo')):
        return {'estado': 'muerto', **ultimo}
    return {'estado': 'dudoso', **ultimo}


def main(lista, salida):
    urls = json.load(open(lista))
    res = {u: revisar(u) for u in urls}
    resumen = {}
    for r in res.values():
        resumen[r['estado']] = resumen.get(r['estado'], 0) + 1
    informe = {'fecha': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
               'resumen': resumen, 'enlaces': res}
    json.dump(informe, open(salida, 'w'), ensure_ascii=False, indent=1)
    print(resumen)
    for u, r in res.items():
        if r['estado'] in ('muerto', 'dudoso'):
            print(r['estado'].upper(), u, r.get('codigo', r.get('error', '')))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
