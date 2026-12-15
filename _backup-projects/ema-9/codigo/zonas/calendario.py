"""Calendario de sesiones del backtest de zonas (R3, R4, R5). Se usa el de la etapa 1 sin modificarlo:
sesiones-excluidas.csv, roll-sesiones-solape.csv (contrato delgado), early-close-days.csv, roll-fechas.csv, split.json.
Una sesion es utilizable si: fecha >= USABLE_START, tiene velas en RTH, no esta en sesiones-excluidas.csv y no es un
dia de roll con contrato delgado. Un dia no utilizable no genera eventos ni entra en el volumen normal."""
import csv
import json
import os

import numpy as np
import pandas as pd

from . import cargador as cg
from . import parametros as par


def _csv(nombre):
    with open(os.path.join(par.RES_ETAPA1, nombre), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


class Calendario:
    def __init__(self, df1, P=None):
        P = P or par.cargar()
        self.P = P
        sesion = df1["sesion"].to_numpy()
        tod_c = cg.tod(df1["cierre"].to_numpy())
        rth_ini = par.hhmm(P["SESSION_OPEN_NY"]) + 1          # la vela que cierra 9:31 es la de 9:30 a 9:31
        rth_fin = par.hhmm(P["RTH_END_NY"])
        en_rth = (tod_c >= rth_ini) & (tod_c <= rth_fin)
        dias, inicio = np.unique(sesion, return_index=True)
        n_rth = np.add.reduceat(en_rth.astype("int64"), inicio)
        s = pd.DataFrame({"dia": dias, "n_rth": n_rth})
        s["fecha"] = [cg.dia_str(d) for d in dias]

        # excluidas (etapa 1) y roll delgado
        self.excluidas = {r["fecha"]: r["motivo"] for r in _csv("sesiones-excluidas.csv")}
        self.roll_delgado = sorted({r["sesion"] for r in _csv("roll-sesiones-solape.csv") if r["contrato_delgado"] == "True"})
        usable_ini = P["USABLE_START"]
        s["en_rango"] = s["fecha"] >= usable_ini
        s["tiene_rth"] = s["n_rth"] > 0
        s["excluida_etapa1"] = s["fecha"].isin(self.excluidas)
        s["roll_delgado"] = s["fecha"].isin(self.roll_delgado) & P["EXCLUIR_ROLL_DELGADO"]
        s["motivo"] = [self.excluidas.get(f, "roll_delgado" if r else "") for f, r in zip(s["fecha"], s["roll_delgado"])]
        s["candidata"] = s["en_rango"] & s["tiene_rth"] & ~s["excluida_etapa1"]   # las 1.731 de split.json
        s["utilizable"] = s["candidata"] & ~s["roll_delgado"]
        s["idx_util"] = -1
        s.loc[s["utilizable"], "idx_util"] = np.arange(int(s["utilizable"].sum()))
        s["apta_eventos"] = s["idx_util"] >= P["SKIP_FIRST_SES"]

        # medios dias: plano = cierre real - EARLY_FLAT_BEFORE_CLOSE_MIN
        self.early = {r["fecha"]: par.hhmm(r["cierre_ultima_barra"]) for r in _csv("early-close-days.csv")}
        flat = par.hhmm(P["FLAT_TIME"])
        ee = par.hhmm(P["ENTRY_END"])
        ee1 = par.hhmm(P["ENTRY_END_V1"])
        cierre_real = np.array([self.early.get(f, par.hhmm(P["RTH_END_NY"])) for f in s["fecha"]])
        s["medio_dia"] = s["fecha"].isin(self.early)
        s["cierre_real_min"] = cierre_real
        s["plano_min"] = np.where(s["medio_dia"], cierre_real - P["EARLY_FLAT_BEFORE_CLOSE_MIN"], flat)
        s["entry_end_min"] = np.minimum(ee, s["plano_min"])
        s["entry_end_v1_min"] = np.minimum(ee1, s["plano_min"])

        # split 70/30 por fecha (split.json de la etapa 1)
        with open(os.path.join(par.RES_ETAPA1, "split.json"), encoding="utf-8") as f:
            sp = json.load(f)
        oos = {v["oos_start"] for v in sp.values()}
        if oos != {P["OOS_START"]}:
            raise RuntimeError("split.json (%s) no coincide con OOS_START (%s)" % (oos, P["OOS_START"]))
        self.oos_start = P["OOS_START"]
        s["segmento"] = np.where(s["fecha"] < self.oos_start, "IS", "OOS")

        self.sesiones = s.set_index("dia", drop=False)
        self.sesiones.index.name = None
        self.dias_utilizables = s.loc[s["utilizable"], "dia"].to_numpy()
        self.rolls = np.array(sorted(cg.str_dia(r["sesion_roll"]) for r in _csv("roll-fechas.csv")))

    # ---- consultas
    def n_candidatas(self):
        return int(self.sesiones["candidata"].sum())

    def n_utilizables(self):
        return int(self.sesiones["utilizable"].sum())

    def utilizable(self, dias):
        """bool por cada dia de sesion (dias desde 1970); un dia que no esta en los datos = False."""
        return np.isin(np.asarray(dias), self.dias_utilizables)

    def segmento(self, dia):
        """'IS' u 'OOS' por la fecha de sesion (R4)."""
        return "IS" if cg.dia_str(dia) < self.oos_start else "OOS"

    def fila(self, dia):
        return self.sesiones.loc[dia]

    def previas_utilizables(self, dia, n):
        """Los n dias de sesion utilizables ANTERIORES a `dia` (estrictamente), del mas viejo al mas nuevo."""
        pos = int(np.searchsorted(self.dias_utilizables, dia, side="left"))
        return self.dias_utilizables[max(0, pos - n):pos]

    def primer_roll_posterior(self, dia):
        """Primera fecha de roll (sesion_roll) estrictamente posterior a la sesion `dia`, o None (R5). El roll ocurre
        en la apertura de esa sesion (18:01 del dia anterior): una zona nacida en `dia` se descarta desde ahi."""
        pos = int(np.searchsorted(self.rolls, dia, side="right"))
        return int(self.rolls[pos]) if pos < len(self.rolls) else None
