<script setup lang="ts">
import { computed } from 'vue'
import type { VideoInfo } from '../api/info'
import { formatDuration } from '../utils/youtube'
import AppIcon from './AppIcon.vue'

const props = defineProps<{
  info: VideoInfo | null
  loading: boolean
  error: string | null
}>()

const duration = computed(() => formatDuration(props.info?.duration ?? null))
const maxMinutes = computed(() => Math.floor((props.info?.max_duration ?? 0) / 60))
</script>

<template>
  <section aria-label="Vista previa del video" aria-live="polite">
    <!-- Cargando -->
    <div v-if="loading" class="flex flex-col gap-4">
      <div class="aspect-video w-full animate-pulse rounded-xl bg-slate-200 dark:bg-slate-800" />
      <div class="h-5 w-4/5 animate-pulse rounded bg-slate-200 dark:bg-slate-800" />
      <div class="h-4 w-1/2 animate-pulse rounded bg-slate-200 dark:bg-slate-800" />
      <p class="text-slate-600 dark:text-slate-400">Buscando tu video…</p>
    </div>

    <!-- Error -->
    <div
      v-else-if="error"
      class="flex gap-3 rounded-xl bg-red-50 p-4 text-red-700 dark:bg-red-950 dark:text-red-300"
      role="alert"
    >
      <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
      <p>{{ error }}</p>
    </div>

    <!-- Video encontrado -->
    <div v-else-if="info" class="flex flex-col gap-4">
      <!-- La vista puede poner aquí el reproductor en lugar de la miniatura -->
      <slot name="media">
        <img
          v-if="info.thumbnail"
          :src="info.thumbnail"
          alt=""
          referrerpolicy="no-referrer"
          class="aspect-video w-full rounded-xl bg-slate-200 object-cover dark:bg-slate-800"
        />
      </slot>
      <div class="flex flex-col gap-2">
        <h3 class="text-lg leading-snug font-semibold">{{ info.title }}</h3>
        <div class="flex flex-wrap gap-x-5 gap-y-1 text-slate-600 dark:text-slate-400">
          <span v-if="info.channel" class="inline-flex items-center gap-1.5">
            <AppIcon name="user" class="size-4" />
            <span class="sr-only">Canal:</span> {{ info.channel }}
          </span>
          <span v-if="duration" class="inline-flex items-center gap-1.5">
            <AppIcon name="clock" class="size-4" />
            <span class="sr-only">Duración:</span> {{ duration }}
          </span>
        </div>
      </div>
      <div
        v-if="info.too_long"
        class="flex gap-3 rounded-xl bg-amber-50 p-4 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
        role="alert"
      >
        <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
        <p>
          Este video es muy largo para convertirlo completo: el máximo es {{ maxMinutes }} minutos. Ya marcamos
          <strong>Solo una parte</strong> en el paso 2 para que elijas el tramo que quieres.
        </p>
      </div>
      <p v-else class="inline-flex items-center gap-2 text-emerald-700 dark:text-emerald-400">
        <AppIcon name="check" class="size-5" />
        ¿Es este el video? Sigue con el paso 2.
      </p>
    </div>

    <!-- Vacío -->
    <div
      v-else
      class="flex aspect-video w-full flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed border-slate-300 p-6 text-center dark:border-slate-700"
    >
      <AppIcon name="video" class="size-10 text-slate-400 dark:text-slate-500" />
      <p class="font-medium text-slate-700 dark:text-slate-300">Aquí verás tu video</p>
      <p class="max-w-xs text-sm text-slate-600 dark:text-slate-400">
        Cuando pegues el enlace, te mostraremos la imagen, el título y la duración para que confirmes que es el
        correcto.
      </p>
    </div>
  </section>
</template>
