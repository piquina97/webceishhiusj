# Actualización del sitio del CEISH-HIUSJ

Sitio estático (GitHub Pages), bilingüe. Estructura: portada corta (`index.html`) y una página por sección, cada una en su carpeta: `comite/`, `someter/`, `tramites/`, `documentos/` (lista y páginas de cada documento), `calendario/`, `tarifas/`, `gestion/`, `novedades/`, `participantes/`, `contacto/`. La versión en inglés repite las mismas carpetas bajo `en/`. Todas usan `assets/app.js` y los datos de `data/`: el contenido que cambia se edita en los JSON, no en el HTML. Un texto fijo de una página se cambia en su `index.html` y en el mismo archivo bajo `en/`. Si se cambia el menú o el pie, se cambia en todas las páginas y luego se corre `python3 scripts/marco.py`, que copia cabecera y pie de `documentos/index.html` a las páginas de documentos y regenera `sitemap.xml`. Si se agrega una página nueva, también se corre `scripts/marco.py`.

| Archivo | Qué contiene | De dónde sale |
|---|---|---|
| `data/sitio.json` | Contacto, miembros, certificación, registro OHRP, calendario, gestión, novedades, guía de trámites, documentos, tarifas | Dropbox `/CEISH-HIUSJ/MIS REVISIONES/<año>/Cartas Infantil/` (circulares de miembros, programación de sesiones, rubros fijos) e informe de gestión anual |
| `data/sitio.en.json` | Traducción al inglés de cada texto de `sitio.json` (clave = texto exacto en español) | Se agrega al cambiar cualquier texto |
| `documentos/*.html` | Una página por procedimiento aprobado | `python3 scripts/paginas_documentos.py <carpeta>` con los Word nombrados `<slug>.docx` |

## Pasos de cada corrida semanal

1. **Gestión del año en curso.** Actas: están en Google Drive (archivos "CEISH HIUSJ ACTA N°NN (fecha).docx", dueño ceish@hospitalinfantildesanjose.org.co). Descargar las del año con `download_file_content`, pasarlas a texto con `pandoc -t plain --wrap=none` como `/tmp/actas/aNN.txt` y correr `python3 scripts/parse_actas.py /tmp/actas/a*.txt`; de `data/tramites.csv` salen los trámites en sesión, las aprobaciones expeditas y la mediana de radicación a sesión por origen (`gestion.anios[<año>].tiempos`). Los SUSAR son tres cosas distintas: reportes semanales (cartas de SUSAR), SUSAR confirmados (fichas en REDCap) y eventos adversos serios nacionales (con sus seguimientos); no se suman entre sí. Los eventos adversos no serios no se cuentan en los indicadores. Fuente principal: la exportación de REDCap del proyecto CEISH-HIUSJ que Pablo adjunta (no hay acceso directo). Con ella se cuentan, por fecha de evaluación del año, las fichas por instrumento (`fichas_eas`, `cartas_susars`, `consentimientos`, `hojas_de_vida`, `renovacincierre`, `enmiendas`, `manual_de_investigador`, `polizas`, `desviaciones`, `otros_documentos`, `protocolo`) para `gestion.anios[<año>].desglose` e `items`, y la mediana de días de `fecha_solicitud` a `fecha_aprobado` de los estudios nuevos. Si en el mes no llegó exportación, se actualizan solo sesiones y cartas como sigue y se pide la exportación en el resumen. Contar las sesiones realizadas (archivos "CARTAS PARA FIRMA SESIÓN NN…" en `/CEISH-HIUSJ/MIS REVISIONES/<año>/Cartas Infantil/`) y las cartas emitidas (archivos `NNN-<año>.pdf`, contando una vez cada número; las variantes `a`, `A`, `r` cuentan como carta propia). Actualizar `gestion.anios[<año>]` y `parcial`. Cuando el informe de gestión del año se apruebe, reemplazar las cifras por las del informe.
2. **Calendario.** Si aparece "PROGRAMACIÓN SESIONES CEISH-HIUSJ <año siguiente>", cargar las fechas en enero. Avisos de vacaciones y primera sesión, de los comunicados del Comité.
3. **Miembros.** Si aparece una circular nueva de miembros ("Miembros_CEISH-HIUSJ…"), actualizar `miembros` con nombre y los dos apellidos, rol y perfil, y su traducción.
4. **Tarifas.** Si aparece "Rubros Fijos año <año> CEISH-HUISJ", actualizar `tarifas` y el acta de aprobación.
5. **Documentos.** Cuando Calidad asigne códigos a los procedimientos, poner `codigo` en `documentos.lista` y regenerar las páginas con el Word que tenga el código. Si cambia la versión de un documento, anotarlo en el resumen para regenerar la página en una sesión con acceso a la carpeta.
6. **Registro OHRP.** `registro_ohrp`: IORG0012809, IRB00015136, registrado el 8 de mayo de 2026, vence el 8 de mayo de 2029. Desde febrero de 2029, avisar en el resumen que hay que renovarlo en https://ohrp.cit.nih.gov/efile. También se actualiza dentro de los 90 días siguientes a un cambio de Presidente. La confirmación de OHRP llega a pvasquez@fucsalud.edu.co.
7. **Certificación INVIMA.** Una vez al mes, revisar el listado de instituciones certificadas en BPC del INVIMA. Resolución vigente del Hospital: 2023030096, hasta el 31 de julio de 2028. Desde mayo de 2028, avisar en el resumen que se acerca la renovación.
8. **Novedades.** Igual que el sitio del CEISH HSJ-FUCS: normativa (fuentes oficiales con enlace), novedades del Comité y eventos académicos. Máximo dos nuevas por columna por semana.
9. **Inglés.** Todo texto nuevo o cambiado en `sitio.json` se agrega a `sitio.en.json`. Los cambios de texto fijo en una página se replican en la misma página bajo `en/`.
10. **Publicar y resumir.** `actualizado` con la fecha de hoy; commit y push; correo corto a pablovasquezmd@gmail.com con lo que cambió, lo que no se publicó y por qué.

## Reglas que no se rompen

- Nunca publicar: títulos o códigos de protocolos, nombres de investigadores, patrocinadores o participantes, hallazgos de auditorías o visitas del INVIMA, contenido de actas, decisiones sobre estudios concretos, quejas, sanciones a personas.
- No publicar PDF: cada documento es una página web.
- El procedimiento de confidencialidad y conflictos de interés es interno.
- Ante duda, no publicar y anotarlo en el resumen.
- Español, sin rayas largas (—) en los textos. Nombres con los dos apellidos.

**Versión de estilos.** Si se cambia `assets/styles.css` o `assets/app.js`, se sube el número `?v=` en todas las páginas (por ejemplo con la fecha y hora, AAAAMMDDHHMM) para que los navegadores no muestren la versión vieja guardada.
