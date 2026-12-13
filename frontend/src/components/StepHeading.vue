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
        'bg-primario text-sobre-primario': state === 'active',
        'bg-exito-suave text-exito-texto': state === 'done',
        'bg-pista text-texto-suave': state === 'pending',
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
      <p class="text-texto-suave">{{ hint }}</p>
    </div>
  </div>
</template>
