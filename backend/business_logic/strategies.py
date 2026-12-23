"""SOLID: OCP, LSP, ISP, SRP."""
import csv
import io
from abc import ABC, abstractmethod


class IRanking(ABC):
    """Kontrak: menerima list dict, mengembalikan list baru yang terurut."""
    @abstractmethod
    def urutkan(self, data: list) -> list: ...


class Termurah(IRanking):
    def urutkan(self, data):
        return sorted(data, key=lambda t: t["harga"])


class RatingTertinggi(IRanking):
    def urutkan(self, data):
        return sorted(data, key=lambda t: -t["rating"])


class PalingCocok(IRanking):
    def urutkan(self, data):
        return sorted(data, key=lambda t: -(t["rating"] + t["wifi"] + t["colokan"]))


RANKING = {"cocok": PalingCocok(), "murah": Termurah(), "rating": RatingTertinggi()}


class IReportGenerator(ABC):
    @abstractmethod
    def generate(self, data: list) -> dict: ...


class IDataExporter(ABC):
    @abstractmethod
    def export(self, data: list) -> str: ...


class ReportGenerator(IReportGenerator):
    def generate(self, data):
        return {"jumlah_tempat": len(data), "peringkat": RatingTertinggi().urutkan(data)[:5]}


class CsvExporter(IDataExporter):
    def export(self, data):
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=["nama", "harga", "rating"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data)
        return out.getvalue()
