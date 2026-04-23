import { ref, onUnmounted } from 'vue'

export function useWebSocket(path) {
  const connected = ref(false)
  const lastMessage = ref(null)
  let ws = null
  let reconnectTimer = null
  const handlers = new Map()

  const WS_BASE = (import.meta.env.VITE_WS_URL || 'ws://localhost:8000')

  function connect() {
    if (ws?.readyState === WebSocket.OPEN) return
    ws = new WebSocket(`${WS_BASE}${path}`)

    ws.onopen = () => { connected.value = true }

    ws.onmessage = evt => {
      try {
        const data = JSON.parse(evt.data)
        lastMessage.value = data
        const fn = handlers.get(data.type)
        if (fn) fn(data.payload ?? data)
      } catch { /* ignore malformed */ }
    }

    ws.onclose = () => {
      connected.value = false
      reconnectTimer = setTimeout(connect, 3000)
    }

    ws.onerror = () => ws.close()
  }

  function on(type, fn) { handlers.set(type, fn) }

  function send(type, payload) {
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type, payload }))
    }
  }

  function disconnect() {
    clearTimeout(reconnectTimer)
    ws?.close()
  }

  onUnmounted(disconnect)
  connect()

  return { connected, lastMessage, on, send, disconnect }
}
