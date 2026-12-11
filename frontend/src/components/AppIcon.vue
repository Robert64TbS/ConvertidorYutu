<script setup lang="ts">
// Íconos de Lucide con nombres en el idioma del proyecto. Son decorativos: siempre acompañan a un texto.
import {
  ArrowRightFromLine,
  ArrowRightToLine,
  Check,
  CircleAlert,
  Clock,
  Download,
  Headphones,
  Link,
  Moon,
  Music,
  Pause,
  Play,
  RotateCcw,
  Scissors,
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
  scissors: Scissors,
  play: Play,
  pause: Pause,
  'marcar-inicio': ArrowRightFromLine,
  'marcar-final': ArrowRightToLine,
  escuchar: Headphones,
} as const

export type IconName = keyof typeof ICONS

defineProps<{ name: IconName }>()
</script>

<template>
  <component :is="ICONS[name]" aria-hidden="true" />
</template>
