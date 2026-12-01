/* Indicadores del Comité: el mismo archivo en los sitios del CEISH HSJ-FUCS y del CEISH-HIUSJ. */
(function () {
  var raiz = document.getElementById('ind');
  if (!raiz) return;
  var EN = document.documentElement.lang === 'en', B = document.documentElement.getAttribute('data-base') || '';
  var L = EN ? {
    anio: 'Year:', meses: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], a: ' to ',
    vol: 'Items handled per year', ind: 'Industry', aca: 'Academic',
    volN: 'Each item is a decision communicated by letter: initial submissions, amendments, renewals, safety reports and other follow-up.',
    opo: 'Response time', opoT: function (x) { return 'Response time ' + x + ' (median days)'; }, rad: 'Submission to meeting', car: 'Meeting to letter',
    sinCar: 'Meeting to letter not measurable this year: letters were dated with the meeting date.',
    opoN: function (m) { return 'Submission to meeting: from receipt by the Committee to the meeting that decides it. Meeting to letter: from the meeting to the response letter. Target: ' + m + ' days or less in total.'; },
    p1: 'For investigators and sponsors', p2: 'Participant protection', p3: 'Committee operation',
    meta: function (m) { return 'Items answered within ' + m + ' days'; }, metaD: 'From submission to letter',
    nuevos: 'New studies reviewed', nuevosD: 'Initial submissions and resubmissions',
    aprueba: 'Decisions on new studies that were approval', aprobD: 'The rest asked for changes before approval',
    seg: 'Safety letters reviewed', segD: 'SUSARs and serious adverse events. One letter can include several reports and several subjects', segT: 'Median days to safety review', segTD: 'From submission to the meeting',
    segui: 'Follow-up of approved studies', seguiD: 'Annual reports, amendments, deviations and closures',
    ses: 'Meetings held', tram: 'Items handled', exp: 'By expedited review', expD: 'No-risk studies reviewed by a delegate',
    porSes: 'Items per meeting', p4: 'Studies', eNue: 'New studies submitted', eNueD: 'First submission this year',
    eApr: 'Studies approved', eAprD: 'Approval letter this year', eCic: 'Median days from first submission to approval', eCicD: 'Includes the time the investigator takes to make changes',
    eNo: 'Not approved', eNoD: 'Changes requested and no reply for more than 6 months', eEva: 'Still under review', eEvaD: 'Changes requested, reply pending', eCer: 'Studies closed', eCerD: 'Final report received this year',
    eAct: 'Active studies with follow-up', eActD: 'Amendments, renewals, safety or other items this year', tramD: 'Decisions communicated by letter', dias: ' d', sinDato: 'Not available',
    detalle: 'Safety report detail (industry studies)', detalleN: 'Counted three ways: letters received, reports inside them, and subjects. One subject can have several reports (initial and follow-up), and one letter several subjects. Non-serious events are not counted.'
  } : {
    anio: 'Año:', meses: ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'], a: ' a ',
    vol: 'Trámites atendidos por año', ind: 'Industria', aca: 'Académicos',
    volN: 'Cada trámite es una decisión comunicada por carta: sometimientos, enmiendas, renovaciones, reportes de seguridad y demás seguimiento.',
    opo: 'Tiempo de respuesta', opoT: function (x) { return 'Tiempo de respuesta ' + x + ' (mediana en días)'; }, rad: 'Radicación a sesión', car: 'Sesión a carta',
    sinCar: 'Sesión a carta no medible este año: las cartas se fechaban con la fecha de la sesión.',
    opoN: function (m) { return 'Radicación a sesión: desde que el trámite llega al Comité hasta la sesión que lo decide. Sesión a carta: desde la sesión hasta la carta de respuesta. Meta: ' + m + ' días o menos en total.'; },
    p1: 'Para investigadores y patrocinadores', p2: 'Protección de los participantes', p3: 'Funcionamiento del Comité',
    meta: function (m) { return 'Trámites respondidos en ' + m + ' días o menos'; }, metaD: 'De la radicación a la carta',
    nuevos: 'Estudios nuevos evaluados', nuevosD: 'Sometimientos iniciales y sus reenvíos con ajustes',
    aprueba: 'Decisiones sobre estudios nuevos que fueron aprobación', aprobD: 'Las demás pidieron ajustes antes de aprobar',
    seg: 'Cartas de seguridad revisadas', segD: 'SUSAR y eventos adversos serios. Una carta puede traer varios reportes y varios sujetos', segT: 'Mediana de días hasta la revisión de seguridad', segTD: 'De la radicación a la sesión',
    segui: 'Seguimiento de estudios aprobados', seguiD: 'Informes anuales, enmiendas, desviaciones y cierres',
    ses: 'Sesiones realizadas', tram: 'Trámites atendidos', exp: 'Por vía expedita', expD: 'Estudios sin riesgo revisados por un delegado',
    porSes: 'Trámites por sesión', p4: 'Estudios', eNue: 'Estudios nuevos sometidos', eNueD: 'Primer sometimiento en el año',
    eApr: 'Estudios aprobados', eAprD: 'Carta de aprobación en el año', eCic: 'Mediana de días del primer sometimiento a la aprobación', eCicD: 'Incluye el tiempo que el investigador tarda en hacer los ajustes',
    eNo: 'No aprobados', eNoD: 'Se pidieron ajustes y no hubo respuesta en más de 6 meses', eEva: 'Aún en evaluación', eEvaD: 'Ajustes pedidos, respuesta pendiente', eCer: 'Estudios cerrados', eCerD: 'Informe final recibido en el año',
    eAct: 'Estudios activos con seguimiento', eActD: 'Enmiendas, renovaciones, seguridad u otros trámites en el año', tramD: 'Decisiones comunicadas por carta', dias: ' d', sinDato: 'No disponible',
    detalle: 'Detalle de los reportes de seguridad (estudios de industria)', detalleN: 'Se cuenta de tres formas: cartas recibidas, reportes dentro de ellas y sujetos. Un mismo sujeto puede tener varios reportes (inicial y de seguimiento) y una carta puede traer varios sujetos. Los eventos no serios no se cuentan.'
  };
  var T = {};
  function tr(x) { return T[x] || x; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function j(u) { return fetch(B + u).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }); }
  Promise.all([j('data/indicadores.json'), j('data/sitio.json'), EN ? j('data/sitio.en.json') : Promise.resolve({})]).then(function (d) {
    T = (d[2] && d[2].textos) || {};
    pintar(d[0], d[1]);
  });

  function pintar(ind, sitio) {
    var serie = ind.serie || [], sel = serie.length ? serie[serie.length - 1].anio : null;
    var detalles = {};
    ((sitio.gestion || {}).anios || []).forEach(function (a) { if (a.seguridad) detalles[a.anio] = a.seguridad; });
    var max = Math.max.apply(null, serie.map(function (x) { return x.tramites; })) * 1.1;
    function parcial(x) { return x.anio === ind.anio_parcial; }
    function tramo(x) { return L.meses[0] + L.a + L.meses[+x.mes_corte - 1]; }
    function etiqueta(x) { return x.anio + (parcial(x) ? ' (' + tramo(x) + ')' : ''); }
    function v(n, suf) { return n == null ? '–' : n + (suf || ''); }
    function dato(val, t, d, prev) { return '<div class="dato"><b>' + val + '</b><span>' + t + '</span><small>' + d + (prev != null ? ' · ' + prev : '') + '</small></div>'; }

    raiz.innerHTML =
      '<div class="anio-sel" id="ind-anios"><span class="nota">' + L.anio + '</span>' + serie.map(function (x) { return '<button type="button" data-anio="' + x.anio + '">' + x.anio + (parcial(x) ? '*' : '') + '</button>'; }).join('') + '</div>' +
      '<div class="fila" style="gap:48px"><div style="flex:1 1 340px;display:flex;flex-direction:column;gap:14px"><h3 style="font-size:18px">' + L.vol + '</h3>' +
      '<div class="leyenda"><span><i class="c-ind"></i>' + L.ind + '</span><span><i class="c-aca"></i>' + L.aca + '</span></div><div class="barras" id="ind-barras"></div><p class="nota-chica" id="ind-barras-nota"></p></div>' +
      '<div style="flex:2 1 520px;display:flex;flex-direction:column;gap:14px"><h3 style="font-size:18px" id="ind-tiempos-t"></h3>' +
      '<div class="leyenda"><span><i class="c-ind"></i>' + L.rad + '</span><span><i style="background:var(--oro)"></i>' + L.car + '</span></div><div id="ind-tiempos"></div><p class="nota-chica">' + L.opoN(ind.meta_dias) + '</p></div></div>' +
      '<div class="paneles" id="ind-paneles"></div><div id="ind-detalle"></div>';

    document.getElementById('ind-anios').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { sel = +b.dataset.anio; anio(); } });
    document.getElementById('ind-barras').addEventListener('click', function (e) { var b = e.target.closest('.barra'); if (b) { sel = +b.dataset.anio; anio(); } });

    function fila(nombre, d) {
      var a = d.med_rad_acta, b = d.med_acta_carta, k = 260 / 40;
      if (a == null && b == null) return '';
      return '<div class="tiempo"><span style="font-weight:600">' + nombre + '</span><div class="eje">' +
        (a != null ? '<i class="a" style="width:' + Math.max(28, a * k) + 'px">' + a + '</i>' : '') +
        (b != null ? '<i class="b" style="width:' + Math.max(28, b * k) + 'px">' + b + '</i>' : '') + '</div><b>' + ((a || 0) + (b || 0)) + L.dias + '</b>' +
        (b == null ? '<div class="meta">' + L.sinCar + '</div>' : '') + '</div>';
    }

    function anio() {
      var x = serie.filter(function (y) { return y.anio === sel; })[0], p = serie.filter(function (y) { return y.anio === sel - 1; })[0];
      document.querySelectorAll('#ind-anios button').forEach(function (b) { b.setAttribute('aria-pressed', +b.dataset.anio === sel); });
      document.getElementById('ind-barras').innerHTML = serie.map(function (y) {
        var h = function (n) { return Math.round(n / max * 150); }, otros = y.tramites - y.industria - y.academico;
        return '<div class="barra' + (parcial(y) ? ' parcial' : '') + (y.anio === sel ? ' activa' : '') + '" data-anio="' + y.anio + '" role="button" tabindex="0"><b>' + y.tramites + '</b><div class="pila">' +
          '<i class="c-aca" style="height:' + h(y.academico + Math.max(0, otros) / 2) + 'px"></i><i class="c-ind" style="height:' + h(y.industria + Math.max(0, otros) / 2) + 'px"></i></div><small>' + y.anio + (parcial(y) ? '*' : '') + '</small></div>';
      }).join('');
      var pp = serie.filter(parcial)[0];
      document.getElementById('ind-barras-nota').textContent = (pp ? '* ' + pp.anio + ': ' + tramo(pp) + '. ' : '') + L.volN;
      document.getElementById('ind-tiempos-t').textContent = L.opoT(etiqueta(x));
      document.getElementById('ind-tiempos').innerHTML = fila(L.ind, x.industria_det) + fila(L.aca, x.academico_det);
      var I = x.industria_det, A = x.academico_det, IP = p && p.industria_det, AP = p && p.academico_det;
      function d2(k, t, d, suf) {
        var celda = function (nombre, o, op) { return '<div><small class="orig">' + nombre + '</small><b>' + v(o[k], suf) + '</b>' + (op && op[k] != null ? '<small>' + p.anio + ': ' + op[k] + (suf || '') + '</small>' : '') + '</div>'; };
        return '<div class="dato dos"><span>' + t + '</span><small>' + d + '</small><div class="par">' + celda(L.ind, I, IP) + celda(L.aca, A, AP) + '</div></div>';
      }
      function porSes(o) { return x.sesiones ? Math.round(o.tramites / x.sesiones) : null; }
      document.getElementById('ind-paneles').innerHTML =
        (I.est_nuevos != null || A.est_nuevos != null ? '<div class="ancho"><h3>' + L.p4 + '</h3><div class="datos">' +
        d2('est_nuevos', L.eNue, L.eNueD) + d2('est_aprobados', L.eApr, L.eAprD) + d2('est_ciclo', L.eCic, L.eCicD, L.dias) +
        d2('est_no_aprobados', L.eNo, L.eNoD) + d2('est_en_evaluacion', L.eEva, L.eEvaD) + d2('est_cerrados', L.eCer, L.eCerD) + d2('est_seguimiento', L.eAct, L.eActD) +
        '</div></div>' : '') +
        '<div><h3>' + L.p1 + '</h3><div class="datos">' +
        d2('pct_meta', L.meta(ind.meta_dias), L.metaD, ' %') +
        (I.est_nuevos == null && A.est_nuevos == null ? d2('nuevos', L.nuevos, L.nuevosD) : '') +
        d2('pct_aprueba', L.aprueba, L.aprobD, ' %') +
        '</div></div>' +

        '<div><h3>' + L.p2 + '</h3><div class="datos">' +
        d2('seguridad', L.seg, L.segD) +
        d2('med_seguridad', L.segT, L.segTD, L.dias) +
        d2('seguimiento', L.segui, L.seguiD) +
        '</div></div>' +
        '<div><h3>' + L.p3 + '</h3><div class="datos">' +
        dato(v(x.sesiones), L.ses, etiqueta(x), p && p.sesiones != null ? p.anio + ': ' + p.sesiones : null) +
        d2('tramites', L.tram, L.tramD) +
        d2('expedita_pct', L.exp, L.expD, ' %') +
        '</div></div>';
      var det = detalles[String(sel)];
      var grupos = [];
      (det || []).forEach(function (c) {
        var t = tr(c[0]), k = t.indexOf(': '), g = k > 0 ? t.slice(0, k) : '', n = k > 0 ? t.slice(k + 2) : t;
        if (!grupos.length || grupos[grupos.length - 1].g !== g) grupos.push({ g: g, items: [] });
        grupos[grupos.length - 1].items.push([c[1], n.charAt(0).toUpperCase() + n.slice(1)]);
      });
      document.getElementById('ind-detalle').innerHTML = det ? '<h3>' + L.detalle + '</h3><p class="nota-chica">' + L.detalleN + '</p>' + grupos.map(function (gr) {
        return (gr.g ? '<h4 class="grupo">' + esc(gr.g) + '</h4>' : '') + '<div class="datos">' + gr.items.map(function (c) { return '<div class="dato"><b>' + c[0] + '</b><span>' + esc(c[1]) + '</span></div>'; }).join('') + '</div>';
      }).join('') : '';
    }
    if (sel) anio();
  }
})();
