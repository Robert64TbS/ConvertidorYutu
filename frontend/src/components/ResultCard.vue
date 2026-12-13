<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/** Archivo listo: qué es, escucharlo antes de descargar y hasta cuándo está disponible. */
const c = useConverterState()
</script>

<template>
  <div v-if="c.result" class="flex flex-col gap-3">
    <div class="flex items-center gap-3 rounded-xl border border-slate-200 p-3 dark:border-slate-800">
      <img
        v-if="c.result.thumbnail"
        :src="c.result.thumbnail"
        alt=""
        referrerpolicy="no-referrer"
        class="aspect-video w-24 shrink-0 rounded-lg object-cover"
      />
      <span
        v-else
        class="flex size-12 shrink-0 items-center justify-center rounded-lg bg-indigo-50 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300"
      >
        <AppIcon :name="c.result.isVideo ? 'pelicula' : c.result.playable ? 'music' : 'zip'" class="size-6" />
      </span>
      <div class="min-w-0">
        <p class="font-semibold break-words">{{ c.result.fileName }}</p>
        <p class="text-sm text-slate-600 dark:text-slate-400">{{ c.result.meta }}</p>
      </div>
    </div>

    <!-- Escuchar o ver antes de descargar (el servidor responde por partes: se puede adelantar) -->
    <video
      v-if="c.result.playable && c.result.isVideo"
      :src="c.result.href ?? undefined"
      controls
      preload="none"
      playsinline
      :poster="c.result.thumbnail ?? undefined"
      class="aspect-video w-full rounded-xl bg-black"
      aria-label="Ver el video antes de descargarlo"
    />
    <audio
      v-else-if="c.result.playable"
      :src="c.result.href ?? undefined"
      controls
      preload="none"
      class="w-full"
      aria-label="Escuchar el audio antes de descargarlo"
    />
  </div>
</template>
