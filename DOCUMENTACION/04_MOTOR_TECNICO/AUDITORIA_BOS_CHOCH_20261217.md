# Auditoría matemática: BOS y CHoCH

**Estado:** diagnóstico reproducido el 17-dic-2026. Propuesta para laboratorio, no instalada en el motor.

## Qué encontramos

- La [especificación de ICT 2](Fuentes_ICT2/02_MSS_CHOCH.md.ref) ya diferenciaba continuación, aviso de cambio, y confirmación posterior. Su [Python antiguo](../../04_MOTOR_TECNICO/Estructura/CHOCH/Fuentes_ICT2/choch.py.ref), en cambio, compara medias de 20/50 y extremos rodantes de 20 velas; no materializa el mismo contrato.
- El [BOS de ICT 4](../../04_MOTOR_TECNICO/Estructura/BOS/bos_observacion.py) estima la dirección con los últimos dos altos y bajos confirmados. [CHoCH](../../04_MOTOR_TECNICO/Estructura/CHOCH/choch_observacion.py) sigue la dirección y el nivel protegido por el último BOS. No es la misma fórmula: las dos lecturas pueden tener una dirección previa distinta en la misma vela.
- El [ejemplo de MQL5 Market Structure Sentinel](https://www.mql5.com/en/articles/22249) es una referencia de implementación, no una exigencia de usar sus filtros. La [documentación de TradingView](https://www.tradingview.com/pine-script-docs/concepts/repainting/) advierte que un pivote marcado en la vela original no se conocía entonces; se debe respetar su confirmación. La [biblioteca Python Smart Money Concepts](https://github.com/joshyattridge/smart-money-concepts/blob/master/smartmoneyconcepts/smc.py) usa velas a ambos lados del pivote y reprocesa la serie: no se usa como sustituto directo del detector causal.

## Comparación reproducida

296.040 velas de EURUSD, GBPUSD y USDJPY en D1/H4/H1/M15. Hubo 212 velas con ambas etiquetas en la misma dirección: 211 rompieron precios distintos y una rompió el mismo precio, con pivotes de origen distintos. Ninguna compartió a la vez precio y pivote. Por ejemplo, en EURUSD H4 el BOS alcista rompió 1.10549 y el CHoCH alcista rompió 1.10497. Al agrupar por par, marco y vela, 8.157 BOS más 2.687 CHoCH son 10.632 velas únicas, no 10.844 oportunidades.

La diferencia de precios no justifica contar dos oportunidades. Sí justifica conservar ambos niveles en la evidencia técnica. Repetición: [auditar_solapamiento_estructura.py](../../10_LABORATORIO/Backtesting/auditar_solapamiento_estructura.py) sobre las tres capturas selladas de la cohorte.

## Propuesta: un estado de estructura por par y temporalidad

1. Mantener un solo estado vigente: alcista, bajista, en transición o sin definir. Registrar un nivel de continuación y el pivote contrario protegido. Los niveles tienen que estar confirmados antes de la vela que los rompe.
2. Probar el cruce estricto con la misma operación causal: para subida, cierre anterior menor o igual al nivel y cierre actual mayor; para bajada, al revés. Si rompe **a favor** el nivel de continuación, emite BOS. Si rompe **en contra** el pivote protegido, emite CHoCH y abre la transición.
3. Si en esa vela cruza un segundo nivel en la dirección nueva, anotarlo como evidencia, no como segundo evento principal. Solo una vela posterior puede confirmar el nuevo sesgo mediante un nuevo BOS. Sin confirmación, el aviso no acredita giro.
4. No arreglar el conteo borrando evidencia pasada. Probar casos alcistas y bajistas, mecha sin cierre, igualdad, dos niveles en una vela, hueco y confirmación tardía; luego comparar con la cohorte sin cambiar el tramo de evaluación. Los reinicios por discontinuidad de D1 se investigan aparte: aún no está probado qué huecos son cierres normales.

No se añade un filtro de entrada, no se cambian ecuaciones activas ni se envían órdenes.

[Comparación experimental de pivotes sin conteo fijo](PRUEBA_PIVOTE_POR_MOVIMIENTO.md). No modifica la máquina de estados propuesta.
