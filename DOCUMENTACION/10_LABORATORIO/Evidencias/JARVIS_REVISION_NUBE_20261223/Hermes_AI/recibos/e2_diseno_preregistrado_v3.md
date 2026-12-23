# E2 — Primera visita de zonas FVG H4 (GBPUSD) con OHLC M15

**Diseno:** `E2-V2-M15-20261222-v3`
**Estado:** `PRE_REGISTRADO_ANTES_DE_EJECUCION_DEFINITIVA` (v3)
**Generado:** 2026-12-22, v3 antes de la ejecucion definitiva (v1 y v2 en seco descartadas)
**Escritor:** jarvis (ICT 4.0, Auditoria A)
**Revision de base:** `2ad1af2942831d12929157c3c65d4c511c3e26be`

Este documento fija antes de medir la pregunta, el universo, las inclusiones, la
primera visita, el desenlace, el emparejamiento, el tamano requerido y el
criterio de suficiencia. Cualquier resultado posterior se anexa a este diseno
sin reajustar sus reglas.

### Correccion de interpretacion v1 → v2

La v1 (`E2-V2-M15-20261222-v1`, sellada antes de cualquier ejecucion) definio el
lado de aproximacion con la direccion del impulso de la zona (BULLISH por debajo,
BEARISH por encima). Un paso diagnostico sobre las primeras zonas mostro que esa
direccion es el impulso que formo la zona, no el lado desde el que el precio toca
la zona en la primera vela M15 posterior: la mayoria de los primeros toces abria
del lado contrario al impulso. Bajo la v1, 547 de 594 zonas quedaban como
opuestas o dentro y solo 9 eran evaluables, lo que no es una estimacion valida
sin mas que un artefacto de etiquetado.

La v2 corrige solo esa definicion: el lado de aproximacion se tom de la apertura
de la primera vela que intersecta la zona (por debajo, por encima o dentro), y
las reglas de reaccion/travesia se espejan a ese lado. La comparacion, el
emparejamiento, las tolerancias, el tamano requerido (193 por sentido y periodo)
y el criterio de suficiencia no cambian. La salida de la v1 se descarta y no se
reporta como resultado; no se uso ningun desenlace de la v1 para cambiar las
reglas de la v2. Este sello v2 se genera antes de la ejecucion definitiva.
### Correccion de emparejamiento v2 → v3

La v2 mantuvo el bloque de 60 minutos de I en la clave de emparejamiento. Sobre
las 594 zonas unicas producio 485 grupos y 480 grupos de tamano 1: ninguna pareja.
La unidad E2 es una zona FVG, no un cruce M15, y la densidad del inventario no
permite ese bloque; el plan minimo de cinco parejas por sentido es un piloto, no
una promesa de densidad. La v3 adopta el emparejamiento geometrico del plan
(proveedor, par, lado de aproximacion, clase de contacto y escala; distancia
<= 1 pip; anchura y amplitud de impulso <= 10% frente al mayor; orden
cronologico y desempates por contacto e ID) sin el bloque de 60 minutos. El
bloque se conserva como diagnostico (0 parejas) y no como exclusion. Con esta
clave hay 8 parejas en total (6 en 2024 de contexto, 1 en desarrollo y 1 en
replica), un piloto; el cohort primario de desarrollo/replica tiene 2 parejas.
La comparacion, las tolerancias, el tamano requerido (193 por sentido y periodo)
y el criterio de suficiencia no cambian. La salida de la v2 se descarta y no se
reporta como resultado; no se uso ningun desenlace para cambiar las reglas de la
v3. Este sello v3 se genera antes de la ejecucion definitiva.

## 1. Pregunta y contraste

**E2.** Para cada zona FVG H4 de GBPUSD, que ocurrio en su primera visita
observable despues de formarse: reaccion (primer cierre M15 fuera por el borde
de llegada), travesia (primer cierre al otro lado del borde opuesto),
travesia inmediata, permanencia, igualdad de borde, salto, lado incierto o
censura.

**Contraste primario:** zonas **enteras dentro** de 0,61–1 frente a zonas
**enteras fuera**. Las zonas **solapadas**, los desacuerdos de ancla y las
recuperaciones locales se informan por separado y no entran al contraste primario.
La base ya conoce geometria y distancia; la comparacion anade solo la clase
(dentro/fuera).

**Unidad:** una zona FVG unica (identidad por objeto y geometria), no una vela
ni un metodo de proyeccion. Los metodos A/B/C/D son variantes de la misma
proyeccion, no observaciones independientes.

## 2. Entradas y congelamiento

