# Memoria de ICT 4.0

La memoria del proyecto y el grafo son independientes de ICT 3.0. No se importaron memorias ni se habilitaron sincronización externa, hooks ni servicios en segundo plano.

## Engram

Se usa el ejecutable local de [Engram](https://github.com/Gentleman-Programming/engram) 3.7.2, con el proyecto canónico `ict-4.0` y una base exclusiva en `12_MEMORIA/Engram/`. La configuración nativa .engram y la configuración MCP de Codex del proyecto se mantienen fuera de Git, igual que la base. El servidor `ict4_engram` trabaja por stdio en este proyecto de confianza y no cambia el Engram global. Una sesión de Codex ya abierta puede necesitar recargar el proyecto para descubrirlo.

En PowerShell, desde la raíz:

```powershell
$env:ENGRAM_DATA_DIR = (Resolve-Path '12_MEMORIA/Engram').Path
$env:ENGRAM_PROJECT = 'ict-4.0'
$env:ENGRAM_CLOUD_AUTOSYNC = '0'
engram search "ICT4 MEMORIA BASE" --project ict-4.0
engram stats --project ict-4.0
```

Guarda decisiones y hallazgos de ICT 4.0, sin credenciales, cuentas, cotizaciones ni datos de otros proyectos. El guardado y búsqueda por CLI, y la lectura desde MCP stdio usando la configuración local, se probaron con el mismo registro.

## Graphify

[Graphify](https://github.com/Graphify-Labs/graphify) usa la distribución `graphifyy==0.9.130` en un entorno exclusivo, bajo `12_MEMORIA/Graphify/.venv/`. Lee **solo** el código activo permitido del commit local, sin datos del bróker, copias de mercado, respaldos, `.ref` ni la base de Engram. No llama a modelos; la extracción es estructural (archivos, símbolos, funciones y relaciones), no lectura semántica de los documentos.

```powershell
& '12_MEMORIA/Graphify/.venv/Scripts/python.exe' -B -X utf8 '15_MANTENIMIENTO/generar_grafo_ict4.py'
& '12_MEMORIA/Graphify/.venv/Scripts/python.exe' -B -m graphify explain 'coverage_handoff' --graph '12_MEMORIA/Graphify/graphify-out/graph.json'
```

El visor HTML usa una copia local de Vis Network 9.1.6 con huella verificada del [paquete oficial](https://www.npmjs.com/package/vis-network/v/9.1.6); no necesita CDN ni conexiones. Abre `12_MEMORIA/Graphify/graphify-out/graph.html` para explorar el grafo. Los archivos `GRAPH_REPORT.md` y `recibo-ict4.json` registran el alcance y la revisión exacta. El procedimiento no sobrescribe código ni instala hooks. Después de confirmar cambios, se puede regenerar el grafo sobre el nuevo commit.
