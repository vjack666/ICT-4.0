# Puntero · Especificación de identidad, roles y ciclo de vida de niveles

El documento oficial es:

- `DOCUMENTACION/10_LABORATORIO/ESPECIFICACION_IDENTIDAD_VIDA_NIVELS.md` (árbol de ICT 4.0)

Este archivo es solo un puntero para el workspace de auditoría; no es una copia.

## Artefactos de la verificación

- Validador: `scripts/verificar_especificacion_niveles.py`
- Recibo JSON: `recibos/verificacion_especificacion_niveles.json`
- Recibo TXT: `recibos/verificacion_especificacion_niveles.txt`

## Estado actual (2026-12-22)

- 43/43 fixtures PASS
- 23/23 checks PASS
- `RESULTADO: PASS` (código de salida 0)
- V1: 296.315 eventos, 145 checkpoints, 81.193 objetos con eventos (todos los tipos); contacto V1 `NO_VERIFICABLE` (sin OHLC intradía).

Ejecutar desde este workspace:

```bash
python3 scripts/verificar_especificacion_niveles.py
```