| Entrada | Valor |
|---|---|
| Proyeccion V2 GBPUSD H4 | `Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3` |
| SHA-256 V2 | `12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f` |
| Frames V2 | 12.448 (A/B/C/D, 3.112 cada uno), cortes 2024-01-02T04:00Z a 2025-12-31T20:00Z |
| Nodos H4_FVG | 7.536; object_ids unicos 2.376 (594 por metodo) |
| OHLCV M15 | `Auditoria_OHLCV/ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip` → `CSV/GBPUSD/M15_OHLCV.csv` |
| Captura M15 | `fxc-eaf1ada546c7db2051d54950429232caa40a452092c65aac7d83524fa2814619`, `OBSERVE_ONLY_NO_ORDER` |
| Filas M15 | 74.593; SHA-256 del CSV `9b046cdef87849b1bf04644a953f5e39a63b03644d23ee79e3fb95ea2b77ddc7` |
| Cobertura M15 | 2023-12-18T00:00Z a 2026-12-17T18:30Z; el universo autorizado es 2024-01-01 a 2025-12-31 |
| Reservas | 2019–2023 y 2026 cerradas; no se leen ni se usan |

La proyeccion V2 se lee en modo `ro`. El OHLCV se lee del paquete autorizado.
No se modifican almacenes, motor, reservas, produccion ni claves.

## 3. Inventario y deduplicacion

- Hay **2.376 zonas de metodo**: 594 por cada uno de A, B, C y D.
- Los cuatro metodos coinciden 4 a 4 por clave `(direccion, high, low, birth_at)`:
  **594 zonas unicas geometricas**. Los 2.376 son variantes de la misma proyeccion.
- La clasificacion E1 se calcula con los anclas first/middle/zone de la propia
  proyeccion, sin Fibonacci para hallar extremos. Unicas clasificaciones:
  **95 DENTRO** (49 alcista / 46 bajista), **221 SOLAPADA**, **278 FUERA**.
  No hay anclas competidoras ni amplitud cero en el inventario E1.
- **Regla de conteo:** el inventario conserva los 2.376 objetos; el analisis
  primario usa las 594 identidades unicas. Si los cuatro metodos no coinciden en
  geometria, hora o direccion para alguna zona, esa zona se marca
  `ANCHO_INCONSISTENTE` y se abstende de clasificarla de forma unica.
- La distribucion por ano (298 en 2024 / 296 en 2025) y por direccion
  (316 alcista / 278 bajista) es del inventario unico.

## 4. Universo, periodos y exclusiones

**Universo del censo:** GBPUSD, reloj del broker (`open_broker_epoch`), de
2024-01-01T00:00:00Z a 2025-12-31T23:59:59Z. Se excluyen 2023 y 2026 por
reserva. No se imputan velas ni se rellenan huecos.

**Periodos del contraste (segun el plan):**

- **Desarrollo:** 2025-01-01T00:00:00Z a 2025-05-09T23:59:59Z.
- **Replica:** 2025-05-10T00:00:00Z a 2025-12-31T23:59:59Z.
- **2024:** solo contexto previo y censo; no entra al cohort primario ni a la
  replica. No se usa como replica.

**Inclusion en el censo:** zona unica con anclas first/middle/zone, amplitud > 0,
clase definida (DENTRO/SOLAPADA/FUERA), formacion dentro de 2024–2025 y al menos
una vela M15 con apertura >= `birth_at` dentro del universo autorizado.

**Exclusiones del cohort primario (se conservan en el censo):**

- `SIN_VISITA_BLOQUE`: no hay vela M15 que toque la zona en todo el universo.
- `SALTOO` / `TRAVESIA_INMEDIATA`: primera vela toca abriendo mas alla del lado
  opuesto; no hay acreditacion de recorrido continuo desde el lado conocido.
- `LADO_INCIERTO`: la primera vela toca abriendo dentro de la zona; el lado de
  aproximacion no se conoce.
- `IGUALDAD_BORDE`: el primer evento relevante es un cierre igual a un borde.
- `CENSURADO_HUECO` / `CENSURADO_FIN`: hay toque, pero la secuencia de cuatro
  cierres no es continua hasta completar la observacion.
- `ANCLA_INCONSISTENTE`: los metodos no coinciden o hay ancla competidora.

**Cohort primario evaluable:** outcome en `{REACCION, TRAVESIA, PERMANENCIA}`
con lado conocido y sin salto/censura/igualdad. La tasa de reaccion se calcula
sobre este cohort. Los excluidos se informan por separado con sus denominadores.

## 5. Primera visita y desenlace (reglas congeladas)

**Formacion:** `birth_at` del objeto H4_FVG (cierre de la tercera vela H4 que
forma la zona). La zona es conocida a partir de ese instante.

**Primera vela:** primera vela M15 con `open_broker_epoch >= birth_at` y cierre
dentro del universo autorizado. Se examina en orden cronologico.

