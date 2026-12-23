# Recibo C — primeras visitas con OHLC de vela M15 (GBPUSD, 2024-2025)

**Diseño:** `C-OHLC-20261222-v1`, preregistrado en `recibos/c_v1_diseno_preregistrado.json` **antes** de calcular desenlaces.
**Ejecución:** `python3 scripts/censo_c_ohlc_v1.py` → 8 s.
**Verificación:** `python3 scripts/verificar_c_ohlc_v1.py` → **216.429 comprobaciones, 0 fallos**, 11.226 niveles y 21.016 zonas verificados, código 0.

## Resultado

| Elemento | Valor |
|---|---|
| Ventanas previstas (512 días laborables, 08:00–12:00, 16 velas M15) | 512 |
| Ventanas con las 16 velas | 508 (507 con primera visita + 1 sin contacto de nivel) |
| Cobertura insuficiente (2024-08-02, 2024-12-25, 2025-01-01, 2025-12-25) | 4 |
| Ventanas con al menos una primera visita de nivel | 507 |
| Empates (varios niveles en la misma vela) | 486 |
| Entradas de primera visita (nivel×ventana) | 11.226 |
| — M15 / H1 / H4 / D1 | 8.318 / 2.249 / 631 / 28 |
| Ventanas con salto en apertura (no visita negociada) | 386 |
| Ventanas con visita previa al apertura | 505 |
| Ventanas con contacto de zona FVG (columna propia) | 508 |
| Registros de zona FVG en la primera vela | 21.016 |
| — M15 / H1 / H4 / D1 | 15.256 / 4.116 / 1.457 / 187 |
| Asignaciones de nivel congelado (ventana×nivel en rango) | 77.784 |
| Niveles dinámicos creados dentro de la ventana | 2.163 |
| Huella de ajustes | `fe308b058d9f58fa657d9d15df95a1fe6dca633dc2956fe10ebfe8bda1883fa1` |

Un caso ilustrativo: **2024-08-26** tiene 2 niveles congelados y ninguno tocado, pero 2 zonas FVG tocadas en la primera vela: sin contacto de nivel y con señal. Es la separación que el pedía el plan entre nivel y zona FVG.

## Qué se ejecutó

- Universo: GBPUSD, reloj del bróker, 2024-01-16 → 2025-12-31 (2023 y 2026 por reservas cerradas). Sin velas sintéticas ni relleno.
- Niveles congelados: SWING de punto con rol LIQUIDEZ cuyo estado antes del apertura no es `SUSTITUIDA`; `available_at ≤ apertura`; incluye heredados; cada objeto es un nivel distinto aunque comparta precio (sin fusión por precio).
- Contacto: `OHLC_VELA` — la vela toca el nivel si `low ≤ nivel ≤ high`; la igualdad cuenta.
- Primera visita: primera vela de la ventana con contacto; varios niveles en la misma vela = conjunto empatado, orden indeterminado dentro de la vela.
- Salto en apertura: primera vela sin el nivel y apertura del lado opuesto al cierre previo con cruce → no computado como visita negociada, registrado aparte.
- Zonas FVG: columna propia, no cuentan como visitas de nivel.
- Cobertura: sin las 16 velas, censura sin asignar primera visita.

## Límites

- Es un censo de visitas, no una certificación de autoridad, ni de secuencia intravela, ni de H4. El orden dentro de una vela M15 no se acredita; por eso 486 ventanas quedan en conjunto empatado.
- El OHLC es de vela M15; no acredita orden intravela ni un toque que ocurriera y se fuera dentro de la vela.
- No se nombran sesiones: el reloj histórico del bróker no está verificado.
- No se certifica H4 ni se aceptan V01/V02/V08.
- La verificación recalcula contra el OHLC y V1; no es una verificación de cierre independiente (sigue pendiente la condición de §Cierre por no haber verificador ajeno al que construyó la regla).