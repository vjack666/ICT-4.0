# Contrato del Versionador · ICT 4.0

- **ID:** ICT4-MANT-VERSIONADOR-01
- **Área:** Mantenimiento / Actualizaciones
- **Estado:** Vigente como reglas de trabajo; automatización no implementada.
- **Actualizado:** 2026-12-17
- **Responsable:** Mantenimiento de ICT 4.0. Rubén autoriza publicaciones y cambios operativos cuando correspondan.

## Propósito

Identificar exactamente qué cambió, qué se probó, qué se publicó en GitHub, qué quedó respaldado en GitLab, qué está instalado y cómo volver a una revisión sana. El Versionador es una función local, no un agente ni un servicio que deba quedar abierto. Trabaja sin créditos de IA, sin órdenes y sin modificar cuentas. No promueve componentes de ICT 3.0 ni usa sus recibos como si fueran de ICT 4.0.

## Fuentes de verdad

| Elemento | Fuente |
| --- | --- |
| Código y documentación | Git local para el trabajo; GitHub para publicaciones autorizadas de código y documentación, verificadas en la rama y el SHA exactos. |
| Versión de la aplicación | Archivo `VERSION` en la raíz. La revisión exacta es el SHA completo, no el nombre de la versión por sí solo. |
| Historial de cambios | [CHANGELOG.md](../CHANGELOG.md), con fecha, impacto y compatibilidad. |
| Documentación y evidencia | [Índice](../../INDICE.md) y [contrato de documentación](../../CONTRATO_DOCUMENTACION.md). Los datos restringidos quedan fuera de Git; el recibo enlaza solo evidencias permitidas. |
| Versión instalada | Recibo de despliegue y verificación de la revisión en el entorno objetivo. Un respaldo, un commit o un push no prueban instalación. |

`respaldo/pc` en GitLab privado es una copia de seguridad, no una publicación en GitHub: no reemplaza `main`, ni certifica una versión, ni se usa para sobrescribirla. Se restaura y compara en una copia aislada.

## Cuándo cambia el número

- **Mayor, X.0.0:** cambio incompatible para datos, contratos o consumidores.
- **Menor, X.Y.0:** función nueva compatible.
- **Parche, X.Y.Z:** corrección compatible.
- **Borrador o candidato:** sufijos como `-dev` y `-rc.1` no significan publicado ni operativo. Una nota, un reordenamiento interno o un commit de documentación no obliga a subir `VERSION`. Para una entrega formal, `VERSION`, changelog y etiqueta autorizada deben coincidir con la misma revisión. Nunca reapuntar una etiqueta publicada ni reutilizar un número publicado para un contenido distinto.

## Flujo obligatorio

Antes de ejecutar cambios, guarda la ficha de [plan y traspaso de IA](../PLAN_Y_TRASPASO_IA.md). Si se acaba el saldo o no puedes publicar, conserva la autoría, el estado local y el siguiente paso en esa ficha.

