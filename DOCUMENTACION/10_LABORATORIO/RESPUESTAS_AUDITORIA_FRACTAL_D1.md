# Respuestas a GPT | Auditoría fractal y sesgo diario

**Alcance:** EUR/USD de ForexClub. 2024 para contexto, 2025 para desarrollo. Sin datos reservados ni cambios al detector. Se contrastan la **auditoría inicial** y las **siete preguntas de seguimiento**. Los resultados C2 describen el motor; no sustituyen el juicio independiente.

## I. Fractales: detector fijo anterior y prototipo por distancia

1. **¿Cuántos candidatos potenciales?** Detector de cinco velas, antes del filtro horario: 69 altos/bajos estrictos con centro en 2024 y 65 en 2025 (134, contando ambos lados por separado). No confundir un candidato geométrico con un swing válido.
2. **¿Cuántos por discontinuidad?** 52 en 2024 y 51 en 2025: 103/134 candidatos geométricos bloqueados en esa etapa. De 514 ventanas posibles, 414 no pasaron el reloj exacto; una ventana no equivale a un fractal.
3. **¿Cuántos por igualdad?** Un empate que sería candidato si se permitiera igualdad, en 2024, también falló la continuidad. Por tanto, ninguno se perdió exclusivamente por igualdad en la base estricta de esta muestra. Falta medir el efecto en la secuencia si se admite asimetría ICT3.
4. **¿Cuántos por repetir nivel?** Cero candidatos suprimidos por ese motivo en la base estricta. Eso no prueba que la regla sea inofensiva si cambian el calendario o los umbrales.
5. **¿Qué días?** Candidatos potenciales de lunes a viernes: 2024, 7/13/17/15/17; 2025, 13/10/15/17/10. Tras continuidad y selección estricta solo quedan miércoles: 17 y 14. Día de la vela central en el reloj del bróker, no del día en que se confirmó.
6. **¿Vela máximo y mínimo a la vez?** Hubo tres centros candidatos a ambos lados antes de filtrar. La base evalúa ambos lados por separado; si pasan, puede almacenar dos extremos con la misma confirmación. Eso no revela cuál se tocó primero. La política “no inferir orden intravela ni encadenarlos como dos swings” debe quedar probada en el nuevo módulo.
7. **¿Cuándo se confirma?** En la base, al cerrar la segunda vela posterior. En C2, al cierre que se aleja lo suficiente del extremo; la fecha del extremo no es la fecha en que se conoce. Mediana de una vela D1 en C2, no requisito fijo.

## II. Estructura: replay C2 D1, 2025

8. **¿Cuántos pasan a swing?** 70 extremos confirmados y 68 movimientos entre extremos opuestos ordenados en el grafo. Son movimientos candidatos; todavía no equivalen a 68 fractales externos validados.
9. **¿Cuántos HH/HL/LH/LL?** 19 máximos más altos, 21 mínimos más altos, 16 máximos más bajos y 14 mínimos más bajos, comparando cada extremo con el anterior del mismo tipo. No son votos de tendencia ni validación de jerarquía.
10. **¿Rupturas descartadas?** El motor primitivo anterior dejó dos cruces en salto y seis sin clasificación en 2025. En C2 D1 se registraron ocho BOS y cuatro CHoCH aceptados; cero eventos ya emitidos de ese tipo fueron rechazados por el filtro posterior del grafo. Eso no cuenta descartes anteriores a la emisión; para eso se instrumentaron niveles consumidos (pregunta 11). No se conocen todos los contraejemplos donde un analista vería un BOS válido que el motor omitió.
11. **¿Cuántos niveles consumidos sin BOS?** Reejecuté el clasificador congelado y observé 32 niveles únicos consumidos al procesar cierres D1 en 2025; 24 no produjeron BOS en ese cierre. Incluyen avisos de giro y otros cruces no promovidos. No equivalen a 24 errores: falta etiquetar el motivo exacto de cada no-BOS y juzgarlo.
12. **¿Qué ocurre con la protección tras un salto?** La base fija borra ancla/tendencia operativas ante una discontinuidad; conserva la historia. C2 conserva el estado en una reapertura compatible si no se invalida, pasa a transición si se pone en duda su protección sin confirmar giro, y ante hueco no explicado retira la vigencia. El grafo retiene la evidencia anterior en vez de fingir continuidad.
13. **¿Se pierde la historia cada fin de semana?** No en el grafo. De 52 reaperturas compatibles en D1, 18 venían con sesgo: 16 conservaron la misma ancla y las otras dos mantuvieron dirección alcista con una continuación que actualizó el ancla. Otros dos huecos se trataron aparte como no explicados. Reapertura compatible no significa calendario histórico acreditado.

## III. Sesgo y siete preguntas posteriores

