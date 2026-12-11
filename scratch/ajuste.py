from datetime import date
from openpyxl import load_workbook
p = "hogar/Presupuesto Hogar.xlsx"
wb = load_workbook(p); ws = wb["Movimientos"]
for i in range(2,5002):
    if ws.cell(i,1).value is None: break
    if ws.cell(i,5).value == 419.63:
        ws.cell(i,5).value = 100; ws.cell(i,4).value = "ajustado a 100"
        new = i
r = i
ws.cell(r,1,date(2026,11,19)); ws.cell(r,2,"Gasto fijo"); ws.cell(r,3,"Mercado")
ws.cell(r,4,"resto de 419,63: por repartir mercado/hormiga"); ws.cell(r,5,319.63)
wb.save(p)
t={}
for row in ws.iter_rows(min_row=2,values_only=True):
    if row[0]: t[row[2]]=round(t.get(row[2],0)+row[4],2)
print(t)