**Contacto:** la vela toca la zona si `low <= high_zona` y `high >= low_zona`.
La igualdad de borde cuenta como toce. Si la primera vela no toca y abre mas alla
de la zona sin recorrerla, se registra `SALTO_APERTURA` y se pasa a la siguiente
vela; no se imputa el salto como visita.

**Lado de la primera visita (v2):** la direccion BULLISH/BEARISH de la zona es
la direccion del impulso, no el lado desde el que precio toca la zona en la
primera vela M15 posterior. El lado de aproximacion se determina con la apertura
de esa vela: si abre por debajo de la zona, el lado es por debajo (edge de
llegada = `low`); si abre por encima, por encima (edge = `high`); si abre dentro,
el lado no se conoce: `LADO_INCIERTO`. Una vela que abre por debajo y cierra por
encima de `high` es una travesia valida desde abajo; una que abre por encima y
cierra por debajo de `low` es una travesia valida desde arriba. Una vela que
abre dentro de la zona no acredita lado y se marca `LADO_INCIERTO`; no se
sustituye por un toce posterior.

**Salto:** las velas entre la formacion y la primera vela que toca que abren mas
alla de la zona y no la intersectan se registran como `SALTO_APERTURA` (hueco
que salta la zona). La primera vela que intersecta sigue siendo la primera
visita; el conteo de saltos se informa por episodio. Si ninguna vela intersecta,
el episodio es `SIN_VISITA_BLOQUE` (con o sin saltos previos). No se imputa un
salto como visita ni se cambia el primer toce por uno posterior.

**Desenlace:** desde la vela de primer toce valido, se observan hasta cuatro
cierres M15 consecutivos, empezando por el cierre de la propia vela de toce.
Entre cierres consecutivos, si la diferencia de tiempo excede 20 minutos, la
secuencia queda `CENSURADO_HUECO`; si no hay cuatro cierres antes del fin del
universo, `CENSURADO_FIN`. Con la secuencia disponible:

- Si el cierre del toce ya esta del otro lado del borde opuesto:
  `TRAVESIA_INMEDIATA`.
- Si el primer cierre que sale esta por el borde de llegada: `REACCION`. Para un
  toce por debajo: cierre < `low`; para un toce por encima: cierre > `high`.
- Si el primer cierre que sale esta por el borde opuesto: `TRAVESIA`. Para un
  toce por debajo: cierre > `high`; para un toce por encima: cierre < `low`.
- Si el primer evento relevante es un cierre igual a un borde y antes de cualquier
  salida: `IGUALDAD_BORDE`.
- Si en los cuatro cierres no hay salida ni igualdad: `PERMANENCIA`.

No se sustituye un primer toce desfavorable por un toce posterior. Un recobro
intermedio no convierte una permanencia en travesia; se registra como variable
separada. Fibonacci mide geometria, no origen, calidad ni autoridad.

## 6. Emparejamiento

**Clave de grupo:** proveedor, par exactos, lado de aproximacion, clase de
contacto (`FVG`) y escala (`H4`). El bloque de 60 minutos de I se reporta como
diagnostico y no forma parte de la clave (v3).

**Atributo:** `DENTRO` (zona entera dentro de 0,61–1). **Base:** `FUERA`.
`SOLAPADA` no entra al contraste primario.

**Medidas por episodio:**

- `distance_pips`: distancia absoluta desde el ultimo cierre M15 conocido
  estrictamente antes de la apertura de la vela de contacto hasta el edge de
  llegada de la zona, en pips (1 pip = 0,0001 para GBPUSD).
- `width`: `high_zona - low_zona`.
- `impulse_amplitude`: rango de las tres velas H4 que forman la zona
  (max de high / min de low entre first, middle y zone). Mide geometria del
  impulso; no usa Fibonacci.

**Tolerancias:** distancia <= 1,0 pip; anchura <= 10% relativa frente al valor
mayor; amplitud de impulso <= 10% relativa frente al valor mayor.

**Algoritmo:** dentro de cada grupo, se ordenan los episodios con atributo por
contacto e ID; para cada uno se buscan episodios libres de base que cumplan las
tres tolerancias y se elige el de menor diferencia de distancia; desempate por
contacto e ID. Los no apareados se informan. No se reutiliza un episodio en dos
parejas ni en la replica. El algoritmo y el orden se fijan aqui antes del recuento.

**Denominadores:** parejas apareadas; episodios evaluables; sin pareja; por lado
y por periodo. La tasa de reaccion se informa por grupo y por pareja.

## 7. Tamano requerido y potencia (apartado 5 del plan)

