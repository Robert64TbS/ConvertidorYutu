<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getLimits } from '../api/info'
import { ACCEPTED_FILES } from '../composables/useLocalFile'
import AppIcon from './AppIcon.vue'

/** Elegir o soltar un archivo propio (audio o video). */
const props = defineProps<{ file: File | null; disabled?: boolean; invalid?: boolean }>()
const emit = defineEmits<{ choose: [file: File | null] }>()

const input = ref<HTMLInputElement>()
const dragging = ref(false)
const maxMb = ref<number | null>(null)

onMounted(() => {
  getLimits()
    .then((l) => (maxMb.value = l.max_upload_mb))
    .catch(() => undefined)
})

function onChange(e: Event) {
  emit('choose', (e.target as HTMLInputElement).files?.[0] ?? null)
}

function onDrop(e: DragEvent) {
  dragging.value = false
  if (props.disabled) return
  const dropped = e.dataTransfer?.files?.[0]
  if (dropped) emit('choose', dropped)
}

defineExpose({ focus: () => input.value?.focus() })
</script>

<template>
  <label
    class="flex min-h-28 cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed p-4 text-center transition-colors has-[input:focus-visible]:ring-2 has-[input:focus-visible]:ring-indigo-500 has-[input:focus-visible]:ring-offset-2 dark:has-[input:focus-visible]:ring-offset-slate-900"
    :class="[
      dragging
        ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-950/60'
        : invalid
          ? 'border-red-400 dark:border-red-700'
          : 'border-slate-300 hover:border-slate-400 dark:border-slate-700',
      { 'pointer-events-none opacity-60': disabled },
    ]"
    @dragover.prevent="dragging = true"
    @dragleave="dragging = false"
    @drop.prevent="onDrop"
  >
    <input
      ref="input"
      type="file"
      class="sr-only"
      :accept="ACCEPTED_FILES"
      :disabled="disabled"
      aria-describedby="archivo-ayuda"
      @change="onChange"
    />
    <AppIcon :name="file ? 'archivo' : 'subir'" class="size-7 text-slate-500" />
    <span v-if="file" class="font-semibold break-all">{{ file.name }}</span>
    <span v-else class="font-semibold">Toca para elegir un archivo o suéltalo aquí</span>
    <span id="archivo-ayuda" class="text-sm text-slate-600 dark:text-slate-400">
      {{ file ? 'Toca para cambiarlo.' : 'Audio o video: MP3, M4A, WAV, MP4, MOV, MKV o WebM.' }}
      <template v-if="maxMb"> Hasta {{ maxMb }} MB.</template>
    </span>
  </label>
</template>
