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
    bar: 'border-t border-borde bg-superficie/95 backdrop-blur',
    primary: 'h-14 rounded-xl bg-primario text-lg font-semibold text-sobre-primario',
    // Descargar: teal, para que se distinga de Convertir
    download: 'h-14 rounded-xl bg-exito text-lg font-semibold text-sobre-exito',
    // Apagado: gris sobre gris, nunca gris sobre el acento
    off: 'h-14 rounded-xl bg-pista text-lg font-semibold text-texto-suave',
    track: 'h-2 overflow-hidden rounded-full bg-pista',
    fill: 'h-full rounded-full bg-primario',
    stripes: 'progress-indeterminate rounded-full',
    text: 'text-texto',
  },
  retro: {
    bar: 'retro-metal border-x-0 border-b-0',
    primary: 'retro-btn retro-btn-primary h-14 font-lcd text-3xl tracking-wide uppercase',
    download: 'retro-btn retro-btn-primary h-14 font-lcd text-3xl tracking-wide uppercase',
    off: 'retro-btn h-14 font-lcd text-3xl tracking-wide uppercase',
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
    <!-- Lista terminada: el ZIP con todos (cada video se descarga desde el paso 3) -->
    <template v-if="c.batch?.ended">
      <a
        v-if="c.batch.zipHref"
        :href="c.batch.zipHref"
        download
        class="flex w-full items-center justify-center gap-2"
        :class="s.download"
      >
        <AppIcon name="zip" class="size-6" />
        Descargar todo (ZIP)
      </a>
      <div v-else-if="c.batch.zipBusy" class="flex flex-col gap-2 py-1">
        <span :class="s.text">Armando el ZIP…</span>
        <div :class="s.track" aria-hidden="true"><div class="h-full w-full" :class="s.stripes" /></div>
      </div>
      <button
        v-else-if="c.batch.canZip"
        type="button"
        class="flex w-full items-center justify-center gap-2"
        :class="s.download"
        @click="c.requestZip"
      >
        <AppIcon name="zip" class="size-6" />
        Descargar todo en un ZIP
      </button>
      <p v-else class="py-2 text-center" :class="s.text">{{ c.batch.headline }}</p>
    </template>
    <a
      v-else-if="c.finished && c.result?.href"
      :href="c.result.href"
      download
      class="flex w-full items-center justify-center gap-2"
      :class="s.download"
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
      :class="c.canConvert ? s.primary : s.off"
      :disabled="!c.canConvert"
      @click="c.convert"
    >
      <template v-if="c.jobError || c.job?.status === 'failed'">Intentar de nuevo</template>
      <template v-else-if="c.listMode">
        {{ c.list.selectedCount === 1 ? 'Convertir 1 video' : `Convertir ${c.list.selectedCount} videos` }}
      </template>
      <template v-else>Convertir</template>
    </button>
  </div>
</template>
