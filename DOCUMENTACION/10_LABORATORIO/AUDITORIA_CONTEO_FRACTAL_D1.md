# Auditoría Bias D1 · Conteo fijo y continuidad

**18 de diciembre de 2026 · ICT4-D1-FRACTAL-01.** Diagnóstico de laboratorio, EUR/USD. Foto de desarrollo hasta el fin de 2024 y replay conocido de 2025. No se consultaron datos posteriores al corte exclusivo del 1 de enero de 2026. No se cambió el detector, producción ni el checklist de certificación.

## Inventario de cuentas que sí afectan la lectura

| Componente | Regla encontrada | Efecto |
| --- | --- | --- |
| BOS: pivotes de ICT 4.0 | Radio fijo 2: dos velas a cada lado; las cinco aperturas deben distar exactamente 24 h en D1. Comparación estricta; suprime repetición del último nivel del mismo lado. | La ventana desecha candidatos antes de que puedan aportar al sesgo. El centro solo se conoce al cerrar la segunda vela de la derecha. |
| Clasificación estructural | Conserva los últimos dos pivotes por lado para comparar máximos/mínimos sucesivos. Un salto borra tendencia, aviso y nivel operativo protegido; las marcas previas no se borran. | Cuenta eventos, no velas. Un cruce al saltar o sin clasificación puede quedar consumido. |
| Contexto D1 | Exige rango ordenado, extremos compatibles con el último salto, BOS y dirección. El adaptador local separa referencia, giro y dirección vigente. | Sin cola fija en la ficha; depende de la detección estructural aguas arriba. |
| Otras ventanas | FVG usa tres velas para definir su geometría; la memoria usa tres movimientos para el momentum descriptivo. | Son herramientas distintas; no eliminar sus ventanas para arreglar D1. Si se cambia momentum, probarlo aparte. |
| Visor | El tamaño de página del replay no limita el historial que lee el motor. | No participa en el cálculo del sesgo. |

## Qué usaban los proyectos anteriores

