"""Atajo: carga todo lo que necesitan las tareas siguientes (zonas, patron, motor) de una vez."""
from . import cargador as cg
from . import parametros as par
from .calendario import Calendario


class Base:
    """P = parametros; df1 = serie de 1 min (hash verificado); cal = Calendario; barras(tf) = remuestreo con cache."""

    def __init__(self, ruta_parametros=None, verificar=True):
        self.P = par.cargar(ruta_parametros)
        self.df1 = cg.cargar_1min(self.P, verificar=verificar)
        self.cal = Calendario(self.df1, self.P)
        self._cache = {1: self.df1}

    def barras(self, tf):
        if tf not in self._cache:
            self._cache[tf] = cg.remuestrear(self.df1, tf, self.P)
        return self._cache[tf]
