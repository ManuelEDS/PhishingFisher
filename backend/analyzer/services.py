from typing import Dict

from .ml.base import STRATEGIES, EmailFeatures
from .ml.models_registry import (
    analyze_unsupervised_profile,
    load_probability_model,
    load_strategy_model,
)


def _compute_risk_level(probability: float) -> str:
    if probability >= 0.70:
        return "high"
    if probability >= 0.35:
        return "medium"
    return "low"


def _normalize_strategy_scores(raw_scores: Dict[str, float]) -> Dict[str, float]:
    filtered = {strategy: max(0.0, float(raw_scores.get(strategy, 0.0))) for strategy in STRATEGIES}
    total = sum(filtered.values())
    if total <= 0:
        equal = round(1.0 / len(STRATEGIES), 4)
        return {strategy: equal for strategy in STRATEGIES}
    return {strategy: round(filtered[strategy] / total, 4) for strategy in STRATEGIES}


def analyze_email(
    *,
    subject: str,
    body: str,
    has_links: bool,
    has_attachments: bool,
) -> dict:
    """
    Ejecuta ambos modelos entrenados sobre los datos del correo y devuelve el resultado unificado.
    Este servicio es compartido tanto por la vista manual web como por la API externa.
    """
    features = EmailFeatures(
        subject=subject.strip(),
        body=body.strip(),
        has_links=bool(has_links),
        has_attachments=bool(has_attachments),
    )

    probability_model = load_probability_model()
    strategy_model = load_strategy_model()

    if hasattr(probability_model, "predict_decision_details"):
        prob_details = probability_model.predict_decision_details(features)
        raw_probability = prob_details["probability"]
    else:
        raw_probability = float(probability_model.predict_proba(features))
        prob_details = {}

    phishing_probability = max(0.0, min(1.0, round(raw_probability, 4)))
    phishing_percentage = round(phishing_probability * 100.0, 2)

    strategy_scores = _normalize_strategy_scores(
        strategy_model.predict_strategy_scores(features)
    )
    most_probable_strategy = max(strategy_scores, key=strategy_scores.get)

    unsupervised_profile = analyze_unsupervised_profile(features)

    return {
        "phishing_probability": phishing_probability,
        "phishing_percentage": phishing_percentage,
        "is_phishing_likely": phishing_probability >= 0.5,
        "risk_level": _compute_risk_level(phishing_probability),
        "most_probable_strategy": most_probable_strategy,
        "strategy_probabilities": strategy_scores,
        "unsupervised_profile": unsupervised_profile,
        "inputs_received": {
            "subject": features.subject,
            "body_length": len(features.body),
            "has_links": features.has_links,
            "has_attachments": features.has_attachments,
        },
        "models_info": {
            "probability_model": probability_model.model_name,
            "strategy_model": strategy_model.model_name,
            "is_placeholder": (
                probability_model.is_placeholder or strategy_model.is_placeholder
            ),
            **prob_details,
        },
    }
