import random
from abc import ABC, abstractmethod
from typing import Literal
from pydantic import BaseModel, Field
from business_logic.exceptions import TemporaryServiceError


class GradingSummary(BaseModel):
    grade: Literal["A", "B", "C", "D"]
    similarity_score: float = Field(ge=0, le=1)
    notes: str


class IAIEvaluator(ABC):
    @abstractmethod
    def evaluate(self, tempat: dict) -> GradingSummary: ...


def nilai(skor: float, notes: str) -> GradingSummary:
    grade = "A" if skor >= .8 else "B" if skor >= .6 else "C" if skor >= .4 else "D"
    return GradingSummary(grade=grade, similarity_score=round(skor, 2), notes=notes)


class MockAIEvaluator(IAIEvaluator):
    def __init__(self, fail_rate=0.0):
        self.fail_rate = fail_rate

    def evaluate(self, tempat):
        if random.random() < self.fail_rate:
            raise TemporaryServiceError("Layanan AI sedang sibuk")
        skor = .3 * tempat["wifi"] + .3 * tempat["colokan"] + .4 * tempat["rating"] / 5
        return nilai(skor, "Simulasi AI: dinilai dari WiFi, colokan, dan rating")


class RuleBasedEvaluator(IAIEvaluator):
    """Cadangan: hanya memakai rata-rata rating."""
    def evaluate(self, tempat):
        return nilai(tempat["rating"] / 5, "Data cadangan: dihitung dari rata-rata rating")
