<script setup lang="ts">
import { computed } from 'vue'
import { FORMAT_SHORT, useConverterState } from '../../composables/useConverter'
import { formatDuration } from '../../utils/youtube'

const c = useConverterState()

/** Texto principal de la pantalla (se desplaza si es largo). */
const message = computed(() => {
  if (c.batch?.ended) return c.batch.canZip ? `${c.batch.headline} Toca TODO EN ZIP` : c.batch.headline
  if (c.job?.status === 'finished') return '¡Tu archivo está listo! Toca DESCARGAR'
  if (c.job?.status === 'failed') return c.job.error ?? 'La conversión falló'
  if (c.connectionLost) return c.jobError ?? 'Se perdió la conexión'
  if (c.busy) return c.percentKnown ? `${c.stageText} ${c.percent}%` : c.stageText
  if (c.jobError) return c.jobError
  if (c.loading) return c.listMode ? 'Buscando la lista…' : 'Buscando tu video…'
  if (c.infoError) return c.infoError
  if (c.info && c.listMode) return `${c.info.title} · ${c.list.selectedCount} de ${c.list.items.length} videos marcados`
  if (c.info) return c.info.channel ? `${c.info.title} — ${c.info.channel}` : c.info.title
  return c.source === 'archivo' ? 'Elige un archivo para empezar' : 'Pega el enlace de un video para empezar'
})

const isError = computed(
  () => !!(c.infoError || c.jobError || c.job?.status === 'failed') && !c.loading && (!c.busy || c.connectionLost),
)

const digits = computed(() => {
  if (c.busy && c.percentKnown) return `${String(c.percent).padStart(3, ' ')}%`
  if (c.busy) return '- - -'
  if (c.batch?.ended) return `${c.batch.done}/${c.batch.total}`
  if (c.listMode && c.hasInfo) return `${c.list.selectedCount} VID`

  return c.info?.duration ? formatDuration(c.info.duration) : '--:--'
})

const selectedQuality = computed(() => c.qualityOptions.find((q) => q.value === c.quality)?.detail ?? '')
const scroll = computed(() => message.value.length > 30)
const done = computed(() => c.job?.status === 'finished' || !!c.batch?.ended)
const showBar = computed(() => c.busy || done.value)
const barWidth = computed(() => (done.value ? 100 : c.percent))
/** Sin porcentaje: los segmentos se encienden en ola */
const indeterminate = computed(() => c.busy && !c.percentKnown)
/** Arriba a la derecha: UPLOAD mientras se sube un archivo propio */
const badge = computed(() => (c.uploading ? 'UPLOAD' : (FORMAT_SHORT[c.format] ?? c.format.toUpperCase())))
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
        <span :class="c.hasInfo || c.busy ? 'lcd-text' : 'text-[#1d5a30]'">{{ badge }}</span>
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
    <div v-if="indeterminate" class="progress-indeterminate-lcd h-3" aria-hidden="true" />
    <div v-else class="flex h-3 gap-[2px]" aria-hidden="true">
      <span
        v-for="i in 30"
        :key="i"
        class="flex-1"
        :class="showBar && (i / 30) * 100 <= barWidth ? 'bg-[#3dff7a]' : 'bg-[#0f2a17]'"
      />
    </div>
  </div>
</template>
