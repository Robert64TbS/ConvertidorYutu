<script setup lang="ts">
defineProps<{ title: string; labelledby?: string }>()
</script>

<template>
  <section class="retro-metal shadow-[0_10px_30px_rgb(0_0_0/0.5)]" :aria-labelledby="labelledby">
    <!-- Barra de título -->
    <div
      class="flex min-h-12 items-center gap-3 border-b-2 border-[#15181d] bg-linear-to-b from-[#3b4a6b] to-[#1f2a40] px-3 py-1.5"
    >
      <span
        class="h-3 w-6 shrink-0 bg-[repeating-linear-gradient(0deg,#9fb4d8_0_1px,transparent_1px_3px)] opacity-70"
        aria-hidden="true"
      />
      <h2 :id="labelledby" class="font-lcd text-2xl leading-none tracking-wider text-[#d7e3ff] uppercase">
        {{ title }}
      </h2>
      <span
        class="h-3 flex-1 bg-[repeating-linear-gradient(0deg,#9fb4d8_0_1px,transparent_1px_3px)] opacity-40"
        aria-hidden="true"
      />
      <slot name="actions" />
    </div>
    <div class="flex flex-col gap-4 p-3 sm:p-4">
      <slot />
    </div>
  </section>
</template>
