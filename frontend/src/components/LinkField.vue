<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from './AppIcon.vue'

const model = defineModel<string>({ required: true })
defineProps<{ disabled?: boolean; invalid?: boolean; canPaste?: boolean }>()
const emit = defineEmits<{ paste: [] }>()

const input = ref<HTMLInputElement>()

function clear() {
  model.value = ''
  input.value?.focus()
}

defineExpose({ focus: () => input.value?.focus() })
</script>

<template>
  <div class="flex gap-3">
  <div class="relative min-w-0 flex-1">
    <label for="enlace" class="sr-only">Enlace del video de YouTube</label>
    <AppIcon
      name="link"
      class="pointer-events-none absolute top-1/2 left-4 size-5 -translate-y-1/2 text-texto-suave"
    />
    <input
      id="enlace"
      ref="input"
      v-model="model"
      type="text"
      inputmode="url"
      autocomplete="off"
      autocapitalize="off"
      spellcheck="false"
      placeholder="Ejemplo: https://www.youtube.com/watch?v=..."
      :disabled="disabled"
      :aria-invalid="invalid || undefined"
      aria-describedby="enlace-ayuda"
      class="h-14 w-full rounded-xl border bg-superficie pr-14 pl-12 text-base text-texto placeholder:text-texto-suave disabled:opacity-60"
      :class="
        invalid
          ? 'border-error'
          : 'border-borde-fuerte focus:border-primario'
      "
    />
    <button
      v-if="model && !disabled"
      type="button"
      class="absolute top-1/2 right-2 flex size-10 -translate-y-1/2 items-center justify-center rounded-lg text-texto-suave hover:bg-sutil hover:text-texto"
      aria-label="Borrar enlace"
      title="Borrar enlace"
      @click="clear"
    >
      <AppIcon name="x" class="size-5" />
    </button>
  </div>
  <!-- Pegar con un toque: en el celular es más fácil que mantener presionado -->
  <button
    v-if="canPaste"
    type="button"
    class="inline-flex h-14 shrink-0 items-center gap-2 rounded-xl border border-primario-borde bg-primario-suave px-4 font-semibold text-primario-texto hover:bg-primario-suave-hover disabled:opacity-50"
    :disabled="disabled"
    @click="emit('paste')"
  >
    <AppIcon name="pegar" class="size-5" />
    Pegar
  </button>
  </div>
</template>
