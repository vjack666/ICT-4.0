# ICT 4.0

Proyecto independiente de ICT 3.0. Esta primera versión abre ForexClub MT5 en Windows y verifica que la sesión activa esté conectada en modo demo. El analista de gráficas queda pendiente.

## Inicio

Haz doble clic en Abrir_MT5.cmd. El resultado esperado es DEMO conectada, el servidor y los últimos cuatro dígitos de la cuenta. El script usa la última sesión del terminal. Si cambias de demo, revisa esos dígitos antes de continuar.

Python libera la conexión y deja MT5 abierto. Si falla la comprobación, selecciona manualmente la demo en ForexClub MT5 y vuelve a ejecutar. El script no envía órdenes ni modifica el trading automático. Los asesores instalados en MT5 funcionan de forma independiente.

## Preparar otro PC

Instala Git, Python 3.13 de 64 bits y ForexClub MT5. Configura la demo en el terminal. Verifica la ruta EXE de abrir_mt5.py. Desde PowerShell ejecuta en una carpeta donde aún no exista ICT 4.0 lo siguiente.

~~~powershell
git clone https://gitlab.com/ict-group9343751/ICT-project.git "ICT 4.0"
Set-Location "ICT 4.0"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\Abrir_MT5.cmd
~~~

## Trabajo con GitLab

El repositorio privado [ICT-project](https://gitlab.com/ict-group9343751/ICT-project) usa main como rama principal. En el PC inicial trabaja dentro de la carpeta ICT 4.0 del Escritorio. No vuelvas a clonarla encima.

1. Ejecuta git fetch origin y completa el acceso de Git Credential Manager si lo solicita. La conexión de ChatGPT es independiente.
2. Con el árbol limpio, actualiza main con git pull --ff-only origin main. Si falla, revisa la divergencia sin forzar la actualización.
3. Crea una rama por tarea, por ejemplo git switch -c feature/analista.
4. Revisa git status --short. Añade archivos concretos con git add y comprueba git diff --cached. Excluye credenciales, números de cuenta, exportaciones y datos del terminal.
5. Guarda con git commit -m "Agrega lectura de gráficas" y publica con git push -u origin HEAD. Abre una solicitud de fusión hacia main y documenta las pruebas.
6. Verifica el commit en GitLab. Solo se respaldan los cambios publicados. Esta versión no programa sincronización automática.
