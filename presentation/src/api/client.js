import axios from 'axios'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' }
})

http.interceptors.response.use(
  r => r,
  err => {
    const msg = err.response?.data?.detail || err.response?.data?.message || err.message
    return Promise.reject(new Error(msg))
  }
)

export const serversApi = {
  list: () => http.get('/api/servers/'),
  create: data => http.post('/api/servers/', data),
  update: (id, data) => http.patch(`/api/servers/${id}/`, data),
  delete: id => http.delete(`/api/servers/${id}/`),
  status: id => http.get(`/api/servers/${id}/status/`)
}

export const logsApi = {
  transactions: params => http.get('/api/logs/transactions/', { params }),
  processing: params => http.get('/api/logs/processing/', { params }),
  application: params => http.get('/api/logs/application/', { params }),
  exceptions: params => http.get('/api/logs/exceptions/', { params })
}

export const metricsApi = {
  summary: () => http.get('/api/metrics/summary/'),
  telemetry: params => http.get('/api/metrics/telemetry/', { params }),
  services: () => http.get('/api/metrics/services/')
}

export default http
