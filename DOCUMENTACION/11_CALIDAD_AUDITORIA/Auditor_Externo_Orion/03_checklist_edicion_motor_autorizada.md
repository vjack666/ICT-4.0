# Checklist — Edición de motor autorizada (post-decisión Rubén)
**Auditor:** Orion  
**Fecha:** 2026-12-24  
**Contexto:** El Director autorizó editar el motor y expandir la búsqueda de soluciones en internet. Este checklist delimita qué se puede tocar y qué sigue prohibido.

---

## 1. Qué SÍ se puede hacer ahora

- [ ] Modificar scripts experimentales, consultas, adaptadores, proyecciones y fixtures de la **copia aislada** de laboratorio.  
- [ ] Ampliar generadores sintéticos (escenarios G, fixtures H, etc.).  
- [ ] Extender la proyección / payload.delta para exponer enlaces tipados y extremos necesarios para D–E.  
- [ ] Añadir instrumentación de lectura (logs, huellas, conteos) que no altere decisiones estructurales.  
- [ ] Buscar en internet patrones de custodio ciego, ablación causal, holdout, power analysis, etc., e incorporar ideas **como código de laboratorio**, no como reglas de producción.  
- [ ] Crear perfiles / identidades aisladas para custodio vs ejecutor (G).  
- [ ] Recomputar en modo read-only listas o huellas faltantes (ej. lista 727 de F) si el código y los datos autorizados lo permiten.  
- [ ] Registrar toda diferencia con: diff, nueva revisión, repetición de las pruebas afectadas y conservación de resultados originales.

---

## 2. Qué sigue PROHIBIDO (límites absolutos del encargo original)

- [ ] Abrir reservas 2019–2023 y 2026.  
- [ ] Diseñar o construir el grafo histórico ligero (casilla 21).  
- [ ] Conectar con el bróker, activar órdenes, acceder a producción.  
- [ ] Alterar credenciales, desplegar, publicar, hacer push o contactar revisores externos sin autorización.  
- [ ] Construir setups, señales de entrada, stops o estudios de rentabilidad.  
- [ ] Ampliar el gasto si se agota la cuota autorizada.  
- [ ] Transferir autorizaciones de D1 o H4 a otras temporalidades.  
- [ ] Usar como réplica independiente un período ya empleado para diseñar el contraste.  
- [ ] Reajustar criterios experimentales **después** de observar resultados.  
- [ ] Declarar H4 certificado o V01/V02/V08 aceptadas solo por haber terminado experimentos.

---

## 3. Protocolo obligatorio antes de cualquier edición de motor

1. **Congelar** revisión actual, código, parámetros, manifiestos y huellas de entrada.  
2. Trabajar **solo** sobre copia aislada del laboratorio.  
3. Declarar por escrito:  
   - Qué archivo/función se modifica.  
   - Por qué (qué bloqueo desbloquea).  
   - Qué pruebas se repetirán.  
4. Ejecutar las pruebas afectadas y comparar con el baseline.  
5. Conservar resultados originales + nuevos.  
6. Actualizar la matriz de 26 casillas y los recibos (comando/UTC/exit/SHA).  
7. No marcar PASS metodológico hasta verificación independiente acotada.

---

## 4. Áreas prioritarias donde la edición de motor aporta más valor

| Área | Tipo de cambio permitido | Objetivo |
|------|---------------------------|----------|
| G – generador de escenarios | Ampliar taxonomía sintética a 18 base | Desbloquear descubrimiento ciego |
| D–E – proyección / extremos | Exponer `to` / `target_object_id` / enlaces tipados | Permitir ablación histórica |
| B – identidad de niveles | Mejorar trazabilidad de roles y contactos | Matriz de casos históricos |
| F – fronteras | Recomputación read-only de lista 727 | Cierre documental → histórico parcial |
| Verificación | Hooks de solo lectura + logs de run_1/run_2 | Independencia del verificador |

---

## 5. Registro mínimo de cada cambio de motor

```text
fecha_utc:
archivo:
función/clase:
motivo_bloqueo:
diff_sha:
pruebas_repetidas:
resultado_baseline:
resultado_nuevo:
recibos:
verificador:
```

---

**Orion — 2026-12-24**  
Esta checklist no autoriza por sí misma ninguna edición; solo delimita el marco ya aprobado por el Director.
