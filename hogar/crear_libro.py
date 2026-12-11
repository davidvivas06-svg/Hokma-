"""Crea 'Presupuesto Hogar.xlsx': Movimientos + Categorias + Reporte (formulas)."""
import sys
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

out = sys.argv[1]
ING = [("Salario David",3080),("Salario Luz",2600),("Spark",2000),("DoorDash / Instacart",0),("Otro ingreso extra",0)]
FIJ = [("Renta",2200),("Mercado",1600),("Salud Colombia y psicologia",620),("Cuota carro",555),("Mesadas papas",530),
("Credito 1",338),("Electricidad",250),("Celulares",270),("Seguro carro",215),("Credito 2",214),("Agua",200),
("Mesada Santiago",160),("Credito 3",145),("Corte David",120),("Internet y aplicaciones",106),
("Impuestos años anteriores",100),("Inversion David",100),("Apps Colombia (YouTube/Spotify)",48),("Gasolina",460),
("Lavado de carros",40),("Basuras",34.8),("Cuota cuenta empresarial",16)]
HOR = [("Comidas fuera",0),("Antojos / cafe",0),("Ropa",0),("Medico / farmacia",0),("Regalos",0),("Imprevistos",0),("Otro",0)]

H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="4B3F72")
SEC = PatternFill("solid", fgColor="E6E0F2"); B = Font(bold=True)
MON = '#,##0.00'

wb = Workbook()
# --- Categorias
cs = wb.active; cs.title = "Categorias"
cs.append(["Tipo","Categoria","Presupuesto mensual"])
for t,l in (("Ingreso",ING),("Gasto fijo",FIJ),("Hormiga",HOR)):
    for n,v in l: cs.append([t,n,v])
for c in cs[1]: c.font=H; c.fill=HF
cs.column_dimensions["A"].width=14; cs.column_dimensions["B"].width=36; cs.column_dimensions["C"].width=22
for r in range(2,cs.max_row+1): cs.cell(r,3).number_format=MON
ncat = cs.max_row

# --- Movimientos
mv = wb.create_sheet("Movimientos", 0)
mv.append(["Fecha","Tipo","Categoria","Concepto / nota","Monto"])
for c in mv[1]: c.font=H; c.fill=HF
for col,w in zip("ABCDE",(12,14,34,40,14)): mv.column_dimensions[col].width=w
mv.freeze_panes="A2"
dv1 = DataValidation(type="list", formula1='"Ingreso,Gasto fijo,Hormiga"', allow_blank=True)
dv2 = DataValidation(type="list", formula1=f"=Categorias!$B$2:$B${ncat}", allow_blank=True)
dv3 = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                     error="Solo numeros, sin letras ni coma decimal", showErrorMessage=True)
mv.add_data_validation(dv1); mv.add_data_validation(dv2); mv.add_data_validation(dv3)
dv1.add("B2:B5000"); dv2.add("C2:C5000"); dv3.add("E2:E5000")
for r in range(2,5001):
    mv.cell(r,1).number_format="yyyy-mm-dd"; mv.cell(r,5).number_format=MON

# --- Reporte
rp = wb.create_sheet("Reporte", 0)
rp["A1"] = "REPORTE MENSUAL DEL HOGAR"; rp["A1"].font = Font(bold=True, size=14)
rp["A2"] = "Mes (cambia esta fecha: primer dia del mes)"; rp["B2"] = date(2026,11,1); rp["B2"].number_format="yyyy-mm"
rp["B2"].font = B; rp["B2"].fill = PatternFill("solid", fgColor="FFF2A8")
rp["A3"] = "Diferencia = Presupuesto - Real. Positivo = bien (gastaste menos / ganaste mas). Negativo = te pasaste (o falta ingreso)."
rp["A3"].font = Font(italic=True, color="666666")
hdr = ["Concepto","Presupuesto","Real","Diferencia","% del ingreso real"]
rp.append([]); rp.append(hdr)
for c in rp[5]: c.font=H; c.fill=HF; c.alignment=Alignment(horizontal="center")
MOV="Movimientos"
def real(cat_cell):
    return (f'SUMIFS({MOV}!$E:$E,{MOV}!$C:$C,{cat_cell},{MOV}!$A:$A,">="&$B$2,{MOV}!$A:$A,"<"&EDATE($B$2,1))')
row = 6; tot = {}
for tipo,lst,label in (("Ingreso",ING,"INGRESOS"),("Gasto fijo",FIJ,"GASTOS FIJOS"),("Hormiga",HOR,"GASTOS HORMIGA")):
    rp.cell(row,1,label).font=B
    for c in range(1,6): rp.cell(row,c).fill=SEC
    row += 1; first=row
    for n,_ in lst:
        rp.cell(row,1,n)
        rp.cell(row,2,f'=SUMIFS(Categorias!$C:$C,Categorias!$B:$B,A{row})')
        rp.cell(row,3,"="+real(f"A{row}"))
        rp.cell(row,4,f"=C{row}-B{row}" if tipo=="Ingreso" else f"=B{row}-C{row}")
        row+=1
    last=row-1
    rp.cell(row,1,"TOTAL "+label).font=B
    for col in "BC": rp[f"{col}{row}"] = f"=SUM({col}{first}:{col}{last})"
    rp[f"D{row}"] = f"=C{row}-B{row}" if tipo=="Ingreso" else f"=B{row}-C{row}"
    for c in range(1,6): rp.cell(row,c).font=B
    tot[tipo]=row; row+=2
ti,tf,th = tot["Ingreso"],tot["Gasto fijo"],tot["Hormiga"]
rp.cell(row,1,"QUEDO (Ingresos - Gastos)").font=Font(bold=True,size=12)
rp[f"B{row}"]=f"=B{ti}-B{tf}-B{th}"; rp[f"C{row}"]=f"=C{ti}-C{tf}-C{th}"; rp[f"D{row}"]=f"=C{row}-B{row}"
for c in range(1,6): rp.cell(row,c).font=Font(bold=True,size=12)
quedo=row
# % del ingreso real
for r in range(7,quedo+1):
    if rp.cell(r,3).value is not None and rp.cell(r,1).value and not str(rp.cell(r,1).value).isupper():
        rp.cell(r,5,f'=IF($C${ti}=0,"",C{r}/$C${ti})'); rp.cell(r,5).number_format="0.0%"
for r in range(6,quedo+1):
    for c in (2,3,4): rp.cell(r,c).number_format=MON
rp.column_dimensions["A"].width=42
for col in "BCDE": rp.column_dimensions[col].width=18
red = PatternFill("solid", bgColor="F8C9C9", fgColor="F8C9C9")
rp.conditional_formatting.add(f"D7:D{quedo}", CellIsRule(operator="lessThan", formula=["0"], fill=red))
rp.freeze_panes="A6"
wb.save(out)
print("ok", out, "filas reporte hasta", quedo)
