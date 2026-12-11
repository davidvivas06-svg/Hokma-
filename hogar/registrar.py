"""Uso: registrar.py LIBRO.xlsx FECHA(YYYY-MM-DD) CATEGORIA MONTO [NOTA]
El tipo se toma de la hoja Categorias. Rechaza categorias desconocidas y montos no numericos."""
import sys
from datetime import date
from openpyxl import load_workbook

path, f, cat, monto = sys.argv[1:5]
nota = sys.argv[5] if len(sys.argv) > 5 else ""
monto = float(monto.replace(",", "."))
wb = load_workbook(path)
tipos = {r[1]: r[0] for r in wb["Categorias"].iter_rows(min_row=2, values_only=True) if r[1]}
if cat not in tipos:
    sys.exit("Categoria desconocida: %s\nValidas: %s" % (cat, "; ".join(tipos)))
ws = wb["Movimientos"]
r = next(i for i in range(2, 5002) if ws.cell(i, 1).value is None)
ws.cell(r, 1, date.fromisoformat(f))
ws.cell(r, 2, tipos[cat])
ws.cell(r, 3, cat)
ws.cell(r, 4, nota)
ws.cell(r, 5, monto)
wb.save(path)
print("fila", r, tipos[cat], cat, monto)
