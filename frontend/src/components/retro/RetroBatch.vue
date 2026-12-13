<script setup lang="ts">
import { Archive, CircleAlert, Download, Play, RotateCcw } from 'lucide-vue-next'
import { computed } from 'vue'
import { useConverterState } from '../../composables/useConverter'

/** Paso 3 con una lista, skin retro: convertir, avance de cada video, descargas y ZIP. */
const c = useConverterState()
const emit = defineEmits<{ reset: [] }>()

const b = computed(() => c.batch)
const count = computed(() => c.list.selectedCount)
const help = 'text-[0.95rem] text-[#c3cddb]'
const big = 'retro-btn h-14 min-w-44 px-5 font-lcd text-3xl tracking-wide uppercase'
</script>

<template>
  <!-- Antes de empezar: en el celular, Convertir está en la barra fija de abajo -->
  <template v-if="!b">
    <div class="flex flex-wrap gap-2 max-sm:hidden">
      <button type="button" :class="big" class="retro-btn-primary" :disabled="!c.canConvert" @click="c.convert">
        <Play class="size-6" :fill="c.canConvert ? 'currentColor' : 'none'" />
        {{ c.jobError ? 'Reintentar' : count === 1 ? 'Convertir 1' : `Convertir ${count}` }}
      </button>
    </div>
    <p v-if="c.blockedReason" :class="help">{{ c.blockedReason }}</p>
    <p v-else-if="!c.busy" :class="help">Los videos se convierten de a uno, con el mismo formato y calidad.</p>
  </template>

  <template v-else>
    <!-- ZIP con todos -->
    <div v-if="b.canZip" class="flex flex-wrap gap-2 max-sm:hidden">
      <a v-if="b.zipHref" :href="b.zipHref" download :class="big" class="retro-btn-primary">
        <Archive class="size-6" />
        Bajar ZIP
      </a>
      <button v-else type="button" :class="big" class="retro-btn-primary" :disabled="b.zipBusy" @click="c.requestZip">
        <Archive class="size-6" />
        {{ b.zipBusy ? 'Armando ZIP…' : 'Todo en ZIP' }}
      </button>
    </div>
    <p v-if="b.zipHref" :class="help">
      {{ b.zipFileName }}<template v-if="b.zipSizeText"> · {{ b.zipSizeText }}</template>
      <template v-if="b.zipExpiresText"> · Disponible hasta las {{ b.zipExpiresText }}.</template>
    </p>
    <p v-if="b.zipError" role="alert" class="flex gap-2 border-2 border-[#7a2a2a] bg-[#2a0f12] p-2 text-[#ffc9c2]">
      <CircleAlert class="mt-0.5 size-5 shrink-0" />
      {{ b.zipError }}
    </p>

    <!-- Cada video -->
    <ul class="retro-inset flex max-h-96 flex-col overflow-y-auto p-1" aria-label="Avance de cada video">
      <li v-for="item in b.items" :key="item.key" class="flex items-center gap-3 px-2 py-1.5">
        <span class="lcd-text w-7 shrink-0 text-right font-lcd text-xl tabular-nums">
          {{ String(item.number).padStart(2, '0') }}
        </span>
        <span class="flex min-w-0 flex-1 flex-col">
          <span class="truncate">{{ item.title }}</span>
          <span
            class="font-lcd text-lg leading-tight"
            :class="item.state === 'error' || item.state === 'vencido' ? 'text-[#ff8a7a]' : 'lcd-text'"
          >
            {{ item.stateText }}<template v-if="item.working"> {{ item.percent }}%</template>
            <template v-if="item.sizeText"> · {{ item.sizeText }}</template>
          </span>
        </span>
        <a v-if="item.href" :href="item.href" download class="retro-btn h-12 px-3 font-lcd text-xl uppercase">
          <Download class="size-5" />
          <span class="max-sm:sr-only">Bajar</span>
          <span class="sr-only">{{ item.title }}</span>
        </a>
      </li>
    </ul>

    <p v-if="!b.ended" :class="help">Puedes bajar cada video apenas esté listo. Si recargas, retomamos donde iba.</p>
    <button
      v-else
      type="button"
      class="retro-btn h-14 self-start px-5 font-lcd text-2xl tracking-wide uppercase"
      @click="emit('reset')"
    >
      <RotateCcw class="size-5" />
      Otra cosa
    </button>
  </template>
</template>
