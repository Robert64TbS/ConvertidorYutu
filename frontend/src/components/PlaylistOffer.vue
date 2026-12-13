<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/** El enlace es de un video que está en una lista: se ofrece ver la lista, sin abrirla sola. */
const c = useConverterState()
</script>

<template>
  <div
    v-if="c.list.offer"
    class="flex flex-wrap items-center gap-3 rounded-xl bg-indigo-50 p-4 text-indigo-900 dark:bg-indigo-950/60 dark:text-indigo-100"
  >
    <AppIcon name="lista" class="size-5 shrink-0" />
    <p class="min-w-48 flex-1">Este video es parte de una lista. ¿Quieres ver todos sus videos y elegir cuáles guardar?</p>
    <button
      type="button"
      class="min-h-12 rounded-xl border-2 border-indigo-300 bg-white px-4 font-semibold text-indigo-800 hover:border-indigo-400 dark:border-indigo-700 dark:bg-slate-900 dark:text-indigo-200"
      :disabled="c.busy"
      @click="c.list.showList"
    >
      Ver la lista
    </button>
  </div>
</template>
