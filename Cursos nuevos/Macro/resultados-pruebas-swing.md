# Pruebas de swing sobre NQ diario (2011-10-17 a 2026-12-11, 3812 dias)
Retornos hacia adelante en dias CALENDARIO BURSATIL (5 y 10 dias). Las senales seguidas se solapan: el n real de episodios independientes es menor. Sin comisiones ni deslizamiento.

Base 5 dias (todos los dias): n=3807, sube 59.9%, media +0.36%
Base 5 dias con precio sobre SMA200: n=3193, sube 60.2%, media +0.33%
Base 5 dias con precio bajo SMA200: n=614, sube 58.3%, media +0.51%
Base 10 dias (todos los dias): n=3802, sube 62.6%, media +0.71%
Base 10 dias con precio sobre SMA200: n=3193, sube 62.6%, media +0.64%
Base 10 dias con precio bajo SMA200: n=609, sube 62.6%, media +1.10%

## A. Regla de dias de Yose: N cierres seguidos a la baja (con y sin tendencia alcista)
- 2+ dias bajistas, sobre SMA200, a 5 dias: n=551, sube 61.9%, media +0.56%
- 2+ dias bajistas, sobre SMA200, a 10 dias: n=551, sube 61.2%, media +0.67%
- 2+ dias bajistas, bajo SMA200, a 5 dias: n=173, sube 57.8%, media +0.60%
- 2+ dias bajistas, bajo SMA200, a 10 dias: n=173, sube 59.5%, media +1.52%
- 3+ dias bajistas, sobre SMA200, a 5 dias: n=212, sube 63.7%, media +0.70%
- 3+ dias bajistas, sobre SMA200, a 10 dias: n=212, sube 58.5%, media +0.63%
- 3+ dias bajistas, bajo SMA200, a 5 dias: n=87, sube 55.2%, media +0.45%
- 3+ dias bajistas, bajo SMA200, a 10 dias: n=87, sube 60.9%, media +1.70%
- 4+ dias bajistas, sobre SMA200, a 5 dias: n=94, sube 61.7%, media +0.65%
- 4+ dias bajistas, sobre SMA200, a 10 dias: n=94, sube 55.3%, media +0.22%
- 4+ dias bajistas, bajo SMA200, a 5 dias: n=42, sube 61.9%, media +1.23%
- 4+ dias bajistas, bajo SMA200, a 10 dias: n=42, sube 64.3%, media +2.32%
- 5+ dias bajistas, sobre SMA200, a 5 dias: n=42, sube 69.0%, media +1.33%
- 5+ dias bajistas, sobre SMA200, a 10 dias: n=42, sube 57.1%, media +0.28%
- 5+ dias bajistas, bajo SMA200, a 5 dias: n=20, sube 65.0%, media +2.31%
- 5+ dias bajistas, bajo SMA200, a 10 dias: n=20, sube 75.0%, media +3.37%

Dias seguidos al alza (Yose: no comprar fuerte tras 3 a 5):
- 3+ dias alcistas, a 5 dias: n=657, sube 61.8%, media +0.31%
- 5+ dias alcistas, a 5 dias: n=218, sube 66.5%, media +0.62%
- 7+ dias alcistas, a 5 dias: n=80, sube 70.0%, media +0.89%