Antes de promover una adaptación proveniente de `*.py.ref`, deja el recibo de laboratorio y la comprobación operativa en el [registro de referencias Python](../../10_LABORATORIO/Migracion_ICT3/CATALOGO_FUENTES_MIGRADAS.md#registro-de-promoción-de-referencias-python). Los originales no se activan. Las pruebas adaptadas se registran como controles de calidad, no como despliegue.

0. **Buscar antes de programar.** Revisar primero el PC, GitHub y fuentes oficiales en Internet. Si existe una pieza útil y gratuita, revisar licencia y procedencia, guardar una copia identificada en su carpeta o subcarpeta, adaptar sin tocar el original y probar con el flujo real. Escribir desde cero solo lo que falte. Avanzar sin pedir permiso para esos pasos locales y reversibles; informar al final qué se reutilizó, qué mejoró y qué se comprobó. Esto no autoriza compras, publicación ni órdenes.

1. **Identificar la base.** Verificar el repositorio, la rama, el SHA actual y el estado del árbol. Inventariar cambios propios, ajenos y archivos fuera de Git. Un responsable escribe por componente. Si hay cambios ajenos, preservarlos y dejar constancia; no incluirlos ni mover la rama para acomodarlos.
2. **Preparar y revisar.** Seleccionar explícitamente los archivos de la entrega, revisar la diferencia y comprobar que no se incluyan claves, cuentas, bases, registros privados ni históricos de mercado restringidos. Si cambia un componente compartido, inventariar todos los flujos activos que lo usan y actualizar sus salidas, documentación y pruebas en el mismo bloque; regenerar vistas cuando corresponda sin alterar evidencias selladas. Si cambia un contrato o ruta, actualizar también el índice y los enlaces afectados.
3. **Probar.** Ejecutar la [suite de ICT 4.0](../../11_CALIDAD_AUDITORIA/README.md) sobre la revisión exacta candidata. Adjuntar pruebas, fallos y omisiones con su motivo. Si afecta código operativo, incluir prueba del flujo modificado y procedimiento de vuelta. Si se cambia la forma de almacenar datos, probar respaldo, restauración y compatibilidad antes de operar. No dar por operativa una versión con pruebas solo de laboratorio.
4. **Registrar.** Hacer un commit local de lo propio cuando esté terminado, probado y separado del trabajo en curso. Verificar que contiene solo los archivos previstos y registrar el SHA. Un cambio documental puede cerrarse aquí.
5. **Publicar solo si está autorizado.** Revisar la diferencia de la rama autorizada frente a la base de GitHub, publicar solo los archivos aptos para el destino y confirmar repositorio, rama y SHA remoto. La documentación se propone por PR, no directamente en `main`. Un respaldo en GitLab privado se verifica y registra por separado. Antes de subir, revisar la lista de archivos preparados para el commit; que un archivo esté ignorado no lo excluye si ya está rastreado. Si el remoto diverge, hay permisos insuficientes o el resultado es incierto, marcar el bloqueo sin forzar el envío. No crear ni publicar etiquetas automáticamente.
6. **Desplegar solo con autorización aplicable.** Usar el entorno y la ventana aprobados, conservar el último estado sano y verificar la revisión exacta tras arrancar. Las capturas automáticas, el cambio de cuenta y las órdenes quedan fuera de este contrato. Si falla una verificación, no promover la versión; aplicar únicamente el procedimiento de vuelta previamente probado y autorizado.

## Búsqueda de impacto y cierre de punta a punta

Para cualquier reparación, actualización o cambio de archivo, buscar el tema en **todo el proyecto** antes de editar, como si fuera una etiqueta. Para `#gráfica`, buscar `gráfica`, `grafica`, `gráfico`, `chart` y los nombres o rutas del visor. Para `#BOS`, buscar BOS sin distinguir mayúsculas, sus claves de código, nombres de archivos y enlaces. Hacer lo mismo con cualquier otro componente. La búsqueda cubre nombres **y** contenido, incluidos los archivos generados fuera de Git que se usan para abrir o leer el resultado. No quedarse con la primera coincidencia.

1. **Seguir la secuencia completa:** localizar qué origina el dato, qué lo transforma, qué archivo genera, quién lo lee y por qué ruta llega al usuario. Revisar scripts, configuraciones, vistas, archivos de salida, accesos directos, enlaces, documentación y pruebas.
2. **Resolver cada coincidencia:** actualizar todas las activas afectadas y regenerar sus salidas; marcar las no relacionadas con el motivo. Conservar sin editar originales de terceros, respaldos y evidencias históricas; si hay un acceso vigente que abre una versión antigua, corregir ese acceso sin borrar la evidencia.
3. **Comprobar antes de cerrar:** repetir la búsqueda, probar cada ruta activa afectada (incluida la ruta exacta que abre el usuario) y documentar qué se actualizó, qué se conservó y cualquier pendiente. Si una ruta activa afectada no coincide o no pudo probarse, no declarar completo el cambio.

## Recibo mínimo

| Campo | Qué se registra |
| --- | --- |
| Identidad | Proyecto, versión, SHA base y SHA de entrega, fecha UTC y responsable. |
| Alcance | Archivos o componentes, cambio visible, compatibilidad y pendientes excluidos. |
| Evidencia | Comandos o pruebas reproducibles, resultado y omisiones; hash del paquete si se construyó. |
| Remotos | GitHub: repositorio, rama, SHA y PR si aplica. GitLab privado: referencia y SHA del respaldo, en un registro privado separado. |
| Estado | `LOCAL_PROBADO`, `PUBLICADO`, `OPERATIVO` o `BLOQUEADO`, con soporte del estado que corresponda. |
| Vuelta | Último SHA sano, evidencia de respaldo/restauración y comprobación posterior, cuando aplique. |

Para revertir código en una rama compartida se conserva la historia mediante un cambio inverso revisable. Para recuperar un artefacto, verificar su SHA y ensayar primero la restauración aislada; no borrar ni recrear ramas, no forzar push ni usar limpieza destructiva como mecanismo de vuelta.

## Criterios de aceptación

- El SHA, el estado declarado y la evidencia coinciden. No hay archivos ajenos o sensibles en la entrega.
- Todas las coincidencias del cambio están atendidas según la búsqueda de impacto; las rutas activas afectadas se probaron de punta a punta.
- El índice y los enlaces de documentación pasan la validación. La versión solo cambia si corresponde.
- Sin comprobar el SHA en GitHub no se marca `PUBLICADO`. Un PR abierto acredita la publicación de su rama, no su incorporación a `main`. Un respaldo verificado en GitLab no acredita publicación; sin prueba en el entorno objetivo no se marca `OPERATIVO`.
- Si se afecta la operación, existe un procedimiento de vuelta probado. Un bloqueo conserva el último estado sano e indica quién puede resolverlo y cuál es el siguiente paso.
