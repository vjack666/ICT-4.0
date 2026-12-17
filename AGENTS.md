# ICT 4.0

Empieza por el [índice oficial](DOCUMENTACION/INDICE.md) y aplica el [contrato de documentación](DOCUMENTACION/CONTRATO_DOCUMENTACION.md).
Toda IA guarda su [plan y ficha de traspaso](DOCUMENTACION/15_MANTENIMIENTO/PLAN_Y_TRASPASO_IA.md) antes de aplicar cambios y deja un punto de recuperación durante el trabajo.
Antes de escribir código, aplica el [protocolo de reutilización y pruebas](DOCUMENTACION/15_MANTENIMIENTO/Actualizaciones/CONTRATO_VERSIONADOR.md#flujo-obligatorio).
Toda referencia `*.py.ref` se evalúa y prueba antes de activar su adaptación. No ejecutes el original; registra cada alta y su evidencia en el [catálogo de fuentes](DOCUMENTACION/10_LABORATORIO/Migracion_ICT3/CATALOGO_FUENTES_MIGRADAS.md#registro-de-promoción-de-referencias-python).

Para cualquier cambio, sigue la [búsqueda de impacto y cierre de punta a punta](DOCUMENTACION/15_MANTENIMIENTO/Actualizaciones/CONTRATO_VERSIONADOR.md#búsqueda-de-impacto-y-cierre-de-punta-a-punta): rastrea todas las referencias y verifica los accesos que usa Rubén antes de darlo por terminado.

Las funciones del proyecto no activan agentes. El piloto es local, sin órdenes reales ni demo y sin publicar credenciales o datos operativos. No cambies cuentas, permisos ni tareas por una edición documental; conserva el trabajo ajeno y verifica con pruebas reproducibles.

`AGENTS.md` se queda en la raíz porque Codex lo detecta en esa ubicación; las instrucciones y los contratos detallados se guardan en DOCUMENTACION.

Para cambiar gráficos, eventos o replay, usa la [skill de geometría de ICT 4.0](DOCUMENTACION/04_MOTOR_TECNICO/Skills/ict-market-geometry/SKILL.md).
Para recuperar decisiones de ICT 4.0 o seguir dependencias entre archivos, consulta la [memoria de ICT 4.0](DOCUMENTACION/12_MEMORIA/README.md). Usa solo su Engram aislado y el grafo local de Graphify; no mezcles memorias, no sincronices datos sin autorización y contrasta cada resultado con su fuente.
