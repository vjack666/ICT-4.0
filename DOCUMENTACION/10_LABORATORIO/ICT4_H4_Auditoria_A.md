# ICT 4.0 · Auditoría A, memoria y continuidad

**22 de diciembre de 2026. Resultado de auditoría de sólo lectura y reproducción aislada.**

> Copia pública del informe original. Se omiten cotizaciones de la vela testigo, ZIP, gráficos y recibos privados; se conserva el dictamen y su alcance.

## Dictamen

La memoria general V1 puede reproducir eventos ordenados de las cuatro escalas. MSG V2 persiste relaciones estructurales tipadas en el expediente H4 inspeccionado. No se demuestra todavía una única cadena persistida D1→H4→H1→M15, con composición de velas, genealogía de niveles y seguimiento completo de cada rol. Las casillas 1 y 19 tienen evidencia parcial, no aceptación plena. V01/V02/V08 permanecen abiertas. No se hicieron pruebas de rentabilidad ni operaciones.

## Revisión y procedencia

- main verificada: [855263f](https://github.com/vjack666/ICT-4.0/commit/855263fdf3825658bff69037cc016b5337dedebb).
- Checklist de Dot encontrado en [c8280fe](https://github.com/vjack666/ICT-4.0/blob/c8280fe1d573469262c74233cb6964fa96ddeb8c/DOCUMENTACION/10_LABORATORIO/ICT4_Checklist_medicion_crudo.md), 26 pendientes.
- [Auditoría documental adicional PEAE](https://github.com/vjack666/ICT-4.0/blob/ad1f43486366366552bb2b045eeee7942915024d/DOCUMENTACION/10_LABORATORIO/AUDITORIAS_MSG_V2_PEAE_01.md).
- 12 archivos relevantes de la copia nube 4579adf cotejados por SHA Git blob con main, 12 coincidencias.
- SQLite MSG V2 H4 existente: EUR/USD ForexClub, variante A, 234 cortes del 2 feb al 28 mar 2024. La muestra no es todo el corpus de Eva. Se abrió SQLite con mode=ro&immutable=1. SHA-256 antes y después idéntico: fc9406ab49071be37ffca492a518d1f7b90b660edd32acd33409e826e4577da5.
- Histórico GBP/USD del 2 ene 2024 al 9 may 2025 12:00, reloj de archivo: H4 del recorte aprobado anterior; D1/H1/M15 de los CSV recuperados correspondientes de la Biblioteca. Se discriminaron las fechas por su primera columna antes de interpretar OHLC. Los ficheros recuperados mixtos sólo se materializaron en una entrada privada temporal y se eliminaron esas copias después del recorte. No se interpretaron precios de fechas reservadas ni se accedió a la carpeta de histórico sellado. No se ha acreditado UTC, calendario ni la hora física de publicación. Para M15 se repitió con la fuente recuperada completa elegible, 33.686 barras, en vez de las 33.584 previamente filtradas por coincidencia H4.

## Qué hay físicamente guardado

En el SQLite H4 existente hay una tabla frames(method,cut,payload). El payload contiene dashboard y delta, con velas, nodos, enlaces, desconocidos y no resueltos. 234/234 prefijos de consulta coinciden con el JSON archivado y 234 lecturas se plegaron con la función original fold_h4_readings. PRAGMA integrity_check: ok. 807 nodos; 1.630 enlaces, todos dentro de H4 en ese archivo. 61 fractales confirmados, 61 relaciones de tramo, 92 interacciones, 7 BOS, 4 CHoCH, 11 eventos de autoridad experimental. Cero referencias no resueltas o a un nodo posterior en la comprobación por cierre; 11 referencias desconocidas declaradas. Esto no resuelve empates de apertura ni acredita autoridad. No hay H4_FVG ni H4_D1_CONTEXT en este paquete concreto. El código sí admite ambos de forma opcional.

La memoria general V1 tiene events, meta y checkpoints. Se ejecutaron streams, integrate y restore del código original en un SQLite en memoria. No se creó un grafo alternativo ni se alteraron archivos de motor, producción o los SQLite de origen. Resultado de la reproducción diagnóstica: 132.534 filas de eventos, 44.568 velas de entrada, con la distribución del recibo. En tres cortes elegidos por cuartos del histórico M15 se regeneraron prefijos truncados y se compararon tanto los eventos como el estado restaurado: 3/3 iguales (33.364, 66.609 y 99.248 eventos). Este experimento utiliza las series recuperadas con sus cierres registrados, no afirma haber reconstruido una captura oficial sellada. El reloj de algunas velas indica siguiente apertura a través de una pausa, por lo que la coincidencia de prefijo comprueba determinismo para esos tiempos, no llegada real del dato.

V1 guarda CANDLE con cierre y momentum, no OHLC completo en el evento. El OHLC vive en el insumo. SWING conserva extremo y origen. LIQUIDEZ guarda parent_id del SWING. STRUCTURE guarda BOS/CHoCH y precio protected, referencia de tiempo de origen, sin un enlace padre tipado que identifique el protector. FVG conserva ID, rectángulo y estados de contacto/mitigación, pero no un vínculo obligatorio con el impulso. SCENARIO enlaza un BOS local y contexto de superiores al nacer (último cierre, estructura, ID de último FVG si existe). Se conserva información común al cierre, no genealogía universal de todas las escalas.

## Matriz de las transiciones

| Paso | Persistencia comprobada / implementación existente | Reconstrucción de OHLC por posiciones nominales | Lo que falta |
|---|---|---|---|
| D1→H4 | Contexto en escenarios V1 reconstruidos. MSG V2 tiene attach_d1_context opcional (D1 C2 provisional, IDs, reloj y procedencia en payload). Antecedentes publicados de D1→H4. El SQLite H4 disponible no contiene ese nodo de contexto. | 350/351 D1 exactas; 1 parcial. Entre las exactas, 71 tienen algún cierre padre o hijo distinto del fin nominal. | Comprobar corpus persistido con D1 y H4 juntos, y su relación composición/estructura. Empate de disponibilidad separado. |
| H4→H1 | handoff_h4 existe. Se ejecutaron 6 consultas de control sobre los 234 cortes EUR/USD; recupera upper_context o None, preservando ID de lectura. | 2.100/2.108 H4 exactas; 8 parciales. Entre las exactas, 68 tienen algún cierre no nominal. | Persistencia de enlace H1 a cada vela/impulso/límite y su historial de acciones. El handoff devuelve un sobre H1 neutral, no un grafo H1 completo. |
| H1→M15 | V1 incluye ambos marcos y contexto H1 al nacer un escenario M15. Fase 8 implementa un enlace por escenario (toque H1 en FVG H4 y BOS M15 posterior). | 8.419/8.423 H1 exactas; 4 parciales. Entre las exactas, 72 tienen algún cierre no nominal. | Identidad y composición explícita por vela, contactos de niveles heredados y dependencia del impulso común. No se encontró persistencia universal en MSG V2 inspeccionado. |

En las tres comparaciones: cero discrepancias OHLC con todos los hijos presentes (tolerancia 1e-8); las demás cuentan como parciales, no como velas inventadas ni prueba de falla del proveedor. Se usa una cuadrícula nominal 24h/4h/1h/15m; un tramo parcial puede corresponder a horario o cobertura. Los recuentos de cierres no nominales se superponen con los exactos. Los precios conciliados acreditan composición geométrica. Una dependencia de autoridad requiere otro criterio. La consulta H4→H1 usa cut<=time; cuando coincide con OPEN no prueba precedencia física. Ejemplo real de composición: 4 ene 2024, D1→6 H4, H4 08:00→4 H1, H1 09:00→4 M15; todos los OHLC coinciden.

## Testigo H1: vida de un máximo sustituido

Reproducción V1 de un caso real GBP/USD, en horas originales del archivo.

- 2 ene 2024, 10:00: origen 1.27598. Confirmación disponible 13:00. ID LIQUIDEZ ec3cdaacfddaeb8e48ab1d6c36669cbc, parent_id SWING 770d529aa8c6778643169f032e3c47f6.
- 3 ene, 13:00: evento SUSTITUIDA. La restauración del estado activo deja de devolver ese objeto. El diario retiene la creación y sustitución.
- 5 ene, vela 17:00–18:00: Mecha supera 1.27598 y cierra por debajo. El contacto se reconstruye desde las velas. En el historial de ese ID hay únicamente las dos filas anteriores. No se registró allí el barrido posterior.
- Total de sustituciones en la reproducción: 5.383, no número de barridos omitidos ni de oportunidades. No se proyecta la frecuencia del ejemplo al conjunto.

El código V1 sólo vigila una referencia de liquidez pendiente por lado. Con la sustitución o el primer barrido/cierre deja de seguirla como activa (también usa un estado genérico TOMADA cuando se supera por mecha y el cierre es igual). Por eso el historial de roles actual y los contactos físicos posteriores deben distinguirse. Conservar la creación y el fin de rol; las velas permiten reconstruir contactos de un nivel anterior sin atribuirle automáticamente autoridad.

## Qué falta y próxima decisión

1. Inventariar con Dot los almacenes completos de Eva por esquema, marco y cobertura; comparar los IDs reales de los contextos D1 y H4, las entregas H1 y los escenarios M15.
2. Confirmar si existe un vínculo de composición tipado y persistido por vela en las tres transiciones, y el historial completo de roles por origen. Si no existe, una adaptación futura a los objetos existentes, sin fusionar por precio ni crear infraestructura paralela.
3. Conciliar relojes, saltos y cortes estrictos antes de utilizar la primera visita. No estimar Londres/Nueva York.
4. Pasar a B sólo en rutas con origen, reloj y continuidad suficientemente acreditados. El caso sustituido es una carencia concreta de la V1 reproducida y un control para B. No marca completada la casilla 19 en todo el histórico de Eva.

## Fuentes de código

- [estado_mercado.py](https://github.com/vjack666/ICT-4.0/blob/855263f/04_MOTOR_TECNICO/Memoria/estado_mercado.py#L80-L175)
- [construir_memoria.py](https://github.com/vjack666/ICT-4.0/blob/855263f/10_LABORATORIO/Backtesting/construir_memoria.py#L49-L79)
- [proyectar_msg_v2.py](https://github.com/vjack666/ICT-4.0/blob/855263f/10_LABORATORIO/Experimentos/proyectar_msg_v2.py#L581-L625)
- [replay_fractal_h4.py](https://github.com/vjack666/ICT-4.0/blob/855263f/10_LABORATORIO/Experimentos/replay_fractal_h4.py#L226-L370)
- [expectativas.py](https://github.com/vjack666/ICT-4.0/blob/855263f/10_LABORATORIO/Experimentos/Fase8/expectativas.py#L192-L215)

El recibo privado y los scripts reproducen la parte de la nube. No es un dictamen metodológico final. No hay cambios del motor, D1/H1, producción, órdenes ni reservas.
