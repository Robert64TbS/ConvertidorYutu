<script setup lang="ts">
defineProps<{ title: string; labelledby?: string }>()
</script>

<template>
  <section
    class="retro-metal shadow-[inset_1px_1px_0_rgb(255_255_255/0.08),0_12px_32px_rgb(0_0_0/0.55)]"
    :aria-labelledby="labelledby"
  >
    <!-- Barra de título con líneas de agarre a los dos lados del nombre -->
    <div class="retro-titlebar flex min-h-12 items-center gap-3 border-b-2 border-[#15181d] px-3 py-1.5">
      <span
        class="h-3 w-6 shrink-0 bg-[repeating-linear-gradient(0deg,#9fb4d8_0_1px,transparent_1px_3px)] opacity-70"
        aria-hidden="true"
      />
      <h2 :id="labelledby" class="font-lcd text-2xl leading-none tracking-wider text-[#e3ecff] uppercase">
        {{ title }}
      </h2>
      <span
        class="h-3 min-w-4 flex-1 bg-[repeating-linear-gradient(0deg,#9fb4d8_0_1px,transparent_1px_3px)] opacity-40"
        aria-hidden="true"
      />
      <slot name="actions" />
    </div>
    <!-- El contenido decide sus columnas según el ancho de la ventana, no el de la pantalla -->
    <div class="@container">
      <div class="flex flex-col gap-5 p-4 sm:p-5">
        <slot />
      </div>
    </div>
  </section>
</template>
