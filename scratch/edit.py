import openpyxl
from copy import copy
from datetime import datetime
p="hogar/Presupuesto Hogar.xlsx"
wb=openpyxl.load_workbook(p)
c=wb["Categorias"]
assert c["B36"].value is None
for col,v in zip("ABC",["Gastos varios","Gastos varios",0]):
    c[col+"36"]=v
    c[col+"36"]._style=copy(c[col+"35"]._style)
m=wb["Movimientos"]
for dv in m.data_validations.dataValidation:
    if dv.formula1=='=Categorias!$B$2:$B$35': dv.formula1='=Categorias!$B$2:$B$36'
    if dv.formula1=='"Ingreso,Gasto fijo,Hormiga"': dv.formula1='"Ingreso,Gasto fijo,Hormiga,Gastos varios"'
assert m["E87"].value==310
m["B87"]="Gastos varios"; m["C87"]="Gastos varios"
m["D87"]="Costo: vajilla, sartenes, audifonos Santi"
r=wb["Reporte"]
def st(dst,src): r[dst]._style=copy(r[src]._style)
r["A58"]="GASTOS VARIOS (aparte: no cuentan en fijos ni hormiga ni en QUEDO)"; st("A58","A39")
for col in "BCDE": st(col+"58","B39")
r["A59"]="Gastos varios"; st("A59","A40")
r["B59"]='=SUMIFS(Categorias!$C:$C,Categorias!$B:$B,A59)'
r["C59"]='=SUMIFS(Movimientos!$E:$E,Movimientos!$C:$C,A59,Movimientos!$A:$A,">="&$B$2,Movimientos!$A:$A,"<"&EDATE($B$2,1))'
r["D59"]='=C59-B59'
for col in "BCD": st(col+"59","B40")
r["A60"]="QUEDO despues de gastos varios"; st("A60","A49")
r["C60"]="=C49-C59"; st("C60","C49")
wb.save(p)
