# Contraste exploratorio ZigZag — estado y próxima decisión

Fecha de conciliación: 29 de diciembre de 2026.  
Alcance: únicamente resultados agregados de desarrollo previamente auditados; no contiene datos de mercado originales, reservas, código de terceros ni respuestas de pruebas ciegas. No se modifica el motor ni su producción.

## Evidencia conservada

- El puerto experimental de ZigZag a Python superó 25/25 pruebas originales; detectó 314 giros confirmados. Mediana de demora: 2 velas H4. Es una medida geométrica, no una definición de autoridad.
- El contraste de tres brazos utilizó una referencia común. **Motor puro:** 61/65 registros comparables; cuatro quedaron excluidos por diferencia de versión de grafo. **Motor + ZigZag:** el prototipo no acreditó la integración real en ninguno de los 65 episodios; cero inserciones válidas. La equivalencia OFF solo se ensayó en un simulador. **ZigZag puro:** la matriz no acreditó independencia del motor/grafo y no quedaron demostrados los 17 controles causales.
- Dictamen independiente de Argos: `INSUFICIENTE` (t_e92e683c, intento 460). No demuestra ventaja, transferencia de autoridad ni certificación H4.

## Criterio para retomar

Conservar el cierre exploratorio, sin repetir los 314 giros ni los 65 episodios ya recorridos. Antes de una nueva comparación, verificar el tipo de dato del adaptador sobre un ejemplo mínimo, la disponibilidad causal del giro, equivalencia OFF sobre el motor real y una matriz nativa sin contaminación. Reutilizar contrato, rama experimental y pruebas existentes. No se autoriza abrir datos reservados, repetir experimentos cerrados ni activar producción.

Estado: diagnóstico preservado; comparación integrada pendiente de evidencia. No hay ganador ni certificado de autoridad.