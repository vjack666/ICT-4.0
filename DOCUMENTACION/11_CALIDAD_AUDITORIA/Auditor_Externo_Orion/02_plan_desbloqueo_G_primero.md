# Plan de desbloqueo prioritario — Experimento G (Descubrimiento ciego)
**Auditor:** Orion  
**Fecha:** 2026-12-24  
**Prioridad:** 1 (recomendación alineada con Dot)

---

## 1. Situación actual (hechos verificados)

- Paquete existente: **10/18** (4 base + 6 espejos).  
- Estado: `PRE_FLIGHT_VERIFIED_NOT_SENT`.  
- Clave / receta selladas y **no abiertas**.  
- `separation_effective = false`.  
- `same_identity_as_custody_owner = true`.  
- 14 casos base faltantes.  
- Brazo ciego **no enviado**.  
- Controles técnicos del paquete actual: 11/11 SHA (según consolidación).

**Regla absoluta:** no abrir la clave ni ejecutar el brazo ciego hasta tener custodio con independencia efectiva + 18 base.

---

## 2. Objetivo del plan

Entregar un paquete G completo y ejecutable que cumpla:

1. **18 escenarios base** (mínimo técnico del plan): 3 por clase (identificable / negativa / ambigua) × 2 sentidos.  
2. **Custodio con independencia efectiva** (identidad distinta del ejecutor y del dueño de la custodia actual).  
3. **Ejecutor ciego** que solo recibe prefijos permitidos con identificadores neutros.  
4. Sello PRE_FLIGHT + prueba negativa de acceso del custodio.  
5. Solo entonces: apertura de clave → brazo ciego → control asistido.

---

## 3. Secuencia de trabajo (orden obligatorio)

### Paso G-1 — Completar los 14 escenarios base
- Reutilizar el generador / taxonomía ya existente (`preparar_base18_extra.py` o equivalente autorizado).  
- Si el generador solo produce 4 pares, **ampliar la taxonomía sintética** (ahora permitido por la autorización de editar motor y buscar soluciones).  
- Criterio de aceptación: 18/18 base generados, identificadores neutros, sin etiquetas reveladoras ni desenlaces.  
- Entregable: lista sellada + SHA + conteo por clase y sentido.

### Paso G-2 — Crear custodio con independencia efectiva
- Nuevo perfil / contenedor / identidad aislada (no el mismo `v_jac` ni el mismo directorio 0777).  
- Prueba negativa de acceso: el ejecutor no puede leer la clave; el custodio no puede ejecutar el brazo.  
- Documentar: `separation_effective=true` con evidencia (permisos, identidad, prueba de denegación).  
- Dueño sugerido: Atlas (seguridad/identidad) + Argos (verificación de la separación).

### Paso G-3 — Empaquetar y sellar
- 18 base + 6 espejos (los espejos son controles, no observaciones independientes).  
- Prefijos permitidos únicamente.  
- Sello PRE_FLIGHT_VERIFIED.  
- No abrir clave.

### Paso G-4 — Ejecución ciega (solo tras G-1 + G-2 + G-3)
- Custodio entrega prefijos.  
- Ejecutor responde y sella respuestas **antes** de abrir la clave.  
- Apertura de clave → control asistido.  
- Criterios: recuperación de vínculos identificables + abstención ante negativos/ambigüedad.  
- Si solo funciona con el vínculo suministrado → registrar que el sistema sabe *utilizarlo*, pero no *descubrirlo*.

### Paso G-5 — Verificación independiente
- Argos (o verificador que no construyó la regla) comprueba:  
  - 18/18 base  
  - separación efectiva  
  - 0 accesos indebidos a clave  
  - resultados sellados antes de la apertura  

---

## 4. Qué está prohibido en este plan

- Abrir la clave actual antes de tener 18 base + custodio independiente.  
- Contar los 6 espejos como observaciones independientes.  
- Usar el mismo perfil/identidad para custodia y ejecución.  
- Re-ejecutar o modificar los 10 casos ya sellados sin registrar diferencia.  
- Convertir “paquete preparado” en PASS de descubrimiento ciego.

---

## 5. Criterio de salida de G

| Resultado | Condición |
|-----------|-----------|
| **PASS técnico de preparación** | 18/18 + separation_effective=true + PRE_FLIGHT sellado |
| **PASS de descubrimiento** | Recuperación de identificables + abstención correcta en negativos/ambiguos |
| **ABSTENCIÓN documentada** | Si no se logra independencia efectiva o faltan escenarios autorizados |
| **NO PASS** | Si solo funciona con el vínculo suministrado (se registra capacidad de uso, no de descubrimiento) |

---

## 6. Dependencias y dueños

| Paso | Dueño principal | Apoyo |
|------|-----------------|-------|
| G-1 (14 base) | Jarvis / Default | Orion (revisión de taxonomía) |
| G-2 (custodio) | Atlas | Argos (prueba negativa) |
| G-3 (paquete) | Jarvis | — |
| G-4 (ciego) | Ejecutor aislado | Custodio |
| G-5 (verif.) | Argos externo | — |

---

**Orion — 2026-12-24**  
Este plan no reabre el objetivo integral A–I; solo desbloquea el experimento G.
