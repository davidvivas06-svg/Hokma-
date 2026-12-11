// HokmaExport v1.0 - SOLO LECTURA.
// Exporta barras de NQ (CSV) y un quote (JSON) a una carpeta local para que Hokma los lea.
// No usa ninguna funcion de ordenes ni de cuentas. No usa claves ni red.
#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Text;
using System.Threading;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

namespace NinjaTrader.NinjaScript.Indicators
{
    public class HokmaExport : Indicator
    {
        private class Tf
        {
            public string Name;
            public BarsPeriodType Type;
            public int Value;
            public int Window;
            public Tf(string name, BarsPeriodType type, int value, int window)
            { Name = name; Type = type; Value = value; Window = window; }
        }

        // Indice de serie = posicion + 1 (la serie 0 es la del grafico y se ignora).
        private static readonly Tf[] Tfs = new Tf[]
        {
            new Tf("1m",  BarsPeriodType.Minute, 1,   2000),
            new Tf("5m",  BarsPeriodType.Minute, 5,   2000),
            new Tf("15m", BarsPeriodType.Minute, 15,  1500),
            new Tf("1h",  BarsPeriodType.Minute, 60,  1000),
            new Tf("4h",  BarsPeriodType.Minute, 240, 600),
            new Tf("1D",  BarsPeriodType.Day,    1,   400)
        };
        private const int DailyIdx = 6;
        private const string Version = "1.0";

        // Estado del quote (lo escribe OnMarketData, lo lee el timer).
        private readonly object quoteLock = new object();
        private double qLast = double.NaN, qBid = double.NaN, qAsk = double.NaN;
        private double qHigh = double.NaN, qLow = double.NaN, qVolume = double.NaN;
        private double priorClose = double.NaN;
        private DateTime qLastTradeUtc = DateTime.MinValue;
        private DateTime qLastEventUtc = DateTime.MinValue;

        // Escritura.
        private readonly object ioLock = new object();
        private readonly Dictionary<string, long> lastSeqByPath = new Dictionary<string, long>();
        private long writeSeq;
        private long quoteSeq;
        private Timer quoteTimer;
        private int timerBusy;
        private volatile bool stopping;
        private DateTime lastErrorLogUtc = DateTime.MinValue;

