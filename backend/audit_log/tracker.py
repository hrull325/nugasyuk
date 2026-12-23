from abc import ABC, abstractmethod
from collections import Counter, defaultdict, namedtuple

LogEntry = namedtuple("LogEntry", ["ip_address", "endpoint", "status_code"])


class ILogTracker(ABC):
    @abstractmethod
    def record_log(self, entry: LogEntry): ...

    @abstractmethod
    def get_frequency_by_status(self): ...


class MemoryLogTracker(ILogTracker):
    def __init__(self):
        self.total = 0
        self.frequency = Counter()
        self.endpoints = defaultdict(list)
        self.unique_ips = set()

    def record_log(self, entry):
        self.total += 1
        self.frequency[entry.status_code] += 1
        self.endpoints[entry.status_code].append(entry.endpoint)
        self.unique_ips.add(entry.ip_address)

    def get_frequency_by_status(self):
        return dict(self.frequency)

    def summary(self):
        return {"total": self.total, "per_status": self.get_frequency_by_status(),
                "endpoint_per_status": {k: v[-10:] for k, v in self.endpoints.items()},
                "ip_unik": len(self.unique_ips)}
