<script setup lang="ts" generic="T extends string">
import AppIcon, { type IconName } from './AppIcon.vue'

export interface Option<V extends string> {
  value: V
  label: string
  detail?: string
  icon?: IconName
  recommended?: boolean
  badge?: string
}

defineProps<{
  legend: string
  name: string
  options: Option<T>[]
  disabled?: boolean
  columns?: 2 | 3
  /** 'lista': una opción por fila, con el ícono en un recuadro (formatos) */
  layout?: 'grilla' | 'lista'
}>()

const model = defineModel<T | null>({ required: true })
</script>

<template>
  <fieldset :disabled="disabled" class="flex flex-col gap-2 disabled:opacity-50">
    <legend class="mb-2 font-medium text-slate-800 dark:text-slate-200">{{ legend }}</legend>
    <div
      class="grid gap-2"
      :class="
        layout === 'lista'
          ? 'grid-cols-1'
          : {
              'grid-cols-2': columns === 2 || !columns,
              'grid-cols-3': columns === 3,
            }
      "
    >
      <label
        v-for="option in options"
        :key="option.value"
        class="relative flex min-h-12 cursor-pointer rounded-xl border-2 px-3 py-2.5 transition-colors has-[input:focus-visible]:ring-2 has-[input:focus-visible]:ring-indigo-500 has-[input:focus-visible]:ring-offset-2 dark:has-[input:focus-visible]:ring-offset-slate-900"
        :class="[
          layout === 'lista' ? 'items-center gap-3' : 'flex-col justify-center',
          model === option.value
            ? 'border-indigo-600 bg-indigo-50 dark:border-indigo-400 dark:bg-indigo-950/60'
            : 'border-slate-200 bg-white hover:border-slate-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-slate-700',
        ]"
      >
        <input v-model="model" type="radio" :name="name" :value="option.value" class="sr-only" />
        <!-- Lista: ícono en un recuadro de 40 px -->
        <span
          v-if="layout === 'lista' && option.icon"
          class="flex size-10 shrink-0 items-center justify-center rounded-lg"
          :class="
            model === option.value
              ? 'bg-indigo-600 text-white dark:bg-indigo-500'
              : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
          "
        >
          <AppIcon :name="option.icon" class="size-5" />
        </span>
        <span class="flex min-w-0 flex-col">
          <span class="flex flex-wrap items-center gap-2 font-semibold">
            <AppIcon
              v-if="option.icon && layout !== 'lista'"
              :name="option.icon"
              class="size-5"
              :class="model === option.value ? 'text-indigo-600 dark:text-indigo-400' : 'text-slate-500'"
            />
            {{ option.label }}
            <span
              v-if="option.badge"
              class="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-semibold text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300"
            >
              {{ option.badge }}
            </span>
          </span>
          <span v-if="option.detail" class="text-sm text-slate-600 dark:text-slate-400">{{ option.detail }}</span>
          <span
            v-if="option.recommended"
            class="mt-1 self-start rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
          >
            Recomendada
          </span>
        </span>
      </label>
    </div>
  </fieldset>
</template>
