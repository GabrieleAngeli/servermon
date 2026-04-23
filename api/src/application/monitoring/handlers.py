from src.domain.monitoring.repositories import (
    TransactionLogRepository, ProcessingLogRepository,
    ApplicationLogRepository, ExceptionLogRepository, MetricsRepository
)
from .queries import (
    GetMetricsSummaryQuery, GetTelemetryQuery,
    GetTransactionLogsQuery, GetProcessingLogsQuery,
    GetApplicationLogsQuery, GetExceptionLogsQuery
)


class MonitoringQueryHandler:
    def __init__(
        self,
        tx_repo: TransactionLogRepository,
        proc_repo: ProcessingLogRepository,
        app_repo: ApplicationLogRepository,
        exc_repo: ExceptionLogRepository,
        metrics_repo: MetricsRepository,
    ):
        self._tx = tx_repo
        self._proc = proc_repo
        self._app = app_repo
        self._exc = exc_repo
        self._metrics = metrics_repo

    def get_summary(self, query: GetMetricsSummaryQuery):
        return self._metrics.get_summary()

    def get_telemetry(self, query: GetTelemetryQuery):
        return self._metrics.get_telemetry(limit=query.limit)

    def get_transactions(self, query: GetTransactionLogsQuery):
        return self._tx.find_recent(limit=query.limit)

    def get_processing(self, query: GetProcessingLogsQuery):
        return self._proc.find_recent(limit=query.limit)

    def get_application(self, query: GetApplicationLogsQuery):
        return self._app.find_recent(limit=query.limit)

    def get_exceptions(self, query: GetExceptionLogsQuery):
        return self._exc.find_recent(limit=query.limit)
