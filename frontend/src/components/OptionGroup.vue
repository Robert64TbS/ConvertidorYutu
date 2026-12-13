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
    <legend class="mb-3 font-semibold text-texto">{{ legend }}</legend>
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
          class="relative flex min-h-12 cursor-pointer rounded-xl border-2 transition-colors has-[input:focus-visible]:ring-2 has-[input:focus-visible]:ring-primario has-[input:focus-visible]:ring-offset-2 has-[input:focus-visible]:ring-offset-superficie"
          :class="[
            layout === 'lista'
              ? 'items-center gap-3 px-3.5 py-3 @xl:flex-col @xl:items-start @xl:gap-3 @xl:p-4'
              : 'flex-col justify-center gap-0.5 px-4 py-3',
            model === option.value
              ? 'border-primario bg-primario-suave'
              : 'border-borde bg-superficie hover:border-borde-fuerte',
          ]"
        >
          <input v-model="model" type="radio" :name="name" :value="option.value" class="sr-only" />
          <!-- Lista: ícono en un recuadro de 40 px -->
          <span
            v-if="layout === 'lista' && option.icon"
            class="flex size-10 shrink-0 items-center justify-center rounded-lg transition-colors"
            :class="
              model === option.value
                ? 'bg-primario text-sobre-primario'
                : 'bg-sutil text-texto-suave'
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
                :class="model === option.value ? 'text-primario' : 'text-texto-suave'"
              />
              {{ option.label }}
              <span
                v-if="option.badge"
                class="rounded-full bg-exito-suave px-2 py-0.5 text-xs font-semibold text-exito-texto"
              >
                {{ option.badge }}
              </span>
            </span>
            <span v-if="option.detail" class="text-sm text-texto-suave">{{ option.detail }}</span>
            <span
              v-if="option.recommended"
              class="mt-1.5 self-start rounded-full bg-sutil px-2 py-0.5 text-xs font-medium text-texto"
            >
              Recomendada
            </span>
          </span>
        </label>
      </div>
    </div>
  </fieldset>
</template>
