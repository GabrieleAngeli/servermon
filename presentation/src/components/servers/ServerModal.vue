<template>
  <Teleport to="body">
    <div
      class="fixed inset-0 bg-black/60 flex items-center justify-center z-50"
      @click.self="!loading && $emit('close')"
    >
      <div class="card w-[420px] p-5 space-y-4" @click.stop>
        <div class="flex items-center justify-between">
          <h2 class="text-sm text-slate-200 tracking-wider">
            {{ server ? 'MODIFICA SERVER' : 'AGGIUNGI SERVER' }}
          </h2>
          <button
            class="text-slate-500 hover:text-slate-200 disabled:opacity-30 disabled:cursor-not-allowed"
            :disabled="loading"
            @click="$emit('close')"
          >✕</button>
        </div>

        <form class="space-y-3" @submit.prevent="submit">
          <div>
            <label class="label">Nome *</label>
            <input v-model="form.name" class="input" placeholder="app-server-01" required :disabled="loading" />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="label">Host / IP *</label>
              <input v-model="form.host" class="input" placeholder="192.168.1.10" required :disabled="loading" />
            </div>
            <div>
              <label class="label">Porta</label>
              <input v-model.number="form.port" type="number" class="input" placeholder="22" :disabled="loading" />
            </div>
          </div>
          <div>
            <label class="label">Ambiente</label>
            <select v-model="form.environment" class="input" :disabled="loading">
              <option value="production">Production</option>
              <option value="staging">Staging</option>
              <option value="development">Development</option>
            </select>
          </div>
          <div>
            <label class="label">Descrizione</label>
            <textarea
              v-model="form.description"
              class="input h-16 resize-none"
              placeholder="Nota opzionale..."
              :disabled="loading"
            ></textarea>
          </div>

          <div v-if="error" class="text-xs text-accent-danger">✕ {{ error }}</div>

          <div class="flex gap-2 pt-1">
            <button type="submit" class="btn-primary flex-1" :disabled="loading">
              <span v-if="loading" class="inline-flex items-center gap-1.5">
                <span class="w-3 h-3 border border-accent-primary/40 border-t-accent-primary rounded-full animate-spin"></span>
                Salvataggio...
              </span>
              <span v-else>{{ server ? 'Salva modifiche' : 'Crea server' }}</span>
            </button>
            <button type="button" class="btn-ghost" :disabled="loading" @click="$emit('close')">
              Annulla
            </button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({
  server:  { type: Object,  default: null  },
  loading: { type: Boolean, default: false },
  error:   { type: String,  default: null  },
})
const emit = defineEmits(['save', 'close'])

const form = reactive({ name: '', host: '', port: 22, environment: 'production', description: '' })

watch(
  () => props.server,
  srv => {
    if (srv) Object.assign(form, srv)
    else Object.assign(form, { name: '', host: '', port: 22, environment: 'production', description: '' })
  },
  { immediate: true }
)

function submit() {
  if (props.loading) return
  emit('save', { ...form })
}
</script>
