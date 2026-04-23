import { defineStore } from 'pinia'
import { ref } from 'vue'
import { serversApi } from '@/api/client'
import { useMetricsStore } from './metrics'
import { useLogsStore } from './logs'

export const useServersStore = defineStore('servers', () => {
  const servers = ref([])
  const loading = ref(false)
  const error = ref(null)

  async function fetchAll() {
    loading.value = true
    error.value = null
    try {
      const { data } = await serversApi.list()
      servers.value = data.results ?? data
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  async function create(payload) {
    const { data } = await serversApi.create(payload)
    servers.value.push(data)
    _refreshMonitor()
    return data
  }

  async function update(id, payload) {
    const { data } = await serversApi.update(id, payload)
    const idx = servers.value.findIndex(s => s.id === id)
    if (idx !== -1) servers.value[idx] = data
    _refreshMonitor()
    return data
  }

  async function remove(id) {
    await serversApi.delete(id)
    servers.value = servers.value.filter(s => s.id !== id)
    _refreshMonitor()
  }

  function applyRealtimeStatus(payload) {
    const srv = servers.value.find(s => s.id === payload.server_id)
    if (srv) srv.status = payload.status
  }

  function _refreshMonitor() {
    // Fallback HTTP refresh in case the WS broadcast arrives late or WS is not yet connected
    const metricsStore = useMetricsStore()
    const logsStore = useLogsStore()
    metricsStore.fetchSummary()
    logsStore.fetchLogs('transactions')
  }

  return { servers, loading, error, fetchAll, create, update, remove, applyRealtimeStatus }
})
