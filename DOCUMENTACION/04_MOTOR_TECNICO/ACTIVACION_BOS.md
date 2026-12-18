# BOS y CHoCH en el flujo activo

**Estado:** activo en el flujo local de observación de ICT 4.0, sin entradas ni órdenes.

El [motor de estructura](../../04_MOTOR_TECNICO/Estructura/BOS/estructura_activa.py) usa la regla del laboratorio D y las mismas velas cerradas D1/H4/H1/M15 del [flujo ForexClub](../06_PRODUCCION/FLUJO_FOREXCLUB_DEMO.md).

- **BOS** es una ruptura confirmada al cierre. **CHoCH** rompe el nivel protegido de un BOS previo y avisa de un posible giro, sin confirmarlo.
- Para confirmar el giro hace falta un BOS posterior en la nueva dirección, con pivotes frescos. Un mismo cierre no genera ambos eventos. Una mecha, un cierre justo en el nivel o un salto de datos no confirman rupturas.
- El mismo análisis alimenta la gráfica habitual: muestra los últimos ocho eventos visibles y mantiene el último CHoCH de cada marco como referencia aparte. El recibo compara eventos y velas con la gráfica.
- El [detector anterior](../../04_MOTOR_TECNICO/Estructura/BOS/bos_observacion.py) se conserva para reproducir evidencias previas. Esta activación no modifica el experimento congelado ni las capturas y recibos antiguos.

## Ver la ruptura sin abrir MT5

```powershell
.\.venv\Scripts\python.exe -B .\04_MOTOR_TECNICO\Graficos\ver_bos.py "03_DATOS_MERCADO\Snapshots\Local\<captura>\velas.json"
```

Abre el `estructura_interactiva.html` de la ruta impresa. Dorado es BOS; violeta es CHoCH. Cada marca une el nivel previo con la vela que cerró del otro lado. El `grafica.html` habitual también muestra estas marcas y el recuento FVG sobre las mismas velas. La frase bajo cada temporalidad explica el último BOS o dice que no hubo ninguno. El archivo usa las mismas velas selladas y no vuelve a descargarlas.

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

La [regla de ICT 2](Fuentes_ICT2/02_MSS_CHOCH.md.ref) distingue una continuación de la primera ruptura contraria. El [detector antiguo](../../04_MOTOR_TECNICO/Estructura/CHOCH/Fuentes_ICT2/choch.py.ref) usa medias móviles de 20/50 y máximos o mínimos de una ventana: no se ejecuta ni se importa. El [adaptador anterior](../../04_MOTOR_TECNICO/Estructura/CHOCH/choch_observacion.py) reutiliza los pivotes confirmados de BOS, fija el nivel protegido causalmente y deja un único aviso por BOS, sin medias ni filtros de entrada. La biblioteca de gráficos no decide el evento.

## Último CHoCH de cada temporalidad

Cada marco conserva por separado el último CHoCH verificable del mismo par y del mismo feed de ForexClub demo. El siguiente corte solo sustituye esa referencia si encuentra un CHoCH posterior del mismo marco. Si el evento queda fuera de las velas visibles, el visor mantiene el nivel y señala que viene de un corte anterior; no lo cuenta como evento nuevo ni inventa una vela. El JSON incluye ID de la captura de origen y hash de sus velas. Los cortes posteriores al que se está reproduciendo no se usan y la referencia no autoriza entrar.

Para probar FVG, BOS, CHoCH y la paridad de las dos gráficas sobre una captura guardada, usa [auditar_historico_forexclub.py](../../10_LABORATORIO/Backtesting/auditar_historico_forexclub.py). Lee las velas una a una y verifica que añadir velas futuras no cambie las detecciones anteriores. No es un backtest de rentabilidad ni una certificación de todo el histórico.

Diagnóstico de la cohorte y regla candidata: [auditoría matemática BOS/CHoCH](AUDITORIA_BOS_CHOCH_20261217.md).

El [contrato visual de los gráficos](CONTRATO_VISUAL_GRAFICOS.md) define líneas BOS y CHoCH por precio y rectángulos FVG entre dos bordes, sin flechas.
