<template>
  <div class="card overflow-hidden">
    <table class="w-full text-xs">
      <thead>
        <tr class="border-b border-surface-600 text-slate-500 uppercase tracking-widest">
          <th class="text-left px-4 py-2.5 font-normal">Nome</th>
          <th class="text-left px-4 py-2.5 font-normal">Host / IP</th>
          <th class="text-left px-4 py-2.5 font-normal">Porta</th>
          <th class="text-left px-4 py-2.5 font-normal">Ambiente</th>
          <th class="text-left px-4 py-2.5 font-normal">Stato</th>
          <th class="text-left px-4 py-2.5 font-normal">Ultimo aggiornamento</th>
          <th class="px-4 py-2.5 font-normal"></th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="servers.length === 0">
          <td colspan="7" class="px-4 py-8 text-center text-slate-600">
            Nessun server registrato
          </td>
        </tr>
        <ServerRow
          v-for="srv in servers"
          :key="srv.id"
          :server="srv"
          :busy="busy"
          @edit="$emit('edit', srv)"
          @delete="$emit('delete', srv)"
        />
      </tbody>
    </table>
  </div>
</template>

<script setup>
import ServerRow from './ServerRow.vue'
defineProps({
  servers: { type: Array,   default: () => [] },
  busy:    { type: Boolean, default: false },
})
defineEmits(['edit', 'delete'])
</script>
