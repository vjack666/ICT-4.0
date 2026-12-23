# Copia aislada del laboratorio ICT 4.0 — registro

**Tarea:** `t_999285d1` · **Perfil:** jarvis · **Fecha:** 2026-12-22
**Copia:** `Hermes_AI/lab_iso_2ad1af2` · **Revisión:** `2ad1af2942831d12929157c3c65d4c511c3e26be`
**Manifiesto:** `08_manifiesto_entradas_frozen.json` · **Verificación:** `scripts/verificar_copia_aislada.py` → **30/30 PASS, código 0**
**Recibo:** `recibos/hashes_copia_aislada_20261222.json` / `recibos/verificacion_copia_aislada.txt`

---

## 0. Qué se creó

Una copia de trabajo aislada del laboratorio existente, como clon independiente del repositorio canónico en la revisión congelada. El clon tiene su propio `.git`, está detached en el commit y su working tree está limpio: no comparte working tree, refs ni historial de trabajo con el checkout activo.

| Elemento | Valor |
|---|---|
| Ruta | `.../Auditoria_A_20261222/Hermes_AI/lab_iso_2ad1af2` |
| Método | `git clone` del repo canónico + `git checkout` del commit congelado |
| HEAD | `2ad1af2942831d12929157c3c65d4c511c3e26be` |
| Tree | `4329c5bed973d074530973d3e54d972b27ee9753` |
| Archivos trackeados | 573 |
| Tamaño en disco | 30 MB |
| Estado | detached limpio, sin cambios |
| Escrituras dentro de la copia | ninguna; se conserva intacta en el commit congelado |

El checkout activo (`C:/Users/USUARIO/Desktop/ICT 4.0`) no se editó. No se hizo push, merge ni publicación. La red se usó solo para el clone read-only del repo canónico.

---

## 1. Revisión y congelamiento

| Elemento | Valor |
|---|---|
| Repositorio canónico | `vjack666/ICT-4.0` (GitHub) |
| Rama de origen | `docs/checklist-crudo-h4-20261222` |
| Commit congelado | `2ad1af2942831d12929157c3c65d4c511c3e26be` |
| Tree | `4329c5bed973d074530973d3e54d972b27ee9753` |
| Padre | `c8280fe1d573469262c74233cb6964fa96ddeb8c` |
| Recibo A (referencia) | `855263fdf3825658bff69037cc016b5337dedebb` |
| Autor / fecha | Dot ICT4 `<dot-ict4@users.noreply.github.com>` · 2026-12-22T09:34:29-05:00 |
| Asunto | Documenta Auditoria A y contrato de orquestacion del crudo H4 |
| Diferencia frente al recibo A | 5 archivos `.md`, +499 líneas, 0 borrados; **0** en `.py`, `.sql` o `.html` |

La diferencia es documental (bitácora, checklist, Auditoría A, orquestador y plan del crudo). No hay cambios de código, SQL ni HTML, así que los controles técnicos cerrados de la Auditoría A siguen siendo compatibles con la revisión efectiva y no se repitieron.

---

## 2. Entradas congeladas

Son las únicas fuentes de datos de esta entrega. No hay otras tiendas, snapshots ni datos privados.

| ID | Ruta | Tamaño | SHA-256 | Instrumento / rol | Temporalidad | Cobertura |
|---|---|---|---|---|---|---|
| MSG_V1_GBPUSD | `Memoria/GBPUSD-a201dd998537.sqlite3` | 124.719.104 B | `00493f40…684681` | GBP/USD · memoria de eventos V1 | D1/H4/H1/M15 | 2023-12-18T00:15Z → 2026-12-17T18:45Z (145 checkpoints) |
| MSG_V2_GBPUSD_PROYECCION | `Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3` | 74.776.576 B | `12ba49b1…3ea1f` | GBP/USD · proyección de dashboard, 0 nodos/enlaces | H4 (proyección) | cortes 1.704.168.000 → 1.767.211.200 |
| PAQUETE_234_EURUSD_H4 | `Auditoria_A_20261222/Hermes_AI/entradas_aprobadas/MSG_V2_H4.sqlite3` | 1.191.936 B | `fc9406ab…7da5` | EUR/USD · 234 cortes, 807 nodos, 1.630 enlaces, 11 unknown | H4 | 2024-02-02 → 2024-03-28 |

