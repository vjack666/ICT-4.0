# Activación gradual: BOS y CHoCH

**Estado:** herramienta local bajo demanda en ICT 4.0. No es una entrada ni un servicio automático.

El [detector](../../04_MOTOR_TECNICO/Estructura/BOS/bos_observacion.py) lee el mismo archivo sellado de ForexClub que el [piloto FVG y gráfica](../06_PRODUCCION/FLUJO_FOREXCLUB_DEMO.md). Reutiliza la idea causal de ICT 2.0: un máximo o mínimo no se conoce como pivote hasta que cierran las velas de confirmación. En este piloto se usan dos velas a cada lado, solo D1/H4/H1/M15, sin ATR.

- Un cierre que cruza un nivel previo en la misma dirección de la estructura se marca como **BOS observado**. Se exigen dos máximos y dos mínimos que se muevan en la misma dirección.
- Un cruce sin contexto sigue **sin clasificar**. **CHoCH** es el primer cierre en contra que rompe el pivote que protegía un BOS previo: el mínimo de un BOS alcista o el máximo de un BOS bajista. Un pivote posterior no cambia por sí solo ese nivel. Un nuevo BOS puede actualizarlo. Un salto de datos no genera CHoCH y deja sin efecto el seguimiento anterior.
- Ni la mecha ni tocar exactamente el nivel bastan. Cada pivote se cuenta una sola vez; un salto entre sesiones queda aparte.
- La herramienta no consulta MT5, no cambia las velas y no manda órdenes. Su salida de estructura es independiente de la gráfica FVG ya guardada; el gráfico de estructura se genera aparte y no reemplaza el de FVG.

Desde la raíz, indica la ruta al `velas.json` de un corte:

```powershell
.\.venv\Scripts\python.exe -B .\04_MOTOR_TECNICO\Estructura\BOS\bos_observacion.py "03_DATOS_MERCADO\Snapshots\Local\<captura>\velas.json"
```

El resultado se guarda localmente por captura y revisión del detector, fuera de Git. El JSON distingue `breaks` (BOS y otros cruces, con la clasificación original) de `choch` (avisos con el BOS anterior, su nivel protegido y el cierre). No se confirma un giro ni se habilitan entradas. No extrapolar resultados de EUR/USD al catálogo entero.

## Ver la ruptura sin abrir MT5

```powershell
.\.venv\Scripts\python.exe -B .\04_MOTOR_TECNICO\Graficos\ver_bos.py "03_DATOS_MERCADO\Snapshots\Local\<captura>\velas.json"
```

Abre el `estructura_interactiva.html` de la ruta impresa. Dorado es BOS; violeta es CHoCH. Cada marca une el nivel previo con la vela que cerró del otro lado. El `grafica.html` habitual también muestra estas marcas y el recuento FVG sobre las mismas velas. La frase bajo cada temporalidad explica el último BOS o dice que no hubo ninguno. Los demás cruces se cuentan aparte y no se dibujan como BOS. El archivo usa las mismas velas selladas y no vuelve a descargarlas.

Lectura simple: mira el nivel y el cierre. El detector no añade condiciones de entrada ni autoriza operar; un BOS no equivale a una entrada.

### Visor interactivo estándar

El comando genera `estructura_interactiva.html` de forma predeterminada. FVG y BOS usan el mismo visor; el `estructura.html` anterior queda como evidencia histórica y no se genera de nuevo.
Usa [Lightweight Charts 5.0.9](https://github.com/tradingview/lightweight-charts/tree/v5.0.9)
(Apache 2.0). Se conservan el archivo oficial, la licencia y el aviso en
[Dependencias](../../04_MOTOR_TECNICO/Graficos/Dependencias/lightweight-charts/5.0.9/).
El paquete oficial se verificó con la integridad SHA-512 de npm antes de copiar el archivo.
No descarga velas ni requiere conexión para dibujar. Si el navegador no puede
abrir la vista dinámica, conserva el gráfico estático. Las horas del eje son
del bróker, contrástalas con el corte acreditado en UTC.

## Fuente reutilizada y mejora aplicada

La [regla de ICT 2](Fuentes_ICT2/02_MSS_CHOCH.md.ref) distingue una continuación de la primera ruptura contraria. El [detector antiguo](../../04_MOTOR_TECNICO/Estructura/CHOCH/Fuentes_ICT2/choch.py.ref) usa medias móviles de 20/50 y máximos o mínimos de una ventana: no se ejecuta ni se importa. El [adaptador local](../../04_MOTOR_TECNICO/Estructura/CHOCH/choch_observacion.py) reutiliza los pivotes confirmados de BOS, fija el nivel protegido causalmente y deja un único aviso por BOS, sin medias ni filtros de entrada. La biblioteca de gráficos no decide el evento.

## Último CHoCH de cada temporalidad

Cada marco conserva por separado el último CHoCH verificable del mismo par y del mismo feed de ForexClub demo. El siguiente corte solo sustituye esa referencia si encuentra un CHoCH posterior del mismo marco. Si el evento queda fuera de las velas visibles, el visor mantiene el nivel y señala que viene de un corte anterior; no lo cuenta como evento nuevo ni inventa una vela. El JSON incluye ID de la captura de origen y hash de sus velas. Los cortes posteriores al que se está reproduciendo no se usan y la referencia no autoriza entrar.

Para probar FVG, BOS, CHoCH y la paridad de las dos gráficas sobre una captura guardada, usa [auditar_historico_forexclub.py](../../10_LABORATORIO/Backtesting/auditar_historico_forexclub.py). Lee las velas una a una y verifica que añadir velas futuras no cambie las detecciones anteriores. No es un backtest de rentabilidad ni una certificación de todo el histórico.

Diagnóstico de la cohorte y regla candidata: [auditoría matemática BOS/CHoCH](AUDITORIA_BOS_CHOCH_20261217.md).

El [contrato visual de los gráficos](CONTRATO_VISUAL_GRAFICOS.md) define líneas BOS y CHoCH por precio y rectángulos FVG entre dos bordes, sin flechas.
