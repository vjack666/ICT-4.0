# ICT 4.0 — revisión externa de Jarvis y Hermes (23 dic. 2026)

**Punto de entrada para Claude / revisión en nube.** Esta es una copia pública de trabajo, separada de main, sin datos crudos del proveedor y sin producción. No es una certificación de H4, una señal ni una autorización de operar. No constituye otro laboratorio. Conserva las referencias al laboratorio existente y los resultados negativos, que no se deben borrar ni convertir en PASS.

## Actualización posterior a la publicación inicial

[Jarvis terminó el censo B, 77/77; revisión independiente en curso](ACTUALIZACION_B_20261223.md). Leer esta actualización antes de interpretar el estado anterior de la tarjeta B.

## Qué leer primero

1. [Estado de Kanban en el momento de la captura](ESTADO_KANBAN.json): las tarjetas terminadas son entregas individuales, no cierre A–I.
2. [Matriz de 26 casillas](Hermes_AI/02_matriz_26_casillas.md) y [resumen de integración](Hermes_AI/07_cierre_26_casillas.md).
3. [Contrato de identidad, roles y vida de niveles](contratos/ESPECIFICACION_IDENTIDAD_VIDA_NIVELS.md) y [checklist de medición](contratos/ICT4_Checklist_medicion_crudo.md).
4. [Triage histórico y causas verificadas](Hermes_AI/10_triage_hermes_20261222.md), [resultados B/C/F](Hermes_AI/12_matriz_b_c_f_20261222.md), [prueba D/E](Hermes_AI/d_e_prueba_jarvis_20261222/RECIBO_D_E_PRUEBA_JARVIS_20261222.md).
5. [Recibo de cinco controles sintéticos](Hermes_AI/inventario_ai_20261223/recibo.md) y [relevo e idempotencia](Hermes_AI/relevo_evidencia_20261223/RESUMEN_RELEVO.md). La lectura de Argos de la primera entrega fue inconclusa, 4/6 puntos verificables; el relevo posterior aporta prueba de idempotencia y escrituras locales, no certificación de superficies vivas.
6. [Extracto de recibos agregados](Hermes_AI/recibos_publicos/), [scripts de trabajo](Hermes_AI/scripts/) y [manifiesto de publicación y hashes](MANIFIESTO_PUBLICACION.json).
7. [Trabajo intradía anterior y robustez actual](../../../../10_LABORATORIO/Backtests/Intradia_20261222/robustness/README.md), con [auditoría de datos](../../../../10_LABORATORIO/Backtests/Intradia_20261222/data_audit/README.md) y el [extracto intradía anterior](../../../../10_LABORATORIO/Backtests/Intradia_20261222/README_REVISION_PUBLICA.md).

## Estado A–I (separar control técnico de evidencia histórica)

- **A**: inventario y clasificación de relaciones MSG V1/V2. D1→H4 persistida, H4→H1 reconstruible, H1→M15 sin enlace acreditado. No inferir autoridad del mero enlace.
- **B, casillas 2–5**: contrato y controles sintéticos 43/43 y 23/23; censo técnico 27/27 y controles B3-B5 39/39. 47.819 creaciones, 6.199 niveles multi-origen, 107.985 estados, 18.619 objetos con empates. La matriz por caso, la identidad causal y la vida real no se desprenden automáticamente de los recuentos. Tarjeta t_2005b2c9 detenida en primer intento por tope 1.800 s; reanudada desde el script que dejó Jarvis, modelo gratuito, sin volver a ejecutar C. El estado más fresco está en ESTADO_KANBAN.json; no se da el censo nuevo por validado.
- **C, casillas 6 y 20**: 486/486 ventanas empatadas reconciliadas; 120 orden estricto en el recibo / 366 empate parcial; 426 primer nivel único / 60 empatados; sin demostración del prefijo completo de ticks del proveedor. No sustituir primer evento observado por primer toque real demostrado.
- **D/E**: regla temporal corregida en copia aislada. D 419/469 pasa la condición local, 50 rechazos por empate de relaciones; 409 autoridad previa estricta registrada por la proyección. E 594/594 vistas técnicas pasan; E2 547/594 evaluables, 47 excluidos, nueve parejas. Son recuentos de la proyección retrospectiva, no prueba de autoridad independiente anterior al cruce. Falta identidad de extremo y referencias originales con procedencia, tiempo y versión.
- **F**: 218 casos reconocidos, lista congelada de 289 fronteras admisibles, solo dos pares contrastados; separar eventos de episodios, no declarar ganador desde conteo técnico.
- **G**: ciego no iniciado en esta entrega; faltan custodio independiente y 18 casos base admisibles. No abrir claves, respuestas ni material sellado. Los espejos son controles, no observaciones independientes.
- **H/I**: contraste focal y particiones de validación pendientes; las variantes sobre una misma serie no son réplicas independientes. Condición de abstención para autoridad indeterminada.

