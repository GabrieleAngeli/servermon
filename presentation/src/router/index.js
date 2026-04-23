import { createRouter, createWebHistory } from 'vue-router'
import ServersView from '@/views/ServersView.vue'
import MonitorView from '@/views/MonitorView.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/servers' },
    { path: '/servers', name: 'servers', component: ServersView },
    { path: '/monitor', name: 'monitor', component: MonitorView }
  ]
})
