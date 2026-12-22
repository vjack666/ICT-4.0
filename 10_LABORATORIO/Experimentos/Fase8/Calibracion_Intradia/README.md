# Calibración intradía M15 y liquidez · evidencia de desarrollo

Código de laboratorio copiado de los recibos locales, sin velas, cotizaciones, SQLite, credenciales ni reservas. No ejecuta órdenes. Los resultados históricos no certifican H4 ni validan entradas.

- A (BOS + cierre fuera de zona): 53 señales, 8 regresos, 17 avances.
- B (un cierre fuera): 101, 52, 27. C (dos cierres fuera): 95, 44, 23.
- EUR/USD, GBP/USD y USD/JPY, 2024–2025. Comparación de geometría, no P/L ni resultados exclusivos de Nueva York.
- Liquidez M15 en A: 18 con barrido, 29 sin barrido, 6 indeterminadas. Sólo una comparación con emparejamiento exacto y ninguna estrictamente emparejada en Nueva York. No se adoptó un filtro.

## Reproducción

1. Usar Fase8 de esta rama y una raíz de trabajo aislada con datos de desarrollo previamente autorizados. No apuntar al motor activo ni a una reserva. Para reproducir las cifras exactas se necesitan las tres bases SQLite y sus snapshots de procedencia, además de recibos de reloj para el corte de Nueva York. No están incluidos.
2. Los archivos de entrada esperados se declaran al principio de cada script. Crear el directorio de salidas local que indican los scripts. No reutilizar una carpeta con recibos ya escritos: las salidas se crean en modo exclusivo.
3. Ejecutar 23, 24 y 25 con dos argumentos (raíz privada de datos y raíz del checkout). Después, 26 con la raíz privada. Ejecutar 27_liquidez_emparejada con las dos raíces y 27_resumen_liquidez_emparejada con el directorio de los recibos. Sin los archivos autorizados, la reproducción histórica está bloqueada. No cambiar el proveedor ni certificar una réplica con otra fuente.
4. Para una simulación sin datos privados, usar primero la demo sintética de Fase8 que ya está versionada. Es un control técnico diferente, no una réplica de estas cifras.

Los recibos con filas, precios, snapshots y resultados por operación permanecen en Eva.
