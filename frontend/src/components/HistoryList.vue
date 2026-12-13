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
    class="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 sm:p-7 dark:border-slate-800 dark:bg-slate-900"
  >
    <div>
      <h2 id="historial-titulo" class="inline-flex items-center gap-2 text-lg font-semibold">
        <AppIcon name="historial" class="size-5" />
        Tus conversiones recientes
      </h2>
      <p class="text-sm text-slate-600 dark:text-slate-400">Se guardan solo en este navegador.</p>
    </div>
    <ul class="flex flex-col divide-y divide-slate-200 dark:divide-slate-800">
      <li v-for="entry in c.history" :key="entry.id" class="flex flex-wrap items-center gap-3 py-3">
        <span
          class="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-bold text-slate-700 dark:bg-slate-800 dark:text-slate-300"
        >
          {{ entry.formatLabel }}
        </span>
        <div class="min-w-0 flex-1">
          <p class="truncate font-medium">{{ entry.fileName ?? entry.title }}</p>
          <p class="text-sm text-slate-600 dark:text-slate-400">{{ entry.meta }}</p>
        </div>
        <span
          v-if="entry.stateText"
          class="rounded-full px-2 py-0.5 text-sm"
          :class="
            entry.available
              ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300'
              : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400'
          "
        >
          {{ entry.stateText }}
        </span>
        <a
          v-if="entry.href"
          :href="entry.href"
          download
          class="inline-flex min-h-12 items-center gap-2 rounded-xl border-2 border-slate-200 px-3 font-semibold hover:border-slate-300 dark:border-slate-700 dark:hover:border-slate-600"
        >
          <AppIcon name="download" class="size-5" />
          Descargar
        </a>
        <button
          v-else-if="entry.url"
          type="button"
          class="inline-flex min-h-12 items-center gap-2 rounded-xl border-2 border-slate-200 px-3 font-semibold hover:border-slate-300 disabled:opacity-50 dark:border-slate-700 dark:hover:border-slate-600"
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
