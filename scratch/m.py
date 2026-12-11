import openpyxl
wb=openpyxl.load_workbook("hogar/Presupuesto Hogar.xlsx")
ws=wb["Movimientos"]
for r in ws.iter_rows(min_row=1):
    v=[c.value for c in r]
    if any(x is not None for x in v) and (r[0].row<3 or r[0].row>=60 or v[2] in("Cuota carro","Seguro carro","Gasolina")): print(r[0].row,v)
ws=wb["Spark Semanal"]
for r in ws.iter_rows(min_row=14):
    for c in r:
        if c.value is not None: print(c.coordinate,repr(c.value))
