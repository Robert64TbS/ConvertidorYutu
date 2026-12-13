<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'

/** Paso 3, skin clásica: lo elegido en el paso 2, para revisarlo sin volver a subir. */
const c = useConverterState()
</script>

<template>
  <div v-if="c.summary.length && !c.busy && !c.finished && !c.batch" class="flex flex-col gap-2">
    <p class="text-sm font-medium text-texto-suave">Vas a guardar</p>
    <ul class="flex flex-wrap gap-2" aria-label="Lo que elegiste">
      <li
        v-for="item in c.summary"
        :key="item"
        class="rounded-lg bg-sutil px-2.5 py-1 text-sm font-medium text-texto"
      >
        {{ item }}
      </li>
    </ul>
  </div>
</template>
