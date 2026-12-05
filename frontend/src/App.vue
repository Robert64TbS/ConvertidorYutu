<script setup lang="ts">
import { defineAsyncComponent } from 'vue'
import { useConverterProvider } from './composables/useConverter'
import { useSkin } from './composables/useSkin'
import ClassicView from './views/ClassicView.vue'

// La skin retro (y su fuente LCD) solo se descarga si alguien la elige
const RetroView = defineAsyncComponent(() => import('./views/RetroView.vue'))

// Un solo estado compartido: cambiar de skin no pierde el enlace ni la conversión en curso
useConverterProvider()
const { skin } = useSkin()
</script>

<template>
  <RetroView v-if="skin === 'retro'" />
  <ClassicView v-else />
</template>
