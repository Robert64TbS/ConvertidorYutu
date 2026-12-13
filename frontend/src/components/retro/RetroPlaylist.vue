<script setup lang="ts">
import { CircleAlert, Disc3, ListVideo } from 'lucide-vue-next'
import { useConverterState } from '../../composables/useConverter'

/** Lista de reproducción, skin retro: filas tipo playlist con una luz por video marcado. */
const c = useConverterState()
const help = 'text-[0.95rem] text-[#c3cddb]'
</script>

<template>
  <div class="flex flex-col gap-3">
    <p v-if="c.list.loading" class="lcd-text flex items-center gap-2 font-lcd text-2xl" aria-live="polite">
      <Disc3 class="size-6 animate-spin" />
      Buscando los videos de la lista…
    </p>

    <template v-else-if="c.list.playlist">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <p class="flex min-w-0 items-center gap-2">
          <ListVideo class="size-5 shrink-0 text-[#3dff7a]" />
          <span class="truncate font-lcd text-2xl text-white">{{ c.list.playlist.title }}</span>
        </p>
        <span class="lcd-text font-lcd text-2xl tabular-nums" aria-live="polite">{{ c.list.countText }}</span>
      </div>

      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="retro-btn h-12 px-3 font-lcd text-xl tracking-wide uppercase"
          :disabled="c.busy || !c.list.selectableCount"
          @click="c.list.toggleAll"
        >
          {{ c.list.selectAllText }}
        </button>
        <button
          v-if="c.list.cameFromVideo"
          type="button"
          class="retro-btn h-12 px-3 font-lcd text-xl tracking-wide uppercase"
          :disabled="c.busy"
          @click="c.list.onlyVideo"
        >
          Solo el video del enlace
        </button>
      </div>

      <p v-if="c.list.limitText" :class="help">{{ c.list.limitText }}</p>
      <p
        v-if="c.list.limitNotice"
        class="flex gap-2 border-2 border-[#7a5a1f] bg-[#2a200c] p-2 text-[#ffe2a8]"
        role="status"
      >
        <CircleAlert class="mt-0.5 size-5 shrink-0" />
        {{ c.list.limitNotice }}
      </p>

      <ul class="retro-inset flex max-h-[26rem] flex-col overflow-y-auto p-1" aria-label="Videos de la lista">
        <li v-for="item in c.list.items" :key="item.id">
          <button
            type="button"
            role="checkbox"
            :aria-checked="item.selected"
            :disabled="!!item.reason || c.busy"
            class="flex min-h-12 w-full items-center gap-3 px-2 py-1.5 text-left font-lcd text-xl outline-none focus-visible:ring-2 focus-visible:ring-[#ffd84a] disabled:cursor-not-allowed"
            :class="
              item.selected
                ? 'bg-[#2a5bd7] text-white'
                : item.reason
                  ? 'text-[#4d6b57]'
                  : item.locked
                    ? 'text-[#8fb39a] hover:bg-[#0f2a17]'
                    : 'lcd-text hover:bg-[#0f2a17]'
            "
            @click="c.list.toggle(item.id)"
          >
            <!-- Luz: encendida si el video está marcado -->
            <span
              class="size-3 shrink-0 rounded-full border border-[#15181d]"
              :class="item.selected ? 'bg-[#3dff7a] shadow-[0_0_6px_#3dff7a]' : 'bg-[#1d2a22]'"
              aria-hidden="true"
            />
            <span class="w-7 shrink-0 text-right tabular-nums">{{ String(item.number).padStart(2, '0') }}</span>
            <span class="min-w-0 flex-1 truncate">{{ item.title }}</span>
            <span class="shrink-0 tabular-nums">{{ item.reason ?? item.durationText }}</span>
          </button>
        </li>
      </ul>
      <p v-if="c.list.truncatedText" class="flex gap-2 border-2 border-[#7a5a1f] bg-[#2a200c] p-2 text-[#ffe2a8]">
        <CircleAlert class="mt-0.5 size-5 shrink-0" />
        {{ c.list.truncatedText }}
      </p>
      <p :class="help">Toca un video para marcarlo o quitarlo. Los apagados no se pueden convertir.</p>
    </template>

    <button
      v-else-if="c.list.error && c.list.cameFromVideo"
      type="button"
      class="retro-btn h-12 self-start px-3 font-lcd text-xl tracking-wide uppercase"
      @click="c.list.onlyVideo"
    >
      Convertir solo el video del enlace
    </button>
  </div>
</template>
