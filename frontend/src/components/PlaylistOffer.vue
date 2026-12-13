<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/**
 * El enlace es de un video que está en una lista: se ofrece ver la lista, sin abrirla sola.
 * Si la lista es un Mix de YouTube, solo se avisa que se convierte el video.
 */
const c = useConverterState()
</script>

<template>
  <div
    v-if="c.list.offer"
    class="flex flex-wrap items-center gap-3 rounded-xl bg-primario-suave p-4 text-texto"
  >
    <AppIcon name="lista" class="size-5 shrink-0" />
    <p class="min-w-48 flex-1">Este video es parte de una lista. ¿Quieres ver todos sus videos y elegir cuáles guardar?</p>
    <button
      type="button"
      class="min-h-12 rounded-xl border-2 border-primario-borde bg-superficie px-4 font-semibold text-primario-texto hover:border-primario"
      :disabled="c.busy"
      @click="c.list.showList"
    >
      Ver la lista
    </button>
  </div>
  <p
    v-else-if="c.list.mixNotice"
    class="flex gap-3 rounded-xl bg-sutil p-4 text-texto"
    role="status"
  >
    <AppIcon name="lista" class="mt-0.5 size-5 shrink-0" />
    {{ c.list.mixNotice }}
  </p>
</template>
