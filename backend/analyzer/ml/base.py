from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Tuple

STRATEGIES: Tuple[str, ...] = ("Autoridad", "Persuasión", "Urgencia")


@dataclass(frozen=True)
class EmailFeatures:
    """Estructura normalizada de entrada para ambos modelos."""

    subject: str
    body: str
    has_links: bool
    has_attachments: bool


class BasePhishingProbabilityModel(ABC):
    """Interfaz para el Modelo 1: probabilidad de que un correo sea phishing."""

    model_name: str = "base-probability-model"
    is_placeholder: bool = False

    @abstractmethod
    def predict_proba(self, features: EmailFeatures) -> float:
        """Devuelve un valor float en [0.0, 1.0] representando P(phishing)."""
        raise NotImplementedError


class BasePhishingStrategyModel(ABC):
    """Interfaz para el Modelo 2: estrategia psicológica más probable."""

    model_name: str = "base-strategy-model"
    is_placeholder: bool = False

    @abstractmethod
    def predict_strategy_scores(self, features: EmailFeatures) -> Dict[str, float]:
        """
        Devuelve un diccionario con probabilidades/puntajes para cada estrategia:
        {"Autoridad": float, "Persuasión": float, "Urgencia": float}
        """
        raise NotImplementedError