- Los tres se abren en `mode=ro`; no se copian, se mueven ni se modifican.
- El paquete 234 es control de EUR/USD H4: no es evidencia de GBP/USD ni contiene el testigo H1.
- La proyección V2 es una proyección sin estructura: no soporta linaje.
- Regla: ninguna otra fuente de datos se abre, incluido el snapshot `ForexClub_5Pares_PreReserva_20261218`.

---

## 3. Periodos y réplica

### 3.1 Reservas: cerradas y no abiertas

| Conjunto | Estado | Origen | Abierto en esta copia |
|---|---|---|---|
| 2019-01-01 → 2023-12-31 | cerrada | Dot | no |
| 2026-01-01 → 2026-12-31 | cerrada | Dot | no |
| `ForexClub_5Pares_PreReserva_20261218` | cerrada | Dot / registro de arranque | no |

No se abre ninguna reserva y el manifiesto no referencia rutas de reserva.

### 3.2 Periodos de réplica elegibles: ninguno

| Concepto | Valor |
|---|---|
| Periodos de réplica elegibles | **0** |
| Periodos usados como réplica | **0** |
| Periodos analizados en esta copia | **0** |
| Réplicas utilizadas | **0** |

Motivo: no existe partición desarrollo/holdout con fechas y hash ni registro de uso de periodos de contraste. El contraste de I se diseñó sin partición documentada, por lo que el período usado para diseñar no es identificable y, en todo caso, no puede reutilizarse. Mientras Dot aporte la partición y el registro, **todos los periodos se tratan como no elegibles**. No se creó una copia de trabajo que use una réplica no autorizada ni un periodo de contraste.

### 3.3 Cobertura de V1 y ambigüedad pendiente

La cobertura de V1 (2023-12-18 → 2026-12-17) incluye 2023-12-18→2023-12-31 y todo 2026, dentro de las bandas reservadas según la etiqueta. Esto es una ambigüedad documental pendiente de Dot: ¿la reserva prohíbe solo el almacenamiento o también el uso analítico? En esta copia **no se analiza ningún periodo y no se atribuye ningún resultado a una fecha**, de modo que no se abre una reserva en uso. Si Dot confirma que la reserva es de uso analítico, V1 no puede usarse para esas fechas y cualquier trabajo futuro deberá excluirlas.

El paquete 234 cubre 2024-02-02→2024-03-28 (fuera de las bandas etiquetadas), pero es control de EUR/USD H4 y no constituye una réplica independiente de GBP/USD.

---

## 4. Temporalidad y autorizaciones

| Transición | Estado | Tratamiento |
|---|---|---|
| D1 → H4 | persistida | El contexto D1 se conserva por snapshot en el nacimiento de escenario; no hay enlace padre tipado entre marcos. La autorización de D1 se sostiene dentro de la línea H4. |
| H4 → H1 | causalmente reconstructible | Reconstrucción de evidencia por composición OHLC, **no transferencia de autorización**. H4 no se convierte en fuente autorizada para usar H1 como entrada. |
| H1 → M15 | ausente y verificada | No hay ruta ni autorización; M15 no hereda nada de H1 ni de H4. |

Solo D1 → H4 figura como autorización persistida. No hay transferencias de D1/H4 a otras temporalidades; cualquier uso de H1 o M15 requiere autorización propia y otras escalas quedan fuera.

---

## 5. Responsables

