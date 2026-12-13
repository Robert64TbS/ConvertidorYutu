<script setup lang="ts">
import { computed } from 'vue'
import { useConverterState, type PartChoice } from '../composables/useConverter'
import { formatClock, formatDuration } from '../utils/youtube'
import AppIcon from './AppIcon.vue'

/** Paso 2, skin clásica: todo el video, un capítulo o una parte (desde / hasta). */
const c = useConverterState()

const durationText = computed(() => formatDuration(c.info?.duration ?? null))
const inputClass = computed(() => [
  'h-12 w-full rounded-xl border bg-white px-4 text-base tabular-nums text-slate-900 dark:bg-slate-900 dark:text-slate-100',
  c.clipError
    ? 'border-red-400 dark:border-red-700'
    : 'border-slate-300 focus:border-indigo-500 dark:border-slate-700 dark:focus:border-indigo-400',
])

function choose(value: PartChoice) {
  if (!c.hasInfo || c.busy) return
  c.part = value
}
</script>

<template>
  <div class="flex flex-col gap-4">
    <!-- Control segmentado -->
    <div class="flex flex-col gap-3">
      <span id="parte-titulo" class="font-semibold text-slate-900 dark:text-slate-100">¿Qué parte del video?</span>
      <div
        role="radiogroup"
        aria-labelledby="parte-titulo"
        class="grid gap-1 rounded-xl bg-slate-100 p-1 dark:bg-slate-800"
        :class="c.partOptions.length === 3 ? 'grid-cols-3' : 'grid-cols-2'"
      >
        <button
          v-for="option in c.partOptions"
          :key="option.value"
          type="button"
          role="radio"
          :aria-checked="c.part === option.value"
          :disabled="!c.hasInfo || c.busy"
          class="min-h-12 rounded-lg px-2 font-semibold transition-colors disabled:opacity-50"
          :class="
            c.part === option.value
              ? 'bg-white text-indigo-700 shadow-sm dark:bg-slate-900 dark:text-indigo-300'
              : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white'
          "
          @click="choose(option.value)"
        >
          {{ option.label }}
        </button>
      </div>
    </div>

    <!-- Capítulos -->
    <div v-if="c.hasInfo && c.part === 'capitulo'" class="flex flex-col gap-2">
      <p class="text-sm text-slate-600 dark:text-slate-400">
        <AppIcon name="capitulos" class="mr-1 inline size-4 align-[-2px]" />
        Capítulos · toca uno para convertir solo esa parte
      </p>
      <ul class="flex max-h-72 flex-col gap-1 overflow-y-auto" aria-label="Capítulos">
        <li v-for="(chapter, i) in c.chapters" :key="i">
          <button
            type="button"
            :aria-pressed="c.chapterIndex === i"
            :disabled="c.busy"
            class="flex min-h-12 w-full items-center gap-3 rounded-xl border-2 px-3 py-2 text-left transition-colors disabled:opacity-50"
            :class="
              c.chapterIndex === i
                ? 'border-indigo-600 bg-indigo-50 dark:border-indigo-400 dark:bg-indigo-950/60'
                : 'border-transparent hover:bg-slate-100 dark:hover:bg-slate-800'
            "
            @click="c.selectChapter(i)"
          >
            <span class="w-14 shrink-0 text-sm text-slate-600 tabular-nums dark:text-slate-400">
              {{ formatClock(chapter.start) }}
            </span>
            <span class="flex-1 font-medium">{{ chapter.title }}</span>
            <span class="shrink-0 text-sm text-slate-600 tabular-nums dark:text-slate-400">
              {{ formatDuration(chapter.end - chapter.start) }}
            </span>
          </button>
        </li>
      </ul>
    </div>

    <!-- Una parte: desde / hasta -->
    <div v-if="c.hasInfo && c.part === 'parte'" class="flex flex-col gap-3">
      <div class="grid grid-cols-[1fr_1fr_auto] items-end gap-3">
        <label class="flex flex-col gap-1">
          <span class="font-medium text-slate-800 dark:text-slate-200">Desde</span>
          <input
            v-model="c.startText"
            type="text"
            inputmode="decimal"
            autocomplete="off"
            placeholder="0:00"
            :disabled="c.busy"
            :aria-invalid="!!c.clipError || undefined"
            aria-describedby="recorte-ayuda recorte-estado"
            :class="inputClass"
          />
        </label>
        <label class="flex flex-col gap-1">
          <span class="font-medium text-slate-800 dark:text-slate-200">Hasta</span>
          <input
            v-model="c.endText"
            type="text"
            inputmode="decimal"
            autocomplete="off"
            :placeholder="durationText || '3:30'"
            :disabled="c.busy"
            :aria-invalid="!!c.clipError || undefined"
            aria-describedby="recorte-ayuda recorte-estado"
            :class="inputClass"
          />
        </label>
        <div class="flex h-12 flex-col justify-center px-1">
          <span class="text-sm text-slate-600 dark:text-slate-400">Dura</span>
          <span class="font-semibold tabular-nums">{{ c.clipLengthText || '–' }}</span>
        </div>
      </div>
      <p id="recorte-ayuda" class="text-sm text-slate-600 dark:text-slate-400">
        Escribe minutos y segundos, por ejemplo <strong>1:30</strong>.
        <template v-if="durationText">El video dura {{ durationText }}.</template>
        <template v-if="c.info?.too_long"> Puedes guardar hasta {{ c.maxMinutes }} minutos.</template>
      </p>
      <div id="recorte-estado" aria-live="polite">
        <p
          v-if="c.clipError"
          class="flex gap-2 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700 dark:bg-red-950 dark:text-red-300"
        >
          <AppIcon name="alert" class="mt-0.5 size-4 shrink-0" />
          {{ c.clipError }}
        </p>
      </div>
    </div>
  </div>
</template>