14. **¿Por qué 259 cierres sin sesgo en el ensayo anterior?** Aquel adaptador conservador produjo 0: 216 cierres sin referencia BOS y 43 con una referencia anterior al último salto que no pasaba como vigente. Su recibo conserva fechas. C2 es otra regla de laboratorio: 59 alcistas + 30 bajistas = 89 cierres con sesgo; 170 sin dirección verificada. No usar el 0 y el 89 como si fueran la misma ejecución.
15. **¿Por qué los 170 sin dirección?** 67 rangos según la regla, 96 transiciones y siete desconocidos. De las 96 transiciones: cuatro avisos nuevos, 40 esperando un par nuevo de extremos, 31 esperando un cierre que lo rompa y 21 con un nivel de ese par ya consumido. De los siete desconocidos: dos huecos, tres sin extremos utilizables y dos con un solo lado. La ficha por cierre guarda el motivo; un rango etiquetado todavía no es un lateral validado por un revisor.
16. **¿Qué sobrevivió desde diciembre de 2024?** El grafo conserva velas y estados históricos. En la frontera concreta de este replay, el último corte anterior a 2025 estaba UNKNOWN, sin ancla activa ni extremos del segmento actual; el primer cierre de 2025 tenía un solo lado confirmado. La escala fijada con 2024 sí continuó. No había una dirección 2024 vigente que traspasar automáticamente.
17. **¿Se conserva sin un BOS nuevo? ¿Qué lo elimina?** Sí: 32 cierres mantuvieron tendencia sin BOS nuevo y 49 registraron retroceso con protección intacta. Un cierre estructural contrario o un salto sobre la protección pone en duda la vigencia; un hueco no explicado la suspende por falta de evidencia. El CHoCH es aviso, no giro confirmado: se exige un nuevo par estructural y un BOS de confirmación.
18. **¿Distingue retroceso y reversión?** Las reglas C2 señalaron 49 retrocesos con ancla intacta y tres giros confirmados; 304 BOS M15 contrarios coexistieron con protección H4 intacta. Queda por demostrar el acierto en los mismos cortes a ciegas y cómo representar dos alcances simultáneos dentro de un mismo marco.
19. **¿Fractales activos hasta invalidación? ¿Hay memoria?** Sí hay historial causal de extremos, confirmaciones, cierres, rupturas y anclas, y cada dirección activa enlaza su protección. No hay todavía un ciclo de vida auditado de *cada* fractal interno/externo: activo, consumido, reemplazado, invalidado o suspendido. Conservar un nodo histórico no lo deja activo.
20. **¿Última dirección conocida sin confundirla con vigente?** La ficha de auditoría las separa: última dirección histórica y estado vigente, con razón y ancla vigente por corte. La primera no habilita un sesgo, un filtro ni una operación. Falta publicar esa distinción en el contrato entre motor, ficha y visor de laboratorio, no en producción.
21. **¿Cuántos son laterales reales frente a limitación del algoritmo?** 67 son *rangos según el motor*, no 67 laterales validados; los otros 103 sin dirección son transiciones o incertidumbre, no defectos demostrados. No sabemos aún cuántos rangos son correctos ni cuántas continuaciones se perdieron. El contraste ciego por regímenes decidirá eso.
22. **¿Coinciden matemática, ficha y gráfica?** El grafo verificado, la ficha de 259 cierres y los prefijos sustentan el cálculo y su historia. Las 12 fichas ciegas respetan sus cortes; todavía no hay comparación de paridad campo a campo con el visor de sesgo final, ni dictamen independiente de niveles. No se da ese punto por cerrado.

**Evidencia de revisión:** [ficha por cierre D1 (CSV)](Evidencias/dictamen_d1_259_cierres.csv). Contiene estados y motivos derivados, no cotizaciones originales. Antecedente público: [auditoría C2](INFORME_AUDITORIA_C2.md).

**Conclusión:** el cuello de botella dejó de ser solamente el conteo fijo. Tenemos un criterio reproducible de conservación; falta comprobar si está eligiendo *el nivel correcto* y si recuerda bien la estructura interna dentro de la mayor.

## Seguimiento del plan fractal

Extracto del checklist de laboratorio, no es un plan nuevo.

- [x] Conciliar el cero del adaptador antiguo con los 89 de C2 y separar los 170 cierres sin dirección por motivo.
- [x] Medir qué sobrevivió al corte de 2024 y auditar las reaperturas direccionales D1 sin imputar cierres.
- [ ] F-01 (E01/E04) Auditar igualdad, repetición y doble extremo: comparar la base contra la regla asimétrica ICT3 y contra desplazamiento, una sola decisión a la vez, con ID, origen, confirmación y motivo por evento. No asumir el orden de dos extremos en la misma vela.
- [ ] F-02 (E02/E05) Registrar el motivo de cada nivel consumido sin BOS (24 en el corte D1), distinguir aviso válido de omisión y comparar con niveles no consumidos; auditar eventos positivos, negativos y huecos.
- [ ] F-03 (E02/E07) Contrastar a ciegas las 12 fichas ya selladas, luego probar jerarquía interna/externa y ciclo de vida por marco: activo, consumido, reemplazado, invalidado o suspendido. Exigir reconstrucción por corte sin reescribir el pasado.
- [ ] F-04 (E03/E08) Revisar una muestra por régimen de los 67 rangos, 96 transiciones y siete incertidumbres; medir etiquetas correctas y estructura omitida, no maximizar cobertura. No usar 2026 para ajustar.
- [ ] F-05 (paridad de laboratorio) Emitir la misma evidencia del motor a ficha y gráfica: última dirección histórica, estado vigente, ID de ancla, marco, hora conocida y motivo. Probar paridad por prefijo e invalidación visible antes de integrar el replay candidato.
