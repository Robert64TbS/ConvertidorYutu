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
      <div class="h-6 w-3/4 animate-pulse rounded bg-pista" />
      <div v-for="n in 4" :key="n" class="flex items-center gap-3">
        <div class="aspect-video w-24 animate-pulse rounded-lg bg-pista" />
        <div class="h-4 flex-1 animate-pulse rounded bg-pista" />
      </div>
      <p class="text-texto-suave" aria-live="polite">Buscando los videos de la lista…</p>
    </div>

    <!-- Error -->
    <div v-else-if="c.list.error" class="flex flex-col gap-3">
      <div class="flex gap-3 rounded-xl bg-error-suave p-4 text-error-texto" role="alert">
        <AppIcon name="alert" class="mt-0.5 size-5 shrink-0" />
        <p>{{ c.list.error }}</p>
      </div>
      <button
        v-if="c.list.cameFromVideo"
        type="button"
        class="min-h-12 self-start rounded-xl px-3 font-medium text-primario-texto hover:bg-primario-suave"
        @click="c.list.onlyVideo"
      >
        Convertir solo el video del enlace
      </button>
    </div>

    <div v-else-if="c.list.playlist" class="flex flex-col gap-4">
      <div class="flex flex-col gap-1">
        <p class="inline-flex items-center gap-1.5 text-sm font-medium text-primario-texto">
          <AppIcon name="lista" class="size-4" />
          Lista de reproducción
        </p>
        <h3 class="text-lg leading-snug font-semibold">{{ c.list.playlist.title }}</h3>
        <p class="text-texto-suave">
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
          class="min-h-12 rounded-xl border-2 border-borde px-4 font-semibold hover:border-borde-fuerte disabled:opacity-50"
          :disabled="c.busy || !c.list.selectableCount"
          @click="c.list.toggleAll"
        >
          {{ c.list.selectAllText }}
        </button>
      </div>

      <p
        v-if="c.list.limitText"
        class="flex gap-2 rounded-xl bg-primario-suave p-3 text-sm text-texto"
      >
        <AppIcon name="lista" class="mt-0.5 size-4 shrink-0" />
        {{ c.list.limitText }}
      </p>
      <p
        v-if="c.list.limitNotice"
        class="flex gap-2 rounded-xl bg-aviso-suave p-3 text-sm text-aviso-texto"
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
                  ? 'cursor-pointer border-primario bg-primario-suave'
                  : item.locked
                    ? 'cursor-pointer border-transparent text-texto-suave hover:bg-sutil'
                    : 'cursor-pointer border-transparent hover:bg-sutil',
            ]"
          >
            <input
              type="checkbox"
              class="size-5 shrink-0 accent-primario"
              :checked="item.selected"
              :disabled="!!item.reason || c.busy"
              @change="c.list.toggle(item.id)"
            />
            <span class="w-6 shrink-0 text-right text-sm text-texto-suave tabular-nums">
              {{ item.number }}
            </span>
            <img
              :src="item.thumbnail"
              alt=""
              loading="lazy"
              referrerpolicy="no-referrer"
              class="aspect-video w-20 shrink-0 rounded-lg bg-pista object-cover max-sm:hidden sm:w-24"
            />
            <span class="flex min-w-0 flex-1 flex-col">
              <span class="line-clamp-2 leading-snug font-medium">{{ item.title }}</span>
              <span v-if="item.reason" class="text-sm text-aviso-texto">{{ item.reason }}</span>
            </span>
            <span class="shrink-0 text-sm text-texto-suave tabular-nums">{{ item.durationText }}</span>
          </label>
        </li>
      </ul>

      <p
        v-if="c.list.truncatedText"
        class="flex gap-2 rounded-xl bg-aviso-suave p-3 text-sm text-aviso-texto"
      >
        <AppIcon name="alert" class="mt-0.5 size-4 shrink-0" />
        {{ c.list.truncatedText }}
      </p>
      <button
        v-if="c.list.cameFromVideo"
        type="button"
        class="min-h-12 self-start rounded-xl px-3 font-medium text-primario-texto hover:bg-primario-suave disabled:opacity-50"
        :disabled="c.busy"
        @click="c.list.onlyVideo"
      >
        Mejor, solo el video del enlace
      </button>
    </div>
  </section>
</template>
