# Recibo — manifiesto congelado de extremos D/E (2026-12-22)

**Tarea:** t_0b90ebff · **Objetivo:** t_653e398d · **Autor:** Jarvis
**Fecha/hora UTC:** 2026-12-23T02:17:23Z · **Local:** 2026-12-22 (UTC-05:00)

## 1. Qué se entregó

- `manifiesto_extremos_D_E_fijado_20261222.json` — **solo casos que pasan la regla preapertura**:
  - D: **419** eventos de **469** reales (419/469; 50 rechazos por empate h4_target/h4_leg).
  - E: **594** zonas de **594** reales (594/594).
  - Total: **1013** filas fijadas.
- `verificacion_prefijo_extremos_20261222.json` — **1065** casos verificados contra el prefijo truncado al corte: **1063 idénticos**, **2 diferencias esperadas** (2 sintéticos posteriores), **0 fallos**.
- `rechazos_y_exclusiones_20261222.json` — los 50 D rechazados con causas exactas, las 2 tardías sintéticas, el control E2 sellado y la separación empates/tardías/ausencias.

## 2. Huellas

| Artefacto | SHA-256 |
|---|---|
| Manifiesto congelado (bytes) | `bf513f1954134070089bfe3d60ef1d44da4fb4712549cda40f075e71a34c7508` |
| Verificación de prefijo (bytes) | `1725a7ac3c11481fc2a2f852f3761fd09ea20afe5999952bc189552e05d9e710` |
| Rechazos/exclusiones (bytes) | `244ab98a2f782ec291bfa8e85bf7a1242a1207e7c83817796814316f5c8db73c` |
| Huella canónica del manifiesto (sin `huella`) | `13d84448828b443c22ec61686864354bc2b7ee60ee3cf411a460750a2dfe37b5` |

Entradas verificadas antes de leer:

| Entrada | SHA-256 | OK |
|---|---|---|
| Proyección V2 GBPUSD H4 | `0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f` | sí |
| Manifiesto E corregido (594 filas) | `52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838` | sí |
| Manifiesto de extremos E corregido | `1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149` | sí |
| Manifiesto muestra t_273c61a1 | `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713` | sí |

## 3. Reuso de la muestra t_273c61a1 (sin duplicar)

- D reales en la muestra: **40**; pasantes en el paquete: **34**; los 6 restantes son los empates 1704355200 / 1707811200 (por método) y ya están en el bloque de rechazos.
- E reales en la muestra: **40**; pasantes en el paquete: **40**.
- Los sintéticos de la muestra (D aparición tardía, E par A/B, E ancla posterior) **no se duplican**; permanecen como controles sintéticos.

## 4. Separación exigida (1 / 2 / 3)

1. **Paquete fijado hoy antes de puntuar** — **1013** filas. Es el bloque `casos_pasantes`. No es el registro 3.
2. **Reconstrucción reproducible desde un prefijo histórico** — **1065** casos, **1063 idénticos**, **2 diferencias esperadas** (sintéticos posteriores), **0 fallos**. No es el registro 3.
3. **Registro independiente creado antes del cruce real** — **NO DISPONIBLE LOCALMENTE** (0 filas). No se fabrica sustituto. **1 y 2 no son prueba de 3 ni testigo de H.**

## 5. Separación de empates, tardías y ausencias

- **Empates rechazados D:** 50 (`h4_target:tie` 50, `h4_leg:tie` 50). No son ausencias ni tardías.
- **Empates admitidos E:** 594 `h4_zone_candle` (empate en la vela de corte) + 27 `h4_zone_bos`.
- **Orden no probado:** 0 en D/E reales.
- **Fechas tardías:** 0 reales; 2 sintéticas (`h4_target` after y `h4_zone_middle` after), con `not_stored` en el prefijo.
- **Ausencias:** 0 reales (0 after/not_stored en D/E reales).

## 5b. Protocolo seal antes de score y fuentes

- Se siguió la pauta de `fase seal antes de score` del apartado "Resultado con ForexClub H4 2012–2018" (`PLAN_DESARROLLO_ESTRUCTURAL_H4.md`, git 855263f): el paquete se fijó antes de cualquier puntuación y se separaron (1) paquete fijado hoy, (2) reconstrucción por prefijo y (3) registro independiente previo al cruce real. No se usaron las 116 comparaciones ni los espejos de ese estudio.
- `CONTRASTAR_ANCLAS_FXCLUB_2012_2018_H4_EXACTO.py` no aparece en las fuentes autorizadas locales (búsqueda recursiva sin resultados). No se consultó su procedimiento, no se ejecutó el estudio y no se reutilizaron sus 58 comparaciones.
- El apartado se usó solo como referencia de formato y de disciplina de sellado, no como insumo de datos.

## 6. Lo que NO se hizo

- No se repitieron los 29 controles de t_273c61a1 ni los 13 checks de la regla corregida.
- No se puntúaron desenlaces (sin REACCION/TRAVESIA/PERMANENCIA/etc. en el manifiesto).
- No se reejecutó E2 (594/547/47/9 es control sellado).
- No se ejecutó la ablación histórica D/E ni se certificó H4.
- No se abrieron reservas, MT5, motor, producción, credenciales ni cambios de permisos/tarjeta.

## 7. Comandos de reproducción

Desde `Hermes_AI/`:

```bash
python3 manifiesto_extremos_D_E_20261222/scripts/construir_manifiesto_extremos_20261222.py
python3 manifiesto_extremos_D_E_20261222/scripts/verificar_manifiesto_extremos_20261222.py
```

El verificador recarga el manifiesto y la verificación, recompueba conteos, SHAs, reuso de la muestra y ausencia de campos de desenlace; sale 0 solo si todo pasa.

## 8. Bloqueo restante

- **Registro 3 (independiente antes del cruce real):** no está en la copia local. Requiere una fuente/autorización externa con fecha y huella propias; no se inventa.
- **Ablación histórica D/E completa:** sigue bloqueada por el paquete congelado de extremos para histórico y los casos H4 con referencia; este paquete cubre la proyección V2 y el manifiesto E corregido, no el histórico.
