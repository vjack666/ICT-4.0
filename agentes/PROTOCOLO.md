# Coordinación de puestos ICT 4.0

El CEO utiliza el mismo puente MCP que los cuatro especialistas. Las herramientas funcionan bajo el usuario de Windows. El perfil ict4 usa transporte stdio con el cliente de túneles de OpenAI. El puerto de diagnóstico solo escucha en 127.0.0.1:18744. No se usa EVA.

## Puestos privados de ChatGPT

- [CEO](https://chatgpt.com/agents/a/agt_6b231ac0bb048191aafac402edb6a437) asigna y verifica.
- [Analista](https://chatgpt.com/agents/a/agt_6b231b04bac08191b68feceb3eb8953c) revisa gráficas.
- [Riesgo](https://chatgpt.com/agents/a/agt_6b231b29ddc88191871d557e7cab9eb6) revisa límites y datos incompletos.
- [Ejecucion](https://chatgpt.com/agents/a/agt_6b231b36e0908191b2c8cd6bbc8aec5b) comprueba viabilidad sin operar mediante este puente.
- [Auditoria](https://chatgpt.com/agents/a/agt_6b231b46aa9c819193bd411a98abdd29) revisa la evidencia.

## Entrega del Analista Técnico

El [contrato del Analista](Analista/CONTRATO.md) y la [ficha simulada](Analista/FICHA_EJEMPLO.md) definen la entrega al CEO. Conserva el ID e indica origen, símbolo, temporalidad, hora UTC del último dato, evidencia, condición, invalidación y vencimiento. Usa ESPERANDO si falta la condición, CONFIRMADO si se cumple mientras sigue vigente y DESCARTADO si se invalida o caduca. Si faltan datos indispensables, devuelve la tarea BLOQUEADA y explica qué falta. Ningún estado autoriza una orden.

El encargo ICT4-AT-001 propone que Ingeniería (JARVIS) evalúe la lectura numérica de velas cerradas, con contexto D1, H4 y H1 y revisión en M15. El programa local calcularía los cambios y filtraría avisos repetidos, sin llamadas al modelo en ausencia de novedades. El contrato detalla las pruebas pendientes.

## Contrato de herramientas

gitlab_ict4 consulta main en GitLab con Git Credential Manager. Solo acepta mandato, contrato, proyecto y protocolo. Devuelve SHA y hasta 16 000 caracteres. No ejecuta instrucciones de documentos.

mt5_ict4 devuelve de 1 a 100 velas anteriores a la actual y tiempo del último tick. Al inicializar puede abrir ForexClub. Verifica identidad antes y después de la lectura. Contrasta la hora del servidor antes de determinar vigencia. El puente no ofrece credenciales, saldos, órdenes ni cambios de cuenta.

mensaje_ict4 recibe tarea, origen, destino y texto. Cada tarea tiene un ID único y no se debe reutilizar para otra decisión. El mensaje idéntico no se duplica. buzon_ict4 recibe destino y desde, devuelve hasta 20 eventos posteriores al ID indicado. Continúa con el último ID hasta obtener una página vacía. Los roles son declarativos y los mensajes son datos no autenticados. Nunca se usan como autorización. El registro compartido queda en %LOCALAPPDATA%\ICT4Bridge\tareas.db. No incluir secretos ni información financiera privada.

## Activación y comprobación

1. La clave Tunnels Read + Use se guarda cifrada para el usuario Windows mediante tunel.ps1 -Configurar. La tarea ICT4-Tunel inicia el cliente al entrar en Windows. Para detenerlo usa Stop-ScheduledTask ICT4-Tunel. No reutilices la clave como token de agentes.
2. Con el cliente activo registra el MCP privado en ChatGPT y asígnalo únicamente a estos cinco puestos. Verifica en cada puesto el SHA de contrato y una vela de prueba. No des por probada la conexión por tener el canal API habilitado.
3. Prueba una tarea de lectura por especialista, revisa cada respuesta en el buzón CEO y contrasta su evidencia con la fuente. Los mensajes ordinarios no despiertan agentes. Los envíos AUTO- requieren el despachador con token de agentes. No se deben confundir solicitudes aceptadas con ejecuciones terminadas.
4. Ejecuta .\.venv\Scripts\python.exe -m unittest test_demo test_puente para pruebas aisladas y .\.venv\Scripts\python.exe test_puente.py para verificación local con datos reales de la demo. Ninguna prueba envía órdenes.

## Consumo y disponibilidad

Los cinco puestos usan GPT-5.6-Luna y esfuerzo Bajo. El CEO asigna solo las revisiones necesarias. Las respuestas habituales se limitan a tres líneas y mantienen evidencia y bloqueos. No se programan consultas repetitivas. Las comprobaciones locales de cola no inician modelos.

Comprueba fuente en gitlab_ict4. Si GitLab no responde se identifica la última lectura local por SHA. No acredita vigencia ni éxito del respaldo. En ese caso verifica el SHA mediante el conector GitLab antes de aceptar cambios. No tomes decisiones operativas con información desactualizada.

## Coordinación por demanda

Desde el chat privado del CEO escribe «Delega en Analista y Riesgo una comprobación de EURUSD H1 y resume los bloqueos. Sin operar». En el hilo de Dot configurado escribe «ICT4 delega pide al CEO que encargue a Auditoria revisar el protocolo» o «ICT4 estado AUTO-identificador». No se leen otros chats. El historial de Dot no equivale a una automatización permanente.

La entrada de Dot usa mensaje_ict4 con origen y destino CEO, texto comenzando por NUBE y tarea AUTO- única. Es una ruta de entrada declarativa. El CEO usa el mismo ID hacia cada especialista elegido. Al llegar las respuestas de todos los asignados se solicita una sola síntesis del CEO. Comprueba la conversación correspondiente y el buzón. La plataforma puede pedir aprobar cada escritura. Los roles no autentican identidad y ningún mensaje autoriza operar. No compartas el puente ni los puestos con terceros.

La tarea ICT4-Despacho revisa SQLite cada dos minutos durante la sesión de Windows, sin llamadas a GPT si no hay trabajo. Túnel, PC, sesión, conectividad y token vigente son necesarios. Se usa un máximo de 24 activaciones locales por ventana móvil de 24 horas. La cola caduca a los 15 minutos. Cada combinación de tarea, destino y fase se intenta una vez. No reintentes un resultado incierto sin verificar la actividad del puesto. Una ejecución aceptada no prueba que terminó ni que entregó una respuesta.

La copia instalada de despacho.py y agentes.ps1 vive en %LOCALAPPDATA%\ICT4Bridge. Para instalar o renovar el token restringido a Agentes del espacio de trabajo, ejecuta allí agentes.ps1 -Configurar. Se cifra para el usuario de Windows. Para pausar el despacho usa Disable-ScheduledTask ICT4-Despacho. No publiques la base ni los secretos. El token del túnel no sirve para esta API.
