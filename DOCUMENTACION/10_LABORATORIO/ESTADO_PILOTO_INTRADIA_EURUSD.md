# Piloto EUR/USD · estado para revisión independiente

**Borrador, no producción ni certificación.** El piloto mantiene 9 de 23 criterios acreditados. La proyección del visor y el motor se probaron localmente en EUR/USD, GBP/USD y USD/JPY. El cursor, los gráficos y la historia comparten el mismo corte. El historial original no se publica.

- L0, L1, L4, L5 y L6: alcance técnico local verificado; parte de L3 tiene pruebas, no una auditoría exhaustiva.
- L2: huecos visibles y reloj original preservado; fecha y calendario del bróker no certificados retrospectivamente.
- L7 y L8: se incluyen simulador y reconciliación para desarrollo, no un resultado económico acreditado.
- L9: revisión técnica e histórica parcial; quedan por cerrar las comprobaciones gráficas en navegador por separado y la guía de instalación limpia. El revisor puede ejecutar la muestra sintética sin MetaTrader ni credenciales.

Ver [instrucciones de reproducción](REPRODUCIR_BACKTEST_PUBLICO.md) y [plan del piloto](PLAN_PILOTO_INTRADIA_EURUSD.md). Los OHLC, cotizaciones, bases, recibos de cuenta y configuraciones de trabajo quedan fuera de Git. Para comprobar el histórico real se necesita autorización independiente sobre la copia sellada. Sin órdenes, sin despliegue y sin acceso a la muestra reservada.

Avances del 18 de diciembre: [bitácora de laboratorio](BITACORA_LABORATORIO_ICT4.md). El total sigue en 9/23.


## 2026-12-21: lectura D1-H4-H1-M15 y pausa intradia
**Desarrollo retrospectivo, no certificacion.** EUR/USD, ForexClub Demo, 2024-2025. Un solo par. Sin ordenes, produccion, cambios de motor ni apertura de reservas.

### De la frontera al aviso
- H4 -> H1: 49.712 consultas (12.428 por variante), 84 prefijos truncados, 72 controles sinteticos y dos pruebas focales. Comprueba transporte causal de contexto, no autoridad H4 ni detector H1.
- H1 -> H4: dos cruces de la misma frontera EUR/USD terminaron en recobro sin romper los apoyos observados. H1 aclaro el orden; no separo esos recobros de un relevo.
- Prueba focal H4/H1/M15: cuatro cruces, 25 velas H4, 100 H1 y 400 M15 distintas (ventanas solapadas); no se perdieron los apoyos elegidos. El control sintetico mantuvo H1 y H4 identicas mientras invirtio el orden de cierres M15. Un cierre M15 que atraviesa el nivel mayor no confirma perdida H4 por si solo.
- Ampliacion a dos anos: 3.112 H4, 12.442 H1 y 49.764 M15 en la fuente; 3.100 H4 conciliaron en OHLC con ambas escalas inferiores. En 202 ventanas no solapadas con niveles candidatos fijados antes del cruce: 163 sin perdida nativa, 28 solo H1 y 11 en ambas escalas. M15 adelanto 31 de 39 perdidas H1 y cruzo 13 apoyos sin confirmacion H1; cruzo 3 niveles mayores sin confirmacion H4. Se midio geometria y orden, no quien gobierna.

### Aviso, pausa y contextos
Ventanas no solapadas de tres horas en el reloj original del broker, con grillas H1 y M15 completas y OHLC conciliados. Seleccion por fractal confirmado y con origen intacto disponible estrictamente antes de la apertura; no se usan etiquetas de autoridad del motor. El primer cierre M15 mas alla del apoyo H1 pone en pausa la idea; el primer cierre M15 estrictamente del lado protegido la reanuda; igualdad no cambia estado. H1 confirma la perdida en su propio cierre y tiene prioridad en un empate. No se simulan entradas ni se estima P&L.

1. **Aviso base:** 2.844 ventanas; 469 avisos = 282 tempranos + 88 coincidentes + 99 no confirmados dentro de la ventana. Mediana de adelanto: 30 min.
2. **Reloj civil:** 08:00-11:00 locales, ajustadas por calendario civil. Hipotesis separadas del reloj del broker, no asignaciones verificadas. Londres UTC+2: 60 de 95 avisos tempranos, 23 sin confirmar, mediana 45 min; UTC+3: 53 de 76 tempranos, 15 sin confirmar, 30 min. Nueva York UTC+2: 54 de 88 tempranos, 19 sin confirmar; UTC+3: 60 de 96 tempranos, 20 sin confirmar; mediana 30 min en ambos. F1.01/F1.03 siguen abiertas: falta correspondencia historica con UTC y calendario del mismo servidor.
3. **Decision de pausa:** sobre las mismas 2.844 ventanas, 252 pausas se sostuvieron hasta la confirmacion H1 (mediana 30 min); 99 ventanas tuvieron pausa sin confirmar H1 (15 min de pausa mediana). De los 282 avisos tempranos, en 30 no se mantuvo una pausa hasta el cierre H1; no confundir alerta con decision sostenida.
4. **Contexto D1-H4-H1:** se ampliaron los escenarios conservando periodos y regla de pausa. Para esta pasada se toma el ultimo fractal intacto D1 y H4; H1 debe partir desde o despues del origen H4, sin forzar que coincida su direccion. Son candidatos geometricos, no autoridad validada. Cuando falta contexto previo suficiente no se etiqueta.

| Escenario conocido al inicio | Ventanas | Avisos M15 | Pausas sostenidas hasta H1 | Avisos sin confirmacion H1 |
| --- | ---: | ---: | ---: | ---: |
| Continuacion: D1, H4 y H1 alineados | 989 | 164 | 95 | 28 |
| Retroceso H1 contra D1 y H4 | 1.014 | 149 | 81 | 29 |
| Rebote H1 hacia D1 con H4 opuesto | 865 | 133 | 68 | 29 |
| H4 y H1 juntos contra D1 | 992 | 154 | 74 | 36 |
| Total | 3.860 | 600 | 318 | 122 |

Mediana de 30 min en las pausas sostenidas de los cuatro grupos. No trasladar estos resultados a entradas, salidas, ganancias ni autoridad H4. D1/H4 describen contexto, H1 confirma su propio apoyo y M15 puede pausar una idea nueva en laboratorio. Continuacion rindio mejor segun esta metrica descriptiva; no se descartan otros contextos ni se activan alertas.

**Trazabilidad.** Recibos y scripts privados en el laboratorio local de Eva, carpeta `Recibos_20261221`, con manifiesto SHA-256. Se reprodujeron y guardaron los siete ensayos de frontera, aviso, reloj, pausa, escenarios y controles sinteticos; el transporte H4 -> H1 y el contraste anterior H1 -> H4 se registran aqui como antecedentes, no como nuevas ejecuciones del paquete. No hay OHLC, bases ni recibos privados en este cambio documental.
