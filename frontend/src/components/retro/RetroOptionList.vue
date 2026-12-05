<script setup lang="ts">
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
      class="retro-inset flex min-h-28 flex-col p-1 data-[disabled]:opacity-60"
      @update:model-value="(v) => (model = (v as string) ?? null)"
    >
      <p v-if="!options.length" class="px-2 py-3 font-lcd text-xl text-[#2f7a49]">{{ emptyText }}</p>
      <RadioGroupItem
        v-for="(option, index) in options"
        :key="option.value"
        :value="option.value"
        :aria-label="[option.label, option.detail, option.recommended ? 'recomendada' : ''].filter(Boolean).join(', ')"
        class="group flex min-h-12 w-full items-center gap-3 px-2 text-left font-lcd text-2xl leading-none text-[#3dff7a] outline-none hover:bg-[#0f2a17] focus-visible:ring-2 focus-visible:ring-[#ffd84a] focus-visible:ring-offset-0 data-[disabled]:cursor-not-allowed data-[state=checked]:bg-[#2a5bd7] data-[state=checked]:text-white"
      >
        <span class="w-7 shrink-0 text-[#2f7a49] group-data-[state=checked]:text-[#cfe0ff]" aria-hidden="true">
          {{ String(index + 1).padStart(2, '0') }}.
        </span>
        <component :is="option.icon" v-if="option.icon" class="size-5 shrink-0" />
        <span class="flex flex-1 flex-col gap-0.5 py-1.5">
          <span>{{ option.label }}</span>
          <span
            v-if="option.recommended"
            class="text-base tracking-wide text-[#ffd84a] uppercase group-data-[state=checked]:text-[#ffe98a]"
          >
            ★ Recomendada
          </span>
        </span>
        <span class="shrink-0 text-xl opacity-90">{{ option.detail }}</span>
      </RadioGroupItem>
    </RadioGroupRoot>
  </div>
</template>
