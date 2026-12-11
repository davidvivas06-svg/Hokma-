from datetime import date
from openpyxl import load_workbook
p = "hogar/Presupuesto Hogar.xlsx"
wb = load_workbook(p)
tipos = {r[1]: r[0] for r in wb["Categorias"].iter_rows(min_row=2, values_only=True) if r[1]}
ws = wb["Movimientos"]
f = date(2026, 11, 19)
rows = [("Salario David",1321,"primer pago del mes"),("Salario Luz",2035,"primer pago del mes"),
("Basuras",34.80,""),("Electricidad/Gas",211,"PG&E"),("Agua",171.77,"American Canyon")]
rows += [("Gasolina",m,"") for m in (21.89,60.39,32.24,13.93)]
rows += [("Mercado",m,"") for m in (41.96,28.59,487.87,138.40)]
rows += [("Comidas fuera",m,"comida en la TC") for m in (44.02,1.64)]
rows += [("Otro",m,"hormiga") for m in (31.74,9.14,54.96,3.14,28.87,29.91,10.40,73.35)]
r = next(i for i in range(2, 5002) if ws.cell(i,1).value is None)
tot = {}
for cat, m, n in rows:
    ws.cell(r,1,f); ws.cell(r,2,tipos[cat]); ws.cell(r,3,cat); ws.cell(r,4,n); ws.cell(r,5,m)
    tot[tipos[cat]] = tot.get(tipos[cat],0)+m; r += 1
wb.save(p)
print(len(rows), "filas", {k: round(v,2) for k,v in tot.items()})
