from copy import copy
from datetime import datetime
from openpyxl import load_workbook
p="hogar/Presupuesto Hogar.xlsx"
wb=load_workbook(p)
cat=wb["Categorias"];mov=wb["Movimientos"];rep=wb["Reporte"]
# 1 agua
r=next(i for i in range(2,5002) if mov.cell(i,1).value is None)
for c,v in enumerate([datetime(2026,12,6),"Gasto fijo","Agua","Agua diciembre, fecha de pago por confirmar",176],1): mov.cell(r,c,v)
for c in range(1,6): mov.cell(r,c)._style=copy(mov.cell(r-1,c)._style)
print("agua fila",r)
# 2 seguro
assert cat["B15"].value=="Seguro carro" and cat["C15"].value==215
cat["C15"]=309
cat["D1"]="Nota"; cat["D1"]._style=copy(cat["C1"]._style)
cat["D15"]="Desde dic-2026 sube de 215 a 309 al mes"
# 3 gasolina esposa
assert cat["B37"].value is None
for c in range(1,4): cat.cell(37,c)._style=copy(cat.cell(25,c)._style)
cat["A37"]="Gasto fijo";cat["B37"]="Gasolina esposa";cat["C37"]=0
cat["D37"]="Llenados del carro de la esposa; no entra en Spark Semanal"
for dv in mov.data_validations.dataValidation:
    if dv.formula1=='=Categorias!$B$2:$B$36': dv.formula1='=Categorias!$B$2:$B$37'
n=0
for i in range(2,5002):
    if mov.cell(i,1).value is None: break
    if mov.cell(i,1).value==datetime(2026,12,5) and mov.cell(i,3).value=="Gasolina" and mov.cell(i,5).value==54:
        mov.cell(i,3).value="Gasolina esposa"; mov.cell(i,4).value="carro de la esposa, no cuenta para Spark"; n+=1; print("fila gas esposa",i)
assert n==1
# reporte fila 38
for c in range(1,6): rep.cell(38,c)._style=copy(rep.cell(36,c)._style)
rep["A38"]="Gasolina esposa (incluida en total fijos)"
rep["B38"]='=SUMIFS(Categorias!$C:$C,Categorias!$B:$B,"Gasolina esposa")'
rep["C38"]='=SUMIFS(Movimientos!$E:$E,Movimientos!$C:$C,"Gasolina esposa",Movimientos!$A:$A,">="&$B$2,Movimientos!$A:$A,"<"&EDATE($B$2,1))'
rep["D38"]="=B38-C38"
rep["E38"]='=IF($C$12=0,"",C38/$C$12)'
rep["B37"]="=SUM(B15:B36)+B38"; rep["C37"]="=SUM(C15:C36)+C38"
wb.save(p)
