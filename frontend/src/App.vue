<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue'
import ConverterForm from './components/ConverterForm.vue'
import JobProgress from './components/JobProgress.vue'
import { createJob, getJob, type Job, type OutputFormat } from './api/jobs'

const POLL_MS = 1500

const job = ref<Job | null>(null)
const error = ref<string | null>(null)
let timer: ReturnType<typeof setTimeout> | undefined

const busy = computed(() => job.value?.status === 'queued' || job.value?.status === 'started')

function stopPolling() {
  if (timer) clearTimeout(timer)
  timer = undefined
}

async function poll(id: string) {
  try {
    job.value = await getJob(id)
    if (busy.value) timer = setTimeout(() => poll(id), POLL_MS)
  } catch (e) {
    error.value = (e as Error).message
  }
}

async function onSubmit(url: string, format: OutputFormat) {
  stopPolling()
  error.value = null
  job.value = null
  try {
    const created = await createJob(url, format)
    job.value = created
    timer = setTimeout(() => poll(created.id), POLL_MS)
  } catch (e) {
    error.value = (e as Error).message
  }
}

onBeforeUnmount(stopPolling)
</script>

<template>
  <main class="flex min-h-screen items-start justify-center bg-slate-50 px-4 py-16">
    <div class="flex w-full max-w-lg flex-col gap-6 rounded-2xl bg-white p-6 shadow-sm">
      <header>
        <h1 class="text-2xl font-bold text-slate-900">Convertidor YouTube</h1>
        <p class="text-sm text-slate-500">Pega un enlace y elige MP3 o MP4.</p>
      </header>

      <ConverterForm :disabled="busy" @submit="onSubmit" />

      <p v-if="error" class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{{ error }}</p>

      <JobProgress v-if="job" :job="job" />
    </div>
  </main>
</template>
