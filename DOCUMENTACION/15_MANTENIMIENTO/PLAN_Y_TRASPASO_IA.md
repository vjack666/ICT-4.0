# Plan y traspaso de trabajo de las IA

- **Alcance:** toda tarea de ICT 4.0 realizada por una IA, incluidos cambios de documentación.
- **Responsable:** quien hace el trabajo mantiene el registro; un sucesor acepta el traspaso.
- **Estado:** vigente como protocolo de trabajo. No activa agentes ni concede permisos.

## Antes de comenzar

1. Crea una ficha con ID único y estado `PLANIFICADO` en `12_MEMORIA/Traspasos/ICT4-<ID>.local.txt`. Los nombres `*.local.txt` ya están excluidos de Git. En un entorno de nube sin ese disco, guarda la ficha en un espacio privado del proyecto que Rubén pueda volver a abrir y comparte su ubicación con él. Un borrador sin guardar o un mensaje perdido en el chat no bastan.
2. Escribe quién se hace cargo (por ejemplo, Codex, Claude, Grok o Dot), el objetivo, el alcance, los pasos en orden, cómo sabrás que terminó y qué no vas a tocar. Identifica la rama o copia de trabajo y el SHA de partida, si aplica. Puedes hacer primero la lectura mínima necesaria para identificar la base; no edites el proyecto, ejecutes el plan ni publiques nada hasta guardar la ficha.
3. Si el trabajo es de otra IA o ya existe una ficha para ese cambio, retoma esa ficha. No abras un encargo paralelo sobre los mismos archivos sin acordar qué parte escribe cada quien.

## Mientras trabajas

Actualiza la ficha al cerrar cada paso, antes de una prueba larga y al cambiar de rumbo. Registra qué quedó hecho, qué archivos tocaste, qué pruebas pasaron o fallaron, y **el siguiente paso concreto**. Así, si se acaban los créditos de golpe, otro puede continuar con el último punto guardado.

## Si se acaba el saldo o falla la subida

- Marca `PAUSADO_SIN_SALDO` o `LISTO_LOCAL_SIN_SUBIR`, según lo que ocurrió. Si no hay saldo para actualizar, el sucesor usa la última ficha disponible y anota lo que pudo verificar. **No marques el trabajo como publicado** hasta comprobar la rama y el SHA en GitHub.
- Si el bloque está terminado y probado, haz un commit local solo de tu trabajo y guarda su SHA completo en la ficha. Si está a medias, conserva la copia de trabajo y registra dónde quedó, qué archivos nuevos aún no están en Git y cómo verificar o reproducir lo pendiente. No borres, resetees, mezcles ni subas cambios ajenos.
- Anota el error de publicación sin claves, tokens ni URLs privadas. Si no se puede subir desde ese equipo, la ficha debe decir qué debe hacer el sucesor para recuperar y probar el trabajo antes de publicarlo. Guarda los archivos o un respaldo reversible únicamente en la ubicación privada aprobada. Nunca pongas el único respaldo en un chat.
- El sucesor comprueba el SHA de partida y el estado del árbol, añade su nombre y hora al registro y repite las pruebas necesarias. El autor inicial queda registrado. Si se autoriza la subida, verifica el SHA en GitHub; los cambios de documentación van por una rama y una solicitud de cambio para revisión, no directo a `main`.

## Ficha mínima

```text
ID / Fecha y hora UTC:
IA responsable inicial / Responsable actual:
Objetivo / Alcance y exclusiones:
Base (rama, SHA y ubicación privada):
Plan ordenado y criterio de cierre:
Estado / Último paso terminado / Archivos:
Pruebas (comando, resultado y lo que falta probar):
Commit local o referencia privada de cambios sin commit:
GitHub (rama, SHA verificado o error de publicación):
Siguiente paso exacto / Quién puede retomarlo:
Historial de traspasos (UTC, de quién a quién, motivo):
```

Este documento y su plantilla pueden estar en GitHub. Las fichas reales, rutas personales, identificadores de sesión, credenciales y datos operativos no se suben al repositorio público.
