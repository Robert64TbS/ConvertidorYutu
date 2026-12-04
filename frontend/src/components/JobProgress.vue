<script setup lang="ts">
import { computed } from 'vue'
import { fileUrl, type Job } from '../api/jobs'

const props = defineProps<{ job: Job }>()

const label = computed(() => {
  switch (props.job.status) {
    case 'queued':
      return 'En cola…'
    case 'started':
      return (props.job.progress ?? 0) >= 100 ? 'Convirtiendo…' : 'Descargando…'
    case 'finished':
      return 'Listo'
    case 'failed':
      return 'Error'
  }
})

const percent = computed(() => Math.min(100, Math.max(0, props.job.progress ?? 0)))
const href = computed(() => fileUrl(props.job))
</script>

<template>
  <div class="flex flex-col gap-3 rounded-lg border border-slate-200 p-4">
    <p v-if="job.title" class="truncate font-medium text-slate-800">{{ job.title }}</p>

    <div class="flex items-center justify-between text-sm text-slate-600">
      <span>{{ label }}</span>
      <span v-if="job.status === 'started'">{{ percent.toFixed(0) }}%</span>
    </div>

    <div v-if="job.status !== 'failed'" class="h-2 overflow-hidden rounded-full bg-slate-200">
      <div
        class="h-full bg-red-600 transition-all"
        :style="{ width: job.status === 'finished' ? '100%' : `${percent}%` }"
      />
    </div>

    <p v-if="job.error" class="text-sm text-red-700">{{ job.error }}</p>

    <a
      v-if="href"
      :href="href"
      class="rounded-lg bg-slate-900 px-4 py-2 text-center font-semibold text-white hover:bg-slate-700"
    >
      Descargar
    </a>
  </div>
</template>
