import openpyxl,datetime as dt
from collections import defaultdict
wb=openpyxl.load_workbook("hogar/Presupuesto Hogar.xlsx")
print(wb["Reporte"]["B2"].value, wb["Reporte"]["C52"].value, wb["Reporte"]["C9"].value[:60])
print(wb["Spark Semanal"]["T1"].value,[wb["Spark Semanal"].cell(r,20).value for r in range(2,9)])
mov=wb["Movimientos"]; print("filas mov",mov.max_row, sum(1 for r in mov.iter_rows(min_row=2,values_only=True) if r[0]))
tipo={r[1]:r[0] for r in wb["Categorias"].iter_rows(min_row=2,values_only=True) if r[1]}
s=defaultdict(float)
for r in mov.iter_rows(min_row=2,values_only=True):
    if isinstance(r[0],dt.datetime) and dt.datetime(2026,12,1)<=r[0]<dt.datetime(2027,1,1): s[r[2]]+=r[4]
ing=sum(v*(0.85 if c in("Spark","DoorDash / Instacart") else 1) for c,v in s.items() if tipo[c]=="Ingreso")
f=sum(v for c,v in s.items() if tipo[c]=="Gasto fijo"); h=sum(v for c,v in s.items() if tipo[c]=="Hormiga")
br=s["Spark"]+s["DoorDash / Instacart"]
print("dic ing neto",ing,"fijos",f,"hormiga",h,"queda",ing-f-h,"varios",s["Gastos varios"],"bruto",br,"ret",br*.15,"despues varios",ing-f-h-s["Gastos varios"])
print("gasolina dic",s["Gasolina"])
