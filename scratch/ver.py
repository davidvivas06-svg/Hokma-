import openpyxl,sys
wb=openpyxl.load_workbook(sys.argv[1])
for n in ['Spark Semanal','Spark Registro']:
    ws=wb[n];print(n,ws.dimensions)
    for r in ws.iter_rows():
        for c in r:
            if c.value is not None: print(c.coordinate,repr(c.value))
print(wb['Reporte']['C52'].value)
