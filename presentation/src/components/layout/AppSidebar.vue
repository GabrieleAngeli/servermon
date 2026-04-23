<template>
  <aside class="w-48 bg-surface-800 border-r border-surface-600 flex flex-col shrink-0">
    <!-- logo -->
    <div class="px-4 py-4 border-b border-surface-600">
      <span class="text-accent-primary text-sm font-bold tracking-widest">SERVER<span class="text-slate-400">MON</span></span>
      <div class="text-slate-600 text-xs mt-0.5">v1.0.0</div>
    </div>

    <!-- nav -->
    <nav class="flex-1 py-3 px-2 space-y-0.5">
      <RouterLink
        v-for="item in nav"
        :key="item.to"
        :to="item.to"
        class="flex items-center gap-2.5 px-3 py-2 text-xs rounded transition-colors"
        :class="$route.path === item.to
          ? 'bg-accent-primary/10 text-accent-primary border-l-2 border-accent-primary'
          : 'text-slate-400 hover:text-slate-200 hover:bg-surface-700'"
      >
        <component :is="item.icon" class="w-4 h-4 shrink-0" />
        {{ item.label }}
      </RouterLink>
    </nav>

    <!-- status -->
    <div class="px-4 py-3 border-t border-surface-600 text-xs space-y-1">
      <div class="flex items-center justify-between text-slate-500">
        <span>BROKER</span>
        <span class="text-accent-success">● LIVE</span>
      </div>
      <div class="flex items-center justify-between text-slate-500">
        <span>DB</span>
        <span class="text-accent-success">● OK</span>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ServerStackIcon, ChartBarIcon } from '@heroicons/vue/24/outline'

const nav = [
  { to: '/servers', label: 'Anagrafica', icon: ServerStackIcon },
  { to: '/monitor', label: 'Monitor', icon: ChartBarIcon }
]
</script>
