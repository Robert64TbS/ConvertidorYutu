<script setup lang="ts">
/** Interruptor de la skin retro: un botón que queda hundido cuando está activo. */
defineProps<{ id: string; label: string; detail?: string; disabled?: boolean }>()
const model = defineModel<boolean>({ required: true })
</script>

<template>
  <button
    :id="id"
    type="button"
    role="switch"
    :aria-checked="model"
    :aria-describedby="detail ? `${id}-detalle` : undefined"
    :disabled="disabled"
    class="retro-btn min-h-14 w-full justify-start gap-3 px-3 py-2 text-left"
    :class="{ 'retro-btn-pressed': model }"
    @click="model = !model"
  >
    <!-- Luz: verde encendida, apagada en gris -->
    <span
      class="size-3 shrink-0 rounded-full border border-[#15181d]"
      :class="model ? 'bg-[#3dff7a] shadow-[0_0_6px_#3dff7a]' : 'bg-[#1d2a22]'"
      aria-hidden="true"
    />
    <span class="flex flex-col">
      <span class="font-lcd text-2xl leading-none tracking-wide uppercase">{{ label }}</span>
      <span v-if="detail" :id="`${id}-detalle`" class="text-[0.95rem] text-[#c3cddb]">{{ detail }}</span>
    </span>
  </button>
</template>