## Límites técnicos y contexto

- El motor conserva historia, protector y relaciones; las discrepancias de autoridad se investigan como problema causal, no como null que deba llenarse arbitrariamente. Un cruce local no otorga mando.
- Mantener huecos de hasta 96 h como interrupciones toleradas sin fabricar velas; una reapertura con pérdida de protector puede modificar el estado. Distinguir salto de apertura del cruce confirmado. No usar M1/M5 para ICT4.
- No repetir controles ya registrados; no modificar motor, D1/H4 operativo, producción, órdenes, umbrales ni reservas. Cohortes 2019–2023 y 2026 reservadas; no convertir 2024–25 de la misma fuente en prueba independiente.
- El repositorio es público. Los recibos bajo recibos_publicos son extractos agregados, no archivos originales bit a bit (ver manifiesto). Los scripts son material de inspección; algunos dependen de entradas locales, fuentes autorizadas o referencias de terceros no incluidas. Los documentos preservan rutas relativas de la entrega original que pueden no existir en el extracto. No se puede reproducir la historia sin los insumos.
- En intradía, 15.000 M15 son desarrollo/smoke test, no Fase 5 OOS. El resultado de F5 está bloqueado, incluida falta de calendario, bid/ask, comisión certificados, filtro NY y regla una posición/un intento. Bootstrap semanal, sensibilidad de costos, placebos y leakage están documentados; no convertir una variante ajustada en prueba confirmatoria.

## Preguntas sugeridas para Claude

Pedir una revisión crítica y una propuesta de solución reproducible, no una nueva auditoría genérica. Referir archivo, función, requisito y evidencia exactos:
1. ¿Cómo construir B2–B5 por identidad de origen y secuencia causal con V1, sin fusionar dos objetos por precio, y separar lo no observable? ¿Qué parte logra el script existente? ¿Qué campos mínimos faltan?
2. ¿Cómo acreditar completitud temporal del prefijo C sin confundir orden del recibo con orden real del mercado? ¿Qué límites insalvables tiene OHLC/M15 si los ticks crudos no son admisibles?
3. ¿Qué algoritmo o contrato puede distinguir D/E entre cruce local, pérdida de protector, relevo y nueva autoridad H4, sin usar una etiqueta retrospectiva como fuente independiente? Exigir prueba de causalidad y caso negativo.
4. ¿Cómo paralelizar los puntos que sí admiten datos existentes sin desproteger la dependencia experimental real? Proponer un próximo paso concreto por bloque, responsable e insumo de salida.
5. ¿Qué pruebas sintéticas y controles independientes faltan para aceptar B–F/H–I? No llamar PASS al trabajo de inventario, la coincidencia de hashes o una reejecución en la misma cohorte.
6. ¿Cómo validar los hallazgos intradía sin optimizar sobre el mismo desarrollo? Identificar fuga temporal, sesgo de selección, sensibilidad de costos, tamaño de muestra y condiciones de abstención.
7. Si una solución requiere dato inexistente, explicitar fuente/momento/criterio de independencia y qué puede avanzar mientras se consigue. No inventar observaciones ni pedir reapertura del ciego.

**Entrega deseada:** diagnóstico breve de causa, soluciones concretas ordenadas por dependencias, pseudocódigo adaptable al motor existente, pruebas de regresión y criterios de cierre; distinguir fallos técnicos de falta de evidencia. Señalar dónde se necesita material adicional.