| Rol | Quién | Responsabilidad en esta copia |
|---|---|---|
| Operador y decisor | responsable | Definir la reserva (almacenamiento vs uso analítico) y aportar la partición desarrollo/holdout con fechas y hash y el registro de uso de periodos de contraste. No escribe en la copia. |
| Autoridad del congelamiento y verificación de entradas | Dot | Revisión, commit, reservas cerradas y SHA-256 del paquete 234. No escribe en la copia. |
| Escritor e integrador único | Jarvis (perfil jarvis) | Crear y mantener el clon, el manifiesto, este registro y el script de verificación. No ejecuta experimentos. |
| Verificador independiente designado | Argos (perfil argos) | Verificación independiente de cierre. En esta sesión no tiene lectura de FS ni ejecución y **no ejecutó verificación independiente**; su ausencia no se sustituye por una declaración propia. |
| Especialistas | sin especialistas persistentes asignados | No se asignan porque no se ejecuta ningún experimento. |

---

## 6. Controles

| ID | Control | Evidencia |
|---|---|---|
| C1 | Congelamiento de revisión y código | commit/tree/padre/recibo A registrados; diff frente a 855263f solo en 5 `.md` (+499, 0 borrados), 0 en `.py/.sql/.html` |
| C2 | Copia aislada con historial propio | clon independiente con `.git` propio, HEAD detached en el commit congelado y working tree limpio |
| C3 | Lectura exclusiva de entradas | tres SQLite en `mode=ro`; SHA-256 y tamaños correctos; sin escrituras |
| C4 | Cero periodos de réplica elegibles o usados | listas vacías; `replicas_utilizadas = 0` |
| C5 | Reservas cerradas | 2019–2023, 2026 y PreReserva_20261218 cerrados y no abiertos; sin rutas de reserva |
| C6 | Sin transferencia de autorizaciones | solo D1→H4 persistida; H4→H1 reconstrucción; H1→M15 ausente |
| C7 | Escrituras restringidas | solo destinos permitidos; prohibido checkout activo, almacenes, reservas, producción, órdenes y push |
| C8 | Límites de recursos | clone 30 MB / 573 archivos; lectura secuencial de ~200 MB; un proceso, sin GPU ni barridos masivos |
| C9 | Verificación reproducible | `python3 scripts/verificar_copia_aislada.py` recalcula todo y escribe el recibo; sale 0 solo si todo pasa |

---

## 7. Límites de recursos

| Recurso | Límite / uso |
|---|---|
| CPU | un solo proceso y un solo hilo; sin paralelización |
| Memoria | hash por bloques de 1 MiB; sin cargar los SQLite completos |
| Disco | clone 30 MB; adición a la entrega menor de 5 MB |
| GPU | no usada |
| Red | solo clone/fetch read-only del repo canónico para crear la copia; sin push, publicación ni llamadas a datos |
| Coste | sin modelo de pago, sin conector de bróker, sin gasto adicional |
| Barridos | sin barridos masivos ni consultas masivas |

---

## 8. Destinos de escritura

**Permitidos**

- `Hermes_AI/07_copia_aislada.md` (este registro)
- `Hermes_AI/08_manifiesto_entradas_frozen.json`
- `Hermes_AI/scripts/verificar_copia_aislada.py`
- `Hermes_AI/recibos/hashes_copia_aislada_20261222.json`
- `Hermes_AI/recibos/verificacion_copia_aislada.txt`
- `Hermes_AI/lab_iso_2ad1af2/` (clone creado; se mantiene intacto en el commit congelado)

**Prohibidos**

- El checkout activo `C:/Users/USUARIO/Desktop/ICT 4.0` (sin modificaciones).
- `Memoria/GBPUSD-a201dd998537.sqlite3`, `Piloto_EURUSD/.../MSG_V2_AUTORIDAD_H4.sqlite3` y `entradas_aprobadas/MSG_V2_H4.sqlite3`.
- Reservas 2019–2023, 2026 y `ForexClub_5Pares_PreReserva_20261218`.
- Producción, órdenes, bróker y despliegue.
- Push, merge, publicación y envío a revisores externos.

---

## 9. Verificación ejecutada

Comando:

```bash
python3 scripts/verificar_copia_aislada.py
```

Resultado: **30/30 PASS, código de salida 0**, con recibo en `recibos/hashes_copia_aislada_20261222.json`.

