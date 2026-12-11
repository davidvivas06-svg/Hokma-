import openpyxl,sys
wb=openpyxl.load_workbook("hogar/Presupuesto Hogar.xlsx")
for n in wb.sheetnames:
    ws=wb[n]
    print("==",n,ws.dimensions)
    if n=="Movimientos":
        for r in list(ws.iter_rows(min_row=1,max_row=1))+list(ws.iter_rows(min_row=80)):
            print([c.value for c in r])
    else:
        for r in ws.iter_rows():
            for c in r:
                if c.value is not None: print(c.coordinate,repr(c.value))
