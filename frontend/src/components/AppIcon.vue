<script setup lang="ts">
// Íconos de Lucide con nombres en el idioma del proyecto. Son decorativos: siempre acompañan a un texto.
import {
  Check,
  CircleAlert,
  Clock,
  Download,
  Link,
  Moon,
  Music,
  RotateCcw,
  Sun,
  User,
  Video,
  X,
} from 'lucide-vue-next'

const ICONS = {
  sun: Sun,
  moon: Moon,
  music: Music,
  video: Video,
  x: X,
  check: Check,
  alert: CircleAlert,
  download: Download,
  clock: Clock,
  user: User,
  refresh: RotateCcw,
  link: Link,
} as const

export type IconName = keyof typeof ICONS

defineProps<{ name: IconName }>()
</script>

<template>
  <component :is="ICONS[name]" aria-hidden="true" />
</template>
