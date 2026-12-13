"""
Registro y carga de los modelos reales de detección de phishing (PLN).

Etapa 1 (probabilidad de phishing):
  - `models/artifacts/clasificacion/mejor_modelo_ds1_robusto.joblib`
    (Pipeline TF-IDF + FiltroTerminosFuente + LinearSVC del Notebook 6)

Etapa 2 supervisada (estrategia de ingeniería social):
  - `models/artifacts/clasificacion/mejor_modelo_ds2.joblib`
    (FastText de dominio + kNN coseno k=3 del Notebook 7/8: authority, persuasion, urgency)
  - `models/artifacts/clasificacion/fasttext_dominio_ds1.kv` (cargado con mmap='r')

Etapa 2 no supervisada (perfil complementario por clusters, Notebook 10):
  - `models/artifacts/web/etapa2_no_supervisada_web.pkl` + `etapa2_web.py`
"""

from functools import lru_cache
import importlib.util
import math
from pathlib import Path
import pickle
from typing import Dict, Optional

from gensim.models import KeyedVectors
from joblib.numpy_pickle import NumpyUnpickler
import numpy as np

from .base import (
    STRATEGIES,
    BasePhishingProbabilityModel,
    BasePhishingStrategyModel,
    EmailFeatures,
)
from . import custom_transformers as ct
from . import preprocess as pp

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS_DIR = PROJECT_ROOT / "models" / "artifacts"
CLF_DIR = ARTIFACTS_DIR / "clasificacion"
WEB_DIR = ARTIFACTS_DIR / "web"

STRATEGY_LABEL_MAP = {
    "authority": "Autoridad",
    "persuasion": "Persuasión",
    "urgency": "Urgencia",
}


class _CompatUnpickler(NumpyUnpickler):
    """Resuelve clases serializadas en notebooks (__main__, models, preprocess)."""

    def find_class(self, module, name):
        if module == "__main__" and name == "FiltroTerminosFuente":
            return ct.FiltroTerminosFuente
        if module == "models" and hasattr(ct, name):
            return getattr(ct, name)
        if module == "preprocess" and hasattr(pp, name):
            return getattr(pp, name)
        return super().find_class(module, name)


def _compat_joblib_load(path: Path):
    with open(path, "rb") as f:
        return _CompatUnpickler(str(path), f, ensure_native_byte_order="auto").load()


class _LightweightWordVectors:
    """Adaptador ligero de embeddings usando `etapa2_no_supervisada_web.pkl` (sin archivo de 800 MB)."""

    def __init__(self, indice_palabras: dict, vectores: np.ndarray):
        self.key_to_index = indice_palabras
        self.vectors = vectores
        self.vector_size = int(vectores.shape[1])

    def __getitem__(self, word: str):
        return self.vectors[self.key_to_index[word]]


@lru_cache(maxsize=1)
def _ensure_domain_embeddings():
    if "ft_dom" not in ct.REGISTRO_EMBEDDINGS:
        kv_path = CLF_DIR / "fasttext_dominio_ds1.kv"
        ngrams_path = CLF_DIR / "fasttext_dominio_ds1.kv.vectors_ngrams.npy"
        if kv_path.exists() and ngrams_path.exists():
            ct.REGISTRO_EMBEDDINGS["ft_dom"] = KeyedVectors.load(str(kv_path), mmap="r")
        else:
            pkl_path = WEB_DIR / "etapa2_no_supervisada_web.pkl"
            with open(pkl_path, "rb") as f:
                modelo_web = pickle.load(f)
            ct.REGISTRO_EMBEDDINGS["ft_dom"] = _LightweightWordVectors(
                modelo_web["indice_palabras"],
                modelo_web["vectores"],
            )
    return ct.REGISTRO_EMBEDDINGS["ft_dom"]


class RealPhishingProbabilityModel(BasePhishingProbabilityModel):
    """Etapa 1: LinearSVC sobre TF-IDF con filtro de términos por fuente (Notebook 6)."""

    is_placeholder = False

    def __init__(self, bundle: dict):
        self.pipeline = bundle["modelo"]
        self.umbral = float(bundle.get("umbral_defecto", 0.0))
        raw_prep = dict(bundle.get("config", {}).get("preprocesamiento", {}))
        raw_prep.pop("variante", None)
        self.prep_kwargs = raw_prep
        self.model_name = f"LinearSVC-TFIDF ({bundle.get('nombre', 'DS1')})"

    def predict_decision_details(self, features: EmailFeatures) -> dict:
        limpio = pp.preprocess_email(
            features.subject,
            features.body,
            modo=self.prep_kwargs.get("modo", "none"),
            quitar_stop=self.prep_kwargs.get("quitar_stop", True),
            quitar_citas=self.prep_kwargs.get("quitar_citas", False),
            quitar_especiales=self.prep_kwargs.get("quitar_especiales", True),
        )

        has_matched_vocab = False
        if limpio:
            tfidf = self.pipeline.named_steps.get("tfidf")
            if tfidf is not None:
                has_matched_vocab = tfidf.transform([limpio]).nnz > 0
            else:
                has_matched_vocab = True

        if not limpio or not has_matched_vocab:
            raw_score = -1.8
        else:
            raw_score = float(self.pipeline.decision_function([limpio])[0])

        adjustment = 0.0
        if features.has_links:
            adjustment += 0.12
        if features.has_attachments:
            adjustment += 0.08

        adjusted_score = raw_score + adjustment
        margin = adjusted_score - self.umbral
        probability = 1.0 / (1.0 + math.exp(-1.8 * margin))
        probability = max(0.01, min(0.99, round(probability, 4)))

        return {
            "probability": probability,
            "raw_decision_score": round(raw_score, 4),
            "adjusted_score": round(adjusted_score, 4),
            "has_matched_vocab": has_matched_vocab,
        }

    def predict_proba(self, features: EmailFeatures) -> float:
        return self.predict_decision_details(features)["probability"]


