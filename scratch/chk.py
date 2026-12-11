import openpyxl,datetime as d
wb=openpyxl.load_workbook("hogar/Presupuesto Hogar.xlsx")
r=wb["Spark Registro"]
print([ (c.value,) for c in r[11]])
m=wb["Movimientos"]
g=[x for x in m.iter_rows(min_row=2,values_only=True) if x[2]=="Gasolina" and x[0] and d.datetime(2026,11,30)<=x[0]<d.datetime(2026,12,7) and "esposa" not in (x[3] or "")]
print(g, sum(x[4] for x in g))
print(wb["Spark Semanal"]["I6"].value, wb["Spark Semanal"]["F15"].value)
