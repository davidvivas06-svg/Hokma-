import openpyxl
wb=openpyxl.load_workbook('hogar/Presupuesto Hogar.xlsx')
ws=wb['Reporte']
print(ws['C9'].value); print(ws['C52'].value, ws['A52'].value)
for r in ws.iter_rows(min_row=31,max_row=50):
    for c in r[:3]:
        if c.value is not None and c.column==1 or (c.column==3 and r[0].value and ('TOTAL' in str(r[0].value) or 'QUEDA' in str(r[0].value).upper())): print(c.coordinate,str(c.value)[:150])
t={}
for r in wb['Movimientos'].iter_rows(min_row=2,values_only=True):
    if r[0] and r[0].year==2026 and r[0].month==12:
        m=r[4]*(0.85 if r[2] in('Spark','DoorDash / Instacart') else 1)
        t[r[1]]=t.get(r[1],0)+m
print(t, t.get('Ingreso',0)-t.get('Gasto fijo',0)-t.get('Hormiga',0))
