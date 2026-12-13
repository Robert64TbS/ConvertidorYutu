<script setup lang="ts">
import { useConverterState } from '../composables/useConverter'
import AppIcon from './AppIcon.vue'

/** Vista previa de una lista, skin clásica: todos sus videos con casillas para elegir. */
const c = useConverterState()
</script>

<template>
  <section aria-label="Videos de la lista">
    <!-- Cargando -->
    <div v-if="c.list.loading" class="flex flex-col gap-3">
      <div class="h-6 w-3/4 animate-pulse rounded bg-slate-200 dark:bg-slate-800" />
      <div v-for="n in 4" :key="n" class="flex items-center gap-3">
        <div class="aspect-video w-24 animate-pulse rounded-lg bg-slate-200 dark:bg-slate-800" />
        <div class="h-4 flex-1 animate-pulse rounded bg-slate-200 dark:bg-slate-800" />
      </div>
      <p class="text-slate-600 dark:text-slate-400" aria-live="polite">Buscando los videos de la lista…</p>
    </div>

    <!-- Error -->
    <div v-else-if="c.list.error" class="flex flex-col gap-3">
      <div class="flex gap-3 rounded-xl bg-red-50 p-4 text-red-700 dark:bg-red-950 dark:text-red-300" role="alert">
        <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
        <p>{{ c.list.error }}</p>
      </div>
      <button
        v-if="c.list.cameFromVideo"
        type="button"
        class="min-h-12 self-start rounded-xl px-3 font-medium text-indigo-700 hover:bg-indigo-50 dark:text-indigo-300 dark:hover:bg-indigo-950"
        @click="c.list.onlyVideo"
      >
        Convertir solo el video del enlace
      </button>
    </div>

    <div v-else-if="c.list.playlist" class="flex flex-col gap-4">
      <div class="flex flex-col gap-1">
        <p class="inline-flex items-center gap-1.5 text-sm font-medium text-indigo-700 dark:text-indigo-300">
          <AppIcon name="lista" class="size-4" />
          Lista de reproducción
        </p>
        <h3 class="text-lg leading-snug font-semibold">{{ c.list.playlist.title }}</h3>
        <p class="text-slate-600 dark:text-slate-400">
          <template v-if="c.list.playlist.channel">{{ c.list.playlist.channel }} · </template>
          {{ c.list.items.length }} videos
        </p>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-2">
        <p class="font-medium tabular-nums" aria-live="polite">
          {{ c.list.countText }}
        </p>
        <button
          type="button"
          class="min-h-12 rounded-xl border-2 border-slate-200 px-4 font-semibold hover:border-slate-300 disabled:opacity-50 dark:border-slate-700 dark:hover:border-slate-600"
          :disabled="c.busy || !c.list.selectableCount"
          @click="c.list.toggleAll"
        >
          {{ c.list.selectAllText }}
        </button>
      </div>

      <p
        v-if="c.list.limitText"
        class="flex gap-2 rounded-xl bg-indigo-50 p-3 text-sm text-indigo-900 dark:bg-indigo-950/60 dark:text-indigo-200"
      >
        <AppIcon name="lista" class="mt-0.5 size-4 shrink-0" />
        {{ c.list.limitText }}
      </p>
      <p
        v-if="c.list.limitNotice"
        class="flex gap-2 rounded-xl bg-amber-50 p-3 text-sm text-amber-800 dark:bg-amber-950 dark:text-amber-300"
        role="status"
      >
        <AppIcon name="alert" class="mt-0.5 size-4 shrink-0" />
        {{ c.list.limitNotice }}
      </p>

      <ul class="flex max-h-[28rem] flex-col gap-1 overflow-y-auto" aria-label="Videos de la lista">
        <li v-for="item in c.list.items" :key="item.id">
          <label
            class="flex min-h-14 items-center gap-3 rounded-xl border-2 px-3 py-2 transition-colors"
            :class="[
              item.reason
                ? 'cursor-not-allowed border-transparent opacity-60'
                : item.selected
                  ? 'cursor-pointer border-indigo-600 bg-indigo-50 dark:border-indigo-400 dark:bg-indigo-950/60'
                  : item.locked
                    ? 'cursor-pointer border-transparent text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800'
                    : 'cursor-pointer border-transparent hover:bg-slate-100 dark:hover:bg-slate-800',
            ]"
          >
            <input
              type="checkbox"
              class="size-5 shrink-0 accent-indigo-600"
              :checked="item.selected"
              :disabled="!!item.reason || c.busy"
              @change="c.list.toggle(item.id)"
            />
            <span class="w-6 shrink-0 text-right text-sm text-slate-600 tabular-nums dark:text-slate-400">
              {{ item.number }}
            </span>
            <img
              :src="item.thumbnail"
              alt=""
              loading="lazy"
              referrerpolicy="no-referrer"
              class="aspect-video w-20 shrink-0 rounded-lg bg-slate-200 object-cover max-sm:hidden sm:w-24 dark:bg-slate-800"
            />
            <span class="flex min-w-0 flex-1 flex-col">
              <span class="line-clamp-2 leading-snug font-medium">{{ item.title }}</span>
              <span v-if="item.reason" class="text-sm text-amber-800 dark:text-amber-300">{{ item.reason }}</span>
            </span>
            <span class="shrink-0 text-sm text-slate-600 tabular-nums dark:text-slate-400">{{ item.durationText }}</span>
          </label>
        </li>
      </ul>

      <p
        v-if="c.list.truncatedText"
        class="flex gap-2 rounded-xl bg-amber-50 p-3 text-sm text-amber-800 dark:bg-amber-950 dark:text-amber-300"
      >
        <AppIcon name="alert" class="mt-0.5 size-4 shrink-0" />
        {{ c.list.truncatedText }}
      </p>
      <button
        v-if="c.list.cameFromVideo"
        type="button"
        class="min-h-12 self-start rounded-xl px-3 font-medium text-indigo-700 hover:bg-indigo-50 disabled:opacity-50 dark:text-indigo-300 dark:hover:bg-indigo-950"
        :disabled="c.busy"
        @click="c.list.onlyVideo"
      >
        Mejor, solo el video del enlace
      </button>
    </div>
  </section>
</template>
