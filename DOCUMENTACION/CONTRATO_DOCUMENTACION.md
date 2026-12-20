# Contrato para documentación nueva

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

**Vigente desde:** 17 de diciembre de 2026 · **Ámbito:** ICT 4.0

1. **Ubicación única.** Los documentos oficiales viven en `DOCUMENTACION/<área>/`. Usa el área que mantiene el tema. Fuera de esa carpeta, `README.md` solo orienta y `AGENTS.md` solo contiene reglas breves que Codex necesita en la raíz.
2. **Primero busca en el índice.** Si ya hay un documento que responde a la misma necesidad, actualízalo en lugar de crear otro. Enlaza la fuente oficial; no mantengas dos copias. Un documento que se sustituye se marca como histórico en `DOCUMENTACION/99_ARCHIVO/` y enlaza el vigente.
3. **Nombre y contenido.** Usa nombres en mayúsculas con guion bajo, por ejemplo `PROCEDIMIENTO_CORTE_LONDRES.md`. Toma la [plantilla](PLANTILLA_DOCUMENTO.md). Indica propósito, área o responsable, fecha de actualización, estado, alcance, fuentes y cómo verificar. Incluye cambios de versión o un reemplazo solo cuando correspondan.
4. **Datos fuera de los documentos.** No copies credenciales, identificadores sensibles, datos de cuentas, bases, registros privados ni históricos pesados. Enlaza evidencia aprobada con acceso adecuado; distingue hecho verificado, hipótesis, simulación y pendiente.
5. **Entrega en el mismo cambio.** Actualiza el [índice](INDICE.md), repara enlaces al mover un archivo y ejecuta las pruebas desde la raíz. No des por terminada la documentación si quedó un archivo sin indexar, un enlace local roto o una copia suelta.
6. **Aprobación y vigencia.** El área que mantiene el tema revisa los cambios de procedimiento. Los cambios de permisos, estrategia o producción requieren su autorización propia; escribirlos no los activa.

Estados recomendados: Borrador, En revisión, Vigente y Archivado. Los contratos anteriores se conservan como referencia histórica, no habilitan agentes ni órdenes.
