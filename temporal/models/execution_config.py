from dataclasses import dataclass, field
from datetime import timedelta


@dataclass
class RetryConfiguration:
    initial_interval_seconds: float = 1.0
    backoff_coefficient: float = 2.0
    maximum_interval_seconds: float | None = None
    maximum_attempts: int = 5

    @property
    def initial_interval(self) -> timedelta:
        return timedelta(seconds=self.initial_interval_seconds)

    @property
    def maximum_interval(self) -> timedelta | None:
        if self.maximum_interval_seconds is None:
            return None
        return timedelta(seconds=self.maximum_interval_seconds)


@dataclass
class BatchConfiguration:
    batch_size: int = 50
    max_concurrent: int | None = None


@dataclass
class ActivityTimeouts:
    start_to_close_timeout_seconds: float = 60.0
    schedule_to_start_timeout_seconds: float | None = None
    heartbeat_timeout_seconds: float | None = None

    @property
    def start_to_close_timeout(self) -> timedelta:
        return timedelta(seconds=self.start_to_close_timeout_seconds)

    @property
    def schedule_to_start_timeout(self) -> timedelta | None:
        if self.schedule_to_start_timeout_seconds is None:
            return None
        return timedelta(seconds=self.schedule_to_start_timeout_seconds)

    @property
    def heartbeat_timeout(self) -> timedelta | None:
        if self.heartbeat_timeout_seconds is None:
            return None
        return timedelta(seconds=self.heartbeat_timeout_seconds)


@dataclass
class ExecutionConfiguration:
    retry: RetryConfiguration = field(default_factory=RetryConfiguration)
    batch: BatchConfiguration = field(default_factory=BatchConfiguration)
    activity: ActivityTimeouts = field(default_factory=ActivityTimeouts)