Para la comparacion primaria por experimento se propone diferencia relevante
d = 20 puntos porcentuales, potencia 80%, contraste bilateral al 5%, con McNemar
exacto. Antes de ver desenlaces se usa el peor caso admisible de discordancia
q = 0,5. Para discordancia q y diferencia d, las probabilidades de las dos
direcciones discordantes son (q+d)/2 y (q−d)/2; la distribucion de discordantes
entre n parejas es binomial(n, q) y, entre las discordantes, la probabilidad en
el sentido de la hipotesis es (q+d)/(2q). Se calcula el tamano menor n por sentido
y periodo que alcanza la potencia con ese modelo, y se eleva si hace falta para
una semiamplitud objetivo de 10 puntos en el intervalo del 95% de la diferencia
emparejada.

**Resultado del calculo (sin desenlaces):**

- q = 0,5; d = 0,20; alpha bilateral = 0,05; potencia objetivo = 0,80:
  **n = 103 parejas por sentido y periodo** para la potencia.
- Semiamplitud de 10 puntos con q = 0,5: n >= 0,5*(1,96/0,10)^2 = 193 parejas.
- **Minimo exigido: 193 parejas por sentido y periodo.** Con varios q se usa el
  mayor tamano requerido. No se fijan 200 parejas por rutina; este es el minimo
  derivado del peor caso.

**Limitacion de inventario conocida antes de medir:** hay 95 zonas DENTRO en
total (49 alcista / 46 bajista) y 278 FUERA. El numero de parejas esta acotado
por el grupo mas pequeno (DENTRO); no puede superar 95 parejas en total, ni
~49 por sentido en ambos periodos combinados. Por tanto, con este inventario no
se alcanzan 193 parejas por sentido y periodo. El diseno queda asi declarado como
**piloto**, no confirmatorio, antes de ver desenlaces. La conclusion historica para la hipotesis de 20 puntos sera INCONCLUSA por tamano si no se alcanza el minimo, aunque se informe la diferencia observada, su intervalo y el valor de p.

## 8. Criterio de suficiencia y decision

**Decision primaria (por sentido y periodo):**

- Si las parejas evaluables < 193: **INCONCLUSA POR TAMANO** (piloto). Se
  informa la diferencia observada, su intervalo, el p de McNemar exacto y el
  minimo requerido; no se afirma ventaja ni se justifica destacado.
- Si >= 193: se exige diferencia estimada >= +20 puntos y limite inferior del
  intervalo por encima de cero en ambos sentidos y en la replica, con cobertura
  y precision suficientes. Con limite superior < +20 en ambos bloques y sentidos,
  se descarta la ventaja relevante en el dominio estudiado. Una diferencia
  inversa se informa sin convertirla en regla nueva. Si solo aparece en
  desarrollo, es pista. Si los intervalos admiten interpretaciones opuestas o
  la replica es insuficiente, queda INCONCLUSA.

**Decision global:** confirmatoria solo si ambos sentidos y la replica cumplen
el criterio. En caso contrario: pista, inconclusa o descartada, segun el caso.
No se asigna peso adicional sin reproduccion. La utilidad del contexto no concede
autoridad H4 ni certifica V01/V02/V08.

## 9. Separaciones y prohibiciones

- Los metodos A/B/C/D no son observaciones independientes; no se agrupan ni se
  ponderan como tales.
- No se usan 2023 ni 2026 (reservas); no se abren reservas; no se modifican
  motor, produccion, permisos, modelo ni gasto.
- No se construyen setups, senales de entrada, stops ni estudios de rentabilidad.
- No se certifica H4 ni se aceptan V01/V02/V08.
- No se nombran sesiones: el reloj del broker no esta verificado como UTC
  historico.
- No se usan velas sinteticas ni se imputan huecos.
- Los espejos y recortes, si se usaran, son controles, no observaciones
  independientes.

## 10. Verificacion y reproduccion

Antes de dar el resultado por valido:

1. El hash de este diseno coincide con el sello guardado en
   `recibos/e2_diseno_sello.json`.
2. Los 2.376 objetos y las 594 identidades unicas cuadran; los cuatro metodos
   coinciden en geometria/hora/direccion/clase para las 594.
3. El OHLCV M15 cumple OHLC consistente, sin velas duplicadas y con los huecos
   reportados; el universo queda acotado a 2024–2025.
4. Ninguna primera visita usa una vela anterior a `birth_at`; ningun desenlace
   usa velas anteriores al toce; la secuencia de cuatro cierres es continua o
   queda censurada.
5. Los totales del censo, el cohort primario, las parejas y los no apareados
   cuadran por lado y por periodo; los excluidos se suman a los evaluables sin
   perder casos.
6. El recibo incluye comandos, SHA del diseno, SHA de las entradas, conteo de
   filas y el archivo JSONL de episodios.

**Comandos esperados:** `python3 scripts/control_e2_fvg_v2.py prereg` y
`python3 scripts/control_e2_fvg_v2.py run`. La ejecucion escribira solo en
`recibos/` y en la copia aislada de laboratorio, nunca en los almacenes.

**Firmado:** jarvis · 2026-12-22 · estado SEALED antes de calcular desenlaces.