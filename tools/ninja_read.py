"""Lector de los datos que exporta HokmaExport (NinjaTrader 8). Solo stdlib.

Uso (siempre con -I):
    python -I ninja_read.py quote
    python -I ninja_read.py bars <tf> <n> [--json]
    python -I ninja_read.py status
Opcion global: --dir RUTA (por defecto <carpeta de Hokma>/data/ninja).

Codigos de salida: 0 ok, 1 datos viejos (stale), 2 falta archivo o error.
"""
import argparse
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

TIMEFRAMES = {"1m": 2000, "5m": 2000, "15m": 1500, "1h": 1000, "4h": 600, "1D": 400}
STALE_SECONDS = 10.0
DEFAULT_DIR = Path(__file__).resolve().parent.parent / "data" / "ninja"


class ReadError(Exception):
    pass


def _read_text(path: Path) -> str:
    """Lee un archivo; reintenta unos ms si el escritor lo esta reemplazando."""
    last = None
    for _ in range(5):
        try:
            return path.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise ReadError(f"no existe {path.name} (indicador apagado o sin exportar aun)")
        except OSError as exc:
            last = exc
            time.sleep(0.05)
    raise ReadError(f"no se pudo leer {path.name}: {last}")


def _parse_iso(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def load_quote(data_dir: Path) -> dict:
    text = _read_text(data_dir / "NQ_quote.json")
    try:
        quote = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ReadError(f"NQ_quote.json no es JSON valido: {exc}")
    if not isinstance(quote, dict):
        raise ReadError("NQ_quote.json no tiene el formato esperado")
    return quote


def quote_ages(quote: dict, now=None):
    """Devuelve (edad de la ultima escritura, edad del ultimo evento de mercado) en segundos."""
    now = now or datetime.now(timezone.utc)
    written = _parse_iso(quote.get("written_at_utc"))
    event = _parse_iso(quote.get("last_event_utc"))
    w_age = (now - written).total_seconds() if written else None
    e_age = (now - event).total_seconds() if event else None
    return w_age, e_age


def load_bars(data_dir: Path, tf: str, n: int):
    if tf not in TIMEFRAMES:
        raise ReadError(f"temporalidad invalida '{tf}'. Validas: {', '.join(TIMEFRAMES)}")
    if n < 1:
        raise ReadError("n debe ser 1 o mayor")
    text = _read_text(data_dir / f"NQ_{tf}.csv")
    rows = list(csv.reader(text.splitlines()))
    if not rows or rows[0][:6] != ["time_utc_iso", "open", "high", "low", "close", "volume"]:
        raise ReadError(f"NQ_{tf}.csv: cabecera inesperada")
    body = [r for r in rows[1:] if len(r) == 6]
    return rows[0], body[-n:]


def cmd_quote(args) -> int:
    quote = load_quote(args.dir)
    w_age, e_age = quote_ages(quote)
    quote["age_seconds"] = None if w_age is None else round(w_age, 1)
    quote["event_age_seconds"] = None if e_age is None else round(e_age, 1)
    print(json.dumps(quote, indent=2))
    return 1 if (w_age is None or w_age > STALE_SECONDS) else 0


def cmd_bars(args) -> int:
    header, rows = load_bars(args.dir, args.tf, args.n)
    if args.json:
        print(json.dumps([dict(zip(header, r)) for r in rows]))
    else:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    return 0


def cmd_status(args) -> int:
    code = 0
    try:
        quote = load_quote(args.dir)
    except ReadError as exc:
        print(f"ERROR quote: {exc}")
        return 2
    w_age, e_age = quote_ages(quote)
    if w_age is None or w_age > STALE_SECONDS:
        age = "?" if w_age is None else f"{w_age:.0f}"
        print(f"STALE quote: {age} s sin escribir. NinjaTrader cerrado o indicador detenido.")
        code = 1
    elif e_age is None or e_age > STALE_SECONDS:
        age = "?" if e_age is None else f"{e_age:.0f}"
        print(f"STALE feed: {age} s sin ticks. Feed parado o mercado cerrado.")
        code = 1
    else:
        print(f"OK quote: {quote.get('instrument')} last={quote.get('last')} "
              f"bid={quote.get('bid')} ask={quote.get('ask')} (edad {w_age:.1f} s)")
    for tf in TIMEFRAMES:
        try:
            _, rows = load_bars(args.dir, tf, 1)
            last = rows[-1][0] if rows else "sin filas"
            print(f"  {tf:>3}: ultima barra {last}")
        except ReadError as exc:
            print(f"  {tf:>3}: {exc}")
            code = max(code, 2)
    return code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ninja_read", description=__doc__.splitlines()[0])
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR, help="carpeta con los archivos exportados")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("quote")
    p_bars = sub.add_parser("bars")
    p_bars.add_argument("tf")
    p_bars.add_argument("n", type=int)
    p_bars.add_argument("--json", action="store_true")
    sub.add_parser("status")
    args = parser.parse_args(argv)
    try:
        return {"quote": cmd_quote, "bars": cmd_bars, "status": cmd_status}[args.cmd](args)
    except ReadError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
