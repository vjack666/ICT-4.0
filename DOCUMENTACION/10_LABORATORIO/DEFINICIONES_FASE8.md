# Fase 8: definiciones de laboratorio V1

Modo de observación. El almacén sellado D es fuente de eventos de estructura y zonas: se abre en solo lectura y el piloto no lo modifica. Se usa el reloj del bróker declarado, no se infiere UTC retrospectivamente.

## Regla congelada para el piloto

1. D1 aporta el último BOS/CHoCH conocido y el rango entre swings confirmados, con sus velas originales. El contexto diario se declara insuficiente si falta un extremo, la estructura está sin clasificar o falta evidencia por un hueco posterior. Esto no se convierte en filtro de entrada.
2. Un caso nace cuando el laboratorio D enlaza, en H4, un BOS a un FVG activo del mismo impulso. H4 entrega los dos bordes originales y su identidad. El ID del caso se deriva de la zona y del BOS H4, no de su posición ni de la fecha de ejecución. Un FVG competidor crea otro caso. No se hereda el reemplazo por nuevo BOS de la lógica antigua ni se impone una caducidad por conteo fijo tras nacer.
3. Un H1 cerrado **después** del nacimiento registra el primer solape de su rango con la zona. No puede usar un H1 que cerró al mismo instante que nació H4: parte de esa vela precede a la expectativa.
4. Un M15 posterior al toque H1 confirma en observación si un BOS del mismo sentido cierra fuera del borde cercano a favor. Un cierre M15 más allá del borde opuesto invalida; tiene prioridad. No se confirma con mechas, igualdades ni usando la misma vela del toque. Un FVG mitigado sigue siendo evidencia histórica y no se reasigna; el caso sigue hasta su resolución por las reglas anteriores.
5. Un hueco en H4/H1/M15 que se solape con la vida del caso impide certificar el orden: pasa a SIN_EVIDENCIA cuando se observa el hueco. No se completan velas. Los casos nacidos tras el hueco se evalúan por separado. En cierres simultáneos se procesa D1, H4, H1, M15; la primera confirmación M15 exige que el toque ya fuera conocido en un cierre anterior.

## Referencias adaptadas, no instaladas

- [linaje ICT2](../../04_MOTOR_TECNICO/POI/Fuentes_ICT2/lineage.py.ref) y [ancla ICT2](../../04_MOTOR_TECNICO/POI/Fuentes_ICT2/poi_anchor.py.ref): identidad de padre y tiempo de conocimiento comparable entre marcos; no adoptar dependencias pandas ni ordinales de un solo marco.
- [invalidación ICT2](../../04_MOTOR_TECNICO/POI/Fuentes_ICT2/invalidation.py.ref): fijar la condición al nacer; no adoptar su timeout fijo, veto heredado ni componentes de ejecución.
- [contrato ICT3](../../04_MOTOR_TECNICO/Multitemporal/Fuentes_ICT3/ict3_contract.py.ref): cuatro autoridades y contrato observacional; no migrar servidor, automatizaciones, DTO antiguos ni M5/M1.
- BOS, CHoCH, FVG, SQLite y orden de cierre reutilizados desde la memoria existente. No se cambia la cohorte ni sus hashes.

## Caso de control

Una zona alcista [100, 102] nace al cierre H4 04:00. Un H1 que termina 04:00 no cuenta; a 05:00 un H1 con rango [101, 103] registra el toque. Un BOS M15 alcista a 05:00 no confirma por simultaneidad; a 05:15 un BOS con cierre 103 confirma. En un caso alterno, un cierre 99 lo invalida; en otro, un salto en la secuencia deja SIN_EVIDENCIA. Ninguno autoriza operar.


## Reproducción local

Desde la raíz, ejecuta con Python de la venv los scripts del [laboratorio](../../10_LABORATORIO/Experimentos/Fase8/):

- `auditar.py <memoria-sellada.sqlite3>` reconstruye los tres cortes desde las velas, compara con la bitácora sellada, restaura tras el toque H1 y comprueba la siguiente transición y los IDs.
- `reproducir.py <memoria-sellada.sqlite3> [--cut EPOCH] [--resume checkpoint.json]` escribe el diario de cada cierre y el estado al corte. El checkpoint pasa por huella de estado y procedencia.
- `ficha_diaria.py <memoria-sellada.sqlite3> AAAA-MM-DD` proyecta la ficha del primer cierre M15 de ese día del bróker y los cambios posteriores. No envía nada.
- `visor.py <informe.json>` crea un HTML sin conexiones externas; `probar_visor.py <informe.json>` prueba avance, retroceso, resolución y ausencia de velas futuras en Edge sin ventana visible.
- Los precios, estados y recibos de ejecución permanecen en la carpeta local del laboratorio. Ningún archivo con OHLC se incorpora a Git.

