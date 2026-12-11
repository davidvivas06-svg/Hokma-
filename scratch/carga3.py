from datetime import date
from openpyxl import load_workbook
p = "hogar/Presupuesto Hogar.xlsx"
wb = load_workbook(p); ws = wb["Movimientos"]
tipos = {r[1]: r[0] for r in wb["Categorias"].iter_rows(min_row=2, values_only=True) if r[1]}
rows = [("Corte David",30,"semana %d"%s) for s in (1,2,3)]+[("Inversion David",25,"semana %d"%s) for s in (1,2,3)]+[("Mesadas papas",795,"envios a Colombia, categoria por confirmar")]
r = next(i for i in range(2,5002) if ws.cell(i,1).value is None)
for c,m,n in rows:
    ws.cell(r,1,date(2026,11,19)); ws.cell(r,2,tipos[c]); ws.cell(r,3,c); ws.cell(r,4,n); ws.cell(r,5,m); r+=1
wb.save(p)
t={}
for row in ws.iter_rows(min_row=2,values_only=True):
    if row[0]: t[row[1]]=round(t.get(row[1],0)+row[4],2)
print(t)
