from openpyxl import load_workbook
p="hogar/Presupuesto Hogar.xlsx"
wb=load_workbook(p); rp=wb["Reporte"]
f=lambda a:f'SUMIFS(Movimientos!$E:$E,Movimientos!$C:$C,{a},Movimientos!$A:$A,">="&$B$2,Movimientos!$A:$A,"<"&EDATE($B$2,1))'
rp["A9"]="Spark (neto de retencion)"; rp["A10"]="DoorDash / Instacart (neto de retencion)"
rp["C9"]="="+f('"Spark"')+"*(1-$C$52)"
rp["C10"]="="+f('"DoorDash / Instacart"')+"*(1-$C$52)"
rp["B9"]='=SUMIFS(Categorias!$C:$C,Categorias!$B:$B,"Spark")'
rp["B10"]='=SUMIFS(Categorias!$C:$C,Categorias!$B:$B,"DoorDash / Instacart")'
rp["A51"]="RETENCION DE IMPUESTOS (Spark + Instacart)"
rp["A53"]="Spark + Instacart bruto"; rp["C53"]="="+f('"Spark"')+"+"+f('"DoorDash / Instacart"')
rp["A55"]="Spark + Instacart neto (ya en Ingresos)"
rp["A56"]="QUEDO real (ingresos ya netos de retencion)"; rp["C56"]="=C49"
wb.save(p)
# Movimientos totals check
ws=wb["Movimientos"]; s=0;i=0;g=0;h=0
for r in ws.iter_rows(min_row=2,values_only=True):
    if not r[0]: continue
    if r[2] in("Spark","DoorDash / Instacart"): s+=r[4]
    elif r[1]=="Ingreso": i+=r[4]
    elif r[1]=="Gasto fijo": g+=r[4]
    else: h+=r[4]
net=s*.85
print(round(s,2),round(s*.15,2),round(net,2),round(i+net,2),round(g+h,2),round(i+net-g-h,2))
