from datetime import date
from openpyxl import load_workbook
p="hogar/Presupuesto Hogar.xlsx"
wb=load_workbook(p); ws=wb["Movimientos"]
tipos={r[1]:r[0] for r in wb["Categorias"].iter_rows(min_row=2,values_only=True) if r[1]}
d=date(2026,11,28)
rows=[("Spark",280,"Spark bruto, semana 23-29 nov"),("DoorDash / Instacart",18.65,"Instacart, semana 23-29 nov"),
("Salario Luz",692,"salario recibido"),
("Otro",42,"Santiago, maquina de afeitar"),("Antojos / cafe",30,"Santiago, comida y cafes"),
("Mercado",30,"pollo y medicamento, por repartir"),("Internet y aplicaciones",104,"internet"),
("Internet y aplicaciones",20,"Apple, app de Claude"),("Comidas fuera",71,"Thanksgiving Lola, por confirmar"),
("Antojos / cafe",35.50,"cafes"),("Internet y aplicaciones",2.99,"App Store")]
r=next(i for i in range(2,5002) if ws.cell(i,1).value is None)
for c,m,n in rows:
    ws.cell(r,1,d); ws.cell(r,2,tipos[c]); ws.cell(r,3,c); ws.cell(r,4,n); ws.cell(r,5,m); r+=1
sp=wb["Spark Registro"]
r=next(i for i in range(2,2000) if sp.cell(i,1).value is None)
sp.cell(r,1,d); sp.cell(r,2,41525); sp.cell(r,4,"tacometro final de la semana (lun y mar)")
wb.save(p)
t={}
for row in ws.iter_rows(min_row=2,values_only=True):
    if not row[0]: continue
    k="spark" if row[2] in("Spark","DoorDash / Instacart") else row[1]
    t[k]=round(t.get(k,0)+row[4],2)
print(t)
net=t["spark"]*.85
print(round(t["spark"]*.15,2), round(t["Ingreso"]+net-t["Gasto fijo"]-t["Hormiga"],2), round(t["Ingreso"]+net,2))
