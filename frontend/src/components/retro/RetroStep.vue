<script setup lang="ts">
import { Check } from 'lucide-vue-next'
import type { StepState } from '../../composables/useConverter'

defineProps<{ number: number; title: string; hint: string; state: StepState }>()
</script>

<template>
  <div class="flex items-start gap-3">
    <span
      class="retro-inset flex size-9 shrink-0 items-center justify-center font-lcd text-2xl"
      :class="{
        'lcd-text': state === 'active',
        'text-[#3dff7a]': state === 'done',
        'text-[#5b6574]': state === 'pending',
      }"
      aria-hidden="true"
    >
      <Check v-if="state === 'done'" class="size-5" :stroke-width="3" />
      <template v-else>{{ number }}</template>
    </span>
    <div>
      <h3 class="font-lcd text-2xl leading-tight tracking-wide text-[#ffd84a] uppercase">
        <span class="sr-only">Paso {{ number }}: </span>{{ title }}
      </h3>
      <p class="text-[0.95rem] text-[#c3cddb]">{{ hint }}</p>
    </div>
  </div>
</template>
