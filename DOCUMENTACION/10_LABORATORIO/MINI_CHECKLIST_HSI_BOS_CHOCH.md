# Mini-checklist HSI: clasificador jerárquico BOS / CHoCH

**Fecha:** 18-dic-2026 · **Responsable:** Dot, laboratorio ICT 4.0
**Plan padre:** [Plan fractal estructural](PLAN_FRACTAL_ESTRUCTURAL.md), F-02b a F-05a.
**Objetivo:** saber qué nivel cruzó el precio, si era interno o principal y qué
cambia por ello. Un quiebre interno no borra la tendencia principal. Perder
el nivel protegido principal abre una transición; no confirma un giro.

**Alcance:** EUR/USD y D1 → H4 → H1 → M15. Contexto de 2024 y desarrollo
vela por vela en 2025. Datos reservados cerrados hasta fijar su ventana,
versión y criterios; no considerar no visto ningún tramo ya inspeccionado.
Solo laboratorio, `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`.
Sin cambios a `main`, producción, MT5, órdenes ni publicación de velas.

## En orden de ejecución

- [x] **HSI-00 · Fijar el punto de partida.** Congelados C2, el paquete
  ciego de 84 fichas y los 259 cierres D1. El control geométrico de
  `bos.py.ref` de ICT2 se probó en cuatro marcos: coincidió en 6 de 24
  descartes D1 por cierre, lado y nivel. Commit local `30343cf`,
  194 pruebas. Esto acredita el control, no la jerarquía.
- [ ] **HSI-01 · Auditar qué se puede reutilizar.** Comparar ICT2
  `bos.py.ref` y `02_MSS_CHOCH.md.ref`, SMC3 `ict.py` y
  `poi_history.py`, Enterprise `fractal_analyzer_enterprise.py`,
  `pattern_detector.py` y documentación de CHoCH Memory, y los módulos
  ICT4 `estado_mercado.py` y `estructura_mitigacion.py`. Por candidato:
  ruta y commit, regla matemática, dependencias, licencia, instante en que
  se conoce el resultado, y decisión «reusar / adaptar / descartar».
  LuxAlgo, SMC Toolkit, SMC MCP y Smart Money Concepts quedan como
  referencias comparativas, no como instalaciones aprobadas. Sin copiar
  material de licencia incompatible, ni importar ventanas fijas como
  requisito; usar desplazamiento causal como hipótesis principal.
  **Cierre:** matriz de rescate y pruebas mínimas que detecten escrituras
  retrospectivas y resultados que dependan de velas futuras.
- [ ] **HSI-02 · Separar evidencia de decisión.** Registrar primero
  mecha/barrido, cruce al cierre, salto de reapertura o evidencia
  insuficiente. Después decidir si fue BOS o CHoCH interno/externo, cruce
  sin confirmar o reversión confirmada. El cruce debe referenciar un
  pivote conocido antes de la vela; si no hay autoridad o continuidad
  acreditable, abstenerse. **Cierre:** pruebas de mecha, cierre, salto,
  empate, pivote futuro y cruce de varios niveles en la misma vela.
- [ ] **HSI-03 · Construir las dos memorias por temporalidad.** Mantener
  estados interno y principal simultáneos, con vínculo al movimiento padre,
  máximos y mínimos protegidos, y referencia al último CHoCH de cada alcance.
  Guardar por separado autoridad, interacción y vigencia de cada nivel:
  tocar o cruzar no equivale a invalidar ni a «gastar» todos sus usos.
  **Cierre:** reconstrucción exacta al corte desde el grafo; el quiebre
  interno no mueve el ancla principal, el externo la pone en transición
  y un giro exige una nueva estructura confirmada. Probar ambos sentidos.
- [ ] **HSI-04 · Resolver el contraste ciego sin ajustar a sus etiquetas.**
  Congelar rúbrica y dictámenes antes de abrir la clave: 24 descartes sin
  BOS, 8 BOS, 32 controles y 20 cortes de régimen. Después cotejar los
  259 cierres D1 contra C2. Revisar expresamente los 24 descartes, las
  seis rachas de espera y la racha de 67 cierres etiquetados como rango.
  Si hay desacuerdo, guardar evidencia e «indeterminado» cuando proceda;
  no usar la salida de C2 como verdad. **Cierre:** matriz con aciertos,
  falsos giros externos, continuaciones omitidas, abstenciones y
  demora entre conocimiento y confirmación. Sin cuota de días con sesgo.
- [ ] **HSI-05 · Reproducir y comprobar motor, gráfica y replay.**
  Corridas D1, H4, H1 y M15 con las mismas velas cerradas. Recomputar
  cortes por prefijo; exigir cero lecturas futuras o reescrituras y
  resultados idénticos al reiniciar. La gráfica consume el resultado
  del candidato: BOS/CHoCH como líneas, FVG como zona; no recalcula
  señales. **Cierre:** mismo ID, instante, nivel, etiqueta y vigencia en
  los tres consumidores; sesgo, momentum, fase y protección por separado.
- [ ] **HSI-06 · Congelar para validación, sin promover.** Registrar SHA,
  hashes de datos y salidas, parámetros, rúbrica, criterios de mejora y
  ventana realmente reservada antes de abrirla. La revisión es
  independiente; una prueba técnica verde no certifica que el
  clasificador interpreta bien el mercado. **Cierre:** recibo de
  congelación y comparación independiente reproducible. Sin despliegue.

## Qué guardar al marcar cada casilla

Añadir a la bitácora y al plan padre: ID, fecha, versión o SHA, comando
reproducible, fuente y hash, período, marco, conteo con denominador, fallos
y siguiente paso. El grafo de mercado guarda hechos al corte; Engram y
Graphify documentan decisiones y dependencias, no sustituyen ese grafo.
**Siguiente casilla:** HSI-01. HSI-04 puede preparar la revisión en
paralelo sin enseñar la clave ni publicar datos.
