from openpyxl import load_workbook
p="hogar/Presupuesto Hogar.xlsx"
wb=load_workbook(p); ws=wb["Movimientos"]
last=max(i for i in range(2,5002) if ws.cell(i,1).value is not None)
for i in range(2,last+1):
    d=ws.cell(i,1).value
    if d is None or d.day!=21: continue
    c,m=ws.cell(i,3).value,ws.cell(i,5).value
    if c=="Mercado" and m==47: ws.cell(i,2,"Hormiga"); ws.cell(i,3,"Comidas fuera"); ws.cell(i,4,"Panda Express")
    elif c=="Imprevistos" and m==100: ws.cell(i,5,111); ws.cell(i,4,"gastos varios, parte de 511")
    elif c=="Mercado" and m==11 and i==last:
        for col in range(1,6): ws.cell(i,col).value=None
wb.save(p)
t={}
for row in ws.iter_rows(min_row=2,values_only=True):
    if row[0]: t[row[2]]=round(t.get(row[2],0)+row[4],2)
print(t)
tt={}
for row in ws.iter_rows(min_row=2,values_only=True):
    if row[0]: tt[row[1]]=round(tt.get(row[1],0)+row[4],2)
print(tt)
