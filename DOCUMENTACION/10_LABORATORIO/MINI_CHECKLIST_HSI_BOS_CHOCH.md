# Mini-checklist HSI: clasificador jerárquico BOS / CHoCH

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

**H4 al 20-dic-2026.** [Frontera, protector y autoridad](#h4--frontera-protector-y-autoridad). El relevo sigue sin acreditarse.

**Fecha:** 18-dic-2026 · **Responsable:** Dot, laboratorio ICT 4.0
**Plan padre:** [Plan fractal estructural](PLAN_FRACTAL_ESTRUCTURAL.md), F-02b a F-05a.
**Objetivo:** saber qué nivel cruzó el precio, si era interno o principal y qué
cambia por ello. Un quiebre interno no borra la tendencia principal. Perder
el nivel protegido principal abre una transición; no confirma un giro.

**Alcance:** EUR/USD y D1 → H4 → H1 → M15. Contexto de 2024 y desarrollo
vela por vela en 2025. Datos reservados cerrados hasta fijar su ventana,
versión y criterios; no considerar no visto ningún tramo ya inspeccionado.
Solo laboratorio, `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`.
Se versiona el laboratorio en `main` de GitHub; eso no activa producción.
Sin cambios en MT5, órdenes ni publicación de velas.

## En orden de ejecución

- [x] **HSI-00 · Fijar el punto de partida.** Congelados C2, el paquete
  ciego de 84 fichas y los 259 cierres D1. El control geométrico de
  `bos.py.ref` de ICT2 se probó en cuatro marcos: coincidió en 6 de 24
  descartes D1 por cierre, lado y nivel. Commit local `30343cf`,
  194 pruebas. Esto acredita el control, no la jerarquía.
- [x] **HSI-01 · Auditar qué se puede reutilizar.** Comparar ICT2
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
- [x] **HSI-02 · Separar evidencia de decisión.** Registrar primero
  mecha/barrido, cruce al cierre, salto de reapertura o evidencia
  insuficiente. Después decidir si fue BOS o CHoCH interno/externo, cruce
  sin confirmar o reversión confirmada. El cruce debe referenciar un
  pivote conocido antes de la vela; si no hay autoridad o continuidad
  acreditable, abstenerse. **Cierre:** pruebas de mecha, cierre, salto,
  empate, pivote futuro y cruce de varios niveles en la misma vela.
- [x] **HSI-03 · Construir las dos memorias por temporalidad.** Mantener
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
- [x] **HSI-05 · Reproducir y comprobar motor, gráfica y replay.**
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
**Siguiente requisito:** recibir el dictamen independiente HSI-04 y acreditar la ventana reservada para HSI-06. El replay técnico HSI-05 ya pasó.

## HSI-01: dictamen de rescate (18-dic-2026)

**Resultado:** reutilizar la memoria causal de ICT4; adaptar la separación
entre toque, mecha y cierre de ICT3. Ningún detector externo o Enterprise
se importa al camino de decisión. La casilla cierra la auditoría, no valida
el futuro clasificador ni confirma los 84 casos.

| Fuente fijada | Regla, dependencias y momento en que se conoce | Decisión |
| --- | --- | --- |
| ICT2 `f453bf2`: `detectors/bos.py`, `docs/ict/02_MSS_CHOCH.md` | Pandas/NumPy. Pivote confirmado tras la ventana derecha y cruce por cierre contra el pivote anterior. El documento separa continuación, aviso y giro confirmado. | **Reusar** vocabulario y control ya probado en 2025. No trasladar conteos fijos, ATR ni ventanas de barridos. |
| [SMC3 `ict.py`](https://github.com/vjack666/SMC3.0/blob/e170b53f3cdef8b172b8459d78844b4636304152/ict.py) | Pandas, MT5 y motor ICT2 fijado a `f453bf2`. Corte común D1/H4/H1/M15. El sucesor puede ser la primera prueba de que una vela ya cerró, incluso si su cierre nominal es anterior. | **Adaptar** el corte común conservando ambas horas. No importar MT5 ni contar ICT3 como un detector independiente de ICT2. |
| [SMC3 `poi_history.py`](https://github.com/vjack666/SMC3.0/blob/e170b53f3cdef8b172b8459d78844b4636304152/poi_history.py) | MT5, `ict` y `diario`. Distingue contacto, mecha y cierre, y busca el BOS de la pierna sin pasar la confirmación de la zona. El historial completo contiene interacciones posteriores al nacimiento. | **Adaptar** solo reglas de interacción y vínculo; emitir cada interacción al cierre que la prueba. No usar el resumen final como estado histórico. |
| [Enterprise fractales](https://github.com/vjack666/ict-engine-v6.0-enterprise-sic/blob/e3b6555bc643bc25f8fe85fc9375fb66e7853c3c/01-CORE/ict_engine/fractal_analyzer_enterprise.py) | Datos tabulares y módulos Enterprise. Evalúa izquierda/derecha y guarda el pivote como confirmado con la hora de origen. Algunos caminos usan reloj del equipo. | **Descartar** como detector directo. Solo geometría de control si el adaptador separa origen y cierre de confirmación, excluye clasificación no auditada y elimina reloj del equipo. |
| [Enterprise `pattern_detector.py`](https://github.com/vjack666/ict-engine-v6.0-enterprise-sic/blob/e3b6555bc643bc25f8fe85fc9375fb66e7853c3c/01-CORE/ict_engine/pattern_detector.py) (también inspeccionado el homónimo `01-CORE/analysis/`) | Integración, logger y memoria Enterprise. En `01-CORE/ict_engine/` el BOS/CHoCH básico usa longitud de la tabla, último cierre y reloj del host, sin probar ruptura de un nivel. El homónimo de analysis sí busca máximos y mínimos con ventana centrada de cinco velas y guarda la hora de origen; también conecta estadísticas históricas con la confianza. No atribuir la fórmula por longitud a ambos módulos. | **Descartar** ese punto de entrada y sus bonos como clasificadores de evidencia causal. |
| [Enterprise memoria CHoCH](https://github.com/vjack666/ict-engine-v6.0-enterprise-sic/blob/e3b6555bc643bc25f8fe85fc9375fb66e7853c3c/01-CORE/memory/choch_historical_memory.py) y [guía](https://github.com/vjack666/ict-engine-v6.0-enterprise-sic/blob/e3b6555bc643bc25f8fe85fc9375fb66e7853c3c/DOCS/GUIA_TECNICA_CHOCH_INTEGRACION_FVG_BOS_MSS.md) | Archivo de memoria y módulos Enterprise. Encuentra casos por símbolo, marco y nivel sin corte temporal; el éxito aprendido después puede sobrescribir un registro anterior. | **Descartar** buscador, caché y bono para el replay. Conservar la idea de identidad y contexto, con altas y resultados como registros distintos. |
| ICT4 `30343cf`: `04_MOTOR_TECNICO/Memoria/estado_mercado.py` | Biblioteca estándar y contrato de velas. Eventos con ID estable, `origin_time`, `available_at` y padre; un reductor conserva una sola estructura activa por marco. | **Reusar** cronología y restauración al corte. **Adaptar** estados por alcance; conservar D1 como contexto, no veto. |
| ICT4 `30343cf`: `10_LABORATORIO/Experimentos/estructura_mitigacion.py` | Python sin dependencias externas directas. Cierre sobre nivel conocido, CHoCH como aviso, par de pivotes fresco para giro. Un único registro `spent` puede afectar usos posteriores. | **Adaptar** la regla causal y separar interacción de vigencia; sin usar `spent` como baja global. |
| [SMC Toolkit `812de85`](https://github.com/Louisjzhao/smc-toolkit/tree/812de852f0e0a6bf454720d0ea11ad5c7c64b4ef) | MIT, NumPy/Pandas. Dos escalas 40/5 pero `core.py` usa `shift(-size)` y propaga el pivote desde origen. | **Concepto**, sin instalar: dos escalas no bastan para demostrar jerarquía ni causalidad. |
| [SMC MCP `719862b`](https://github.com/AkhileshSelvan/smc-mcp/tree/719862b404ec4bd4d52b3bfa4c39ef0c034bb654) | MIT. Núcleo estructural usa biblioteca estándar y retrasa pivote a `i + lookback`, pero decide por cierre más allá del nivel, usa una sola tendencia y cambia dirección tras CHoCH. | **Referencia geométrica**, no autoridad interna/externa. No instalar MCP ni activar fuentes externas. |
| [Smart Money Concepts `1b62fd6`](https://github.com/joshyattridge/smart-money-concepts/tree/1b62fd6c41e1f508e7ed76831a039fa4c82d42f6) | MIT, NumPy/Pandas. Pivotes con ventana hacia delante y asignación retrospectiva; relaciones entre extremos útiles como contraste conceptual. | **Descartar** la salida nativa en replay causal; no importar ni ajustar con su salida. |
| [LuxAlgo, indicador público](https://www.luxalgo.com/library/indicator/smart-money-concepts-smc/) | Pine Script; documentación distingue BOS/CHoCH de swing e internos. No se incorporó código ni se verificó paridad causal por prefijos de una versión fijada. | **Concepto visual solamente**; sin asumir licencia para redistribución o reuso. |

Repositorios históricos propios: no se halló licencia raíz en los árboles
fijados de ICT2, SMC3 ni Enterprise. La auditoría local no autoriza
redistribución. Para ICT4 se reutiliza código ya presente en el laboratorio.
Se conservaron 41 archivos consultados como referencias no ejecutables,
con commit y SHA-256 por archivo en
`10_LABORATORIO/Backtesting/Local/Metodologia_Causal_C2/hsi01-fuentes-v1/manifest.json`.

**Trampas reproducidas sobre el reloj y la memoria reales de ICT4:** pivote
con origen en vela 5 no visible al cierre 6 y visible al cierre 7; un objeto
resuelto en vela 12 permanece vigente al corte 10 aun cargando todo el
historial. Ambos fallan deliberadamente si se usa la hora de origen como
hora de conocimiento. El ensayo inicial del segundo control miraba el
campo equivocado del resumen; se corrigió para consultar `objects_total`,
sin cambios de motor. Las pruebas son sintéticas, no una certificación
de los legados. Los 85 prefijos históricos de F-02b son evidencia
separada de C2 y no se vuelven a contar aquí.

Prueba dirigida:
`python -B -m unittest discover -s 11_CALIDAD_AUDITORIA/Pruebas_Unitarias -p test_hsi01_causalidad_legados.py -v`.
Siguiente tras HSI-01: **HSI-02**, registrar primero la evidencia de la vela sin
convertir automáticamente un cruce en BOS.

## HSI-02: evidencia al cierre, separada de la estructura

Implementado solo en laboratorio: `10_LABORATORIO/Experimentos/evidencia_cruce_hsi.py`.
Primero guarda evidencia por nivel conocido: toque, mecha, cruce al cierre,
salto de apertura, ausencia de interacción o evidencia insuficiente.
El cruce requiere cierre estrictamente más allá: igualdad no rompe.
Una reapertura sin continuidad acreditada no autoriza un cruce al
cierre; si abre del otro lado, se registra el salto y si el rango
permite **observar** regreso al otro lado, no la trayectoria de ticks.
Un hueco no verificado se conserva como insuficiente. No se cambia
sesgo, vigencia ni jerarquía aquí.

| Marco | Cruces al cierre | Saltos | Insuficiente |
| --- | ---: | ---: | ---: |
| D1 | 10 | 0 | 2 |
| H4 | 91 | 1 | 4 |
| H1 | 377 | 11 | 0 |
| M15 | 1.538 | 25 | 1 |

Muestra: 2.060 eventos BOS/CHoCH/REOPEN_JUMP ya emitidos por C2 en el
desarrollo 2025. No es un censo de toques ni una medida de acierto.
Entre los eventos aceptados por C2, 14 abrieron del otro lado y siete
quedaron sin evidencia de continuidad según la regla HSI-02. Son
discrepancias para revisar, no una sentencia de que C2 falló en 21 casos.
La regla es simétrica y conserva dos resultados si una vela interactúa
con dos niveles. Las pruebas cubren igualdad, mecha, salto, hueco,
repetición y extensión con pivotes futuros, sin leer el tramo reservado.

Reproducir con el ejecutable, el grafo sellado C2 y una carpeta de
salida local. El recibo agregado `recibo_hsi02.json` incluye SHA-256 de
fuente y flujo por marco. No publicar el grafo ni las velas.
Las dos memorias, el nivel protegido correcto y los dictámenes siguen
pendientes en HSI-03 y HSI-04.

## HSI-03: dos memorias y parentesco causal (laboratorio)

La memoria **principal** es la lectura C2 congelada, no una etiqueta
independiente. La **interna** usa desplazamiento a la mitad de la escala
2024 de cada marco como hipótesis registrada, sin conteo fijo ni ajuste
para forzar señales. Busca pivotes posteriores al BOS padre, conocidos
antes de la apertura. Solo procesa un cierre dentro del corredor formado
por la protección externa y el siguiente extremo externo confirmado.
Sin corredor o continuidad suficiente, no inventa una ruptura.

Un cruce sobre la protección interna abre una transición del hijo, no
cambia la memoria principal. El giro interno exige un par fresco
posterior a la advertencia y otro cierre de confirmación. El padre y
ambos niveles guardan identidad y momento de conocimiento; un padre
nuevo o perder el corredor suspende/reinicia la lectura interna, sin
borrar la referencia al último CHoCH. Una repetición del mismo BOS se
evita dentro del mismo padre, no mediante consumo global.

| Marco | Cierres 2025 | Corredor previo conocido | BOS internos | CHoCH internos | Cierres internos contra principal | Prefijos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D1 | 259 | 57 | 0 | 0 | 0 | 14 |
| H4 | 1554 | 504 | 2 | 0 | 4 | 16 |
| H1 | 6214 | 2448 | 9 | 2 | 16 | 25 |
| M15 | 24855 | 10276 | 41 | 13 | 155 | 23 |

Se restauraron **32,882 cierres** desde el diario
y se regeneraron **78 prefijos** sin información
posterior. La capa nueva no alteró ningún estado o ancla principal; es
un control de aislamiento, no prueba de que C2 acierta. Los casos
sintéticos sí muestran las dos direcciones simultáneas en los cuatro marcos.

**Límite D1:** hubo 57 cierres con corredor previo,
39 continuos que cerraron dentro, y
18 con un pivote admitido por lado; ninguno
tuvo dos admitidos por lado para iniciar esa estructura. No hubo BOS
interno D1 con esta regla en 2025. No se relaja la regla para rellenarlo.
El primer prototipo conservaba estados fuera del corredor y repetía
algunos cruces sobre el mismo pivote. En el candidato corregido los BOS
internos bajaron de 65 a 52 y los avisos de 18 a 15;
no se interpreta la diferencia como mejora de acierto.

Ejecutable `10_LABORATORIO/Experimentos/memoria_jerarquica_hsi.py`,
grafo y panel HTML privados en
`10_LABORATORIO/Backtesting/Local/Metodologia_Causal_C2/hsi03-memoria-v4`.
El panel dibuja únicamente los estados ya emitidos. Nada se conecta al
motor activo. HSI-04 mantiene pendiente el dictamen ciego de los 84
casos, el contraste de los 259 cierres y la evaluación de qué niveles
merecen autoridad. No se abrió la reserva.

## HSI-04 a HSI-06: contraste ciego, replay y congelación

### HSI-04 — listo para revisar, no cerrado

Preparadas **84 fichas D1 sin etiquetas del motor** (24 descartes sin BOS,
8 BOS, 32 controles sin consumo y 20 cortes de régimen). Los 259 cierres
tienen plantilla separada; no se debe entregar la tabla C2 como una
respuesta de referencia. Las fichas solo muestran velas ya cerradas al
corte y, cuando corresponde, el nivel que se examina. La clave queda
separada. La recepción exige etiquetas y razones para todas las filas,
identidad declarada y manifestación explícita de independencia; el
programa comprueba integridad, pero no puede acreditar independencia
por sí solo. No encontré dictámenes independientes entregados. No se
ajustaron reglas ni se abrieron respuestas por adelantado.

Local en `10_LABORATORIO/Backtesting/Local/Metodologia_Causal_C2/hsi04-revision-v2`:
`FICHAS_CIEGAS_PRIVADO.html`, `259_CIERRES_D1_PRIVADO.html` y
`PLANTILLA_ENTREGA_PRIVADA.json`. El panel diario se construyó
solo con velas D1, sin leer estados del motor; el zoom de 60 velas
es presentación, no regla ni horizonte fijo del clasificador.
Ejecutable: `revision_ciega_hsi04.py` (`prepare` → `lock` → `compare`).
La comparación reporta por separado desacuerdo, falta de evidencia y
sesgos opuestos u omitidos; la tabla mecánica no equivale a precisión
estructural.

### HSI-05 — paridad técnica del laboratorio

El candidato emite la ficha al cierre con sesgo, momentum, fase y
protección separados. La gráfica y el replay reciben la misma ficha:
no recalculan BOS/CHoCH ni zonas. BOS y CHoCH son líneas horizontales;
FVG es un rectángulo con dos precios, visible desde el cierre que lo
confirma y retirado al invalidarse o perderse cobertura. Una
invalidación posterior no se incluye en el paquete previo. El
reproductor avanza por cierres de un mismo clip, con Play/Pausa y tres
velocidades. No se cambió el visor público ni se modificó producción.

**101 cortes reales del desarrollo en 20 clips:** 20 D1, 21 H4, 30 H1
y 30 M15. Cada escena se reprodujo con el archivo completo y con solo
el prefijo hasta ese cierre; IDs, precios, vigencia, geometría y
campos de estado coincidieron. Se verificó la navegación en Chromium
local sin red. La primera ejecución con Edge no entregó un
veredicto y dejó un bloqueo temporal de perfil; se repitió con el
Chromium de laboratorio. No son 101 dictámenes de acierto ni toda
la serie. El resultado solo acredita paridad de este visor aislado.

Ejecutables: `replay_paridad_hsi05.py` y `probar_replay_hsi05.py`.
Visor local:
`10_LABORATORIO/Backtesting/Local/Metodologia_Causal_C2/hsi05-paridad-v2/REPLAY_HSI05_PRIVADO.html`.
Se publica código y evidencia agregada, no el HTML con las velas.

### HSI-06 — bloqueo de reserva

[Manifiesto fijo del candidato de desarrollo](Evidencias/CONGELACION_HSI06_DESARROLLO.json): código de07f1f.

El manifiesto del candidato de desarrollo fija la fuente C2, el código,
la escala 2024, el contraste 2025, los hashes del replay y las pruebas.
`allow_holdout=false` y la ventana se deja vacía: aún faltan el dictamen
ciego y evidencia de qué fechas, fuentes y exportaciones no se
inspeccionaron. No se usa 2026 entero por defecto. No hay acceso a la
reserva ni autorización de producción.

### Control adicional D1: orden de selección de pivotes

En los mismos 39 cierres continuos dentro del corredor de desarrollo,
se comparó guardar dos pivotes y filtrar después frente a filtrar los
pivotes conocidos del mismo padre y segmento antes de guardar dos.
La segunda regla recuperó dos por lado en **2 de 39 cierres** (7 y 8 de
mayo, eje bróker), pero en ambos el precio ni siquiera tocó el mínimo
interno que debía romper. Resultado: **0 BOS en ambas lecturas**.
El mismo máximo ajeno al corredor desplazaba un pivote apto; la
evidencia no decide si ese extremo debería reiniciar la secuencia.
Corrige la explicación del cero: sí podía haber dos pivotes por
lado, pero no una ruptura en esos cortes. Contrafactual solo local de
diagnóstico, sin modificar candidato congelado, fichas ni reserva.

### Revisión independiente preliminar: paquete de trabajo

Rubén confirmó a GPT como revisor independiente y conservará
el control de la entrega. La versión de trabajo queda fijada en
`de07f1f`. El paquete privado contiene 84 fichas, 259 cierres D1 con
cortes causales, contexto 2024, rúbrica fija, plantilla vacía y
un manifiesto SHA-256. No contiene decisiones ni salidas del candidato,
respuestas, clave ni velas posteriores al corte de cada ficha.

El encargo es reconstruir la estructura en D1 sin ayuda de las
decisiones del candidato: explicar el embudo de admisión, detectar
dependencia circular entre alcances, probar autoridad de niveles,
reconstruir la estructura interna dentro de sus límites y justificar
las abstenciones. La clave permanece separada hasta bloquear todos los
dictámenes. HSI-04 y HSI-06 siguen abiertos. No se modifica el
candidato congelado ni se abre la reserva.

### HSI-04: contraste recibido y experimento sin condicionar la detección al corredor

**Reproducción.** Ejecutado el Python de contraste del revisor con los
mismos prefijos y solo una adaptación de rutas. Coinciden las etiquetas
de las 84 fichas y los 259 cierres. Reportó 175 cierres direccionales
(130 alcistas y 45 bajistas), 24 direcciones opuestas dentro del mismo
marco, 14 avisos internos, 5 posibles rupturas externas y 40 fichas
indeterminadas. Son etiquetas exploratorias: el revisor declaró no
tener independencia ciega absoluta, ya conocía los agregados y su
plantilla conserva `independent_attestation=false`. Por tanto no se
sella como dictamen final ni se abre la clave.

**SHA-256: no hubo corrupción.** El hash `37efe14b…` corresponde a
`MANIFIESTO_SHA256.json` (lista de integridad del ZIP); `4a41afa4…`
corresponde al manifiesto de identidad de revisión que la plantilla
devuelta debe conservar. Se comprobaron los 351 miembros listados, la
identidad de la plantilla y la huella del ZIP original. No se deben
igualar hashes de objetos distintos ni cambiar la plantilla sellada.

**Experimento reproducible:** `contrastar_fractales_sin_corredor_hsi.py`
sobre D1 EUR/USD, contexto 2024 y los 259 cierres de desarrollo 2025.
Detecta cada escala sin consultar la otra; solo después intenta unir
el evento interno con un padre y una protección ya conocidos.
Ventanas 5+5 y 2+2, o desplazamiento con escala congelada 2024 y su
mitad. Ambos detectores usan la misma máquina de estados causal, no
las etiquetas del revisor; un cierre contra un ancla no confirma giro
por sí solo. Límites de calendario no acreditados no se tratan como
cruces continuos. Se reconstruyeron los 259 prefijos por método y
las dos escalas de cada uno (1.036 reconstrucciones de capa).

| Lectura D1 | Principal direccional | Interna direccional | Direcciones opuestas | BOS / CHoCH internos |
| --- | ---: | ---: | ---: | ---: |
| HSI congelado con corredor C2 | 89 | 0 | 0 | 0 / 0 |
| Geometría del revisor, otro método de estado | 175 | 157 | 24 | No comparable |
| Ventanas fijas + máquina experimental | 190 | 151 | 46 | 10 / 2 |
| Desplazamiento + máquina experimental | 119 | 132 | 0 | 10 / 1 |

La geometría del revisor asigna dirección interna a 157 cierres a partir
del recuento reproducido, no a partir de una señal de BOS.
Los 190 cierres direccionales de la variante fija son todos alcistas;
en 30 el C2 congelado era bajista. No se elige por mayor cobertura.
El desplazamiento tuvo cero direcciones opuestas en la lectura
simultánea, aunque sí detectó BOS internos.

Al aplicar **a posteriori** el mismo corredor C2 a los mismos diez
BOS internos de cada variante, en ambas lecturas nueve no tenían
corredor y uno cayó fuera. Es evidencia directa de un cuello de botella
en estos candidatos, no prueba de que existieran diez rupturas
estructurales válidas ni de que el corredor sea la única diferencia.
Entre ambas variantes coinciden cinco eventos por cierre, tipo y precio:
cuatro BOS y un CHoCH. Ninguno tuvo corredor C2. En los cuatro BOS
las variantes difieren en el precio del nivel que protegería el
movimiento; solo el CHoCH comparte nivel protegido. El enlace con el padre experimental
solo fue posible en cuatro BOS de la fija y uno del desplazamiento.
Se conserva como evidencia el resto sin otorgarle poder para cambiar
la protección principal.

**Siguiente prueba de laboratorio:** comparar los cinco eventos comunes
y los desacuerdos contra la validez del ancla, separando estructura
observada, autoridad y falta de evidencia. Mantener las variantes
aisladas de producción. Sin clave abierta, candidato congelado sin
cambios, sin reserva, HSI-04 y HSI-06 abiertos.

## SLA · Autoridad causal de niveles estructurales (D1 primero)

Extensión de HSI, no sustitución. Investiga por qué un nivel merece
proteger una estructura; no busca aumentar la cantidad de señales.
Control congelado sin cambios, 2024 como contexto y 259 cierres D1
de 2025 para desarrollo. Las 84 fichas siguen siendo evidencia
exploratoria y no etiquetas verdaderas por defecto.

- [x] **SLA-01** Trazar los cuatro BOS comunes por cierre, tipo y precio.
- [x] **SLA-02** Trazar el CHoCH común y verificar su nivel y disponibilidad.
- [x] **SLA-03** Explicar la discrepancia de protección en los cuatro BOS.
- [x] **SLA-04** Reconstruir el movimiento causal completo: origen, impulso, ruptura y posible padre; no solo el pivote.
- [x] **SLA-05** Distinguir autoridad interna, externa y no determinada con evidencia de invalidación y controles.
- [x] **SLA-06** Explicar la falta de sesgo bajista de la variante fija en D1.
- [x] **SLA-07** Explicar por qué el desplazamiento no muestra direcciones opuestas en D1.
- [x] **SLA-08** Comparar hipótesis causales de autoridad: origen del swing, origen del impulso, confirmación por ruptura y ausencia de corredor; abstenerse si falta evidencia.
- [x] **SLA-09** Registrar adquisición, parentesco, reemplazo, suspensión e invalidación en grafo inmutable por corte.
- [x] **SLA-10** Repetir los 259 cierres D1 con el clasificador SLA y probar invariancia por prefijo.
- [x] **SLA-11** Contrastar contra las 84 fichas sin tratar su dictamen exploratorio como verdad.
- [ ] **SLA-12** Extender a H4/H1/M15 solo después de resolver la lectura D1.
- [ ] **SLA-13** Verificar paridad del nuevo grafo con la gráfica y el replay.
- [ ] **SLA-14** Obtener dictamen independiente; no abrir reserva ni clave antes de sus condiciones.

#### Criterios pendientes de recuperación de autoridad D1

SLA-10 y SLA-11 siguen **verificadas en desarrollo** por su contraste y
recibo existentes. Estos criterios amplían la aceptación, no añaden tareas al
conteo SLA ni sustituyen la evidencia anterior.

**SLA-10 · Suspensiones y recuperación**
- [ ] Trazar todas las suspensiones D1, su pivote y causalidad; distinguir
  reaperturas esperadas por calendario (sin asumir que el bróker las confirmó)
  de huecos de origen desconocido y tramos continuos.
- [ ] Separar conservación como referencia, reactivación efectiva,
  sustitución e invalidación. Un retesteo sin BOS válido no reactiva;
  un BOS posterior a una invalidación, si tiene fundamento propio, otorga
  autoridad nueva. No retrotraer efectos al hueco.
- [ ] Comparar ventanas fijas y desplazamiento en los 259 cierres diarios
  de desarrollo, con línea base congelada y prefijos independientes. Separar
  origen, confirmación y evidencia de un trayecto posterior a la pausa:
  la fecha de confirmación por sí sola no acredita continuidad.

**SLA-11 · Casos y controles**
- [ ] Reevaluar los cinco BOS internos candidatos sobre el pivote de un
  padre suspendido (cuatro fijos, uno por desplazamiento); explicar qué
  acredita o impide la reactivación y el efecto sobre el hijo.
- [ ] Contrastar las 84 fichas existentes sin usar sus etiquetas para
  ajustar reglas ni como verdad de referencia. Registrar abstenciones.
- [ ] Probar falsas reactivaciones e invalidaciones con controles
  alcistas y bajistas: salto sin cierre válido, retesteo sin BOS, pivote
  anterior a la pausa confirmado después, movimiento nuevo acreditado y
  BOS posterior a una invalidación.

**SLA-13 · Integración y regresión**
- [ ] Verificar paridad por corte entre motor de laboratorio, grafo MSG V2,
  visor y replay: misma identidad de asignación, momento efectivo, evidencia
  y motivo. Distinguir visualmente reanudación y autoridad nueva.
- [ ] Repetir la base de 224 pruebas y añadir pruebas causales, de regresión
  y de reinicio para las transiciones de recuperación. No extender a otros
  marcos mientras D1 no se resuelva.

**SLA-14 · Validación independiente**
- [ ] Obtener un dictamen independiente sobre las reglas de recuperación,
  con controles positivos y negativos, sin revelar la clave sellada ni
  abrir la reserva. No certificar solo por cobertura o por el contraste
  exploratorio.

**Observación inicial (base `c5c6801`, 259 cierres por método).**
El diario MSG registra cuatro suspensiones de autoridad externa en
ventanas fijas y siete por desplazamiento, todas asociadas a reaperturas
semanales esperadas sin verificar. Son eventos de suspensión, no el
número de pausas del histórico. Ventanas fijas registra una reanudación
externa, y desplazamiento ninguna. En la reanudación observada, el
pivote objetivo nació antes de la última pausa: la confirmación
posterior pasó la regla vigente. Es un caso para contrastar la regla,
no una falsa reactivación ya dictaminada. La regla y el candidato
congelado siguen intactos.

**Contraste de recuperación (solo desarrollo).**
En el auditor existente, añadir `--compare-recovery` y usar un
archivo de salida privado distinto. Se lee el mismo SQLite y se
reproduce la proyección MSG V2 sellada sin cambiarla. El filtro
experimental exige que el origen del objetivo del BOS no sea anterior
a la última reapertura observada. No basta confirmar el pivote tarde;
el filtro no demuestra que su protección se mantuviera durante el hueco.

- Ventanas fijas: reanudaciones de 1 a 0; cambió la elegibilidad del
  sesgo externo en 3 de 259 cierres. Desplazamiento: 0 a 0, sin
  diferencias de elegibilidad.
- Ningún cambio interno, en el estado suspendido de los cinco padres
  candidatos, ni en el dictamen de las 84 fichas por método.
- Pasaron 518 prefijos causales del contraste experimental y 226 pruebas
  de regresión, incluidas comprobaciones simétricas del origen y de
  otorgamiento nuevo tras invalidación. No se persiste el diario
  experimental ni se reemplazan el grafo o visor vigentes.
- No es una regla certificada: impide una reanudación dudosa, pero no
  resuelve los cinco bloqueos. Falta contrastar evidencia afirmativa
  de recuperación y falsas invalidaciones usando tramos observados,
  verificar paridad de la futura integración y obtener dictamen independiente.

**Prueba afirmativa e invalidaciones (solo desarrollo).** Ejecutar el
mismo auditor con `--compare-authority-proof` y salida privada distinta.
La prueba exige un BOS propio admitido, objetivo nacido tras reabrir,
un pivote de apoyo confirmado antes de la ruptura y velas D1 consecutivas
desde que reabre, sin pasar el nivel protegido. Eso solo acredita el
segmento observado posterior a la pausa; no el trayecto durante el hueco.
Un retesteo sin BOS no reactiva. Tras invalidación, un BOS posterior
admitido solo puede otorgar autoridad nueva.

- **Reactivación:** los controles sintéticos alcista y bajista separan
  evidencia nueva, ruptura del nivel y hueco residual. En 259 cierres
  por método no se encontró una reactivación que pasara la prueba.
  No cambian los cinco BOS internos ni las 84 observaciones por método.
- **Invalidación externa:** desplazamiento emitió dos sobre protecciones
  suspendidas; ambas tienen cruce propio confirmado al cierre de una
  vela continua y referencia al mismo pivote. Ventanas fijas no emitió
  ninguna. Las tres invalidaciones internas son sobre niveles de
  alcance no acreditado, no pérdida de autoridad interna activa.
- El auditor también buscó cruces no registrados mientras el nivel
  estaba suspendido. Ninguno de los cruces de cierre estrictos quedó
  sin su invalidación en esta muestra; las pausas no verificadas
  permanecen como evidencia insuficiente. Un salto de apertura no
  prueba ruptura en el hueco (control simétrico).
- 228 pruebas de regresión y 518 prefijos independientes del contraste.
  Se verificó la igualdad del diario y la proyección MSG V2 vigentes
  contra los artefactos sellados. No se altera el visor ni se acredita
  paridad de una integración futura.

No hay un positivo histórico para ratificar la regla de reactivación.
No certificar ni ampliar marcos sobre estos controles sintéticos. Para
validar falta evidencia independiente sobre un caso real positivo,
controles negativos y el sentido de las dos invalidaciones, sin
usar reserva antes de sus condiciones.

**Calendario y continuidad de 2025 (SLA-10/11; base `38dee4f`).**
El auditor existente, con `--compare-calendar`, cotejó 259 cortes D1
de desarrollo de EUR/USD, individualizando 54 fronteras con M15 del
mismo SQLite sellado. El recibo privado retiene la identidad y el
estado de ambos alcances antes y después de cada frontera en los dos
métodos. Se mide la ausencia de aperturas M15 entre el fin **nominal**
del último tramo y la siguiente apertura, no con `closed_by`, que
puede saltar al siguiente corte. El eje empleado es de bróker, no UTC.

- **52** bordes viernes→lunes muestran exactamente 48 horas sin
  aperturas M15. Son compatibles con la pausa semanal, no certificados.
  La [FAQ de Forex Club](https://www.fxclub.org/faq/kak-rabotaet-forex-club)
  publica en GMT una pausa general de 48 horas en verano y 49 en invierno:
  no cabe convertir automáticamente la serie al horario de esa página.
- Los otros dos bordes coinciden por fecha con **Año Nuevo**
  (26 horas sin aperturas) y **Navidad** (24 horas) en el eje de origen.
  Los avisos fechados de [diciembre 2024](https://libertex.org/news/trading-hours-change-due-upcoming-holidays-46)
  y [diciembre 2025](https://libertex.org/news/trading-hours-change-19)
  anuncian cierres de Forex en esos festivos. Son corroboración de la
  explicación, no prueba de horas exactas de EUR/USD en el servidor demo.
  Las dos fronteras siguen sin acreditación y fuera de la excepción.
- [MetaQuotes](https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade)
  documenta sesiones por día semanal; no equivale a un calendario histórico
  de las excepciones de este servidor. Tampoco se generalizó el test de
  reloj del 18-dic-2026. Fuentes públicas consultadas 18-dic-2026.

**Sensibilidad, no propuesta de activación.** Si se supone que las
52 pausas semanales fueron programadas, la alternativa conserva solo
protecciones externas ya activas cuando el extremo observado en la
primera D1 cerrada no sobrepasa el nivel. No transforma el salto en BOS,
no devuelve autoridad ya suspendida, no presupone continuidad durante
la pausa y no cambia el clasificador base.

| Método | Suspensiones externas base → simulación | Cortes que cambian elegibilidad externa / interna | Padres de los cinco BOS |
|---|---:|---:|---|
| Ventanas fijas | 4 → 1 | 142 / 13 | 4 pasan de suspendidos a activos solo en simulación |
| Desplazamiento | 7 → 0 | 77 / 4 | 1 pasa de suspendido a activo solo en simulación |

Cambian 2 fichas del contraste fijo y 4 del de desplazamiento, entre
las 84 por método. Eso mide sensibilidad a la política, no exactitud.
Mirar cobertura no permite elegir política. El paso de suspensión a
conservación elimina un motivo de bloqueo condicional; no certifica
los cinco BOS ni acredita que hayan ocurrido cinco reactivaciones.
Sin datos de reserva, cambios al visor o al candidato operativo. Antes
de promover, falta el horario histórico fechado del mismo servidor
MT5 demo y la revisión independiente.

**Cotejo multimarco y revisión puntual (base `409a613`).** Se auditó
cada límite: D1, H4, H1 y M15 muestran 48 horas nominales en las
52 pausas semanales y 24 en Navidad. En Año Nuevo, D1/H4 muestran
24 horas y H1/M15, 26: solo los marcos finos ubican la primera
apertura a las 02:00 del eje del bróker. El feriado es plausible,
no se atribuye automáticamente a pérdida de datos ni se acredita
un horario exacto. No se corrigieron ni rellenaron precios.

Los avisos de Forex Club del [9 de marzo de 2025](https://www.fxclub.org/news/izmenenie-torgovogo-vremeni-po-ryadu-instrumentov-5)
y [2 de noviembre de 2025](https://www.fxclub.org/news/izmenenie-torgovogo-vremeni-po-ryadu-instrumentov-16)
indican que tanto el cierre de viernes como la reapertura de domingo
pasan a 21:00 GMT y luego a 22:00 GMT. Es mejor evidencia fechada que
la FAQ general, pero no nombra ForexClub-MT5 Demo ni sus cotizaciones de
EUR/USD. [La ayuda de MetaTrader](https://help.fxclub.org/en/articles/11069985-what-time-is-displayed-in-metatrader-terminals)
publica GMT+2/+3. Si se combinan ambos avisos como hipótesis,
los dos fines de semana de cambio duran 47 y 49 horas; una hipótesis
con fechas de cambio europeas contradice ocho de 104 extremos nominales.
No se convirtió el histórico a UTC ni se verificó el servidor exacto.
Fuentes consultadas el 18-dic-2026; no hubo contacto con el proveedor.

El auditor existente admite `--compare-calendar --calendar-detail`.
Genera dos diarios experimentales privados del mismo MSG V2 con
referencias tipadas hacia vela anterior, cierre y pivote previamente
conocido, sin reemplazar el diario ni el visor vigentes. El recibo
desglosa sesgo, impulso interno, fase, protección y transiciones por
método; conserva por separado la lectura oficial y la condicional.
Las cinco fichas privadas para revisión muestran solo evidencia hasta
su corte y no incluyen los dictámenes de ninguna política ni la clave.
Son cinco casos seleccionados, no una muestra representativa ni un
dictamen independiente ya realizado.

**Riesgos en ambas direcciones.** Los controles prueban toque exacto
(no se trata como cruce), exceso por mecha y salto de apertura
(no preservan por sí solos, tampoco son invalidación confirmada).
Persisten dos riesgos opuestos: suspender un nivel intacto cuando el
cierre sí fue programado o conservarlo sobre datos perdidos.
Solo un cruce propio confirmado puede acreditar invalidación en el
marco de la política vigente. No se adoptó una nueva política ni se
abrió reserva.

**Cambios explicados, no aciertos medidos.** En ventanas fijas, los
142 cambios de elegibilidad externa son de indeterminado a alcista;
desplazamiento suma 50 alcistas y 27 bajistas desde indeterminado.
No se invirtió ningún sesgo ya acreditado. La dirección interna bruta
no cambia; se habilita elegibilidad en 13/4 cierres y cambia la fase
mostrada en 13/4. Cambian 142/77 identidades de protección externa
elegible (incluye pasar de ninguna a una). En las cinco fichas,
la lectura condicional conserva el mismo padre y admite el hijo;
la oficial sigue sin acreditar esos cinco. Desplazamiento invalida
los mismos dos niveles por cruce al cierre, aunque ahora estaban
activos y no suspendidos. Se registra también el cambio de estado
previo de las invalidaciones internas; no se agregan cruces.

229 pruebas aprobadas; 518 prefijos de la base y 518 del contraste.
108 nodos de calendario de desarrollo en los dos diarios de MSG V2,
con 518 lecturas por corte verificadas tras reabrir SQLite. Índice
versionado de conocimiento actualizado; no se ejecutó Graphify CLI
(no instalado en este entorno). SHA-256 del recibo privado:
`5729b60b9d58321f18948a3a25125c961291b62e459faa341cb4b4fbc23da393`.

**Simetría y controles emparejados (base `57061fa`).**
Los 142 cierres fijos que pasan de indeterminados a alcistas reutilizan
**tres** pivotes (10, 38 y 94 cierres), no 142 rupturas ni 142 pruebas
independientes. Ventanas fijas ya tenía 190 lecturas alcistas brutas y
cero bajistas antes de aplicar el calendario, con cuatro BOS externos
alcistas y ningún bajista. Hubo 30 cortes con dos máximos y dos mínimos
descendentes: 24 sin contacto con el nivel, seis con evidencia
insuficiente de continuidad y ninguno con cierre bajista de ruptura.
Desplazamiento sí encuentra rupturas en ambas direcciones; sus 77
cambios reutilizan siete pivotes. Ni esas diferencias ni la cobertura
determinan qué método es correcto.

En la inversión recíproca de la misma secuencia, se invierten altos y
bajos y se mantiene el umbral logarítmico. No hubo discrepancias de
dirección bruta (externa o interna) ni eventos sin pareja de tipo,
ámbito, dirección, corte u origen. Se emparejaron 43 eventos de ventanas
fijas por política y 59/53 de desplazamiento (conservadora/experimental).
Es una prueba de simetría de la implementación en esta muestra, no de
exactitud para episodios bajistas reales.

Se volvieron a medir por separado las 38/24 decisiones de conservación
condicional enlazadas en MSG V2: ningún extremo observado cruzó su nivel.
Los controles emparejados incluyen salto de apertura, exceso de mecha
y nivel ya cruzado antes de la reapertura, cinco por dirección, todos
rechazados para conservación en las pruebas. El paquete privado incluye
las cinco fichas originales y los diez controles sintéticos; no contiene
dictámenes ni datos posteriores. Una pausa esperada no demuestra el
horario del demo. Por ello cero cruces observados no equivale a cero
conservaciones incorrectas reales, ni a que las suspensiones evitadas
fueran innecesarias. Las invalidaciones que se observan siguen
justificadas por cruces al cierre; su corrección estructural requiere
dictamen independiente.

Comparación entre métodos, mismos 259 cierres: en la política vigente
coinciden cinco cortes con protección externa elegible y **ninguno**
con el mismo pivote; en la política experimental coinciden 95 cortes
con protección externa elegible y tampoco comparten pivote. En el
alcance interno experimental hay cuatro coincidencias exactas y nueve
solo de ventanas fijas. El impulso interno bruto difiere entre métodos
en 73 cierres con ambas políticas; la fase de mercado difiere en 46
con la política oficial y 52 con la experimental. Más elegibilidad
no implica más acuerdo ni aporta una validación independiente.

Nueva búsqueda del [directorio oficial de servidores Forex Club](https://www.fxclub.org/faq/kakie-ip-adresa-u-serverov-obespechivayushchikh-rabotu-mt4)
confirma el nombre del demo, pero no documenta sus sesiones ni su
historial de huso horario. La falta de ese registro no impidió la prueba
geométrica. No se promueve ninguna política alternativa.

**Linaje de los 95 desacuerdos (base `ee47e82`).**
Se agruparon **7 pares únicos de pivotes y de otorgamientos**, que
aparecen en 30 tramos consecutivos de la muestra. Varios tramos se
separan por cortes sin elegibilidad; no son 30 movimientos nuevos.
Los siete pares aportan 4, 7, 10, 13, 19, 20 y 22 cierres.

| Observación por cierre | Cantidad | Alcance |
|---|---:|---|
| Ambos alcistas, distinta protección | 63 | Mismo sesgo no implica misma autoridad |
| Fijo alcista, desplazamiento bajista | 32 | No es un simple desacuerdo de profundidad entre niveles |
| Pivote de desplazamiento dentro del tramo de precio del BOS fijo | 49 | Compatible geométricamente; no prueba parentesco |
| Pivote de desplazamiento idéntico a protección interna acreditada por ventanas fijas | 5 | Evidencia de distinto alcance entre métodos, no dictamen |
| Ambos rompieron exactamente el mismo pivote objetivo al otorgar autoridad | 0 | La divergencia también está en el movimiento que se acredita |

Cada protección se rastreó hasta su adquisición, el BOS que la
otorgó, su objetivo y el movimiento entre pivotes. Ambos métodos
usan la misma regla de asignación: pivote opuesto confirmado al
romper el nivel de su propia escala; si ya hay protección, solo la
sustituyen por un pivote opuesto de origen más reciente. Lo que
cambia es la secuencia y el momento de los pivotes confirmados,
por lo que no están eligiendo entre dos niveles del mismo BOS.
El recibo preserva origen, confirmación, ID de la adquisición y del
movimiento, fase e impulso interno por corte.

Ejecutar el auditor existente con
`--compare-calendar --calendar-detail --audit-episodes`. Los detalles
se guardan en Eva, no en GitHub. La contención de precio se informa
separada de la coincidencia exacta con una protección interna, sin
inferir qué método acierta ni invalidar sombras de manera retrospectiva.
La prueba usa el calendario experimental solo para definir la cohorte;
no altera el calendario conservador ni la adjudicación ciega.

**Parentesco al momento de romper (base `253d613`).** Se repitió la
comparación al cierre que otorgó autoridad a desplazamiento, sin
prestarle la estructura que el otro método solo reconocería después.
Se exige un padre activo y conocido antes de abrir la vela, todavía
intacto al cierre, con ambos pivotes nacidos durante su vigencia y
origen, objetivo y cierre dentro de sus límites disponibles al abrir.

| Resultado observacional | Pares de adquisiciones | Cierres agrupados |
|---|---:|---:|
| Mismo BOS, distinto alcance | 2 | 17 |
| Encaje geométrico causal sin otorgamiento interno coincidente | 2 | 29 |
| El recorrido no cumple el encaje estricto | 2 | 42 |
| Ese padre aún no estaba disponible al abrir la vela | 1 | 7 |

En los dos primeros pares de interés, ambos métodos confirmaron
**el mismo pivote de origen, el mismo pivote roto y el mismo cierre**.
Ventanas fijas enlazó el BOS interno a un padre que ya era conocido
y permaneció intacto; desplazamiento concedió al mismo movimiento
autoridad externa. Es un contraste de **alcance**, no evidencia de
detección tardía. Los 17 cierres son el total acumulado de los dos
pares; solamente cinco mostraron la coincidencia exacta de niveles
interno/externo vigente de manera simultánea en el corte posterior.

En los otros cinco pares no hay ese mismo conflicto completo.
La contención se mantiene como hipótesis y no convierte un pivote
en autoridad por sí sola. Los predicados se auditan con el mismo
`--audit-episodes` de SLA/MSG V2. Las dos fichas ya se entregaron
sin este resultado, sin clave y sin velas posteriores; se conserva
la rúbrica y falta el dictamen independiente antes de probar una
adaptación de autoridad o promover una política.

**Recepción del dictamen de las dos fichas prioritarias.** Se reutiliza
`revision_ciega_hsi04.py` con `verify-priority` y `lock-priority`.
La referencia de laboratorio sigue fijada a
`5e12cb99f194a0125e014712b3d792789c993cb1`.
El ZIP ya entregado tiene SHA-256
`3a8e248af05617ddc05676052075e5947e487fd71b87e733368ba60d6b6b13d2`.
No se vuelve a generar ni se sustituye la rúbrica.

- En la carpeta privada ignorada, `verify-priority <carpeta> --packet
  <ZIP>` comprueba la huella del paquete, los miembros, las huellas
  internas y que no hay velas posteriores a cada uno de los dos cortes.
- Quien revisa devuelve las dos filas originales bajo `submission` en
  `ENTREGA_D1_PRIORITARIA.json`, añadiendo `author`, `packet_sha256` del
  ZIP e `independent_attestation` como declaración propia. Se conserva
  `INDETERMINADA` cuando corresponde; un vacío no equivale a incertidumbre.
- Con un dictamen real, `lock-priority <carpeta> --packet <ZIP>
  --submission <archivo>` conserva dictamen y recibo inmutables, sin
  ejecutar la comparación ni abrir la clave o la reserva. La declaración
  de independencia no certifica por sí sola D1.

Validado con el ZIP real en solo lectura y una entrega sintética.
Sin dictamen real recibido: no se creó una adjudicación de los dos cortes.

**Contraste del dictamen exploratorio de las dos fichas.**
Se contrastó el texto recibido con el ZIP verificado y los 259 cierres
sellados. El revisor ya conocía resultados agregados; el JSON mencionado
no fue adjuntado. No se selló como dictamen independiente. Sus cuatro
clasificaciones coinciden con ventanas fijas usando el calendario
experimental. Con el calendario conservador ese método no acredita
ninguna de las cuatro (dos protecciones externas suspendidas y dos
internas indeterminadas); desplazamiento considera externa a la
referencia B en ambas políticas. Ausencia de acreditación no equivale
a refutación del dictamen geométrico.

La vela del 2 de junio superó el máximo local, pero su reapertura no
está acreditada; el cruce admisible de ambos métodos se observa en la
vela del 5, disponible en el corte del 6. El pivote del 29 de mayo recibe
una asignación externa nueva en ventanas fijas al corte del 13 de junio,
tras el cruce de la vela del 12 sobre el máximo de abril. Justo antes,
su autoridad interna estaba indeterminada o suspendida, no activa.
Por tanto el ejemplo apoya evaluar una adquisición externa nueva con
prueba propia, no convertir automáticamente una autoridad interna activa
ni reetiquetar retrospectivamente sus cierres previos. Desplazamiento
concedió otra protección al mismo corte frente a un objetivo diferente.
En octubre, su nueva autoridad bajista no fue la invalidación de la
protección de ventanas fijas: corresponde a otro linaje.

En los 259 cierres hay tres otorgamientos externos de ventanas fijas
por política: uno tiene antecedente interno del mismo pivote. Hay siete
otorgamientos externos por desplazamiento: ninguno con ese antecedente.
Los otros cinco pares del contraste no reproducen el conflicto exacto.
Los controles espejo por dirección, de mecha, de salto y de discontinuidad
validan la geometría, no la jerarquía. No se modifica el motor ni se
abre la reserva. Recibo privado reproducido con `verify_priority_packet`,
`records`, `journal`, `project` y `evaluate`: SHA-256
`58bc764cec3cf6c990ffcd89351193e15787276a0a960662ef6f34e88fe1f18b`.

### Primer recibo SLA: qué protege cada lectura

- Los cuatro BOS coinciden en el precio cruzado, pero en ninguno coincide
  el origen, precio ni momento de confirmación del pivote protegido.
  La variante fija conservó el ancla previa en dos casos y asignó una
  nueva en dos; el desplazamiento asignó una nueva en los cuatro.
- El CHoCH comparte precio y origen del ancla, pero no la fecha en que
  cada método podía conocerla. En los cinco cortes C2 no tenía dirección
  al abrir la vela, por lo que faltó corredor. Esto no acredita autoridad.
- Ventanas fijas: entraron a 2025 sin dirección. Registraron cuatro BOS
  externos alcistas, ningún CHoCH externo y un tramo de 190 cierres con
  sesgo alcista. De los 259 cortes, 189 ya abrían con ese estado, 39 no
  tenían dos pivotes por lado, 29 no tenían máximos y mínimos descendentes
  simultáneos y dos tenían una discontinuidad sin resolver. La persistencia
  y los requisitos de pivotes explican el cero bajista **en esta corrida**.
- En desplazamiento, los 40 cierres de sesgo externo bajista coincidieron
  con transición interna, no con un sesgo interno alcista. La escala interna
  no confirmó un sesgo bajista en el año: 16 cortes alcanzaron el requisito
  de pivotes descendentes sin activar el cruce y 96 no lo alcanzaron cuando
  la máquina podía arrancar dirección. Eso explica el cero de oposición
  simultánea; no muestra que el mercado careciera de retrocesos.

Reproducir con `10_LABORATORIO/Experimentos/auditar_linaje_sla_d1.py`
y el paquete local del grafo C2 verificado. El recibo agregado se puede
compartir; el linaje por caso queda privado. Los niveles de los cinco
casos siguen con autoridad externa **no determinada**. HSI-04 y HSI-06
siguen abiertos. Sin reserva, clave, producción ni órdenes.

### SLA-04/05: movimiento de origen y alcance de la protección (D1)

La auditoría reconstruyó los 259 cierres de desarrollo de 2025 con
contexto de 2024. Se identifican la vela de origen, la confirmación,
el obstáculo cruzado, el cierre que confirma el cruce, el BOS al que
se asignó por primera vez la protección y la permanencia del padre.
Se registran duración, desplazamiento, pivotes alternativos conocidos
al abrir, discontinuidades y mechas. Una mecha posterior al origen pero
anterior al BOS no se confunde con una invalidación de una protección
todavía no asignada: debilita la tesis de ese origen.

- En los **cuatro BOS comunes**, ventanas fijas eligió una protección
  anterior al pivote cruzado y desplazamiento eligió una posterior.
  En uno de esos casos una mecha previa al BOS ya había atravesado el
  origen elegido por la escala fija, pero no el de desplazamiento.
- En 10 BOS de la escala estrecha por método, ventanas sostuvo **4
  candidatos internos y 6 indeterminados**; desplazamiento, **1 interno y
  9 indeterminados**. De los cuatro BOS comunes, solo uno recibió
  alcance interno, y solo con ventanas. La falta de padre o estar
  fuera de su rango no convierte una ruptura en externa.
- El **CHoCH común** fue un cruce del ancla interna previa en ambas
  lecturas; la protección externa siguió intacta. No es un giro externo.
  Como controles positivos de escala externa, sus detectores propios
  dieron 4 BOS por ventanas y 7 por desplazamiento; en este último
  también hubo 2 cruces de su propia protección. Son candidatos, no
  validación independiente ni recuento de sucesos únicos entre escalas.
- Los 31 seguimientos posteriores de BOS (por método y escala) se
  abstuvieron al llegar a una reapertura sin certificar. No se usó
  ninguna vela posterior para cambiar la decisión del corte inicial.

**Entrada preparada para SLA-09 (grafo pendiente):** los eventos
tienen IDs deterministas; las asignaciones conservan el primer BOS del
ancla, incluso si después hay otra continuación. Las relaciones al
pivote cruzado, a la protección, a su asignación anterior y al padre
se conservan por separado. El origen, disponibilidad, adquisición e
invalidación no comparten un reloj lógico. La referencia posterior
queda separada del registro al corte. Los eventos/velas por caso no
van al repositorio. La próxima implementación debe añadir eventos
inmutables de suspensión, sustitución e invalidación, y explicar qué
evidencia habilita la reanudación tras una reapertura.

Reproducción: `10_LABORATORIO/Experimentos/reconstruir_autoridad_sla_d1.py`
con el paquete C2 local sellado, sobre el eje horario del bróker. Se
verificaron 518 prefijos y controles de padre intacto, cruce externo
propio, ausencia de ancla previa, contexto futuro, huecos y mechas.
SLA-04/05 cerrados como auditoría de laboratorio; SLA-08/09 y la
certificación HSI siguen pendientes. Sin reserva, clave ni producción.

### MSG: historial estructural y visor D1 (extensión SLA-09/SLA-13)

- [x] **MSG-01** Auditar y reutilizar la memoria de mercado, el journal HSI, el linaje SLA y la gráfica local.
- [x] **MSG-02** Contrato D1 de nodos y relaciones temporales con ID estable, origen, disponibilidad, corte y evidencia.
- [x] **MSG-03** Persistir el historial en SQLite indexado, solo adición; el artefacto sellado no se sobrescribe.
- [x] **MSG-04** Distinguir adquisición provisional de autoridad no determinada.
- [x] **MSG-05** Suspender ante falta de continuidad o pérdida del padre y reanudar solo con un BOS admisible y evidencia nueva.
- [x] **MSG-06** Registrar sustitución e invalidación por cruce propio confirmado, sin borrar el historial.
- [x] **MSG-07** Reconstruir el historial D1 en cualquier corte del desarrollo.
- [x] **MSG-08** Primer visor interactivo D1, privado y sin conexión.
- [x] **MSG-09** Vincular nodo, vela/cierre y línea de precio en ambas direcciones.
- [x] **MSG-10** Compartir el mismo corte entre nodos, gráfica, inspector y cronología.
- [ ] **MSG-11** Filtro efectivo H4, H1 y M15 cuando haya evidencia validada para sus grafos. Por ahora se indica que no fueron evaluados.
- [ ] **MSG-12** Vista paralela de protecciones por método. Primer visor: selector de método y recuentos simultáneos, no doble gráfica.
- [x] **MSG-13** Inspector de precio, origen, disponibilidad, evidencia y estados de la protección.
- [x] **MSG-14** Verificar 259 cierres D1 por método (518 comparaciones con el prefijo truncado).
- [x] **MSG-15** Reabrir SQLite y comprobar coincidencia con la reconstrucción desde cero.
- [ ] **MSG-16** Contrastar H4, H1 y M15 con pruebas causales propias antes de ampliar.
- [ ] **MSG-17** Completar perfil de memoria y render bajo carga. D1 inicial: 20,8 s con prueba de prefijos y 1.024.000 bytes en SQLite en Eva.
- [x] **MSG-18** Preparar ZIP privado reproducible con visor, demo sintética, captura y recibo.

**SLA-08, comparación D1:** se compararon candidato anterior al
obstáculo (último pivote del swing), origen del desplazamiento (extremo
único de pivotes confirmados posteriores al obstáculo) y ancla asociada
a ruptura con alcance justificable. Ninguna gana automáticamente.
Ventanas: desplazamiento y ruptura coincidieron en 4 de 5 casos donde
ambos tenían nivel; desplazamiento: 8 de 8. Los nominados de swing y
desplazamiento difirieron en los 7 casos comparables de ventanas y en
los 14 de desplazamiento. Este último contraste no es tasa de error:
por diseño uno considera pivotes anteriores y el otro posteriores.
No hay regla definitiva ni validación independiente.

**SLA-09:** la tabla de eventos conserva el ID del pivote y enlaza
las acciones al evento y al padre conocidos a esa fecha. Solo publica
un fractal a partir de su confirmación: el detector reutilizado no
emite una señal de candidato anterior a ese punto. Un cruce exige
vela cerrada. La falta de continuidad suspende, no invalida; la
reanudación requiere evidencia nueva. En 2025 hubo 11 suspensiones y
1 reanudación entre ambos diarios (no son necesariamente sucesos de
mercado únicos); los controles cubren sustitución e invalidación.

**Visor D1 y alcance:** SQLite/Python estándar y Lightweight Charts ya
disponible; el panel de relaciones no requiere instalar NetworkX o
Cytoscape.js. El selector no inventa relaciones entre temporalidades.
Las búsquedas y el inspector se filtran por corte; el archivo privado
contiene ambos historiales de desarrollo completos para poder navegar.
BOS y CHoCH son líneas diferenciadas; el diario de autoridad D1 no
genera FVG ni entradas. La paridad multitemporal formal de SLA-13
sigue pendiente. Se probaron ambos HTML reales en Chromium, y pasaron
217 pruebas de regresión. No se publicaron datos privados.

**Reproducir** desde el repositorio, con el paquete C2 local sellado y
un directorio privado de salida ya identificado:
```text
python 10_LABORATORIO/Experimentos/grafo_estructural_msg.py RUTA_C2 RUTA_PRIVADA
python 10_LABORATORIO/Experimentos/visor_msg_d1.py RUTA_PRIVADA/visor.html --events RUTA_PRIVADA/MSG_EVENTOS_D1_PRIVADO.json
python 10_LABORATORIO/Experimentos/visor_msg_d1.py RUTA_PRIVADA/demo.html
```

### MSG V2 · Referencias tipadas y replay D1

- [x] V2-01 · Resolver referencias tipadas y exponer nulos y fallos.
- [x] V2-02 · Grafo SVG navegable con evidencia y modos histórico/activo.
- [x] V2-03 · Segmentos acotados BOS/CHoCH, fractales y protecciones separadas.
- [x] V2-04 · Tablero al corte calculado por el laboratorio.
- [x] V2-05 · Persistencia, reinicio, regresión causal y navegador en D1.
- [x] V2-06 · Comparar acciones de autoridad sin ascender un método.

**Integridad (desarrollo 2025, contexto de 2024):** se reprodujeron
812 registros de ventanas y 950 de desplazamiento, con 1.982 relaciones
no nulas resueltas y 411 nulos explícitos (padre ausente, asignación
previa no aplicable u otra evidencia no disponible). No quedó ninguna
relación no nula sin resolver. El resolutor conserva en cada arista
el tipo, relación, valor original e ID resuelto. Distingue evento,
objeto estructural, vela por timestamp, vela por evento, padre externo
y asignación anterior. Las referencias defectuosas se devuelven con
motivo; nunca se confunden con nulos explícitos.

**Persistencia y causalidad:** el archivo histórico completo y la base
de proyecciones quedan privados en una carpeta separada. El visor
lee un JSON de incrementos ya proyectados, no el archivo completo de
eventos ni SQLite. Al retroceder, reaplica solo los incrementos hasta
el nuevo corte. Los archivos de replay de escritorio contienen toda
la trayectoria de desarrollo para permitir la navegación sin conexión;
el límite se garantiza en la proyección del visor, no por cifrado.
Se cotejaron 518 prefijos regenerados desde las velas truncadas y 518
reconstrucciones tras reabrir el almacén. La primera comprobación
detectó distinto orden de referencias en memoria y SQLite; se ordenaron
las claves, sin modificar ningún evento o decisión del motor.

**SLA-08/09, sin promoción:** por ventanas hubo 3 adquisiciones con
alcance acreditado en laboratorio, 9 reemplazos por otra protección en
un BOS propio, 4 suspensiones por continuidad sin acreditar y 1
reanudación con evidencia nueva. Por desplazamiento fueron 7, 13, 7
y 0. En ambos métodos la suspensión no equivale a invalidación; estas
últimas fueron 2 y 3 y requirieron un cruce propio confirmado al cierre.
Un BOS común puede tener distintos pivotes protegidos porque el
método geométrico conserva niveles originados antes del obstáculo y
el desplazamiento puede elegir un pivote posterior. No se elige un
ganador por frecuencia: ningún conteo equivale a precisión estructural.

**Reproducción privada** desde la raíz (los destinos de entrega y
archivo deben ser distintos):
```text
python 10_LABORATORIO/Experimentos/proyectar_msg_v2.py audit C2_SELLADO ENTREGA_PRIVADA ARCHIVO_PRIVADO
python 10_LABORATORIO/Experimentos/proyectar_msg_v2.py viewer ENTREGA_PRIVADA/MSG_V2_D1.html
python 10_LABORATORIO/Experimentos/proyectar_msg_v2.py demo ENTREGA_PRIVADA/MSG_V2_DEMO_SINTETICA.json
python 10_LABORATORIO/Experimentos/MSG_V2/capturar_chromium_cdp.py ENTREGA_PRIVADA/MSG_V2_D1.html ENTREGA_PRIVADA/MSG_V2_REPLAY_D1_PRIVADO.json ENTREGA_PRIVADA/MSG_V2_DEMO_SINTETICA.json RESULTADO_PRIVADO
```
El [esquema](../../10_LABORATORIO/Experimentos/MSG_V2/schema_msg_v2.json)
y el [recibo agregado](Evidencias/MSG_V2_INTEGRIDAD_AGREGADA.json)
no contienen velas privadas. D1 solamente: no se certifica una regla
de autoridad, no se altera HSI congelado y sigue cerrada la reserva.

**Interfaz V2:** grafo SVG local (sin CDN ni instalación) con aristas
dirigidas, etiqueta, arrastre, zoom, filtros y ramas expandibles.
Hay modos histórico y de protección activa; la lista de eventos es
secundaria. Los BOS/CHoCH son segmentos horizontales entre la vela
del pivote y la vela que confirmó el cruce; las protecciones activas
van separadas. El marcador de fractal usa su precio y tiempo de origen,
pero se revela solo al confirmarse. Sin integración FVG en V2; el
contrato rectangular se mantiene para cuando se incorpore.
El tablero de sesgo, momento estructural, fase, protección y
evidencia llega en cada incremento; el HTML no lo recalcula.
Chromium: 25 comprobaciones en cada paquete, privado y sintético;
se verificaron selección SVG, arrastre, zoom, geometría de ruptura,
visibilidad al confirmar, navegación hacia atrás, cambio de método,
búsqueda sin futuro e invalidación fuera del modo activo. La regresión
Python pasó 219 pruebas. No cambia el estado de validación de H4/H1/M15
ni se marcan completadas las pruebas reservadas.

### Continuidad C2 · controles recuperados

- [x] Reproducir la base de 219 pruebas de `dbb1ac1` en Eva y confirmar
  que `Desarrollo_GitHub` coincida con GitHub `main`.
- [x] Cotejar las cinco variantes de código del archivo `a2b6b7b`:
  `Fase8/demo_publica.py`, `proyeccion_visual.py`,
  `verificar_visor.js`, `visor.js` e
  `Intradia/auditoria_piloto_sintetica.py`.
- [x] Mantener la lectura SQLite de la demo actual; su cambio no era
  un control perdido. Conservar también el reductor que ya reseteaba
  dirección al detectar un hueco. Añadir únicamente al contexto
  visual recuperado la distinción causal entre referencia y sesgo.
- [x] Restaurar la frontera sintética por instante UTC, reutilizando el
  clasificador de intervalo semiabierto y manteniendo separada la
  frontera por día. No acredita las horas ni el calendario del bróker.

**Resultado:** el visor Fase 8 separa último BOS/rango histórico del
sesgo y rango vigentes. La referencia anterior al hueco no recupera
vigencia si falta un BOS posterior con origen conocido; un CHoCH
pendiente no confirma giro. La selección UTC sintética incluye el
inicio, excluye el fin y retira los casos pendientes o fuera del
bloque antes de entregar costos o resultados a un agregador. Tres
regresiones nuevas; 222 pruebas de la suite. Previo control MSG V2
se conserva sin cambios. HSI-04/06 y la reserva siguen cerrados a
uso como verdad y no se marcó ningún cambio para producción.

### SLA-10/11 · Comparación de autoridad al corte, solo desarrollo D1

En los 259 cierres de 2025, con 2024 de contexto, se distinguió lo que
detecta cada método de lo que puede sostener con protección activa.
Se reconstruyó el diario y su proyección con los prefijos truncados;
las 84 fichas se leyeron como observaciones exploratorias, no como
clave ni verdad de mercado.

| Observación | Ventanas | Desplazamiento |
| --- | ---: | ---: |
| Dirección externa del detector | 190 | 119 |
| Dirección externa con protección acreditable en este control | 10 (alcistas) | 18 (13 alcistas, 5 bajistas) |
| Dirección interna del detector | 151 | 132 |
| Dirección interna con protección activa del mismo alcance | 0 | 0 |
| Tablero: transición estructural / evidencia insuficiente | 61 / 198 | 107 / 152 |

Cuando ambos métodos sostienen una protección externa en el mismo
corte (5 cierres), ninguno elige el mismo pivote. Ventanas aporta
protección solo en otros 5 cortes, desplazamiento solo en otros 13, y
en 236 ninguno la acredita. Esto no mide cuál tiene razón. La dirección
interna es un indicador estructural, no una medición de velocidad.
El control no pudo confirmar una fase de continuación/retroceso con
autoridad interna y externa simultáneamente.

**Origen del cero interno:** los 4 BOS anidados de ventanas y el 1
de desplazamiento que SLA-45 veía como candidatos tenían la protección
externa **suspendida** en el diario MSG al corte. Los cinco quedaron con
autoridad interna no acreditada. Se conservan sus eventos; no se
confunde no acreditar autoridad con inexistencia del movimiento.

**84 fichas:** 64 con nivel y 20 de régimen. Los 20 regímenes quedaron
indeterminados bajo esta regla. En las 64 fichas de nivel hubo 26
cruces al cierre, 14 cruces de mecha sin cierre más allá, 12 sin
alcanzar el nivel y 12 con evidencia insuficiente en la frontera.
El método causal conservador coincidió en 14 contactos sin ruptura
y no hizo pasar un cruce al cierre por ruptura estructural solo
porque el precio atravesara la línea. Deja como desacuerdo exploratorio
14 avisos internos y 5 rupturas externas, no como errores adjudicados.

El próximo contraste debe aislar la recuperación del padre tras
reapertura, sin promover el nivel por un salto ni usar en revisión
ciega las fichas ya vistas. HSI-04, HSI-06 y SLA-14 no se cierran
con este experimento.

En los 26 cruces confirmados, ambos métodos abstuvieron por los mismos
motivos: 14 cierres sin BOS/CHoCH del método, 2 con evento sobre un
pivote de identidad distinta y 10 con pivote coincidente sin autoridad
activa suficiente. No se comparó solo el precio: el origen del nivel,
el lado y el valor de precio exacto deben corresponder.
De los 259 cortes, 205 se trataron como continuos, 52 como reaperturas
de fin de semana aún no acreditadas y 2 como huecos no resueltos.
En los cinco BOS internos candidatos la suspensión del padre se debió
a continuidad no verificada, no a ruptura externa confirmada.

El [recibo agregado](Evidencias/SLA10_11_D1_AGREGADO.json) no revela
velas, IDs de casos, niveles, claves ni datos de reserva. El auditor
`10_LABORATORIO/Experimentos/contrastar_msg_exploratorio_d1.py`
reutiliza los diarios y valida los 518 prefijos y 168 evaluaciones
exploratorias sin usar las etiquetas para formar su criterio.


### Seguimiento SLA-10/11: recuperación de autoridad D1

- [x] Contrastar los 7 otorgamientos externos de desplazamiento, sin repetir los cierres que conservan el mismo estado. Cuatro están completamente dentro del corredor fijo; solo dos comparten pivote, objetivo y corte de ruptura con un BOS interno fijo. La mera contención no acredita parentesco.
- [x] Retirar individualmente, en prefijos del desarrollo sellado, las excepciones de calendario entre el otorgamiento del padre y cada BOS coincidente. Junio: 9/9 retiradas suspenden el padre y dejan el pivote interno en UNKNOWN; octubre: 16/17. Conservar solo la reapertura más reciente no recuperó ninguno.
- [ ] Acreditar las 25 fronteras determinantes con evidencia histórica del servidor demo, o validar por separado una reactivación por evidencia nueva que no presuponga continuidad. Usar los dos casos contenidos sin la misma ruptura como controles negativos. Sin acreditar SLA-14 ni promover la regla experimental.

- [x] D1 en cinco pares: separar identidad por símbolo, persistir MSG V2,
  y comparar 9.085 cortes de desarrollo contra política conservadora.
- [x] Auditar 25 reaperturas acumulativas y confirmar los trazos causales
  en 1.554 prefijos del control previo. Contrastar simetría y el supuesto
  de ascenso de nivel en el desarrollo de cinco pares.
- [ ] Validar en partición 2019–2023 una vez fijado el criterio de aceptación
  e incluir revisión independiente. Sin ejemplo histórico acreditado de
  ascenso activo ni calendario demo confirmado. No extender a otros marcos.

- [x] Evaluar política D1 de 96 h contra el conservador en 9.085 cortes
  y las dos fichas; probar umbral, simetría y reaperturas sin ruptura falsa.
- [ ] Revisión independiente de preservaciones e invalidaciones antes
  de certificar la política o extenderla a H4/H1/M15.

- [x] Casar 9.085 cortes por política/detector y agrupar ganancias/pérdidas
  en episodios MSG V2 con trazabilidad de la protección.
- [x] Verificar el CHoCH del 7-oct-2024 y separar invalidación de reversión.
- [x] Documentar puerta de aceptación y preparar ejemplos de los cinco pares.
- [ ] Confirmación independiente de fases y episodios antes de congelar
  la metodología y abrir validación; cero excepciones por cobertura.

- [x] Agrupar los 107 cierres sin respaldo en cuatro episodios con causa
  trazada; separar dirección recordada y sesgo acreditado en MSG V2.
- [x] Contrastar ascenso interno→externo desde el mismo pivote y comparar
  el objetivo vigente con el original. Anexo ciego de ocho fichas listo.
- [ ] Dictamen independiente sobre los candidatos de ascenso y sus controles
  antes de congelar reglas o abrir validación.

- [x] Contrastar desde Eva las ocho fichas, separando el objetivo vigente
  y el límite original del padre. Barrido por mecha no cuenta como ascenso.
- [ ] Dictamen independiente del caso fronterizo y controles de autoridad.

- [x] Preparar puerta de congelamiento y candado de los dos dictámenes
  D1 emitidos, sin acceder a claves ni reserva.
- [ ] Recibir y verificar dictámenes independientes de 27 fases y 8
  jerarquías; resolver discrepancias materiales. Lectura interna no acredita.
- [ ] Congelar metodología y versión solo con la puerta aprobada;
  no abrir 2019–2023 ni extender hacia H4 antes.


## Adjudicación focalizada D1 (base `601a9fa`)

- [x] Reconstruidos dos históricos causales, dos detectores y dos políticas, con espejo sintético: 16 controles de prefijo y 16 de paridad entre corte aislado y avance incremental. No se repitió el universo.
- [x] Comparadas escala, protección y continuidad: en GBPUSD el mismo BOS es interno con 96 h y externo tras la suspensión conservadora, pero acredita un pivote externo distinto del interno. En EURGBP el revisor tomó un protector intermedio; el externo no fue cruzado. Ninguna ruta prueba ascenso interno a externo.
- [x] Revisada la conservación: los anclajes alcistas con 96 h acumularon 26 y 10 decisiones de preservación, respectivamente, sin toque ni ruptura posterior al BOS que los acreditó. Esto no demuestra que sean la única escala válida.
- [x] Conservados los 15 casos de dirección asimétrica sin reetiquetar. Se preservaron 242 pruebas y se añadieron dos verificaciones diagnósticas (244 aprobadas). El visor pasó 23 comprobaciones Chromium por caso, incluidas navegación causal, cambio de método e invalidación.
- [ ] Dictamen independiente sobre la identidad del protector y su escala. Mantener explícita la incertidumbre cuando las políticas divergen. Sin cambio al candidato, congelamiento ni acceso a validación 2019–2023 o reserva 2026.

Reproducción local desde el checkout verificado: `python -B -X utf8 10_LABORATORIO/Experimentos/adjudicar_episodios_d1.py MANIFIESTO_PRIVADO RUTA_PRIVADA_NUEVA`. En Windows, usar una ruta de salida corta. El script valida la fuente y recorta a los dos cierres; la evaluación de mercado, las velas, los razonamientos y los gráficos son privados. `OBSERVE_ONLY_NO_ORDER`; `entry_authorized=false`.


## Transferencia de autoridad D1: contraste acotado (base `dce418f`)

- [x] Reutilizados los dos casos adjudicados, sus cierres de BOS, los cuatro candidatos a ascenso y cuatro controles de jerarquía. Mismo historial de desarrollo, dos políticas, espejo recíproco y corte previo como control temporal. 48 contrastes de prefijo y 48 de paridad MSG V2; las 24 comparaciones espejo conservaron el resultado de autoridad e invirtieron su lado. Pasaron 246 pruebas (244 previas y dos nuevas). No se reabrió la revisión ciega ni se tocó la reserva.
- [x] Bajo 96 h hubo seis sustituciones de una protección externa activa e intacta (ni apertura, cierre o mecha en contra desde su acreditación). Las seis fueron **en el mismo sentido**, con nuevo BOS externo. La conservadora no presenta esos mismos casos como sustitución de una autoridad activa: el nivel previo estaba suspendido o invalidado. La edad del nivel no participa en el contraste.
- [x] Ascenso estricto: JER-03, JER-06 y JER-08 tienen el mismo pivote interno activo, un padre causal y un cierre que supera la cota externa original. JER-02 solo supera el objetivo vigente, no la cota original. JER-04 y JER-05 reemplazan la protección, pero no acreditan ascenso del fractal interno. JER-01 y JER-07 cambian de sentido con la protección anterior ya invalidada; no prueban transferencia con el nivel intacto.
- [x] Los dos casos adjudicados conservan su protector externo con 96 h pese a la presión interna. La conservadora da una asignación externa de signo opuesto en GBPUSD **después de la suspensión**, no por invalidación del nivel ni promoción del protector interno. En EURGBP la conservadora suspende, pero no acredita una reversión externa.
- [x] Separadas identidad histórica, integridad, autoridad vigente, vínculo padre/hijo, sustitución e invalidación. En estos datos, el reemplazo en continuidad se registra con el ciclo existente `REPLACED + ACQUIRED` y sus referencias. El hecho de que el nivel sustituido siga intacto **no** establece que se haya vuelto subordinado al nuevo: no se crea una relación sin evidencia.
- [ ] La sustitución en continuidad es reproducible en desarrollo; el traspaso **contrario** con la autoridad antigua aún activa e intacta no queda sustentado. No se activa una regla nueva ni se da por certificada la hipótesis. Pendiente dictamen independiente antes de congelar D1.

Reproducción dirigida en Eva: `python -B -X utf8 10_LABORATORIO/Experimentos/contrastar_transferencia_d1.py MANIFIESTO_PRIVADO INFORME_PRIVADO_NUEVO.json`. El informe contiene precios, fechas, objetivos, autoridad anterior/nueva y eventos del corte; no se versionan las velas ni el informe privado. `OBSERVE_ONLY_NO_ORDER`; `entry_authorized=false`.


## Recepción independiente D1 (base `02a8e69`)

- [x] Consolidados integridad histórica, autoridad activa, promoción, reemplazo, subordinación e invalidación. Se conservan los hallazgos, adjudicaciones y controles de desarrollo; sin nueva regla de reversión.
- [x] Emitido un paquete privado uniforme: 35 casos originales y 8 controles adicionales no usados en los paquetes anteriores. Incluye casos alcistas y bajistas, OHLC causal, gráficas sin guías y plantilla; no incluye paneles diagnósticos, predicciones ni identidades de detectores. Los controles extras incluyen oportunidades de evaluar ascenso, sin darlo por demostrado.
- [x] Verificados los 43 prefijos, el manifiesto SHA-256 y el formulario. La correspondencia privada con el candidato permanece sellada fuera del ZIP.
- [ ] Obtener el JSON completo de un revisor externo no expuesto a los veredictos y registrar su procedencia. La declaración de ceguera no constituye por sí sola verificación de identidad ni certificación.
- [ ] Cerrar y fechar el JSON **antes** de abrir la clave. Comparar con la base fija; registrar desacuerdos, confirmar simetría e inmutabilidad del grafo, repetir paridad y regresión al cierre, sin forzar etiquetas.
- [ ] Congelar únicamente si se cumplen las puertas existentes. Mantener cerrados 2019–2023 y la reserva 2026. Sin cambios al motor, activación de producción u órdenes.

Recepción local: `python -B -X utf8 10_LABORATORIO/Experimentos/revision_ciega_hsi04.py lock-episodes CARPETA_PRIVADA --packet PAQUETE_EMITIDO --submission DICTAMEN_JSON --reviewer-scope external_attested`. La recepción verifica el paquete y bloquea el dictamen, pero no abre la clave ni autoriza un congelamiento.


## Dictamen externo D1: registrado, pero no apto para congelar

- [x] Recibido y preservado el original sin normalizar; verificados hash, 43 fichas, esquema y manifiesto. La ceguera fue declarada por el revisor; la sesión externa de origen no se verificó independientemente.
- [x] Auditados los 43 prefijos. Las 21 protecciones con fecha corresponden a swings 3+3 reproducibles, pero sus sellos de disponibilidad preceden al tercer cierre derecho. De 21 rupturas alegadas explícitamente, 13 tienen un cruce posterior a la confirmación y 8 no se reprodujeron con el criterio declarado. Ocho reversiones no demuestran nueva protección; una invalidación no basta para acreditar el giro.
- [x] Abierta la clave de desarrollo solo tras conservar original y recibo. Contrastadas 43 fichas × 4 variantes y verificada la paridad con el grafo y los estados de replay; separadas la disposición del protector anterior y la adquisición del nuevo. Verificadas cuatro simetrías de los dos casos previamente adjudicados. 251 pruebas aprobadas (248 preservadas).
- [ ] Obtener aclaración neutral del revisor o un dictamen equivalente no expuesto, conservar versiones y resolver discrepancias materiales. El informe comparativo es diagnóstico; no se usa como verdad para ajustar el motor ni se entrega al revisor antes de bloquear su aclaración.
- [ ] Congelamiento y certificación D1 **bloqueados**. Validación 2019–2023 y reserva 2026 siguen selladas. No órdenes ni producción.

Reproducción local: `auditar_veredicto_d1.py CARPETA_PRIVADA PAQUETE VEREDICTO_ORIGINAL SHA256`; `comparar_veredicto_d1.py CARPETA_PRIVADA MANIFIESTO_FUENTE`. El segundo paso exige el recibo causal y la clave de esa emisión. No publicar los archivos privados.


## Aclaración externa: causalidad resuelta, jerarquía pendiente

- [x] Aclaración registrada por separado; 43 IDs, cortes y etiquetas intactos. Se actualizaron las 43 justificaciones. Se conservaron ambos SHA-256 y la recepción original.
- [x] Recalculados 172 swings, 21 confirmaciones de protección y 21 primeros cruces con precio exacto y objetivo conocido al abrir: 20 cruces de cuerpo y un salto de apertura. Los ocho cruces antes no reproducidos se conciliaron. En tres de los 13 casos de ascenso el nuevo protector citado aún no estaba confirmado al abrir.
- [x] Ocho reversiones del revisor fueron mapeadas a pérdida del nivel evaluado sin acreditar una nueva autoridad externa. Se mantienen intactas las etiquetas de origen; no confundir dirección recordada y sesgo vigente.
- [x] Rehecho el contraste dirigido del grafo: seis BOS externos en alguna variante, seis rupturas locales o internas y un salto en las 13 etiquetas de ascenso. Sin prueba de ascenso estricto en el nivel y la vela alegados. No se adopta la regla «romper un pivote interno concede autoridad externa».
- [x] Verificada paridad del grafo/replay en las fichas adjudicadas; 253 pruebas aprobadas (251 preservadas), incluidas precisión de precios de prosa y simetría de la clasificación de brechas. No se rehízo el replay general.
- [ ] Último contraste ciego enfocado: cuatro fichas ya emitidas, ambos sentidos, casos y controles. Acreditar por separado protector anterior, pivote interno previamente activo, objetivo externo y cierre que transfiere autoridad. No congelar mientras falte ese vínculo independiente. Validación 2019–2023 y reserva 2026 cerradas.

Reproducción: `python -B -X utf8 10_LABORATORIO/Experimentos/auditar_aclaracion_d1.py CARPETA_PRIVADA MANIFIESTO_FUENTE REVISION_ACLARATORIA_D1.json`. Emite un diagnóstico privado sin modificar retornos ni motor.


### Resultado de las cuatro fichas adicionales
- [x] Recibido el contraste ciego acotado: tres ascensos declarados y un caso indeterminado. La auditoría encontró confusión entre el nivel roto, la protección anterior y la nueva; también un caso comparado con un cierre distinto al decisivo. La evidencia no sostiene la aceptación independiente de jerarquía.
- [ ] Acreditar la identidad del protector en ambos lados del traspaso y el cierre exacto de alcance externo antes de decidir el congelamiento. No se reitera el replay ni se abre ninguna reserva.


## Cierre del contraste de ascenso D1 y puerta de aceptación

- **Contraste de investigación: cerrado.** Cuatro reconstrucciones dirigidas con prefijos inmutables y paridad MSG V2. Dos testigos estrictos de laboratorio (F-0FEFBCD4, F-92C84F2D) bajo la rama auditada y dos controles sin ascenso (F-1D812822, ruptura sin BOS externo en la vela; F-48A05379, sustitución externa sin el mismo pivote interno). Los testigos internos no acreditan por sí solos la clasificación externa de Grok: en uno el protector antiguo y el nuevo se confundieron y en otro se compararon dos cierres distintos.
- **Ascenso estricto: no certificado**, sin activar cambios. No se reprodujo un defecto del motor en las cuatro fichas; queda descartado usar una ruptura interna aislada como evidencia suficiente de ascenso. Los hallazgos positivos de laboratorio permanecen registrados.
- **Congelamiento D1: bloqueado.** La revisión independiente sobre identidad del protector, alcance y corte decisivo sigue siendo un criterio vigente. No puede quedar cumplido solo cerrando la investigación ni excluyendo informalmente el ascenso; cualquier reducción del alcance exige una decisión metodológica explícita y no sustituye la validación posterior. Sin acceso a 2019–2023 ni 2026.
- **Reproducción:** `python -B -X utf8 10_LABORATORIO/Experimentos/cerrar_contraste_ascenso_d1.py MANIFIESTO_PRIVADO INFORME_PRIVADO_NUEVO.json`. Sin replay general, órdenes, producción ni una ronda adicional de Grok.


### 2026-12-19: evidencia auxiliar para la revisión focal D1

- [x] Exportación geométrica neutral y recibo verificados. El dictamen focal de Grok dejó cuatro casos indeterminados; sus rangos coinciden con la ventana visual de 120 velas, no con el histórico completo. El nuevo ZIP privado añade 741 candidatos geométricos 3+3 y 12.246 interacciones, sobre 4.027 velas de desarrollo. Se verificaron 32 prefijos de la exportación completa, igualdad byte a byte y 254 pruebas. No incluye roles, claves ni conclusiones del motor. No se modificó D1 ni se contactó a Grok otra vez. Aceptación independiente pendiente; 2019–2023 y 2026 sellados.
- [ ] Obtener reconstrucción de un revisor elegible: protector previo, objetivo conocido, cierre exacto e identidad del pivote. Un dictamen indeterminado no cierra la casilla.


## H4 — Fase 1: separar fractales candidatos de confirmados (19-dic-2026)

**Estado: 16/16 de este paquete técnico de laboratorio; sin certificación de jerarquía H4 ni autorización para producción.** Subplan de HSI existente; no constituye otro motor, laboratorio ni plan maestro. Baseline D1 ed5f242; regresión local actual: 257 pruebas aprobadas. Alcance exclusivo H4. D1 permanece intacto, pendiente de aceptación independiente.

### A. Auditoría de reutilización
- [x] A1. Leer bitácora, Engram, Graphify y código vigente; identificar por ruta, función, SHA y consumidores el detector de ventanas/desplazamiento, `estado_mercado.py`, `memoria_jerarquica_hsi.py`, `contrastar_fractales_sin_corredor_hsi.py`, MSG V2 y replay HSI-05. Verificar qué interfaces ya distinguen origen y disponibilidad.
- [x] A2. Fijar baseline de código, configuración y salidas D1; ejecutar regresión local y registrar manifiesto de datos permitido. No abrir 2019–2023 ni 2026. EUR/USD H4: contexto 2024, desarrollo 2025; comprobar cobertura antes de ejecutar.
- [x] A3. Documentar matriz reutilizar/adaptar/no usar, con dependencias y puntos de integración. No importar motores legados ni crear infraestructura paralela.

### B. Contrato causal y ciclo de vida
- [x] B1. Definir candidato como extremo provisional observable al cierre actual, sin autoridad; confirmar solo al cumplirse la regla geométrica vigente de la variante H4. No imponer 3+3 ni otra ventana por defecto: conservar parámetros existentes y documentar variantes.
- [x] B2. Reutilizar identidad estable y campos existentes: símbolo, marco H4, lado, precio, origin_time, momento de primera observación, available_at de confirmación, variante y evidencia. Un candidato no tiene fecha de confirmación anticipada. Identidad no cambia al confirmar; reemplazos se vinculan sin borrar historia.
- [x] B3. Definir transiciones candidato → confirmado o descartado/reemplazado; registrar motivo y cierre decisivo. La confirmación geométrica no concede autoridad interna/externa ni protección por sí sola.
- [x] B4. Precisar empates, nuevos extremos, velas incompletas, huecos y continuidad; no imputar velas. Hasta 96h registrar presunto cierre de causa no verificada; >96h marcar grave. No acreditar confirmación que requiera continuidad no demostrada.

### C. Adaptación y memoria
- [x] C1. Adaptar detector existente en laboratorio con configuración H4 aislada. Emitir candidatos y confirmaciones al cierre que los hace conocibles, nunca retrospectivamente al origen.
- [x] C2. Integrar ciclo de vida en MSG V2 existente mediante eventos/referencias tipadas; conservar historia de descartes y reemplazos, sin grafo nuevo. Verificar identidad, causalidad e integridad referencial.
- [x] C3. Adaptar consumidores H4 para que únicamente fractales confirmados y conocidos antes de la apertura de la vela evaluada puedan optar a autoridad/BOS/CHoCH. Candidatos solo informativos; no cambiar reglas D1 ni implementar nueva jerarquía en esta tarea.
- [x] C4. Ampliar visor/replay existente: candidato con estilo provisional, confirmado con estilo distinto desde available_at, descartado consultable en historia; no mostrar confirmaciones futuras al retroceder.

### D. Pruebas y aceptación
- [x] D1. Pruebas sintéticas simétricas: máximo/mínimo, confirmación tardía, extremo reemplazado, empate, último extremo sin confirmar, vela abierta, hueco, reinicio y duplicados. Cada caso tiene salida esperada y evidencia.
- [x] D2. Probar que un candidato no puede generar BOS/CHoCH, protección ni autoridad; confirmar en una vela no autoriza usarlo retrospectivamente en esa misma vela.
- [x] D3. Replay causal de todos los cierres H4 disponibles del desarrollo 2025 con contexto 2024; comparar estado incremental con reconstrucción por prefijos en cada cierre (o equivalencia exhaustiva demostrada). Cero diferencias en IDs, precios, estados y tiempos; paridad MSG V2/replay y verificación visual de casos límite.
- [x] D4. Ejecutar regresión completa local; preservar salidas y configuración D1 byte a byte donde sean deterministas; documentar conteos de candidatos, confirmados, descartados, pendientes, motivos y discrepancias por variante. No optimizar por cantidad de señales.
- [x] D5. Revisión técnica independiente de causalidad y casos límite; registrar dictamen, comandos, SHA, hashes y evidencias agregadas en checklist/bitácora/Engram/Graphify. Cerrar únicamente con evidencia; no confundir aceptación técnica de esta tarea con certificación de jerarquía H4.

**Dependencias:** A → B → C → D; pruebas sintéticas pueden prepararse desde B. D1 definitivo no es dependencia. **Puerta de salida:** 16/16 con evidencia, cero referencias futuras, cero uso estructural de candidatos, paridad causal, regresión sin cambios D1 y reservas intactas. Si hay discrepancias, mantener abierta la tarea y registrar causa, reparación y nueva prueba. No producción, órdenes, GitHub Actions ni publicación de OHLC privados. No avanzar a otra tarea H4 hasta registrar el resultado de esta.

#### Evidencia técnica del ciclo H4

- Verificación local: 257 pruebas y Chromium (9 verificaciones H4, 25 D1), con retroceso, descarte inspeccionable y cambio de variante. La primera comprobación formal del esquema detectó que faltaban las dos etiquetas H4; se incorporaron y se validaron D1 y las cuatro variantes H4.

| Base auditada | Objeto Git basal | Decisión |
| --- | --- | --- |
| `04_MOTOR_TECNICO/Estructura/BOS/bos_observacion.py::structure` | `b274fb7c` | Reutilizar la confirmación por ventana 2+2; no modificar el código operativo. |
| `10_LABORATORIO/Experimentos/fractal_estructural.py::displacement` | `bf467484` | Reutilizar el cálculo fijo/adaptativo; el observador opcional solo registra extremos, sin cambiar la salida D1. |
| `04_MOTOR_TECNICO/Memoria/estado_mercado.py` y `10_LABORATORIO/Experimentos/memoria_jerarquica_hsi.py` | `54f55442`, `247426c4` | Conservar consumidores; la fase no acredita jerarquía ni reescribe memoria. |
| `10_LABORATORIO/Experimentos/contrastar_fractales_sin_corredor_hsi.py` | `61a010f5` | Conservar para futura comparación de escalas, no usarlo para otorgar autoridad aquí. |
| `10_LABORATORIO/Experimentos/proyectar_msg_v2.py::project/Resolver` y replay HSI-05 | `8813d1d4`, `a877de68` | Ampliar el mismo visor, esquema, reconstrucción y persistencia; no crear otro grafo. |

- Fuentes revisadas: Engram D1/H4, bitácora y checklist local, código de main `63d2e08`. Graphify consultado (índice de `7c470c5c`, desactualizado); la matriz se contrastó con los archivos y objetos Git vigentes, no con el índice antiguo.
- Protocolo H4: el origen identifica la vela del extremo; la primera observación y la confirmación son cierres distintos. C/D conservan el primer extremo ante empate; A/B exigen extremo estrictamente superior/inferior en 2+2, y descartan el empate derecho. Vela todavía abierta no entra. Después de una interrupción no probada no se confirma atravesándola; se conserva el evento anterior y se descarta solo el candidato pendiente, con causa tipada y sin velas imputadas. Hasta 96 h: tolerado, causa no verificada; más de 96 h: discontinuidad. A/B coinciden en este carril mientras no haya continuidad verificada para B; no cambia el control histórico B.
- Cada evento conserva el ID de objeto símbolo/H4/variante/lado/origen. Al sustituir se registra un evento nuevo y, cuando nace el reemplazo, una relación al descarte anterior. Las confirmaciones permanecen geométricas; únicamente una confirmación de un cierre anterior, ya disponible al abrir la vela evaluada, puede alimentar el observador estructural. El visor de este paso no activa protecciones.
- Primer ensayo de reinicio en Windows: falló al limpiar el SQLite temporal con una conexión todavía abierta. Se cerró explícitamente y se repitieron la prueba y la regresión. Es un fallo de limpieza del fixture, no del detector.
- Reproducción local: `python -B -X utf8 10_LABORATORIO/Experimentos/replay_fractal_h4.py ARCHIVO_DESARROLLO_C2 PRIVADO_NUEVO`. El comando verifica el SHA-256 del SQLite autorizado y lee exclusivamente el grafo EUR/USD 2024–2025. Para el navegador se reutiliza `MSG_V2/autoprueba_chromium.py` con un fixture sintético de confirmación tardía, descartes y cambio de variante. No publicar OHLC, replay privado ni claves.



**Recibo local final:** 1.558 cierres de contexto 2024 y 1.554 de desarrollo 2025; 6.216 comparaciones exhaustivas de prefijo en las cuatro variantes, cero diferencias. SQLite MSG V2 reabierto y comparado en sus 12.448 cortes; sin referencias sin resolver. 257 pruebas locales; Chromium 9 H4 y 25 D1. Salidas D1 A/B/C/D/C2/C3 idénticas al baseline. Replay privado SHA-256: `064d62daa8dc44dcb339dffd8fb43b165083280f5e13fa3e84f94a0948683b78`. Este recibo es anterior al dictamen D5; no se inició otro objetivo H4.

##### Lectura de los conteos (no son señales ni resultados económicos)

| Variante | Nacimientos de candidatos 2025 | Confirmaciones 2025 | Descartes 2025 | Pendientes al último corte | Observaciones BOS/CHoCH elegibles |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 1.085 | 359 | 726 | 1 | 50 |
| B | 1.085 | 359 | 726 | 1 | 50 |
| C | 1.823 | 414 | 1.409 | 2 | 61 |
| D | 1.751 | 386 | 1.365 | 2 | 57 |

Se verificaron las salidas D1 A/B/C/D/C2/C3 contra el código basal y se preservó el motor operativo. Los descartes incluyen nuevos extremos, empates (ventanas), interrupción tolerada sin continuidad acreditada y reinicio del extremo opuesto tras confirmar (desplazamiento). A y B coinciden porque este protocolo no confirma una ventana a través de un hueco sin evidencia. Las cifras no seleccionan una variante ganadora.


##### D5 — reproducción técnica separada, 19-dic-2026

Se abrió una sesión temporal de ChatGPT en modo **Sin personalización**, sin memoria ni informes previos. La primera revisión fue estática: el entorno no resolvió GitHub. En la misma sesión se entregó una copia de 101 archivos Python públicos del commit `c0c5fc5d51b711df986b49a7250ce5ab3f08b400`, sin OHLC, claves ni resultados. El revisor calculó el SHA-256 del ZIP `8e10f29af2d37e1251bd744db148b22e7e9d9512942aa6be33b7af0ed4108890`; en Eva se cotejó cada miembro contra el objeto Git de origen. Dio **REPRODUCED — PASS en el alcance ensayado** desde Linux / Python 3.13.5: 14/14 pruebas de la suite focal, dos contrapruebas de diseño propio, 20/20 prefijos propios y cuatro reaperturas de SQLite.

Comando: `python -B -X utf8 -m unittest discover -s 11_CALIDAD_AUDITORIA/Pruebas_Unitarias -p test_fractal_estructural.py -v`. Controles nuevos: huecos de 345599/345600/345601 segundos; y velas sintéticas con cierres 90, 91, 92, 93, 94, 99, 111. Manteniendo el objetivo en 110, conocerlo únicamente al cierre de 100800 produjo cero BOS; conocerlo desde la apertura 86400 produjo uno. Eva reprodujo ese mismo par de resultados. El dictamen no reejecutó los 6.216 prefijos históricos, no diseñó un CHoCH exclusivo ni un empate adicional en A/B, y no simuló un cierre abrupto de SQLite. La revisión separada cubre el paquete sintético de D5, no certifica el mercado, la jerarquía H4 ni D1. Recibo privado SHA-256 `ee89c720639c1d7b32f023fba0c9080af82560730b8a6266d94b9799dfda25ad`. Reservas selladas; sin siguiente objetivo, producción u órdenes.


### 2026-12-19: procedencia del dictamen focal D1

- [x] Procedencia auditada: el manifiesto comunicado corresponde al ZIP focal anterior, no al exportador geométrico.
- [x] Verificados ambos ZIP, sus manifiestos y sus miembros; cotejadas las cuatro correspondencias privadas.
- [ ] Aceptación D1: `REVIEW_NOT_ACCEPTABLE — PACKAGE_PROVENANCE_MISMATCH`. El dictamen no demuestra acceso al anexo geométrico (741 pivotes, 12.246 interacciones). No atribuir al motor los cuatro indeterminados.

### H4: Fases 0 y 1

- [x] Baseline D1 sin cambios e inventario contrastado en Eva.
- [x] Cuatro variantes H4 contrastadas en desarrollo: 100 prefijos sin cambios retrospectivos; 2024 solo calibración.
- [ ] Resolver contención y expansión/retroceso sin otorgar autoridad por tamaño. Ver [Plan H4](PLAN_DESARROLLO_ESTRUCTURAL_H4.md).


## H4 — Fase 2: jerarquía, contención, expansión y retroceso

Alcance exclusivo de laboratorio EUR/USD H4: 2024 contexto, 2025 desarrollo; A/B/C/D por separado, sin recalibración a resultados. No se concede autoridad ni sesgo por geometría. Reservas, D1 y producción intactos.

- [x] J1. Main y regresión basal; cotejar Engram, bitácora, Graphify y dependencias vigentes; conservar el ciclo 16/16.
- [x] J2. Reproducir HSI-03 con 1.554 cierres; contabilizar admisión de pivotes y todos los primeros motivos de descarte por cierre hasta BOS/CHoCH, más pruebas contrafactuales no certificadas.
- [x] J3. Probar contención causal con extremos confirmados, referencia padre conocida al abrir, inclusión estricta y linaje inmutable. Distinguir contacto, expansión por cierre, retroceso contenido, invalidación y ausencia de evidencia. Sin ascenso por tamaño ni por ruptura interna.
- [x] J4. Integrar los hechos al MSG V2 existente con referencias tipadas, vista y archivo de replay; conservar BOS/CHoCH como líneas y FVG como áreas.
- [x] J5. Comparar A/B/C/D: conteos, motivos de abstención, potencial de autoridad, desacuerdos y referencias no resueltas. Verificar que el estado en cada prefijo coincida, no se modifique el pasado y no se exponga información futura. Conservar regresión D1.
- [x] J6. Revisión técnica independiente de relaciones y casos límite. Espía verificó J6-F01; Grok reprodujo la paridad sintética del visor.


**Límites heredados.** Graphify anterior a este paquete estaba anclado en `7c470c5c`; el índice se refrescó offline con código rastreado de `9df3d4b` antes de implementar (174 fuentes, 2.964 nodos, 7.727 aristas). D5 anterior fue revisión separada de 14 pruebas focales y dos contrapruebas, no reproducción independiente de los 6.216 prefijos históricos. Los 16/16 siguen limitados al ciclo de vida; la jerarquía D1 sigue pendiente y no es una entrada para esta regla H4. El antiguo recibo de Chromium H4 no verificaba el cambio de modo: el script inició ambos casos en histórico. Las nuevas pruebas cambian explícitamente a activo y de vuelta al histórico, con recibos diferenciados; esto corrige cobertura, no un defecto demostrado del motor.
### Resultado técnico de laboratorio: EUR/USD H4, 19 de diciembre de 2026

**HSI-03 reproducido:** 1.554 cierres → 504 con corredor conocido → 457 con cierre dentro → 445 continuos dentro → 182 con al menos un extremo confirmado por lado → 22 con dos por lado → 2 BOS y 0 CHoCH. Los 22 describen un requisito para inicializar dirección, no un denominador universal para BOS de continuación. El inventario de geometría micro tuvo 598 confirmaciones en 2025; por el momento de procesamiento a la apertura, la admisión tuvo su propio denominador (597 consumidos): 274 admitidos, 274 sin padre previo y 49 de origen anterior al padre. Antes de clasificar se observaron 92 salidas de la cola por capacidad y 96 cambios del padre al cierre; son recuentos no excluyentes. El HSI-03 previo no registraba nacimientos provisionales y no se les imputó una cifra. La tabla de candidatos abajo proviene del ciclo A/B/C/D, no de ese embudo anterior.

- **Disponibilidad del corredor, por cierre:** `CAP_PREDATES_PARENT` 326, `CORRIDOR_AVAILABLE` 504, `PRINCIPAL_NO_DIRECTION` 724.
- **Primer motivo terminal por cierre (suman 1.554):** `ACTIVE_ANCHOR_OUTSIDE` 1, `ACTIVE_SCOPE_SUSPENDED_OUTSIDE_OR_NO_CORRIDOR` 1, `BOS_EVENT` 2, `CLOSE_OUTSIDE_CORRIDOR` 46, `INTERACTION_INSUFFICIENT` 1, `INTERACTION_NO_INTERACTION` 10, `INTERACTION_NO_NEW_CROSS` 7, `INTERACTION_WICK_CROSS` 1, `MISSING_OPPOSITE_OR_SAME_SIDE_CONFIRMED_IN_RANGE` 269, `NEED_TWO_CONFIRMED_PER_SIDE` 164, `NO_CORRIDOR` 1050, `PAIR_DOES_NOT_DEFINE_DIRECTION` 2.
- **Hipótesis descartada como criterio de selección:** bajar o subir la escala interna no elimina el cuello de botella del corredor. Controles congelados sin escoger por cantidad: ratio 0,375 → 627 confirmaciones, 3 BOS/0 CHoCH; ratio 0,625 → 560 confirmaciones, 2 BOS/0 CHoCH. Ambos conservan 504 corredores.
- **Regla provisional a auditar:** emparejar dos extremos opuestos confirmados; un padre debe haberse conocido antes del origen del tramo hijo y contenerlo estrictamente por precio. Ante varios padres elegibles, primero profundidad y luego menor amplitud/fecha/ID para la relación geométrica, no para autoridad. Sentido opuesto dentro del padre = retroceso; mismo sentido = interno. El límite tocado no equivale a contención estricta. Expansión requiere cruzar por cierre un objetivo previo en continuidad; un salto no cuenta. Un posterior extremo confirmado en el mismo sentido puede anotar un posible reemplazo, no otorgarlo. Invalidación o reapertura comprometida corta la referencia sin reescribir el historial. La pausa sin evidencia se registra como tal. No se infiere sesgo.

| Variante | Candidatos | Confirmados | Clasificados | Sin clasificar | Internos | Retrocesos | Expansiones | Posibles reemplazos externos | Profundidad máxima |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1085 | 359 | 150 | 209 | 35 | 37 | 40 | 37 | 3 |
| B | 1085 | 359 | 150 | 209 | 35 | 37 | 40 | 37 | 3 |
| C | 1823 | 414 | 183 | 231 | 42 | 41 | 46 | 44 | 2 |
| D | 1751 | 386 | 168 | 218 | 34 | 34 | 45 | 43 | 2 |

Desacuerdos de tipo de hechos emitidos por corte: `A/B` 0, `A/C` 721, `A/D` 702, `B/C` 721, `B/D` 702, `C/D` 148. No equivalen a un error, ni el número de relaciones a calidad estructural. Cada variante registró abstenciones por motivo (incluidos toque, padre posterior al origen, solapamiento no demostrado o extremo contrario ausente tras invalidación). Cero referencias técnicas sin resolver, cero autoridad concedida y 6.216 prefijos H4 reconstruidos sin diferencias. Se reabrió SQLite y coincidieron los 12.448 cortes completos. Ciclo H4 de Fase 1 idéntico en sus 12.448 cortes; HSI D1 idéntico en sus 518 cierres, sin modificar su metodología. Regresión: 259 pruebas. Chromium: 17 comprobaciones por modo H4 y 25 D1; histórico y activo ejercitados por separado, sin dar autoridad a un candidato. Sin modificación de segmentos BOS/CHoCH ni de la geometría FVG.

Reproducción: `python -B -X utf8 10_LABORATORIO/Experimentos/replay_fractal_h4.py --hierarchy GRAFO_DESARROLLO_SELLADO DIRECTORIO_LOCAL_NUEVO`. Recibo privado SHA-256 `9ab68617fecd92452bc0407da7ac9796df595732d0621440cbe2f62e2a07860b`. Sin velas privadas en GitHub. **J6 pendiente de una revisión independiente específica de esta jerarquía.** No se eligió variante ni se inició otro objetivo. Reservas 2019–2023 y 2026 selladas; sin órdenes ni producción.

### J6 — Dictamen del Espía y corrección de MSG V2

El ChatGPT temporal sin personalización confirmó la huella SHA-256
`f2d92aeb3eedc6d424b8437c204a4dbc288db0f5c37f61d9db4c035c08942a76` del
paquete público de `6209018`: 22 pruebas aprobadas y siete prefijos sintéticos
idénticos. Su caso J6-F01 mostró que un evento con origen alterado conservaba
una arista padre: el proyector cotejaba la apertura de la vela de emisión,
no el inicio del tramo. El productor nominal no generó ese enlace incorrecto.

Corrección local: MSG V2 coteja la identidad y el origen con el pivote final
y la disponibilidad del padre con el origen del pivote inicial. Conserva la
apertura de la vela para las fases y valida el testigo de expansión por separado.
La regresión cubre ambas direcciones, origen alterado y padre tardío.
Pasaron **260 pruebas locales** y los **12.448 fotogramas** de proyección
2024–2025 (A/B/C/D, 3.112 por variante) coincidieron exactamente con el replay
previo; esta última es una comprobación local, no un nuevo dictamen independiente.
No se cambió D1, el detector H4 ni la política de autoridad.

**J6 sigue abierta**: falta verificar la corrección en una revisión separada
y demostrar allí el flujo detector–grafo–replay con OHLC sintético consistente,
reapertura real de SQLite y paridad del visor. El Espía no ejecutó esos controles
ni los 6.216 prefijos históricos en su entorno. Reservas cerradas; sin órdenes
ni activación.

### J6 — Segunda ejecución del Espía

Sobre `648fd40442c9114a3a01d2d76df38596669955b2`, verificó el SHA-256
`c57c09ebce5aaf7d1f0821f8d806a8cba713bcdd78011814b995d9c50218a21c`
del paquete público, ejecutó 23/23 pruebas focales y reprodujo J6-F01 en
ambas direcciones: dos aristas legítimas conservadas y cuatro incorrectas
rechazadas con motivo explícito. **J6-F01 cerrado.**

En dos series de 22 velas OHLC sintéticas, método C, escala 0,015, ejecutó
el detector y la proyección sin inyectar pivotes. Por dirección: 9 fractales
confirmados, 2 referencias externas, 1 interno anidado, 1 retroceso,
3 invalidaciones, 104 nodos, 196 aristas y cero referencias sin resolver.
Usó `persist_frames` y, tras cerrar y reabrir archivos SQLite reales,
`reconstruct` coincidió exactamente en 44/44 cortes. No probó un reinicio
completo de la aplicación. La serie no generó expansiones ni rupturas
confirmadas; no se extrapola esa cobertura.

**J6 permanece abierta:** el Espía no ejecutó la paridad del visor en Chromium.
Siguiente comprobación: empaquetar recursos públicos del visor existente y
contrastar en Chromium los nodos, aristas y tiempos visibles con los mismos
cortes sintéticos almacenados, sin exponer velas privadas ni abrir reservas.

### J6 — Paridad del visor: pase local, ejecución separada bloqueada

En Eva, Chrome ejecutó la prueba reproducible:
```sh
python -B 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py DIRECTORIO_LOCAL_NUEVO
```
Dos series sintéticas reflejadas, 22 cortes por dirección, construidas con el
detector H4 real. Los 44 cortes se recuperaron de SQLite y se recorrieron al
avanzar y retroceder (88 visitas). Coincidieron los nodos y aristas causales,
600 comprobaciones de marcador por ID, tiempo y precio, y 64 comprobaciones
de flechas SVG, incluidas 16 de parentesco; son observaciones de ambos
recorridos, no elementos únicos. También pasó el cambio histórico/activo sin
atribuir protección a una referencia geométrica. Regresión local: 260 pruebas.

El Espía verificó el paquete `2950a1f88993364fa316d3cf62801fee40c1526810969cc75d06282058dc394d`
y el guion `a5ef46d67caa55dd00d8a1c6a565718320840d3100aad61f024796c12fc156b2`.
Su Chromium 144 en Debian abortó al iniciar (zygote, error 2); no abrió el
visor ni emitió recibo. No encontró otro navegador compatible preinstalado.
Es un bloqueo del entorno externo, no una discrepancia funcional. **J6
sigue abierta** hasta reproducir la prueba en un navegador funcional operado
por el revisor separado. J6-F01 sigue cerrado. No se usaron datos reales ni
se modificaron el visor, D1 o producción.

### J6 — Cierre de la revisión técnica sintética

Grok, en un chat privado nuevo, descargó el commit público
`90f013187193eedf42b86f6231a56bc520951f6f`, obtuvo el SHA-256 del guion
`a5ef46d67caa55dd00d8a1c6a565718320840d3100aad61f024796c12fc156b2`
y reportó código de salida 0 en Google Chrome 148.0.7778.167:

```sh
python -B 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py /tmp/ict4-j6-grok --chrome /usr/bin/google-chrome
```

El JSON devuelto coincidió con Eva salvo el nombre del ejecutable.
Semilla 2: en UP y DOWN, por separado, 22 cortes recuperados desde SQLite,
44 visitas al recorrer ambos sentidos, 300 comprobaciones de marcadores,
32 de flechas SVG, incluidas 8 flechas padre. El visor compilado coincidió
por SHA-256 `e6ce5e4806e85b85fe697d75d5cfde3e0485ab7f046652e4e8e534f15794126f`.
No se comunicaron conteos de Eva ni datos privados al revisor. Se observó
la ejecución de comandos y el recibo en el chat; no se verificó de forma
separada el aislamiento de la memoria de Grok. Es reproducción técnica
externa, no adjudicación ciega histórica.

**J6 cerrada (6/6 de este paquete de jerarquía provisional H4).** Complementa
el rechazo de J6-F01, las dos suites separadas y la recuperación SQLite del
Espía. No certifica metodología histórica, no otorga autoridad productiva,
no aprueba D1 y no abre reservas. Sin órdenes ni cambios productivos.

### Fase 3 H4 — autoridad estructural experimental lista para revisión

**Continuidad.** Baseline `2fdb548`, 260 pruebas, ciclos aceptados 16/16 y
6/6 conservados. Consultados Engram, Graphify, bitácora y contratos. No se
modificó el motor D1; 518 cortes comparados con la base (259 por método)
dan la misma lectura D1. El flujo H4 de jerarquía sin la opción nueva conserva
exactamente sus 12.448 fotogramas y sus rupturas de referencia.

**Reutilización y cuellos de botella.** HSI-02 (`classify`) conserva la
geometría de vela; se añade `authority_h4` en la memoria existente como
consumidor de `trajectory` y `hierarchy_h4`. MSG V2 conserva el proyector,
el visor y SQLite; el visor no calcula señales. No se usa `eligible_breaks`
ni la expansión J6 como veredicto de autoridad: una expansión geométrica puede
ocurrir con salto de precio aun cuando las velas sean consecutivas. Un control
espejo lo reprodujo y el nuevo clasificador rechazó su acreditación.
El embudo HSI anterior se reprodujo: 1.554 cortes, 504 con corredor al abrir,
457 cierres dentro, 445 continuos dentro y 22 con dos pivotes de cada lado;
faltó corredor en 724 sin dirección principal y 326 con techo anterior al padre.
Resultado legado intacto: 2 BOS internos y 0 CHoCH. La variante nueva requiere
linaje H4, no que D1 ni el corredor legado autoricen cada tramo; no reduce umbrales.

**Contrato aplicado.** Confirmación y elegibilidad desde la apertura; ni
una mecha, ni un toque, ni un salto, ni un cruce local otorgan autoridad.
Una ruptura continua a favor de un tramo confirmado puede adquirir autoridad
interna o externa por separado. El protector es el otro extremo confirmado;
su ruptura es CHoCH y advertencia, nunca un giro confirmado. Un salto que
compromete al protector o una discontinuidad no verificada suspende en vez de
inventar un CHoCH. Retomar requiere estructura nueva, no revivir el mismo nivel.
La transferencia conserva alcance y dirección, exige objetivo más allá del
anterior y un cierre nuevo, y abandona el contexto interno anterior si se
reemplazó la referencia externa. No hay ascenso automático ni caducidad temporal.
Cada interacción deja geometría, rol y motivo; los eventos de autoridad apuntan
a la vela, el tramo, el nivel roto, el protector anterior y el nuevo si aplica.
BOS/CHoCH se dibujan como segmentos horizontales; protección vigente aparte.

**Comparación EUR/USD H4 en desarrollo** (2024 como contexto; 1.554 cierres de
2025 por variante; no hay selección por frecuencia ni calibración retrospectiva):

| Variante | BOS int. | CHoCH int. | BOS ext. | CHoCH ext. | Cruces locales | Cortes sin BOS/CHoCH | Transferencias int./ext. |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 15 | 5 | 28 | 8 | 92 | 1.499 | 5/18 |
| B | 15 | 5 | 28 | 8 | 92 | 1.499 | 5/18 |
| C | 10 | 2 | 31 | 13 | 110 | 1.499 | 3/18 |
| D | 9 | 4 | 36 | 13 | 95 | 1.493 | 2/23 |

A/B coincide. A/C discrepa en 76 cortes: 33 exclusivos de A, 33 de C,
7 de clase/alcance y 3 de nivel. A/D: 82 (32 exclusivos de A, 38 de D,
10 de clase/alcance y 2 de nivel). C/D: 24 (8 exclusivos de C, 14 de D,
2 de clase/alcance). No se detectó desacuerdo de dirección conservando
la misma clase en los cortes de intersección. C/D no prueba superioridad.
Hubo 2/2/4/2 cierres en conflicto que el motor no acreditó, y 28/28/13/12
cruces repetidos. Un control de desarrollo más estricto descartó reutilizar
como protector un objetivo ya roto en el mismo ámbito; C perdió un BOS interno.
Ninguna variante queda elegida.

**Verificación local.** 265 pruebas. 116 reconstrucciones de prefijos desde
OHLC (29 por variante, no 6.216 reejecuciones independientes), 12.448 cortes
proyectados y recuperados íntegramente al reabrir SQLite, sin referencias
sin resolver y con niveles de ruptura confirmados a la apertura. En Chromium,
44 cortes sintéticos (88 visitas), incluidos 68 controles de protección vigente
y 104 de extremos de segmentos, en ambos sentidos. Sin datos privados publicados.

```sh
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_LOCAL --authority --chrome EJECUTABLE_CHROMIUM
python -B -X utf8 10_LABORATORIO/Experimentos/replay_fractal_h4.py --authority FUENTE_SELLADA_2024_2025 SALIDA_PRIVADA_NUEVA
```

Recibo agregado local SHA-256
`21f681274e01aa0834cb2ce4e782b7216dbf4acfed8fc69795d91f45456a4cad`;
recibo de navegador SHA-256
`413057db433fcbdd1731209e21a9bcab9953f20de464fd47f42048ee382a0498`.
El revisor debe reproducir la prueba sintética, más un caso propio de salto
o de conflicto padre/hijo, y devolver salida, versión, hash y límites.
**Puerta A09 abierta**; ni la reproducción técnica ni la aceptación
metodológica histórica se han declarado. No se inicia bias ni momentum.
`OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`, reservas cerradas.

### A09 — Primer dictamen separado: núcleo conforme, visor pendiente

Espía, en ChatGPT temporal sin personalización, verificó en Python 3.13.5
la huella del ZIP público `270716516a79bd59093625a4c6005cb31c64a4be87128715f19d5062a7394cbf`
y la revisión declarada `36c54f114b82c8e96ab28b4f919e61891f4a99a4`.
Reprodujo las **14/14 pruebas focales**, ejecutó **8 casos propios** (cuatro
variantes con reflejo alcista/bajista) y obtuvo **16/16 prefijos exactos**,
sin referencias pendientes en la proyección tipada.

El cierre continuo acreditó la ruptura; el salto de apertura no emitió BOS
ni protección en el mismo cierre. Un objetivo confirmado al cierre no se usó
para esa vela, pero pudo usarse desde la apertura de la siguiente. La pérdida
simultánea de los dos protectores emitió CHoCH interno y externo con invalidación,
sin confirmar giro ni otorgar protección contraria. Los pivotes de estos casos
se inyectaron como eventos confirmados: no es una reproducción independiente
del detector con velas históricas. El caso adicional de transferencia entre
dos autoridades activas no se ensayó en este dictamen.

**Dictamen del Espía: aceptación técnica con reserva.** Su Chromium falló
al iniciar hasta agotar el tiempo (segundo intento código 124; error EGL y bus
no disponible); no llegó a ejecutar la prueba del visor. Esa limitación no
demuestra fallo del visor. **A09 sigue pendiente de reproducción del visor
por separado**, no de volver a ejecutar las 14 pruebas del núcleo.
Sin cambios al motor, D1 o producción; reservas cerradas.

Evidencia original conservada en Eva:
- `a09_fixture.py` · SHA-256 `7d442109832d1c1b782ac83d25bb6d70922d20b14590f33e2f5cd9d47dd853db`.
- `a09_results.txt` · SHA-256 `4f033992756b4d89b7d9702f1aea54fde354ec7ef2cbe91f65710c9eb8a73dac`.

### A09 — Cierre de aceptación técnica sintética

Grok, en un chat privado nuevo, reprodujo solo la prueba pendiente del visor
sobre `36c54f114b82c8e96ab28b4f919e61891f4a99a4`. Verificamos que su
huella del guion coincide con Git:
`ab2048cc146f973e530bf90b17d88cbae4fd5b4c4cc51b95d4dc78c772471404`.
Reportó Chrome 148.0.7778.167 y código de salida 0 al ejecutar:

```sh
python -B 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py /tmp/ict4-a09-grok --authority --chrome /usr/bin/google-chrome
```

Todos los campos de su recibo coinciden con Eva, salvo el nombre del
ejecutable. Fixture C, semilla 3: 22 cortes SQLite por dirección
(44 distintos, 88 visitas hacia adelante/atrás), 332 marcadores,
4 comprobaciones de parentesco, 20 de flechas SVG, 34 de protección vigente
y 52 de segmentos de ruptura por dirección. SHA-256 común del visor:
`2782582ef1920606e0ca738123414cc69dbe271da264e7f027204c4405d4603d`.
El JSON transcrito de Grok quedó en Eva, SHA-256 `3dab9be14b6313299fafbf0342768aaa0cf4c17eb8243a42b4ce9fe38a418822`.
No se le dieron los resultados de Eva. El modo privado se verificó en la
interfaz, pero la memoria del revisor no se verificó aparte; esto es
reproducción técnica, no adjudicación ciega histórica.

**A09 cerrada: Fase 3 con 9/9 checks técnicos de laboratorio.** La reproducción
del visor complementa los 8 casos propios, 16 prefijos y 14 pruebas del Espía,
no sustituye esas verificaciones ni certifica visualmente A/B/D. No se declara
aceptación histórica ni se elige variante. No se inicia Fase 4 en este cierre,
ni se abren reservas, modifica D1, toca producción o ejecutan órdenes.


## H4 — Fase 4: bias, momentum y protección

### Controles internos numerados (Fase 4)

- [x] B01 — Reproducir la regresión de A09 y registrar base, fuente sellada y reutilización.
- [x] B02 — Proyectar por carril autoridad, protector, dirección vigente y dirección recordada independiente. Probar alcista y bajista.
- [x] B03 — Derivar momentum estructural de expansión acreditada y fractales internos confirmados con ascendencia vigente, no de una media fija de velas. Un cambio geométrico no convierte el bias.
- [x] B04 — Separar retroceso, expansión, conflicto, neutralidad e indeterminación; definir neutralidad por evidencia, no como relleno cuando falten evidencias.
- [x] B05 — Persistir bias mientras conserve protección; CHoCH y discontinuidad detienen la acreditación, sin dar señal contraria. Probar reemplazo, suspensión, e inicio de autoridad por un BOS nuevo, nunca por simple regreso del precio.
- [x] B06 — Registrar el estado y sus causas como eventos tipados en MSG V2; reconstruir exactamente cada corte desde SQLite y comprobar que el overlay no cambie fases 1–3 ni D1.
- [x] B07 — Comparar A/B/C/D para EUR/USD usando 2024 de contexto y 2025 de desarrollo: prefijos OHLC recalculados, casos espejo, recuentos sin seleccionar variantes. Guardar recibos y hashes.
- [x] B08 — Verificación interna separada, regresión acumulada y publicación de evidencia reproducible. Las dudas metodológicas pasan a la auditoría consolidada; no se marca aceptación externa.

### Cadena continua de H4 (decisión del propietario, 19-dic-2026)

Desde A09 (base `d7cba2ac30d5b9ea54e7a5b1d1a301062b6f90b9`), cada fase 4–9 que pase sus controles internos entrega su salida a la siguiente sin esperar un dictamen externo. Cada fase conserva pruebas unitarias, integración, regresión, reconstrucción por prefijos, paridad y resultados de verificación interna del Espía. La Fase 10 reúne un solo paquete de revisión independiente. Las casillas de aceptación externa aplazadas se mantienen pendientes; ningún dictamen ni validación histórica se declara por anticipado. Sin consultas intermedias a Grok, sin cambios D1, sin abrir reservas, sin datos privados en GitHub y sin producción ni órdenes.

Reutilización preliminar: `authority_h4` de Fase 3 como fuente de acreditación y protección, `hierarchy_h4` como fuente de hechos geométricos, replay y resolución tipada MSG V2 como medios de reconstrucción. No se reutiliza el momentum de tres velas de `estado_mercado.py`: responde al precio reciente, no a un cambio de autoridad o una relación jerárquica. Graphify auditado en la revisión de código `36c54f1`; los commits posteriores al código son documentales.

### Fase 4 — Cierre técnico interno (19-dic-2026)

Candidato de código `9719c2fa84ec81912a14bf0584f41a5eb9a38200`; base A09 `d7cba2ac30d5b9ea54e7a5b1d1a301062b6f90b9`. **B01–B08: 8/8 internos. Aceptación metodológica independiente pendiente**, acumulada para Fase 10.

- Regresión base: 265/265. Regresión acumulada: 270/270. Los 12.448 cuadros de Fase 3 se conservaron al separar la nueva lectura. No se cambiaron el árbol operativo ni los flujos D1; `H4_READING` es explícitamente optativo.
- EUR/USD H4: 1.558 cortes de contexto 2024 y 1.554 de desarrollo 2025 por variante; 116 prefijos recreados desde OHLC (29 por variante), 12.448 cortes recuperados tras reapertura SQLite; cero referencias no resueltas. Chrome: 44 cortes sintéticos entre ambos sentidos, 88 visitas hacia delante/atrás y 704 comprobaciones de texto del tablero.
- Verificación interna del Espía: encontró y se corrigieron dos defectos. Un reemplazo externo nuevo no hereda el estado geométrico cerrado de su antecesor; un regreso dentro del objetivo extingue la expansión anterior sin retirar el sesgo ni reactivarse por otro cruce de precio sin BOS acreditado. Contrapruebas en alcista y bajista. La prueba espejo del estado no implica invariancia matemática de los detectores C/D a una reflexión aditiva del precio.
- La autoridad activa acredita sesgo; una suspensión lo deja indeterminado; CHoCH invalida el protector y lleva a transición, no a reversión acreditada. Impulsos opuestos se muestran como retroceso solo con anidamiento confirmado; conflicto y momentum desconocido son salidas válidas. Neutral es un tramo confirmado sin dirección acreditada, no un relleno para huecos.
- Duda metodológica abierta: alta frecuencia de autoridad vigente sin fase/momentum concluyentes. No ampliar cobertura ni elegir A/B/C/D por recuento. El Espía también detectó un fallo en el resolver ante una referencia de autoridad anterior pero existente; el replay generado no contiene ese caso, y **la prueba adversarial es obligatoria en Fase 5**.
- Recibo histórico SHA-256 `63ad95af9c67a1885d1ce9606cb167482f902400c2496ee89915a22bd635ccbf`; navegador `77e20007dc3eb7590f0bc1754269fc332b072116a2c37f36c223d62ba310dd33`. Graphify offline: 1631 nodos y 5034 enlaces en el JSON, SHA-256 `88452a717f4f1dd38537b8de05870ba36f6f1ff62b72949b22ac490a290497ac`, incluyendo `reading_h4`. No se publicaron velas ni recibos privados.

| Variante | Alcista | Bajista | Transición | Indeterminado | Momentum indeterminado |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 924 | 103 | 499 | 28 | 1113 |
| B | 924 | 103 | 499 | 28 | 1113 |
| C | 635 | 371 | 548 | 0 | 1156 |
| D | 567 | 517 | 470 | 0 | 1225 |

Reproducción en laboratorio, con destinos nuevos fuera de Git:

```sh
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B -X utf8 10_LABORATORIO/Experimentos/replay_fractal_h4.py --reading RECIBO_FASE3_DIR FUENTE_SELLADA_2024_2025 SALIDA_PRIVADA_NUEVA
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_NAVEGADOR --reading
```

Reservas cerradas; sin GitHub Actions, despliegue ni órdenes. Se habilita solo la Fase 5 en laboratorio.

## H4 — Fase 5: integración MSG V2

### Controles internos de integración (Fase 5)

- [x] G01 — Auditar esquema, visor y almacén existentes; conservar identificadores de Fases 1–4.
- [x] G02 — Validar referencias de lectura a autoridad vigente, protector y lectura anterior. Rechazar referencias válidas pero obsoletas, así como un sesgo alterado, sin cambiar la evidencia aceptada.
- [x] G03 — Reconstruir la lectura usando únicamente los eventos inmutables recuperados de SQLite; comprobar equivalencia contra el tablero y el motor, incluso hacia atrás.
- [x] G04 — En el mismo visor, mostrar los enlaces de causa, autoridad interna/externa, fase y protección. El navegador muestra el resultado; no deduce estructura.
- [x] G05 — Control interno del Espía, regresión, reconstrucción por prefijos, verificación histórica y visual con recibos reproducibles. La referencia multitemporal D1 se registra como dependencia de Fase 7; se conserva su metodología y nunca se inventa ese enlace. Aceptación externa diferida.

### Fase 5 — Cierre técnico interno de MSG V2 (19-dic-2026)

**G01–G05 verificados internamente.** Base de Fase 4 `36dba1a505b74cf71224b27ba3df4cfdf36b68aa`; código `fcc5bbc2de2c9a006a1e97b7feb6ee08215cb997`. Se reutilizan visor, esquema y SQLite, sin alterar los 12.448 cuadros históricos de Fase 4: mismo SHA-256 de la base `20ed13922a6a5a24ab619e999f3626ee93f50790c09d611dd0e37264b370a86e`. Se reconstruyó la lectura desde nodos y enlaces sin confiar en el tablero; 116 prefijos OHLC recalculados. El navegador dibujó los dos sentidos: 44 cortes, 88 visitas, 704 comprobaciones de tablero y 28 comprobaciones del inspector (vela causal o lectura previa).

272/272 regresiones. Verificación interna del Espía: 30 cortes sintéticos en dos sentidos; encontró y confirmó correcciones para referencias con tipo no válido, momentum o fase inválida, conflicto inconsistente y lectura ausente al iniciar o cambiar autoridad. Se rechaza apuntar a un protector desactualizado o falsear la dirección acreditada. La paridad valida datos, no la exactitud metodológica del momentum. La conexión real a D1 queda en su fase existente (7); no se inventó un enlace ni se cambió D1.

Recibos histórico `63ad95af9c67a1885d1ce9606cb167482f902400c2496ee89915a22bd635ccbf` y Chrome `165962be3dbf343056f2d244d3d6029ea21dc24ad3f29710d8eac99a4d18d66d`. Graphify offline de código: 1639 nodos, 5058 enlaces en JSON, SHA-256 `5e34384a016d63cc19e885579319c1095e0270be3c9d8a7c73378fa22f70b902`. Reproducción con los comandos `--reading` de Fase 4 en directorios nuevos. Sigue Fase 6. La aceptación independiente sigue diferida al paquete final. Reservas cerradas. Sin producción, órdenes ni publicación de datos privados.

## H4 — Fase 6: zonas FVG y POI

### Controles internos de zonas (Fase 6)

- [x] Z01 — Reusar `lectura_fvg.fvg_events` y el renderizador `ICTGeometry`; no crear otro detector ni otra forma. Solo tres velas consecutivas cerradas.
- [x] Z02 — Identidad inmutable y dos límites exactos. Enlazar la vela inicial, intermedia y de confirmación. Relevancia estructural y elegibilidad de POI separadas: vincular a BOS compatible con evidencia directa en el mismo cierre, a su movimiento y pivotes cuando estén acreditados, o dejar alcance indeterminado explícitamente.
- [x] Z03 — Ciclo incremental de toque, mitad, mitigación, invalidación y discontinuidad no resuelta. No deducir un recorrido intravela sobre un salto. Casos espejo y exactitud en toques de borde.
- [x] Z04 — MSG V2 y replay preservan la geometría, la historia y los rectángulos desde el cierre de nacimiento; verificación en navegador y almacenamiento.
- [x] Z05 — Comparación A/B/C/D en el mismo periodo autorizado, prefijos, regresión y contrapruebas internas. Sin señales operativas; dictamen externo diferido.

### Fase 6 — Cierre técnico interno de FVG/POI (19-dic-2026)

**Z01–Z05 verificados internamente.** Base `06337c5d04060dd96ab1105f8a90eb6991077cf1`; código `83d64d0acc924ef1f2cbeb727c1e6c52875a392e`. Se conservan el detector de tres velas y la geometría rectangular del proyecto; la capa H4 no interpreta un salto de precio como desequilibrio continuo ni declara ejecución de una orden. Se registran nacimiento, toque, mitad, mitigación, invalidación y suspensión, sin alterar las rupturas, jerarquías o protección existentes. La condición de POI candidato requiere alcance acreditado por un BOS compatible en el mismo cierre, con tramo y pivotes identificables; sin evidencia el alcance queda indeterminado. No hay requisito de forzar vínculos.

276 regresiones, 116 prefijos de OHLC y 12.448 cortes privados recuperados desde SQLite. Chrome: 44 cortes sintéticos de dos sentidos, 88 visitas, 80 visitas con rectángulos positivos, sin zona antes del nacimiento. Verificación interna del Espía: 48 prefijos espejo, recuperación tras tres duraciones de interrupción, cierres previos de duración variable y controles con precio o vínculo al BOS manipulado. Detectó y se corrigieron el salto puro de precio con hora continua y la pérdida de referencia estructural conservando falso POI.

| Variante | Nace sin alcance probado | Interno | Externo |
| --- | ---: | ---: | ---: |
| A | 298 | 4 | 7 |
| B | 298 | 4 | 7 |
| C | 302 | 1 | 6 |
| D | 300 | 1 | 8 |

Recibos histórico `edf39f968b722d7f98c3496832d746f174a5dd942be9dc37fc8c58d2f4a74d3e` y Chrome `76e51dca8df287db6d4171623384ba10208052f0fa20513705adc9414fa8874c`; Graphify offline `9ab8f7f7ebcf517a1d1ebdda08e3061422ef081449d12eab80dcba4337d25045`. Reproducción: `replay_fractal_h4.py --zones FASE3_DIR FUENTE_SELLADA SALIDA_NUEVA` y `MSG_V2/autoprueba_paridad_h4.py SALIDA_NAVEGADOR --zones`. Sin datos privados publicados. Las zonas son observaciones, no señales de entrada. Se abre solo Fase 7; D1 y las reservas siguen intactos.

## H4 — Fase 7: contexto superior D1

### Controles internos del contexto superior (Fase 7)

- [x] C01 — Consumir la memoria D1 C2 ya sellada, por símbolo, identidad, método, disponibilidad y fuente. Sin recalcular ni modificar D1; todos los valores se rotulan provisionales.
- [x] C02 — Elegir independientemente el D1 conocido al abrir H4 y el conocido al cerrar. Al cierre simultáneo, el D1 nuevo solamente pertenece al enlace de cierre. Si falta evidencia, conservar nulos y estado distinto de neutral.
- [x] C03 — Adjuntar al MSG V2 del mismo H4 una referencia con procedencia y lectura de alineación/oposición. No copiar toda la gráfica ni confundir la anotación D1 con la autoridad H4.
- [x] C04 — Comparar H4 con y sin contexto y con contexto modificado en pruebas sintéticas. Deben preservarse fractales, rupturas, niveles, zonas y lecturas H4. Validar prefijos, replay, SQLite, navegador y regresión.
- [x] C05 — Verificación interna, evidencia versionada y dudas pendientes. No resolver ni certificar la jerarquía de D1 en esta fase.

### Fase 7 — Cierre técnico interno de D1 → H4 (19-dic-2026)

**C01–C05 verificados internamente.** Base `f3281e236c4e60d6be00a3932b0972b257cbdba6`. Código `68d69c086bdedf39a125ba23b94de6d0adc1aa26`. Se adjunta únicamente la memoria D1 C2 sellada, por referencia original, método y SHA-256 de origen; no se recalcula D1 ni se le atribuye autoridad sobre H4. La salida D1 se rotula provisional: momentum ausente se conserva nulo, y el blanco en el conocimiento no significa neutral. En 518 cierres simultáneos por variante, el D1 nuevo se conoce al cierre de H4, no en su apertura.

280 regresiones; 116 prefijos recreados, los 12.448 cuadros de H4 idénticos con/sin contexto fuera de la anotación. La versión reforzada volvió a proyectarlos y coincidió exactamente con SQLite. Chrome: 44 cortes sintéticos y 968 campos visuales comparados. Espía interno: 528 comparaciones positivas y 14 controles inválidos rechazados por dirección; se detectaron y corrigieron omisión de contexto D1 conocido, inconsistencia bajo un mismo ID, declaración de procedencia inválida y fuentes futuras, entre otros defectos.

| Variante | Alineado | Opuesto | D1 indeterminado | H4 indeterminado |
| --- | ---: | ---: | ---: | ---: |
| A | 346 | 74 | 1020 | 114 |
| B | 346 | 74 | 1020 | 114 |
| C | 337 | 55 | 1020 | 142 |
| D | 328 | 55 | 1020 | 151 |

Recibos histórico `69e728b3db6f1da7e293a7ea917843a19ade914f81585a05e15246b35e2f04b2`, paridad del refuerzo `95885debc3d61bbd22a14a278bbc8c35b31d87230c12abce3a4feaa5ef33f5f4`, navegador `4350f28d97e51b0eca0a4166e3a86d76a5b500ff0e15f51f05a50e9e4453dbaf`. Graphify offline `a571a4b308e4701b7fec15b3a443fcdb92be93f3cf9fb754dd3fa1fe15c9c92c`. Reproducción con `replay_fractal_h4.py --context-d1 FASE3_DIR FUENTE_SELLADA SALIDA` y `MSG_V2/autoprueba_paridad_h4.py SALIDA --context-d1`. D1 no certificado, reservas cerradas, sin órdenes, despliegue ni publicación privada. Se habilita Fase 8.

## H4 — Fase 8: replay estructural integrado

### Controles internos del replay consolidado (Fase 8)

- [x] R01 — Mantener una sola proyección MSG V2. Probar recuperación causal desde el origen y reabrir SQLite en las cuatro variantes autorizadas sin recalcular el pasado ni alterar D1.
- [x] R02 — Verificar en Chromium real cambio de variante, avance/retroceso y cortes compartidos con fixtures A/B/C/D; inspeccionar marcadores, rupturas, niveles, FVG y tablero por separado.
- [x] R03 — Comprobar ausencia de evidencia futura, paridad de proyección con SQLite y estado correcto tras reinicio y navegación inversa. Publicar comandos y recibos; verificación interna separada y aceptación externa diferida.

### Fase 8 — Cierre técnico interno del replay consolidado (19-dic-2026)

**R01–R03 verificados internamente.** Base `4b4702c57381e0b3b78138cc3295080209199fef`, código `3e5ee241d506d24bf4d457bb4fa5de5585345e69`. Ningún modelo ni dato se modificó. Se reutilizan 12.448 cortes reabiertos desde SQLite y 116 reconstrucciones desde prefijos OHLC del mismo artefacto sellado de Fase 7. Chromium real admitió el archivo histórico privado de 89,801,809 bytes con el mismo flujo de carga del visor, y verificó 16 cortes representativos (inicio, contexto, desarrollo y final en A/B/C/D) mediante grafo y tablero. El límite anterior de 50 MB impedía abrirlo; el selector local admite hasta 128 MB. El servidor de prueba solo escucha en loopback, no expone archivos; su transporte de prueba no cambia el CSP del visor entregado.

En sintético: 352 visitas con cambios de variante hacia adelante/atrás en ambos sentidos, además de las 88 visitas focales del método C. Paridad de nodos, aristas, marcadores, protecciones, zonas, segmentos y tablero; reinicio y rechazo de nodos futuros. No se cambia a una variante si todavía no posee un corte conocido. Verificación interna del Espía por ejecución de los manejadores reales en Node: tres cambios válidos/causales, una variante sin cortes, y umbral de archivo en tres límites; no es un dictamen externo. Regresión: 280 pruebas locales.

Recibos privados `b809e56a6f8b37c3562487d5217d54daf37e9c66042ef25f8c171b19ef1701da` y sintético `e14907b26d5f92932b0c83a6672fab73fb27f097950405ddcf45621b0597475d`. Graphify offline `8fe4185ab8b59fd698f7e8069d01760c1ca39c6d6759fe35d9ea577729445ad1`. Comandos del mismo guion `MSG_V2/autoprueba_paridad_h4.py SALIDA --complete` y `MSG_V2/autoprueba_paridad_h4.py SALIDA_LOCAL --private-smoke REPLAY_SELLADO_DIR`. La inspección visual histórica es muestral; no certifica la interpretación del mercado. Se habilita Fase 9. Reservas cerradas, sin órdenes ni producción.

## H4 — Fase 9: entrega informativa a H1

### Controles internos de entrega H4 a H1 (Fase 9)

- [x] H01 — Extender el contrato existente de proyección con una entrega únicamente informativa de H4, identificada por símbolo, variante, corte H1, tipo de consulta y versión experimental.
- [x] H02 — Recuperar el último cierre H4 disponible desde MSG V2; incluir sesgo, estructura interna, momentum, protección, objetivos, zonas vigentes, contexto D1 provisional e identidades de evidencia. Sin deducir un sesgo H1 ni órdenes.
- [x] H03 — Verificar nulos y referencias causales antes/al/después de un cierre H4, cortes H1 históricos autorizados, recomputación de prefijos, paridad con replay y regresión. Verificación interna; aceptación independiente diferida.

### Fase 9 — Cierre técnico interno de la entrega H4 → H1 (19-dic-2026)

**H01–H03 verificados internamente.** Base `7d638fbfd4fb325ea88e74454fe054bb2e3c3781`, código `d10fde8f728cce9780ec6ae9bfb5a0d58bde0cd5`. H1 recibe únicamente la foto más reciente de H4 a su momento de consulta, sin modificar el detector de H1. El contrato indica símbolo, variante, fuente, corte, consulta de apertura/cierre, sesgo y momentum H4, protección, objetivos, POI vigentes y D1 provisional. El contexto todavía no conocido permanece nulo. Sin ejecución de órdenes.

Se probaron 12.428 consultas H1 de desarrollo 2025 (apertura y cierre de 6.214 velas H1) por variante: 49.712 devoluciones totales, 84 reconstrucciones de prefijo; tiempos y objetos coinciden con SQLite. Verificación interna del Espía: 704 consultas sintéticas, control de zona inválida retirada al cierre, símbolo y variante ajenos rechazados, y defecto de lista H4 desordenada corregido y reproducido en ambos sentidos. 282 regresiones acumuladas. No se modifica la estrategia ni se infiere un sesgo H1.

Recibo SHA-256 `8b8a3518c38a3d1735c5da20ba26258f4b1d609e3bc2f29f5df6d61645511739`; Graphify offline `3b8de7f9963d047078f80eed527804cfd87e96e2de187b981e78feff108975f0`. Reproducción: `replay_fractal_h4.py --handoff REPLAY_SELLADO_DIR FUENTE_SELLADA_2024_2025 SALIDA_LOCAL_NUEVA`. Se prepara el paquete único de Fase 10, sin contactar al revisor. Reservas y producción intactas.

## H4 — Fase 10: preparar auditoría consolidada

### Controles de preparación del dictamen único (Fase 10)

- [x] Q01 — Congelar el candidato técnico: revisión, huellas por fuente, periodos permitidos, metodología y criterios de aceptación. Dejar A/B/C/D separadas.
- [x] Q02 — Entregar paquete neutral con casos sintéticos reproducibles, plantilla de dictamen y manifiesto SHA-256. Sin veredictos, claves, datos privados ni horizontes posteriores al corte.
- [x] Q03 — Asentar en el paquete técnico separado los comandos, recibos y alcance verificable de fractales, jerarquía, autoridad, sesgo/momentum, FVG, contexto D1, entrega H1 y replay. Distinguir paridad técnica de aceptación histórica.
- [x] Q04 — Registrar diferencias metodológicas y controles pendientes. Detener ejecución autónoma al dejar el paquete listo; no contactar revisores ni marcar aprobación externa.


### Fase 10 — Paquete consolidado listo; puerta independiente abierta (19-dic-2026)

**Q01–Q04 completados exclusivamente como preparación interna.** H4 Fases 4–9 cerradas técnicamente; 282 pruebas acumuladas. Candidato congelado para revisión: bbb9992435117ebf4ee298c90db27107058e5d8c; árbol: dee252d70c5c90aa321d4cd6af6ed7d5e0c81cb0. No se congela una metodología aprobada ni se selecciona A/B/C/D.

Paquete privado ICT4_H4_AUDITORIA_CONSOLIDADA.zip, SHA-256 e2eac4daa227b34081b62ae32c13b0723b951a6860d3357f04fb41d55f9eae7b, con instrucciones, versión, hashes por fuente, recibos agregados, comandos y alcance de verificación. Contiene el ZIP interno PAQUETE_CIEGO_ENTREGAR_PRIMERO.zip, SHA-256 c8d5a09108293afc67f911a9e97cc047e172510652f329a5541a9dc2ef521621: 12 fichas sintéticas, velas hasta cada corte, gráficas sin anotaciones, rúbrica y plantilla. La clave de comparación queda en Eva en archivo separado; no se entrega al revisor. No se publica ningún ZIP, vela, respuesta o archivo privado en GitHub.

Siguiente acción fuera de ejecución autónoma: un revisor no expuesto recibe **solo** el ZIP ciego y devuelve el dictamen bloqueado. Solo después puede contrastar paquete técnico y desacuerdos. La prueba sintética no certifica metodología histórica ni D1. OBSERVE_ONLY_NO_ORDER, entry_authorized=false. Reservas 2019–2023 y 2026 cerradas. Sin consultas a Grok, GitHub Actions, órdenes o producción.

- [ ] Aceptación consolidada independiente del candidato H4. **Dictamen recibido y conciliado; la aceptación metodológica sigue pendiente.**

### Fase 10 H4 · Conciliación posterior al dictamen (19-dic-2026)

- [x] Proteger original y comprobar 4 hashes/12 IDs antes de abrir la clave.
- [x] Reproducir 32 pivotes, 14 cruces y 98 zonas con OHLC sintético; las 7 alertas no pertenecen al dictamen registrado.
- [x] Contrastar A/B/C/D: 48 reconstrucciones SQLite, 840 prefijos y 282 pruebas.
- [ ] Aceptación independiente de metodología H4: **evidencia insuficiente**. Quedan escala y jerarquía comparables, adjudicación de los dos sesgos opuestos y reglas de reapertura. No se elige variante ni se continúa a H1. [Detalle en el plan H4](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#fase-10--conciliación-del-dictamen-ciego-h4-19-dic-2026).

### Autoridad H4 · Cierre de investigación y criterio pendiente (19-dic-2026)

- [x] AD1. Linaje y cruce causal validados para adquisiciones, reemplazos e invalidaciones observados.
- [x] AD2. Comparadas 604 asignaciones externas y 161 BOS internos; ascenso no automático.
- [x] AD3. Cinco pares y 1527 cierres con sesgo opuesto cartografiados en MSG V2.
- [x] AD4. Descompuestas las 16 divergencias FVG. Sin cambio de ciclo por alcance.
- [x] AD5. 282 pruebas, 260 prefijos, 62240 cortes SQLite y 80 comprobaciones de Chrome histórico.
- [ ] Corregir y revalidar tratamiento de confirmaciones simultáneas en A/B sin modificar el candidato de referencia.
- [ ] Certificar desempate de autoridad y validez histórica con evidencia independiente autorizada.
Sin H1. Ver respuestas Q01–Q40 en [el plan H4](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#autoridad-fractal-h4--resultado-y-auditoría-q01q40-19-dic-2026).

### H4 multiescala: continuidad de la autoridad y empates A/B

- [x] E01: evaluación simultánea contra el estado previo, cinco pares, 92 cierres con dos confirmaciones y 31.120 cuadros A/B sin diferencias por permutación; MSG V2 rechaza el enlace del mismo cierre.
- [x] Controles de desarrollo E02–E06/E09–E10: 1.527 genealogías contrastadas, dos ascensos estrictos no duplicados, simetría y causalidad verificadas; 285 pruebas. Los V2 FVG conservan geometría y ciclo de vida.

Ver [resultado, reproductor y límites en el plan H4](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-multiescala-h4-cierre-t%C3%A9cnico-e-incertidumbre-metodol%C3%B3gica).

- [x] E07/E08 (protocolo ejecutado): 1.512 cierres agrupados en 116 episodios direccionales y 241 materiales; 259 cambios en 31 episodios materiales. Cero refutaciones directas bajo el criterio fijado. La ablación aisló el valor contractual de persistencia, testigo y linaje sin cambiar el motor. [Resultados y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-de-e07e08).
- [ ] Aceptación H4: validar con revisor independiente la política de autoridad entre escalas; no promover ni elegir variante con estas pruebas de desarrollo.

### Genealogía de autoridades rivales H4

- [x] Reconstruidos los 63 cierres focales AUD/USD (dos pares, cuatro episodios), con controles en los cinco pares, evidencia espejo y prefijos.
- [x] Rúbrica y paquete ciego de 19 casos preparados; SHA-256 registrado, clave privada separada. Sin enviar a un revisor.
- [ ] Dictamen metodológico independiente: no se elige autoridad universal; H4 sin certificar. Sin H1 ni reservas.

[Auditoría, resultados y comandos](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-de-la-auditoría-genealógica-h4).

## H4 — Conciliacion de nacimiento y persistencia

- [x] Verificar y reprocesar las 19 fichas y las 68 ramas; separar nacimiento de supervivencia.
- [x] Confirmar el primer nacimiento sin autoridad previa en 30 vistas y comprobar ausencia de ciclos.
- [x] Conciliar referencias, protectores y resoluciones en privado con MSG V2.
- [ ] Contraste metodologico independiente con prueba de primer nacimiento, reemplazo y controles espejo. H4 no certificado.

[Resultados y limites](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#nacimiento-y-persistencia-de-autoridad-h4-conciliación-de-la-ronda-ciega).

### H4: soporte visual del ciclo de autoridad

- [x] Galería de desarrollo: 14 replays sintéticos espejo, 42 capturas y 42 comprobaciones por prefijo y reconstrucción SQLite; [galería y replay sintético](Evidencias/H4_AUTORIDAD_VISUAL/README.md).
- [ ] Cruzar casos visuales históricos autorizados de los cinco pares y resolver las discrepancias de alcance/protección. Separar validación de mercado de ejemplos de software.
- [ ] Aceptación metodológica independiente con rúbrica neutral de nacimiento, persistencia, reemplazo e invalidación; sin entregar al revisor la galería comentada.

### Ciclo de autoridad H4: contraste histórico tras la guía visual

- [x] Insumos sellados: baseline remoto, cuatro variantes congeladas, A/B+E01 separados, cinco pares sin reservas, seis dictámenes originales, 14 replays y 42 capturas sintéticas.
- [x] Reconstrucción causal 2024–2025: 131 prefijos desde OHLC y SQLite; 93.360 cuadros espejo del auditor. Matriz por par y vista en [el agregado](Evidencias/H4_CICLO_HISTORICO_AGREGADO.json).
- [x] Conciliación de siete ramas × seis vistas: 24 con ambos niveles ya disponibles pero orden de pierna incompatible; 18 con identidad no disponible. Los dos protectores previos activos son el mismo episodio GBP/USD en dos vistas.
- [x] Separar reemplazo sin toque, cierre al otro lado durante la vigencia, CHoCH, suspensión y nueva adquisición. El salto GBP/USD con reloj continuo no se convierte en reversión.
- [x] Verificación histórica del visor en Eva: 50 fichas, 150 capturas, replay con OHLC al corte, líneas activas y grafo; el índice y las capturas permanecen privados.
- [ ] Aceptación metodológica independiente: protector antes/después del objetivo, autoridad previa, saltos con reloj regular y abstención de lotes rivales. No fijar ganador ni abrir reservas.

### H4: orden de pivotes y saltos
- [x] O1/O2: contraste causal, 18 vistas elegibles sólo como rol alternativo, seis CHoCH y 18 controles no disponibles.
- [x] J1/J2: cuatro saltos únicos comprometidos, políticas separadas con historial intacto.
- [x] Q1: 91 prefijos, espejo, regresión offline 290/290, capturas didácticas y custodia del paquete neutral.
- [ ] Aceptación independiente de alcance y salto; sin ampliar a H1 ni abrir reservas.

- [x] Contraste focal F1–F5: diez vistas se reducen a tres rupturas. La etiqueta de protector posterior no agrega alcance verificable ni transferencia externa. Nueve capturas privadas reutilizadas; 290/290 pruebas. H4 pendiente de revisión metodológica independiente.

### H4: preparación de revisión metodológica
- [x] M01–M03: verificadas las huellas, recreada la ceguera tras identificar que V2 era reproducible desde el código publicado, rúbrica y custodia separadas.
- [x] M04: autorización de Rubén y envío verificado a Espía GPT sin la clave.
- [x] M05–M10: diez dictámenes sellados y conciliados. Salvaguardas parcialmente corroboradas; **no se aprueba H4 completo** ni se abre validación reservada.

- [x] I1–I5: cinco desacuerdos clasificados por identidad, disponibilidad o alcance del objetivo común; 15 prefijos y cinco cruces espejo. Sin ganador metodológico, política de salto ni certificación.

- [x] T1–T6: contraste acotado de elegibilidad y alcance. 12 prefijos y cuatro ablaciones emparejadas. Se conserva el cruce, no la autoridad externa sin un testigo adicional. Igualdad al abrir no acreditada en el archivo histórico; no cambia el motor. [Resultado y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#elegibilidad-al-abrir-y-evidencia-de-alcance-externo). V01-V10 siguen abiertos.

- [x] N1–N6: investigación del nacimiento sin padre ejecutada. C0/C1 son evidencia geométrica y C2 identifica progresión, pero se activa también en invalidación sin giro. No se aprueba como regla de autoridad. [Resultados y visuales](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-nacimiento-de-autoridad-sin-padre).

- [x] Cierre de la tesis sobre nacimiento sin padre: cinco pares, 7.770 cierres de desarrollo. Se rechaza el testigo como regla suficiente; condicionar cualquier alta futura a evidencia nueva e independiente. [Dictamen y controles](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#dictamen-de-cierre-autoridad-inicial-h4). No certifica H4 ni cambia el motor.

- [x] Lote comparativo preregistrado y ejecutado: distancia 3 falsas frente a 12, mismos tres positivos anticipados y misma demora; CUSUM pierde los tres. [Resultados, limitaciones y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-lote-h4). Autoridad inicial abierta, sin cambio del motor.

- [x] 45/45 omisiones H4 auditadas en cinco lotes. [Cuello de botella: disponibilidad del protector](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditoría-paralela-de-los-45-positivos-no-anticipados). No se acredita autoridad a un nivel anterior por defecto.

- [x] Selección de protector previo: cuatro filtros ejecutados en paralelo, ninguno supera aceptación de desarrollo. [Matriz](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-ningún-filtro-de-protector-previo-pasó-el-umbral). No resuelve la autoridad inicial.

- [x] Marcado de tramo grueso e interno antes de romper: 218 prefijos sellados, sin mejora estable en ambos sentidos. [Resultado y contraste visual](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-un-mismo-quiebre-del-tramo-principal-dos-desenlaces). Autoridad inicial sigue abierta.

- [x] Vela H4 anterior: rechazo y cierre opuesto medidos en 218 episodios. [Resultados](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-la-vela-anterior-avisa-pero-no-basta-para-descartar). Útil como aviso de un intento local fallido, no validado como descarte automático ni cambio de autoridad.

- [x] Híbrido de memoria y filtros, comparación completa: 771 cortes adicionales con memoria persistente; los vínculos permiten atribuir pérdidas de apoyo, no anticiparon las 68 vueltas al rango con vínculo. [Resultados, validación y límites](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-híbrido-más-memoria-y-trazabilidad-no-autoridad-acreditada). No integrado al motor.

- [x] Tres apoyos y escalera H4 ejecutados en cinco lotes. [Resultado](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-tres-referencias-distintas-y-pérdida-por-escalones): pérdida local no equivale a pérdida del origen; ninguno de los escalones anticipó el desenlace en la muestra. Sin certificación H4.

**H4, seguimiento a la pérdida del origen (desarrollo):** verificado con cinco pérdidas, 65 prefijos, cinco espejos y siete controles. Un avance con apoyo, seguido dos H4 después por recobro del precio anterior; no se reacredita autoridad por recobro. Tres seguimientos extendidos censurados. Sigue pendiente la aceptación de autoridad externa; 290 regresiones intactas. [Reglas y evidencia](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-el-%C3%BAnico-avance-con-apoyo-volvi%C3%B3-a-cruzar-el-origen).

**H4, actividad del feed (desarrollo):** contraste causal de ticks completado; no supera la puerta de incorporación como filtro (pierde 2 de 3 positivos previos). Queda como observación, no autoridad. [Resultados](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-m%C3%A1s-actividad-no-un-filtro-de-autoridad).

**H4, defensa tras el quiebre (desarrollo):** completado el contraste causal. Cuatro avances con apoyo, ninguno con retesteo; no procede una regla obligatoria. Independencia y acreditación siguen pendientes. [Evidencia](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-no-hubo-retesteo-en-los-cuatro-avances-con-apoyo).

**H4, primer toque del protector activo (desarrollo):** muestra de 12 contactos (9 defensas, 3 pérdidas); ninguno de los dos estados se convierte en sesgo ni en certificación. [Resultados por tipo de contacto](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-defender-el-nivel-no-confirm%C3%B3-continuaci%C3%B3n).

**H4, robustez entre variantes (desarrollo):** 41 contactos únicos; el toque no determina el sesgo posterior. [Evidencia causal y desglose](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-la-ampliaci%C3%B3n-no-confirma-un-sesgo-despu%C3%A9s-del-toque). No cambia la puerta de aceptación.

**H4, cadena después de la defensa (desarrollo):** completada la secuencia de ruptura, auditoría de cobertura y durabilidad. De 26 defensas sólo hubo una ruptura adicional con apoyo intacto, bajista, cuyo objetivo se recobró antes de una extensión. No supera la cobertura mínima. [Criterio y recibo](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#cierre-de-la-cadena-una-sola-ruptura-adicional-y-no-se-sostuvo).

**H4, réplica en par nuevo (2015–2018):** NZD/JPY, cuatro años, 36 contactos únicos y 14 defensas (7 por sentido), sin ninguna ruptura adicional que completara la cadena. Sigue sin acreditarse la regla. [Evidencia reproducible](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-r%C3%A9plica-de-cuatro-a%C3%B1os-en-nzdjpy).

**H4, deterioro en NZD/JPY (desarrollo):** auditadas 22 pérdidas, 15 alcanzaron otra referencia antigua y sólo una mostró nueva autoridad opuesta causal en su variante. No promover giro por pérdida. [Desglose y recibo](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-deterioro-no-equivale-a-giro-externo).

**H4, genealogía del caso NZD/JPY +6:** ablación técnica completada. Sobreviven cruce y nuevo pivote; no se acredita una pierna externa preconocida. Sin promoción de autoridad. [Evidencia](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#dictamen-el-cruce-existe-el-alcance-externo-no-queda-acreditado).

**H4, reloj de apertura (desarrollo):** 143/1.084 activaciones externas tienen empate del objetivo/pierna; 22/79 firmas dan un nuevo cruce posterior, no rehabilitan el cruce original. [Auditoría](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-el-empate-de-apertura-es-recurrente). Conservada la transición independiente y la puerta metodológica.

**H4, anotación temporal en MSG V2:** verificada en navegador y SQLite, con 143 empates reproducidos en 79 firmas. La advertencia no cambia autoridad, fuerza histórica ni replay. [Demostración y comprobantes](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditor%C3%ADa-de-disponibilidad-en-el-inspector-msg-v2).

**H4, CUSUM acumulado (desarrollo):** 0/22 recruces anticipados; 3/16 avisos tempranos de deterioro, no de giro. Se conserva como alarma experimental y se registra el estado de las hipótesis comparadas. [Detalle](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-acumulativo-cusum-avisa-en-algunos-deterioros-no-anticipa-el-recruce).

**H4, seis líneas metodológicas (desarrollo):** contraste acumulativo terminado, sin promoción. Coexistencia multiescala y regiones confirmadas como descripción; orden intravela no identificable. [Tabla y recibos](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultados-de-los-seis-contrastes).
## H4: auditoría causal de genealogía entre escalas

- [x] Reusar las seis pruebas y mantener sus conclusiones negativas.
- [x] Congelar criterio no circular; conservar origen, confirmación y disponibilidad de ambas escalas.
- [x] Contrastar geometría, dirección, ancla común y clasificador congelado sobre 79 cortes.
- [x] Someter a controles padre falso, simultaneidad, doble toque y pérdida de apoyo.
- [x] Verificar 79 prefijos, 79 recíprocos, SQLite, Chromium y 290 regresiones.
- [x] Reutilizar el visor privado antes/evento/después con relación tipada.
- [ ] Demostrar evidencia estructural incremental: 2 pares de control comparables, 0 testigos gruesos históricos. Evidencia insuficiente; no se acredita autoridad externa ni se certifica H4.

Resultados y reproducción: [plan H4](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-de-la-auditoría-causal-entre-escalas).

## H4 — Frontera, protector y autoridad

**20-dic-2026 · Revisión documental.** El [resultado nocturno](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-nocturno-dos-hechos-que-deben-quedar-separados)
rige la interpretación de los controles anteriores. H4 sigue sin certificarse.

- [x] Cotejar la huella del recibo y recorrer los [72 cortes guardados de EUR/GBP y EUR/USD](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#dos-recorridos-de-forexclub-en-2025). En el primer cruce hubo un empate y un caso sin candidato previo, respectivamente.
- [x] Separar el primer regreso del cierre final. En EUR/USD hubo devolución en R+5 y otro cruce a favor en R+6. En EUR/GBP hubo devolución en R+6. Ambos conservaron el protector del recruce R.
- [x] Conservar el resultado negativo de dos cierres y la distinción entre seis velas desde R y doce desde la apertura elegible. Las 290 regresiones corresponden al ensayo anterior.
- [x] Acordar la [comparación con y sin ancla común](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#comparación-con-y-sin-ancla-común). Usar como controles los casos con anclas distintas identificadas que cumplan el mismo criterio temporal.
- [x] Fijar para ambos grupos el orden estricto `confirmación fina < confirmación gruesa < apertura de la vela de cruce`.
- [x] Registrar la aprobación documental de Rubén del 20-dic-2026 para continuar desde estos criterios. El contraste queda pendiente de cierre y H4 sigue sin certificar; el bloque siguiente registra la ejecución parcial.
- [ ] Verificar el orden y la disponibilidad previa en cada prefijo. Contar aparte el orden inverso, los empates entre escalas o con la apertura, los datos ausentes y las referencias tardías.
- [ ] Clasificar las anclas de los casos elegibles y comprobar la comparabilidad por geometría, fuente, par, sentido y condición de cruce.
- [ ] Identificar un testigo de escala previo para el nacimiento y el relevo que descarte el cruce interno y la pérdida sin giro.
- [ ] Verificar que quedan episodios independientes. Fijar exclusiones, solapamientos, mínimo y controles por fuente, par y sentido antes de ver desenlaces. Evitar duplicados de variantes y recruces.
- [ ] Comprobar en cada prefijo que frontera, pierna y protector eran conocidos estrictamente antes de abrir. Separar empates, saltos y compromisos previos. Verificar también el reflejo.
- [ ] Registrar extensión, devolución, pérdida del protector y cierre final por separado. Aplicar 96 horas inclusive sin imputación, comparar con el control estricto y distinguir censura de ventana completa sin evento.
- [ ] Informar los denominadores y las causas de exclusión. Si falta comparación, conservar el dictamen de evidencia insuficiente y las reservas cerradas.

El [plan H4](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#continuación-del-contraste-de-autoridad-h4) conserva las definiciones, las preguntas pendientes y los criterios de cierre.

#### Evidencia parcial del contraste de anclas con ForexClub 2012–2018

- [x] Tramo autorizado expresamente; cinco pares y umbrales sin ajuste.
- [x] Selección sellada antes de examinar desenlaces: 27 comparaciones alcistas y 31 bajistas. Pasaron 116 prefijos y 116 espejos de desenlace.
- [x] Igual recuento de extensiones en ambos grupos; más devoluciones con ancla común. No promovida como criterio.
- [ ] Acreditar autoridad externa mediante un testigo independiente; H4 sin certificar.

[Resultado, límites y huellas](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-con-forexclub-h4-20122018).

#### Síntesis acumulativa del ciclo H4

- [x] Matriz de hipótesis, recibos y resultados acumulados. Se distingue hecho observado, arquitectura, inferencia no promovida y criterio metodológico abierto.
- [x] Trazado de identidades, cierre, procedencia y puntos de falsación de V01–V10 en las fases de nacimiento, persistencia, pérdida y relevo.
- [x] 290 regresiones de laboratorio sin red ni acceso al bróker.
- [ ] V01–V02 y V08: acreditar el alcance mediante testigo independiente de la propia etiqueta. El [contraste focal de dependencia](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditoría-acumulativa-del-ciclo-de-autoridad-h4) dio 0 testigos admisibles en 3 cortes ya conocidos, con 3 prefijos y 3 reflejos verificados; sin testigo nuevo, no reabrir otro barrido.
- [ ] Aceptación metodológica de V01–V10. No se confunde la reproducibilidad de estados con validación del alcance.

- [x] Ejecutar seis hipótesis desde OHLC: 36 sintéticos y espejos, 12 candidatos históricos, MSG V2 y 290 regresiones protegidas.
- [ ] Acreditar apoyo mayor mediante evidencia externa a la representación: unicidad o pertenencia a un extremo no demuestran autoridad. No hubo testigo admisible.

[Dictamen y matriz](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditoría-acumulativa-del-ciclo-de-autoridad-h4).
