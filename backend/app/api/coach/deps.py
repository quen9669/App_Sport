"""What every coach route shares: the two coaches and the model behind them."""

from enum import StrEnum

from fastapi import Depends

from app.coach.llm import LLM
from app.coach.omniroute import OmniRouteLLM
from app.config import Settings, get_settings


class CoachName(StrEnum):
    TRAINING = "training"  # musculation et cardio
    LONGEVITY = "longevity"  # santé sur le long terme


def get_llm(settings: Settings = Depends(get_settings)) -> LLM | None:
    """The real model through OmniRoute, or None without the app's key.

    Tests replace this dependency.
    """
    if not settings.coach_enabled:
        return None
    return OmniRouteLLM(settings.omniroute_base_url, settings.omniroute_api_key)
