from openpyxl import load_workbook
p = "hogar/Presupuesto Hogar.xlsx"
wb = load_workbook(p)
n=0
for sh,col in (("Categorias",2),("Reporte",1),("Movimientos",3)):
    ws=wb[sh]
    for r in range(1,ws.max_row+1):
        if ws.cell(r,col).value=="Mesadas papas": ws.cell(r,col).value="Envios a papa"; n+=1
ws=wb["Movimientos"]
for r in range(2,5002):
    if ws.cell(r,5).value==795: ws.cell(r,4).value="envios acumulados 3 semanas (promedio 265/sem)"
wb.save(p); print(n)
