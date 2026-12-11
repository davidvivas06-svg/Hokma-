from openpyxl import load_workbook
wb=load_workbook("hogar/Presupuesto Hogar.xlsx")
for n in ["Spark Semanal"]:
    ws=wb[n]
    for row in ws.iter_rows(min_row=1,max_row=4):
        for c in row:
            if c.value is not None: print(c.coordinate,repr(c.value))
ws=wb["Movimientos"]
for r in ws.iter_rows(values_only=True):
    if r[2] in("Agua",) : print(r)
print(wb["Reporte"].conditional_formatting, wb["Reporte"].merged_cells.ranges)
ws=wb["Categorias"];print([ (c.coordinate,c.comment) for r in ws.iter_rows() for c in r if c.comment]); print(ws.column_dimensions['D'].width)
