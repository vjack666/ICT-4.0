# ICT 4.0

## Mapa de la fábrica

Empieza en [Dirección](README.md), [plan maestro](PLAN_MAESTRO.md) y [cadena de producción](CADENA_PRODUCCION.md). Los [roles](../01_AGENTES/README.md) son funciones documentadas, no agentes activos. Consulta [las rutas de compatibilidad](COMPATIBILIDAD.md) antes de mover archivos del puente, MT5 o mantenimiento.

El piloto local sigue en modo observación, sin órdenes y sin llamar a modelos. Las instrucciones anteriores de arranque de MT5 y respaldo se conservan como referencia operativa, no como parte del piloto nuevo.

Proyecto independiente de ICT 3.0. El arranque de ForexClub MT5 en demo pertenece a la instalación inicial. El laboratorio ya incluye lectura técnica y replay; la aceptación de la autoridad estructural sigue pendiente. Consulta el [estado del laboratorio](../10_LABORATORIO/README.md).

## Inicio

Haz doble clic en [Abrir_MT5.cmd](../../02_INFRAESTRUCTURA/MT5/Abrir_MT5.cmd). El resultado esperado es DEMO conectada, el servidor y los últimos cuatro dígitos de la cuenta. El script usa la última sesión del terminal. Solo se acepta la demo vinculada en cuenta.local. Consulta los [contratos del CEO](../01_AGENTES/CEO/CONTRATOS_LEGADOS.md) antes de preparar otro equipo.

Python libera la conexión y deja MT5 abierto. Si falla la comprobación, selecciona manualmente la demo en ForexClub MT5 y vuelve a ejecutar. El script no envía órdenes ni modifica el trading automático. Los asesores instalados en MT5 funcionan de forma independiente.

## Preparar otro PC

Instala Git, Python 3.13 de 64 bits y ForexClub MT5. Configura la demo en el terminal y crea el vínculo demo local dentro de `02_INFRAESTRUCTURA/MT5/` después de clonar y verificar la cuenta. Verifica la ruta EXE de abrir_mt5.py. Desde PowerShell ejecuta en una carpeta donde aún no exista ICT 4.0 lo siguiente.

~~~powershell
git clone https://github.com/vjack666/ICT-4.0.git "ICT 4.0"
Set-Location "ICT 4.0"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\02_INFRAESTRUCTURA\MT5\Abrir_MT5.cmd
~~~

## Trabajo con GitHub

[ICT 4.0 en GitHub](https://github.com/vjack666/ICT-4.0/tree/main) es la fuente de trabajo. En el PC inicial, verifica que el remoto del checkout sea ese repositorio antes de actualizarlo; no clones encima de un checkout existente.

1. Ejecuta git fetch origin y completa el acceso de Git Credential Manager si lo solicita. La conexión de ChatGPT es independiente.
2. Con el árbol limpio, actualiza main con git pull --ff-only origin main. Si falla, revisa la divergencia sin forzar la actualización.
3. Crea una rama por tarea, por ejemplo git switch -c feature/analista.
4. Revisa git status --short. Añade archivos concretos con git add y comprueba git diff --cached. Excluye credenciales, números de cuenta, exportaciones y datos del terminal.
5. Guarda con git commit -m "Agrega lectura de gráficas" y publica con git push -u origin HEAD. Abre una solicitud de fusión hacia main y documenta las pruebas.
6. Verifica el commit en GitHub. Solo se respaldan los cambios publicados. El respaldo automático usa una rama separada.

## Respaldo automático de este PC

La tarea ICT4-GitLab ejecuta una copia local de respaldo.py al iniciar sesión y cada 15 minutos mientras el usuario tenga sesión abierta. Funciona con batería. Usa Git Credential Manager. No guarda contraseñas en el proyecto. Si falla la red, conserva el commit local en refs/ict4/backup y reintenta en el siguiente ciclo.

La rama local de respaldo (no incluida en este repositorio) refleja los archivos guardados de la rama activa, incluidos cambios sin confirmar y eliminaciones. No modifica main ni el índice de trabajo. No edites directamente la rama de respaldo. Si diverge, el envío se detiene sin sobrescribirla.

Incluye los archivos ya versionados y archivos nuevos de código, documentación y configuración de los tipos indicados en patterns de respaldo.py. Se excluyen archivos nuevos ignorados por Git, ocultos o con nombres sensibles. No es una copia íntegra del disco. Nunca escribas claves ni datos de cuenta en archivos respaldados. La tarea usa la copia instalada en %LOCALAPPDATA%\ICT4Backup. Tras revisar cambios del script, actualiza esa copia manualmente.

### Comprobar y recuperar

~~~powershell
Start-ScheduledTask ICT4-GitLab
Get-ScheduledTaskInfo ICT4-GitLab
Get-Content "$env:LOCALAPPDATA\ICT4Backup\backup.log" -Tail 5
git fetch origin respaldo/pc
git log -5 --oneline FETCH_HEAD
git archive --format=zip --output=../ICT4-recuperado.zip FETCH_HEAD
~~~

Espera a que termine la tarea antes de consultar el registro. OK indica que GitLab devolvió el mismo identificador del commit. Para recuperar una versión anterior sustituye FETCH_HEAD en git archive por el identificador deseado. Extrae el ZIP fuera del proyecto para revisar antes de reemplazar archivos.

## Dirección del proyecto

Consulta el [mandato del CEO](../01_AGENTES/CEO/MANDATO_LEGADO.md) y sus [contratos](../01_AGENTES/CEO/CONTRATOS_LEGADOS.md). Ejecuta las pruebas locales con .\.venv\Scripts\python.exe -B .\11_CALIDAD_AUDITORIA\ejecutar_pruebas.py. No envían órdenes.
