import openpyxl, datetime as dt
from collections import defaultdict
from openpyxl.styles import Font, PatternFill, Alignment
SRC="hogar/Presupuesto Hogar.xlsx"
wb=openpyxl.load_workbook(SRC)
cat=wb["Categorias"]; mov=wb["Movimientos"]
tipo={};pres={}
for r in cat.iter_rows(min_row=2,values_only=True):
    if r[1]: tipo[r[1]]=r[0]; pres[r[1]]=r[2] or 0
def month(a,b):
    s=defaultdict(float)
    for r in mov.iter_rows(min_row=2,values_only=True):
        if isinstance(r[0],dt.datetime) and a<=r[0]<b and r[4] is not None: s[r[2]]+=r[4]
    return s
N=month(dt.datetime(2026,11,1),dt.datetime(2026,12,1))
ret=0.15
def blk(t): return [(c,N.get(c,0),pres[c]) for c in pres if tipo[c]==t]
ing=[]
for c,v,p in blk("Ingreso"):
    net=v*(1-ret) if c in("Spark","DoorDash / Instacart") else v
    ing.append((c,v,net,p))
tot_ing=sum(x[2] for x in ing)
fij=blk("Gasto fijo"); hor=blk("Hormiga"); var=N.get("Gastos varios",0)
tf=sum(x[1] for x in fij); th=sum(x[1] for x in hor)
queda=tot_ing-tf-th
bruto=N.get("Spark",0)+N.get("DoorDash / Instacart",0)
# semana 23-nov (unica completa en odometro)
gas=N.get("Gasolina",0)
out=openpyxl.Workbook(); ws=out.active; ws.title="Cierre Noviembre 2026"
red=Font(bold=True,color="FFFFFF"); fill=PatternFill("solid",fgColor="C00000")
rows=[]
def add(*a): rows.append(a)
add("CIERRE NOVIEMBRE 2026 (1 a 30 nov) - SOLO CONSULTA, valores fijos")
add("INCOMPLETO: faltan datos, filas por confirmar")
add("Corte hecho el domingo 6-dic-2026. Calculado desde Movimientos con fecha 1 a 30 nov. No se inventa nada.")
add()
add("Concepto","Presupuesto","Real","Diferencia (Presupuesto - Real; ingresos: Real - Presupuesto)")
add("INGRESOS (Spark e Instacart netos de 15% retencion)")
for c,v,net,p in ing: add(c,p,round(net,2),round(net-p,2))
add("TOTAL INGRESOS NETOS",sum(x[3] for x in ing),round(tot_ing,2),round(tot_ing-sum(x[3] for x in ing),2))
add()
add("GASTOS FIJOS")
for c,v,p in fij: add(c,p,round(v,2),round(p-v,2))
add("TOTAL GASTOS FIJOS",sum(x[2] for x in fij),round(tf,2),round(sum(x[2] for x in fij)-tf,2))
add()
add("GASTOS HORMIGA")
for c,v,p in hor: add(c,p,round(v,2),round(p-v,2))
add("TOTAL GASTOS HORMIGA",0,round(th,2),round(-th,2))
add()
add("QUEDO (ingresos netos - fijos - hormiga)",None,round(queda,2))
add("GASTOS VARIOS (aparte, no cuentan en QUEDO)",0,round(var,2),round(-var,2))
add("QUEDO despues de gastos varios",None,round(queda-var,2))
add()
add("MAYORES DESVIACIONES CONTRA PRESUPUESTO (solo categorias con presupuesto o gasto)")
dev=[]
for c,v,net,p in ing: dev.append((c,round(net-p,2),"ingreso"))
for c,v,p in fij+hor: dev.append((c,round(p-v,2),"gasto"))
dev=[d for d in dev if d[1]!=0]; dev.sort(key=lambda d:d[1])
for c,d,t in dev[:5]: add("  peor: "+c+" ("+t+")",None,None,d)
add()
add("RETENCION (apartar)")
add("Spark + Instacart bruto",None,round(bruto,2))
add("Tasa",None,ret)
add("Retencion a apartar",None,round(bruto*ret,2))
add("Spark + Instacart neto",None,round(bruto*(1-ret),2))
add()
add("MILLAS Y GASOLINA (parcial)")
add("Gasolina cargada en noviembre (todas las filas Gasolina 1-30 nov)",None,round(gas,2))
add("Semana 23-nov: millas totales (41525 - 41403)",None,122)
add("Semana 23-nov: personales (3 dias x 5)",None,15)
add("Semana 23-nov: millas Spark/Instacart",None,107)
add("Semanas 2-nov, 9-nov, 16-nov: sin odometro, sin millas")
add("Semana 30-nov a 4-dic cruza a diciembre: no se parte, cuenta en diciembre (odometro 41560 a 41839).")
add("Odometro 41403 a 41560 (28-nov a 30-nov) queda fuera de calculo de semana.")
add()
add("FILAS POR CONFIRMAR (siguen en Movimientos tal como estan)")
add("Mercado 37,40 (19-nov, por confirmar)")
add("Mercado/hormiga 319,63 (19-nov, resto de 419,63 por repartir; cargado en Mercado)")
add("Viaje del colegio de Santi 258 (21-nov, categoria por confirmar; cargado en Imprevistos)")
add("Thanksgiving 71 (28-nov, por confirmar; cargado en Comidas fuera)")
add("Tambien marcados: Hormiga Otro 34,80 (19-nov, por confirmar); Mercado 30 pollo y medicamento (28-nov, por repartir); Gasolina 100 (19-nov, ajustado a 100).")
add()
add("SPARK: SEMANAS SIN DATOS COMPLETOS")
add("Semana 16-nov: sin odometro y sin horas (hay ingreso Spark 421,32 e Instacart 52,19).")
add("Semana 23-nov: horas incompletas (lunes sin hora de inicio; solo martes 2,67 h) y sin odometro de viernes; el final es del sabado 28-nov. Ingreso Spark 280, Instacart 18,65.")
add("Semanas 2-nov y 9-nov: sin registro. Ingreso Spark 505,28 y 721,92 cargados el 20-nov, notas semana 1 y semana 2 (sin odometro ni horas).")
add("Noviembre: datos incompletos, no se usa para rentabilidad Spark.")
add()
add("Nota: Corte David 30 e Inversion David 25 del lunes 30-nov estan fechados 30-nov y quedan dentro de noviembre, como estan cargados.")
add("Nota: los 3 Corte/Inversion de 'semana 1-3' estan fechados 19-nov (carga en bloque).")
for r in rows: ws.append(list(r))
for r in (1,2): 
    for c in ws[r]: c.font=red if r==2 else Font(bold=True,size=13); 
ws["A2"].fill=fill
ws.column_dimensions["A"].width=75
for l in "BCD": ws.column_dimensions[l].width=18
for r in ws.iter_rows():
    if r[0].value and str(r[0].value).isupper(): r[0].font=Font(bold=True)
ws.protection.sheet=True
out.save("hogar/Cierre Noviembre 2026.xlsx")
print("ing",ing);print("tot",tot_ing,"fij",tf,"hor",th,"queda",queda,"var",var,"bruto",bruto,"gas",gas)
print(dev[:5])
# --- libro principal
wb["Reporte"]["B2"]=dt.datetime(2026,12,1)
sp=wb["Spark Semanal"]
sp["T1"]="Nota"
for r in range(2,7):
    a=sp.cell(r,1).value
    if a<dt.datetime(2026,11,30): sp.cell(r,20).value="noviembre: datos incompletos, no se usa para rentabilidad"
    else: sp.cell(r,20).value=None
sp["T1"].font=Font(bold=True)
sp.column_dimensions["T"].width=55
wb.save(SRC)
