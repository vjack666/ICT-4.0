# ICT 4.0

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](DOCUMENTACION/03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

Empieza por el [índice oficial](DOCUMENTACION/INDICE.md) y aplica el [contrato de documentación](DOCUMENTACION/CONTRATO_DOCUMENTACION.md).
Antes de escribir código, aplica el [protocolo de reutilización y pruebas](DOCUMENTACION/15_MANTENIMIENTO/Actualizaciones/CONTRATO_VERSIONADOR.md#flujo-obligatorio).

Para cualquier cambio, sigue la [búsqueda de impacto y cierre de punta a punta](DOCUMENTACION/15_MANTENIMIENTO/Actualizaciones/CONTRATO_VERSIONADOR.md#búsqueda-de-impacto-y-cierre-de-punta-a-punta): rastrea todas las referencias y verifica los accesos que usa Rubén antes de darlo por terminado.

Las funciones del proyecto no activan agentes. El piloto es local, sin órdenes reales ni demo y sin publicar credenciales o datos operativos. No cambies cuentas, permisos ni tareas por una edición documental; conserva el trabajo ajeno y verifica con pruebas reproducibles.

`AGENTS.md` se queda en la raíz porque Codex lo detecta en esa ubicación; las instrucciones y los contratos detallados se guardan en DOCUMENTACION.

Para cambiar gráficos, eventos o replay, usa la [skill de geometría de ICT 4.0](DOCUMENTACION/04_MOTOR_TECNICO/Skills/ict-market-geometry/SKILL.md).
