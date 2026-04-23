import { defineStore } from 'pinia'
import { ref } from 'vue'
import { logsApi } from '@/api/client'

export const useLogsStore = defineStore('logs', () => {
  const transactions = ref([])
  const processing = ref([])
  const application = ref([])
  const exceptions = ref([])
  const loading = ref(false)

  async function fetchLogs(type, params = {}) {
    loading.value = true
    try {
      const { data } = await logsApi[type](params)
      const items = data.results ?? data
      if (type === 'transactions') transactions.value = items
      else if (type === 'processing') processing.value = items
      else if (type === 'application') application.value = items
      else if (type === 'exceptions') exceptions.value = items
    } finally {
      loading.value = false
    }
  }

  function appendLog(type, entry) {
    const map = { transaction: transactions, processing, application, exception: exceptions }
    const list = map[type]
    if (list) {
      list.value.unshift(entry)
      if (list.value.length > 200) list.value.pop()
    }
  }

  return { transactions, processing, application, exceptions, loading, fetchLogs, appendLog }
})
