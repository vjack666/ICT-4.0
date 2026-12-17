# Verificación de la construcción del setup en el laboratorio

Al revisar ICT 4.0, el flujo activo A detecta y muestra estructura y FVG por separado. La variante D también registra toque, mitad, llenado e invalidación, y separa el aviso CHoCH de un BOS que confirma el giro. Ninguno de esos dos recorridos enlazaba de forma explícita una ruptura, una zona y la confirmación posterior como un solo caso.

El verificador nuevo añade esa lectura **solo como auditoría del laboratorio**, sin cambiar el motor operativo ni la lógica del replay publicado. Reejecuta el motor D con las velas originales selladas, comprueba que coincide con la película y deriva una secuencia educativa:

1. Un BOS cerrado abre el caso. Un CHoCH por sí solo no lo abre.
2. Se vincula un FVG del mismo sentido si la vela del BOS pertenece al grupo de tres velas que lo formó. No se empareja una zona antigua ni una zona posterior ajena.
3. Otra vela cerrada debe volver a tocar la zona. El toque, aunque cierre a favor, no confirma ese mismo paso.
4. Un cierre posterior a favor, fuera de la zona por el lado del impulso, confirma el patrón observado. Si el cierre atraviesa el borde opuesto o un CHoCH contrario invalida la estructura antes, se registra invalidación.
5. Un hueco deja el caso sin evidencia; un nuevo BOS puede reemplazar un caso pendiente. No se completan casos con velas futuras. El último caso puede quedar abierto al terminar el archivo.

Estos criterios verifican orden temporal y trazabilidad; no validan rentabilidad, calidad de entrada, ni una estrategia lista para operar. La auditoría preserva `entry_authorized=false`. Los resultados se guardan en `Backtesting/Local/Peliculas/Secuencias`; no se suben archivos de velas.

## Cómo repetirlo

Ejecuta `verificar_secuencia_lab.py <peliculas *-lab-d.json>` desde el entorno del proyecto. Usa las películas de EURUSD, GBPUSD y USDJPY, enlazadas con su captura de origen. El verificador comprueba tres prefijos por marco y par. Los casos sin confirmación no se convierten en entradas.

## Resultado en velas reales

| Marco | Rupturas | Zona vinculada | Retesteos | Confirmados en observación | Invalidados | Sin confirmación | Sin evidencia | Al cierre del archivo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D1 | 6 | 3 | 0 | 0 | 0 | 1 | 5 | 0 |
| H4 | 429 | 312 | 155 | 112 | 80 | 139 | 96 | 2 |
| H1 | 1998 | 1346 | 799 | 545 | 476 | 878 | 99 | 0 |
| M15 | 8842 | 6154 | 3862 | 2694 | 2298 | 3705 | 143 | 2 |

Tres capturas, 296040 velas, 36 cortes repetidos sin anticipar estados. Las tres primeras columnas muestran pasos intermedios; las cinco últimas son resultados excluyentes de casos iniciados. Confirmado equivale a completar las reglas del ensayo, no a una orden ni una ganancia.

Ejemplo verificable en EURUSD M15, 17 dic. 2026, hora etiquetada del bróker, no Ecuador: BOS y FVG de 1.06729 a 1.06739 al cierre de 03:15; retorno a las 09:45; cierre separado a favor a las 10:00. Dejar separado el toque del cierre de confirmación evitó etiquetar el retesteo como entrada.
