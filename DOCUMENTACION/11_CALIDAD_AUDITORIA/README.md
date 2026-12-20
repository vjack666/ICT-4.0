# Calidad y auditoría

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

Pruebas en [Pruebas_Unitarias](../../11_CALIDAD_AUDITORIA/Pruebas_Unitarias/) y [Pruebas_Integracion](../../11_CALIDAD_AUDITORIA/Pruebas_Integracion/). Ejecuta desde la raíz:

```powershell
.\.venv\Scripts\python.exe -B .\11_CALIDAD_AUDITORIA\ejecutar_pruebas.py
```

Las pruebas usan simulaciones o archivos temporales y no envían órdenes. No se activan servicios ni agentes.
