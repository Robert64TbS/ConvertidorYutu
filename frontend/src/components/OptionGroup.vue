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
  /**
   * 'lista': opciones con el ícono en un recuadro (formatos). Una por fila en pantallas angostas
   * y una al lado de otra cuando el contenedor tiene espacio.
   */
  layout?: 'grilla' | 'lista'
}>()

const model = defineModel<T | null>({ required: true })
</script>

<template>
  <fieldset :disabled="disabled" class="flex flex-col gap-3 disabled:opacity-50">
    <legend class="mb-3 font-semibold text-slate-900 dark:text-slate-100">{{ legend }}</legend>
    <!-- El contenedor decide las columnas: así funciona igual en una columna angosta o ancha -->
    <div class="@container">
      <div
        class="grid gap-3"
        :class="
          layout === 'lista'
            ? 'grid-cols-1 @xl:grid-cols-3'
            : 'grid-cols-[repeat(auto-fit,minmax(min(100%,9.5rem),1fr))]'
        "
      >
        <label
          v-for="option in options"
          :key="option.value"
          class="relative flex min-h-12 cursor-pointer rounded-xl border-2 transition-colors has-[input:focus-visible]:ring-2 has-[input:focus-visible]:ring-indigo-500 has-[input:focus-visible]:ring-offset-2 dark:has-[input:focus-visible]:ring-offset-slate-900"
          :class="[
            layout === 'lista'
              ? 'items-center gap-3 px-3.5 py-3 @xl:flex-col @xl:items-start @xl:gap-3 @xl:p-4'
              : 'flex-col justify-center gap-0.5 px-4 py-3',
            model === option.value
              ? 'border-indigo-600 bg-indigo-50 dark:border-indigo-400 dark:bg-indigo-950/60'
              : 'border-slate-200 bg-white hover:border-slate-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-slate-700',
          ]"
        >
          <input v-model="model" type="radio" :name="name" :value="option.value" class="sr-only" />
          <!-- Lista: ícono en un recuadro de 40 px -->
          <span
            v-if="layout === 'lista' && option.icon"
            class="flex size-10 shrink-0 items-center justify-center rounded-lg transition-colors"
            :class="
              model === option.value
                ? 'bg-indigo-600 text-white'
                : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
            "
          >
            <AppIcon :name="option.icon" class="size-5" />
          </span>
          <span class="flex min-w-0 flex-col gap-0.5">
            <span class="flex flex-wrap items-center gap-x-2 gap-y-1 font-semibold">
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
              class="mt-1.5 self-start rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
            >
              Recomendada
            </span>
          </span>
        </label>
      </div>
    </div>
  </fieldset>
</template>
