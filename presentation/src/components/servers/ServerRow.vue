<template>
  <tr class="border-b border-surface-700 hover:bg-surface-700/40 transition-colors group">
    <td class="px-4 py-2.5 text-slate-200">{{ server.name }}</td>
    <td class="px-4 py-2.5 text-slate-400 font-mono">{{ server.host }}</td>
    <td class="px-4 py-2.5 text-slate-400">{{ server.port }}</td>
    <td class="px-4 py-2.5 text-slate-400 uppercase text-xs">{{ server.environment }}</td>

    <td class="px-4 py-2.5">
      <span :class="statusClass(server.status)">
        <span :class="dotClass(server.status)"></span>
        {{ server.status ?? 'unknown' }}
      </span>
    </td>

    <td class="px-4 py-2.5 text-slate-500 text-xs">{{ formatDate(server.updated_at) }}</td>

    <td class="px-4 py-2.5 text-right">
      <div class="flex gap-1.5 justify-end opacity-0 group-hover:opacity-100 transition-opacity">
        <button
          class="btn-ghost"
          :disabled="busy"
          title="Modifica"
          @click="$emit('edit', server)"
        >
          <PencilIcon class="w-3 h-3" />
        </button>
        <button
          class="btn-danger"
          :disabled="busy"
          title="Elimina"
          @click="$emit('delete', server)"
        >
          <TrashIcon class="w-3 h-3" />
        </button>
      </div>
    </td>
  </tr>
</template>

<script setup>
import { PencilIcon, TrashIcon } from '@heroicons/vue/24/outline'

defineProps({
  server: { type: Object, required: true },
  busy:   { type: Boolean, default: false },
})
defineEmits(['edit', 'delete'])

function statusClass(s) {
  const m = { online: 'badge-online', offline: 'badge-offline', unknown: 'badge-unknown', warning: 'badge-warn' }
  return m[s] ?? 'badge-unknown'
}
function dotClass(s) {
  const m = { online: 'pulse-online', offline: 'pulse-offline', unknown: 'pulse-unknown' }
  return m[s] ?? 'pulse-unknown'
}
function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toISOString().replace('T', ' ').substring(0, 19)
}
</script>
