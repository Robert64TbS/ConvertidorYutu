<script setup lang="ts">
import { ToggleGroupItem, ToggleGroupRoot } from 'reka-ui'
import { Palette } from 'lucide-vue-next'
import { useSkin, type Skin } from '../composables/useSkin'

defineProps<{ variant: 'clasico' | 'retro' }>()

const { skin, setSkin } = useSkin()

const options: { value: Skin; label: string }[] = [
  { value: 'clasico', label: 'Clásico' },
  { value: 'retro', label: 'Retro' },
]

// Un grupo "single" permite deseleccionar: lo ignoramos para que siempre haya una skin
function onChange(value: unknown) {
  if (value === 'clasico' || value === 'retro') setSkin(value)
}
</script>

<template>
  <div class="flex items-center gap-2">
    <Palette
      class="size-5 shrink-0"
      :class="variant === 'retro' ? 'text-[#9fb4d8]' : 'text-slate-500 dark:text-slate-400'"
    />
    <span id="skin-label" class="sr-only">Apariencia</span>
    <ToggleGroupRoot
      :model-value="skin"
      type="single"
      aria-labelledby="skin-label"
      :class="
        variant === 'retro'
          ? 'flex gap-1'
          : 'flex rounded-xl border border-slate-200 bg-slate-100 p-1 dark:border-slate-800 dark:bg-slate-950'
      "
      @update:model-value="onChange"
    >
      <ToggleGroupItem
        v-for="option in options"
        :key="option.value"
        :value="option.value"
        :class="
          variant === 'retro'
            ? 'retro-btn h-10 px-3 font-lcd text-xl tracking-wide data-[state=on]:retro-btn-pressed data-[state=on]:text-[#3dff7a]'
            : 'h-10 rounded-lg px-3 text-sm font-medium text-slate-600 data-[state=on]:bg-white data-[state=on]:text-slate-900 data-[state=on]:shadow-sm dark:text-slate-400 dark:data-[state=on]:bg-slate-800 dark:data-[state=on]:text-slate-100'
        "
      >
        {{ option.label }}
      </ToggleGroupItem>
    </ToggleGroupRoot>
  </div>
</template>
