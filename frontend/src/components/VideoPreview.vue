<script setup lang="ts">
import { computed } from 'vue'
import type { VideoInfo } from '../api/info'
import { formatDuration } from '../utils/youtube'
import AppIcon from './AppIcon.vue'

const props = defineProps<{
  info: VideoInfo | null
  loading: boolean
  error: string | null
  /** 'archivo': es un archivo propio (sin miniatura ni canal) */
  source?: 'enlace' | 'archivo'
}>()

const emit = defineEmits<{ example: [] }>()

const duration = computed(() => formatDuration(props.info?.duration ?? null))
const maxMinutes = computed(() => Math.floor((props.info?.max_duration ?? 0) / 60))
</script>

<template>
  <section aria-label="Vista previa del video">
    <!-- Cargando -->
    <div v-if="loading" class="flex flex-col gap-4">
      <div class="aspect-video w-full animate-pulse rounded-xl bg-pista" />
      <div class="h-5 w-4/5 animate-pulse rounded bg-pista" />
      <div class="h-4 w-1/2 animate-pulse rounded bg-pista" />
      <p class="text-texto-suave" aria-live="polite">
        {{ source === 'archivo' ? 'Leyendo tu archivo…' : 'Buscando tu video…' }}
      </p>
    </div>

    <!-- Error -->
    <div
      v-else-if="error"
      class="flex gap-3 rounded-xl bg-error-suave p-4 text-error-texto"
      role="alert"
    >
      <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
      <p>{{ error }}</p>
    </div>

    <!-- Video encontrado -->
    <div v-else-if="info" class="flex flex-col gap-4">
      <!-- La vista puede poner aquí el reproductor en lugar de la miniatura -->
      <slot name="media">
        <div class="relative">
          <img
            v-if="info.thumbnail"
            :src="info.thumbnail"
            alt=""
            referrerpolicy="no-referrer"
            class="aspect-video w-full rounded-xl bg-pista object-cover"
          />
          <div
            v-else
            class="flex aspect-video w-full items-center justify-center rounded-xl bg-sutil"
          >
            <AppIcon name="ondas" class="size-12 text-texto-suave" />
          </div>
          <span
            v-if="duration"
            class="absolute right-2 bottom-2 rounded-md bg-black/75 px-1.5 py-0.5 text-sm font-semibold text-white tabular-nums"
            aria-hidden="true"
          >
            {{ duration }}
          </span>
        </div>
      </slot>
      <div class="flex flex-col gap-2">
        <h3 class="text-lg leading-snug font-semibold">{{ info.title }}</h3>
        <div class="flex flex-wrap gap-x-5 gap-y-1 text-texto-suave">
          <span v-if="info.channel" class="inline-flex items-center gap-1.5">
            <AppIcon name="user" class="size-4" />
            <span class="sr-only">Canal:</span> {{ info.channel }}
          </span>
          <span v-if="duration" class="inline-flex items-center gap-1.5">
            <AppIcon name="clock" class="size-4" />
            <span class="sr-only">Duración:</span> {{ duration }}
          </span>
        </div>
        <span
          v-if="info.creative_commons"
          class="inline-flex items-center gap-1.5 self-start rounded-full bg-exito-suave px-3 py-1 text-sm font-medium text-exito-texto"
        >
          <AppIcon name="licencia" class="size-4" />
          Licencia Creative Commons: permite reutilizarse
        </span>
      </div>
      <div
        v-if="info.too_long"
        class="flex gap-3 rounded-xl bg-aviso-suave p-4 text-aviso-texto"
        role="alert"
      >
        <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
        <p>
          Este video es muy largo para convertirlo completo: el máximo es {{ maxMinutes }} minutos. Ya marcamos
          <strong>Una parte</strong> en el paso 2 para que elijas el tramo que quieres.
        </p>
      </div>
      <p v-else class="inline-flex items-center gap-2 text-exito-texto">
        <AppIcon name="check" class="size-5" />
        {{ source === 'archivo' ? 'Archivo listo. Sigue con el paso 2.' : '¿Es este el video? Sigue con el paso 2.' }}
      </p>
    </div>

    <!-- Vacío -->
    <div
      v-else
      class="flex min-h-56 w-full flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed border-borde-fuerte px-5 py-8 text-center"
    >
      <AppIcon name="video" class="size-10 text-texto-suave" />
      <p class="font-medium text-texto">Aquí verás tu video</p>
      <p class="max-w-xs text-sm text-balance text-texto-suave">
        Te mostraremos la imagen, el título y la duración para que confirmes que es el correcto.
      </p>
      <button
        v-if="source !== 'archivo'"
        type="button"
        class="inline-flex min-h-12 items-center gap-2 rounded-xl border-2 border-borde bg-superficie px-4 font-semibold text-texto hover:border-borde-fuerte"
        @click="emit('example')"
      >
        <AppIcon name="ejemplo" class="size-5" />
        Probar con un video de ejemplo
      </button>
    </div>
  </section>
</template>
