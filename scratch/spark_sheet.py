from datetime import date, timedelta
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
p = "hogar/Presupuesto Hogar.xlsx"
wb = load_workbook(p)
H=Font(bold=True,color="FFFFFF"); HF=PatternFill("solid",fgColor="4B3F72")
# registro diario
sp = wb.create_sheet("Spark Registro")
sp.append(["Fecha","Odometro (millas)","Horas trabajadas","Nota"])
for c in sp[1]: c.font=H; c.fill=HF
for col,w in zip("ABCD",(12,18,18,40)): sp.column_dimensions[col].width=w
sp.freeze_panes="A2"
# resumen semanal (lunes a domingo)
sm = wb.create_sheet("Spark Semanal")
sm.append(["Semana (lunes)","Odometro lunes","Odometro sabado","Millas semana","Horas semana","Gasolina $ semana","Gasolina $ por milla","Millas por hora"])
for c in sm[1]: c.font=H; c.fill=HF
for col,w in zip("ABCDEFGH",(16,16,16,14,14,18,20,16)): sm.column_dimensions[col].width=w
d=date(2026,11,2)
for i in range(2,2+9):
    r=i
    sm.cell(r,1,d); sm.cell(r,1).number_format="dd-mmm-yy"
    rng=f'"<"&$A{r}+7'
    sm.cell(r,2,f'=IFERROR(INDEX(\'Spark Registro\'!$B:$B,MATCH($A{r},\'Spark Registro\'!$A:$A,0)),"")')
    sm.cell(r,3,f'=IFERROR(INDEX(\'Spark Registro\'!$B:$B,MATCH($A{r}+5,\'Spark Registro\'!$A:$A,0)),"")')
    sm.cell(r,4,f'=IF(AND(ISNUMBER(B{r}),ISNUMBER(C{r})),C{r}-B{r},"")')
    sm.cell(r,5,f"=SUMIFS('Spark Registro'!$C:$C,'Spark Registro'!$A:$A,\">=\"&$A{r},'Spark Registro'!$A:$A,\"<\"&$A{r}+7)")
    sm.cell(r,6,f"=SUMIFS(Movimientos!$E:$E,Movimientos!$C:$C,\"Gasolina\",Movimientos!$A:$A,\">=\"&$A{r},Movimientos!$A:$A,\"<\"&$A{r}+7)")
    sm.cell(r,7,f'=IF(AND(ISNUMBER(D{r}),D{r}>0),F{r}/D{r},"")')
    sm.cell(r,8,f'=IF(AND(ISNUMBER(D{r}),E{r}>0),D{r}/E{r},"")')
    for c in (6,7): sm.cell(r,c).number_format='#,##0.00'
    d+=timedelta(7)
sm["A12"]="Millas = odometro del sabado menos el del lunes. El sabado debe estar registrado en 'Spark Registro' (fecha del sabado)."
sm["A13"]="La gasolina sale de Movimientos, categoria Gasolina, por fecha."
wb.save(p)
print("ok")
