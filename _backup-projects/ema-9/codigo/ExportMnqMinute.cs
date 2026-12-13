// ExportMnqMinute: exporta las velas de 1 min de MNQ por contrato trimestral a CSV (solo lectura de la base de NinjaTrader).
// NO enviado a compilar: Joel no tiene NinjaTrader aqui. Vera/DAVID: si F5 da error, copiar el mensaje a Joel.
// Uso: NinjaScript Editor > New Indicator > pegar > Compile. Abrir un grafico MNQ cualquiera (1 min), aplicar el indicador.
// Salida: C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\export\MNQ_MM-YY.csv
//   columnas: ny_time_close;open;high;low;close;volume   (hora de CIERRE de la vela, America/New_York, tal como la guarda NT8)
#region Using declarations
using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

namespace NinjaTrader.NinjaScript.Indicators
{
    public class ExportMnqMinute : Indicator
    {
        private readonly string[] contracts = {
            "06-19","09-19","12-19","03-20","06-20","09-20","12-20","03-21","06-21","09-21","12-21",
            "03-22","06-22","09-22","12-22","03-23","06-23","09-23","12-23","03-24","06-24","09-24","12-24",
            "03-25","06-25","09-25","12-25","03-26","06-26","09-26","12-26" };
        private int idx = -1;
        private string outDir = @"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\export";
        private TimeZoneInfo ny = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");
        private BarsRequest req;
        private bool started;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "ExportMnqMinute";
                Calculate = Calculate.OnBarClose;
                IsOverlay = true;
            }
            else if (State == State.Realtime && !started)
            {
                started = true;
                Directory.CreateDirectory(outDir);
                TriggerCustomEvent(o => Next(), null);
            }
            else if (State == State.Terminated && req != null)
            {
                req.Update -= OnBarsUpdate; req.Dispose(); req = null;
            }
        }

        private void OnBarsUpdate(object s, BarsUpdateEventArgs e) { }

        private void Next()
        {
            idx++;
            if (idx >= contracts.Length) { Print("ExportMnqMinute: terminado"); return; }
            string name = "MNQ " + contracts[idx];
            Instrument inst = Instrument.GetInstrument(name);
            if (inst == null) { Print("sin instrumento " + name); Next(); return; }
            if (req != null) { req.Dispose(); }
            // Rango amplio; solo trae lo que haya en la base/proveedor. No se rellena nada.
            req = new BarsRequest(inst, new DateTime(2019, 1, 1), DateTime.Now);
            req.BarsPeriod = new BarsPeriod { BarsPeriodType = BarsPeriodType.Minute, Value = 1 };
            req.TradingHours = TradingHours.Get("CME US Index Futures ETH");
            req.Request((r, code, msg) =>
            {
                if (code != ErrorCode.NoError) { Print(name + " error: " + msg); }
                else
                {
                    string file = Path.Combine(outDir, "MNQ_" + contracts[idx] + ".csv");
                    using (var w = new StreamWriter(file, false, Encoding.ASCII))
                    {
                        w.WriteLine("ny_time_close;open;high;low;close;volume");
                        for (int i = 0; i < r.Bars.Count; i++)
                        {
                            DateTime t = TimeZoneInfo.ConvertTime(r.Bars.GetTime(i), Core.Globals.GeneralOptions.TimeZoneInfo, ny);
                            w.WriteLine(string.Format(System.Globalization.CultureInfo.InvariantCulture,
                                "{0:yyyy-MM-dd HH:mm:ss};{1};{2};{3};{4};{5}", t,
                                r.Bars.GetOpen(i), r.Bars.GetHigh(i), r.Bars.GetLow(i), r.Bars.GetClose(i), r.Bars.GetVolume(i)));
                        }
                    }
                    Print(name + ": " + r.Bars.Count + " barras");
                }
                TriggerCustomEvent(o => Next(), null);
            });
        }
    }
}
