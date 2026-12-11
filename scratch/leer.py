import openpyxl
wb=openpyxl.load_workbook('hogar/Presupuesto Hogar.xlsx')
for r in wb['Categorias'].iter_rows(values_only=True): print(r)
print('--mov')
for r in wb['Movimientos'].iter_rows(values_only=True):
    if r and r[0] and str(r[0])>='2026-12': print(r)
