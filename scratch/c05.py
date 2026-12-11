from datetime import date
from openpyxl import load_workbook
p="hogar/Presupuesto Hogar.xlsx"
wb=load_workbook(p); ws=wb["Movimientos"]
tipos={r[1]:r[0] for r in wb["Categorias"].iter_rows(min_row=2,values_only=True) if r[1]}
d=date(2026,12,5); w=date(2026,11,30)
rows=[(d,"Salario David",1600,"trabajo de la manana"),(d,"Salario Luz",670,""),
(d,"Mercado",34,"Walmart"),(d,"Otro",20,"Santiago, Amazon, carcasa del control del carro"),
(date(2026,12,2),"Antojos / cafe",10.50,"cafes Santiago"),(date(2026,12,2),"Antojos / cafe",12.50,"helado Santiago"),
(d,"Otro",19,"Lyft esposa"),(d,"Ropa",40,"Ross, Santiago"),(d,"Otro",39.20,"boletas del coro"),
(d,"Comidas fuera",18,"McDonald's Santiago"),(d,"Gasolina",54,"por confirmar galones"),
(d,"Renta",2200,""),(d,"Seguro carro",309,""),(d,"Cuota carro",555,""),
(w,"Corte David",30,"fijo semanal, semana 30-nov"),(w,"Inversion David",25,"fijo semanal, semana 30-nov"),
(d,"Medico / farmacia",48,"colageno"),(d,"Cuota cuenta empresarial",16,"cuenta empresarial ORVI, mensual"),
(d,"Comidas fuera",49,"Jack in the Box"),(d,"Antojos / cafe",36,"Starbucks"),(d,"Antojos / cafe",6,"Starbucks")]
r=next(i for i in range(2,5002) if ws.cell(i,1).value is None)
for dt,c,m,n in rows:
    ws.cell(r,1,dt); ws.cell(r,2,tipos[c]); ws.cell(r,3,c); ws.cell(r,4,n); ws.cell(r,5,m); r+=1
sp=wb["Spark Registro"]
r=next(i for i in range(2,2000) if sp.cell(i,1).value is None)
sp.cell(r,1,date(2026,12,4)); sp.cell(r,1).number_format="dd-mmm-yy"; sp.cell(r,3,4.5); sp.cell(r,4,"viernes 5:30 pm a 10:00 pm aprox")
wb.save(p)
ing=sum(x[0] for x in [(1600,),(670,)]); 
g={};
for dt,c,m,n in rows:
    k=tipos[c]; g[k]=round(g.get(k,0)+m,2)
print(g)
# totales Dic y nov
t={}
for x in ws.iter_rows(min_row=2,values_only=True):
    if not x[0]: continue
    mes=(x[0].year,x[0].month); k=(mes, "spark" if x[2] in("Spark","DoorDash / Instacart") else x[1])
    t[k]=round(t.get(k,0)+x[4],2)
print(t)
