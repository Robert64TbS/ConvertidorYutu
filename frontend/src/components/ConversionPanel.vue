<script setup lang="ts">
import { computed } from 'vue'
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'
import ResultCard from './ResultCard.vue'

/** Paso 3, skin clásica: convertir, progreso y archivo listo. */
const c = useConverterState()
const emit = defineEmits<{ reset: [] }>()

const failed = computed(() => c.job?.status === 'failed')
const message = computed(() => c.jobError ?? (failed.value ? c.job?.error : null))
// En el celular, el botón principal está en la barra fija de abajo (un solo botón de acento a la vez)
const primary =
  'inline-flex h-14 items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 text-lg font-semibold text-white hover:bg-indigo-700 max-sm:hidden'
</script>

<template>
  <div class="flex flex-col gap-4">
    <!-- Listo -->
    <div v-if="c.finished" class="flex flex-col gap-3">
      <p
        class="inline-flex items-center gap-2 text-lg font-semibold text-emerald-700 dark:text-emerald-400"
        aria-live="polite"
      >
        <AppIcon name="check" class="size-6" />
        ¡Tu archivo está listo!
      </p>
      <ResultCard />
      <a v-if="c.result?.href" :href="c.result.href" download :class="primary">
        <AppIcon name="download" class="size-6" />
        Descargar
      </a>
      <p class="text-sm text-slate-600 dark:text-slate-400">
        Se guardará en tu carpeta de <strong>Descargas</strong>.
        <template v-if="c.result?.expiresText">Disponible hasta las {{ c.result.expiresText }}.</template>
      </p>
      <button
        type="button"
        class="inline-flex h-12 items-center justify-center gap-2 rounded-xl border border-slate-300 px-4 font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
        @click="emit('reset')"
      >
        <AppIcon name="refresh" class="size-5" />
        Convertir otro video
      </button>
    </div>

    <!-- Se perdió la conexión mientras se convertía -->
    <div v-else-if="c.connectionLost" class="flex flex-col gap-3">
      <div
        class="flex gap-3 rounded-xl bg-amber-50 p-4 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
        role="alert"
      >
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

    <!-- En proceso -->
    <div v-else-if="c.busy" class="flex flex-col gap-3">
      <!-- Solo el texto de la etapa se anuncia: el porcentaje cambia demasiado seguido -->
      <div class="flex items-center justify-between font-medium">
        <span aria-live="polite">{{ c.stageText }}</span>
        <span v-if="c.percentKnown" class="tabular-nums">{{ c.percent }}%</span>
      </div>
      <div
        class="h-3 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800"
        role="progressbar"
        aria-valuemin="0"
        aria-valuemax="100"
        :aria-valuenow="c.percentKnown ? c.percent : undefined"
        :aria-valuetext="c.stageText"
      >
        <div
          v-if="c.percentKnown"
          class="h-full rounded-full bg-indigo-600 transition-[width] duration-500"
          :style="{ width: `${c.percent}%` }"
        />
        <!-- Sin porcentaje: barra con franjas en movimiento -->
        <div v-else class="progress-indeterminate h-full w-full rounded-full" />
      </div>
      <p class="text-sm text-slate-600 dark:text-slate-400">
        Puedes cambiar de pestaña: el título dirá cómo va. Si recargas, retomamos donde iba.
      </p>
    </div>

    <!-- Listo para convertir / error -->
    <template v-else>
      <div
        v-if="message"
        class="flex gap-3 rounded-xl bg-red-50 p-4 text-red-700 dark:bg-red-950 dark:text-red-300"
        role="alert"
      >
        <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
        <p>{{ message }}</p>
      </div>
      <button
        type="button"
        :class="primary"
        class="disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-600 dark:disabled:bg-slate-800 dark:disabled:text-slate-400"
        :disabled="!c.canConvert"
        @click="c.convert"
      >
        {{ message ? 'Intentar de nuevo' : 'Convertir' }}
      </button>
      <p v-if="c.blockedReason" class="text-sm text-slate-600 dark:text-slate-400">{{ c.blockedReason }}</p>
    </template>
  </div>
</template>
