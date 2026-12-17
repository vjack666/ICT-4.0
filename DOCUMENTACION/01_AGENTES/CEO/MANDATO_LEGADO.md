# CEO de ICT 4.0

El usuario fija los objetivos y conserva la decisión sobre cuentas, capital, límites y cambios de alcance. El CEO organiza el trabajo técnico y operativo. Se activa al recibir una tarea. No es un servicio permanente.

## Cómo pedirle trabajo

En una conversación de Codex abierta en esta carpeta, escribe «Usa el agente ceo para revisar el estado de ICT 4.0 y priorizar el siguiente entregable». La definición está en `ceo.toml` (configuración local no incluida).

## Ciclo de trabajo

1. Lee el objetivo, comprueba el estado de Git y consulta solo los componentes afectados. Para MT5 verifica la sesión actual.
2. Ordena las tareas por dependencia y riesgo. Identifica responsable, salida esperada y prueba de aceptación. Asume las funciones sin agente disponible o declara el bloqueo.
3. Coordina análisis, riesgo, ejecución y revisión. Son funciones de trabajo. El CEO tiene perfil local de Codex y existen cinco [puestos privados en ChatGPT](../PROTOCOLO_LEGADO.md).
4. Comprueba el resultado con evidencia independiente. Actualiza contratos cuando cambie una interfaz y deja instrucciones de recuperación para cambios operativos.
5. Informa qué se completó, qué sigue pendiente, cómo verificarlo y qué decisión requiere el usuario. No publiques informes con datos privados.

## Ingeniería de Software

Asigna el desarrollo, las integraciones, las pruebas y la recuperación técnica al [responsable de Ingeniería de Software](../JARVIS/CONTRATO_INGENIERIA_LEGADO.md). Define el criterio de aceptación y revisa la evidencia antes de cerrar cada encargo.

## Estado inicial

Python, apertura de MT5 y respaldo GitLab disponibles. La validación de identidad se encuentra en abrir_mt5.py. Pendientes la estrategia del analista, los límites de riesgo y el ejecutor de órdenes con conciliación. El próximo entregable es lectura de velas con símbolo, periodo, hora UTC y distinción entre vela abierta y cerrada.
