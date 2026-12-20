# Fase 8 · Checklist operativo de laboratorio

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

**Responsable:** Dot. **Estado:** 100% del checklist de fase 8 verificado en laboratorio; no promovido.
**Orden:** EUR/USD primero, después GBP/USD y USD/JPY. Solo D1/H4/H1/M15 y velas cerradas.
**Límites:** no tocar producción ni el experimento congelado; sin órdenes, automatización diaria, OHLC pública, sizing, rentabilidad u OOS de estrategia.

## 8.0 Definiciones antes de programar

- [x] Revisar las referencias de contexto multitemporal, identidad POI, invalidación y estructura; anotar qué se reutiliza y qué se excluye.
- [x] Fijar qué hace vigente una zona y cuándo el contexto se declara insuficiente, sin una ventana fija de velas.
- [x] Escribir `DEFINICIONES_FASE8.md` y el esquema JSON de zona, escenario y evento. Verificarlo con un caso esperado que no dependa de interpretación libre.

## 8.1 Panorama inicial · EUR/USD

- [x] Reconstruir el contexto D1 desde la evidencia histórica disponible; cada nivel debe indicar marco, origen y corte.
- [x] Regenerar la ficha desde la misma captura y comprobar igualdad de contenido y hash.

## 8.2 Una historia D1 → H4 → H1 → M15

- [x] D1 orienta; H4 fija una expectativa y una zona; H1 registra el acercamiento; M15 resuelve con evidencia.
- [x] Identidad de zona y escenario estable. Las zonas competidoras son casos separados; no se sustituyen ni se mezclan.

## 8.3 Continuidad vela a vela

- [x] Procesar todos los cierres M15, incluidos los sin cambio. En un cierre simultáneo, D1 → H4 → H1 → M15.
- [x] Comprobar reinicio, cambio de fecha, retroceso y reanudación con estado idéntico.
- [x] Validar prefijos y huecos: un caso incierto queda `SIN_EVIDENCIA`; los independientes continúan.

## 8.4 Ficha breve y evidencia completa

- [x] Generar ficha inicial y cambios relevantes, con zona, invalidación, expectativa, motivo y vela.
- [x] Comparar tamaño de ficha e historial; mantener el detalle accesible en el replay, no en el mensaje de la IA.

## 8.5 Primera entrega visible y cierre

- [x] Mostrar la historia real de EUR/USD en cuatro vistas; controles de pausa, avance, retroceso y reanudación.
- [x] Repetir EUR/USD con un caso confirmado, uno invalidado y uno sin evidencia; verificar identidad y causalidad.
- [x] Solo después, repetir en GBP/USD y USD/JPY y registrar las referencias adaptadas sin promoverlas.
- [x] Cerrar solo con evidencia reproducible para los tres pares.

## Evidencias

| Hora Ecuador | Resultado | Evidencia |
| --- | --- | --- |
| 15:56 | Referencias y regla V1 definidas | [Definiciones](DEFINICIONES_FASE8.md); se preservan los originales. |
| 15:59 | Primera corrida completa de EUR/USD: 26 confirmados, 40 invalidados, 33 sin evidencia; 74.593 cierres M15 | Recibo privado EURUSD-dffbe19794d0-v2-informe.json. No es prueba de rentabilidad. |
| 16:02 | EUR/USD: tres prefijos reconstruidos sin leer velas futuras; reinicio tras el toque con misma transición, IDs y sin duplicados. Visor local probado en Edge sin abrir otra ventana. | auditoria-70653de08011.json; cuatro vistas, controles y tres desenlaces verificados. |
| 16:02 | Ficha de EUR/USD repetida con el mismo archivo y huella. | 29 dic 2023 (reloj del bróker): 96 cierres, 2 cambios posteriores, 2.694 bytes. |
| 16:03 | GBP/USD y USD/JPY repitieron las tres salidas, tres prefijos por par y reinicio con la misma siguiente transición; tres visores validados en Edge. | auditoria-6d67de1f6b70.json; resultados en el directorio privado del laboratorio. |
| 16:03 | En la muestra diaria, 2.694 bytes frente a 4.764 del diario de 96 pasos; la ficha evita retransmitir pasos sin cambio. | Comparación de tamaño, no medición de tokens ni de rendimiento de una estrategia. |

## Cierre del laboratorio

| Par | Cierres M15 | Confirmado | Invalidado | Sin evidencia |
| --- | ---: | ---: | ---: | ---: |
| EUR/USD | 74.593 | 26 | 40 | 33 |
| GBP/USD | 74.593 | 24 | 41 | 40 |
| USD/JPY | 74.578 | 30 | 40 | 35 |

Son escenarios reproducidos, no entradas ni resultados financieros. Los cortes con huecos conservan ese estado y no cuentan como confirmaciones. La entrega diaria es una proyección local disponible, no un envío automatizado. No se cambia el compromiso de prueba futura ni se publica OHLC.
