<script setup lang="ts">
import { computed } from 'vue'
import { fileUrl, type Job } from '../api/jobs'
import AppIcon from './AppIcon.vue'

const props = defineProps<{
  job: Job | null
  error: string | null
  busy: boolean
  canConvert: boolean
  blockedReason: string | null
}>()

const emit = defineEmits<{ convert: []; reset: [] }>()

const percent = computed(() => Math.round(Math.min(100, Math.max(0, props.job?.progress ?? 0))))
const href = computed(() => (props.job ? fileUrl(props.job) : null))

const stageText = computed(() => {
  switch (props.job?.stage) {
    case 'queued':
      return 'Preparando…'
    case 'downloading':
      return 'Descargando el video…'
    case 'converting':
      return 'Convirtiendo el archivo…'
    default:
      return 'Empezando…'
  }
})

const failed = computed(() => props.job?.status === 'failed')
const finished = computed(() => props.job?.status === 'finished')
const message = computed(() => props.error ?? (failed.value ? props.job?.error : null))
</script>

<template>
  <div class="flex flex-col gap-4" aria-live="polite">
    <!-- Listo -->
    <div v-if="finished" class="flex flex-col gap-3">
      <p class="inline-flex items-center gap-2 text-lg font-semibold text-emerald-700 dark:text-emerald-400">
        <AppIcon name="check" class="size-6" />
        ¡Tu archivo está listo!
      </p>
      <a
        v-if="href"
        :href="href"
        download
        class="inline-flex h-14 items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 text-lg font-semibold text-white hover:bg-indigo-700"
      >
        <AppIcon name="download" class="size-6" />
        Descargar
      </a>
      <p class="text-sm text-slate-600 dark:text-slate-400">
        Se guardará en tu carpeta de <strong>Descargas</strong>. El archivo estará disponible por 30 minutos.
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

    <!-- En proceso -->
    <div v-else-if="busy" class="flex flex-col gap-3">
      <div class="flex items-center justify-between font-medium">
        <span>{{ stageText }}</span>
        <span v-if="job?.stage === 'downloading'" class="tabular-nums">{{ percent }}%</span>
      </div>
      <div
        class="h-3 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800"
        role="progressbar"
        :aria-valuenow="percent"
        aria-valuemin="0"
        aria-valuemax="100"
        :aria-valuetext="stageText"
      >
        <div
          class="h-full rounded-full bg-indigo-600 transition-[width] duration-500"
          :class="{ 'animate-pulse': job?.stage === 'converting' }"
          :style="{ width: `${job?.stage === 'converting' ? 100 : percent}%` }"
        />
      </div>
      <p class="text-sm text-slate-600 dark:text-slate-400">
        Puede tardar un minuto. No cierres esta página.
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
        class="inline-flex h-14 items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 text-lg font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-600 dark:disabled:bg-slate-800 dark:disabled:text-slate-400"
        :disabled="!canConvert"
        @click="emit('convert')"
      >
        {{ message ? 'Intentar de nuevo' : 'Convertir' }}
      </button>
      <p v-if="blockedReason" class="text-sm text-slate-600 dark:text-slate-400">{{ blockedReason }}</p>
    </template>
  </div>
</template>
