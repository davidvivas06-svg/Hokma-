import sys
from openpyxl import load_workbook
wb=load_workbook(sys.argv[1])
for n in ["Categorias","Reporte"]:
    ws=wb[n];print("==",n,ws.dimensions)
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None: print(c.coordinate,repr(c.value))
ws=wb["Movimientos"];print("== Mov",ws.max_row)
for r in ws.iter_rows(min_row=1,values_only=True):
    if r[0] is not None and str(r[0])>="2026-11-25": print(r)
print(ws.data_validations.dataValidation)
print(wb.defined_names)
for s in wb: print(s.title,s.dimensions)
