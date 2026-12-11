import openpyxl
wb=openpyxl.load_workbook("hogar/Presupuesto Hogar.xlsx")
for n in wb.sheetnames:
    ws=wb[n]; print("==",n,ws.dimensions)
    for r in ws.iter_rows():
        v=[(c.coordinate,c.value) for c in r if c.value is not None]
        if v: print(v)
