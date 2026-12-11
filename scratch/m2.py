import openpyxl
wb=openpyxl.load_workbook("hogar/Presupuesto Hogar.xlsx")
for n in wb.sheetnames:
    ws=wb[n]; print(n,ws.data_validations.dataValidation if ws.data_validations else None, ws.conditional_formatting, ws.tables.keys(), wb.defined_names)
ws=wb["Reporte"]
for a in("A39","A40","A47","B47","A49","C49","A51","A52","C52","A56","C56"):
    c=ws[a];print(a,c.font.b,c.fill.fgColor.rgb,c.number_format)
