import { defineStore } from 'pinia'
import { ref } from 'vue'
import { metricsApi } from '@/api/client'

export const useMetricsStore = defineStore('metrics', () => {
  const summary = ref({
    requests_sent: 0,
    requests_received: 0,
    avg_processing_ms: 0,
    exception_count: 0,
    accounting_log_count: 0
  })
  const services = ref([])
  const telemetry = ref([])
  const loading = ref(false)

  async function fetchSummary() {
    loading.value = true
    try {
      const { data } = await metricsApi.summary()
      summary.value = data
    } finally {
      loading.value = false
    }
  }

  async function fetchServices() {
    const { data } = await metricsApi.services()
    services.value = data
  }

  async function fetchTelemetry(params = {}) {
    const { data } = await metricsApi.telemetry(params)
    telemetry.value = data
  }

  function applyRealtimeMetric(payload) {
    if (payload.type === 'summary') Object.assign(summary.value, payload.data)
    if (payload.type === 'service_status') {
      const svc = services.value.find(s => s.name === payload.data.name)
      if (svc) Object.assign(svc, payload.data)
    }
  }

  return { summary, services, telemetry, loading, fetchSummary, fetchServices, fetchTelemetry, applyRealtimeMetric }
})
