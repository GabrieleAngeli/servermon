<template>
  <div class="space-y-3">
    <!-- service status -->
    <div class="flex gap-2 flex-wrap">
      <div
        v-for="svc in services"
        :key="svc.name"
        class="flex items-center gap-2 px-3 py-1.5 card text-xs"
      >
        <span :class="svc.healthy ? 'pulse-online' : 'pulse-offline'"></span>
        <span class="text-slate-400 uppercase tracking-widest">{{ svc.name }}</span>
        <span :class="svc.healthy ? 'text-accent-success' : 'text-accent-danger'">
          {{ svc.healthy ? 'UP' : 'DOWN' }}
        </span>
      </div>
    </div>

    <!-- metric tiles -->
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
      <MetricTile
        label="Richieste Inviate"
        :value="summary.requests_sent"
        icon="↑"
        color="text-accent-primary"
      />
      <MetricTile
        label="Richieste Ricevute"
        :value="summary.requests_received"
        icon="↓"
        color="text-accent-success"
      />
      <MetricTile
        label="Tempo Elab. (ms)"
        :value="summary.avg_processing_ms"
        icon="⏱"
        color="text-accent-warning"
        :decimals="1"
      />
      <MetricTile
        label="Eccezioni"
        :value="summary.exception_count"
        icon="⚠"
        color="text-accent-danger"
      />
      <MetricTile
        label="Log Accounting"
        :value="summary.accounting_log_count"
        icon="📋"
        color="text-accent-purple"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useMetricsStore } from '@/stores/metrics'
import MetricTile from './MetricTile.vue'

const store = useMetricsStore()
const summary = computed(() => store.summary)
const services = computed(() => store.services)
</script>
