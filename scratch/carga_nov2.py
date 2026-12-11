from datetime import date
from openpyxl import load_workbook
p = "hogar/Presupuesto Hogar.xlsx"
wb = load_workbook(p)
tipos = {r[1]: r[0] for r in wb["Categorias"].iter_rows(min_row=2, values_only=True) if r[1]}
ws = wb["Movimientos"]
rows = [("Gasolina",419.63,"por confirmar"),("Mercado",37.40,"por confirmar (37,40)"),("Otro",34.80,"hormiga, por confirmar")]
r = next(i for i in range(2, 5002) if ws.cell(i,1).value is None)
for cat,m,n in rows:
    ws.cell(r,1,date(2026,11,19)); ws.cell(r,2,tipos[cat]); ws.cell(r,3,cat); ws.cell(r,4,n); ws.cell(r,5,m); r+=1
wb.save(p)
t={}
for row in ws.iter_rows(min_row=2,values_only=True):
    if row[0]: t[row[1]]=round(t.get(row[1],0)+row[4],2)
print(t)
