# Solicitud de insumos mínimos — Dot / Rubén
**De:** Orion (auditor externo)  
**Para:** Dot (vigilancia / insumos) y Rubén (Director)  
**Fecha:** 2026-12-24  
**Asunto:** Insumos exactos que desbloquean el resto de A–I sin reabrir reservas ni re-ejecutar lo cerrado

---

## Principio

Se solicita **solo** lo mínimo necesario. Cada ítem tiene:
- Qué se necesita
- Para qué bloqueo
- Criterio de aceptación
- Qué se puede hacer mientras tanto (abstención o avance técnico)

No se piden datos de reservas 2019–2023/2026 ni acceso a producción.

---

## Lista priorizada

### 1. G — Custodio con independencia efectiva + autorización de escenarios
- **Qué:**  
  - Identidad/perfil/contenedor separado del ejecutor y del dueño actual de la custodia.  
  - Autorización explícita para completar la taxonomía de los 14 escenarios base faltantes (si el generador actual no alcanza).  
- **Para:** Experimento G (descubrimiento ciego).  
- **Criterio:** `separation_effective=true` demostrable + 18/18 base.  
- **Mientras tanto:** Mantener clave cerrada y paquete 10/18 como PRE_FLIGHT.

### 2. Verificador independiente
- **Qué:** Perfil o persona que **no** haya construido las reglas ni redactado los resultados de A–I.  
- **Para:** Cierre metodológico de B–I.  
- **Criterio:** Puede recalcular SHA, revisar logs run_1/run_2 y emitir dictamen sin haber escrito el código de prueba.  
- **Mientras tanto:** La consolidación documental 56/56 permanece como “documental”, no como PASS independiente.

### 3. C — Manifiesto de inicio/continuidad (o declaración formal de ausencia)
- **Qué:** Manifiesto o metadatos de broker que acrediten inicio y continuidad de las 486 ventanas, **o** declaración firmada de que no existe y se mantiene la etiqueta “observado”.  
- **Para:** Pasar de “primer evento observado” a “primero real” (o cerrar con abstención limpia).  
- **Criterio:** SHA + cobertura de las 486, o abstención explícita.  
- **Mientras tanto:** Mantener “observado”; no re-ejecutar C486.

### 4. F — Terna H4 + tick/foto (opcional pero necesario para histórico)
- **Qué:** Terna H4 del plan + tick/foto, **o** autorización para aceptar el payload recuperado (11.384.796 B, SHA ccf007a8…) como insumo suficiente y dejar histórico en PENDIENTE_TICK_FOTO.  
- **Para:** Cierre histórico de F.  
- **Criterio:** Lista 727 con procedencia/hash o decisión de no exigirla.  
- **Mientras tanto:** F v2 y censo 32/32 se conservan; no se re-ejecutan.

### 5. H — Candidato nuevo con procedencia documentada
- **Qué:** Un candidato de desarrollo con evidencia **anterior** a la apertura del cruce que vincule protector, impulso mayor y frontera (independiente de etiquetas del motor).  
- **Para:** Contrastes focales V01/V02/V08.  
- **Criterio:** Procedencia verificable + control local homologado.  
- **Mientras tanto:** Abstención correcta; transición conservada; sin barrido masivo.

### 6. I — Holdout no usado para diseñar
- **Qué:** Partición desarrollo/holdout con fechas + hash + registro de uso, usando un bloque **no** empleado para diseñar la comparación y **no** reservado.  
- **Para:** Conclusión histórica de utilidad del contexto.  
- **Criterio:** Réplica independiente posible o ABSTENCIÓN_SIN_BLOQUE_ELEGIBLE definitiva.  
- **Mientras tanto:** I1/I2 técnicos se conservan; no se re-ejecutan.

### 7. A / H1→M15 — Decisión de trazabilidad
- **Qué:** Decisión escrita de Rubén + paquete/declaración de Dot sobre si el enlace H1→M15 está persistido y aprobado.  
- **Para:** Cerrar la cadena de memoria.  
- **Criterio:** Persistido / reconstruible / ausente comprobado / no verificable.  
- **Mientras tanto:** Inventario V1/V2 y testigo se conservan.

### 8. B — Autorización de matriz de casos / excepción de inversión
- **Qué:** Autorización para producir matriz de casos B sobre escenarios/motor autorizados; excepción explícita si se requiere inversión de orden de procesamiento.  
- **Para:** Aceptación metodológica de B.  
- **Criterio:** Matriz con exclusiones o abstención documentada.  
- **Mientras tanto:** Controles 77/77 y 27/27 se conservan.

---

## Resumen para decisión rápida

| # | Insumo | Bloqueo | ¿Puede avanzar Eva sola? |
|---|--------|---------|---------------------------|
| 1 | Custodio + 14 base | G | Parcial (falta identidad/autorización) |
| 2 | Verificador independiente | Cierre B–I | Sí, si se designa perfil |
| 3 | Manifiesto C o declaración | C | No |
| 4 | Terna H4 + tick/foto o decisión payload | F | Parcial |
| 5 | Candidato H con procedencia | H | No |
| 6 | Holdout no usado | I | Solo si existe bloque elegible |
| 7 | Decisión H1→M15 | A | No |
| 8 | Autorización matriz B | B | Parcial |

---

## Petición concreta a Rubén / Dot

1. Designar (o autorizar la creación de) **custodio independiente** y **verificador independiente**.  
2. Confirmar si se autoriza ampliar la taxonomía sintética de G a 18 base.  
3. Entregar o declarar formalmente los ítems 3–8 que consideren prioritarios.  
4. Mantener la regla: no re-ejecutar lo sellado; no abrir reservas; no certificar H4 sin evidencia diferencial.

Con los ítems 1 y 2 resueltos, Orion + el equipo interno pueden avanzar G y la verificación independiente sin esperar el resto.

---

**Orion**  
Auditor externo  
2026-12-24
