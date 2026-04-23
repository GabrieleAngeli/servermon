<template>
  <div class="card p-3">
    <div class="text-xs text-slate-500 uppercase tracking-widest mb-3">{{ title }}</div>
    <div style="position:relative; height:140px;">
      <Line :data="chartData" :options="chartOptions" />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  PointElement, LineElement, Tooltip, Filler
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Filler)

const props = defineProps({
  title: String,
  data: { type: Array, default: () => [] },
  color: { type: String, default: '#29b6f6' }
})

const chartData = computed(() => ({
  labels: props.data.map(d => d.x ?? ''),
  datasets: [{
    data: props.data.map(d => d.y ?? 0),
    borderColor: props.color,
    backgroundColor: props.color + '20',
    borderWidth: 1.5,
    pointRadius: 0,
    fill: true,
    tension: 0.3
  }]
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  animation: false,
  plugins: { legend: { display: false }, tooltip: { mode: 'index', intersect: false } },
  scales: {
    x: { display: false },
    y: {
      grid: { color: '#1e2d3d' },
      ticks: { color: '#78909c', font: { size: 10, family: 'monospace' } }
    }
  }
}
</script>
