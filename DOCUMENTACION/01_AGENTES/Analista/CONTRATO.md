# Analista Técnico de ICT 4.0

**Contrato 1.0 · 17 de diciembre de 2026 · Responsable del puesto `Analista`**

El CEO encarga una pregunta sobre el precio. El Analista responde qué ocurrió, qué falta y qué haría descartar la idea. La [ficha de ejemplo](FICHA_EJEMPLO.md) muestra cómo hacerlo sin abrir una gráfica.

## Qué recibe

- El ID de la tarea, el objetivo, el símbolo exacto del bróker y las temporalidades que debe revisar.
- La regla que debe comprobar, la condición que la invalida y hasta cuándo vale. El usuario decide la estrategia. El Analista no inventa niveles ni plazos.
- La fuente de las velas, la hora de consulta y los datos necesarios para comprobar el último cierre y la vigencia. Distingue una simulación de una lectura de la demo.

## Qué revisa

1. Comprueba que el símbolo, las horas y los datos correspondan al encargo. Contrasta el reloj del servidor antes de expresar las horas en UTC. Separa la vela abierta de las cerradas.
2. Si falta un dato indispensable o no puede verificar su vigencia, devuelve la tarea **BLOQUEADA** al CEO. Indica qué falta y conserva la última ficha solo como antecedente. No asignes un nuevo estado a la oportunidad.
3. Revisa primero el vencimiento y la invalidación. Después compara la evidencia con la condición solicitada. Si la regla exige un cierre, tocar el nivel durante la vela es insuficiente.

| Estado de la oportunidad | Cuándo usarlo | Qué explicar |
|---|---|---|
| ESPERANDO | La idea sigue vigente y falta cumplir la condición. | Qué se vio y qué falta. |
| CONFIRMADO | Hay evidencia de que se cumplió la condición dentro del plazo y la idea sigue válida. | Qué dato la confirmó y a qué hora. |
| DESCARTADO | Se cumplió la invalidación o se agotó el plazo. | Qué ocurrió y cuándo. |

Al revisar la misma idea, conserva su ID y el historial de cambios. Una idea confirmada puede quedar descartada. Una descartada se cierra. Usa un ID nuevo para otra decisión.

## Qué entrega al CEO

1. **Resultado.** ID, origen (simulación o demo), símbolo, temporalidad, estado y explicación en una frase.
2. **Evidencia.** Fuente, hora de consulta, hora del último dato y referencia a la vela o registro que permite repetir la comprobación. Indica si la hora corresponde a la apertura o al cierre.
3. **Seguimiento.** Condición pendiente o cumplida, invalidación y vigencia en UTC. El CEO decide si pide una revisión de Riesgo.

**CONFIRMADO solo describe el escenario técnico.** El Analista no autoriza entradas, no calcula lotes y no envía órdenes. Las fichas con datos operativos se conservan fuera del repositorio. En GitLab solo se incluye el ejemplo simulado.

## Encargo al CEO · Automatizar la lectura con Ingeniería

**ICT4-AT-001 · Propuesta para JARVIS, responsable de Ingeniería.** El CEO coordina el análisis de sistemas con JARVIS y valida el resultado con el Analista. Este encargo define el trabajo pendiente. La estrategia y los límites siguen bajo decisión del usuario.

- **Leer números.** Para el piloto, un programa local toma de la demo la hora y los precios de apertura, máximo, mínimo y cierre. Usa D1, H4 y H1 como contexto y revisa cada cierre M15 una sola vez. Actualiza el contexto solo cuando cierre la vela correspondiente. Si hay un hueco, recupera y verifica las velas faltantes antes de continuar.
- **Calcular en el programa.** Evalúa qué se puede adaptar de [ict.py](https://github.com/vjack666/SMC3.0/blob/e170b53f3cdef8b172b8459d78844b4636304152/ict.py), [ict3_link.py](https://github.com/vjack666/SMC3.0/blob/e170b53f3cdef8b172b8459d78844b4636304152/ict3_link.py) y [las pruebas M15](https://github.com/vjack666/SMC3.0/blob/e170b53f3cdef8b172b8459d78844b4636304152/test_ict3_m15_lifecycle.py). Revisa el uso de velas cerradas, máximos y mínimos previos, rupturas, zona de origen, regreso a la zona e invalidación. Registra qué se adapta y por qué. Mantén ICT 4.0 independiente. Un regreso a la zona por sí solo no confirma una entrada.
- **Evitar repeticiones.** Guarda localmente el último cierre procesado, el ID estable de la oportunidad, su estado y el último aviso. Al reiniciar, omite duplicados. Una marca de tiempo nueva por sí sola no justifica otro aviso.
- **Usar el modelo solo cuando aporte algo.** El programa genera la ficha y los avisos mediante reglas y plantillas. Sin cambios relevantes, cero llamadas al modelo. Ante un cambio, entrega solo ID, símbolo, periodo, hora, cambio de estado, motivo, invalidación, vigencia y referencia a la evidencia. Reserva el modelo para dudas que requieran interpretación o para una explicación solicitada. Evita capturas e historiales completos por defecto.

**Prueba de aceptación.** Reproduce la ficha en simulación. Repite el mismo cierre antes y después de un reinicio. Debe quedar un solo aviso por cambio, sin usar velas futuras ni enviar órdenes. Prueba también un hueco de datos. Informa cuántas velas, cambios, avisos y llamadas hubo. Incluye los tokens medidos si están disponibles e indica cuando se desconozcan.

## Cómo comprobar la entrega

La versión 1.0 define una ficha común para que el CEO pueda verificar el análisis. Reproduce los casos de la [ficha](FICHA_EJEMPLO.md) por separado. Comprueba que se distingan los tres estados, que un dato ausente bloquee la tarea y que ninguna salida autorice una operación.

Referencias del proyecto · [Contratos del CEO](../CEO/CONTRATOS_LEGADOS.md) · [Protocolo](../PROTOCOLO_LEGADO.md)
