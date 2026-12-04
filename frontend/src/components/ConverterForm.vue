<script setup lang="ts">
import { ref } from 'vue'
import type { OutputFormat } from '../api/jobs'

defineProps<{ disabled: boolean }>()
const emit = defineEmits<{ submit: [url: string, format: OutputFormat] }>()

const url = ref('')
const format = ref<OutputFormat>('mp3')

function onSubmit() {
  const value = url.value.trim()
  if (value) emit('submit', value, format.value)
}
</script>

<template>
  <form class="flex flex-col gap-4" @submit.prevent="onSubmit">
    <label class="flex flex-col gap-1">
      <span class="text-sm font-medium text-slate-700">Enlace de YouTube</span>
      <input
        v-model="url"
        type="url"
        required
        placeholder="https://www.youtube.com/watch?v=..."
        class="rounded-lg border border-slate-300 px-3 py-2 focus:border-red-500 focus:outline-none"
        :disabled="disabled"
      />
    </label>

    <fieldset class="flex gap-3" :disabled="disabled">
      <legend class="sr-only">Formato de salida</legend>
      <label
        v-for="option in (['mp3', 'mp4'] as const)"
        :key="option"
        class="flex-1 cursor-pointer rounded-lg border px-3 py-2 text-center font-medium uppercase"
        :class="format === option ? 'border-red-500 bg-red-50 text-red-700' : 'border-slate-300 text-slate-600'"
      >
        <input v-model="format" type="radio" :value="option" class="sr-only" />
        {{ option }}
      </label>
    </fieldset>

    <button
      type="submit"
      class="rounded-lg bg-red-600 px-4 py-2 font-semibold text-white hover:bg-red-700 disabled:opacity-50"
      :disabled="disabled"
    >
      Convertir
    </button>
  </form>
</template>
