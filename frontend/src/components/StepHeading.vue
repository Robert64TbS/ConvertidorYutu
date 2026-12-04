<script setup lang="ts">
import AppIcon from './AppIcon.vue'

defineProps<{
  number: number
  title: string
  hint: string
  state: 'active' | 'done' | 'pending'
}>()
</script>

<template>
  <div class="flex gap-3">
    <span
      class="mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-full text-sm font-semibold"
      :class="{
        'bg-indigo-600 text-white': state === 'active',
        'bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-400': state === 'done',
        'bg-slate-200 text-slate-600 dark:bg-slate-800 dark:text-slate-400': state === 'pending',
      }"
      aria-hidden="true"
    >
      <AppIcon v-if="state === 'done'" name="check" class="size-4" />
      <template v-else>{{ number }}</template>
    </span>
    <div>
      <h2 class="text-lg font-semibold">
        <span class="sr-only">Paso {{ number }}: </span>{{ title }}
      </h2>
      <p class="text-slate-600 dark:text-slate-400">{{ hint }}</p>
    </div>
  </div>
</template>
