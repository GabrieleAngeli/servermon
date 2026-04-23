<template>
  <header class="h-10 bg-surface-800 border-b border-surface-600 flex items-center px-4 gap-3 shrink-0">
    <span class="text-slate-500 text-xs">{{ currentTime }}</span>
    <span class="text-surface-600">|</span>
    <span class="text-xs" :class="wsConnected ? 'text-accent-success' : 'text-accent-danger'">
      <span class="mr-1">{{ wsConnected ? '●' : '○' }}</span>
      {{ wsConnected ? 'REALTIME ON' : 'RECONNECTING...' }}
    </span>
    <div class="ml-auto flex items-center gap-3 text-xs text-slate-500">
      <span class="uppercase tracking-widest">{{ $route.name }}</span>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

defineProps({ wsConnected: Boolean })

const currentTime = ref('')
let timer = null

function tick() {
  currentTime.value = new Date().toISOString().replace('T', ' ').substring(0, 19) + ' UTC'
}

onMounted(() => { tick(); timer = setInterval(tick, 1000) })
onUnmounted(() => clearInterval(timer))
</script>
