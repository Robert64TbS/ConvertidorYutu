<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from './AppIcon.vue'

const model = defineModel<string>({ required: true })
defineProps<{ disabled?: boolean; invalid?: boolean }>()

const input = ref<HTMLInputElement>()

function clear() {
  model.value = ''
  input.value?.focus()
}

defineExpose({ focus: () => input.value?.focus() })
</script>

<template>
  <div class="relative">
    <label for="enlace" class="sr-only">Enlace del video de YouTube</label>
    <AppIcon
      name="link"
      class="pointer-events-none absolute top-1/2 left-4 size-5 -translate-y-1/2 text-slate-400"
    />
    <input
      id="enlace"
      ref="input"
      v-model="model"
      type="text"
      inputmode="url"
      autocomplete="off"
      autocapitalize="off"
      spellcheck="false"
      placeholder="Ejemplo: https://www.youtube.com/watch?v=..."
      :disabled="disabled"
      :aria-invalid="invalid || undefined"
      aria-describedby="enlace-ayuda"
      class="h-14 w-full rounded-xl border bg-white pr-14 pl-12 text-base text-slate-900 placeholder:text-slate-400 disabled:opacity-60 dark:bg-slate-900 dark:text-slate-100 dark:placeholder:text-slate-500"
      :class="
        invalid
          ? 'border-red-400 dark:border-red-700'
          : 'border-slate-300 focus:border-indigo-500 dark:border-slate-700 dark:focus:border-indigo-400'
      "
    />
    <button
      v-if="model && !disabled"
      type="button"
      class="absolute top-1/2 right-2 flex size-10 -translate-y-1/2 items-center justify-center rounded-lg text-slate-500 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-slate-800 dark:hover:text-slate-300"
      aria-label="Borrar enlace"
      title="Borrar enlace"
      @click="clear"
    >
      <AppIcon name="x" class="size-5" />
    </button>
  </div>
</template>
