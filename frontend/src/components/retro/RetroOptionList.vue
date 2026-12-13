<script setup lang="ts">
import { Play } from 'lucide-vue-next'
import { RadioGroupItem, RadioGroupRoot } from 'reka-ui'
import type { Component } from 'vue'
import type { ChoiceOption } from '../../composables/useConverter'

defineProps<{
  id: string
  label: string
  options: (ChoiceOption & { icon?: Component })[]
  disabled?: boolean
  emptyText?: string
}>()

const model = defineModel<string | null>({ required: true })
</script>

<template>
  <div class="flex flex-col gap-2">
    <span :id="`${id}-label`" class="font-lcd text-xl tracking-wide text-[#c3cddb] uppercase">{{ label }}</span>
    <RadioGroupRoot
      :model-value="model ?? undefined"
      :disabled="disabled"
      :aria-labelledby="`${id}-label`"
      class="retro-inset flex min-h-28 flex-col gap-0.5 p-1 data-[disabled]:opacity-60"
      @update:model-value="(v) => (model = (v as string) ?? null)"
    >
      <p v-if="!options.length" class="px-3 py-3 font-lcd text-xl text-[#2f7a49]">{{ emptyText }}</p>
      <!-- Cada fila: número, ícono y nombre; el detalle va debajo para que nada quede apretado -->
      <RadioGroupItem
        v-for="(option, index) in options"
        :key="option.value"
        :value="option.value"
        :aria-label="[option.label, option.detail, option.recommended ? 'recomendada' : ''].filter(Boolean).join(', ')"
        class="group flex min-h-14 w-full items-center gap-3 px-3 py-2 text-left font-lcd text-2xl leading-none text-[#3dff7a] outline-none hover:bg-[#0f2a17] focus-visible:ring-2 focus-visible:ring-[#ffd84a] focus-visible:ring-offset-0 data-[disabled]:cursor-not-allowed data-[state=checked]:bg-[#2a5bd7] data-[state=checked]:text-white"
      >
        <span class="w-7 shrink-0 text-[#2f7a49] group-data-[state=checked]:text-[#cfe0ff]" aria-hidden="true">
          {{ String(index + 1).padStart(2, '0') }}
        </span>
        <component :is="option.icon" v-if="option.icon" class="size-5 shrink-0" />
        <span class="flex min-w-0 flex-1 flex-col gap-1">
          <span class="break-words">{{ option.label }}</span>
          <span
            v-if="option.detail || option.recommended"
            class="flex flex-wrap gap-x-3 gap-y-0.5 text-xl leading-none"
          >
            <span v-if="option.detail" class="text-[#7fd99a] group-data-[state=checked]:text-[#cfe0ff]">
              {{ option.detail }}
            </span>
            <span
              v-if="option.recommended"
              class="tracking-wide text-[#ffd84a] uppercase group-data-[state=checked]:text-[#ffe98a]"
            >
              Recomendada
            </span>
          </span>
        </span>
        <!-- La fila elegida lleva el triángulo de "sonando", como en una playlist -->
        <Play
          class="size-4 shrink-0 opacity-0 group-data-[state=checked]:opacity-100"
          fill="currentColor"
          aria-hidden="true"
        />
      </RadioGroupItem>
    </RadioGroupRoot>
  </div>
</template>
