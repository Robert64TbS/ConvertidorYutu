<script setup lang="ts">
import { computed } from 'vue'
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/** Paso 3 con una lista, skin clásica: convertir, avance de cada video, descargas y ZIP. */
const c = useConverterState()
const emit = defineEmits<{ reset: [] }>()

const b = computed(() => c.batch)
const count = computed(() => c.list.selectedCount)
// En el celular, el botón principal está en la barra fija de abajo
const primary =
  'inline-flex h-14 items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 text-lg font-semibold text-white hover:bg-indigo-700 max-sm:hidden'
const secondary =
  'inline-flex min-h-12 items-center justify-center gap-2 rounded-xl border border-slate-300 px-4 font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800'
</script>

<template>
  <div class="flex flex-col gap-4">
    <!-- Se perdió la conexión -->
    <div v-if="c.connectionLost" class="flex flex-col gap-3">
      <div class="flex gap-3 rounded-xl bg-amber-50 p-4 text-amber-800 dark:bg-amber-950 dark:text-amber-300" role="alert">
        <AppIcon name="sin-conexion" class="mt-0.5 size-5 shrink-0" />
        <p>{{ c.jobError }}</p>
      </div>
      <button
        type="button"
        class="inline-flex h-14 items-center justify-center gap-2 rounded-xl border-2 border-slate-300 px-6 font-semibold hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
        @click="c.retryPolling"
      >
        <AppIcon name="refresh" class="size-5" />
        Intentar de nuevo
      </button>
    </div>

    <!-- En proceso o terminado -->
    <template v-else-if="b">
      <div class="flex flex-col gap-2">
        <p
          class="inline-flex items-center gap-2 font-semibold"
          :class="b.ended ? 'text-lg text-emerald-700 dark:text-emerald-400' : ''"
          aria-live="polite"
        >
          <AppIcon v-if="b.ended" name="check" class="size-6" />
          {{ b.headline }}
        </p>
        <template v-if="!b.ended">
          <div
            class="h-3 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800"
            role="progressbar"
            aria-valuemin="0"
            aria-valuemax="100"
            :aria-valuenow="c.percent"
            :aria-valuetext="c.stageText"
          >
            <div class="h-full rounded-full bg-indigo-600 transition-[width] duration-500" :style="{ width: `${c.percent}%` }" />
          </div>
          <p class="text-sm text-slate-600 dark:text-slate-400">
            Los videos se convierten de a uno. Puedes descargar cada uno apenas esté listo.
          </p>
        </template>
      </div>

      <!-- ZIP con todos -->
      <div v-if="b.canZip" class="flex flex-col gap-2">
        <a v-if="b.zipHref" :href="b.zipHref" download :class="primary">
          <AppIcon name="zip" class="size-6" />
          Descargar todo (ZIP)
        </a>
        <div v-else-if="b.zipBusy" class="flex flex-col gap-2">
          <span class="font-medium" aria-live="polite">Armando el ZIP…</span>
          <div class="h-3 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800" aria-hidden="true">
            <div class="progress-indeterminate h-full w-full rounded-full" />
          </div>
        </div>
        <button v-else type="button" :class="primary" @click="c.requestZip">
          <AppIcon name="zip" class="size-6" />
          Descargar todo en un ZIP
        </button>
        <p v-if="b.zipHref" class="text-sm text-slate-600 dark:text-slate-400">
          {{ b.zipFileName }}<template v-if="b.zipSizeText"> · {{ b.zipSizeText }}</template>
          <template v-if="b.zipExpiresText"> · Disponible hasta las {{ b.zipExpiresText }}.</template>
        </p>
        <p v-if="b.zipError" class="flex gap-2 text-sm text-red-700 dark:text-red-300" role="alert">
          <AppIcon name="alert" class="mt-0.5 size-4 shrink-0" />
          {{ b.zipError }}
        </p>
      </div>

      <!-- Cada video -->
      <ul class="flex max-h-96 flex-col divide-y divide-slate-200 overflow-y-auto dark:divide-slate-800" aria-label="Avance de cada video">
        <li v-for="item in b.items" :key="item.key" class="flex items-center gap-3 py-2">
          <span class="w-6 shrink-0 text-right text-sm text-slate-600 tabular-nums dark:text-slate-400">{{ item.number }}</span>
          <span class="flex min-w-0 flex-1 flex-col gap-1">
            <span class="truncate font-medium">{{ item.title }}</span>
            <span
              class="text-sm"
              :class="
                item.state === 'listo'
                  ? 'text-emerald-700 dark:text-emerald-400'
                  : item.state === 'error' || item.state === 'vencido'
                    ? 'text-red-700 dark:text-red-300'
                    : 'text-slate-600 dark:text-slate-400'
              "
            >
              {{ item.stateText }}<template v-if="item.working"> · {{ item.percent }}%</template>
              <template v-if="item.sizeText"> · {{ item.sizeText }}</template>
            </span>
            <span v-if="item.working" class="h-1.5 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800" aria-hidden="true">
              <span class="block h-full rounded-full bg-indigo-600" :style="{ width: `${item.percent}%` }" />
            </span>
          </span>
          <a
            v-if="item.href"
            :href="item.href"
            download
            class="inline-flex size-12 shrink-0 items-center justify-center rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
          >
            <AppIcon name="download" class="size-5" />
            <span class="sr-only">Descargar {{ item.title }}</span>
          </a>
        </li>
      </ul>

      <button v-if="b.ended" type="button" :class="secondary" @click="emit('reset')">
        <AppIcon name="refresh" class="size-5" />
        Convertir otra cosa
      </button>
    </template>

    <!-- Listo para convertir / error -->
    <template v-else>
      <div v-if="c.jobError" class="flex gap-3 rounded-xl bg-red-50 p-4 text-red-700 dark:bg-red-950 dark:text-red-300" role="alert">
        <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
        <p>{{ c.jobError }}</p>
      </div>
      <button
        type="button"
        :class="primary"
        class="disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-600 dark:disabled:bg-slate-800 dark:disabled:text-slate-400"
        :disabled="!c.canConvert"
        @click="c.convert"
      >
        {{ count === 1 ? 'Convertir 1 video' : `Convertir ${count} videos` }}
      </button>
      <p v-if="c.blockedReason" class="text-sm text-slate-600 dark:text-slate-400">{{ c.blockedReason }}</p>
    </template>
  </div>
</template>
