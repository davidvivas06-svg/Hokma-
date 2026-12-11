import openpyxl
from datetime import datetime
wb=openpyxl.load_workbook("hogar/Presupuesto Hogar.xlsx")
cat={r[1]:r[0] for r in wb["Categorias"].iter_rows(min_row=2,values_only=True) if r[1]}
t={}
for r in wb["Movimientos"].iter_rows(min_row=2,values_only=True):
    if r[0] and datetime(2026,12,1)<=r[0]<datetime(2027,1,1):
        t[r[2]]=t.get(r[2],0)+r[4]
for k,v in t.items(): print(cat[k],k,round(v,2))
ing=t["Salario David"]+t["Salario Luz"]+t["Spark"]*.85
fij=sum(v for k,v in t.items() if cat[k]=="Gasto fijo")
hor=sum(v for k,v in t.items() if cat[k]=="Hormiga")
gv=t.get("Gastos varios",0)
print("ing",ing,"fij",fij,"hor",hor,"queda",ing-fij-hor,"gv",gv,"queda tras gv",ing-fij-hor-gv)
