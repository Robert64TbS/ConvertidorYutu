<script setup lang="ts">
import { ArrowRightFromLine, ArrowRightToLine, CircleAlert, Headphones, Pause, Play, ZoomIn, ZoomOut } from 'lucide-vue-next'
import { SliderRange, SliderRoot, SliderThumb, SliderTrack } from 'reka-ui'
import { ref } from 'vue'
import { useClipPlayer } from '../../composables/useClipPlayer'
import { useConverterState } from '../../composables/useConverter'
import { formatClock } from '../../utils/youtube'

/** Skin retro: el mismo reproductor para elegir la parte, con aspecto de pantalla LCD. */
const c = useConverterState()
const container = ref<HTMLElement>()
const p = useClipPlayer(container)

const btn = 'retro-btn h-14 px-3 font-lcd text-2xl tracking-wide uppercase'
</script>

<template>
  <div class="flex flex-col gap-3">
    <div class="retro-inset relative aspect-video w-full overflow-hidden">
      <div ref="container" class="size-full" />
      <div
        v-if="!p.ready.value && !p.problem.value"
        class="lcd-text absolute inset-0 flex items-center justify-center font-lcd text-2xl"
      >
        Cargando el video…
      </div>
      <img
        v-if="p.problem.value && c.info?.thumbnail"
        :src="c.info.thumbnail"
        alt=""
        referrerpolicy="no-referrer"
        class="absolute inset-0 size-full object-cover opacity-60"
      />
    </div>

    <p v-if="p.problem.value" role="alert" class="flex gap-3 border-2 border-[#7a5a1f] bg-[#2a200c] p-3 text-[#ffe2a8]">
      <CircleAlert class="mt-0.5 size-5 shrink-0" />
      <span v-if="p.problem.value === 'bloqueado'">
        Quien subió este video no deja verlo fuera de YouTube. Escribe los tiempos en
        <strong class="text-white">Desde</strong> y <strong class="text-white">Hasta</strong>.
      </span>
      <span v-else>
        No pudimos cargar el reproductor. Escribe los tiempos en <strong class="text-white">Desde</strong> y
        <strong class="text-white">Hasta</strong>.
      </span>
    </p>

    <template v-else>
      <p class="text-[0.95rem] text-[#c3cddb]">
        Dale a <strong class="text-white">Reproducir</strong> y toca <strong class="text-white">Empezar aquí</strong> y
        <strong class="text-white">Terminar aquí</strong> en los momentos que quieras. También puedes mover los
        marcadores de la barra.
      </p>

      <div class="retro-inset flex flex-col gap-1 px-4 py-2">
        <SliderRoot
          v-model="p.range.value"
          :min="p.sliderMin.value"
          :max="p.sliderMax.value"
          :step="1"
          :min-steps-between-thumbs="1"
          :disabled="c.busy"
          aria-label="Parte del video"
          class="relative flex h-12 w-full touch-none items-center select-none data-[disabled]:opacity-60"
        >
          <SliderTrack class="relative h-3 grow bg-[#0f2a17]">
            <SliderRange class="absolute h-full bg-[#3dff7a]" />
          </SliderTrack>
          <span
            v-if="p.duration.value"
            class="pointer-events-none absolute top-1/2 h-6 w-0.5 -translate-y-1/2 bg-[#ffd84a]"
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
            class="retro-btn block h-8 w-5 cursor-grab focus-visible:ring-2 focus-visible:ring-[#ffd84a] focus-visible:outline-none active:cursor-grabbing"
          />
        </SliderRoot>
        <div class="flex justify-between font-lcd text-xl tabular-nums" aria-hidden="true">
          <span class="lcd-text">{{ formatClock(p.range.value[0] ?? 0) }}</span>
          <span class="text-[#ffd84a]">▶ {{ p.currentText.value }}</span>
          <span class="lcd-text">{{ formatClock(p.range.value[1] ?? 0) }}</span>
        </div>
        <div class="flex flex-wrap items-center justify-between gap-2">
          <p class="text-[0.95rem] text-[#c3cddb] max-sm:hidden">Flechas: 1 segundo · Shift + flechas: 10 segundos</p>
          <button
            v-if="p.canZoom.value"
            type="button"
            class="retro-btn h-12 px-3 font-lcd text-xl tracking-wide uppercase"
            :class="{ 'retro-btn-pressed': p.zoomed.value }"
            :aria-pressed="p.zoomed.value"
            @click="p.toggleZoom"
          >
            <component :is="p.zoomed.value ? ZoomOut : ZoomIn" class="size-5" />
            {{ p.zoomed.value ? 'Ver todo' : 'Acercar' }}
          </button>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-2">
        <button type="button" :class="btn" :disabled="!p.ready.value" @click="p.togglePlay">
          <component :is="p.playing.value ? Pause : Play" class="size-5" />
          {{ p.playing.value ? 'Pausar' : 'Reproducir' }}
        </button>
        <button type="button" :class="btn" :disabled="!p.ready.value || !c.clip || c.busy" @click="p.playClip">
          <Headphones class="size-5" />
          Escuchar mi parte
        </button>
        <button type="button" :class="btn" :disabled="!p.ready.value || c.busy" @click="p.markStart">
          <ArrowRightFromLine class="size-5" />
          Empezar aquí
        </button>
        <button type="button" :class="btn" :disabled="!p.ready.value || c.busy" @click="p.markEnd">
          <ArrowRightToLine class="size-5" />
          Terminar aquí
        </button>
      </div>
    </template>
  </div>
</template>
