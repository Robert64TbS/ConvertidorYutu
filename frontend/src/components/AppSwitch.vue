<script setup lang="ts">
import { SwitchRoot, SwitchThumb } from 'reka-ui'

/** Interruptor con título y explicación (skin clásica). Toda la fila se puede tocar. */
defineProps<{ id: string; label: string; detail?: string; disabled?: boolean }>()
const model = defineModel<boolean>({ required: true })
</script>

<template>
  <div class="flex min-h-16 items-center gap-4 rounded-xl border border-slate-200 px-4 py-3 dark:border-slate-800">
    <label :for="id" class="flex flex-1 cursor-pointer flex-col">
      <span class="font-medium text-slate-800 dark:text-slate-200">{{ label }}</span>
      <span v-if="detail" :id="`${id}-detalle`" class="text-sm text-slate-600 dark:text-slate-400">{{ detail }}</span>
    </label>
    <SwitchRoot
      :id="id"
      v-model="model"
      :disabled="disabled"
      :aria-describedby="detail ? `${id}-detalle` : undefined"
      class="relative inline-flex h-7 w-12 shrink-0 cursor-pointer items-center rounded-full bg-slate-300 transition-colors data-[disabled]:cursor-not-allowed data-[disabled]:opacity-50 data-[state=checked]:bg-indigo-600 dark:bg-slate-700 dark:data-[state=checked]:bg-indigo-500"
    >
      <SwitchThumb
        class="block size-5 translate-x-1 rounded-full bg-white shadow transition-transform data-[state=checked]:translate-x-6"
      />
    </SwitchRoot>
  </div>
</template>
