# Ubicaciones definitivas

| Componente | Carpeta |
| --- | --- |
| Motor de admisión | [Validación](../../03_DATOS_MERCADO/Validacion/) |
| Pruebas y ejecutor de pruebas | [Calidad y auditoría](../../11_CALIDAD_AUDITORIA/) |
| Apertura de MT5 y configuración demo local excluida de Git | [MT5](../../02_INFRAESTRUCTURA/MT5/) |
| Puente y lanzador del túnel | [Puente MCP](../../02_INFRAESTRUCTURA/Puente_MCP/) |
| Código legado de despacho (inactivo) | [Automatizaciones](../../02_INFRAESTRUCTURA/Automatizaciones/) |
| Contratos originales e índices de roles | [Roles](../01_AGENTES/README.md) |
| Código de respaldo | Respaldos (herramienta local no incluida) |

La raíz conserva solo los metadatos, dependencias e instrucciones que pertenecen a la raíz del repositorio, incluidos `.git`, `.codex` y `.venv`. No contiene accesos duplicados, pruebas ni módulos operativos.

El puente prefiere las rutas nuevas al leer la revisión remota; reconoce los documentos antiguos si esa revisión aún no incluye la reorganización. El perfil instalado apunta al módulo reubicado. Las copias instaladas fuera del repositorio y la programación de Windows no cambian. No se reactivó el despachador.
