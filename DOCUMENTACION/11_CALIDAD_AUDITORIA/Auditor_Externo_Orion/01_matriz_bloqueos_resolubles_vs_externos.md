# Matriz de bloqueos — Resolubles en Eva vs. Insumo externo / Decisión
**Auditor:** Orion  
**Fecha:** 2026-12-24  
**Referencia:** Informe de bloqueos ICT4 A–I + consolidación final

---

## Clasificación

| ID | Bloqueo | ¿Resoluble solo con Eva + motor editable + búsqueda externa? | Faltante mínimo | Dueño sugerido | Prioridad |
|----|---------|---------------------------------------------------------------|-----------------|----------------|-----------|
| G | Prueba ciega | **SÍ** (diseño sintético + separación de identidad) | 14 casos base + custodio con independencia efectiva + ejecutor separado | Atlas + Jarvis + Argos | **1** |
| B | Censo / identidad de niveles | **SÍ** (con motor editable) | Matriz de casos históricos + foto/orden intravela si el motor lo permite generar | Jarvis / Argos | **2** |
| D–E | Ablaciones + FVG/Fibonacci | **SÍ** (proyección + motor) | Vista enlaces tipados (o payload.delta) + extremos sin desenlace + tamaño de potencia para E2 histórico | Turing / Jarvis + Argos | **2** |
| F | Censo M15→H4 histórico | **PARCIAL** | Lista 727 congelada (recomputación read-only o aceptación del payload) + terna H4 + tick/foto | Arquímedes / Jarvis | **3** |
| I | Utilidad del contexto | **SÍ** (si se autoriza bloque no reservado) | Holdout congelado no usado para diseñar + cálculo de tamaño | Director / Jarvis + Argos | **3** |
| C | Primeras visitas (“primero real”) | **PARCIAL** | Manifiesto de inicio/continuidad + ticks o declaración formal de ausencia | Arquímedes / Dot | **4** |
| A | Memoria / linaje completo | **PARCIAL** | Decisión H1→M15 + paquete/declaración Dot + vista nodos/enlaces V2 | Dot + Rubén | **4** |
| H | Autoridad H4 (candidato nuevo) | **NO** (necesita dato real con procedencia) | Candidato nuevo con procedencia documentada antes del cruce + serie PIT + fixture sintético | Arquímedes / Turing + Rubén | **5** |
| Verif. | Verificación independiente real | **SÍ** (nuevo perfil o Argos externo) | Verificador que no construyó la regla ni redactó el resultado + run_1/run_2 | Argos externo / nuevo perfil | **1 (paralelo)** |
| 21 | Grafo histórico ligero | **NO_APLICA** | Fuera de alcance | — | — |
| Cert. | H4 / V01-V08 / C78 | **NO** hasta evidencia diferencial | Evidencia suficiente (no solo controles técnicos) | Rubén | — |

---

## Criterios de la columna “Resoluble”

- **SÍ** = se puede avanzar con código, scripts de laboratorio, motor editable, datos ya autorizados y/o generación sintética, sin abrir reservas ni tocar producción.
- **PARCIAL** = se puede avanzar el lado técnico/documental; el cierre histórico o de aceptación requiere un insumo o decisión externa.
- **NO** = depende de un dato real con procedencia externa o de una decisión de dirección que no puede fabricarse en laboratorio.

---

## Regla de trabajo propuesta por Orion

1. Atacar primero todo lo marcado **SÍ** (empezando por G y verificación independiente).  
2. Documentar con precisión cada faltante de los **PARCIAL**.  
3. No convertir abstenciones correctas (H, parte de I) en PASS.  
4. No reabrir reservas 2019–2023 / 2026.  
5. Toda edición de motor debe quedar registrada con diff, huella y repetición de las pruebas afectadas.

---

**Orion — 2026-12-24**