## B. Descuento de Fabricio: retroceso del ultimo impulso (0 = en el maximo, 1 = en el minimo del impulso)
- retroceso 0.00-0.25, sobre SMA200, a 5 dias: n=1338, sube 60.5%, media +0.33%
- retroceso 0.00-0.25, sobre SMA200, a 10 dias: n=1338, sube 60.7%, media +0.60%
- retroceso 0.25-0.50, sobre SMA200, a 5 dias: n=613, sube 61.3%, media +0.40%
- retroceso 0.25-0.50, sobre SMA200, a 10 dias: n=613, sube 61.0%, media +0.57%
- retroceso 0.50-0.70, sobre SMA200, a 5 dias: n=166, sube 60.2%, media +0.49%
- retroceso 0.50-0.70, sobre SMA200, a 10 dias: n=166, sube 72.3%, media +1.28%
- retroceso 0.70-1.00, sobre SMA200, a 5 dias: n=132, sube 62.9%, media +0.78%
- retroceso 0.70-1.00, sobre SMA200, a 10 dias: n=132, sube 68.2%, media +1.27%
- retroceso 0.00-0.25, bajo SMA200, a 5 dias: n=80, sube 70.0%, media +0.67%
- retroceso 0.00-0.25, bajo SMA200, a 10 dias: n=80, sube 70.0%, media +1.26%
- retroceso 0.25-0.50, bajo SMA200, a 5 dias: n=95, sube 50.5%, media +0.01%
- retroceso 0.25-0.50, bajo SMA200, a 10 dias: n=94, sube 70.2%, media +1.23%
- retroceso 0.50-0.70, bajo SMA200, a 5 dias: n=80, sube 53.8%, media +0.24%
- retroceso 0.50-0.70, bajo SMA200, a 10 dias: n=80, sube 55.0%, media +0.18%
- retroceso 0.70-1.00, bajo SMA200, a 5 dias: n=75, sube 50.7%, media -0.07%
- retroceso 0.70-1.00, bajo SMA200, a 10 dias: n=74, sube 55.4%, media +0.39%

## C. Simulacion simple (entrada al open siguiente, stop bajo el minimo de 5 dias, objetivo 2R, salida por tiempo a 10 dias, una operacion a la vez)
- CONTROL: comprar cualquier dia sobre SMA200: n=514, acierto 45%, R medio +0.09, factor de beneficio 1.18, caida maxima 15.5R, ~34 op/ano | 2011-2018 R medio +0.11 (n=260), 2019+ R medio +0.07 (n=254)
- Yose: 3+ dias bajistas, sobre SMA200: n=138, acierto 38%, R medio +0.12, factor de beneficio 1.19, caida maxima 9.0R, ~9 op/ano | 2011-2018 R medio +0.16 (n=67), 2019+ R medio +0.08 (n=71)
- Yose: 4+ dias bajistas, sobre SMA200: n=60, acierto 27%, R medio -0.19, factor de beneficio 0.74, caida maxima 10.3R, ~4 op/ano | 2011-2018 R medio -0.17 (n=29), 2019+ R medio -0.20 (n=31)
- Yose: 5+ dias bajistas, sobre SMA200: n=28, acierto 32%, R medio -0.04, factor de beneficio 0.95, caida maxima 7.0R, ~2 op/ano | 2011-2018 R medio +0.29 (n=14), 2019+ R medio -0.36 (n=14)
- 3+ dias bajistas, BAJO SMA200 (control contra tendencia): n=54, acierto 28%, R medio -0.19, factor de beneficio 0.74, caida maxima 12.1R, ~4 op/ano | 2011-2018 R medio -0.37 (n=22), 2019+ R medio -0.06 (n=32)
- Fabricio: entrar al llegar al 70% de retroceso, stop en el minimo del impulso, objetivo 1.5R, 15 dias: n=53, acierto 45%, R medio +0.11, factor de beneficio 1.20, caida maxima 5.5R, ~4 op/ano | 2011-2018 R medio +0.25 (n=16), 2019+ R medio +0.05 (n=37)
- Retroceso 50-70%, sobre SMA200, stop 5 dias, 2R: n=96, acierto 41%, R medio +0.03, factor de beneficio 1.05, caida maxima 12.6R, ~7 op/ano | 2011-2018 R medio +0.32 (n=44), 2019+ R medio -0.22 (n=52)

## D. Filtro semanal de tendencia (semana cierra sobre su media de 10 y de 40 semanas)
- sobre media 10s: n=574, NQ siguiente semana sube 58.2%, media +0.24%
- bajo media 10s: n=248, NQ siguiente semana sube 58.1%, media +0.54%
- sobre media 40s: n=655, NQ siguiente semana sube 59.5%, media +0.32%
- bajo media 40s: n=137, NQ siguiente semana sube 54.7%, media +0.47%