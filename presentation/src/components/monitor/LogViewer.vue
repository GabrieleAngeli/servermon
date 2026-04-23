<template>
  <div class="overflow-auto max-h-72">
    <table class="w-full text-xs">
      <thead class="sticky top-0 bg-surface-800">
        <tr class="border-b border-surface-600 text-slate-500 uppercase tracking-widest">
          <th class="text-left px-4 py-2 font-normal w-40">Timestamp</th>
          <th v-if="type === 'exceptions'" class="text-left px-4 py-2 font-normal">Tipo</th>
          <th v-if="type !== 'exceptions'" class="text-left px-4 py-2 font-normal">Livello</th>
          <th class="text-left px-4 py-2 font-normal">Messaggio</th>
          <th v-if="type === 'transactions'" class="text-left px-4 py-2 font-normal w-20">Durata</th>
          <th v-if="type === 'exceptions'" class="text-left px-4 py-2 font-normal">Modulo</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="!logs.length">
          <td colspan="5" class="px-4 py-6 text-center text-slate-600">Nessun log</td>
        </tr>
        <tr
          v-for="(log, i) in logs"
          :key="i"
          class="border-b border-surface-700/50 hover:bg-surface-700/30 transition-colors"
          :class="rowClass(log)"
        >
          <td class="px-4 py-1.5 text-slate-500 whitespace-nowrap font-mono">
            {{ formatTs(log.timestamp ?? log.created_at) }}
          </td>
          <td v-if="type === 'exceptions'" class="px-4 py-1.5 text-accent-danger">
            {{ log.exception_type ?? '—' }}
          </td>
          <td v-if="type !== 'exceptions'" class="px-4 py-1.5">
            <span :class="levelClass(log.level)">{{ log.level ?? 'INFO' }}</span>
          </td>
          <td class="px-4 py-1.5 text-slate-300 max-w-xs truncate">{{ log.message }}</td>
          <td v-if="type === 'transactions'" class="px-4 py-1.5 text-slate-400 whitespace-nowrap">
            {{ log.duration_ms != null ? log.duration_ms + ' ms' : '—' }}
          </td>
          <td v-if="type === 'exceptions'" class="px-4 py-1.5 text-slate-500 text-xs">
            {{ log.module ?? '—' }}
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
defineProps({ logs: { type: Array, default: () => [] }, type: String })

function formatTs(ts) {
  if (!ts) return '—'
  return new Date(ts).toISOString().replace('T', ' ').substring(0, 19)
}
function levelClass(l) {
  const m = { ERROR: 'text-accent-danger', WARN: 'text-accent-warning', WARNING: 'text-accent-warning', INFO: 'text-accent-primary', DEBUG: 'text-slate-500' }
  return m[l?.toUpperCase()] ?? 'text-slate-400'
}
function rowClass(log) {
  if (log.level === 'ERROR' || log.exception_type) return 'bg-accent-danger/5'
  if (log.level === 'WARN' || log.level === 'WARNING') return 'bg-accent-warning/5'
  return ''
}
</script>
