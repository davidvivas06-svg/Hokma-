import openpyxl
wb=openpyxl.load_workbook('hogar/Presupuesto Hogar.xlsx')
for r in wb['Movimientos'].iter_rows(values_only=True):
    if r[2] in ('Corte David','Inversion David') and str(r[0])>='2026-11-20': print(r)
