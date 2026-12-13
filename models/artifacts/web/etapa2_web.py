"""Etapa 2 no supervisada del clasificador de phishing (PLN, UNAL) — versión autónoma para la página web.

Solo necesita numpy (no necesita gensim, scikit-learn ni los módulos `src/` del proyecto).

Uso:
    import pickle
    import etapa2_web as e2
    with open("etapa2_no_supervisada_web.pkl", "rb") as f:
        modelo = pickle.load(f)
    resultado = e2.analizar_correo(modelo, asunto, texto)

Importante: esta etapa se aplica SOLO a correos que la etapa 1 (clasificador supervisado phishing / legítimo,
otro modelo) ya marcó como phishing.

Diferencia con el modelo completo del notebook 9: guardamos solo los vectores de las palabras del vocabulario de
FastText. Una palabra fuera del vocabulario (p. ej. mal escrita) se ignora en vez de construir su vector con
n-gramas de carácter (eso requeriría ~800 MB). El notebook 10 mide cuánto coinciden ambas versiones.
"""
import re
import unicodedata
from collections import Counter

import numpy as np

# --- mismas expresiones regulares que src/preprocess.py y src/pipeline.py ---
URL_RE = re.compile(r"(?i)\b(?:https?://|ftp://|www\.)[^\s<>\"'\]\)]+")
EMAIL_RE = re.compile(r"(?i)\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
HTML_TAG_RE = re.compile(r"(?s)<(?:script|style).*?</(?:script|style)>|<[^>]+>")
SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
MIN_PALABRAS, MAX_PALABRAS = 6, 30
OTRA, FUERA = "otra", "fuera_de_dominio"


def tokens(texto):
    """Igual que `preprocess_phrase` del proyecto: minúsculas, URLs/correos como tokens, '!' y '?' como tokens."""
    t = unicodedata.normalize("NFKC", str(texto))
    t = URL_RE.sub(" urltoken ", t)
    t = EMAIL_RE.sub(" emailtoken ", t)
    t = t.lower()
    t = re.sub(r"([!?])", r" \1 ", t)
    t = re.sub(r"[^a-z0-9\s'!?]", " ", t)
    return [w for w in (w.strip("'") for w in t.split()) if w]


def oraciones_candidatas(texto):
    """Igual que `oraciones_candidatas` del proyecto: oraciones de 6-30 palabras, sin HTML ni URL."""
    t = HTML_TAG_RE.sub(" ", str(texto))[:20000]
    salida = []
    for o in SPLIT_RE.split(t):
        o = " ".join(o.split())
        n = len(o.split())
        if MIN_PALABRAS <= n <= MAX_PALABRAS and sum(c.isalpha() for c in o) > 0.7 * len(o) and "http" not in o.lower():
            salida.append(o)
    return list(dict.fromkeys(salida))


def vectorizar(modelo, oraciones):
    """Promedio de los vectores de las palabras conocidas, normalizado L2 (n x d)."""
    idx, M = modelo["indice_palabras"], modelo["vectores"]
    X = np.zeros((len(oraciones), M.shape[1]), dtype=np.float32)
    for i, o in enumerate(oraciones):
        ii = [idx[w] for w in tokens(o) if w in idx]
        if ii:
            v = M[ii].mean(axis=0)
            n = np.linalg.norm(v)
            X[i] = v / n if n > 0 else v
    return X


def predecir(modelo, oraciones):
    """Grupo de cada oración (-1 = fuera de dominio) y su distancia coseno al centroide asignado."""
    X = vectorizar(modelo, oraciones)
    C = modelo["centroides"]
    g = ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2).argmin(axis=1)      # misma regla que KMeans.predict
    Cn = C / np.linalg.norm(C, axis=1, keepdims=True)
    d = 1.0 - (X * Cn[g]).sum(axis=1)
    g = np.where(d > modelo["umbral_fuera_de_dominio"], -1, g)
    return g, d


def estrategia(modelo, grupo):
    return FUERA if grupo == -1 else modelo["mapeo"].get(int(grupo), OTRA)


def analizar_correo(modelo, asunto, texto, max_oraciones=30):
    """Perfil del correo: grupo y estrategia dominantes, reparto de estrategias, si es mixto y el detalle por oración.
    Las oraciones fuera de dominio no votan. Un correo es "mixto" si la segunda estrategia tiene >= 30 %."""
    ors = oraciones_candidatas(f"{asunto}. {texto}")[:max_oraciones]
    out = {"grupo": None, "nombre_grupo": None, "estrategia": None, "reparto": None, "mixto": False,
           "n_oraciones": len(ors), "n_fuera": 0, "oraciones": []}
    if not ors:
        return out
    g, d = predecir(modelo, ors)
    out["n_fuera"] = int((g < 0).sum())
    out["oraciones"] = [{"oracion": o, "grupo": int(x), "nombre_grupo": modelo["nombres"].get(int(x)) if x >= 0 else None,
                         "estrategia": estrategia(modelo, x), "distancia": round(float(dd), 3)} for o, x, dd in zip(ors, g, d)]
    validos = g[g >= 0]
    if len(validos) == 0:
        out.update({"grupo": -1, "estrategia": FUERA})
        return out
    est = Counter(estrategia(modelo, x) for x in validos)
    total = sum(est.values())
    reparto = {e: c / total for e, c in est.most_common()}
    orden = list(reparto.values())
    grupo = int(Counter(validos.tolist()).most_common(1)[0][0])
    out.update({"grupo": grupo, "nombre_grupo": modelo["nombres"].get(grupo), "estrategia": next(iter(reparto)),
                "reparto": reparto, "mixto": len(orden) > 1 and orden[1] >= 0.3})
    return out
