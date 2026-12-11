import openpyxl
p="hogar/Presupuesto Hogar.xlsx"
wb=openpyxl.load_workbook(p); ws=wb["Spark Registro"]
assert ws["A11"].value.day==4 and ws["B11"].value is None
ws["B11"]=41839
ws["D11"]=ws["D11"].value+", tacometro al terminar"
wb.save(p)
