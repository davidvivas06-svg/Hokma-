from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
p="hogar/Presupuesto Hogar.xlsx"
wb=load_workbook(p); sm=wb["Spark Semanal"]
H=Font(bold=True,color="FFFFFF"); HF=PatternFill("solid",fgColor="4B3F72")
for c,t,w in (("I","Dias trabajados",16),("J","Millas personales",18),("K","Millas Spark/Instacart",22),("L","Gasolina $ Spark/Instacart",26),("M","$ por milla Spark",18)):
    sm[c+"1"]=t; sm[c+"1"].font=H; sm[c+"1"].fill=HF; sm.column_dimensions[c].width=w
sm["A15"]="Millas personales por dia de trabajo (casa al otro trabajo)"; sm["F15"]=5
for r in range(2,11):
    sm[f"I{r}"]=f"=COUNTIFS('Spark Registro'!$A:$A,\">=\"&$A{r},'Spark Registro'!$A:$A,\"<\"&$A{r}+7,'Spark Registro'!$C:$C,\">0\")"
    sm[f"J{r}"]=f"=I{r}*$F$15"
    sm[f"K{r}"]=f'=IF(ISNUMBER(D{r}),MAX(D{r}-J{r},0),"")'
    sm[f"L{r}"]=f'=IF(AND(ISNUMBER(D{r}),D{r}>0),F{r}*K{r}/D{r},"")'
    sm[f"M{r}"]=f'=IF(AND(ISNUMBER(K{r}),K{r}>0),L{r}/K{r},"")'
    for c in "LM": sm[f"{c}{r}"].number_format='#,##0.00'
sm["A14"]="Millas Spark/Instacart = millas totales menos las personales. La gasolina se reparte en proporcion a las millas."
wb.save(p); print("ok")
