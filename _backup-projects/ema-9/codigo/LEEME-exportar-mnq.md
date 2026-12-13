# Exportar velas de 1 min de MNQ (necesario para tarea 215)

Los .ncd de NinjaTrader 8 usan un formato binario comprimido sin documentar. Joel lo inspecciono, no pudo decodificarlo con certeza, y no adivina precios ni volumenes.

Pasos (DAVID, con NinjaTrader abierto y conectado):
1. Control Center > New > NinjaScript Editor. Clic derecho en Indicators > New Indicator, nombre ExportMnqMinute. Pegar todo el contenido de `ExportMnqMinute.cs` (en esta misma carpeta), Compile (F5).
2. Si hay errores de compilacion, copiarlos y pasarselos a Joel.
3. Abrir un grafico MNQ 12-26 de 1 minuto, aplicarle el indicador ExportMnqMinute. Mirar la ventana Output: aparece "MNQ xx-yy: N barras" por contrato (31 contratos).
4. Los CSV quedan en `projects\ema-9\resultados\backtest-ema\export\`. Avisar a Joel.
5. Alternativa manual si el script falla: Tools > Historical Data > pestana Export, instrumento `MNQ 12-26`, tipo Minute 1, guardar un CSV por contrato (31).
6. Ademas, anotar de Tools > Options > Market data: Merge policy, y de Connections que proveedor (Rithmic o Tradovate) usaste en cada tramo.
