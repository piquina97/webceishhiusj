(function () {
  var EN = document.documentElement.lang === 'en', B = document.documentElement.getAttribute('data-base') || '', P = document.documentElement.getAttribute('data-pbase') || '';
  var L = EN ? {
    meses: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    mesesC: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    actualizado: 'Updated: ', fuente: 'Source: ', plazo: 'Timeline.', enviar: 'What to send', revisa: 'What the Committee reviews',
    procedimiento: 'Procedure (Spanish): ', leer: 'Read (Spanish)', solicitar: 'Request', tarifas: 'Fees ', escribir: 'Write',
    cal: 'Meeting calendar ', calNota: function (n, h) { return n + ' regular meetings, on Thursdays, twice a month' + (h ? ' at ' + h : '') + '.'; },
    proxima: 'Next', acta: 'Mtg ', sinSesion: 'No meeting', a: ' to ', parcialDe: ' partial, ',
    barras: 'Includes initial submissions, amendments, renewals, adverse events and all other items answered by letter.',
    tiempos: function (a) { return 'Response time ' + a + ' (median days)'; }, industria: 'Industry', academicos: 'Academic',
    sesionCarta: 'Meeting to letter. ', dias: ' days',
    tiemposNota: function (m) { return 'Submission to meeting: from receipt by the Committee to the meeting that decides it. Meeting to letter: from the meeting to the response letter. Institutional target: ' + m + ' days or less in total.'; },
    indT: 'Industry studies', indN: 'Sponsored clinical trials, under Resolution 2378 of 2008.',
    acaT: 'Academic studies', acaN: 'Institutional and Universidad FUCS research, under Resolution 8430 of 1993.',
    tramites: 'Submissions', cartas: 'Letters issued in ', nuevos: 'New studies', iniciales: 'Initial submissions reviewed',
    eas: 'Adverse events and SUSARs', easD: 'Safety reports reviewed', seg: 'Oversight', segI: 'Amendments, deviations, reports, staff and insurance',
    protNuevos: 'New protocols', expedita: 'Expedited review', expeditaD: 'No-risk studies reviewed by a delegate', segA: 'Amendments, renewals and other items',
    sesiones: 'Meetings held', cartasEm: 'Letters issued',
    verAnio: 'Year:', seguridad: 'Safety reports', seguridadN: 'Reports and cases are counted separately: one case can have several reports, initial and follow-up.', radSesion: 'Submission to meeting', sesCarta: 'Meeting to letter', desglose: 'Other items reviewed by type', novC: 'The Committee', novA: 'Continuing education', novN: 'Regulations', locale: 'en-US'
  } : {
    meses: ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'],
    mesesC: ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'],
    actualizado: 'Actualizado: ', fuente: 'Fuente: ', plazo: 'Plazo.', enviar: 'Qué enviar', revisa: 'Qué revisa el Comité',
    procedimiento: 'Procedimiento: ', leer: 'Leer', solicitar: 'Solicitar', tarifas: 'Tarifas ', escribir: 'Escribir',
    cal: 'Calendario de sesiones ', calNota: function (n, h) { return n + ' sesiones ordinarias, los jueves, dos veces al mes' + (h ? ' a las ' + h : '') + '.'; },
    proxima: 'Próxima', acta: 'Acta ', sinSesion: 'Sin sesión', a: ' a ', parcialDe: ' parcial, ',
    barras: 'Incluye sometimientos, enmiendas, renovaciones, eventos adversos y demás trámites con carta.',
    tiempos: function (a) { return 'Tiempo de respuesta ' + a + ' (mediana en días)'; }, industria: 'Industria', academicos: 'Académicos',
    sesionCarta: 'Sesión a carta. ', dias: ' días',
    tiemposNota: function (m) { return 'Radicación a sesión: desde que el trámite llega al Comité hasta la sesión que lo decide. Sesión a carta: desde la sesión hasta la carta de respuesta. Meta institucional: ' + m + ' días o menos en total.'; },
    indT: 'Estudios de industria', indN: 'Ensayos clínicos patrocinados, bajo la Resolución 2378 de 2008.',
    acaT: 'Estudios académicos', acaN: 'Investigación institucional y de la Universidad FUCS, bajo la Resolución 8430 de 1993.',
    tramites: 'Trámites', cartas: 'Cartas emitidas en ', nuevos: 'Estudios nuevos', iniciales: 'Sometimientos iniciales evaluados',
    eas: 'Eventos adversos y SUSAR', easD: 'Reportes de seguridad revisados', seg: 'Seguimiento', segI: 'Enmiendas, desviaciones, informes, equipo y pólizas',
    protNuevos: 'Protocolos nuevos', expedita: 'Por vía expedita', expeditaD: 'Estudios sin riesgo revisados por delegado', segA: 'Enmiendas, renovaciones y otros trámites',
    sesiones: 'Sesiones realizadas', cartasEm: 'Cartas emitidas',
    verAnio: 'Año:', seguridad: 'Reportes de seguridad', seguridadN: 'Reportes y casos se cuentan por separado: un mismo caso puede tener varios reportes, inicial y de seguimiento.', radSesion: 'Radicación a sesión', sesCarta: 'Sesión a carta', desglose: 'Otros trámites revisados por tipo', novC: 'El Comité', novA: 'Educación continua', novN: 'Normativa', locale: 'es-CO'
  };
  var MESES = L.meses, MESES_C = L.mesesC, T = {};
  function tr(x) { return (typeof x === 'string' && T[x]) || x; }
  function $(id) { return document.getElementById(id) || document.createElement('div'); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fechaLarga(iso) { var p = iso.split('-'); return +p[2] + ' ' + MESES_C[+p[1] - 1] + ' ' + p[0]; }

  var boton = $('abrir-menu'), menu = $('menu');
  boton.addEventListener('click', function () { var a = menu.classList.toggle('abierto'); boton.setAttribute('aria-expanded', a); });
  menu.addEventListener('click', function (e) { if (e.target.tagName === 'A') menu.classList.remove('abierto'); });

  var j = function (u) { return fetch(B + u).then(function (r) { return r.json(); }); };
  Promise.all([j('data/sitio.json'), EN ? j('data/sitio.en.json') : Promise.resolve({ textos: {} })])
    .then(function (d) { T = d[1].textos || {}; pintar(d[0]); });

  function pintar(s) {
    var c = s.contacto;
    $('c-dir').textContent = c.direccion; $('c-tel').textContent = c.telefono;
    $('c-correo').textContent = c.correo; $('c-correo').href = 'mailto:' + c.correo;
    document.querySelectorAll('[data-enlace="zoom"]').forEach(function (a) { if (c.mostrar_zoom) { a.href = c.zoom; a.hidden = false; } });
    $('actualizado').textContent = L.actualizado + fechaLarga(s.actualizado);

    $('miembros').innerHTML = s.miembros.map(function (m) {
      return '<div><div style="font-weight:600">' + esc(m.nombre) + (m.rol ? ' <span style="font-weight:500;color:var(--lila)">· ' + esc(tr(m.rol)) + '</span>' : '') +
        '</div><div class="nota">' + esc(tr(m.perfil)) + '</div></div>';
    }).join('');

    $('cert-fuente').textContent = L.fuente + tr(s.certificaciones.fuente) + '.';
    $('certificaciones').innerHTML = s.certificaciones.centros.map(function (x) {
      return '<tr><td>' + esc(x.centro) + '</td><td>' + esc(x.resolucion) + '</td><td>' + fechaLarga(x.vence) + '</td></tr>';
    }).join('');

    var o = s.registro_ohrp;
    if (!o) { var rg = document.querySelector('.registro'); if (rg) rg.hidden = true; }
    if (o) $('ohrp').innerHTML = '<tr><td>' + esc(o.iorg) + '</td><td>' + esc(o.irb) + '</td><td>' + fechaLarga(o.vence) + '</td><td><a href="' + esc(o.verificar) + '" target="_blank" rel="noopener">' + (EN ? 'Verify at OHRP' : 'Verificar en OHRP') + '</a></td></tr>';

    var nombres = {};
    s.documentos.lista.forEach(function (d) { nombres[d.slug || d.codigo] = d; });
    $('casos').innerHTML = s.casos.map(function (c, i) {
      var li = function (arr) { return '<ul>' + arr.map(function (x) { return '<li>' + esc(tr(x)) + '</li>'; }).join('') + '</ul>'; };
      return '<details' + (i === 0 ? ' open' : '') + '><summary><span>' + esc(tr(c.titulo)) + '</span></summary><div class="caso">' +
        '<p class="plazo"><b>' + L.plazo + '</b> ' + esc(tr(c.plazo)) + '</p>' +
        '<div class="caso-cols"><div><h4>' + L.enviar + '</h4>' + li(c.enviar) + '</div><div><h4>' + L.revisa + '</h4>' + li(c.revisa) + '</div></div>' +
        (c.resultado ? '<p class="nota">' + esc(tr(c.resultado)) + '</p>' : '') +
        '<p class="nota">' + L.procedimiento + c.docs.map(function (k) { return '<a href="' + (nombres[k] && nombres[k].pagina ? B + nombres[k].pagina : P + 'documentos/') + '">' + (nombres[k] ? esc((nombres[k].codigo ? nombres[k].codigo + ' ' : '') + tr(nombres[k].nombre)) : esc(k)) + '</a>'; }).join(' · ') + '</p>' +
        '</div></details>';
    }).join('');
    $('docs-nota').textContent = tr(s.documentos.nota);
    $('documentos').innerHTML = s.documentos.lista.map(function (d) {
      var nombre = d.pagina ? '<a href="' + B + d.pagina + '">' + esc(tr(d.nombre)) + '</a>' : esc(tr(d.nombre));
      return '<tr><td style="white-space:nowrap;font-weight:500">' + (d.codigo ? esc(d.codigo) : '<span class="nota">' + (EN ? 'Pending' : 'Por asignar') + '</span>') + '</td><td>' + nombre + '</td><td>' + esc([d.version, d.anio].filter(Boolean).join(' · ')) + '</td>' +
        '<td style="white-space:nowrap">' + (d.pagina ? '<a href="' + B + d.pagina + '">' + L.leer + '</a>' : '<a href="mailto:' + esc(s.contacto.correo) + '?subject=' + encodeURIComponent('Solicitud ' + d.codigo) + '">' + L.solicitar + '</a>') + '</td></tr>';
    }).join('');

    var t = s.tarifas, peso = function (n) { return '$ ' + n.toLocaleString(L.locale); };
    $('tar-titulo').textContent = L.tarifas + t.anio;
    $('tar-nota').textContent = tr(t.aplica) + ' ' + tr(t.aprobacion);
    $('tar-tabla').innerHTML = t.items.map(function (r) {
      return '<tr><td>' + esc(tr(r[0])) + '</td><td style="text-align:right;white-space:nowrap">' + peso(r[1]) + '</td><td class="nota">' + esc(tr(r[2])) + '</td></tr>';
    }).join('');
    $('contactos').innerHTML = s.contactos.map(function (c) {
      return '<div><h3>' + esc(tr(c.quien)) + '</h3><p class="nota">' + esc(tr(c.texto)) + '</p><a href="mailto:' + esc(s.contacto.correo) + '?subject=' + encodeURIComponent(c.asunto) + '" style="font-weight:600">' + L.escribir + '</a></div>';
    }).join('');

    // calendario
    var cal = s.calendario, hoy = new Date().toISOString().slice(0, 10), proxima = cal.sesiones.find(function (f) { return f >= hoy; });
    $('cal-titulo').textContent = L.cal + cal.anio;
    $('cal-nota').innerHTML = L.calNota(cal.sesiones.length, esc(tr(cal.hora)).replace(/\.$/, ''));
    var html = '';
    for (var m = 1; m <= 12; m++) {
      var del = cal.sesiones.map(function (f, i) { return { f: f, n: i + 1 }; }).filter(function (x) { return +x.f.slice(5, 7) === m; });
      html += '<div class="mes"><h4>' + MESES[m - 1] + '</h4><div class="dias">' + (del.length ? del.map(function (x) {
        var esProx = x.f === proxima;
        return '<div class="dia' + (esProx ? ' proxima' : '') + '"><b>' + (+x.f.slice(8)) + '</b><small>' + (esProx ? L.proxima : L.acta + x.n) + '</small></div>';
      }).join('') : '<span class="nota">' + L.sinSesion + '</span>') + '</div></div>';
    }
    $('cal').innerHTML = html;
    $('avisos').innerHTML = cal.avisos.map(function (a) { return '<div><strong>' + esc(tr(a.titulo)) + '</strong><br>' + esc(tr(a.texto)) + '</div>'; }).join('');
    if (!cal.avisos.length) $('avisos').hidden = true;

    // gestión: un año a la vez
    var g = s.gestion, selG = g.anios[g.anios.length - 1].anio;
    $('anio-sel').innerHTML = '<span class="nota">' + L.verAnio + '</span>' + g.anios.map(function (y) { return '<button type="button" data-anio="' + y.anio + '">' + y.anio + (y.parcial ? '*' : '') + '</button>'; }).join('');
    $('anio-sel').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { selG = b.dataset.anio; pintarG(); } });
    function pintarG() {
      var y = g.anios.filter(function (x) { return x.anio === selG; })[0];
      document.querySelectorAll('#anio-sel button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.anio === selG); });
      var tit = y.anio + (y.parcial ? ' (' + tr(y.parcial) + ')' : '');
      var cifras = [[y.sesiones, L.sesiones]].concat(y.cartas != null ? [[y.cartas, L.cartasEm]] : []).concat(y.items.map(function (it) { return [it[1], tr(it[0])]; }));
      var html = '<div><h3>' + esc(tit) + '</h3><div class="datos">' + cifras.map(function (c) { return '<div class="dato"><b>' + c[0] + '</b><span>' + esc(c[1]) + '</span></div>'; }).join('') + '</div>' + (y.nota_tiempo ? '<p class="nota" style="font-size:12px;margin-top:12px">' + esc(tr(y.nota_tiempo)) + '</p>' : '') + '</div>';
      if (y.tiempos) {
        var fila = function (n, v) { var e2 = 260 / 40; return '<div class="tiempo"><span style="font-weight:600">' + n + '</span><div class="eje"><i class="a" style="width:' + Math.max(28, v[0] * e2) + 'px">' + v[0] + '</i><i class="b" style="width:' + Math.max(28, v[1] * e2) + 'px">' + v[1] + '</i></div><b>' + (v[0] + v[1]) + ' d</b></div>'; };
        html += '<div><h3>' + L.tiempos(tit) + '</h3><div class="leyenda"><span><i style="background:var(--azul)"></i>' + L.radSesion + '</span><span><i style="background:var(--oro)"></i>' + L.sesCarta + '</span></div>' + fila(L.industria, y.tiempos.industria) + fila(L.academicos, y.tiempos.academico) + '</div>';
      }
      if (y.seguridad) {
        html += '<div><h3>' + L.seguridad + '</h3><p class="nota" style="font-size:13px">' + L.seguridadN + '</p><div class="datos">' + y.seguridad.map(function (c) { return '<div class="dato"><b>' + c[1] + '</b><span>' + esc(tr(c[0])) + '</span></div>'; }).join('') + '</div></div>';
      }
      if (y.desglose) {
        var mx = Math.max.apply(null, y.desglose.map(function (d) { return d[1]; }));
        html += '<div><h3>' + L.desglose + '</h3><div class="desglose">' + y.desglose.map(function (d) {
          return '<div class="fila-d"><span>' + esc(tr(d[0])) + '</span><i style="width:' + Math.max(2, Math.round(d[1] / mx * 100)) + '%"></i><b>' + d[1] + '</b></div>';
        }).join('') + '</div></div>';
      }
      $('gestion').innerHTML = html;
    }
    pintarG();
    $('gestion-nota').textContent = tr(g.nota);

    // novedades
    function items(lista, conFuente) {
      return lista.map(function (n) {
        return '<div class="item"><div class="meta">' + esc(tr(n.fecha)) + (conFuente && n.fuente ? ' · ' + esc(tr(n.fuente)) : '') + '</div><div class="cuerpo"><h3>' +
          (n.enlace ? '<a href="' + esc(n.enlace) + '" target="_blank" rel="noopener">' + esc(tr(n.titulo)) + '</a>' : esc(tr(n.titulo))) + '</h3><p>' + esc(tr(n.texto)) + '</p></div></div>';
      }).join('');
    }
    $('nov-normativa').innerHTML = items(s.novedades.normativa.slice(0, 5), true);
    $('nov-comite').innerHTML = items(s.novedades.comite.slice(0, 6), false);
    $('nov-academia').innerHTML = items(s.novedades.academia.slice(0, 6), true);
    $('nov-portada').innerHTML = [[s.novedades.comite[0], L.novC], [s.novedades.academia[0], L.novA], [s.novedades.normativa[0], L.novN]].filter(function (p) { return p[0]; }).map(function (p) {
      var n = p[0];
      return '<a class="nov-tarjeta" href="' + P + 'novedades/"><span class="etiqueta">' + p[1] + ' · ' + esc(tr(n.fecha)) + '</span><h3>' + esc(tr(n.titulo)) + '</h3><p>' + esc(tr(n.texto)) + '</p></a>';
    }).join('');
  }
})();