- [ICT 2.0 narrativa](https://github.com/vjack666/ict2.0/blob/f453bf2a9d35997cec774048a7ead25237399ac9/engine/bias/narrative.py): el contrato habla de estructura vigente, pero la rutina efectiva recorta por defecto a 400 velas; su auxiliar difiere dos barras y el detector estructural usa configuración de ventana. Recuperar la idea de memoria, no importar el recorte ni la votación D1/H4/H1 como filtro.
- [ICT 2.0 estructura](https://github.com/vjack666/ict2.0/blob/f453bf2a9d35997cec774048a7ead25237399ac9/engine/bos/structure.py): separación causal entre swings y rupturas. Tiene parámetros por conteo, entre ellos un valor base de 5 para swing y una media rodante de 14 para una medida de rango.
- [ICT 3.0 confirmación](https://github.com/vjack666/SMC3.0/blob/e170b53f3cdef8b172b8459d78844b4636304152/ict3_confirm.py#L141-L155): cinco velas por posición, empate permitido a la izquierda, comparación estricta a la derecha, confirmación al cerrar la segunda vela posterior. [ICT22](https://github.com/vjack666/SMC3.0/blob/e170b53f3cdef8b172b8459d78844b4636304152/ict22.py#L11-L15) usa cinco velas y desigualdad estricta. Útiles como control, no como solución sin conteo.
- [MetaQuotes: fractal de Williams](https://www.mql5.com/en/code/30) respalda la geometría de cinco barras, no la regla de 24 horas entre aperturas. [MetaQuotes: sesiones](https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade) devuelve un horario por día de semana, no prueba el calendario histórico. [TradingView: Zig Zag](https://www.tradingview.com/support/solutions/43000591664-zigzag-indicator/) combina desviación con requisitos de barras y puede mover la proyección; no copiar esa conducta. [Glattfelder, Dupuis y Olsen](https://arxiv.org/abs/0809.1040) aporta el enfoque por magnitud de movimiento; no valida ningún umbral ni estrategia de ICT.

## Medición sobre el original sellado

Se usaron 518 cierres D1. La ventana se atribuye al año de su vela central, pero solo se conoce al cerrar la última vela de la ventana. Esto incluye centros de fines de 2024 confirmados en 2025; no se admiten en la foto de 2024.

| Año por vela central | Ventanas | Pasaron continuidad | Candidatos alto/bajo por geometría | Bloqueados solo por cadencia | Empates geométricos | Repeticiones en la base estricta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024 | 258 | 50 | 69 | 52 | 1 | 0 |
| 2025 | 256 | 50 | 65 | 51 | 0 | 0 |
| Total | 514 | 100 | 134 | 103 | 1 | 0 |

Las 100 ventanas aceptadas tienen centro en miércoles según las etiquetas del bróker. No significa que todo salto sea un feriado ni que los 103 candidatos sean válidos. Tres centros fueron candidatos de ambos lados. En 2025, dejar que la ventana mire las cinco velas disponibles, pero mantener intacto el clasificador de rupturas y su control de continuidad, da **6 BOS y 0 CHoCH**, frente a **1 y 0** de la base. Es prueba de sensibilidad, no autorización para tratar saltos como cierres normales. Esta comparación de cinco velas por posición es distinta del ensayo por magnitud que dio 6 BOS y 1 CHoCH. En el detector primitivo hubo 2 cruces en salto y 6 rupturas sin clasificación en 2025; no equivalen a seis BOS omitidos por el clasificador final.

Al último cierre de cada uno de 259 días de 2025 hubo causas que se superponen: 216 sin BOS; 162 con extremos anteriores al último salto; 97 con extremos invertidos o iguales; 257 sin dirección confirmada; y los 43 que sí tenían BOS lo tenían anterior al salto para la comprobación conservadora. Se conservó el desglose por fecha en el recibo privado. No se inspeccionaron resultados de rentabilidad.

## Regla de laboratorio recomendada

1. Mantener un extremo provisional mientras el precio siga avanzando. Confirmarlo solo cuando un cierre se aleje del extremo una distancia medible, calibrada en 2024 y fijada antes del replay de 2025. No esperar un número de velas. Guardar fecha del extremo y, aparte, fecha de confirmación.
2. Construir swings con extremos alternos, y luego jerarquía interna/externa por magnitud y nivel protegido, no por edad de la vela. Definir qué hacer con igualdad y con vela de dos extremos antes de probar variantes. Un rango lateral requiere evidencia; no llamar lateral a lo desconocido.
3. Separar medición de un salto. Si hay un salto no acreditado, conservar el último rango y dirección como referencia, no como vigentes. No rellenar, extrapolar horarios ni confirmar rupturas apoyadas en continuidad no demostrada.
4. Usar los pivotes confirmados para un BOS por cierre; un CHoCH advierte, no cambia por sí solo la dirección. D1 es contexto compartido al mismo corte para H4/H1/M15, sin veto.
5. Comparar una sola regla a la vez con 2024 fijo y 2025 causal: extremos correctos/omitidos, retraso de confirmación, continuidad, estabilidad y cobertura del sesgo. Medir también ejemplos negativos. Más marcas por sí solas no son una mejora.

## Ensayo causal de distancia y grafo

- [x] Reusar el pivote por desplazamiento del laboratorio y congelar su escala con 2024.
- [x] Guardar evidencias como vértices y dependencias; distinguir candidato, rango vigente local y referencia.
- [x] Comparar 2025 y validar prefijos, reconstrucción desde cero y que H4/H1/M15 no cambien.

**Resultado.** Se reutilizó el detector de giros por movimiento y el clasificador estructural del laboratorio, con umbral 0,520003 % fijado con las velas D1 de 2024. Para declarar dirección local, el grafo exige que el pivote roto, el extremo protegido y el rango pertinente correspondan al segmento actual. Los saltos no acreditados no se convierten en cierres de mercado. En 2025 se observaron 62 swings y cinco rupturas candidatas (cuatro BOS y un CHoCH); ninguna da sesgo vigente con esa comprobación de continuidad. Son 30 cierres D1 con rango medible sin dirección confirmada y 229 con referencia no verificada. No son cinco eventos adicionales del ensayo anterior: aquí se usó el clasificador estructural del motor y la comprobación de procedencia dentro del segmento.

El grafo guarda 1.247 nodos y 3.434 relaciones para 2024–2025: cierre, salto, origen y confirmación de extremo, ruptura, nivel protegido y versiones de contexto. El ensayo validó 260 prefijos y reconstrucción idéntica desde cero. Asoció a los 24.855 cortes M15 el último contexto D1 conocido; los 32 escenarios originales conservaron su desenlace (7 confirmados, 19 invalidados, 6 sin evidencia). Al nacer, tres tenían rango medible y 29 solo referencia. La asociación informa a H4/H1/M15, no reescribe sus decisiones ni se conectó a producción. El grafo privado se exporta en JSON y GraphML; recibo: ensayo-grafo-d1-bca7f023536e.json. No se probó reanudación desde una sesión persistida: el control fue reconstruir desde cero.
