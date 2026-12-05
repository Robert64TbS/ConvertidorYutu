<script setup lang="ts" generic="T extends string">
import AppIcon, { type IconName } from './AppIcon.vue'

export interface Option<V extends string> {
  value: V
  label: string
  detail?: string
  icon?: IconName
  recommended?: boolean
}

defineProps<{
  legend: string
  name: string
  options: Option<T>[]
  disabled?: boolean
  columns?: 2 | 3
}>()

const model = defineModel<T | null>({ required: true })
</script>

<template>
  <fieldset :disabled="disabled" class="flex flex-col gap-2 disabled:opacity-50">
    <legend class="mb-2 font-medium text-slate-800 dark:text-slate-200">{{ legend }}</legend>
    <div
      class="grid gap-2"
      :class="{
        'grid-cols-2': columns === 2 || !columns,
        'grid-cols-3': columns === 3,
      }"
    >
      <label
        v-for="option in options"
        :key="option.value"
        class="relative flex min-h-12 cursor-pointer flex-col justify-center rounded-xl border-2 px-3 py-2.5 transition-colors has-[input:focus-visible]:ring-2 has-[input:focus-visible]:ring-indigo-500 has-[input:focus-visible]:ring-offset-2 dark:has-[input:focus-visible]:ring-offset-slate-900"
        :class="
          model === option.value
            ? 'border-indigo-600 bg-indigo-50 dark:border-indigo-400 dark:bg-indigo-950/60'
            : 'border-slate-200 bg-white hover:border-slate-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-slate-700'
        "
      >
        <input v-model="model" type="radio" :name="name" :value="option.value" class="sr-only" />
        <span class="flex items-center gap-2 font-semibold">
          <AppIcon
            v-if="option.icon"
            :name="option.icon"
            class="size-5"
            :class="model === option.value ? 'text-indigo-600 dark:text-indigo-400' : 'text-slate-500'"
          />
          {{ option.label }}
        </span>
        <span v-if="option.detail" class="text-sm text-slate-600 dark:text-slate-400">{{ option.detail }}</span>
        <span
          v-if="option.recommended"
          class="mt-1 self-start rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
        >
          Recomendada
        </span>
      </label>
    </div>
  </fieldset>
</template>
