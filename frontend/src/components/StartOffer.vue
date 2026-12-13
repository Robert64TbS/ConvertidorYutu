<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/** El enlace trae un momento de inicio (?t=): se ofrece convertir desde ahí, sin aplicarlo solo. */
const c = useConverterState()
</script>

<template>
  <div
    v-if="c.startOffer !== null"
    class="flex flex-wrap items-center gap-3 rounded-xl bg-primario-suave p-4 text-texto"
  >
    <AppIcon name="clock" class="size-5 shrink-0" />
    <p class="min-w-48 flex-1">
      Tu enlace empieza en <strong>{{ c.startOfferText }}</strong>. ¿Quieres convertir solo desde ese momento?
    </p>
    <div class="flex gap-2">
      <button
        type="button"
        class="min-h-12 rounded-xl border-2 border-primario-borde bg-superficie px-4 font-semibold text-primario-texto hover:border-primario"
        @click="c.acceptStartOffer"
      >
        Sí, desde {{ c.startOfferText }}
      </button>
      <button
        type="button"
        class="min-h-12 rounded-xl px-3 font-medium text-primario-texto hover:bg-primario-suave-hover"
        @click="c.dismissStartOffer"
      >
        No, todo el video
      </button>
    </div>
  </div>
</template>