## Ensayo de sesgo D1: contexto para los cuatro marcos

- [x] Preservar la referencia ICT2 y adaptar su idea de estructura confirmada sin cola fija ni votación entre marcos.
- [x] Distinguir contexto vigente, giro pendiente, memoria no verificada e insuficiencia; no sustituir un hueco con velas inventadas.
- [x] Compartir la misma ficha D1 al corte con H4/H1/M15; comprobar que no cambia los casos ni sus decisiones.

Fuente recuperada sin cambios: [narrative.py de ICT2](https://github.com/vjack666/ict2.0/blob/f453bf2a9d35997cec774048a7ead25237399ac9/engine/bias/narrative.py), blob f9c1765650d39e6c7c863aa28c75f8fe68f4bf87. La copia .ref queda en Multitemporal/D1/Fuentes_ICT2; no se importa. El adaptador activo de laboratorio es Multitemporal/D1/contexto_diario.py. Reutiliza la estructura sellada en vez del recorte de la versión antigua, sus ventanas, dependencias y votación entre marcos.

Regla: tomar los swings ya confirmados y el BOS/CHoCH conocido en el corte, no el color de la última vela. Un BOS da dirección solo si el rango vigente está acreditado por el replay; un CHoCH advierte de un giro, no confirma dirección por sí solo. Tras un salto, los extremos se pueden mostrar como referencia no verificada, pero no como rango vigente. Si no hay evidencia suficiente, no adjudicar una dirección. H4, H1 y M15 reciben la misma ficha D1 en el corte actual; ninguna condición D1 excluye un setup.

Evidencia: 152 pruebas aprobadas. En 12 meses de desarrollo, 29/29 casos pasaron de contexto insuficiente a referencia no verificada; 0 rangos vigentes nuevos. Se conservaron identificación, toques y desenlaces (10 confirmados, 7 invalidados y 12 sin evidencia) y la huella del estado. También pasó la prueba de Chromium sobre el visor de EUR/USD, con la ficha compartida al avanzar y retroceder. Recibo privado: ensayo-sesgo-d1-e03671996c5a.json. Sin cambios al detector, producción, órdenes, rentabilidad ni muestra ciega.

## Ensayo 2024 como foto inicial y replay 2025

- [x] Calibrar la distancia de giro solo con los cierres disponibles de 2024 y guardar foto al corte.
- [x] Reproducir 2025 hasta el corte exclusivo de 2026 y comparar D1 estricto con una variante por orden de velas disponibles, sin certificar los saltos.
- [x] Comprobar los prefijos causales y verificar que los conteos originales H4/H1/M15 se mantienen.

Se mantuvieron las marcas originales del bróker. Con las 259 velas D1 cerradas de 2024 se fijó una distancia de giro de 0,520003 %: mediana del logaritmo alto/bajo, convertida a porcentaje. No se recalibró con 2025 ni se usó una cantidad fija de velas para decidir un giro. La foto de 2024 quedó congelada antes de contar resultados de 2025. El replay canónico conserva su precalentamiento previo; la comparación de fórmulas usa únicamente velas de 2024 y 2025.

| Lectura D1 | BOS en 2025 | CHoCH en 2025 |
| --- | ---: | ---: |
| Replay vigente | 1 | 0 |
| Giro por movimiento con continuidad estricta | 6 | 1 |
| Giro por movimiento usando el orden de velas disponibles | 14 | 7 |

La tercera fila es solo sensibilidad: 20 de 21 eventos cruzan al menos un borde sin acreditar entre el pivote roto y el cierre de ruptura. No son estructuras vigentes certificadas. En D1 hubo 54 saltos de cadencia. La variante estricta conserva la comprobación de continuidad para confirmar cada cruce. Más eventos no prueban mejor calidad; el siguiente paso es comparar uno por uno los siete eventos estrictos con sus velas, pivotes y contexto.

Se verificaron 260 prefijos en cada variante: no cambió un resultado anterior al añadir velas futuras. El replay base recorrió 259 D1, 1.554 H4, 6.214 H1 y 24.855 M15 en 2025: 32 casos (7 confirmados, 19 invalidados y 6 sin evidencia). Ninguna variante intervino en los escenarios de H4/H1/M15. Recibo privado: foto-2024-replay-2025-5e2972ca1a98.json. Sin cambios en producción, certificación, rentabilidad ni muestra ciega.