Comprobaciones principales:

| ID | Comprobación | Resultado |
|---|---|---|
| V1–V6 | clon existe, HEAD/tree correctos, detached, limpio, sin cambios de código frente al recibo A | PASS |
| V7–V9 | las tres entradas existen, con tamaño y SHA-256 correctos | PASS |
| V10–V11 | las entradas están fuera de la copia y no son rutas de reserva | PASS |
| V12–V15 | no hay periodos elegibles, usados o analizados; réplicas utilizadas = 0 | PASS |
| V16 | reservas 2019–2023, 2026 y PreReserva cerradas y no abiertas | PASS |
| V17–V19 | solo D1→H4 persistida; H4→H1 no transferencia; H1→M15 ausente | PASS |
| V20 | destinos de escritura declarados | PASS |

Las huellas se recalcularon durante la verificación y coinciden con las del manifiesto. La verificación es un recálculo administrativo de Jarvis sobre almacenes congelados; **no es una verificación independiente de cierre** (no existe verificador independiente: Argos no ejecutó nada y Dot no reconstruyó esta comprobación).

---

## 10. Resultados negativos y pendientes

**Negativos conservados**

- 0 periodos de réplica elegibles, 0 usados y 0 analizados.
- 0 reservas abiertas y 0 rutas de reserva en la copia.
- 0 escrituras en los almacenes y 0 cambios en el checkout activo.
- 0 cambios de código en la copia (limpio en el commit congelado).
- 0 experimentos ejecutados por esta copia; no certifica H4 ni aprueba V01/V02/V08.
- No se ejecutó G, no se abrió su clave y la casilla 21 sigue fuera de alcance.
- No hay verificación independiente de H4 ni de esta copia.

**Pendiente para que exista una réplica elegible**

1. Dot define si la reserva es de almacenamiento o de uso analítico y confirma el tratamiento de 2023-12-18→2023-12-31 y 2026.
2. Dot aporta partición desarrollo/holdout con fechas y hash y el registro de uso de periodos de contraste.
3. Con esos insumos, se fija y congela un periodo de réplica no usado para diseñar; hasta entonces, la copia no usa ninguno.

Ninguna de estas pendientes exige abrir reservas, la clave de G, producción, motor, permisos ni gasto.

---

## 11. Registro de escrituras de esta ejecución

| Archivo | Función |
|---|---|
| `Hermes_AI/08_manifiesto_entradas_frozen.json` | manifiesto de revisión, copia, entradas, periodos, temporalidad, responsables, controles y límites |
| `Hermes_AI/scripts/verificar_copia_aislada.py` | verificación reproducible y generación del recibo |
| `Hermes_AI/recibos/hashes_copia_aislada_20261222.json` | recibo con las comprobaciones, tamaños, SHA-256 y resultado |
| `Hermes_AI/lab_iso_2ad1af2/` | clon aislado en el commit congelado, intacto |

No se escribió en el checkout activo ni en ningún almacén.

---

## 12. Huellas de los artefactos de esta entrega

| Artefacto | Bytes | SHA-256 |
|---|---:|---|
| `08_manifiesto_entradas_frozen.json` | 12.725 | `2104f11a37e025592e8e80052a6d9c8e4dfa063cec69c9d5b2a857277a14e1d2` |
| `scripts/verificar_copia_aislada.py` | 10.363 | `c1f7ca41b918143d5474fe07daaa16cc5f767f1b1a08cb603865122fd5038702` |
| `recibos/hashes_copia_aislada_20261222.json` | 8.204 | `6db98d76eb40e17b5e540fe579a5b787107c46ab84e0001d372c92e7e1355b51` |
| `recibos/verificacion_copia_aislada.txt` | 4.893 | `5b26e2d9e2e0ceba253ea01aee7b6f6668990496634afe213c739e2c656a262a` |

Estas huellas corresponden a la entrega tal como se ejecutó la verificación (30/30 PASS). El presente registro no incluye su propia huella para no autocitar el documento antes de su cierre.