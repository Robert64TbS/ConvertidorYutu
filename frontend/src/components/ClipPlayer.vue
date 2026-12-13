<script setup lang="ts">
import { SliderRange, SliderRoot, SliderThumb, SliderTrack } from 'reka-ui'
import { ref } from 'vue'
import { useClipPlayer } from '../composables/useClipPlayer'
import { useConverterState } from '../composables/useConverter'
import { formatClock } from '../utils/youtube'
import AppIcon from './AppIcon.vue'

/** Skin clásica: video (de YouTube o archivo propio) con barra de inicio/final y botones para marcar la parte. */
const c = useConverterState()
const container = ref<HTMLElement>()
const p = useClipPlayer(container)

const secondary =
  'inline-flex min-h-12 items-center justify-center gap-2 rounded-xl border-2 border-slate-200 bg-white px-3 font-semibold text-slate-800 hover:border-slate-300 focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100 dark:hover:border-slate-600 dark:focus-visible:ring-offset-slate-900'
</script>

<template>
  <div class="flex flex-col gap-4">
    <!-- Video -->
    <div class="relative aspect-video w-full overflow-hidden rounded-xl bg-slate-900">
      <div ref="container" class="size-full" />
      <div
        v-if="!p.ready.value && !p.problem.value"
        class="absolute inset-0 flex items-center justify-center text-slate-300"
      >
        Cargando el video…
      </div>
      <img
        v-if="p.problem.value && c.info?.thumbnail"
        :src="c.info.thumbnail"
        alt=""
        referrerpolicy="no-referrer"
        class="absolute inset-0 size-full object-cover"
      />
    </div>

    <p
      v-if="p.problem.value"
      role="alert"
      class="flex gap-3 rounded-xl bg-amber-50 p-4 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
    >
      <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
      <span v-if="p.problem.value === 'bloqueado'">
        Quien subió este video no deja verlo fuera de YouTube. Escribe los tiempos en los campos
        <strong>Desde</strong> y <strong>Hasta</strong> del paso 2.
      </span>
      <span v-else>
        No pudimos cargar el reproductor. Escribe los tiempos en los campos <strong>Desde</strong> y
        <strong>Hasta</strong> del paso 2.
      </span>
    </p>

    <template v-else>
      <p class="text-sm text-slate-600 dark:text-slate-400">
        Dale a <strong>Reproducir</strong> y toca <strong>Empezar aquí</strong> y <strong>Terminar aquí</strong> en
        los momentos que quieras. También puedes mover los círculos de la barra.
      </p>

      <!-- Barra con inicio y final -->
      <div class="flex flex-col gap-1">
        <SliderRoot
          v-model="p.range.value"
          :min="p.sliderMin.value"
          :max="p.sliderMax.value"
          :step="1"
          :min-steps-between-thumbs="1"
          :disabled="c.busy"
          aria-label="Parte del video"
          class="relative flex h-12 w-full touch-none items-center select-none data-[disabled]:opacity-50"
        >
          <SliderTrack class="relative h-2 grow rounded-full bg-slate-200 dark:bg-slate-700">
            <SliderRange class="absolute h-full rounded-full bg-indigo-600 dark:bg-indigo-400" />
          </SliderTrack>
          <!-- Momento actual del video -->
          <span
            v-if="p.duration.value"
            class="pointer-events-none absolute top-1/2 h-5 w-0.5 -translate-y-1/2 bg-slate-900 dark:bg-white"
            v-show="p.currentTime.value >= p.sliderMin.value && p.currentTime.value <= p.sliderMax.value"
            :style="{
              left: `${((p.currentTime.value - p.sliderMin.value) / Math.max(1, p.sliderMax.value - p.sliderMin.value)) * 100}%`,
            }"
            aria-hidden="true"
          />
          <SliderThumb
            v-for="(label, i) in ['Inicio de la parte', 'Final de la parte']"
            :key="label"
            :aria-label="label"
            :aria-valuetext="formatClock(p.range.value[i] ?? 0)"
            class="block size-7 cursor-grab rounded-full border-4 border-indigo-600 bg-white shadow focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 focus-visible:outline-none active:cursor-grabbing dark:border-indigo-400 dark:focus-visible:ring-offset-slate-900"
          />
        </SliderRoot>
        <div class="flex justify-between text-sm text-slate-600 tabular-nums dark:text-slate-400">
          <span>Desde {{ formatClock(p.range.value[0] ?? 0) }}</span>
          <span>Vas en {{ p.currentText.value }}</span>
          <span>Hasta {{ formatClock(p.range.value[1] ?? 0) }}</span>
        </div>
        <!-- Videos largos: acercar la barra alrededor de la parte para ajustar al segundo -->
        <div class="flex flex-wrap items-center justify-between gap-2">
          <p class="text-sm text-slate-600 max-sm:hidden dark:text-slate-400">
            Flechas: mover 1 segundo · Shift + flechas: 10 segundos
          </p>
          <button
            v-if="p.canZoom.value"
            type="button"
            class="inline-flex min-h-12 items-center gap-2 rounded-xl px-3 font-medium text-indigo-700 hover:bg-indigo-50 dark:text-indigo-300 dark:hover:bg-indigo-950"
            :aria-pressed="p.zoomed.value"
            @click="p.toggleZoom"
          >
            <AppIcon :name="p.zoomed.value ? 'alejar' : 'acercar'" class="size-5" />
            {{ p.zoomed.value ? 'Ver todo el video' : 'Acercar la barra' }}
          </button>
        </div>
      </div>

      <!-- Botones -->
      <div class="grid grid-cols-2 gap-2">
        <button type="button" :class="secondary" :disabled="!p.ready.value" @click="p.togglePlay">
          <AppIcon :name="p.playing.value ? 'pause' : 'play'" class="size-5" />
          {{ p.playing.value ? 'Pausar' : 'Reproducir' }}
        </button>
        <button type="button" :class="secondary" :disabled="!p.ready.value || !c.clip || c.busy" @click="p.playClip">
          <AppIcon name="escuchar" class="size-5" />
          Escuchar mi parte
        </button>
        <button type="button" :class="secondary" :disabled="!p.ready.value || c.busy" @click="p.markStart">
          <AppIcon name="marcar-inicio" class="size-5" />
          Empezar aquí
        </button>
        <button type="button" :class="secondary" :disabled="!p.ready.value || c.busy" @click="p.markEnd">
          <AppIcon name="marcar-final" class="size-5" />
          Terminar aquí
        </button>
      </div>
    </template>
  </div>
</template>
