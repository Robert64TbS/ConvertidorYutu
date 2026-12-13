<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/**
 * Celular: barra fija abajo con la acción principal (Convertir, progreso o Descargar),
 * para no tener que bajar hasta el paso 3. En pantallas grandes no se muestra.
 */
const props = defineProps<{ variant: 'clasico' | 'retro' }>()
const c = useConverterState()

const styles = {
  clasico: {
    bar: 'border-t border-slate-200 bg-white/95 backdrop-blur dark:border-slate-800 dark:bg-slate-900/95',
    primary:
      'h-14 rounded-xl bg-indigo-600 text-lg font-semibold text-white disabled:bg-slate-300 disabled:text-slate-600 dark:disabled:bg-slate-800 dark:disabled:text-slate-400',
    track: 'h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800',
    fill: 'h-full rounded-full bg-indigo-600',
    stripes: 'progress-indeterminate rounded-full',
    text: 'text-slate-700 dark:text-slate-300',
  },
  retro: {
    bar: 'retro-metal border-x-0 border-b-0',
    primary: 'retro-btn retro-btn-primary h-14 font-lcd text-3xl tracking-wide uppercase',
    track: 'retro-inset h-3',
    fill: 'h-full bg-[#3dff7a]',
    stripes: 'progress-indeterminate-lcd',
    text: 'font-lcd text-xl text-[#c3cddb]',
  },
}
const s = styles[props.variant]
</script>

<template>
  <div v-if="c.hasInfo || c.busy || c.finished" class="fixed inset-x-0 bottom-0 z-20 p-3 sm:hidden" :class="s.bar">
    <a
      v-if="c.finished && c.result?.href"
      :href="c.result.href"
      download
      class="flex w-full items-center justify-center gap-2"
      :class="s.primary"
    >
      <AppIcon name="download" class="size-6" />
      Descargar
    </a>
    <div v-else-if="c.busy" class="flex flex-col gap-2 py-1">
      <div class="flex justify-between" :class="s.text">
        <span>{{ c.stageText }}</span>
        <span v-if="c.percentKnown" class="tabular-nums">{{ c.percent }}%</span>
      </div>
      <div :class="s.track" aria-hidden="true">
        <div v-if="c.percentKnown" :class="s.fill" :style="{ width: `${c.percent}%` }" />
        <div v-else class="h-full w-full" :class="s.stripes" />
      </div>
    </div>
    <button
      v-else
      type="button"
      class="flex w-full items-center justify-center gap-2"
      :class="s.primary"
      :disabled="!c.canConvert"
      @click="c.convert"
    >
      {{ c.jobError || c.job?.status === 'failed' ? 'Intentar de nuevo' : 'Convertir' }}
    </button>
  </div>
</template>
