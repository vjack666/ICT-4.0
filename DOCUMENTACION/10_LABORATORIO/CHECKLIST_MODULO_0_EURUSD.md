# Módulo 0 del piloto intradía EUR/USD · Checklist de cierre

**3 de 3 verificadas · 17 de diciembre de 2026.** Este checklist es independiente del [plan completo](PLAN_PILOTO_INTRADIA_EURUSD.md). Módulo 0 corresponde a la fase de referencia del piloto, no al reloj histórico ni a una estrategia validada. No se volvió a ejecutar el replay ya cerrado.

- [x] **F0.01 · Inventariar la base.** Captura EUR/USD de la demo autorizada, marcos D1/H4/H1/M15, huellas por serie y registro sellado. Todo el tramo inspeccionado queda como desarrollo.
- [x] **F0.02 · Cotejar la reproducción aislada.** Revisión pública `720dc6e`: 89 pruebas, manifiesto sintético coincidente, tres prefijos y reanudación con identidad estable.
- [x] **F0.03 · Cotejar la evidencia privada.** 74.593 cierres M15, 26 casos confirmados, 40 invalidados y 33 sin evidencia. Huella de estado `0c6c9f962d02`; tres prefijos, dos reinicios y dos retrocesos comprobados en los recibos.

**Comprobantes:** los dos recibos de las corridas anteriores están en `10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/FASE0_1/`. Se cotejaron sin consultar nuevas cotizaciones.

**Entrega a Módulo 1:** partir de esta evidencia para verificar el reloj histórico y el calendario del servidor. No se abren fechas reservadas ni se autorizan órdenes.
