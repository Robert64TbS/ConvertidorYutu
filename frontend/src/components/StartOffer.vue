<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/** El enlace trae un momento de inicio (?t=): se ofrece convertir desde ahí, sin aplicarlo solo. */
const c = useConverterState()
</script>

<template>
  <div
    v-if="c.startOffer !== null"
    class="flex flex-wrap items-center gap-3 rounded-xl bg-indigo-50 p-4 text-indigo-900 dark:bg-indigo-950/60 dark:text-indigo-100"
  >
    <AppIcon name="clock" class="size-5 shrink-0" />
    <p class="min-w-48 flex-1">
      Tu enlace empieza en <strong>{{ c.startOfferText }}</strong>. ¿Quieres convertir solo desde ese momento?
    </p>
    <div class="flex gap-2">
      <button
        type="button"
        class="min-h-12 rounded-xl border-2 border-indigo-300 bg-white px-4 font-semibold text-indigo-800 hover:border-indigo-400 dark:border-indigo-700 dark:bg-slate-900 dark:text-indigo-200"
        @click="c.acceptStartOffer"
      >
        Sí, desde {{ c.startOfferText }}
      </button>
      <button
        type="button"
        class="min-h-12 rounded-xl px-3 font-medium text-indigo-800 hover:bg-indigo-100 dark:text-indigo-200 dark:hover:bg-indigo-900"
        @click="c.dismissStartOffer"
      >
        No, todo el video
      </button>
    </div>
  </div>
</template>
