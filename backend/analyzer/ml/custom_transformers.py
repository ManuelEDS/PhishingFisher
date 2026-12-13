"""
Transformadores y utilidades personalizadas requeridas para deserializar y ejecutar
los modelos entrenados (`mejor_modelo_ds1_robusto.joblib` y `mejor_modelo_ds2.joblib`).
"""

import re
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import normalize

from . import preprocess as pp

REGISTRO_EMBEDDINGS: dict = {}

MIN_PALABRAS = 6
MAX_PALABRAS_ORACION = 30
SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")


def tokens_frase(texto: str):
    return pp.preprocess_phrase(texto)


def analizador_w1(texto: str):
    return tokens_frase(texto)


def analizador_w12(texto: str):
    t = tokens_frase(texto)
    return t + [f"{a}_{b}" for a, b in zip(t, t[1:])]


def oraciones_candidatas(
    texto: str,
    min_palabras: int = MIN_PALABRAS,
    max_palabras: int = MAX_PALABRAS_ORACION,
):
    """Extrae oraciones limpias del correo (6-30 palabras, sin HTML ni URLs)."""
    t = pp.HTML_TAG_RE.sub(" ", str(texto))[:20000]
    salida = []
    for o in SPLIT_RE.split(t):
        o = " ".join(o.split())
        n = len(o.split())
        if (
            min_palabras <= n <= max_palabras
            and sum(c.isalpha() for c in o) > 0.7 * len(o)
            and "http" not in o.lower()
        ):
            salida.append(o)
    return list(dict.fromkeys(salida))


class FiltroTerminosFuente(BaseEstimator, TransformerMixin):
    """Transformador del notebook 6 que filtra términos específicos de una fuente."""

    def __init__(self, min_docs=30, concentracion=0.97):
        self.min_docs = min_docs
        self.concentracion = concentracion

    def fit(self, X, y=None, groups=None):
        return self

    def transform(self, X):
        return normalize(X[:, np.where(self.keep_)[0]])


class EmbeddingMedio(BaseEstimator, TransformerMixin):
    """Representa una oración como el promedio normalizado L2 de sus vectores FastText."""

    def __init__(self, nombre="ft_dom", idf=False):
        self.nombre = nombre
        self.idf = idf

    def _kv(self):
        return REGISTRO_EMBEDDINGS[self.nombre]

    def _vec(self, w):
        kv = self._kv()
        if hasattr(kv, "vectors_ngrams") or w in kv.key_to_index:
            try:
                return kv[w]
            except KeyError:
                return None
        return None

    def fit(self, X, y=None):
        self.dim_ = self._kv().vector_size
        return self

    def transform(self, X):
        out = np.zeros((len(X), self.dim_), dtype=np.float32)
        for i, t in enumerate(X):
            vs, ws = [], []
            for w in tokens_frase(t):
                v = self._vec(w)
                if v is None:
                    continue
                vs.append(v)
                ws.append(
                    self.idf_.get(w, np.log(len(self.idf_) + 2))
                    if self.idf
                    else 1.0
                )
            if vs:
                out[i] = np.average(np.asarray(vs), axis=0, weights=ws)
        return normalize(out)