        private string symbolRoot;
        private string contractName;
        private TimeZoneInfo tz;
        private bool enabled;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "Exporta barras y quote de NQ a CSV/JSON. Solo lectura.";
                Name = "HokmaExport";
                Calculate = Calculate.OnBarClose;
                IsOverlay = true;
                DisplayInDataBox = false;
                PaintPriceMarkers = false;
                IsSuspendedWhileInactive = false;   // sigue exportando aunque la pestana no este activa
                OutputFolder = @"C:\Users\DAVID VIVAS\Hokma\data\ninja";
                TimeZoneId = "";
            }
            else if (State == State.Configure)
            {
                for (int i = 0; i < Tfs.Length; i++)
                    AddDataSeries(Tfs[i].Type, Tfs[i].Value);
            }
            else if (State == State.DataLoaded)
            {
                enabled = false;
                stopping = false;
                try
                {
                    symbolRoot = Instrument.MasterInstrument.Name;
                    contractName = Instrument.FullName;
                    if (!string.Equals(symbolRoot, "NQ", StringComparison.OrdinalIgnoreCase))
                    {
                        Print("HokmaExport: el instrumento es " + contractName + ", no NQ. Exportacion desactivada.");
                        return;
                    }
                    tz = ResolveTimeZone();
                    Directory.CreateDirectory(OutputFolder);
                    enabled = true;
                }
                catch (Exception ex)
                {
                    Print("HokmaExport: no se pudo iniciar (" + ex.Message + "). Exportacion desactivada.");
                }
            }
            else if (State == State.Realtime)
            {
                if (!enabled) return;
                // Un tick por segundo como maximo; tambien sirve de latido aunque no lleguen ticks.
                quoteTimer = new Timer(OnQuoteTimer, null, 1000, 1000);
            }
            else if (State == State.Terminated)
            {
                stopping = true;
                Timer t = quoteTimer;
                quoteTimer = null;
                if (t != null) t.Dispose();
            }
        }

        protected override void OnBarUpdate()
        {
            if (!enabled || BarsInProgress == 0) return;
            int idx = BarsInProgress;
            if (idx < 1 || idx > Tfs.Length) return;
            if (CurrentBars[idx] < 0) return;

            // Cierre de barra diaria: ese cierre es el "cierre previo" de la sesion que sigue.
            if (idx == DailyIdx)
            {
                lock (quoteLock) { priorClose = Closes[idx][0]; }
            }

            if (State == State.Realtime)
            {
                ExportSeries(idx);
            }
            else if (State == State.Historical && CurrentBars[idx] == BarsArray[idx].Count - 1)
            {
                // Ultima barra historica de esta serie: deja un archivo listo antes del primer cierre en vivo.
                ExportSeries(idx);
            }
        }

        protected override void OnMarketData(MarketDataEventArgs e)
        {
            if (!enabled) return;
            double p = e.Price;
            if (double.IsNaN(p) || p <= 0) return;
            DateTime nowUtc = DateTime.UtcNow;
            lock (quoteLock)
            {
                qLastEventUtc = nowUtc;
                switch (e.MarketDataType)
                {
                    case MarketDataType.Last:
                        qLast = p;
                        qLastTradeUtc = ToUtc(e.Time);
                        break;
                    case MarketDataType.Bid:       qBid = p; break;
                    case MarketDataType.Ask:       qAsk = p; break;
                    case MarketDataType.DailyHigh: qHigh = p; break;
                    case MarketDataType.DailyLow:  qLow = p; break;
                }
            }
            if (e.MarketDataType == MarketDataType.DailyVolume)
            {
                lock (quoteLock) { qVolume = e.Volume; }
            }
        }

        // ---------- Quote ----------

        private void OnQuoteTimer(object state)
        {
            if (stopping) return;
            if (Interlocked.Exchange(ref timerBusy, 1) == 1) return;
            try
            {
                string json = BuildQuoteJson();
                QueueWrite(Path.Combine(OutputFolder, "NQ_quote.json"), json);
            }
            catch (Exception ex)
            {
                LogError("quote: " + ex.Message);
            }
            finally
            {
                Interlocked.Exchange(ref timerBusy, 0);
            }
        }

        private string BuildQuoteJson()
        {
            double last, bid, ask, hi, lo, vol, pc;
            DateTime tradeUtc, eventUtc;
            lock (quoteLock)
            {
                last = qLast; bid = qBid; ask = qAsk; hi = qHigh; lo = qLow; vol = qVolume; pc = priorClose;
                tradeUtc = qLastTradeUtc; eventUtc = qLastEventUtc;
            }
            long seq = Interlocked.Increment(ref quoteSeq);
            var sb = new StringBuilder(512);
            sb.Append("{\n");
            sb.Append("  \"schema\": 1,\n");
            sb.Append("  \"indicator_version\": \"").Append(Version).Append("\",\n");
            sb.Append("  \"symbol\": \"").Append(Esc(symbolRoot)).Append("\",\n");
            sb.Append("  \"instrument\": \"").Append(Esc(contractName)).Append("\",\n");
            sb.Append("  \"last\": ").Append(Num(last)).Append(",\n");
            sb.Append("  \"bid\": ").Append(Num(bid)).Append(",\n");
            sb.Append("  \"ask\": ").Append(Num(ask)).Append(",\n");
            sb.Append("  \"last_trade_time_utc\": ").Append(Iso(tradeUtc)).Append(",\n");
            sb.Append("  \"last_event_utc\": ").Append(Iso(eventUtc)).Append(",\n");
            sb.Append("  \"session_high\": ").Append(Num(hi)).Append(",\n");
            sb.Append("  \"session_low\": ").Append(Num(lo)).Append(",\n");
            sb.Append("  \"session_volume\": ").Append(Num(vol)).Append(",\n");
            sb.Append("  \"prior_close\": ").Append(Num(pc)).Append(",\n");
            sb.Append("  \"bar_time_convention\": \"bar_close\",\n");
            sb.Append("  \"seq\": ").Append(seq.ToString(CultureInfo.InvariantCulture)).Append(",\n");
            sb.Append("  \"written_at_utc\": ").Append(Iso(DateTime.UtcNow)).Append("\n");
            sb.Append("}\n");
            return sb.ToString();
        }

        // ---------- Barras ----------

        // Se llama desde OnBarUpdate de la serie idx: con OnBarClose la barra [0] esta cerrada.
        private void ExportSeries(int idx)
        {
            try
            {
                Tf tf = Tfs[idx - 1];
                int total = CurrentBars[idx] + 1;
                int first = 0;

                // Si la barra mas reciente aun esta en formacion (hora de cierre en el futuro), no se exporta.
                DateTime nowInTz = TimeZoneInfo.ConvertTime(DateTime.UtcNow, tz).AddSeconds(2);
                if (Times[idx][0] > nowInTz) first = 1;

                int count = Math.Min(tf.Window, total - first);
                if (count <= 0) return;

                var sb = new StringBuilder(count * 56 + 64);
                sb.Append("time_utc_iso,open,high,low,close,volume\n");
                for (int ago = first + count - 1; ago >= first; ago--)
                {
                    sb.Append(IsoRaw(ToUtc(Times[idx][ago]))).Append(',')
                      .Append(Px(Opens[idx][ago])).Append(',')
                      .Append(Px(Highs[idx][ago])).Append(',')
                      .Append(Px(Lows[idx][ago])).Append(',')
                      .Append(Px(Closes[idx][ago])).Append(',')
                      .Append(Volumes[idx][ago].ToString("0", CultureInfo.InvariantCulture)).Append('\n');
                }
                QueueWrite(Path.Combine(OutputFolder, "NQ_" + tf.Name + ".csv"), sb.ToString());
            }
            catch (Exception ex)
            {
                LogError("barras " + Tfs[idx - 1].Name + ": " + ex.Message);
            }
        }

        // ---------- Escritura atomica ----------

        private void QueueWrite(string path, string content)
        {
            long seq = Interlocked.Increment(ref writeSeq);
            ThreadPool.QueueUserWorkItem(delegate { AtomicWrite(path, content, seq); });
        }

        private void AtomicWrite(string path, string content, long seq)
        {
            lock (ioLock)
            {
                long prev;
                if (lastSeqByPath.TryGetValue(path, out prev) && prev > seq) return; // llego tarde: ya hay uno mas nuevo
                string tmp = path + ".tmp";
                for (int attempt = 0; attempt < 3; attempt++)
                {
                    try
                    {
                        File.WriteAllText(tmp, content, new UTF8Encoding(false));
                        if (File.Exists(path)) File.Replace(tmp, path, null);
                        else File.Move(tmp, path);
                        lastSeqByPath[path] = seq;
                        return;
                    }
                    catch (Exception ex)
                    {
                        // Lector con el archivo abierto, disco lleno, permisos: se reintenta y, si no, se sigue.
                        if (attempt == 2) LogError("escritura " + Path.GetFileName(path) + ": " + ex.Message);
                        else Thread.Sleep(50);
                    }
                }
                try { if (File.Exists(tmp)) File.Delete(tmp); } catch { }
            }
        }

        private void LogError(string msg)
        {
            // Maximo un mensaje cada 30 s para no inundar la ventana de salida.
            DateTime now = DateTime.UtcNow;
            if ((now - lastErrorLogUtc).TotalSeconds < 30) return;
            lastErrorLogUtc = now;
            try { Print("HokmaExport error: " + msg); } catch { }
        }

        // ---------- Utilidades ----------

        private TimeZoneInfo ResolveTimeZone()
        {
            if (!string.IsNullOrEmpty(TimeZoneId))
            {
                try { return TimeZoneInfo.FindSystemTimeZoneById(TimeZoneId); }
                catch { Print("HokmaExport: zona horaria '" + TimeZoneId + "' no valida. Se usa la local."); }
            }
            return TimeZoneInfo.Local;
        }

        private DateTime ToUtc(DateTime t)
        {
            DateTime u = DateTime.SpecifyKind(t, DateTimeKind.Unspecified);
            try
            {
                if (tz.IsInvalidTime(u)) u = u.AddHours(1);
                return TimeZoneInfo.ConvertTimeToUtc(u, tz);
            }
            catch
            {
                return DateTime.SpecifyKind(t, DateTimeKind.Utc);
            }
        }

        private static string IsoRaw(DateTime utc)
        {
            return utc.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture);
        }

        private static string Iso(DateTime utc)
        {
            if (utc == DateTime.MinValue) return "null";
            return "\"" + utc.ToString("yyyy-MM-dd'T'HH:mm:ss.fff'Z'", CultureInfo.InvariantCulture) + "\"";
        }

        private string Px(double v)
        {
            return v.ToString("0.00####", CultureInfo.InvariantCulture);
        }

        private static string Num(double v)
        {
            if (double.IsNaN(v) || double.IsInfinity(v)) return "null";
            return v.ToString("0.00####", CultureInfo.InvariantCulture);
        }

        private static string Esc(string s)
        {
            if (s == null) return "";
            return s.Replace("\\", "\\\\").Replace("\"", "\\\"");
        }

        #region Properties
        [NinjaScriptProperty]
        [Display(Name = "Carpeta de salida", Order = 1, GroupName = "Parametros")]
        public string OutputFolder { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Zona horaria de los datos (vacio = local de Windows)", Order = 2, GroupName = "Parametros")]
        public string TimeZoneId { get; set; }
        #endregion
    }
}
