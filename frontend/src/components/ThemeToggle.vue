<script setup lang="ts">
import { computed } from 'vue'
import { useTheme } from '../composables/useTheme'
import AppIcon from './AppIcon.vue'

const { theme, toggle } = useTheme()
const label = computed(() => (theme.value === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'))
</script>

<template>
  <button
    type="button"
    class="inline-flex h-12 items-center gap-2 rounded-xl border border-borde bg-superficie px-4 text-sm font-medium text-texto hover:bg-sutil"
    :aria-label="label"
    :title="label"
    @click="toggle"
  >
    <AppIcon :name="theme === 'dark' ? 'sun' : 'moon'" class="size-5" />
    <span class="hidden sm:inline">{{ theme === 'dark' ? 'Modo claro' : 'Modo oscuro' }}</span>
  </button>
</template>
