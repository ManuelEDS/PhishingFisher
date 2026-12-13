"""
Preprocesamiento de texto adaptado de los notebooks 2, 4, 8 y 10 del proyecto PLN.
"""

from functools import lru_cache
import html
import re
import unicodedata

import nltk
from nltk.corpus import stopwords

MAX_PALABRAS = 1000

URL_RE = re.compile(r"(?i)\b(?:https?://|ftp://|www\.)[^\s<>\"'\]\)]+")
EMAIL_RE = re.compile(r"(?i)\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
HTML_TAG_RE = re.compile(r"(?s)<(?:script|style).*?</(?:script|style)>|<[^>]+>")
MONEY_RE = re.compile(
    r"[$£€]\s?\d[\d,.]*|\b\d[\d,.]*\s?(?:usd|dollars?|million|billion)\b",
    re.I,
)
NUM_RE = re.compile(r"\b\d[0-9,.:/-]*\b")
FWD_RE = re.compile(r"(?im)^\s*(?:re|fw|fwd)\s*:\s*")
RUIDO_RE = re.compile(r"[=+*_~#>|\\\/^-]{3,}")
REPETIDO_RE = re.compile(r"(.)\1{3,}")
NO_ALFA_RE = re.compile(r"[^a-z\s']")
CITA_RE = re.compile(r"(?m)^[ \t]*>.*$")
ATRIBUCION_RE = re.compile(
    r"(?im)^.*\bwrote\s*:.*$|^.*\bforwarded by\b.*$|^.*-{2,}\s*(?:original|forwarded) message\s*-{2,}.*$"
)
CABECERA_RE = re.compile(
    r"(?im)^[ \t]*(?:from|to|cc|bcc|sent|date|subject|reply-to)[ \t]*:.*$"
)

TOK_URL = "urltoken"
TOK_EMAIL = "emailtoken"
TOK_MONEY = "moneytoken"
TOK_NUM = "numtoken"
TOK_MARCA = "brandtoken"
ESPECIALES = {TOK_URL, TOK_EMAIL, TOK_MONEY, TOK_NUM, TOK_MARCA}

MARCAS = [
    "amazon", "google", "paypal", "apple", "microsoft", "netflix", "spotify",
    "facebook", "instagram", "whatsapp", "linkedin", "twitter", "dropbox",
    "hmrc", "irs", "dhl", "fedex", "ups", "usps", "walmart", "ebay", "chase",
    "citibank", "wells fargo", "bank of america", "hsbc", "barclays", "outlook",
    "office365", "icloud", "yahoo", "gmail", "steam", "uber", "zoom",
]
MARCAS_RE = re.compile(
    r"\b(?:" + "|".join(sorted(MARCAS, key=len, reverse=True)) + r")\b",
    re.I,
)


@lru_cache(maxsize=1)
def _stop():
    try:
        return frozenset(stopwords.words("english"))
    except LookupError:
        nltk.download("stopwords", quiet=True)
        return frozenset(stopwords.words("english"))


def quitar_citas_y_cabeceras(text: str) -> str:
    t = CITA_RE.sub(" ", text)
    t = ATRIBUCION_RE.sub(" ", t)
    return CABECERA_RE.sub(" ", t)


def limpiar_email(subject: str, text: str, quitar_citas: bool = False) -> str:
    """Pipeline de limpieza DS1 (pasos 1-7)."""
    subject_str = "" if subject is None else str(subject)
    text_str = "" if text is None else str(text)
    if quitar_citas:
        text_str = quitar_citas_y_cabeceras(text_str)

    t = f"{subject_str} {text_str}"
    t = " ".join(t.split(" ")[: MAX_PALABRAS * 2])
    t = html.unescape(t)
    t = HTML_TAG_RE.sub(" ", t)
    t = URL_RE.sub(f" {TOK_URL} ", t)
    t = EMAIL_RE.sub(f" {TOK_EMAIL} ", t)
    t = FWD_RE.sub("", t)
    t = MONEY_RE.sub(f" {TOK_MONEY} ", t)
    t = NUM_RE.sub(f" {TOK_NUM} ", t)
    t = RUIDO_RE.sub(" ", t)
    t = t.lower()
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = REPETIDO_RE.sub(r"\1\1", t)
    t = NO_ALFA_RE.sub(" ", t)
    return " ".join(t.split())


def filtrar_tokens(tokens, quitar_stop=True, min_len=2, max_len=20):
    stop = _stop() if quitar_stop else frozenset()
    out = []
    for w in tokens:
        w = w.strip("'")
        if not (min_len <= len(w) <= max_len):
            continue
        if w in stop:
            continue
        out.append(w)
    return out


def preprocess_email(
    subject: str,
    text: str,
    modo: str = "none",
    quitar_stop: bool = True,
    quitar_citas: bool = False,
    quitar_especiales: bool = True,
) -> str:
    """Preprocesamiento completo para Etapa 1 (DS1)."""
    limpio = limpiar_email(subject, text, quitar_citas=quitar_citas)
    toks = limpio.split()
    if quitar_especiales:
        toks = [w for w in toks if w not in ESPECIALES]
    toks = filtrar_tokens(toks, quitar_stop=quitar_stop)[:MAX_PALABRAS]
    return " ".join(toks)


def preprocess_phrase(
    text: str,
    enmascarar_marcas: bool = False,
    quitar_stop: bool = False,
    puntuacion_como_token: bool = True,
):
    """Preprocesamiento ligero para Etapa 2 (DS2 / frases)."""
    t = unicodedata.normalize("NFKC", str(text))
    t = URL_RE.sub(f" {TOK_URL} ", t)
    t = EMAIL_RE.sub(f" {TOK_EMAIL} ", t)
    if enmascarar_marcas:
        t = MARCAS_RE.sub(f" {TOK_MARCA} ", t)
    t = t.lower()
    if puntuacion_como_token:
        t = re.sub(r"([!?])", r" \1 ", t)
    t = re.sub(r"[^a-z0-9\s'!?]", " ", t)
    toks = [w.strip("'") for w in t.split()]
    toks = [w for w in toks if w]
    if quitar_stop:
        s = _stop()
        toks = [w for w in toks if w not in s]
    return toks
