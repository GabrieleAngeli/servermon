<template>
  <div class="space-y-5">
    <!-- metrics tiles -->
    <MetricsDashboard />

    <!-- telemetry charts -->
    <div class="grid grid-cols-2 gap-4">
      <TelemetryChart title="Richieste / min" :data="chartRequests" color="#29b6f6" />
      <TelemetryChart title="Latenza media (ms)" :data="chartLatency" color="#4caf50" />
    </div>

    <!-- log tabs -->
    <div class="card">
      <div class="flex border-b border-surface-600">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="px-4 py-2.5 text-xs uppercase tracking-widest transition-colors"
          :class="activeTab === tab.key
            ? 'text-accent-primary border-b-2 border-accent-primary -mb-px'
            : 'text-slate-500 hover:text-slate-200'"
          @click="switchTab(tab.key)"
        >
          {{ tab.label }}
          <span v-if="tab.count" class="ml-1.5 text-xs opacity-50">{{ tab.count }}</span>
        </button>
      </div>
      <div class="p-0">
        <LogViewer :logs="activeLogs" :type="activeTab" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useMetricsStore } from '@/stores/metrics'
import { useLogsStore } from '@/stores/logs'
import MetricsDashboard from '@/components/monitor/MetricsDashboard.vue'
import TelemetryChart from '@/components/monitor/TelemetryChart.vue'
import LogViewer from '@/components/monitor/LogViewer.vue'

const metricsStore = useMetricsStore()
const logsStore = useLogsStore()

const activeTab = ref('transactions')

const tabs = computed(() => [
  { key: 'transactions', label: 'Transazioni', count: logsStore.transactions.length },
  { key: 'processing', label: 'Elaborazione', count: logsStore.processing.length },
  { key: 'application', label: 'Applicativi', count: logsStore.application.length },
  { key: 'exceptions', label: 'Eccezioni', count: logsStore.exceptions.length }
])

const activeLogs = computed(() => {
  const map = {
    transactions: logsStore.transactions,
    processing: logsStore.processing,
    application: logsStore.application,
    exceptions: logsStore.exceptions
  }
  return map[activeTab.value] ?? []
})

const chartRequests = computed(() =>
  metricsStore.telemetry.map(t => ({ x: t.ts, y: t.requests_per_min ?? 0 }))
)
const chartLatency = computed(() =>
  metricsStore.telemetry.map(t => ({ x: t.ts, y: t.avg_latency_ms ?? 0 }))
)

function switchTab(key) {
  activeTab.value = key
  logsStore.fetchLogs(key)
}

onMounted(async () => {
  await Promise.all([
    logsStore.fetchLogs('transactions'),
    metricsStore.fetchTelemetry({ limit: 30 })
  ])
})
</script>
