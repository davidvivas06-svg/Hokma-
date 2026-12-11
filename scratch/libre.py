import openpyxl
from copy import copy
p='hogar/Presupuesto Hogar.xlsx'
wb=openpyxl.load_workbook(p); ws=wb['Spark Semanal']
H={'O':'Ingreso bruto Spark semana','P':'Retencion 15%','Q':'Gasolina Spark','R':'LIBRE','S':'LIBRE por hora'}
for c,t in H.items():
    ws[c+'1']=t; ws[c+'1']._style=copy(ws['M1']._style); ws.column_dimensions[c].width=18
for r in range(2,11):
    ok=f'AND(O{r}>0,E{r}>0,ISNUMBER(L{r}))'
    ws[f'O{r}']=f'=SUMIFS(Movimientos!$E:$E,Movimientos!$C:$C,"Spark",Movimientos!$A:$A,">="&$A{r},Movimientos!$A:$A,"<"&$A{r}+7)'
    ws[f'P{r}']=f'=O{r}*Reporte!$C$52'
    ws[f'Q{r}']=f'=IF(ISNUMBER(L{r}),L{r},"")'
    ws[f'R{r}']=f'=IF({ok},O{r}-P{r}-Q{r},"faltan datos")'
    ws[f'S{r}']=f'=IF({ok},R{r}/E{r},"faltan datos")'
    for c in 'OPQRS':
        ws[f'{c}{r}'].number_format='#,##0.00'
ws['A18']='LIBRE por semana (columnas O a S): ingreso bruto Spark (Movimientos, categoria Spark, lunes a domingo) menos retencion 15% (Reporte C52) menos gasolina Spark (columna L, repartida por millas Spark). LIBRE por hora = LIBRE / horas Spark (columna E). No incluye cuota ni seguro del carro. Sin ingreso, horas o millas dice "faltan datos".'
wb.save(p)
