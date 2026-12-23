# Extracto público para auditoría · Jarvis intradía

Fuente local: ramas jarvis/intradia-setup-20261221 (f769b0c) y jarvis/intradia-rentabilidad-20261222 (cbae1e1). Esta rama contiene un extracto separado, no el historial completo de las dos ramas.

- Se incluyen protocolo, documentación de corridas y robustez y el paquete de herramientas y controles sintéticos adaptados de referencias del proyecto. Los informes son resultados reportados por Jarvis, no una validación independiente.
- No se republican el catálogo de terceros ni las copias sin licencia confirmada, la captura del proveedor, registros por operación o archivos locales de resultados. Los comandos históricos de los informes se conservan como referencia y no son ejecutables con esta rama por sí sola.
- El primer comparativo de 15.000 M15 calculó stop con información de la vela que ya se usaba para entrar; no sirve como evidencia de ventaja. Que una variante resultara positiva en esa salida no valida una estrategia. El reloj histórico y el bloque fuera de muestra tampoco quedan certificados.
- Para verificar los adaptadores descargados: ejecutar desde `tools_ref` `python -m unittest discover -s tests -v`. No requiere conectar una cuenta para los controles sintéticos. No se autorizan órdenes ni cambios en el motor.

Pendiente separado: reproducción con insumos autorizados, licencia de dependencias ajenas y revisión causal independiente.
