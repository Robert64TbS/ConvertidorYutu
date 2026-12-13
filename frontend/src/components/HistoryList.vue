<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/** Conversiones recientes de este navegador (no se guardan en el servidor). */
const c = useConverterState()
</script>

<template>
  <section
    v-if="c.history.length"
    aria-labelledby="historial-titulo"
    class="flex flex-col gap-4 rounded-2xl border border-borde bg-superficie p-5 sm:p-7"
  >
    <div>
      <h2 id="historial-titulo" class="inline-flex items-center gap-2 text-lg font-semibold">
        <AppIcon name="historial" class="size-5" />
        Tus conversiones recientes
      </h2>
      <p class="text-sm text-texto-suave">Se guardan solo en este navegador.</p>
    </div>
    <ul class="flex flex-col divide-y divide-borde">
      <li v-for="entry in c.history" :key="entry.id" class="flex flex-wrap items-center gap-3 py-3">
        <span
          class="rounded-md bg-sutil px-2 py-0.5 text-xs font-bold text-texto"
        >
          {{ entry.formatLabel }}
        </span>
        <div class="min-w-0 flex-1">
          <p class="truncate font-medium">{{ entry.fileName ?? entry.title }}</p>
          <p class="text-sm text-texto-suave">{{ entry.meta }}</p>
        </div>
        <span
          v-if="entry.stateText"
          class="rounded-full px-2 py-0.5 text-sm"
          :class="
            entry.available
              ? 'bg-exito-suave text-exito-texto'
              : 'bg-sutil text-texto-suave'
          "
        >
          {{ entry.stateText }}
        </span>
        <a
          v-if="entry.href"
          :href="entry.href"
          download
          class="inline-flex min-h-12 items-center gap-2 rounded-xl border-2 border-borde px-3 font-semibold hover:border-borde-fuerte"
        >
          <AppIcon name="download" class="size-5" />
          Descargar
        </a>
        <button
          v-else-if="entry.url"
          type="button"
          class="inline-flex min-h-12 items-center gap-2 rounded-xl border-2 border-borde px-3 font-semibold hover:border-borde-fuerte disabled:opacity-50"
          :disabled="c.busy"
          @click="c.convertAgain(entry.url)"
        >
          <AppIcon name="refresh" class="size-5" />
          Convertir de nuevo
        </button>
      </li>
    </ul>
  </section>
</template>
