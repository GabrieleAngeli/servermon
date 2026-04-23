<template>
  <div class="flex h-screen overflow-hidden">
    <AppSidebar />
    <div class="flex flex-col flex-1 min-w-0">
      <AppTopBar :ws-connected="wsConnected" />
      <main class="flex-1 overflow-auto p-4">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useServersStore } from '@/stores/servers'
import { useMetricsStore } from '@/stores/metrics'
import { useLogsStore } from '@/stores/logs'
import { useWebSocket } from '@/composables/useWebSocket'
import AppSidebar from './AppSidebar.vue'
import AppTopBar from './AppTopBar.vue'

const serversStore = useServersStore()
const metricsStore = useMetricsStore()
const logsStore = useLogsStore()

const { connected: wsConnected, on } = useWebSocket('/ws/monitor/')

on('server_status', payload => serversStore.applyRealtimeStatus(payload))
on('metric_update', payload => metricsStore.applyRealtimeMetric(payload))
on('log_entry', payload => logsStore.appendLog(payload.log_type, payload))

onMounted(() => {
  serversStore.fetchAll()
  metricsStore.fetchSummary()
  metricsStore.fetchServices()
})
</script>
