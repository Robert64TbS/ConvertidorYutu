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
    class="inline-flex h-12 items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 text-sm font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800"
    :aria-label="label"
    :title="label"
    @click="toggle"
  >
    <AppIcon :name="theme === 'dark' ? 'sun' : 'moon'" class="size-5" />
    <span class="hidden sm:inline">{{ theme === 'dark' ? 'Modo claro' : 'Modo oscuro' }}</span>
  </button>
</template>
