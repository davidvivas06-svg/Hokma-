from datetime import date
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
p = "hogar/Presupuesto Hogar.xlsx"
wb = load_workbook(p); ws = wb["Movimientos"]
r = next(i for i in range(2,5002) if ws.cell(i,1).value is None)
for k,m in enumerate((505.28,721.92),1):
    ws.cell(r,1,date(2026,11,20)); ws.cell(r,2,"Ingreso"); ws.cell(r,3,"Spark"); ws.cell(r,4,"Spark bruto, semana %d"%k); ws.cell(r,5,m); r+=1
rp = wb["Reporte"]
B=Font(bold=True); SEC=PatternFill("solid",fgColor="E6E0F2"); M='#,##0.00'
rp["A51"]="RETENCION DE IMPUESTOS SPARK"; rp["A51"].font=B
for c in "ABCDE": rp[c+"51"].fill=SEC
rp["A52"]="Tasa de retencion (cambiala aqui)"; rp["C52"]=0.15; rp["C52"].number_format="0%"
rp["A53"]="Spark bruto (real)"; rp["C53"]="=C9"
rp["A54"]="Retencion de impuestos (apartar)"; rp["C54"]="=C53*C52"; rp["A54"].font=B; rp["C54"].font=B
rp["A55"]="Spark neto despues de retencion"; rp["C55"]="=C53-C54"
rp["A56"]="QUEDO despues de apartar la retencion"; rp["C56"]="=C49-C54"; rp["A56"].font=B; rp["C56"].font=B
for c in ("C53","C54","C55","C56"): rp[c].number_format=M
wb.save(p)
g=505.28+721.92; print(g, g*.15, g-g*.15)
