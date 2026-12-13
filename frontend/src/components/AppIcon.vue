<script setup lang="ts">
// Íconos de Lucide con nombres en el idioma del proyecto. Son decorativos: siempre acompañan a un texto.
import {
  Archive,
  ArrowRightFromLine,
  ArrowRightToLine,
  AudioLines,
  BadgeCheck,
  Check,
  CircleAlert,
  ClipboardPaste,
  Clock,
  Download,
  File,
  Film,
  Headphones,
  History,
  Link,
  ListMusic,
  ListVideo,
  Moon,
  Music,
  Pause,
  Play,
  RotateCcw,
  Scissors,
  Sparkles,
  Sun,
  Tag,
  Upload,
  User,
  Video,
  Volume2,
  WifiOff,
  X,
  ZoomIn,
  ZoomOut,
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
  pegar: ClipboardPaste,
  subir: Upload,
  archivo: File,
  pelicula: Film,
  zip: Archive,
  historial: History,
  capitulos: ListMusic,
  lista: ListVideo,
  licencia: BadgeCheck,
  ejemplo: Sparkles,
  etiqueta: Tag,
  volumen: Volume2,
  ondas: AudioLines,
  'sin-conexion': WifiOff,
  acercar: ZoomIn,
  alejar: ZoomOut,
} as const

export type IconName = keyof typeof ICONS

defineProps<{ name: IconName }>()
</script>

<template>
  <component :is="ICONS[name]" aria-hidden="true" />
</template>
