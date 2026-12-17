# Rutas de compatibilidad

- La raíz conserva `Abrir_MT5.cmd`, `abrir_mt5.py`, `puente.py`, `tunel.ps1`, `agentes.ps1`, `despacho.py` y `respaldo.py` por sus rutas existentes. La configuración, el entorno y las credenciales no se mueven.
- Los contratos de `agentes/` mantienen su ubicación porque el puente y los perfiles antiguos la usan. Los roles en `01_AGENTES/` enlazan esos documentos sin hacer copias.
- `fabrica.py`, `test_*.py` y `FABRICA.md` en raíz mantienen los accesos anteriores; su contenido de trabajo está en Datos, Calidad y Dirección.
- No se modifican tareas programadas, cuentas, brokers, túneles ni ICT 3.0. No se activa ningún agente.
