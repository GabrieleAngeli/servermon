from dataclasses import dataclass


@dataclass(frozen=True)
class GetMetricsSummaryQuery:
    pass


@dataclass(frozen=True)
class GetTelemetryQuery:
    limit: int = 30


@dataclass(frozen=True)
class GetTransactionLogsQuery:
    limit: int = 50


@dataclass(frozen=True)
class GetProcessingLogsQuery:
    limit: int = 50


@dataclass(frozen=True)
class GetApplicationLogsQuery:
    limit: int = 50


@dataclass(frozen=True)
class GetExceptionLogsQuery:
    limit: int = 50
