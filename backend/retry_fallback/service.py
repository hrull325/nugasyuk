import json
import time
from datetime import datetime
from pathlib import Path
from ai_evaluator.evaluator import GradingSummary
from business_logic.exceptions import TemporaryServiceError

LOG_FILE = Path(__file__).resolve().parents[2] / "logs" / "retry.json"


def catat(**data):
    LOG_FILE.parent.mkdir(exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"timestamp": datetime.now().isoformat(), "layanan": "ai_evaluator", **data}) + "\n")


class EvaluationService:
    def __init__(self, utama, cadangan, sleep=time.sleep):
        self.utama, self.cadangan, self.sleep = utama, cadangan, sleep

    def evaluate(self, tempat):
        for percobaan in range(1, 5):  # 1 percobaan awal + 3 retry
            try:
                hasil = GradingSummary.model_validate(self.utama.evaluate(tempat), from_attributes=True)
                catat(percobaan=percobaan, status="berhasil", error=None, fallback=False)
                return {**hasil.model_dump(), "sumber": "utama"}
            except TemporaryServiceError as e:
                catat(percobaan=percobaan, status="gagal", error=str(e), fallback=False)
                if percobaan < 4:
                    self.sleep(2 ** (percobaan - 1))  # 1, 2, 4 detik
        hasil = self.cadangan.evaluate(tempat)
        catat(percobaan=4, status="fallback", error=None, fallback=True)
        return {**hasil.model_dump(), "sumber": "cadangan"}
