<script setup lang="ts">
import { computed } from 'vue'
import { PART_OPTIONS, useConverterState, type PartChoice } from '../composables/useConverter'
import { formatDuration } from '../utils/youtube'
import AppIcon from './AppIcon.vue'
import OptionGroup, { type Option } from './OptionGroup.vue'

/** Paso 2, skin clásica: convertir todo el video o solo una parte (desde / hasta). */
const c = useConverterState()

const options: Option<PartChoice>[] = PART_OPTIONS.map((o) => ({
  ...o,
  icon: o.value === 'todo' ? 'video' : 'scissors',
}))

const part = computed({
  get: () => c.part as PartChoice | null,
  set: (v) => {
    if (v) c.part = v
  },
})

const durationText = computed(() => formatDuration(c.info?.duration ?? null))
const inputClass = computed(() => [
  'h-12 w-full rounded-xl border bg-white px-4 text-base tabular-nums text-slate-900 dark:bg-slate-900 dark:text-slate-100',
  c.clipError
    ? 'border-red-400 dark:border-red-700'
    : 'border-slate-300 focus:border-indigo-500 dark:border-slate-700 dark:focus:border-indigo-400',
])
</script>

<template>
  <div class="flex flex-col gap-3">
    <OptionGroup
      v-model="part"
      legend="¿Qué parte quieres?"
      name="parte"
      :options="options"
      :disabled="!c.hasInfo || c.busy"
    />

    <div v-if="c.hasInfo && c.part === 'parte'" class="flex flex-col gap-3">
      <div class="grid grid-cols-2 gap-3">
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
        <p v-else-if="c.clip" class="text-sm text-emerald-700 dark:text-emerald-400">
          Tu parte dura {{ c.clipLengthText }}.
        </p>
      </div>
    </div>
  </div>
</template>
