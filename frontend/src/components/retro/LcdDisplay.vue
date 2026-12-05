<script setup lang="ts">
import { computed } from 'vue'
import { useConverterState } from '../../composables/useConverter'
import { formatDuration } from '../../utils/youtube'

const c = useConverterState()

const percent = computed(() => Math.round(Math.min(100, Math.max(0, c.job?.progress ?? 0))))

/** Texto principal de la pantalla (se desplaza si es largo). */
const message = computed(() => {
  if (c.job?.status === 'finished') return '¡Tu archivo está listo! Toca DESCARGAR'
  if (c.job?.status === 'failed') return c.job.error ?? 'La conversión falló'
  if (c.busy) {
    if (c.job?.stage === 'converting') return 'Convirtiendo el archivo… no cierres la página'
    if (c.job?.stage === 'downloading') return `Descargando el video… ${percent.value}%`
    return 'Preparando…'
  }
  if (c.jobError) return c.jobError
  if (c.loading) return 'Buscando tu video…'
  if (c.infoError) return c.infoError
  if (c.info) return c.info.channel ? `${c.info.title} — ${c.info.channel}` : c.info.title
  return 'Pega el enlace de un video para empezar'
})

const isError = computed(
  () => !!(c.infoError || c.jobError || c.job?.status === 'failed') && !c.loading && !c.busy,
)

const digits = computed(() => {
  if (c.busy && c.job?.stage === 'downloading') return `${String(percent.value).padStart(3, ' ')}%`
  return c.info?.duration ? formatDuration(c.info.duration) : '--:--'
})

const selectedQuality = computed(() => c.qualityOptions.find((q) => q.value === c.quality)?.detail ?? '')
const scroll = computed(() => message.value.length > 30)
const showBar = computed(() => c.busy || c.job?.status === 'finished')
const barWidth = computed(() =>
  c.job?.status === 'finished' || c.job?.stage === 'converting' ? 100 : percent.value,
)
</script>

<template>
  <div class="retro-inset lcd-screen flex min-h-[9.5rem] min-w-0 flex-col justify-between gap-2 p-3 font-lcd">
    <!-- Lectores de pantalla: el mismo mensaje, sin animación -->
    <p class="sr-only" aria-live="polite">{{ message }}</p>

    <div class="flex items-start justify-between gap-3" aria-hidden="true">
      <span class="lcd-text text-6xl leading-none tabular-nums" :class="{ 'animate-pulse': c.loading }">
        {{ digits }}
      </span>
      <div class="flex flex-col items-end gap-1 text-xl leading-none">
        <span :class="c.hasInfo ? 'lcd-text' : 'text-[#1d5a30]'">{{ c.format.toUpperCase() }}</span>
        <span :class="selectedQuality ? 'lcd-text' : 'text-[#1d5a30]'">{{ selectedQuality || '--- kbps' }}</span>
        <!-- Ecualizador: se mueve mientras se convierte -->
        <span class="mt-1 flex h-5 items-end gap-0.5">
          <span
            v-for="i in 8"
            :key="i"
            class="w-1.5 origin-bottom bg-[#3dff7a]"
            :class="c.busy ? 'animate-eq h-full' : 'h-1 opacity-40'"
            :style="c.busy ? { animationDelay: `${(i * 137) % 600}ms` } : undefined"
          />
        </span>
      </div>
    </div>

    <!-- Mensaje -->
    <div class="overflow-hidden text-2xl leading-tight whitespace-nowrap" aria-hidden="true">
      <div v-if="scroll" class="animate-marquee flex w-max" :class="isError ? 'text-[#ff8a7a]' : 'lcd-text'">
        <span class="pr-16">{{ message }}</span>
        <span class="pr-16">{{ message }}</span>
      </div>
      <div v-else class="truncate" :class="isError ? 'text-[#ff8a7a]' : 'lcd-text'">{{ message }}</div>
    </div>

    <!-- Barra de progreso en segmentos -->
    <div class="flex h-3 gap-[2px]" aria-hidden="true">
      <span
        v-for="i in 30"
        :key="i"
        class="flex-1"
        :class="showBar && (i / 30) * 100 <= barWidth ? 'bg-[#3dff7a]' : 'bg-[#0f2a17]'"
      />
    </div>
  </div>
</template>
