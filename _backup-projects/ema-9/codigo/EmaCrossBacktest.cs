// EmaCrossBacktest - Etapa 1 del backtest EMA 9 contra EMA 20 (MNQ, barras de 1/2/5 min).
// Spec: specs/backtest-ema/spec.md (R4 a R15). Solo backtest en Strategy Analyzer: no conectar a cuenta real.
// NO COMPILADO NI EJECUTADO por su autor (Joel no tiene NinjaTrader). Vera debe verificar los puntos [SUPUESTO].
#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
	public enum EmaCrossBacktestMode
	{
		EmaCross,
		RandomEntry
	}

	public class EmaCrossBacktest : Strategy
	{
		// Medios dias de MNQ 2019-05-27 a 2026-11-27: 66 fechas con su hora REAL de cierre NY (51 a 13:00, 15 a 13:15).
		// Fuente: resultados/backtest-ema/early-close-days.csv (tarea 215, detectados en los datos). El plano sale de
		// cierre - FlatMinutesBeforeClose: 12:00 en los de 13:00 y 12:15 en los de 13:15 (spec R10c).
		// Un medio dia posterior a 2026-11-27 (p. ej. 2026-12-24) no esta aqui: agregarlo en el parametro "Medios dias".
		private const string DefaultEarlyCloseDays =
			"2019-05-27=13:00;2019-07-03=13:15;2019-07-04=13:00;2019-09-02=13:00;2019-11-28=13:00;2019-11-29=13:15;2019-12-24=13:15;2020-01-20=13:00;2020-02-17=13:00;2020-05-25=13:00;2020-07-03=13:00;2020-09-07=13:00;2020-11-26=13:00;2020-11-27=13:15;2020-12-24=13:15;"
			+ "2021-01-18=13:00;2021-02-15=13:00;2021-05-31=13:00;2021-07-05=13:00;2021-09-06=13:00;2021-11-25=13:00;2021-11-26=13:15;2022-01-17=13:00;2022-02-21=13:00;2022-05-30=13:00;2022-06-20=13:00;2022-07-04=13:00;2022-09-05=13:00;2022-11-24=13:00;2022-11-25=13:15;"
			+ "2023-01-16=13:00;2023-02-20=13:00;2023-05-29=13:00;2023-06-19=13:00;2023-07-03=13:15;2023-07-04=13:00;2023-09-04=13:00;2023-11-23=13:00;2023-11-24=13:15;2024-01-15=13:00;2024-02-19=13:00;2024-05-27=13:00;2024-06-19=13:00;2024-07-03=13:15;2024-07-04=13:00;"
			+ "2024-09-02=13:00;2024-11-28=13:00;2024-11-29=13:15;2024-12-24=13:15;2025-01-20=13:00;2025-02-17=13:00;2025-05-26=13:00;2025-06-19=13:00;2025-07-03=13:15;2025-07-04=13:00;2025-09-01=13:00;2025-11-27=13:00;2025-11-28=13:15;"
			+ "2026-01-19=13:00;2026-02-16=13:00;2026-05-25=13:00;2026-06-19=13:00;2026-07-03=13:00;2026-09-07=13:00;2026-11-26=13:00;2026-11-27=13:15";

		#region Tipos internos
		private class TradeRec
		{
			public int Id;
			public int Dir;                 // +1 largo, -1 corto
			public DateTime SignalOpenNY;   // apertura de la barra de senal
			public DateTime EntryOpenNY;    // apertura de la barra de entrada
			public DateTime TradingDate;    // fecha NY de la barra de entrada
			public double EntryPrice;
			public double StopPrice;
			public string SwingTimeNY;
			public int SwingAgeBars;
			public double Mae;              // puntos, >= 0
			public double Mfe;              // puntos, >= 0
			public string Flags = "";
			public int EntryBarIndex;
		}

		private class Fill
		{
			public bool IsOpen;
			public int Dir;                 // direccion de la posicion abierta o cerrada
			public double Price;
			public bool IsStopOrder;
		}
		#endregion

		#region Estado
		private bool disabled;
		private bool initialized;
		private TimeZoneInfo tzPlat;
		private TimeZoneInfo tzNy;
		private int tfMin;
		private EMA ema;

		private TimeSpan sessStart;
		private TimeSpan sessEntryEnd;      // EntryEndTime: hora NY (exclusiva) hasta la que puede abrir la barra de entrada
		private TimeSpan sessFlat;          // ForceFlatTime: plano en la primera barra que abre a esta hora o despues
		private Dictionary<DateTime, TimeSpan> earlyClose = new Dictionary<DateTime, TimeSpan>();
		private double? commissionPerSide;
		private DateTime? oosStart;

		private int sideState;              // 0 desconocido, +1 encima, -1 debajo
		private double swLow, swHigh;
		private int swLowBar = -1, swHighBar = -1;
		private string swLowTime = "", swHighTime = "";

		private TradeRec pend;              // senal enviada, entrada aun no llenada
		private TradeRec cur;               // operacion abierta
		private int myNet;                  // posicion neta que llevo yo, por ejecuciones
		private string pendingExitReason;
		private List<Fill> fills = new List<Fill>();
		private int nextId = 1;

		private bool hasPrev;
		private DateTime lastNextOpenNY;

		private Random rng;                 // solo en modo RandomEntry; semilla fija = corrida reproducible

		private StringBuilder tradesSb = new StringBuilder();
		private StringBuilder skippedSb = new StringBuilder();

		// contadores para el Print final
		private int cntTrades, cntSkippedNoStop, cntOutOfWindow, cntTzErrors, cntAnomalies, cntGapEntries, cntEntryBarStopMissed;
		#endregion

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Backtest EMA contra EMA: cruce, stop por swing, CSV. Etapa 1.";
				Name = "EmaCrossBacktest";
				Calculate = Calculate.OnBarClose;
				EntriesPerDirection = 1;
				EntryHandling = EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy = false;   // el plano a ForceFlatTime (NY) lo hace esta estrategia
				ExitOnSessionCloseSeconds = 30;
				IsFillLimitOnTouch = false;
				MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution = OrderFillResolution.Standard;
				StartBehavior = StartBehavior.WaitUntilFlat;
				TimeInForce = TimeInForce.Gtc;
				TraceOrders = false;
				RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling = StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade = 0;
				IsInstantiatedOnEachOptimizationIteration = true;

				Mode = EmaCrossBacktestMode.EmaCross;
				EmaPeriod = 9;
				Seed = 1;
				EntryProbPerBar = 0.0;   // sin valor por defecto util: se calibra por timeframe (R12) y RandomEntry no corre con 0
				WarmupBars = 200;
				SwingStrength = 3;
				StopBufferTicks = 0;
				Contracts = 1;
				SessionStartNY = "09:30";
				EntryEndTime = "13:30";   // base provisional 4 h; variante "14:30" (spec decision 5)
				ForceFlatTime = "15:00";
				FlatMinutesBeforeClose = 60;   // solo para medios dias listados: plano = cierre - este margen
				EarlyCloseDays = DefaultEarlyCloseDays;   // 66 medios dias con hora real de cierre; vaciar el campo = sin medios dias
				MaxGapMinutes = 4;   // hueco = minutos sin barra; 5 o mas seguidos es el criterio de hueco real de la auditoria (tarea 215)
				PlatformTimeZoneId = "";
				TickSizeParam = 0.25;
				PointValueUSD = 2.0;
				SlippageTicks = 1;
				CommissionPerSideUSD = "";
				OutputFolder = @"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema";
				SplitJsonPath = @"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\split.json";
				OosStartDate = "";
				OverwriteExisting = true;
			}
			else if (State == State.DataLoaded)
			{
				Init();
				if (!disabled && Mode == EmaCrossBacktestMode.EmaCross)
					ema = EMA(EmaPeriod);
			}
			else if (State == State.Terminated)
			{
				if (initialized)
					FlushCsv();
			}
		}

		#region Inicializacion
		private void Init()
		{
			initialized = true;
			string err = null;

			if (BarsPeriod.BarsPeriodType != BarsPeriodType.Minute)
				err = "BarsPeriodType debe ser Minute.";
			tfMin = BarsPeriod.Value;

			if (err == null && Math.Abs(Instrument.MasterInstrument.TickSize - TickSizeParam) > 1e-9)
				err = "TickSize del instrumento (" + Instrument.MasterInstrument.TickSize.ToString(CultureInfo.InvariantCulture)
					+ ") distinto de TickSizeParam (" + TickSizeParam.ToString(CultureInfo.InvariantCulture) + ").";

			if (err == null)
			{
				try
				{
					tzPlat = string.IsNullOrWhiteSpace(PlatformTimeZoneId)
						? NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo    // [SUPUESTO] propiedad existe en NT8
						: TimeZoneInfo.FindSystemTimeZoneById(PlatformTimeZoneId);
				}
				catch (Exception ex) { err = "Zona de la plataforma: " + ex.Message; }
			}
			if (err == null)
			{
				tzNy = FindNy();
				if (tzNy == null) err = "No se encontro la zona America/New_York ni 'Eastern Standard Time'.";
			}
			if (err == null)
			{
				try
				{
					sessStart = TimeSpan.ParseExact(SessionStartNY, "hh\\:mm", CultureInfo.InvariantCulture);
					sessEntryEnd = TimeSpan.ParseExact(EntryEndTime, "hh\\:mm", CultureInfo.InvariantCulture);
					sessFlat = TimeSpan.ParseExact(ForceFlatTime, "hh\\:mm", CultureInfo.InvariantCulture);
				}
				catch (Exception) { err = "SessionStartNY / EntryEndTime / ForceFlatTime deben ser HH:mm."; }
			}
			if (err == null && !(sessStart < sessEntryEnd && sessEntryEnd <= sessFlat))
				err = "Se exige SessionStartNY < EntryEndTime <= ForceFlatTime.";
			if (err == null && !ParseEarlyClose(out err)) { }
			if (err == null && !string.IsNullOrWhiteSpace(CommissionPerSideUSD))
			{
				double c;
				if (double.TryParse(CommissionPerSideUSD.Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out c) && c >= 0)
					commissionPerSide = c;
				else
					err = "CommissionPerSideUSD no es un numero (usar punto decimal) ni esta en blanco.";
			}
			if (err == null) LoadSplit(out err);
			if (err == null && Mode == EmaCrossBacktestMode.RandomEntry)
			{
				if (!(EntryProbPerBar > 0.0 && EntryProbPerBar <= 1.0))
					err = "RandomEntry necesita EntryProbPerBar entre 0 (excluido) y 1.";
				else
					rng = new Random(Seed);
			}

			if (err != null)
			{
				disabled = true;
				Print("EmaCrossBacktest DESACTIVADA: " + err);
				return;
			}

			tradesSb.AppendLine(string.Join(",", new string[] {
				"id","mode","ema_period","timeframe","seed","direction","signal_time_ny","entry_time_ny","entry_price",
				"stop_price","swing_time_ny","swing_age_bars","stop_distance_pts","exit_time_ny","exit_price","exit_reason",
				"gross_pts","slippage_usd","commission_usd","net_usd","mae_pts","mfe_pts","trading_date","segment",
				"contracts","commission_included","flags" }));
			skippedSb.AppendLine("signal_time_ny,direction,reason,detail");
			Print("EmaCrossBacktest: modo=" + ModeName() + ", zona plataforma=" + tzPlat.Id + ", NY=" + tzNy.Id + ", tf=" + tfMin + " min, " + FileTag());
		}

		private string ModeName() { return Mode == EmaCrossBacktestMode.RandomEntry ? "RandomEntry" : "EmaCross"; }
		private string EmaCol() { return Mode == EmaCrossBacktestMode.EmaCross ? EmaPeriod.ToString(CultureInfo.InvariantCulture) : ""; }
		private string SeedCol() { return Mode == EmaCrossBacktestMode.RandomEntry ? Seed.ToString(CultureInfo.InvariantCulture) : ""; }
		// Un archivo por corrida y por semilla: el optimizador de NT8 corre iteraciones en paralelo y un archivo compartido se corromperia.
		private string FileTag()
		{
			string tf = tfMin.ToString(CultureInfo.InvariantCulture);
			return Mode == EmaCrossBacktestMode.RandomEntry
				? "Random_" + tf + "_seed" + Seed.ToString(CultureInfo.InvariantCulture)
				: "EmaCross_" + EmaPeriod.ToString(CultureInfo.InvariantCulture) + "_" + tf;
		}

		private static TimeZoneInfo FindNy()
		{
			string[] ids = new string[] { "America/New_York", "Eastern Standard Time" };
			foreach (string id in ids)
			{
				try { return TimeZoneInfo.FindSystemTimeZoneById(id); }
				catch (Exception) { }
			}
			return null;
		}

		// Formato: "2025-11-28=13:15;2025-12-24=13:15" (hora NY REAL de cierre de la sesion anticipada). El defecto es DefaultEarlyCloseDays (datos de la tarea 215).
		private bool ParseEarlyClose(out string err)
		{
			err = null;
			if (string.IsNullOrWhiteSpace(EarlyCloseDays)) return true;
			foreach (string part in EarlyCloseDays.Split(new char[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
			{
				string[] kv = part.Trim().Split('=');
				DateTime d; TimeSpan t;
				if (kv.Length != 2
					|| !DateTime.TryParseExact(kv[0].Trim(), "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out d)
					|| !TimeSpan.TryParseExact(kv[1].Trim(), "hh\\:mm", CultureInfo.InvariantCulture, out t))
				{
					err = "EarlyCloseDays mal formado cerca de '" + part + "'. Formato: yyyy-MM-dd=HH:mm;...";
					return false;
				}
				if (!(t - TimeSpan.FromMinutes(FlatMinutesBeforeClose) > sessStart))
				{
					err = "Medio dia " + kv[0].Trim() + ": cierre menos margen cae antes del inicio de la ventana.";
					return false;
				}
				earlyClose[d.Date] = t;
			}
			return true;
		}

		// Fecha de la primera sesion OOS (fecha NY de la barra de entrada). Prioridad: OosStartDate; si no, split.json.
		// Formato esperado de split.json: {"1": {"oos_start": "yyyy-MM-dd"}, "2": {...}, "5": {...}}  [SUPUESTO: la tarea 215 debe escribirlo asi]
		private void LoadSplit(out string err)
		{
			err = null;
			string text = null;
			if (!string.IsNullOrWhiteSpace(OosStartDate)) text = OosStartDate.Trim();
			else if (!string.IsNullOrWhiteSpace(SplitJsonPath) && File.Exists(SplitJsonPath))
			{
				try
				{
					string json = File.ReadAllText(SplitJsonPath);
					Match m = Regex.Match(json, "\"" + tfMin.ToString(CultureInfo.InvariantCulture) + "\"\\s*:\\s*\\{[^{}]*?\"oos_start\"\\s*:\\s*\"(\\d{4}-\\d{2}-\\d{2})\"");
					if (m.Success) text = m.Groups[1].Value;
					else Print("split.json no tiene oos_start para el timeframe " + tfMin + ": segmento = SIN_SPLIT.");
				}
				catch (Exception ex) { Print("No se pudo leer split.json: " + ex.Message + ". Segmento = SIN_SPLIT."); }
			}
			else Print("No hay OosStartDate ni split.json: segmento = SIN_SPLIT.");

			if (text != null)
			{
				DateTime d;
				if (DateTime.TryParseExact(text, "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out d)) oosStart = d.Date;
				else err = "Fecha OOS invalida: '" + text + "' (usar yyyy-MM-dd).";
			}
		}
		#endregion

		#region Hora
		private DateTime ToNY(DateTime platformTime)
		{
			try
			{
				DateTime t = DateTime.SpecifyKind(platformTime, DateTimeKind.Unspecified);
				return TimeZoneInfo.ConvertTime(t, tzPlat, tzNy);
			}
			catch (Exception)
			{
				cntTzErrors++;
				return DateTime.MinValue;   // fuera de ventana
			}
		}

		// Las marcas de tiempo de barra de NT8 son el CIERRE de la barra [SUPUESTO]; apertura = cierre - timeframe.
		private DateTime OpenNY(int barsAgo)
		{
			return ToNY(Time[barsAgo].AddMinutes(-tfMin));
		}

		// Hora NY de plano del dia: ForceFlatTime, o en un medio dia listado (cierre - margen, ej. 13:00 - 60 min = 12:00).
		private TimeSpan FlatTimeFor(DateTime nyDate)
		{
			TimeSpan close;
			if (earlyClose.TryGetValue(nyDate.Date, out close))
				return close - TimeSpan.FromMinutes(FlatMinutesBeforeClose);
			return sessFlat;
		}

		// Fin de entradas del dia: EntryEndTime, pero nunca despues del plano (en un medio dia manda el plano).
		private TimeSpan EntryEndFor(DateTime nyDate)
		{
			TimeSpan flat = FlatTimeFor(nyDate);
			return sessEntryEnd < flat ? sessEntryEnd : flat;
		}
		#endregion

		#region Swing
		// Barra k = CurrentBar - S es swing si es estrictamente mejor que las S anteriores y las S posteriores.
		// Se evalua al cierre de k+S, asi que nunca usa datos futuros. Se ubica en k.
		private void UpdateSwings()
		{
			int S = SwingStrength;
			if (CurrentBar < 2 * S) return;
			double lo = Low[S], hi = High[S];
			bool isLow = true, isHigh = true;
			for (int i = 1; i <= S; i++)
			{
				if (!(lo < Low[S + i]) || !(lo < Low[S - i])) isLow = false;
				if (!(hi > High[S + i]) || !(hi > High[S - i])) isHigh = false;
			}
			if (isLow) { swLow = lo; swLowBar = CurrentBar - S; swLowTime = Fmt(OpenNY(S)); }
			if (isHigh) { swHigh = hi; swHighBar = CurrentBar - S; swHighTime = Fmt(OpenNY(S)); }
		}

		private bool BuildStop(int dir, out double stopPx, out int age, out string swTime, out string why)
		{
			stopPx = 0; age = 0; swTime = ""; why = "";
			double buf = StopBufferTicks * TickSizeParam;
			if (dir > 0)
			{
				if (swLowBar < 0) { why = "NO_SWING"; return false; }
				stopPx = Instrument.MasterInstrument.RoundToTickSize(swLow - buf);
				age = CurrentBar - swLowBar; swTime = swLowTime;
				if (!(stopPx < Close[0])) { why = "STOP_NOT_PROTECTIVE"; return false; }
			}
			else
			{
				if (swHighBar < 0) { why = "NO_SWING"; return false; }
				stopPx = Instrument.MasterInstrument.RoundToTickSize(swHigh + buf);
				age = CurrentBar - swHighBar; swTime = swHighTime;
				if (!(stopPx > Close[0])) { why = "STOP_NOT_PROTECTIVE"; return false; }
			}
			return true;
		}
		#endregion

		protected override void OnBarUpdate()
		{
			if (disabled || BarsInProgress != 0) return;

			DateTime openNY = OpenNY(0);
			DateTime nextOpenNY = ToNY(Time[0]);   // apertura de la barra siguiente si no hay hueco
			// Hueco = minutos sin barra entre el cierre de la barra anterior y la apertura de esta (0 si son contiguas).
			// Solo cuenta como interrupcion de sesion si supera MaxGapMinutes o si cruza de dia NY (cruza el cierre de sesion).
			// Un hueco corto (un minuto sin operaciones) no corta la posicion: se anota SHORT_GAP en flags y sigue la logica normal.
			bool tzOk = openNY != DateTime.MinValue && lastNextOpenNY != DateTime.MinValue;
			double gapMin = (hasPrev && tzOk) ? (openNY - lastNextOpenNY).TotalMinutes : 0.0;
			bool gapped = hasPrev && tzOk && (gapMin > MaxGapMinutes || openNY.Date != lastNextOpenNY.Date);
			bool shortGap = hasPrev && !gapped && gapMin > 0.0;
			lastNextOpenNY = nextOpenNY; hasPrev = true;

			ProcessFills(openNY);
			UpdateSwings();

			// Estado de lado: igualdad no cambia el estado (R5)
			int cross = 0;
			bool useEma = Mode == EmaCrossBacktestMode.EmaCross;
			if (useEma)
			{
				double c = Close[0], e = ema[0];
				int newState = c > e ? 1 : (c < e ? -1 : sideState);
				if (sideState == -1 && newState == 1) cross = 1;
				else if (sideState == 1 && newState == -1) cross = -1;
				sideState = newState;
			}

			if (CurrentBar < WarmupBars) return;   // R6: sin senales en las primeras WarmupBars barras

			TimeSpan flatT = FlatTimeFor(nextOpenNY);
			TimeSpan entryEndT = EntryEndFor(nextOpenNY);
			// R7: la entrada se ejecuta en la barra siguiente; debe abrir en [SessionStartNY, EntryEndTime).
			bool nextInWindow = nextOpenNY != DateTime.MinValue
				&& nextOpenNY.TimeOfDay >= sessStart && nextOpenNY.TimeOfDay < entryEndT;

			if (cur != null)
			{
				if (gapped)
				{
					// Posicion abierta a traves de un hueco largo o de un cambio de dia: el cierre a precio de sesion ya no es posible.
					cur.Flags += "HELD_ACROSS_GAP;";
					ExitCurrent("DATA_GAP");
					return;
				}
				if (shortGap && !cur.Flags.Contains("SHORT_GAP"))
					cur.Flags += "SHORT_GAP;";
				if (nextOpenNY.TimeOfDay >= flatT)
				{   // R10c: plano en la primera apertura >= ForceFlatTime; la posicion vive entre EntryEndTime y ForceFlatTime
					ExitCurrent(earlyClose.ContainsKey(nextOpenNY.Date) ? "EARLY_CLOSE" : "SESSION_END");
					return;
				}
				// R12: la entrada aleatoria no tiene EMA, asi que no hay salida por cruce (cross siempre 0 en ese modo)
				if (useEma && cross != 0 && cross == -cur.Dir)
				{
					// R11: cierra y abre la contraria en la misma apertura si el stop nuevo es valido.
					// Fuera de la ventana de entradas (nextInWindow false) TryEnter devuelve false: solo cierra, no abre.
					if (!TryEnter(cross, nextInWindow, true, openNY))
						ExitCurrent("OPPOSITE_CROSS");
				}
				return;
			}

			if (useEma)
			{
				if (cross != 0)
					TryEnter(cross, nextInWindow, false, openNY);
			}
			else if (nextInWindow)
			{
				// RandomEntry (R12): barra elegible = misma ventana, posicion plana, ya pasado el calentamiento.
				// Un sorteo por barra elegible; la direccion se sortea solo si hay entrada (50/50).
				if (rng.NextDouble() < EntryProbPerBar)
				{
					int dir = rng.NextDouble() < 0.5 ? 1 : -1;
					TryEnter(dir, true, false, openNY);   // misma regla de stop, incluye NO_VALID_STOP
				}
			}
		}

		// Devuelve true si envio la entrada. En reversa, deja pendingExitReason para el cierre de la posicion vieja.
		private bool TryEnter(int dir, bool inWindow, bool reversal, DateTime signalOpenNY)
		{
			if (!inWindow) { cntOutOfWindow++; return false; }   // R7: no se opera ni se guarda

			double stopPx; int age; string swTime; string why;
			if (!BuildStop(dir, out stopPx, out age, out swTime, out why))
			{
				cntSkippedNoStop++;
				LogSkipped(signalOpenNY, dir, "NO_VALID_STOP", (reversal ? "REVERSAL_CLOSE_ONLY;" : "") + why);
				return false;
			}

			TradeRec p = new TradeRec();
			p.Dir = dir;
			p.SignalOpenNY = signalOpenNY;
			p.StopPrice = stopPx;
			p.SwingTimeNY = swTime;
			p.SwingAgeBars = age;
			pend = p;
			if (reversal) pendingExitReason = "OPPOSITE_CROSS";

			string name = dir > 0 ? "Long" : "Short";
			SetStopLoss(name, CalculationMode.Price, stopPx, false);   // stop fijo: se envia al llenarse la entrada y no se mueve
			if (dir > 0) EnterLong(Contracts, name); else EnterShort(Contracts, name);
			return true;
		}

		private void ExitCurrent(string reason)
		{
			pendingExitReason = reason;
			if (cur.Dir > 0) ExitLong(Contracts, "Exit", "Long");
			else ExitShort(Contracts, "Exit", "Short");
		}

		#region Ejecuciones y registro de operaciones
		// Solo anota las ejecuciones. El registro de la operacion se hace en OnBarUpdate de la barra donde ocurrieron
		// [SUPUESTO] en historico con OnBarClose, las ejecuciones de la barra b llegan antes del OnBarUpdate de b.
		protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
		{
			if (execution == null || execution.Order == null) return;
			int sgn = execution.Order.IsLong ? 1 : -1;
			bool isStop = execution.Order.OrderType == OrderType.StopMarket;
			int remaining = quantity;

			if (myNet != 0 && Math.Sign(myNet) != sgn)
			{
				int closeQ = Math.Min(remaining, Math.Abs(myNet));
				Fill f = new Fill(); f.IsOpen = false; f.Dir = Math.Sign(myNet); f.Price = price; f.IsStopOrder = isStop;
				fills.Add(f);
				myNet += sgn * closeQ;
				remaining -= closeQ;
			}
			if (remaining > 0)
			{
				if (myNet != 0) { cntAnomalies++; return; }   // sumar a una posicion abierta no debe ocurrir
				Fill f2 = new Fill(); f2.IsOpen = true; f2.Dir = sgn; f2.Price = price; f2.IsStopOrder = false;
				fills.Add(f2);
				myNet += sgn * remaining;
			}
		}

		private void ProcessFills(DateTime openNY)
		{
			foreach (Fill f in fills)
			{
				if (f.IsOpen)
				{
					TradeRec t = pend;
					if (t == null) { cntAnomalies++; t = new TradeRec(); t.Dir = f.Dir; t.StopPrice = double.NaN; t.SignalOpenNY = DateTime.MinValue; t.SwingTimeNY = ""; t.Flags = "UNEXPECTED_ENTRY;"; }
					pend = null;
					t.Id = nextId++;
					t.EntryPrice = f.Price;
					t.EntryOpenNY = openNY;
					t.TradingDate = openNY.Date;
					t.EntryBarIndex = CurrentBar;
					// Hueco: la barra de entrada abre mas alla del stop. NT8 rechazaria el stop; se marca, no se oculta.
					if (!double.IsNaN(t.StopPrice) && ((t.Dir > 0 && t.EntryPrice <= t.StopPrice) || (t.Dir < 0 && t.EntryPrice >= t.StopPrice)))
					{ t.Flags += "ENTRY_GAP_BEYOND_STOP;"; cntGapEntries++; }
					cur = t;
				}
				else
				{
					if (cur == null) { cntAnomalies++; continue; }
					string reason;
					if (f.IsStopOrder) reason = "STOP";
					else if (pendingExitReason != null) reason = pendingExitReason;
					else if (cur.Flags.Contains("ENTRY_GAP_BEYOND_STOP")) reason = "STOP";
					else { reason = "UNKNOWN_EXIT"; cntAnomalies++; }
					pendingExitReason = null;

					// MAE/MFE: la barra de salida por stop solo aporta su lado adverso hasta el precio de salida (pesimista);
					// una salida a la apertura no aporta barra. En ambos casos el precio de salida cuenta como extremo.
					UpdateExcursion(cur, f.Price, f.Price);
					WriteTrade(cur, openNY, f.Price, reason);
					cur = null;
				}
			}
			fills.Clear();

			if (pend != null) { cntAnomalies++; pend = null; }   // la entrada enviada no se lleno

			if (cur != null)
			{
				UpdateExcursion(cur, High[0], Low[0]);
				// Convencion pesimista en la barra de entrada: si toco el stop y la posicion sigue abierta, NT8 no lo lleno en esa barra.
				if (cur.EntryBarIndex == CurrentBar && !double.IsNaN(cur.StopPrice)
					&& ((cur.Dir > 0 && Low[0] <= cur.StopPrice) || (cur.Dir < 0 && High[0] >= cur.StopPrice))
					&& !cur.Flags.Contains("ENTRY_GAP_BEYOND_STOP"))
				{
					cur.Flags += "ENTRY_BAR_STOP_NOT_FILLED;";
					cntEntryBarStopMissed++;
				}
			}
		}

		private void UpdateExcursion(TradeRec t, double high, double low)
		{
			if (t.Dir > 0)
			{
				t.Mfe = Math.Max(t.Mfe, high - t.EntryPrice);
				t.Mae = Math.Max(t.Mae, t.EntryPrice - low);
			}
			else
			{
				t.Mfe = Math.Max(t.Mfe, t.EntryPrice - low);
				t.Mae = Math.Max(t.Mae, high - t.EntryPrice);
			}
		}

		// Unico lugar donde se aplican slippage y comision (R13). Los precios del CSV son los del motor, sin slippage.
		// En el Strategy Analyzer: Slippage = 0 y sin plantilla de comision, o habria doble conteo.
		private void WriteTrade(TradeRec t, DateTime exitOpenNY, double exitPrice, string reason)
		{
			double grossPts = t.Dir > 0 ? exitPrice - t.EntryPrice : t.EntryPrice - exitPrice;
			double slipUsd = 2.0 * SlippageTicks * TickSizeParam * PointValueUSD * Contracts;
			double? commUsd = commissionPerSide.HasValue ? (double?)(2.0 * commissionPerSide.Value * Contracts) : null;
			double netUsd = grossPts * PointValueUSD * Contracts - slipUsd - (commUsd.HasValue ? commUsd.Value : 0.0);
			double stopDist = double.IsNaN(t.StopPrice) ? double.NaN : Math.Abs(t.EntryPrice - t.StopPrice);

			string segment = !oosStart.HasValue ? "SIN_SPLIT" : (t.TradingDate >= oosStart.Value ? "OOS" : "IS");

			tradesSb.AppendLine(string.Join(",", new string[] {
				t.Id.ToString(CultureInfo.InvariantCulture),
				ModeName(),
				EmaCol(),
				tfMin.ToString(CultureInfo.InvariantCulture),
				SeedCol(),
				t.Dir > 0 ? "LONG" : "SHORT",
				t.SignalOpenNY == DateTime.MinValue ? "" : Fmt(t.SignalOpenNY),
				Fmt(t.EntryOpenNY),
				N(t.EntryPrice),
				double.IsNaN(t.StopPrice) ? "" : N(t.StopPrice),
				t.SwingTimeNY,
				t.SwingTimeNY == "" ? "" : t.SwingAgeBars.ToString(CultureInfo.InvariantCulture),
				double.IsNaN(stopDist) ? "" : N(stopDist),
				Fmt(exitOpenNY),
				N(exitPrice),
				reason,
				N(grossPts),
				N(slipUsd),
				commUsd.HasValue ? N(commUsd.Value) : "",
				N(netUsd),
				N(t.Mae),
				N(t.Mfe),
				t.TradingDate.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture),
				segment,
				Contracts.ToString(CultureInfo.InvariantCulture),
				commUsd.HasValue ? "YES" : "NO",
				t.Flags }));
			cntTrades++;
		}

		private void LogSkipped(DateTime signalOpenNY, int dir, string reason, string detail)
		{
			skippedSb.AppendLine(string.Join(",", new string[] { Fmt(signalOpenNY), dir > 0 ? "LONG" : "SHORT", reason, detail }));
		}
		#endregion

		#region CSV
		private static string Fmt(DateTime d) { return d.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture); }
		private static string N(double v) { return v.ToString("0.####", CultureInfo.InvariantCulture); }

		private void FlushCsv()
		{
			try
			{
				if (disabled) return;
				if (cur != null)
				{
					// Posicion aun abierta al final de los datos: se registra sin salida.
					cur.Flags += "OPEN_AT_END;";
					tradesSb.AppendLine(string.Join(",", new string[] {
						cur.Id.ToString(CultureInfo.InvariantCulture), ModeName(), EmaCol(),
						tfMin.ToString(CultureInfo.InvariantCulture), SeedCol(), cur.Dir > 0 ? "LONG" : "SHORT",
						cur.SignalOpenNY == DateTime.MinValue ? "" : Fmt(cur.SignalOpenNY), Fmt(cur.EntryOpenNY), N(cur.EntryPrice),
						double.IsNaN(cur.StopPrice) ? "" : N(cur.StopPrice), cur.SwingTimeNY, cur.SwingTimeNY == "" ? "" : cur.SwingAgeBars.ToString(CultureInfo.InvariantCulture),
						double.IsNaN(cur.StopPrice) ? "" : N(Math.Abs(cur.EntryPrice - cur.StopPrice)), "", "", "OPEN_AT_END", "", "", "", "",
						N(cur.Mae), N(cur.Mfe), cur.TradingDate.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture),
						!oosStart.HasValue ? "SIN_SPLIT" : (cur.TradingDate >= oosStart.Value ? "OOS" : "IS"),
						Contracts.ToString(CultureInfo.InvariantCulture), commissionPerSide.HasValue ? "YES" : "NO", cur.Flags }));
				}

				Directory.CreateDirectory(OutputFolder);
				string tag = FileTag();
				WriteFile(Path.Combine(OutputFolder, "trades_" + tag + ".csv"), tradesSb.ToString());
				WriteFile(Path.Combine(OutputFolder, "skipped_" + tag + ".csv"), skippedSb.ToString());

				Print("EmaCrossBacktest " + tag + ": operaciones=" + cntTrades + ", omitidas NO_VALID_STOP=" + cntSkippedNoStop
					+ ", cruces fuera de ventana=" + cntOutOfWindow + ", errores de zona=" + cntTzErrors + ", anomalias=" + cntAnomalies
					+ ", entradas con hueco mas alla del stop=" + cntGapEntries + ", stop de barra de entrada sin llenar=" + cntEntryBarStopMissed);
			}
			catch (Exception ex)
			{
				Print("EmaCrossBacktest: error escribiendo CSV: " + ex.Message);
			}
		}

		private void WriteFile(string path, string content)
		{
			if (!OverwriteExisting && File.Exists(path))
				path = Path.Combine(Path.GetDirectoryName(path),
					Path.GetFileNameWithoutExtension(path) + "_" + DateTime.Now.ToString("yyyyMMddHHmmss", CultureInfo.InvariantCulture) + ".csv");
			File.WriteAllText(path, content, new UTF8Encoding(false));
		}
		#endregion

		#region Propiedades
		[NinjaScriptProperty]
		[Display(Name = "Modo", Order = 1, GroupName = "1 Parametros")]
		public EmaCrossBacktestMode Mode { get; set; }

		[NinjaScriptProperty]
		[Range(1, 500)]
		[Display(Name = "Periodo EMA (9 o 20)", Order = 2, GroupName = "1 Parametros")]
		public int EmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "Semilla (solo RandomEntry)", Order = 2, GroupName = "1 Parametros")]
		public int Seed { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "Prob. de entrada por barra (solo RandomEntry)", Order = 2, GroupName = "1 Parametros")]
		public double EntryProbPerBar { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100000)]
		[Display(Name = "Barras de calentamiento", Order = 3, GroupName = "1 Parametros")]
		public int WarmupBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, 20)]
		[Display(Name = "Fuerza del swing", Order = 4, GroupName = "1 Parametros")]
		public int SwingStrength { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "StopBufferTicks", Order = 5, GroupName = "1 Parametros")]
		public int StopBufferTicks { get; set; }

		[NinjaScriptProperty]
		[Range(1, 100)]
		[Display(Name = "Contratos", Order = 6, GroupName = "1 Parametros")]
		public int Contracts { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Inicio ventana NY (HH:mm)", Order = 1, GroupName = "2 Sesion")]
		public string SessionStartNY { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Fin de entradas NY EntryEndTime (HH:mm)", Order = 2, GroupName = "2 Sesion")]
		public string EntryEndTime { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Plano NY ForceFlatTime (HH:mm)", Order = 3, GroupName = "2 Sesion")]
		public string ForceFlatTime { get; set; }

		[NinjaScriptProperty]
		[Range(0, 600)]
		[Display(Name = "Medio dia: plano X min antes del cierre", Order = 4, GroupName = "2 Sesion")]
		public int FlatMinutesBeforeClose { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Medios dias (yyyy-MM-dd=HH:mm;...)", Order = 5, GroupName = "2 Sesion")]
		public string EarlyCloseDays { get; set; }

		[NinjaScriptProperty]
		[Range(0, 1440)]
		[Display(Name = "Hueco max. tolerado (min sin barra)", Order = 7, GroupName = "2 Sesion")]
		public int MaxGapMinutes { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Zona de la plataforma (vacio = la de NT8)", Order = 6, GroupName = "2 Sesion")]
		public string PlatformTimeZoneId { get; set; }

		[NinjaScriptProperty]
		[Range(0.0000001, 1000)]
		[Display(Name = "TickSize esperado", Order = 1, GroupName = "3 Contrato y costos")]
		public double TickSizeParam { get; set; }

		[NinjaScriptProperty]
		[Range(0.0000001, 100000)]
		[Display(Name = "USD por punto (1 contrato)", Order = 2, GroupName = "3 Contrato y costos")]
		public double PointValueUSD { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "SlippageTicks por lado", Order = 3, GroupName = "3 Contrato y costos")]
		public int SlippageTicks { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "CommissionPerSideUSD (vacio = sin comision)", Order = 4, GroupName = "3 Contrato y costos")]
		public string CommissionPerSideUSD { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Carpeta de salida", Order = 1, GroupName = "4 Archivos")]
		public string OutputFolder { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Ruta de split.json", Order = 2, GroupName = "4 Archivos")]
		public string SplitJsonPath { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Inicio OOS yyyy-MM-dd (anula split.json)", Order = 3, GroupName = "4 Archivos")]
		public string OosStartDate { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Sobrescribir CSV existente", Order = 4, GroupName = "4 Archivos")]
		public bool OverwriteExisting { get; set; }
		#endregion
	}
}
