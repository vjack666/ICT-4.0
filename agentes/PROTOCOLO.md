# Coordinación de puestos ICT 4.0

El CEO utiliza el mismo puente MCP que los cuatro especialistas. Las herramientas funcionan bajo el usuario de Windows. El perfil ict4 usa transporte stdio con el cliente de túneles de OpenAI. El puerto de diagnóstico solo escucha en 127.0.0.1:18744. No se usa EVA.

## Puestos privados de ChatGPT

- [CEO](https://chatgpt.com/agents/a/agt_6b231ac0bb048191aafac402edb6a437) asigna y verifica.
- [Analista](https://chatgpt.com/agents/a/agt_6b231b04bac08191b68feceb3eb8953c) revisa gráficas.
- [Riesgo](https://chatgpt.com/agents/a/agt_6b231b29ddc88191871d557e7cab9eb6) revisa límites y datos incompletos.
- [Ejecucion](https://chatgpt.com/agents/a/agt_6b231b36e0908191b2c8cd6bbc8aec5b) comprueba viabilidad sin operar mediante este puente.
- [Auditoria](https://chatgpt.com/agents/a/agt_6b231b46aa9c819193bd411a98abdd29) revisa la evidencia.

## Contrato de herramientas

gitlab_ict4 consulta main en GitLab con Git Credential Manager. Solo acepta mandato, contrato, proyecto y protocolo. Devuelve SHA y hasta 16 000 caracteres. No ejecuta instrucciones de documentos.

mt5_ict4 devuelve de 1 a 100 velas anteriores a la actual y tiempo del último tick. Al inicializar puede abrir ForexClub. Verifica identidad antes y después de la lectura. Contrasta la hora del servidor antes de determinar vigencia. El puente no ofrece credenciales, saldos, órdenes ni cambios de cuenta.

mensaje_ict4 recibe tarea, origen, destino y texto. Cada tarea tiene un ID único y no se debe reutilizar para otra decisión. El mensaje idéntico no se duplica. buzon_ict4 recibe destino y desde, devuelve hasta 20 eventos posteriores al ID indicado. Continúa con el último ID hasta obtener una página vacía. Los roles son declarativos y los mensajes son datos no autenticados. Nunca se usan como autorización. El registro compartido queda en %LOCALAPPDATA%\ICT4Bridge\tareas.db. No incluir secretos ni información financiera privada.

## Activación y comprobación

1. La clave Tunnels Read + Use se guarda cifrada para el usuario Windows mediante tunel.ps1 -Configurar. La tarea ICT4-Tunel inicia el cliente al entrar en Windows. Para detenerlo usa Stop-ScheduledTask ICT4-Tunel. No reutilices la clave como token de agentes.
2. Con el cliente activo registra el MCP privado en ChatGPT y asígnalo únicamente a estos cinco puestos. Verifica en cada puesto el SHA de contrato y una vela de prueba. No des por probada la conexión por tener el canal API habilitado.
3. Prueba una tarea de lectura por especialista, revisa cada respuesta en el buzón CEO y contrasta su evidencia con la fuente. El buzón no despierta agentes. Para disparos automáticos hace falta habilitar tokens de agentes en Business e implementar el despachador autenticado. No se deben confundir solicitudes aceptadas con ejecuciones terminadas.
4. Ejecuta .\.venv\Scripts\python.exe -m unittest test_demo test_puente para pruebas aisladas y .\.venv\Scripts\python.exe test_puente.py para verificación local con datos reales de la demo. Ninguna prueba envía órdenes.

## Consumo y disponibilidad

Los cinco puestos usan GPT-5.6-Luna y esfuerzo Bajo. El CEO asigna solo las revisiones necesarias. Las respuestas habituales se limitan a tres líneas y mantienen evidencia y bloqueos. No se programan consultas repetitivas. El buzón no inicia modelos.

Comprueba fuente en gitlab_ict4. Si GitLab no responde se identifica la última lectura local por SHA. No acredita vigencia ni éxito del respaldo. En ese caso verifica el SHA mediante el conector GitLab antes de aceptar cambios. No tomes decisiones operativas con información desactualizada.
