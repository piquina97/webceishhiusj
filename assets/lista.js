/* Lista de chequeo en línea para someter un estudio nuevo (basada en CI-FO-27).
   Idéntico en los sitios del CEISH HSJ-FUCS y del CEISH-HIUSJ: si se cambia uno, se copia al otro.
   El correo y el sello salen de los atributos data-correo y data-sello de #lista. */
(function () {
  var raiz = document.getElementById('lista');
  if (!raiz) return;
  var EN = (document.documentElement.lang || 'es').slice(0, 2) === 'en';
  var correo = raiz.getAttribute('data-correo') || '';
  var sello = raiz.getAttribute('data-sello') || '';
  var CLAVE = 'lista-fo27-v2';
  var inv = raiz.getAttribute('data-inv') || '';
  var hosp = raiz.getAttribute('data-hosp') || '';

  var T = EN ? {
    preguntas: 'First, tell us about your study',
    pregSub: 'Your answers hide what does not apply.',
    si: 'Yes', no: 'No',
    na: 'Does not apply', naQuitar: 'It applies',
    de: 'of', listo: 'ready',
    reiniciar: 'Start over',
    finT: 'I think you have everything.',
    finP: 'Send us your submission and we will take it from here. You do not need to send this checklist: it is only for you.',
    finBtn: 'Write to the Committee',
    finFucsP: 'Upload it to SIDI. When it reaches the status Listo para aval it comes to us: no-risk studies are answered by letter, and for minimal or greater risk the secretariat will give you a meeting date. You do not need to send this checklist.',
    finFucsBtn: 'Go to SIDI',
    finFucsInf: ' At the Children\'s Hospital, after the Faculty approval, request the approval of the Hospital Research Committee; they will inform us.',
    finAcaP: 'Send it first to the Research Committee of the hospital. Once they approve it, they forward it to us: you do not need to send it to us yourself, nor this checklist.',
    finAcaBtn: 'Write to Research',
    rutaQ: 'How does your study come in?',
    rutas: [['fucs', 'Universidad FUCS (SIDI)'], ['aca', 'Academic, another university or the Hospital'], ['ind', 'Industry or external request']],
    asunto: 'New study submission',
    cuerpo: 'Dear Chair of the Committee,\n\nPlease find attached the submission of the study: [title]\n\nAttached documents:\n',
    cuerpoFin: '\nPrincipal investigator: [name]\n',
    falta: function (n) { return n === 1 ? 'One item to go.' : n + ' items to go.'; },
    nota: 'Saved only in this browser. Nothing is sent to the Committee until you write to us.'
  } : {
    preguntas: 'Primero, cuéntenos de su estudio',
    pregSub: 'Con sus respuestas se ocultan los ítems que no aplican.',
    si: 'Sí', no: 'No',
    na: 'No aplica', naQuitar: 'Sí aplica',
    de: 'de', listo: 'listos',
    reiniciar: 'Empezar de nuevo',
    finT: 'Creo que tiene todo.',
    finP: 'Envíenos su sometimiento y nosotros seguimos desde aquí. No necesita enviarnos esta lista: es solo para usted.',
    finBtn: 'Escribir al Comité',
    finFucsP: 'Cárguelo en SIDI. Cuando quede en Listo para aval nos llega: los estudios sin riesgo se responden por carta y, si es de riesgo mínimo o mayor, la secretaría le dará fecha de sesión. No necesita enviarnos esta lista.',
    finFucsBtn: 'Entrar a SIDI',
    finFucsInf: ' En el Hospital Infantil, después del aval de la Facultad pida el aval del Comité de Investigaciones del Hospital; ellos nos informan.',
    finAcaP: 'Envíelo primero al Comité de Investigaciones del hospital. Cuando lo apruebe, ellos nos lo remiten: usted no tiene que enviárnoslo, ni esta lista.',
    finAcaBtn: 'Escribir a Investigaciones',
    rutaQ: '¿Por dónde entra su estudio?',
    rutas: [['fucs', 'Universidad FUCS (SIDI)'], ['aca', 'Académico, de otra universidad o del Hospital'], ['ind', 'Industria o solicitud externa']],
    asunto: 'Sometimiento de estudio nuevo',
    cuerpo: 'Señor Presidente del Comité:\n\nEnvío el sometimiento del estudio: [título]\n\nDocumentos adjuntos:\n',
    cuerpoFin: '\nInvestigador principal: [nombre]\n',
    falta: function (n) { return n === 1 ? 'Le falta un ítem.' : 'Le faltan ' + n + ' ítems.'; },
    nota: 'Se guarda solo en este navegador. Nada llega al Comité hasta que usted nos escriba.'
  };

  /* Preguntas que deciden qué aplica. */
  var PREG = EN ? [
    ['med', 'Does it evaluate a drug or device under investigation?'],
    ['ci', 'Will participants (or their representatives) sign an informed consent?'],
    ['men', 'Does it include children or adolescents?'],
    ['mat', 'Will participants receive material (diaries, brochures, cards)?']
  ] : [
    ['med', '¿Evalúa un medicamento o dispositivo en investigación?'],
    ['ci', '¿Los participantes (o sus representantes) firmarán consentimiento informado?'],
    ['men', '¿Incluye niños, niñas o adolescentes?'],
    ['mat', '¿Entregará material a los participantes (diarios, folletos, tarjetas)?']
  ];

  /* Ítems: [id, texto, condición]. Condición: nombre de pregunta, o 'na' si el usuario puede marcar "no aplica". */
  var SEC = EN ? [
    { t: 'Documents to send', d: 'Everything in Spanish; if the original is in another language, attach it too.', doc: true, i: [
      ['carta', 'Cover letter to the Chair of the Committee listing the documents'],
      ['prot', 'Protocol with version number and date'],
      ['ci', 'Informed consent with version number and date', 'ci'],
      ['asen', 'Assent for each age group', 'men'],
      ['mi', "Investigator's brochure", 'med'],
      ['hv', 'CVs of the principal investigator and the team, with supporting documents'],
      ['pol', 'Current liability insurance policy', 'med'],
      ['mat', 'Material for participants', 'mat']]},
    { t: 'Site information', d: 'In the protocol or in a separate document.', i: [
      ['ip', 'Name of the site principal investigator'],
      ['coi', 'Names of the co-investigators'],
      ['inst', 'Institution where the study will be conducted'],
      ['serv', 'Departments or services involved', 'na'],
      ['fechas', 'Expected start date and duration of recruitment'],
      ['recl', 'How recruitment will work at the site and who will do it'],
      ['tci', 'How consent will be obtained at the site and who will obtain it', 'ci'],
      ['local', 'Ethics in the local context: Resolution 8430 of 1993, Resolution 2378 of 2008, data protection and risk classification under Colombian law']]},
    { t: 'What the protocol must include', i: [
      ['tit', 'Clear and explanatory title'],
      ['res', 'Summary with objectives, methods and expected results'],
      ['jus', 'Justification based on current knowledge'],
      ['mar', 'Background describing what is known'],
      ['obj', 'Objectives that state the question clearly'],
      ['fin', 'Funding source and conflicts of interest'],
      ['hip', 'A priori hypothesis answered by the analysis plan', 'na'],
      ['dis', 'Design consistent with the objectives'],
      ['cri', 'Inclusion and exclusion criteria'],
      ['tam', 'Sample size calculation'],
      ['mue', 'Sampling strategy'],
      ['end', 'Primary endpoint described in detail'],
      ['var', 'Variables of interest and how they are measured'],
      ['ana', 'Analysis plan and statistical methods'],
      ['conf', 'Control of confounding', 'na'],
      ['ses', 'Sources of bias and how to avoid them'],
      ['her', 'Data collection tool'],
      ['esc', 'Setting, dates, recruitment, data sources and collection'],
      ['div', 'Plan to disseminate results'],
      ['rie', 'Ethical risk category (Resolution 8430 of 1993 or international equivalent)'],
      ['eci', 'Strategy to obtain informed consent', 'ci'],
      ['conf2', 'How patient confidentiality will be protected'],
      ['rb', 'Risk-benefit analysis']]},
    { t: 'Insurance policy', c: 'med', i: [
      ['pv', 'Valid for the full duration of the study'],
      ['pl', 'Local coverage, with the name of the national broker or intermediary'],
      ['pe', 'Names the study, the site and the investigators'],
      ['pa', 'Includes the cover page, annexes and endorsements'],
      ['px', 'Exclusions described, without excluding professional liability']]},
    { t: 'CVs', d: 'For every member of the team. If a GCP certificate is missing, get it free with the INVIMA online course (aulavirtual.invima.gov.co); the Committee accepts it as supporting evidence in the CV.', i: [
      ['h1', 'Degrees (diplomas and graduation certificates)'],
      ['h2', 'Degree verification (e.g. RETHUS)'],
      ['h3', 'Professional license, according to the profession'],
      ['h4', 'Good Clinical Practice certificate (valid three years); the free INVIMA course certificate is accepted'],
      ['h5', 'Type of employment with the research site'],
      ['h6', 'Role in the study'],
      ['h7', 'Legible ID document'],
      ['h8', 'Hours per week for this study and other studies in charge'],
      ['h9', 'Principal investigator: three years of clinical experience in the topic, and two years of research experience in the team']]}
  ] : [
    { t: 'Documentos para enviar', d: 'Todo en español; si el original está en otro idioma, adjúntelo también.', doc: true, i: [
      ['carta', 'Carta al Presidente del Comité que relacione los documentos'],
      ['prot', 'Protocolo con número y fecha de versión'],
      ['ci', 'Consentimiento informado con número y fecha de versión', 'ci'],
      ['asen', 'Asentimiento para cada grupo de edad', 'men'],
      ['mi', 'Manual del investigador', 'med'],
      ['hv', 'Hojas de vida del investigador principal y del equipo, con soportes'],
      ['pol', 'Póliza de responsabilidad vigente', 'med'],
      ['mat', 'Material para entregar a los participantes', 'mat']]},
    { t: 'Datos del centro', d: 'En el protocolo o en un documento aparte.', i: [
      ['ip', 'Nombre del investigador principal del centro'],
      ['coi', 'Nombres de los coinvestigadores'],
      ['inst', 'Institución donde se hará el estudio'],
      ['serv', 'Departamentos o servicios involucrados', 'na'],
      ['fechas', 'Fecha esperada de inicio del reclutamiento y su duración'],
      ['recl', 'Cómo será el reclutamiento en el centro y quién lo hará'],
      ['tci', 'Cómo se tomará el consentimiento en el centro y quién lo tomará', 'ci'],
      ['local', 'Aspectos éticos en el contexto local: Resolución 8430 de 1993, Resolución 2378 de 2008, protección de datos y clasificación del riesgo según la ley colombiana']]},
    { t: 'Lo que debe tener el protocolo', i: [
      ['tit', 'Título claro y explicativo'],
      ['res', 'Resumen con objetivos, metodología y resultados esperados'],
      ['jus', 'Justificación según los conocimientos disponibles'],
      ['mar', 'Marco teórico'],
      ['obj', 'Objetivos que dejen clara la pregunta'],
      ['fin', 'Fuente de financiación y conflictos de interés'],
      ['hip', 'Hipótesis a priori que conteste el análisis propuesto', 'na'],
      ['dis', 'Diseño coherente con los objetivos'],
      ['cri', 'Criterios de inclusión y exclusión'],
      ['tam', 'Cálculo del tamaño de muestra'],
      ['mue', 'Estrategia de muestreo'],
      ['end', 'Desenlace principal descrito en detalle'],
      ['var', 'Variables de interés y cómo se miden'],
      ['ana', 'Plan de análisis y métodos estadísticos'],
      ['conf', 'Control de variables de confusión', 'na'],
      ['ses', 'Fuentes de sesgo y cómo evitarlas'],
      ['her', 'Herramienta de recolección de datos'],
      ['esc', 'Escenario, fechas, reclutamiento, fuentes y recolección de datos'],
      ['div', 'Plan de divulgación de resultados'],
      ['rie', 'Clasificación del riesgo (Resolución 8430 de 1993 o equivalente internacional)'],
      ['eci', 'Estrategia para obtener el consentimiento', 'ci'],
      ['conf2', 'Manejo de la confidencialidad de la información'],
      ['rb', 'Análisis de riesgos frente a beneficios']]},
    { t: 'Póliza', c: 'med', i: [
      ['pv', 'Vigencia acorde con la duración del estudio'],
      ['pl', 'Cobertura local, con el nombre del corredor o intermediario nacional'],
      ['pe', 'Incluye el estudio, el centro y los investigadores'],
      ['pa', 'Trae carátula, anexos y endosos'],
      ['px', 'Exclusiones descritas, sin excluir la responsabilidad civil profesional']]},
    { t: 'Hojas de vida', d: 'De cada miembro del equipo. Si falta el certificado de buenas prácticas clínicas, obténgalo gratis con el curso virtual del INVIMA (aulavirtual.invima.gov.co); el Comité lo acepta como soporte en la hoja de vida.', i: [
      ['h1', 'Títulos profesionales (diplomas y actas de grado)'],
      ['h2', 'Verificación de títulos (por ejemplo, RETHUS)'],
      ['h3', 'Tarjeta profesional según la profesión'],
      ['h4', 'Certificado de buenas prácticas clínicas vigente (tres años); sirve el del curso gratuito del INVIMA'],
      ['h5', 'Tipo de vinculación con el centro de investigación'],
      ['h6', 'Funciones en el estudio'],
      ['h7', 'Documento de identidad legible'],
      ['h8', 'Horas por semana para este estudio y otros estudios a cargo'],
      ['h9', 'Investigador principal: tres años de experiencia clínica en el tema y dos de experiencia investigativa del equipo']]}
  ];

  var est = { r: {}, x: {}, na: {} };
  try { var g = JSON.parse(localStorage.getItem(CLAVE) || 'null'); if (g) est = { r: g.r || {}, x: g.x || {}, na: g.na || {} }; } catch (e) {}
  function guardar() { try { localStorage.setItem(CLAVE, JSON.stringify(est)); } catch (e) {} }

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* Un ítem aplica si su pregunta no se respondió "no" y no se marcó "no aplica". */
  function aplica(it, sec) {
    if (sec.c && est.r[sec.c] === 'no') return false;
    var c = it[2];
    if (!c) return true;
    if (c === 'na') return !est.na[it[0]];
    return est.r[c] !== 'no';
  }

  var h = '<div class="lc-preg"><h2>' + T.preguntas + '</h2><p class="nota">' + T.pregSub + '</p>';
  h += '<div class="lc-q lc-ruta" data-q="ruta"><span>' + esc(T.rutaQ) + '</span><span class="lc-sn">' +
    T.rutas.map(function (o) { return '<button type="button" data-v="' + o[0] + '">' + esc(o[1]) + '</button>'; }).join('') + '</span></div>';
  PREG.forEach(function (p) {
    h += '<div class="lc-q" data-q="' + p[0] + '"><span>' + esc(p[1]) + '</span><span class="lc-sn">' +
      '<button type="button" data-v="si">' + T.si + '</button><button type="button" data-v="no">' + T.no + '</button></span></div>';
  });
  h += '</div><div class="lc-barra" aria-live="polite"><div class="lc-prog"><i></i></div><span class="lc-cuenta"></span>' +
    '<button type="button" class="lc-reset">' + T.reiniciar + '</button></div>';
  SEC.forEach(function (s, k) {
    h += '<section class="lc-sec" data-s="' + k + '"><h3>' + esc(s.t) + ' <small></small></h3>' + (s.d ? '<p class="nota">' + esc(s.d) + '</p>' : '') + '<ul>';
    s.i.forEach(function (it) {
      h += '<li data-id="' + it[0] + '"><label><input type="checkbox"><span>' + esc(it[1]) + '</span></label>' +
        (it[2] === 'na' ? '<button type="button" class="lc-na">' + T.na + '</button>' : '') + '</li>';
    });
    h += '</ul></section>';
  });
  h += '<div class="lc-fin" hidden>' + (sello ? '<img src="' + esc(sello) + '" alt="" width="88" height="88">' : '') +
    '<div><h2>' + T.finT + '</h2><p>' + T.finP + '</p><a class="btn btn-azul" href="#">' + T.finBtn + '</a></div></div>' +
    '<p class="nota lc-pie">' + T.nota + '</p>';
  raiz.innerHTML = h;

  var fin = raiz.querySelector('.lc-fin'), finA = fin.querySelector('a'), finP = fin.querySelector('p');
  var estabaCompleta = null;

  function pintar() {
    raiz.querySelectorAll('.lc-q').forEach(function (q) {
      var v = est.r[q.getAttribute('data-q')];
      q.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-v') === v ? 'true' : 'false'); });
    });
    var total = 0, hechos = 0, docs = [];
    SEC.forEach(function (s, k) {
      var el = raiz.querySelector('.lc-sec[data-s="' + k + '"]'), st = 0, sh = 0;
      var visible = !(s.c && est.r[s.c] === 'no');
      el.hidden = !visible;
      s.i.forEach(function (it) {
        var li = el.querySelector('li[data-id="' + it[0] + '"]'), ap = aplica(it, s);
        var cond = it[2] && it[2] !== 'na';
        li.hidden = cond && est.r[it[2]] === 'no';
        li.classList.toggle('lc-noaplica', it[2] === 'na' && !!est.na[it[0]]);
        var b = li.querySelector('.lc-na'); if (b) b.textContent = est.na[it[0]] ? T.naQuitar : T.na;
        var cb = li.querySelector('input'); cb.checked = !!est.x[it[0]]; cb.disabled = !ap;
        if (visible && ap) { st++; total++; if (est.x[it[0]]) { sh++; hechos++; if (s.doc) docs.push(it[1]); } }
      });
      el.querySelector('h3 small').textContent = visible ? sh + ' / ' + st : '';
      el.classList.toggle('lc-completa', visible && st > 0 && sh === st);
    });
    var pct = total ? Math.round(100 * hechos / total) : 0;
    raiz.querySelector('.lc-prog i').style.width = pct + '%';
    var completa = total > 0 && hechos === total;
    raiz.querySelector('.lc-cuenta').textContent = hechos + ' ' + T.de + ' ' + total + ' ' + T.listo + (completa ? '' : ' · ' + T.falta(total - hechos));
    fin.hidden = !completa;
    if (completa) {
      var cuerpo = T.cuerpo + docs.map(function (d) { return '- ' + d; }).join('\n') + '\n' + T.cuerpoFin;
      if (est.r.ruta === 'fucs') { finP.textContent = hosp === 'hiusj' ? T.finFucsP.replace(/ (No necesita|You do not need)/, T.finFucsInf + ' $1') : T.finFucsP; finA.textContent = T.finFucsBtn; finA.href = 'https://sidi.fucsalud.edu.co/axone/'; finA.target = '_blank'; finA.rel = 'noopener'; }
      else if (est.r.ruta === 'aca') { finA.removeAttribute('target'); finP.textContent = T.finAcaP; finA.textContent = T.finAcaBtn; finA.href = 'mailto:' + inv + '?subject=' + encodeURIComponent(T.asunto) + '&body=' + encodeURIComponent(cuerpo); }
      else { finA.removeAttribute('target'); finP.textContent = T.finP; finA.textContent = T.finBtn; finA.href = 'mailto:' + correo + '?subject=' + encodeURIComponent(T.asunto) + '&body=' + encodeURIComponent(cuerpo); }
      if (estabaCompleta === false) {
        fin.classList.remove('lc-anima'); void fin.offsetWidth; fin.classList.add('lc-anima');
        fin.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }
    estabaCompleta = completa;
  }

  raiz.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    if (b.closest('.lc-q')) {
      var q = b.closest('.lc-q').getAttribute('data-q'), v = b.getAttribute('data-v');
      est.r[q] = est.r[q] === v ? undefined : v;
    } else if (b.classList.contains('lc-na')) {
      var id = b.closest('li').getAttribute('data-id');
      est.na[id] = !est.na[id]; if (est.na[id]) delete est.x[id];
    } else if (b.classList.contains('lc-reset')) {
      est = { r: {}, x: {}, na: {} };
    } else return;
    guardar(); pintar();
  });
  raiz.addEventListener('change', function (e) {
    if (e.target.type !== 'checkbox') return;
    var id = e.target.closest('li').getAttribute('data-id');
    if (e.target.checked) est.x[id] = true; else delete est.x[id];
    guardar(); pintar();
  });
  pintar();
})();
