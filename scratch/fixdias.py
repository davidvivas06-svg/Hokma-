from openpyxl import load_workbook
p="hogar/Presupuesto Hogar.xlsx"
wb=load_workbook(p); sm=wb["Spark Semanal"]
sm["I1"]="Dias trabajo de la manana"
for r in range(2,11): sm[f"I{r}"]=None
sm["I5"]=3
sm["A15"]="Millas personales por dia del trabajo de la manana (casa al trabajo)"
sm["A16"]="Columna I: dias que fuiste al trabajo de la manana esa semana. Lo escribe Hokma cuando DAVID lo dice. No depende de los dias de Spark."
wb.save(p)
for r in range(2,11):
    print([c.value for c in sm[r]][0], sm.cell(r,9).value)
print(sm["A5"].value)
