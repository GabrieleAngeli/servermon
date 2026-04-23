<template>
  <div class="space-y-4">
    <!-- header -->
    <div class="flex items-center gap-3">
      <button class="btn-primary" :disabled="busy" @click="openCreate">
        <PlusIcon class="w-3.5 h-3.5" /> Aggiungi
      </button>
      <span class="text-slate-500 text-xs">{{ store.servers.length }} server registrati</span>
      <button class="btn-ghost ml-auto" :disabled="store.loading" @click="store.fetchAll()">
        <ArrowPathIcon class="w-3.5 h-3.5" :class="store.loading && 'animate-spin'" />
        Aggiorna
      </button>
    </div>

    <!-- error -->
    <div v-if="store.error" class="card p-3 text-accent-danger text-xs border-accent-danger/30">
      ✕ {{ store.error }}
    </div>

    <!-- list -->
    <ServerList
      :servers="store.servers"
      :busy="busy"
      @edit="openEdit"
      @delete="confirmDelete"
    />

    <!-- modal -->
    <ServerModal
      v-if="modal.open"
      :server="modal.server"
      :loading="busy"
      :error="saveError"
      @save="handleSave"
      @close="handleClose"
    />
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { PlusIcon, ArrowPathIcon } from '@heroicons/vue/24/outline'
import { useServersStore } from '@/stores/servers'
import ServerList from '@/components/servers/ServerList.vue'
import ServerModal from '@/components/servers/ServerModal.vue'

const store = useServersStore()

const busy = ref(false)
const saveError = ref(null)
const modal = reactive({ open: false, server: null })

function openCreate() {
  if (busy.value) return
  saveError.value = null
  modal.server = null
  modal.open = true
}

function openEdit(server) {
  if (busy.value) return
  saveError.value = null
  modal.server = { ...server }
  modal.open = true
}

function handleClose() {
  if (busy.value) return
  modal.open = false
}

async function handleSave(payload) {
  if (busy.value) return
  busy.value = true
  saveError.value = null
  try {
    if (modal.server?.id) await store.update(modal.server.id, payload)
    else await store.create(payload)
    modal.open = false
  } catch (e) {
    saveError.value = e.message
  } finally {
    busy.value = false
  }
}

async function confirmDelete(server) {
  if (busy.value) return
  if (!confirm(`Eliminare il server "${server.name}"?`)) return
  busy.value = true
  try {
    await store.remove(server.id)
  } catch (e) {
    store.error = e.message
  } finally {
    busy.value = false
  }
}
</script>
