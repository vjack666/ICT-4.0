# PLAN MAESTRO

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

1. Recepción, calidad y ficha técnica: piloto local disponible.
2. Conectar contexto macro y vigilancia con un corte común.
3. Añadir auditoría, simulación de papel y panel.
4. Probar en paralelo antes de sustituir el productor de ICT 3.0.

La paridad entre motor, OHLC y gráfico se verificó en el alcance descrito por el [piloto de laboratorio](../10_LABORATORIO/ESTADO_PILOTO_INTRADIA_EURUSD.md); no equivale a validación integral ni a certificación.

## Base histórica seleccionada

La [auditoría de migración](../10_LABORATORIO/Migracion_ICT3/AUDITORIA_BASE_HISTORICA_ICT4.md) documenta origen, calidad y ubicación de las referencias descargadas. Primera integración: EUR/USD y prueba de paridad motor–OHLC–gráficos, sin órdenes.


### Ampliación privada ForexClub demo

El laboratorio ya tiene una primera cobertura anterior a la reserva en
las 20 combinaciones de cinco pares y cuatro temporalidades. Esto no
equivale al máximo recuperable: buscar hacia atrás desde cada punto de
control, registrar primer y último timestamp del bróker, conservar los
archivos previos, y auditar hashes, OHLC, huecos y consistencia entre
marcos. Registrar cada bloqueo sin detener las demás series. No incorporar
velas nuevas a la muestra de desarrollo sellada ni abrir la reserva.

La ingesta principal quedó verificada: 20/20 series y 1.104.908 velas.
El extremo antiguo de EURUSD H1 y la causa histórica de los huecos no
se acreditaron. D1 ya corre aislado en los cinco pares con MSG V2;
queda en desarrollo, sin promover calendario ni autoridad a otros marcos.

La regla transversal del laboratorio y el replay tolera hasta 96 h inclusive en D1, H4, H1 y M15;
los huecos menores ya no se investigan exhaustivamente. Causa no
verificada por defecto, discontinuidad mayor para reevaluar. El criterio
conservador queda como comparador y la reserva sigue sellada.

La auditoría por episodios D1 separa dirección, momentum y autoridad.
La mayor autoridad retenida por 96 h no acredita una mejora de sesgo.
Antes de validar o extender, contrastar ejemplos privados con revisión
independiente y congelar la metodología conforme al plan fractal.

D1 ahora presenta por separado la dirección recordada y la acreditada
por el grafo. Los casos de mayor alcance siguen en laboratorio, con
anexo ciego previo a dictamen independiente y sin pasar a H4.


## Seguimiento Objetivo 01 · D1
Adjudicación técnica focalizada registrada en el [checklist HSI/SLA/MSG](../10_LABORATORIO/MINI_CHECKLIST_HSI_BOS_CHOCH.md#adjudicación-focalizada-d1-base-601a9fa). El desacuerdo es de continuidad/escala en un caso y de autoridad del protector en otro. Falta dictamen ciego independiente; no hay cambio al candidato ni apertura de particiones.


## Objetivo 01 · vigencia estructural
Reemplazar protección durante una continuación no equivale a cambiar de sesgo. Se completó el contraste acotado; sigue pendiente la aceptación independiente de D1. No se amplió a H4.


## Objetivo 01 · puerta de aceptación
Paquete ciego privado emitido y validado. Pendiente el dictamen independiente antes de adjudicar, congelar o abrir validación. Sin cambios de producción.


## Objetivo 01 · dictamen recibido
Aceptación D1 pendiente de aclaración causal y estructural. No se congela ni se abre validación.


## Objetivo 01 · aclaración recibida
La causalidad del dictamen aclaratorio quedó verificada. La decisión D1 sigue pendiente de probar jerarquía externa, no de corregir fechas. Reservas cerradas.


## Objetivo 01 · dos decisiones separadas
Investigación de ascenso cerrada; capacidad no certificada. Congelamiento D1 bloqueado por aceptación independiente bajo el alcance vigente.
