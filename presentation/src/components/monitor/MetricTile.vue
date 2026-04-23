<template>
  <div class="card p-3 space-y-2">
    <div class="flex items-center justify-between">
      <span class="text-slate-500 text-xs uppercase tracking-widest leading-tight">{{ label }}</span>
      <span class="text-lg" :class="color">{{ icon }}</span>
    </div>
    <div class="text-2xl font-bold" :class="color">
      {{ decimals ? Number(value).toFixed(decimals) : Number(value).toLocaleString() }}
    </div>
  </div>
</template>

<script setup>
defineProps({
  label: String,
  value: { type: [Number, String], default: 0 },
  icon: String,
  color: { type: String, default: 'text-slate-200' },
  decimals: { type: Number, default: 0 }
})
</script>