class RealPhishingStrategyModel(BasePhishingStrategyModel):
    """Etapa 2 supervisada: FastText de dominio + kNN coseno (Notebook 7/8)."""

    is_placeholder = False

    def __init__(self, bundle: dict):
        _ensure_domain_embeddings()
        self.pipeline = bundle["modelo"]
        self.raw_classes = list(bundle["clases"])
        self.model_name = f"{bundle.get('clasificador', 'kNN')} ({bundle.get('representacion', 'FastText')})"

    def _extract_sentences(self, features: EmailFeatures):
        combined = f"{features.subject}. {features.body}".strip(" .")
        sentences = ct.oraciones_candidatas(combined)[:30]
        if sentences:
            return sentences

        # Fallback para correos cortos (< 6 palabras) o con URL en una sola oración
        cleaned = pp.HTML_TAG_RE.sub(" ", combined)
        cleaned = pp.URL_RE.sub(" ", cleaned)
        cleaned = " ".join(cleaned.split())
        return [cleaned] if cleaned else []

    def predict_strategy_scores(self, features: EmailFeatures) -> Dict[str, float]:
        sentences = self._extract_sentences(features)
        if not sentences:
            equal = round(1.0 / len(STRATEGIES), 4)
            return {strategy: equal for strategy in STRATEGIES}

        probs = self.pipeline.predict_proba(np.array(sentences, dtype=object)).mean(axis=0)
        mapped: Dict[str, float] = {strategy: 0.0 for strategy in STRATEGIES}
        for raw_cls, value in zip(self.raw_classes, probs):
            target = STRATEGY_LABEL_MAP.get(str(raw_cls).lower())
            if target in mapped:
                mapped[target] = round(float(value), 4)
        return mapped


@lru_cache(maxsize=1)
def load_probability_model() -> RealPhishingProbabilityModel:
    """Carga el modelo entrenado de Etapa 1 (preferencia por el modelo robusto M4)."""
    robust_path = CLF_DIR / "mejor_modelo_ds1_robusto.joblib"
    base_path = CLF_DIR / "mejor_modelo_ds1.joblib"
    model_path = robust_path if robust_path.exists() else base_path
    bundle = _compat_joblib_load(model_path)
    return RealPhishingProbabilityModel(bundle)


@lru_cache(maxsize=1)
def load_strategy_model() -> RealPhishingStrategyModel:
    """Carga el modelo entrenado de Etapa 2 supervisada (DS2 + FastText de dominio)."""
    model_path = CLF_DIR / "mejor_modelo_ds2.joblib"
    bundle = _compat_joblib_load(model_path)
    return RealPhishingStrategyModel(bundle)


@lru_cache(maxsize=1)
def _load_unsupervised_web_bundle() -> Optional[tuple]:
    """Carga el módulo autónomo `etapa2_web.py` y el pickle `etapa2_no_supervisada_web.pkl`."""
    module_path = WEB_DIR / "etapa2_web.py"
    pkl_path = WEB_DIR / "etapa2_no_supervisada_web.pkl"
    if not module_path.exists() or not pkl_path.exists():
        return None

    spec = importlib.util.spec_from_file_location("etapa2_web_runtime", module_path)
    if spec is None or spec.loader is None:
        return None
    etapa2_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(etapa2_mod)

    with open(pkl_path, "rb") as f:
        modelo_web = pickle.load(f)
    return etapa2_mod, modelo_web


def analyze_unsupervised_profile(features: EmailFeatures) -> Optional[dict]:
    """Ejecuta el análisis complementario de clusters (Notebook 10)."""
    loaded = _load_unsupervised_web_bundle()
    if loaded is None:
        return None
    etapa2_mod, modelo_web = loaded
    res = etapa2_mod.analizar_correo(modelo_web, features.subject, features.body)
    return {
        "grupo": res.get("grupo"),
        "nombre_grupo": res.get("nombre_grupo"),
        "estrategia_cluster": res.get("estrategia"),
        "reparto": res.get("reparto"),
        "mixto": bool(res.get("mixto", False)),
        "n_oraciones": res.get("n_oraciones", 0),
        "n_fuera_de_dominio": res.get("n_fuera", 0),
    }
