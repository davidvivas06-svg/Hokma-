from openpyxl import load_workbook
from datetime import datetime
wb=load_workbook("hogar/Presupuesto Hogar.xlsx");ws=wb["Movimientos"]
s={}
for r in ws.iter_rows(min_row=2,values_only=True):
    if r[0] and datetime(2026,12,1)<=r[0]<datetime(2027,1,1): s[(r[1],r[2])]=s.get((r[1],r[2]),0)+r[4]
t={}
for (a,b),v in s.items(): t[a]=t.get(a,0)+v; 
print(t)
sp=s.get(("Ingreso","Spark"),0)+s.get(("Ingreso","DoorDash / Instacart"),0)
ing=t["Ingreso"]-sp*.15
print("ing neto",ing,"ret",sp*.15)
print("fijos",t["Gasto fijo"],"horm",t["Hormiga"],"varios",t["Gastos varios"])
print("queda",ing-t["Gasto fijo"]-t["Hormiga"],"tras varios",ing-t["Gasto fijo"]-t["Hormiga"]-t["Gastos varios"])
print("gas David",s.get(("Gasto fijo","Gasolina")),"esposa",s.get(("Gasto fijo","Gasolina esposa")))
