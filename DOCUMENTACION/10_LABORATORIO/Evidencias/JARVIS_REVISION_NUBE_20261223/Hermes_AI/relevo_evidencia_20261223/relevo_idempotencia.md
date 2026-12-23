# Relevo de idempotencia — run_1 / run_2

- **Tarea:** `t_0e92d0d7` (relevo para `t_5e8c0ea4`)
- **Generador:** `C:/Users/USUARIO/AppData/Local/hermes/kanban/workspaces/t_ce5a3940\inventario_ai.py`
- **SHA-256 generador:** `21e3fb67d9e3f60d3aa71fe09a1e3f033cc3fbc4a48c68c94f9ced801d2d8a37`
- **Versión:** `ict4-inventario-ai-20261223-v1`
- **Copia autorizada (read-only):** `C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222`
- **Cwd de ejecución:** `C:/Users/USUARIO/AppData/Local/hermes/kanban/workspaces/t_ce5a3940`
- **Python:** `3.14.9 (main, Oct 21 2026, 17:48:58) [MSC v.1944 64 bit (AMD64)]`
- **Resultado:** **PASS_IDEMPOTENTE**

## Comando por corrida

```bash
cd "C:/Users/USUARIO/AppData/Local/hermes/kanban/workspaces/t_ce5a3940"
python3 inventario_ai.py --root "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222" --out "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222\Hermes_AI/relevo_evidencia_20261223\run_1"
python3 inventario_ai.py --root "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222" --out "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222\Hermes_AI/relevo_evidencia_20261223\run_2"
```

## SHA-256 por ejecución

| Archivo | run_1 | run_2 | ¿Iguales? |
|---|---|---|---|
| `inventario.json` | `5952fd4f9caba805f37f3ed2e2ef23ec5a192a785fc28d42c716cfcdd8ff06af` | `5952fd4f9caba805f37f3ed2e2ef23ec5a192a785fc28d42c716cfcdd8ff06af` | SÍ |
| `controles_sinteticos.json` | `406c580eecd332bb4c55945358a4fc841b44e6526a41060698d345d6c5e0c446` | `406c580eecd332bb4c55945358a4fc841b44e6526a41060698d345d6c5e0c446` | SÍ |
| `recibo.md` | `e2537edd2885091870a9bb68f6d74302edf534f7edc664a05352e14ac58f8ec3` | `e2537edd2885091870a9bb68f6d74302edf534f7edc664a05352e14ac58f8ec3` | SÍ |
| `verificacion_sha256.json` | `2a1d7c19ef0cf686873cd65455863ad74471782eec0309b8525db2dc3a545167` | `2a1d7c19ef0cf686873cd65455863ad74471782eec0309b8525db2dc3a545167` | SÍ |

## Comparación con las salidas anteriores de `t_ce5a3940`

| Archivo | run_1 = existente | run_2 = existente |
|---|---|---|
| `inventario.json` | SÍ | SÍ |
| `controles_sinteticos.json` | SÍ | SÍ |
| `recibo.md` | SÍ | SÍ |
| `verificacion_sha256.json` | SÍ | SÍ |

## Manifiestos (punto 3)

| ID | SHA esperado | SHA antes | SHA después | ¿Coincide? |
|---|---|---|---|---|
| M1 | `2104f11a37e025592e8e80052a6d9c8e4dfa063cec69c9d5b2a857277a14e1d2` | `2104f11a37e025592e8e80052a6d9c8e4dfa063cec69c9d5b2a857277a14e1d2` | `2104f11a37e025592e8e80052a6d9c8e4dfa063cec69c9d5b2a857277a14e1d2` | SÍ |
| M2 | `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713` | `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713` | `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713` | SÍ |
| M3 | `948b223cef5f236df8ab35a3ab99d5679c48a505ba3ba1ccb7bc862620e41573` | `948b223cef5f236df8ab35a3ab99d5679c48a505ba3ba1ccb7bc862620e41573` | `948b223cef5f236df8ab35a3ab99d5679c48a505ba3ba1ccb7bc862620e41573` | SÍ |
| M4 | `1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149` | `1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149` | `1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149` | SÍ |
| M5 | `bcd948b6058c93c8791a9e5a7c25e7cb8a4032017d8a71e3c0b1b68621a4dd7b` | `bcd948b6058c93c8791a9e5a7c25e7cb8a4032017d8a71e3c0b1b68621a4dd7b` | `bcd948b6058c93c8791a9e5a7c25e7cb8a4032017d8a71e3c0b1b68621a4dd7b` | SÍ |

- Los cinco manifiestos coinciden con el SHA esperado: **SÍ**.
- Los manifiestos no cambiaron entre el inicio y el final de la relevo: **SÍ**.
- El generador no cambió entre el inicio y el final: **SÍ**.

## Detalle de corridas

### run_1

- Inicio UTC: `2026-12-23T17:32:35.092738+00:00`
- Fin UTC: `2026-12-23T17:32:42.208280+00:00`
- Duración: 7.116 s
- Código de salida: `0`
- Directorio de salida: `C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222\Hermes_AI/relevo_evidencia_20261223\run_1`
- Log: `C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222\Hermes_AI/relevo_evidencia_20261223\run_1.log`

```text
OK: PASS — 5/5 manifiestos, 4/14 G, 5/5 controles, 0 falsos positivos
```

### run_2

- Inicio UTC: `2026-12-23T17:32:42.215075+00:00`
- Fin UTC: `2026-12-23T17:32:48.727066+00:00`
- Duración: 6.512 s
- Código de salida: `0`
- Directorio de salida: `C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222\Hermes_AI/relevo_evidencia_20261223\run_2`
- Log: `C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222\Hermes_AI/relevo_evidencia_20261223\run_2.log`

```text
OK: PASS — 5/5 manifiestos, 4/14 G, 5/5 controles, 0 falsos positivos
```

## Conclusión

Las dos corridas nuevas producen los cuatro archivos byte-idénticos entre sí y byte-idénticos a las salidas previas de `t_ce5a3940`. Los cinco manifiestos conservan su SHA esperado y el generador no cambió. La idempotencia declarada en el recibo queda respaldada por dos ejecuciones independientes.

Los archivos `run_1` y `run_2` contienen los cuatro entregables de cada corrida para verificación directa.
