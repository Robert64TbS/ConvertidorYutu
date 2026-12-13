<script setup lang="ts">
import type { Source } from '../composables/useConverter'
import AppIcon, { type IconName } from './AppIcon.vue'

/** Paso 1: pegar un enlace de YouTube o subir un archivo propio. */
defineProps<{ disabled?: boolean }>()
const model = defineModel<Source>({ required: true })

const tabs: { value: Source; label: string; icon: IconName }[] = [
  { value: 'enlace', label: 'Pega un enlace', icon: 'link' },
  { value: 'archivo', label: 'Sube tu archivo', icon: 'subir' },
]
</script>

<template>
  <div
    role="radiogroup"
    aria-label="De dónde viene el video"
    class="grid grid-cols-2 gap-1 rounded-xl bg-slate-100 p-1 dark:bg-slate-800"
  >
    <button
      v-for="tab in tabs"
      :key="tab.value"
      type="button"
      role="radio"
      :aria-checked="model === tab.value"
      :disabled="disabled"
      class="inline-flex min-h-12 items-center justify-center gap-2 rounded-lg font-semibold transition-colors disabled:opacity-50"
      :class="
        model === tab.value
          ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-900 dark:text-white'
          : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white'
      "
      @click="model = tab.value"
    >
      <AppIcon :name="tab.icon" class="size-5" />
      {{ tab.label }}
    </button>
  </div>
</template>
